"""DiagnoGen web interface (Streamlit). Talks to the FastAPI service over REST."""
import os
import requests
import streamlit as st

API = os.getenv("DIAGNOGEN_API", "http://127.0.0.1:8000/api/v1")
st.set_page_config(page_title="DiagnoGen", page_icon="🩺", layout="wide")
st.markdown("""<style>
.block-container{padding-top:1.4rem;max-width:1220px}
.dg-card{border:1px solid #e3e6ee;border-radius:10px;padding:15px 18px;background:#fff;color:#1f2937;margin-bottom:12px}
.dg-card b{color:#111827}
.dg-emg{background:#fdecec;border:1px solid #f3b5b5;color:#8a1c1c;border-radius:10px;padding:14px 18px;font-weight:600}
.dg-urg{background:#fff7ed;border:1px solid #fed7aa;color:#9a3412;border-radius:10px;padding:14px 18px;font-weight:600}
.dg-ok{background:#eaf3fe;border:1px solid #b9d6f7;color:#103d73;border-radius:10px;padding:14px 18px;font-weight:600}
.dg-muted{color:#6b7280;font-size:0.86rem}
.dg-pill{display:inline-block;padding:2px 8px;border-radius:999px;font-size:0.8rem;margin:2px 4px 2px 0;background:#eef2ff;color:#1e40af}
.dg-pill-red{background:#fee2e2;color:#991b1b;font-weight:600}
</style>""", unsafe_allow_html=True)


def call(method, path, quiet=False, **kw):
    h = {"Authorization": f"Bearer {st.session_state['token']}"} if st.session_state.get("token") else {}
    try:
        r = requests.request(method, f"{API}{path}", headers=h, timeout=10, **kw)
    except requests.RequestException:
        if not quiet:
            st.error("The DiagnoGen backend service is not reachable right now. Start it with `python run_app.py`.")
        return None
    if r.status_code >= 400:
        if not quiet:
            st.warning(r.json().get("detail", "Request failed") if r.headers.get("content-type", "").startswith("application/json") else "Request failed")
        return None
    return r.json() if r.content else {}


health = call("get", "/health", quiet=True)
st.title("🩺 DiagnoGen")
st.caption("Multilingual AI-based disease prediction, deep symptom analysis & healthcare guidance · preliminary decision support, not a medical diagnosis")

if not health:
    st.error("⚠️ Backend API is offline. Run `python run_app.py` (or `uvicorn app.main:app --host 0.0.0.0 --port 8000`) to start the backend.")

if not st.session_state.get("token"):
    t1, t2 = st.tabs(["Log in", "Create account"])
    with t1, st.form("login"):
        e = st.text_input("Email", placeholder="demo@diagnogen.in")
        p = st.text_input("Password", type="password", placeholder="Demo@2026")
        st.caption("Demo account: `demo@diagnogen.in` / `Demo@2026` · Admin: `admin@diagnogen.in` / `Admin@2026`")
        if st.form_submit_button("Log in", type="primary"):
            j = call("post", "/auth/login", json={"email": e, "password": p})
            if j:
                st.session_state.update(token=j["access_token"], name=j["full_name"], role=j["role"])
                st.rerun()
    with t2, st.form("reg"):
        n = st.text_input("Full name")
        e = st.text_input("Email ")
        p = st.text_input("Password (min 8, letters + digits)", type="password")
        if st.form_submit_button("Create account") and call("post", "/auth/register", json={"email": e, "full_name": n, "password": p}):
            st.success("Account created. Please log in.")
    st.stop()

with st.sidebar:
    st.markdown(f"**{st.session_state['name']}**  \n<span class='dg-muted'>{st.session_state['role']}</span>", unsafe_allow_html=True)
    if health:
        st.success(f"Backend online · `{health['model_version']}`")
    else:
        st.error("Backend offline")
    page = st.radio("Navigate", ["Check symptoms", "My history"] + (["Model admin"] if st.session_state["role"] == "admin" else []))
    if st.button("Log out"):
        st.session_state.clear()
        st.rerun()

if page == "Check symptoms":
    cat = call("get", "/symptoms") or {"symptoms": []}
    langs_resp = call("get", "/languages", quiet=True) or {"languages": []}
    labels = {s["label"]: s["id"] for s in cat["symptoms"]}
    id_to_label = {s["id"]: s["label"] for s in cat["symptoms"]}
    lang_options = {"auto": "Auto-detect language"} | {l["code"]: f"{l['name']} ({l['native']})" for l in langs_resp["languages"]}

    c1, c2 = st.columns([3, 2])
    with c1:
        lang_code = st.selectbox("Input & guidance language", list(lang_options), format_func=lambda k: lang_options[k])
        text = st.text_area(
            "Describe how you feel (any supported language or code-mixed, e.g. English, Hindi/Hinglish, Kannada, Tamil, Telugu, Spanish, French)",
            value=st.session_state.get("demo_text", ""),
            height=110,
            placeholder="e.g. मुझे तेज बुखार और सिरदर्द है लेकिन खांसी नहीं है / I have high fever with chills, headache but no cough",
        )
    with c2:
        picked = st.multiselect("Or pick symptoms from the 131-symptom list", list(labels), default=st.session_state.get("demo_pick", []))

    if st.button("Analyse symptoms", type="primary") or st.session_state.pop("reanalyse", False):
        st.session_state["demo_text"] = text
        st.session_state["demo_pick"] = picked
        res = call("post", "/predict", json={"text": text or None, "symptoms": [labels[x] for x in picked], "language": lang_code})
        if res:
            st.session_state["last_result"] = res
        else:
            st.session_state.pop("last_result", None)

    res = st.session_state.get("last_result")
    if res:
        pred, tri, g = res["prediction"], res["triage"], res["guidance"]
        analysis = res.get("analysis", {})
        ui = g.get("ui", {})
        lang_cur = analysis.get("language", "en")
        banner_cls = "dg-emg" if tri["level"] == "emergency" else ("dg-urg" if tri["level"] == "urgent" else "dg-ok")
        st.markdown(f"<div class='{banner_cls}'>{g['headline']}</div>", unsafe_allow_html=True)
        st.write("")

        a, b = st.columns([3, 2])
        with a:
            title_lbl = ui.get("possible_conditions", "Possible conditions") if pred["abstained"] else ui.get("most_likely", "Most likely conditions")
            st.markdown(f"<div class='dg-card'><b>{title_lbl}</b>", unsafe_allow_html=True)
            exp_map = {e["disease"]: e.get("disease_display", e["disease"]) for e in analysis.get("disease_explanations", [])}
            for t in pred["top_k"]:
                d_name = exp_map.get(t["disease"], t["disease"])
                st.progress(min(1.0, t["probability"]), text=f"{d_name} — {t['probability']*100:.1f}%")
            conf_lbl = ui.get("confidence", "Confidence")
            conf_val = g.get("confidence_display", pred["confidence_band"])
            lang_lbl = ui.get("language", "Language")
            st.markdown(
                f"<span class='dg-muted'>{conf_lbl}: {conf_val} · {lang_lbl}: {lang_cur} · "
                f"model {pred['model_version']} · {pred['inference_ms']} ms</span></div>",
                unsafe_allow_html=True,
            )

            if analysis.get("disease_explanations"):
                with st.expander(ui.get("explainability", "Deep Explainability"), expanded=True):
                    for exp in analysis["disease_explanations"]:
                        matched_str = ", ".join(f"{m['label']} ({int(m['frequency']*100)}%)" for m in exp["matched_symptoms"]) or ui.get("none", "None")
                        missing_str = ", ".join(m["label"] for m in exp["missing_hallmarks"]) or ui.get("none", "None")
                        st.markdown(
                            f"**{exp.get('disease_display', exp['disease'])}** ({exp['probability']*100:.1f}% · {ui.get('profile_coverage', 'coverage')} {exp['profile_coverage']*100:.0f}%)  \n"
                            f"- **{ui.get('matched_symptoms', 'Matched symptoms')}:** {matched_str}  \n"
                            f"- **{ui.get('missing_hallmarks', 'Missing hallmark symptoms')}:** {missing_str}"
                        )

            if analysis.get("follow_up_symptoms"):
                st.markdown(f"<div class='dg-card'><b>{ui.get('refine_analysis', 'Refine analysis')}</b></div>", unsafe_allow_html=True)
                fcols = st.columns(min(3, len(analysis["follow_up_symptoms"])))
                for idx, fu in enumerate(analysis["follow_up_symptoms"]):
                    with fcols[idx % len(fcols)]:
                        lbl = id_to_label.get(fu["id"], fu["label"])
                        if st.button(f"+ {fu['label']}", key=f"fu_{fu['id']}", help=f"{', '.join(fu['associated_with'])}"):
                            cur_pick = list(st.session_state.get("demo_pick", []))
                            if lbl not in cur_pick:
                                cur_pick.append(lbl)
                            st.session_state["demo_pick"] = cur_pick
                            st.session_state["reanalyse"] = True
                            st.rerun()

            if g["about"]:
                st.markdown(f"<div class='dg-card'><b>{ui.get('about', 'About')} — {g.get('top_disease_display', pred['top_k'][0]['disease'])}</b><br>{g['about']}</div>", unsafe_allow_html=True)

        with b:
            pills = []
            for item in analysis.get("symptom_breakdown", []):
                cls = "dg-pill dg-pill-red" if item["is_red_flag"] else "dg-pill"
                flag_txt = " [RED FLAG]" if item["is_red_flag"] else ""
                pills.append(f"<span class='{cls}'>{item['label']} ({item['severity_weight']}/7){flag_txt}</span>")
            neg = ", ".join(analysis.get("negated_labels") or [s.replace("_", " ") for s in res["extraction"]["negated"]]) or ui.get("none", "none")
            dur = ", ".join(analysis.get("durations", [])) or ui.get("not_specified", "not specified")
            inten = ", ".join(analysis.get("intensities", [])) or ui.get("not_specified", "not specified")
            st.markdown(
                f"<div class='dg-card'><b>{ui.get('symptom_analysis', 'Symptom Analysis')}</b><br>{''.join(pills)}<br><br>"
                f"<span class='dg-muted'>{ui.get('ruled_out', 'Ruled out')}: {neg}<br>"
                f"{ui.get('duration', 'Duration')}: {dur} · {ui.get('intensity', 'Intensity')}: {inten}</span></div>",
                unsafe_allow_html=True,
            )
            st.markdown(
                f"<div class='dg-card'><b>{ui.get('triage', 'Triage')}</b><br>{ui.get('level', 'Level')}: <b>{g.get('triage_display', tri['level'].upper())}</b> · {ui.get('severity_score', 'severity score')} {tri['severity_score']}<br>"
                f"<b>{ui.get('suggested_specialist', 'Suggested specialist')}:</b> {g.get('specialist_display', g['specialist'])}</div>",
                unsafe_allow_html=True,
            )
            if g["precautions"]:
                st.markdown(f"<div class='dg-card'><b>{ui.get('precautions', 'Precautions')}</b><br>" + "<br>".join("• " + p for p in g["precautions"]) + "</div>", unsafe_allow_html=True)

        st.caption(g["disclaimer"])

elif page == "My history":
    items = (call("get", "/history", params={"limit": 50}) or {"items": []})["items"]
    if not items:
        st.info("No saved checks yet.")
    else:
        st.dataframe(
            [
                {
                    "ID": i["prediction_id"],
                    "Date (UTC)": i["created_at"],
                    "Top prediction": i["top_disease"],
                    "Confidence": f"{i['confidence']*100:.0f}%",
                    "Triage": i["triage_level"],
                    "Symptoms": ", ".join(s.replace("_", " ") for s in i["symptoms"]),
                }
                for i in items
            ],
            use_container_width=True,
            hide_index=True,
        )
        del_id = st.selectbox("Select record ID to delete", [i["prediction_id"] for i in items])
        if st.button("Delete selected record"):
            if call("delete", f"/history/{del_id}") is not None:
                st.success(f"Deleted record #{del_id}")
                st.rerun()

else:
    card = call("get", "/admin/model")
    if card:
        m1, m2, m3, m4 = st.columns(4)
        m1.metric("Model version", card["version"])
        m2.metric("Diseases", card["n_classes"])
        m3.metric("Symptoms", card["n_features"])
        m4.metric("CV accuracy", f"{card['cv_accuracy']*100:.1f}%")
        st.json(card)
        if st.button("Retrain and activate new version"):
            j = call("post", "/admin/retrain")
            if j:
                st.success(f"Activated {j['version']}")
