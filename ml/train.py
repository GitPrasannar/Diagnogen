"""Train and register the production Random Forest model (FR11 uses this for retraining)."""
from __future__ import annotations
import hashlib, json, time
from datetime import datetime, timezone
import joblib
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.metrics import accuracy_score, f1_score
from ml.data_prep import load_dedup, split_xy
from ml.augment import augment
from app.services.predictor import MODEL_DIR

RF_PARAMS = dict(n_estimators=200, max_depth=24, max_features="sqrt", min_samples_leaf=1, class_weight="balanced", random_state=42, n_jobs=-1)

def train(version: str | None = None) -> dict:
    df = load_dedup()
    X, y = split_xy(df)
    cv = StratifiedKFold(5, shuffle=True, random_state=42)
    pred = cross_val_predict(RandomForestClassifier(**RF_PARAMS), X, y, cv=cv)
    t0 = time.perf_counter()
    Xa, ya = augment(X.values.astype("int8"), y.values, copies=30, max_frac=0.65, seed=42)
    model = RandomForestClassifier(**RF_PARAMS).fit(Xa, ya)
    train_s = time.perf_counter() - t0
    # Compute canonical symptom frequencies per disease for explainability & follow-up recommendations.
    disease_profiles: dict[str, dict[str, float]] = {}
    for disease, grp in df.groupby("prognosis"):
        freq = grp.drop(columns=["prognosis"]).mean().sort_values(ascending=False)
        disease_profiles[str(disease)] = {str(s): round(float(v), 3) for s, v in freq.items() if v > 0}
    MODEL_DIR.mkdir(exist_ok=True)
    joblib.dump({"model": model, "features": list(X.columns), "disease_profiles": disease_profiles},
                MODEL_DIR / "diagnogen_rf.joblib", compress=3)
    card = {
        "version": version or datetime.now(timezone.utc).strftime("rf-%Y%m%d-%H%M"),
        "algorithm": "RandomForestClassifier (200 trees) + symptom-dropout augmentation (30 copies, 0-65%)", "params": {k: v for k, v in RF_PARAMS.items() if k != "n_jobs"},
        "n_profiles": int(len(df)), "n_training_rows_after_augmentation": int(len(ya)), "n_features": int(X.shape[1]), "n_classes": int(y.nunique()),
        "cv_accuracy": round(accuracy_score(y, pred), 4), "cv_macro_f1": round(f1_score(y, pred, average="macro"), 4),
        "train_seconds": round(train_s, 3), "abstain_threshold": 0.40,
        "data_sha256": hashlib.sha256(df.to_csv(index=False).encode()).hexdigest()[:16],
        "trained_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    (MODEL_DIR / "model_card.json").write_text(json.dumps(card, indent=2))
    return card

if __name__ == "__main__":
    print(json.dumps(train("rf-2.0.0"), indent=2))
