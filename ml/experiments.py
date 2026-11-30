"""Reproducible experiments reported in the synopsis and research paper. Writes reports/results.json."""
from __future__ import annotations
import json, time, warnings
import numpy as np
from sklearn.base import clone
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import BernoulliNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC
from sklearn.tree import DecisionTreeClassifier
from sklearn.model_selection import RepeatedStratifiedKFold, train_test_split
from sklearn.metrics import accuracy_score, f1_score, confusion_matrix
from ml.data_prep import load_raw, load_dedup, split_xy
from ml.augment import augment, drop_symptoms
from ml.train import RF_PARAMS
warnings.filterwarnings("ignore")

LEVELS = [0.0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7]
MODELS = {
    "Naive Bayes": BernoulliNB(alpha=0.5),
    "Logistic Regression": LogisticRegression(max_iter=2000, C=5.0),
    "Decision Tree": DecisionTreeClassifier(random_state=42),
    "KNN (k=5)": KNeighborsClassifier(5, metric="jaccard"),
    "SVM (linear)": SVC(kernel="linear", probability=True, random_state=42),
    "Random Forest": RandomForestClassifier(**RF_PARAMS),
    "DiagnoGen RF + dropout aug.": RandomForestClassifier(**RF_PARAMS),
}

def topk(model, X, y, k=3):
    P = model.predict_proba(X)
    idx = np.argsort(P, 1)[:, ::-1][:, :k]
    cls = model.classes_
    return np.mean([y[i] in cls[idx[i]] for i in range(len(y))]), P

def main():
    res = {}
    # E1 leakage audit
    raw = load_raw(); Xr, yr = split_xy(raw)
    Xa, Xb, ya, yb = train_test_split(Xr, yr, test_size=0.2, random_state=1, stratify=yr)
    overlap = len(set(map(tuple, Xb.values)) & set(map(tuple, Xa.values)))
    dd = load_dedup(); X, y = split_xy(dd); X = X.values.astype(np.int8); y = y.values
    res["data"] = {"raw_rows": int(len(raw)), "unique_profiles": int(len(dd)), "duplicate_rate": round(1 - len(dd) / len(raw), 4),
                   "n_symptoms": int(X.shape[1]), "n_diseases": int(len(set(y))),
                   "random_split_test_rows_seen_in_train": round(sum(tuple(r) in set(map(tuple, Xa.values)) for r in Xb.values) / len(Xb), 4),
                   "mean_symptoms_per_profile": round(float(X.sum(1).mean()), 2), "min_class_profiles": int(np.min(np.unique(y, return_counts=True)[1]))}
    cv = RepeatedStratifiedKFold(n_splits=5, n_repeats=3, random_state=42)
    rng = np.random.default_rng(2026)
    scores = {m: {lv: {"top1": [], "top3": [], "f1": []} for lv in LEVELS} for m in MODELS}
    timing = {m: {"fit_s": [], "infer_ms": []} for m in MODELS}
    abst = {"conf": [], "correct": []}; cm_true, cm_pred = [], []
    for fold, (tr, te) in enumerate(cv.split(X, y)):
        Xtr, ytr = X[tr], y[tr]
        Xaug, yaug = augment(Xtr, ytr, copies=20, max_frac=0.6, seed=fold)
        tests = {lv: (np.vstack([drop_symptoms(X[te], lv, rng) for _ in range(10)]), np.tile(y[te], 10)) for lv in LEVELS}
        for name, proto in MODELS.items():
            m = clone(proto); t0 = time.perf_counter()
            m.fit(*(Xaug, yaug) if "aug" in name else (Xtr, ytr)); timing[name]["fit_s"].append(time.perf_counter() - t0)
            for lv, (Xt, yt) in tests.items():
                t1 = time.perf_counter(); a3, P = topk(m, Xt, yt); dt = (time.perf_counter() - t1) / len(yt) * 1000
                pred = m.classes_[P.argmax(1)]
                scores[name][lv]["top1"].append(accuracy_score(yt, pred)); scores[name][lv]["top3"].append(a3)
                scores[name][lv]["f1"].append(f1_score(yt, pred, average="macro"))
                if lv == 0.0: timing[name]["infer_ms"].append(dt)
                if name.startswith("DiagnoGen") and lv == 0.6:
                    abst["conf"] += list(P.max(1)); abst["correct"] += list(pred == yt)
                if name.startswith("DiagnoGen") and lv == 0.3:
                    cm_true += list(yt); cm_pred += list(pred)
    res["robustness"] = {m: {str(lv): {k: round(float(np.mean(v)), 4) for k, v in d.items()} | {"top1_sd": round(float(np.std(d["top1"])), 4)}
                             for lv, d in s.items()} for m, s in scores.items()}
    res["timing"] = {m: {"fit_s": round(float(np.mean(t["fit_s"])), 3), "infer_ms_per_sample": round(float(np.mean(t["infer_ms"])), 4)} for m, t in timing.items()}
    conf, cor = np.array(abst["conf"]), np.array(abst["correct"])
    curve = []
    for th in [0.0, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.5, 0.6]:
        keep = conf >= th
        curve.append({"threshold": th, "coverage": round(float(keep.mean()), 4), "selective_accuracy": round(float(cor[keep].mean()) if keep.any() else 1.0, 4)})
    bins = np.linspace(0, 1, 11); ece = 0; rel = []
    for lo, hi in zip(bins[:-1], bins[1:]):
        b = (conf > lo) & (conf <= hi)
        if b.any():
            ece += b.mean() * abs(cor[b].mean() - conf[b].mean())
            rel.append({"bin": f"{lo:.1f}-{hi:.1f}", "n": int(b.sum()), "conf": round(float(conf[b].mean()), 3), "acc": round(float(cor[b].mean()), 3)})
    res["abstention_at_60pct_missing"] = curve; res["calibration_at_60pct_missing"] = {"ece": round(float(ece), 4), "bins": rel}
    labels = sorted(set(y)); cm = confusion_matrix(cm_true, cm_pred, labels=labels)
    res["confusion_at_30pct_missing"] = {"labels": labels, "matrix": cm.tolist()}
    pair = []
    off = cm.copy(); np.fill_diagonal(off, 0)
    for i, j in zip(*np.unravel_index(np.argsort(off, axis=None)[::-1][:8], off.shape)):
        pair.append({"true": labels[i], "pred": labels[j], "count": int(off[i, j]), "row_rate": round(float(off[i, j] / cm[i].sum()), 3)})
    res["top_confusions"] = pair
    import pathlib; pathlib.Path("reports").mkdir(exist_ok=True)
    pathlib.Path("reports/results.json").write_text(json.dumps(res, indent=1))
    for m in MODELS:
        print(f"{m:30s}", " ".join(f"{res['robustness'][m][str(l)]['top1']:.3f}/{res['robustness'][m][str(l)]['top3']:.3f}" for l in LEVELS), res["timing"][m])
    print(res["data"]); print(curve); print(res["calibration_at_60pct_missing"]["ece"]); print(pair[:5])

if __name__ == "__main__":
    main()
