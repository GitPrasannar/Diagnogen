"""Functional test cases. Test names carry the TC IDs used in the synopsis (Section 5)."""
import time, jwt
from app.config import JWT_SECRET

# FR1 - registration and authentication
def test_TC_FR1_01_register_valid(client):
    r = client.post("/api/v1/auth/register", json={"email": "new@test.in", "full_name": "Asha", "password": "Health123"})
    assert r.status_code == 201
def test_TC_FR1_02_register_duplicate(client):
    client.post("/api/v1/auth/register", json={"email": "dup@test.in", "full_name": "A B", "password": "Health123"})
    assert client.post("/api/v1/auth/register", json={"email": "dup@test.in", "full_name": "A B", "password": "Health123"}).status_code == 409
def test_TC_FR1_03_weak_password_rejected(client):
    assert client.post("/api/v1/auth/register", json={"email": "w@test.in", "full_name": "A B", "password": "short"}).status_code == 422
def test_TC_FR1_04_login_valid_returns_jwt(client, token):
    assert jwt.decode(token, JWT_SECRET, algorithms=["HS256"])["role"] == "user"
def test_TC_FR1_05_login_wrong_password(client):
    assert client.post("/api/v1/auth/login", json={"email": "user1@test.in", "password": "wrong999"}).status_code == 401

# FR2 / FR3 - symptom input and validation
def test_TC_FR2_01_free_text_accepted(client, H):
    assert client.post("/api/v1/predict", json={"text": "fever, cough and headache"}, headers=H).status_code == 200
def test_TC_FR2_02_checklist_accepted(client, H):
    r = client.post("/api/v1/predict", json={"symptoms": ["itching", "skin_rash", "nodal_skin_eruptions"]}, headers=H)
    assert r.status_code == 200 and r.json()["symptoms"][0] == "itching"
def test_TC_FR2_03_symptom_catalogue(client):
    assert len(client.get("/api/v1/symptoms").json()["symptoms"]) == 131
def test_TC_FR3_01_empty_input_rejected(client, H):
    assert client.post("/api/v1/predict", json={"text": "   "}, headers=H).status_code == 422
def test_TC_FR3_02_too_long_rejected(client, H):
    assert client.post("/api/v1/predict", json={"text": "a" * 1001}, headers=H).status_code == 422
def test_TC_FR3_03_gibberish_rejected(client, H):
    r = client.post("/api/v1/predict", json={"text": "qwerty zxcvb lorem"}, headers=H)
    assert r.status_code == 422 and "No recognisable" in r.json()["detail"]
def test_TC_FR3_04_unknown_symptom_id(client, H):
    assert client.post("/api/v1/predict", json={"symptoms": ["flying"]}, headers=H).status_code == 422

# FR4 - NLP extraction
def test_TC_FR4_01_lay_terms_mapped(client, H):
    s = client.post("/api/v1/predict", json={"text": "throwing up and loose motions, feeling tired"}, headers=H).json()["symptoms"]
    assert {"vomiting", "diarrhoea", "fatigue"} <= set(s)
def test_TC_FR4_02_misspelling_tolerated(client, H):
    assert "headache" in client.post("/api/v1/predict", json={"text": "headahce and vomitting"}, headers=H).json()["symptoms"]
def test_TC_FR4_03_negation_excluded(client, H):
    j = client.post("/api/v1/predict", json={"text": "high fever and headache but no cough"}, headers=H).json()
    assert "cough" not in j["symptoms"] and "cough" in j["extraction"]["negated"]

# FR5 / FR6 - prediction, ranking and confidence
def test_TC_FR5_01_known_profile_predicted(client, H):
    j = client.post("/api/v1/predict", json={"symptoms": ["itching", "skin_rash", "nodal_skin_eruptions", "dischromic_patches"]}, headers=H).json()
    assert j["prediction"]["top_k"][0]["disease"] == "Fungal infection"
def test_TC_FR5_02_top3_ranked(client, H):
    t = client.post("/api/v1/predict", json={"text": "fever, chills, vomiting, sweating, headache"}, headers=H).json()["prediction"]["top_k"]
    assert len(t) == 3 and t[0]["probability"] >= t[1]["probability"] >= t[2]["probability"]
def test_TC_FR5_03_deterministic(client, H):
    a = client.post("/api/v1/predict", json={"text": "joint pain, vomiting, fatigue, high fever"}, headers=H).json()["prediction"]["top_k"]
    b = client.post("/api/v1/predict", json={"text": "joint pain, vomiting, fatigue, high fever"}, headers=H).json()["prediction"]["top_k"]
    assert a == b
def test_TC_FR6_01_confidence_range(client, H):
    p = client.post("/api/v1/predict", json={"text": "cough and high fever"}, headers=H).json()["prediction"]
    assert 0 <= p["confidence"] <= 1 and p["confidence_band"] in {"high", "moderate", "low"}
def test_TC_FR6_02_single_symptom_abstains(client, H):
    p = client.post("/api/v1/predict", json={"text": "headache"}, headers=H).json()["prediction"]
    assert p["abstained"] is True and p["confidence"] < 0.5
    f = client.post("/api/v1/predict", json={"text": "high fever"}, headers=H).json()["prediction"]
    assert f["abstained"] is True and f["confidence"] < 0.5

# FR7 - emergency red flags
def test_TC_FR7_01_chest_pain_emergency(client, H):
    j = client.post("/api/v1/predict", json={"text": "chest pain, sweating and breathlessness"}, headers=H).json()
    assert j["triage"]["level"] == "emergency" and "emergency" in j["guidance"]["headline"].lower()
def test_TC_FR7_02_stroke_signs_emergency(client, H):
    j = client.post("/api/v1/predict", json={"symptoms": ["slurred_speech", "weakness_of_one_body_side"]}, headers=H).json()
    assert j["triage"]["level"] == "emergency"
def test_TC_FR7_03_routine_no_alert(client, H):
    assert client.post("/api/v1/predict", json={"text": "sneezing and runny nose"}, headers=H).json()["triage"]["level"] == "routine"

# FR8 - guidance
def test_TC_FR8_01_guidance_complete(client, H):
    g = client.post("/api/v1/predict", json={"symptoms": ["itching", "skin_rash", "nodal_skin_eruptions"]}, headers=H).json()["guidance"]
    assert g["about"] and len(g["precautions"]) >= 3 and g["specialist"] == "Dermatologist"
def test_TC_FR8_02_disclaimer_always_present(client, H):
    for t in ["fever and cough", "chest pain", "headache"]:
        assert "not a medical diagnosis" in client.post("/api/v1/predict", json={"text": t}, headers=H).json()["guidance"]["disclaimer"]

# FR9 - result payload for dashboard
def test_TC_FR9_01_result_contract(client, H):
    j = client.post("/api/v1/predict", json={"text": "fever and cough"}, headers=H).json()
    assert {"symptoms", "prediction", "triage", "guidance", "prediction_id"} <= set(j)

# FR10 - history
def test_TC_FR10_01_history_saved(client, H):
    pid = client.post("/api/v1/predict", json={"text": "acidity and stomach pain"}, headers=H).json()["prediction_id"]
    assert client.get("/api/v1/history", headers=H).json()["items"][0]["prediction_id"] == pid
def test_TC_FR10_02_history_isolation(client, H):
    client.post("/api/v1/auth/register", json={"email": "other@test.in", "full_name": "Other", "password": "Other1234"})
    t = client.post("/api/v1/auth/login", json={"email": "other@test.in", "password": "Other1234"}).json()["access_token"]
    assert client.get("/api/v1/history", headers={"Authorization": f"Bearer {t}"}).json()["items"] == []
def test_TC_FR10_03_history_delete(client, H):
    pid = client.post("/api/v1/predict", json={"text": "cough and fever"}, headers=H).json()["prediction_id"]
    assert client.delete(f"/api/v1/history/{pid}", headers=H).status_code == 204
    assert client.delete(f"/api/v1/history/{pid}", headers=H).status_code == 404

# FR11 - admin model management
def test_TC_FR11_01_admin_model_card(client, AH):
    assert client.get("/api/v1/admin/model", headers=AH).json()["n_classes"] == 41
def test_TC_FR11_02_non_admin_forbidden(client, H):
    assert client.get("/api/v1/admin/model", headers=H).status_code == 403
def test_TC_FR11_03_retrain_versioned(client, AH):
    r = client.post("/api/v1/admin/retrain", headers=AH)
    assert r.status_code == 200 and r.json()["cv_accuracy"] >= 0.95
    assert client.get("/api/v1/health").json()["model_version"] == r.json()["version"]

# FR12 - multilingual extraction and deep symptom analysis
def test_TC_FR12_01_languages_endpoint(client):
    langs = client.get("/api/v1/languages").json()["languages"]
    assert len(langs) >= 10 and any(l["code"] == "hi" for l in langs) and any(l["code"] == "kn" for l in langs)

def test_TC_FR12_02_multilingual_extraction_and_negation(client, H):
    cases = [
        ("मुझे बुखार और सिरदर्द है लेकिन खांसी नहीं है", "hi", {"high_fever", "headache"}, "cough"),
        ("ನನಗೆ ಜ್ವರ ಮತ್ತು ತಲೆನೋವು ಇದೆ ಆದರೆ ಕೆಮ್ಮು ಇಲ್ಲ", "kn", {"high_fever", "headache"}, "cough"),
        ("tengo fiebre y dolor de cabeza pero sin tos", "es", {"high_fever", "headache"}, "cough"),
        ("j'ai de la fièvre et mal de tête sans toux", "fr", {"high_fever", "headache"}, "cough"),
        ("mujhe bukhar aur sir dard hai lekin khansi nahi", "hi", {"high_fever", "headache"}, "cough"),
        ("nanage sheeta ide", "kn", {"runny_nose"}, None),
    ]
    for txt, exp_lang, exp_pos, exp_neg in cases:
        j = client.post("/api/v1/predict", json={"text": txt}, headers=H).json()
        assert exp_pos <= set(j["symptoms"])
        if exp_neg:
            assert exp_neg in j["extraction"]["negated"] and exp_neg not in j["symptoms"]
        assert j["analysis"]["language"] == exp_lang

def test_TC_FR12_03_deep_analysis_and_history_detail(client, H):
    j = client.post("/api/v1/predict", json={"text": "severe high fever and headache for 3 days"}, headers=H).json()
    an = j["analysis"]
    assert "3 days" in an["durations"] and "severe" in an["intensities"]
    assert len(an["symptom_breakdown"]) >= 2 and an["symptom_breakdown"][0]["severity_weight"] >= 1
    assert len(an["disease_explanations"]) == 3 and len(an["follow_up_symptoms"]) >= 1
    detail = client.get(f"/api/v1/history/{j['prediction_id']}", headers=H).json()
    assert detail["prediction_id"] == j["prediction_id"] and "analysis" in detail
