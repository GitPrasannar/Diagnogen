"""Non-functional test cases. Test names carry the TC IDs used in the synopsis (Section 6)."""
import json, random, string, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
import jwt
from app.config import JWT_SECRET

TEXTS = ["fever, cough and headache", "itching and skin rash", "vomiting, loose motions and stomach pain",
         "chest pain and sweating", "joint pain and high fever, chills", "yellow eyes and dark urine"]
RESULTS = {}

def test_TC_NFR1_01_latency_p95(client, H):
    for _ in range(20): client.post("/api/v1/predict", json={"text": TEXTS[0]}, headers=H)
    lat = []
    for i in range(300):
        t = time.perf_counter(); client.post("/api/v1/predict", json={"text": TEXTS[i % 6]}, headers=H); lat.append((time.perf_counter() - t) * 1000)
    lat.sort(); RESULTS.update(p50_ms=round(lat[149], 1), p95_ms=round(lat[284], 1), max_ms=round(lat[-1], 1))
    assert RESULTS["p95_ms"] < 500

def test_TC_NFR2_01_concurrency(client, H):
    def call(i): return client.post("/api/v1/predict", json={"text": TEXTS[i % 6]}, headers=H).status_code
    t = time.perf_counter()
    with ThreadPoolExecutor(50) as ex: codes = list(ex.map(call, range(500)))
    dt = time.perf_counter() - t
    RESULTS.update(concurrent_requests=500, threads=50, throughput_rps=round(500 / dt, 1), errors=sum(c != 200 for c in codes))
    assert RESULTS["errors"] == 0 and RESULTS["throughput_rps"] >= 20

def test_TC_NFR3_01_accuracy_targets():
    r = json.load(open("reports/results.json"))["robustness"]["DiagnoGen RF + dropout aug."]
    RESULTS.update(top1_full=r["0.0"]["top1"], top1_30=r["0.3"]["top1"], top3_50=r["0.5"]["top3"])
    assert r["0.0"]["top1"] >= 0.95 and r["0.3"]["top1"] >= 0.95 and r["0.5"]["top3"] >= 0.95

def test_TC_NFR4_01_robustness_incomplete_reporting():
    r = json.load(open("reports/results.json"))["robustness"]
    RESULTS.update(top1_60=r["DiagnoGen RF + dropout aug."]["0.6"]["top1"], baseline_rf_top1_60=r["Random Forest"]["0.6"]["top1"])
    assert RESULTS["top1_60"] >= 0.85 and RESULTS["top1_60"] > RESULTS["baseline_rf_top1_60"]

def test_TC_NFR5_01_extraction_quality():
    e = json.load(open("reports/extractor.json"))
    f1 = e["ablation"]["+ Negation scoping (full)"]["handwritten"][2]
    RESULTS.update(extraction_f1_handwritten=f1, negation_leak=e["negation_leak_rate_full"])
    assert f1 >= 0.95 and e["negation_leak_rate_full"] == 0

def test_TC_NFR6_01_password_hashed(client):
    from app import db
    with db.conn() as c: h = c.execute("SELECT password_hash FROM users WHERE email='user1@test.in'").fetchone()[0]
    assert h.startswith("pbkdf2_sha256$210000$") and "Passw0rd" not in h
def test_TC_NFR6_02_protected_without_token(client):
    assert client.post("/api/v1/predict", json={"text": "fever"}).status_code == 401
    assert client.get("/api/v1/history").status_code == 401
def test_TC_NFR6_03_expired_and_forged_token(client):
    exp = jwt.encode({"sub": "1", "role": "user", "exp": int(time.time()) - 5}, JWT_SECRET, algorithm="HS256")
    forged = jwt.encode({"sub": "1", "role": "admin", "exp": int(time.time()) + 600}, "attacker-secret-attacker-secret!!", algorithm="HS256")
    assert client.get("/api/v1/history", headers={"Authorization": f"Bearer {exp}"}).status_code == 401
    assert client.get("/api/v1/admin/model", headers={"Authorization": f"Bearer {forged}"}).status_code == 401

def test_TC_NFR7_01_sql_injection_safe(client, H):
    r = client.post("/api/v1/predict", json={"text": "fever'); DROP TABLE users;-- and cough"}, headers=H)
    assert r.status_code == 200 and client.post("/api/v1/auth/login", json={"email": "user1@test.in", "password": "Passw0rd!"}).status_code == 200
def test_TC_NFR7_02_no_internal_details_in_errors(client):
    r = client.post("/api/v1/auth/login", json={"email": "user1@test.in", "password": "bad"})
    assert "Traceback" not in r.text and "hash" not in r.text and r.json()["detail"] == "Invalid email or password"
def test_TC_NFR7_03_rate_limit(client, H):
    import app.main as m
    old = m.RATE_LIMIT_PER_MIN; m.RATE_LIMIT_PER_MIN = 5; m._hits.clear()
    try:
        codes = [client.post("/api/v1/predict", json={"text": "cough and fever"}, headers=H).status_code for _ in range(7)]
    finally:
        m.RATE_LIMIT_PER_MIN = old; m._hits.clear()
    assert codes[:5] == [200] * 5 and codes[5] == 429

def test_TC_NFR8_01_fuzz_no_5xx(client, H):
    rng = random.Random(5); bad = 0; alphabet = string.printable + "ಕನ್ನಡहिंदी€😀"
    for _ in range(1000):
        txt = "".join(rng.choice(alphabet) for _ in range(rng.randint(0, 1100)))
        payload = rng.choice([{"text": txt}, {"symptoms": [txt[:20]]}, {"text": None}, {"symptoms": []}, {"text": txt[:50], "symptoms": ["cough"]}])
        bad += client.post("/api/v1/predict", json=payload, headers=H).status_code >= 500
    RESULTS.update(fuzz_cases=1000, fuzz_5xx=bad); assert bad == 0

def test_TC_NFR9_01_memory_footprint():
    code = ("from tests.peak_mem import peak_mb; from fastapi.testclient import TestClient; from app.main import app\n"
            "with TestClient(app) as c:\n    c.get('/api/v1/symptoms')\n"
            "print(peak_mb())")
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True, check=True).stdout.strip().splitlines()[-1]
    RESULTS["service_peak_rss_mb"] = round(float(out), 1); assert RESULTS["service_peak_rss_mb"] < 512

def test_TC_NFR10_01_red_flag_recall():
    from ml.data_prep import load_dedup, split_xy
    from app.services.triage import assess
    df = load_dedup(); X, y = split_xy(df)
    crit = [assess([c for c in X.columns if row[c]])["level"] for (_, row), d in zip(X.iterrows(), y) if d in ("Heart attack", "Paralysis (Brain Haemorrhage)")]
    RESULTS.update(red_flag_cases=len(crit), red_flag_recall=crit.count("emergency") / len(crit))
    assert RESULTS["red_flag_recall"] == 1.0

def test_zz_dump():
    json.dump(RESULTS, open("reports/nfr_results.json", "w"), indent=1)
