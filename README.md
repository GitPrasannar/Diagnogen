# DiagnoGen – AI-Based Disease Prediction and Healthcare Guidance System (Phase-2)

Department of Computer Science and Engineering, Nitte Meenakshi Institute of Technology.
Team: Tushaar Sharma (1NT23CS257), Prasanna (1NT24CS411), Sanjay S (1NT23CS211). Guide: Dr. P Ramesh Naidu, Professor.

## Quick start
```bash
pip install -r requirements.txt
python -m ml.train                 # trains + registers rf-2.0.0 (models/)
python -m ml.experiments           # model comparison + robustness study -> reports/results.json
python -m ml.eval_extractor        # NLP extraction ablation -> reports/extractor.json
python -m pytest -q --cov=app      # 44 automated test cases (TC-FR-*, TC-NFR-*)
uvicorn app.main:app --port 8000   # REST API, docs at /docs
DIAGNOGEN_API=http://localhost:8000/api/v1 streamlit run frontend/streamlit_app.py
```
Docker: `DIAGNOGEN_JWT_SECRET=... docker compose up --build`

## Layout
app/ (FastAPI service, services/: extractor, predictor, triage, guidance, knowledge) · ml/ (data prep, augmentation, training, experiments) ·
frontend/ (Streamlit) · tests/ · data/ (public symptom–disease corpus) · models/ · reports/ · deploy/ · .github/workflows/

DiagnoGen is educational decision support and not a medical device.
