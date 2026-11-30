"""DiagnoGen REST API (FastAPI). Endpoints are versioned under /api/v1."""
from __future__ import annotations
import json, logging, time
from collections import defaultdict, deque
from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app import db
from app.config import MAX_TEXT_CHARS, MIN_TEXT_CHARS, RATE_LIMIT_PER_MIN
from app.schemas import Login, PredictIn, Register
from app.security import admin_user, current_user, hash_password, issue_token, verify_password
from app.services import analyzer, guidance, triage
from app.services.extractor import SymptomExtractor
from app.services.multilingual import SUPPORTED_LANGUAGES
from app.services.predictor import Predictor

log = logging.getLogger("diagnogen")
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
state: dict = {}
_hits: dict[str, deque] = defaultdict(deque)


def _seed_default_accounts():
    with db.conn() as c:
        c.execute(
            "INSERT OR IGNORE INTO users(email,full_name,password_hash,role) VALUES(?,?,?,'user')",
            ("demo@diagnogen.in", "Demo User", hash_password("Demo@2026")),
        )
        c.execute(
            "INSERT OR IGNORE INTO users(email,full_name,password_hash,role) VALUES(?,?,?,'admin')",
            ("admin@diagnogen.in", "Admin", hash_password("Admin@2026")),
        )


@asynccontextmanager
async def lifespan(_: FastAPI):
    db.init()
    _seed_default_accounts()
    state["predictor"] = Predictor()
    state["extractor"] = SymptomExtractor(state["predictor"].features)
    yield


app = FastAPI(title="DiagnoGen API", version="2.1.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def timing_and_rate_limit(request: Request, call_next):
    key = request.client.host if request.client else "anon"
    now = time.time(); q = _hits[key]
    while q and now - q[0] > 60:
        q.popleft()
    if request.url.path.startswith("/api/v1/predict") and len(q) >= RATE_LIMIT_PER_MIN:
        return JSONResponse({"detail": "Too many requests, please wait a minute"}, status_code=429)
    q.append(now); t0 = time.perf_counter()
    try:
        resp = await call_next(request)
    except Exception:  # NFR7: never leak stack traces to the client
        log.exception("unhandled error on %s", request.url.path)
        return JSONResponse({"detail": "Internal error, please retry"}, status_code=500)
    resp.headers["X-Process-Time-ms"] = f"{(time.perf_counter() - t0) * 1000:.2f}"
    return resp

@app.get("/api/v1/health")
def health():
    return {"status": "ok", "model_version": state["predictor"].meta["version"]}

@app.get("/api/v1/symptoms")
def symptoms():
    return {"symptoms": [{"id": s, "label": s.replace("_", " ").capitalize()} for s in state["predictor"].features]}

@app.get("/api/v1/languages")
def languages():
    return {"languages": [{"code": code, **meta} for code, meta in SUPPORTED_LANGUAGES.items()]}

@app.post("/api/v1/auth/register", status_code=201)
def register(body: Register):
    with db.conn() as c:
        if c.execute("SELECT 1 FROM users WHERE email=?", (body.email,)).fetchone():
            raise HTTPException(409, "An account with this email already exists")
        cur = c.execute("INSERT INTO users(email,full_name,password_hash) VALUES(?,?,?)",
                        (body.email, body.full_name.strip(), hash_password(body.password)))
    return {"user_id": cur.lastrowid, "email": body.email}

@app.post("/api/v1/auth/login")
def login(body: Login):
    with db.conn() as c:
        u = c.execute("SELECT * FROM users WHERE email=?", (body.email.lower(),)).fetchone()
    if not u or not verify_password(body.password, u["password_hash"]):
        db.audit(None, "login_failed", body.email.lower()[:3] + "***")
        raise HTTPException(401, "Invalid email or password")
    return {"access_token": issue_token(u["user_id"], u["role"]), "token_type": "bearer", "full_name": u["full_name"], "role": u["role"]}

def _validate(body: PredictIn, extractor: SymptomExtractor) -> tuple[list[str], dict]:
    text = (body.text or "").strip()
    picked = [s for s in body.symptoms if s in extractor.vocabulary]
    bad = [s for s in body.symptoms if s not in extractor.vocabulary]
    if bad:
        raise HTTPException(422, f"Unknown symptom id(s): {', '.join(bad[:5])}")
    if not text and not picked:
        raise HTTPException(422, "Please describe your symptoms or select them from the list")
    if text and len(text) < MIN_TEXT_CHARS:
        raise HTTPException(422, "Symptom description is too short")
    if len(text) > MAX_TEXT_CHARS:
        raise HTTPException(422, "Symptom description is too long (max 1000 characters)")
    ext = extractor.extract(text, language=body.language) if text else None
    found = list(dict.fromkeys(picked + (ext.symptoms if ext else [])))
    if not found:
        raise HTTPException(422, "No recognisable symptoms were found. Try simpler words such as 'fever, cough, headache'.")
    lang = ext.language if ext else (body.language if body.language in SUPPORTED_LANGUAGES else "en")
    return found, {
        "negated": ext.negated if ext else [],
        "matches": ext.matches if ext else [],
        "language": lang,
        "durations": ext.durations if ext else [],
        "intensities": ext.intensities if ext else [],
    }

@app.post("/api/v1/predict")
def predict(body: PredictIn, user: dict = Depends(current_user)):
    found, ext = _validate(body, state["extractor"])
    pred = state["predictor"].predict(found)
    tri = triage.assess(found)
    analysis = analyzer.analyze(found, ext["negated"], pred, state["predictor"].disease_profiles, ext)
    g = guidance.build(pred, tri, lang=ext["language"])
    result = {
        "symptoms": found,
        "extraction": ext,
        "prediction": pred,
        "triage": tri,
        "analysis": analysis,
        "guidance": g,
    }
    with db.conn() as c:
        cur = c.execute("""INSERT INTO predictions(user_id,input_text,symptoms_json,top_disease,confidence,triage_level,result_json,model_version)
                           VALUES(?,?,?,?,?,?,?,?)""", (user["user_id"], (body.text or "")[:1000], json.dumps(found), pred["top_k"][0]["disease"],
                                                       pred["confidence"], tri["level"], json.dumps(result), pred["model_version"]))
    result["prediction_id"] = cur.lastrowid
    return result

@app.get("/api/v1/history")
def history(limit: int = 20, user: dict = Depends(current_user)):
    limit = max(1, min(limit, 100))
    with db.conn() as c:
        rows = c.execute("""SELECT prediction_id,created_at,top_disease,confidence,triage_level,symptoms_json FROM predictions
                            WHERE user_id=? ORDER BY prediction_id DESC LIMIT ?""", (user["user_id"], limit)).fetchall()
    return {"items": [dict(r) | {"symptoms": json.loads(r["symptoms_json"])} for r in rows]}

@app.get("/api/v1/history/{pid}")
def history_detail(pid: int, user: dict = Depends(current_user)):
    with db.conn() as c:
        r = c.execute(
            "SELECT prediction_id,created_at,input_text,result_json FROM predictions WHERE prediction_id=? AND user_id=?",
            (pid, user["user_id"]),
        ).fetchone()
    if not r:
        raise HTTPException(404, "Record not found")
    return {"prediction_id": r["prediction_id"], "created_at": r["created_at"], "input_text": r["input_text"], **json.loads(r["result_json"])}

@app.delete("/api/v1/history/{pid}", status_code=204)
def delete_history(pid: int, user: dict = Depends(current_user)):
    with db.conn() as c:
        n = c.execute("DELETE FROM predictions WHERE prediction_id=? AND user_id=?", (pid, user["user_id"])).rowcount
    if not n:
        raise HTTPException(404, "Record not found")

@app.get("/api/v1/admin/model")
def model_info(_: dict = Depends(admin_user)):
    return state["predictor"].meta

@app.post("/api/v1/admin/retrain")
def retrain(_: dict = Depends(admin_user)):
    from ml.train import train
    card = train()
    state["predictor"] = Predictor()
    with db.conn() as c:
        c.execute("UPDATE model_registry SET is_active=0")
        c.execute("INSERT OR REPLACE INTO model_registry(version,algorithm,cv_accuracy,metrics_json,is_active) VALUES(?,?,?,?,1)",
                  (card["version"], card["algorithm"], card["cv_accuracy"], json.dumps(card)))
    db.audit(_["user_id"], "retrain", card["version"])
    return card
