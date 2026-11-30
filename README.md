# DiagnoGen — Multilingual AI Disease Prediction, Deep Symptom Analysis & Healthcare Guidance System

**Department of Computer Science and Engineering, Nitte Meenakshi Institute of Technology (NMIT)**  
**Team:** Tushaar Sharma (`1NT23CS257`), Prasanna (`1NT24CS411`), Sanjay S (`1NT23CS211`) · **Guide:** Dr. P Ramesh Naidu, Professor

> **Medical Disclaimer:** DiagnoGen provides preliminary, educational decision support only. It is **not** a medical device or a medical diagnosis. Always consult a registered medical practitioner for clinical confirmation and treatment.

---

## Live Deployment

| Layer | Platform | URL / Details |
| :--- | :--- | :--- |
| **Web Frontend** | Netlify | `https://diagnogen.netlify.app` (`netlify/index.html` via `netlify.toml`) |
| **REST API & ML Backend** | Render | `https://diagnogen-api.onrender.com` (Swagger docs at `/docs`, health at `/api/v1/health`) |
| **Cloud Database** | Supabase (PostgreSQL) | Managed Postgres via `DIAGNOGEN_DATABASE_URL` (`deploy/supabase_schema.sql`) |
| **Local Web UI** | Streamlit | `http://localhost:8501` (`frontend/streamlit_app.py`) |

---

## 1. Core Idea & Engineering Highlights

Public symptom–disease corpora (`Training.csv` / `training_data.csv` and `test_data.csv`) contain heavy row duplication, which causes naive train/test splits to overstate accuracy via data leakage and fail when patients report only a subset of symptoms. DiagnoGen solves this with four key engineering pillars:

1. **Leakage-Controlled Deduplication & Symptom-Dropout Augmentation** (`ml/data_prep.py`, `ml/augment.py`, `ml/train.py`):
   - Merges and deduplicates the raw corpus into **305 unique `(symptom-vector, disease)` profiles** across **41 diseases** and **131 canonical symptoms**.
   - Applies **30× symptom-dropout augmentation** (`0%–65%` random dropout, `min_keep=2`), producing **9,455 training rows** so the classifier remains accurate even when patients report incomplete symptoms.
   - Trains a **200-tree `RandomForestClassifier`** (`max_depth=24`, `max_features="sqrt"`, `class_weight="balanced"`).

2. **10-Language NLP Extraction with Pre- & Post-Nominal Negation Scoping** (`app/services/extractor.py`, `app/services/multilingual.py`, `app/services/translations.py`):
   - Supports **10 languages** in both native scripts and romanized/code-mixed forms: **English (`en`)**, **Hindi/Hinglish (`hi`)**, **Kannada/Kanglish (`kn`)**, **Tamil/Tanglish (`ta`)**, **Telugu (`te`)**, **Malayalam (`ml`)**, **Bengali (`bn`)**, **Marathi (`mr`)**, **Spanish (`es`)**, and **French (`fr`)**.
   - Preserves Unicode blocks (including Indic matras and virama characters `\u0900-\u0d7f` and Latin-extended `\u00c0-\u024f`).
   - Uses `4 → 1` n-gram matching + RapidFuzz fuzzy matching (`score_cutoff=85`) + **syntactically separated negation scoping**:
     - **Pre-nominal negation** (SVO languages like English/Spanish/French: `"no cough"`, `"sin tos"`, `"sans toux"`).
     - **Post-nominal negation** (SOV Indian languages: `"खांसी नहीं है"`, `"ಕೆಮ್ಮು ಇಲ್ಲ"`, `"khansi nahi"`, `"kemmu illa"`).
   - Extracts **duration** (`"3 days"`, `"since yesterday"`) and **intensity** (`"mild"`, `"moderate"`, `"severe"`) modifiers.
   - Localizes headings, symptom pills, disease display names, triage levels, specialist titles, and disclaimers into the detected/selected language.

3. **Deep Symptom Analysis, Explainability & Smart Follow-Ups** (`app/services/analyzer.py`, `app/services/predictor.py`):
   - **Per-Symptom Severity Breakdown**: Maps each detected symptom to its clinical severity weight (`1–7` from `data/Symptom_severity.csv`) and red-flag status.
   - **Disease-Profile Explainability**: Compares reported symptoms against each top-3 candidate disease's empirical symptom profile (`matched_symptoms`, `missing_hallmarks`, `profile_coverage`).
   - **Discriminating Follow-Up Suggestions**: Identifies unasked symptoms that best differentiate among the top-3 candidate diseases and surfaces them as one-click refinement buttons.
   - **Calibrated Abstention**: Automatically flags `abstained=True` and sets `confidence_band="low"` when `< 2` known symptoms are provided or top probability `< 0.40`. For single-symptom inputs, ranks candidates by profile specificity rather than overconfident tree leaves.

4. **Defence-in-Depth Emergency Triage** (`app/services/triage.py`, `app/services/knowledge.py`, `app/services/guidance.py`):
   - Runs **independently** of the ML classifier.
   - Critical red-flag symptoms (`chest_pain`, `breathlessness`, `coma`, `altered_sensorium`, `slurred_speech`, `weakness_of_one_body_side`, `stomach_bleeding`, `blood_in_sputum`, `acute_liver_failure`, `fast_heart_rate`) always trigger `emergency` triage.
   - Cumulative severity score `>= 30` escalates to `urgent`; otherwise `routine`.

---

## 2. System Architecture

```text
┌───────────────────────────────────────────────────────────────────────────┐
│  Clients                                                                  │
│  • Netlify Static Web App (netlify/index.html -> diagnogen.netlify.app)   │
│  • Streamlit Dashboard    (frontend/streamlit_app.py -> localhost:8501)   │
└───────────────────────────────────┬───────────────────────────────────────┘
                                    │ HTTPS / REST (JWT Bearer)
                                    ▼
┌───────────────────────────────────────────────────────────────────────────┐
│  FastAPI Backend (app/main.py, v2.1.0)                                    │
│  • Middleware: Sliding-window rate limiter (60 req/min on /predict),      │
│    X-Process-Time-ms header, safe 500 error masking                       │
│  • Lifespan: DB init, idempotent demo/admin seeding, model & lexicon load │
└──────┬──────────────────┬──────────────────┬──────────────────┬───────────┘
       │                  │                  │                  │
       ▼                  ▼                  ▼                  ▼
┌─────────────┐   ┌──────────────┐   ┌──────────────┐   ┌──────────────────┐
│  Extractor  │   │  Predictor   │   │    Triage    │   │     Analyzer     │
│ (NLP + 10   │   │ (200-tree RF │   │  (Red-flags  │   │ (Severity, Match │
│  languages) │   │ + profiles)  │   │  + severity) │   │  & Follow-ups)   │
└─────────────┘   └──────────────┘   └──────────────┘   └──────────────────┘
                                    │
                                    ▼
┌───────────────────────────────────────────────────────────────────────────┐
│  Persistence Layer (app/db.py)                                            │
│  • Local Dev: SQLite (diagnogen.db)                                       │
│  • Production: Supabase PostgreSQL (via DIAGNOGEN_DATABASE_URL + psycopg) │
└───────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Project Structure

```text
diagnogen/
├── app/
│   ├── main.py                  # FastAPI app, lifespan, middleware, /api/v1 endpoints
│   ├── config.py                # Environment variables & validation constants
│   ├── db.py                    # Dual-mode SQLite / Supabase PostgreSQL persistence
│   ├── schemas.py               # Pydantic v2 request schemas (Register, Login, PredictIn)
│   ├── security.py              # PBKDF2-SHA256 hashing & HS256 JWT auth/RBAC
│   └── services/
│       ├── extractor.py         # Unicode n-gram + fuzzy + pre/post negation NLP
│       ├── multilingual.py      # 10-language lexicons, script detector, guidance i18n
│       ├── translations.py      # Full UI, symptom, disease, specialist, triage translations
│       ├── predictor.py         # Random Forest inference, abstention, profile lookup
│       ├── analyzer.py          # Severity breakdown, explainability, follow-up suggestions
│       ├── triage.py            # Rule-based emergency/urgent/routine triage engine
│       ├── guidance.py          # Knowledge-grounded advice, precautions, & disclaimer
│       └── knowledge.py         # CSV loaders, name normalizers, RED_FLAGS, SPECIALIST
├── ml/
│   ├── data_prep.py             # Raw CSV loading, column fixes, deduplication (305 profiles)
│   ├── augment.py               # Symptom-dropout augmentation (0-65%, min_keep=2)
│   ├── train.py                 # Model training + profile computation + model_card.json
│   ├── experiments.py           # 7-model comparison, robustness & calibration study
│   └── eval_extractor.py        # English + multilingual NLP ablation & E2E benchmark
├── frontend/
│   └── streamlit_app.py         # Streamlit UI (Auth, Symptom Checker, History, Admin)
├── netlify/
│   └── index.html               # Zero-build responsive static SPA for Netlify
├── deploy/
│   ├── Dockerfile.api           # Production API container (Python 3.12-slim)
│   ├── Dockerfile.ui            # Streamlit UI container
│   ├── nginx.conf               # HTTPS reverse proxy config
│   └── supabase_schema.sql      # PostgreSQL DDL for Supabase
├── data/
│   ├── training_data.csv        # Public symptom-disease training corpus
│   ├── test_data.csv            # Public symptom-disease test corpus
│   ├── Symptom_severity.csv     # Per-symptom clinical severity weights (1-7)
│   ├── symptom_Description.csv  # Disease descriptions
│   └── symptom_precaution.csv   # Disease-specific precautions
├── models/
│   ├── diagnogen_rf.joblib      # Trained 200-tree RF + features + disease_profiles
│   └── model_card.json          # Model version, hyperparameters, & CV metrics
├── reports/
│   ├── results.json             # Model comparison, robustness, ECE, & confusion pairs
│   ├── extractor.json           # NLP ablation & multilingual evaluation metrics
│   ├── nfr_results.json         # Non-functional test metrics (latency, RPS, RSS)
│   └── figures/                 # Generated architecture & benchmark charts
├── tests/
│   ├── conftest.py              # Pytest fixtures (isolated temp DB, user & admin tokens)
│   ├── peak_mem.py              # Cross-platform process peak RSS helper
│   ├── test_functional.py       # Functional tests (TC-FR1-* through TC-FR12-*)
│   └── test_nonfunctional.py    # NFR tests (latency, concurrency, security, fuzz, RSS)
├── .github/workflows/ci.yml     # GitHub Actions CI (train, experiments, pytest, Docker)
├── .env.example                 # Environment variable template
├── .gitignore                   # Excludes .env, *.db, caches, logs
├── docker-compose.yml           # Multi-container API + UI + Nginx stack
├── netlify.toml                 # Netlify publish configuration (publish = "netlify")
├── render.yaml                  # Render Web Service blueprint
├── requirements.txt             # Python dependencies
└── run_app.py                   # Single-command local launcher (API + Streamlit)
```

---

## 4. REST API Reference (`/api/v1`)

| Method | Endpoint | Auth | Description |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/v1/health` | Public | Returns service status and active `model_version` |
| `GET` | `/api/v1/symptoms` | Public | Lists all 131 canonical symptom IDs and display labels |
| `GET` | `/api/v1/languages` | Public | Lists all 10 supported languages (`code`, `name`, `native`, `script`) |
| `POST` | `/api/v1/auth/register` | Public | Registers a user (validates email, 8+ char password with letters & digits) |
| `POST` | `/api/v1/auth/login` | Public | Verifies credentials and returns HS256 JWT `access_token` |
| `POST` | `/api/v1/predict` | Bearer | Extracts symptoms, predicts top-3 diseases, assesses triage, builds analysis & localized guidance, saves history |
| `GET` | `/api/v1/history` | Bearer | Returns the authenticated user's prediction history (`limit` 1–100) |
| `GET` | `/api/v1/history/{pid}` | Bearer | Returns the full saved prediction, analysis, and guidance payload for `pid` |
| `DELETE` | `/api/v1/history/{pid}` | Bearer | Deletes a history record owned by the authenticated user (`204` or `404`) |
| `GET` | `/api/v1/admin/model` | Admin | Returns active `model_card.json` metadata |
| `POST` | `/api/v1/admin/retrain` | Admin | Retrains the model, updates `model_registry`, reloads `Predictor`, logs audit event |

---

## 5. Database Schema

`app/db.py` automatically uses **SQLite** (`diagnogen.db`) locally and **Supabase / PostgreSQL** when `DIAGNOGEN_DATABASE_URL` is set. Four tables are created on startup:

1. **`users`**: `user_id`, `email` (unique), `full_name`, `password_hash` (PBKDF2-SHA256, `210,000` iterations), `role` (`user` | `admin`), `created_at`.
   - Seeded default accounts: `demo@diagnogen.in` (`Demo@2026`, role `user`) and `admin@diagnogen.in` (`Admin@2026`, role `admin`).
2. **`predictions`**: `prediction_id`, `user_id` (FK -> `users` cascade), `input_text`, `symptoms_json`, `top_disease`, `confidence`, `triage_level`, `result_json`, `model_version`, `created_at` (indexed on `(user_id, created_at DESC)`).
3. **`model_registry`**: `version` (PK), `algorithm`, `cv_accuracy`, `metrics_json`, `is_active`, `created_at`.
4. **`audit_log`**: `log_id`, `user_id`, `action` (e.g., `login_failed`, `retrain`), `detail`, `created_at`.

---

## 6. Supported Languages

| Code | Language | Scripts Supported | Negation Style |
| :--- | :--- | :--- | :--- |
| `en` | English | Latin | Pre-nominal (`no`, `not`, `without`) |
| `hi` | Hindi / Hinglish | Devanagari + Romanized | Post-nominal (`नहीं`, `nahi`) + `बिना` |
| `kn` | Kannada / Kanglish | Kannada + Romanized | Post-nominal (`ಇಲ್ಲ`, `illa`) |
| `ta` | Tamil / Tanglish | Tamil + Romanized | Post-nominal (`இல்லை`, `illai`) |
| `te` | Telugu | Telugu + Romanized | Post-nominal (`లేదు`, `ledu`) |
| `ml` | Malayalam | Malayalam | Post-nominal (`ഇല്ല`, `illaathe`) |
| `bn` | Bengali | Bengali | Post-nominal (`নেই`, `না`, `nei`) |
| `mr` | Marathi | Devanagari | Post-nominal (`नाही`, `नाहीये`) |
| `es` | Spanish | Latin + accents | Pre-nominal (`sin`, `no tengo`) |
| `fr` | French | Latin + accents | Pre-nominal (`sans`, `pas de`) |

---

## 7. Benchmarks & Test Suite

### ML & NLP Metrics
- **5-Fold Stratified CV (`models/model_card.json`)**: `cv_accuracy = 1.0`, `cv_macro_f1 = 1.0` across `305` unique profiles (`9,455` augmented rows, `200` trees, `0.757s` train time).
- **Incomplete Reporting Robustness (`reports/nfr_results.json`)**:
  - Full symptoms Top-1: `99.23%`
  - 30% missing symptoms Top-1: `98.72%`
  - 50% missing symptoms Top-3: `99.38%`
  - 60% missing symptoms Top-1: `90.02%` (vs. `71.77%` baseline RF without dropout augmentation)
- **NLP Extraction (`reports/extractor.json`)**:
  - English handwritten (`30` cases): Precision `1.0`, Recall `0.9659`, F1 `0.9827`, negation leak rate `0.0`
  - Multilingual handwritten (`11` cases across Hindi, Hinglish, Kannada, Kanglish, Tamil, Telugu, Malayalam, Bengali, Marathi, Spanish, French): Precision `1.0`, Recall `1.0`, F1 `1.0`
- **Red-Flag Recall (`tests/test_nonfunctional.py`)**: `1.0` (`10/10` critical profiles for Heart attack & Paralysis).

### Automated Tests (`50` Test Cases)
- Functional tests (`tests/test_functional.py`): `TC-FR1-*` through `TC-FR12-*` covering auth, validation, multilingual extraction/negation, top-3 ranking, abstention, red-flag triage, guidance, history CRUD, and admin retraining.
- Non-functional tests (`tests/test_nonfunctional.py`): `TC-NFR1-*` through `TC-NFR10-*` covering P95 latency (`< 500ms`), 50-thread concurrency (`500` requests, `0` errors), accuracy/robustness targets, password hashing, JWT tampering, SQL injection safety, rate limiting (`429`), 1000-case Unicode fuzzing (`0` 5xx errors), and `< 512 MB` memory footprint.

---

## 8. Running Locally

### Quick Start (Single Command)
```bash
pip install -r requirements.txt
python run_app.py
```
`run_app.py` starts FastAPI (`0.0.0.0:8000`), waits for `/api/v1/health`, and launches Streamlit (`http://localhost:8501`).

### Training, Evaluation & Testing Commands
```bash
python -m ml.train                 # Train 200-tree RF + save models/diagnogen_rf.joblib & model_card.json
python -m ml.experiments           # Run 7-model comparison & robustness study -> reports/results.json
python -m ml.eval_extractor        # Run NLP ablation & multilingual eval -> reports/extractor.json
python -m pytest -q --cov=app      # Run all 50 functional & non-functional tests
```

### Docker Compose (API + UI + Nginx)
```bash
DIAGNOGEN_JWT_SECRET="your-32-char-secret" docker compose up --build
```

---

## 9. Cloud Deployment Guide (Supabase + Render + Netlify)

1. **Database (Supabase)**:
   - Create a Supabase project and run `deploy/supabase_schema.sql` in the SQL Editor (or let `app/db.py` auto-create tables on startup).
   - Copy the **Session pooler** URI (`Connect → Direct → Session pooler`) for IPv4 compatibility.
2. **Backend API (Render)**:
   - Connect your GitHub repo (`Python 3` runtime or `deploy/Dockerfile.api`).
   - Build Command: `pip install -r requirements.txt`
   - Start Command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
   - Set environment variables: `DIAGNOGEN_DATABASE_URL` and `DIAGNOGEN_JWT_SECRET`.
3. **Frontend (Netlify)**:
   - Import the GitHub repo in Netlify (`netlify.toml` publishes `netlify/`).
   - Enter `https://<your-render-service>.onrender.com/api/v1` in the top-right API URL field (or set `AUTO_DEFAULT` in `netlify/index.html`).
