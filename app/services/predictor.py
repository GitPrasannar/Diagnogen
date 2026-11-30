"""FR5/FR6: disease prediction with ranked top-k output, calibrated confidence and abstention."""
from __future__ import annotations
import json, time
from pathlib import Path
import joblib, numpy as np

MODEL_DIR = Path(__file__).resolve().parents[2] / "models"

class Predictor:
    def __init__(self, model_dir: Path = MODEL_DIR):
        bundle = joblib.load(model_dir / "diagnogen_rf.joblib")
        self.model, self.features = bundle["model"], bundle["features"]
        self.disease_profiles: dict[str, dict[str, float]] = bundle.get("disease_profiles", {})
        self.model.n_jobs = 1  # single-threaded inference avoids pool start-up overhead per request
        self.meta = json.loads((model_dir / "model_card.json").read_text())
        self.threshold = float(self.meta.get("abstain_threshold", 0.40))
        self.index = {f: i for i, f in enumerate(self.features)}

    def vectorise(self, symptoms: list[str]) -> np.ndarray:
        x = np.zeros((1, len(self.features)), dtype=np.int8)
        for s in symptoms:
            if s in self.index:
                x[0, self.index[s]] = 1
        return x

    def predict(self, symptoms: list[str], k: int = 3) -> dict:
        t0 = time.perf_counter()
        known = [s for s in symptoms if s in self.index]
        if len(known) == 1 and self.disease_profiles:
            # A single generic symptom cannot uniquely identify a disease; rank by profile specificity.
            s = known[0]
            weights = {
                d: prof[s] / max(len(prof), 1)
                for d, prof in self.disease_profiles.items()
                if s in prof
            }
            total = sum(weights.values()) or 1.0
            ranked = sorted(weights.items(), key=lambda kv: kv[1], reverse=True)[:k]
            top = [{"disease": d, "probability": round(w / total, 4)} for d, w in ranked]
            if not top:
                top = [{"disease": str(self.model.classes_[0]), "probability": 0.0}]
        else:
            proba = self.model.predict_proba(self.vectorise(known))[0]
            order = np.argsort(proba)[::-1][:k]
            top = [{"disease": str(self.model.classes_[i]), "probability": round(float(proba[i]), 4)} for i in order]
        conf = top[0]["probability"]
        abstained = conf < self.threshold or len(known) < 2
        band = "low" if abstained else ("high" if conf >= 0.6 else "moderate" if conf >= self.threshold else "low")
        return {
            "top_k": top,
            "confidence": conf,
            "confidence_band": band,
            "abstained": abstained,
            "used_symptoms": known,
            "model_version": self.meta["version"],
            "inference_ms": round((time.perf_counter() - t0) * 1000, 2),
        }
