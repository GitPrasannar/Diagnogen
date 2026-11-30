import json, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family": "Arial", "font.size": 11, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.edgecolor": "#555", "axes.titleweight": "bold", "axes.titlesize": 12.5, "savefig.dpi": 220})
R = json.load(open("/data/diagnogen/reports/results.json")); E = json.load(open("/data/diagnogen/reports/extractor.json"))
N = json.load(open("/data/diagnogen/reports/nfr_results.json"))
NAVY, BLUE, AMB, RED, GRY = "#002060", "#2E5AAC", "#E0A100", "#B42318", "#9AA3B5"
lv = ["0.0","0.1","0.2","0.3","0.4","0.5","0.6","0.7"]; xs = [int(float(l)*100) for l in lv]
style = {"DiagnoGen RF + dropout aug.": (NAVY, "-", 3.0, "o"), "Random Forest": (BLUE, "--", 1.8, "s"), "KNN (k=5)": (AMB, "-.", 1.6, "^"),
         "Logistic Regression": ("#5B8C5A", ":", 1.8, "D"), "Naive Bayes": ("#8E6BB8", "--", 1.4, "v"), "SVM (linear)": ("#C0504D", ":", 1.4, "x"),
         "Decision Tree": (GRY, "-", 1.2, ".")}
fig, axs = plt.subplots(1, 2, figsize=(11, 4.2))
for k, metric in enumerate(["top1", "top3"]):
    ax = axs[k]
    for m, (c, ls, lw, mk) in style.items():
        ax.plot(xs, [R["robustness"][m][l][metric]*100 for l in lv], color=c, ls=ls, lw=lw, marker=mk, ms=5, label=m)
    ax.set_xlabel("Symptoms hidden from each test profile (%)"); ax.set_ylabel(("Top-1" if k == 0 else "Top-3") + " accuracy (%)")
    ax.set_title(("(a) Top-1" if k == 0 else "(b) Top-3") + " accuracy vs. incomplete reporting"); ax.grid(alpha=.25); ax.set_ylim(15 if k == 0 else 20, 101)
axs[0].legend(fontsize=8.5, frameon=False, loc="lower left")
plt.tight_layout(); plt.savefig("ch_robustness.png"); plt.close()

# bar comparison at 0/30/50/60
fig, ax = plt.subplots(figsize=(10, 4.0)); ms = ["Naive Bayes","Logistic Regression","Decision Tree","KNN (k=5)","SVM (linear)","Random Forest","DiagnoGen RF + dropout aug."]
w = 0.2; cols = ["#C9D3EA", "#7E96CF", BLUE, NAVY]
for i, l in enumerate(["0.0", "0.3", "0.5", "0.6"]):
    v = [R["robustness"][m][l]["top1"]*100 for m in ms]; ax.bar(np.arange(len(ms)) + (i-1.5)*w, v, w, color=cols[i], label=f"{int(float(l)*100)}% hidden")
ax.set_xticks(range(len(ms))); ax.set_xticklabels(["Naive\nBayes","Logistic\nRegression","Decision\nTree","KNN\n(k=5)","SVM\n(linear)","Random\nForest","DiagnoGen\nRF + aug."])
ax.set_ylabel("Top-1 accuracy (%)"); ax.set_ylim(0, 105); ax.legend(ncol=4, frameon=False, fontsize=9, loc="upper left"); ax.grid(axis="y", alpha=.25)
ax.set_title("Classifier comparison under increasing symptom omission (15-fold repeated CV)")
plt.tight_layout(); plt.savefig("ch_models.png"); plt.close()

# extractor ablation
ab = E["ablation"]; names = list(ab); fig, ax = plt.subplots(figsize=(8.6, 3.8))
x = np.arange(len(names)); ax.bar(x-0.18, [ab[n]["synthetic"][2]*100 for n in names], 0.36, color=BLUE, label=f"Synthetic corpus (n={E['synthetic_n']})")
ax.bar(x+0.18, [ab[n]["handwritten"][2]*100 for n in names], 0.36, color=AMB, label=f"Hand-written held-out (n={E['handwritten_n']})")
for i, n in enumerate(names):
    ax.text(i-0.18, ab[n]["synthetic"][2]*100+1, f"{ab[n]['synthetic'][2]*100:.1f}", ha="center", fontsize=9)
    ax.text(i+0.18, ab[n]["handwritten"][2]*100+1, f"{ab[n]['handwritten'][2]*100:.1f}", ha="center", fontsize=9)
ax.set_xticks(x); ax.set_xticklabels(["Exact\nkeyword", "+ Lay-term\naliases", "+ Fuzzy\nmatching", "+ Negation\nscoping (full)"])
ax.set_ylim(50, 106); ax.set_ylabel("Micro F1-score (%)"); ax.legend(frameon=False, fontsize=9, loc="upper left"); ax.grid(axis="y", alpha=.25)
ax.set_title("Ablation of the symptom-extraction pipeline"); plt.tight_layout(); plt.savefig("ch_extractor.png"); plt.close()

# coverage vs accuracy + reliability
cur = R["abstention_at_60pct_missing"]; cal = R["calibration_at_60pct_missing"]
fig, axs = plt.subplots(1, 2, figsize=(10.5, 3.9))
ax = axs[0]; th = [c["threshold"] for c in cur]
ax.plot(th, [c["coverage"]*100 for c in cur], color=BLUE, marker="o", label="Coverage (answered)")
ax.plot(th, [c["selective_accuracy"]*100 for c in cur], color=NAVY, marker="s", lw=2.4, label="Accuracy on answered cases")
ax.axvline(0.40, color=RED, ls="--", lw=1.2); ax.text(0.41, 80, "deployed\nthreshold 0.40", color=RED, fontsize=9)
ax.set_xlabel("Confidence threshold"); ax.set_ylabel("%"); ax.set_ylim(72, 101); ax.grid(alpha=.25); ax.legend(frameon=False, fontsize=9, loc="lower left")
ax.set_title("(a) Selective prediction at 60% symptoms hidden")
ax = axs[1]; b = cal["bins"]; cc = [x["conf"] for x in b]; aa = [x["acc"] for x in b]
ax.plot([0, 1], [0, 1], color=GRY, ls="--", lw=1); ax.plot(cc, aa, color=NAVY, marker="o", lw=2)
for x in b: ax.text(x["conf"], x["acc"]-0.07, str(x["n"]), fontsize=7.5, ha="center", color="#555")
ax.set_xlabel("Mean predicted confidence"); ax.set_ylabel("Observed accuracy"); ax.set_xlim(0, 1); ax.set_ylim(0, 1.05); ax.grid(alpha=.25)
ax.set_title(f"(b) Reliability diagram (ECE = {cal['ece']:.3f})"); plt.tight_layout(); plt.savefig("ch_selective.png"); plt.close()

# confusion matrix
C = np.array(R["confusion_at_30pct_missing"]["matrix"], float); labs = R["confusion_at_30pct_missing"]["labels"]
Cn = C / C.sum(1, keepdims=True)
fig, ax = plt.subplots(figsize=(10, 9)); im = ax.imshow(Cn, cmap="Blues", vmin=0, vmax=1)
short = [l if len(l) < 24 else l[:22] + "…" for l in labs]
ax.set_xticks(range(len(labs))); ax.set_yticks(range(len(labs))); ax.set_xticklabels(short, rotation=90, fontsize=7); ax.set_yticklabels(short, fontsize=7)
ax.set_xlabel("Predicted disease"); ax.set_ylabel("True disease"); plt.colorbar(im, fraction=0.04, pad=0.02, label="Row-normalised rate")
ax.set_title("Confusion matrix of DiagnoGen RF at 30% symptoms hidden (15 folds × 10 draws)")
plt.tight_layout(); plt.savefig("ch_confusion.png"); plt.close()

# NFR dashboard
fig, axs = plt.subplots(1, 4, figsize=(12, 3.0))
items = [("API latency (ms)", [N["p50_ms"], N["p95_ms"]], ["p50", "p95"], 500, "target p95 < 500"),
         ("Throughput (req/s)", [N["throughput_rps"]], ["50 threads"], None, f"{N['concurrent_requests']} requests · {N['errors']} errors"),
         ("Service memory (MB)", [N["service_peak_rss_mb"]], ["peak RSS"], 512, "target < 512"),
         ("Robustness checks", [N["fuzz_5xx"], 100*N["red_flag_recall"]], ["5xx in 1000\nfuzz inputs", "red-flag\nrecall %"], None, "")]
for ax, (t, v, l, tgt, note) in zip(axs, items):
    ax.bar(l, v, color=[NAVY, BLUE][:len(v)], width=0.55)
    for i, val in enumerate(v): ax.text(i, val * 1.02 + 0.5, f"{val:g}", ha="center", fontsize=10, fontweight="bold")
    if tgt: ax.axhline(tgt, color=RED, ls="--", lw=1.2)
    ax.set_title(t, fontsize=11); ax.set_xlabel(note, fontsize=8.5, color="#555"); ax.grid(axis="y", alpha=.25)
    ax.set_ylim(0, (tgt or max(v)) * 1.18 + 1)
plt.tight_layout(); plt.savefig("ch_nfr.png"); plt.close()

# dataset audit
fig, axs = plt.subplots(1, 2, figsize=(10, 3.4))
ax = axs[0]; ax.bar(["Raw rows", "Unique profiles"], [R["data"]["raw_rows"], R["data"]["unique_profiles"]], color=[GRY, NAVY], width=0.5)
for i, v in enumerate([R["data"]["raw_rows"], R["data"]["unique_profiles"]]): ax.text(i, v + 80, f"{v:,}", ha="center", fontweight="bold")
ax.set_title(f"(a) {R['data']['duplicate_rate']*100:.1f}% of rows are exact duplicates"); ax.set_ylim(0, 5600); ax.grid(axis="y", alpha=.25)
from collections import Counter
import sys; sys.path.insert(0, "/data/diagnogen"); from ml.data_prep import load_dedup, split_xy
X, y = split_xy(load_dedup()); k = X.sum(1)
ax = axs[1]; ax.hist(k, bins=range(2, 19), color=BLUE, edgecolor="white"); ax.set_xlabel("Symptoms per unique profile"); ax.set_ylabel("Profiles")
ax.set_title(f"(b) Symptoms per profile (mean {k.mean():.2f})"); ax.grid(axis="y", alpha=.25)
plt.tight_layout(); plt.savefig("ch_data.png"); plt.close()

# sequence diagram
fig, ax = plt.subplots(figsize=(12, 6.6)); ax.axis("off")
parts = ["User", "Streamlit UI", "FastAPI", "NLP Extractor", "RF Predictor", "Triage", "Guidance", "Database"]
X = np.linspace(0.06, 0.94, len(parts))
for x, p in zip(X, parts):
    ax.add_patch(plt.Rectangle((x-0.055, 0.92), 0.11, 0.06, fc="#002060" if p != "User" else "#FFF4D6", ec="#002060", lw=1.2, transform=ax.transAxes))
    ax.text(x, 0.95, p, ha="center", va="center", color="white" if p != "User" else "#002060", fontsize=10, fontweight="bold", transform=ax.transAxes)
    ax.plot([x, x], [0.02, 0.92], color="#9AA3B5", ls="--", lw=1, transform=ax.transAxes)
msgs = [(0,1,"enter text / pick symptoms"),(1,2,"POST /api/v1/predict  (Bearer JWT)"),(2,2,"verify JWT · validate schema · rate limit"),
        (2,3,"extract(text)"),(3,2,"symptoms + negated list",True),(2,4,"predict(symptoms, k=3)"),(4,2,"top-3, confidence, abstained",True),
        (2,5,"assess(symptoms)"),(5,2,"level, severity, red flags",True),(2,6,"build(prediction, triage)"),(6,2,"headline, precautions, specialist",True),
        (2,7,"INSERT prediction (parameterised)"),(7,2,"prediction_id",True),(2,1,"200 OK  JSON result (≈14 ms p50)",True),(1,0,"alert banner · bars · guidance",True)]
y = 0.86
for m in msgs:
    a, b, t = m[0], m[1], m[2]; ret = len(m) > 3
    if a == b:
        ax.text(X[a]+0.012, y, t, fontsize=8.8, color="#B42318", transform=ax.transAxes, va="center",
                bbox=dict(boxstyle="round,pad=0.3", fc="#FDECEC", ec="#B42318", lw=0.8))
    else:
        ax.annotate("", xy=(X[b], y), xytext=(X[a], y), xycoords="axes fraction",
                    arrowprops=dict(arrowstyle="-|>", color="#44546A" if ret else "#002060", lw=1.3, ls="--" if ret else "-"))
        ax.text((X[a]+X[b])/2, y+0.012, t, ha="center", fontsize=8.8, color="#1d2433", transform=ax.transAxes)
    y -= 0.056
plt.tight_layout(); plt.savefig("ch_sequence.png"); plt.close()
print("ok")
