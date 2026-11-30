"""Deep symptom analysis, per-symptom severity breakdown, disease explainability, and follow-up suggestions."""
from __future__ import annotations
from app.services.knowledge import RED_FLAGS, severity
from app.services.translations import tr_disease, tr_symptom


def analyze(
    symptoms: list[str],
    negated: list[str],
    prediction: dict,
    disease_profiles: dict[str, dict[str, float]],
    extraction_meta: dict | None = None,
) -> dict:
    """Compute per-symptom severity, disease-profile match/missing overlap, and discriminating follow-up symptoms."""
    meta = extraction_meta or {}
    lang = meta.get("language", "en")
    sev_map = severity()
    symptom_breakdown = [
        {
            "id": s,
            "label": tr_symptom(s, lang),
            "severity_weight": sev_map.get(s, 3),
            "is_red_flag": s in RED_FLAGS,
            "red_flag_reason": RED_FLAGS.get(s),
        }
        for s in symptoms
    ]
    symptom_breakdown.sort(key=lambda item: (item["is_red_flag"], item["severity_weight"]), reverse=True)

    sym_set = set(symptoms)
    neg_set = set(negated)
    top_diseases = [item["disease"] for item in prediction.get("top_k", [])]

    explanations = []
    candidate_scores: dict[str, tuple[float, list[str]]] = {}
    for item in prediction.get("top_k", []):
        disease = item["disease"]
        profile = disease_profiles.get(disease, {})
        matched = sorted([s for s in symptoms if s in profile], key=lambda s: profile[s], reverse=True)
        missing = [
            s for s, freq in profile.items()
            if freq >= 0.4 and s not in sym_set and s not in neg_set
        ][:5]
        total_weight = sum(profile.values()) or 1.0
        coverage = round(sum(profile.get(s, 0.0) for s in matched) / total_weight, 3)
        explanations.append({
            "disease": disease,
            "disease_display": tr_disease(disease, lang),
            "probability": item["probability"],
            "matched_symptoms": [{"id": s, "label": tr_symptom(s, lang), "frequency": profile[s]} for s in matched],
            "missing_hallmarks": [{"id": s, "label": tr_symptom(s, lang), "frequency": profile[s]} for s in missing],
            "profile_coverage": coverage,
        })

    # Score unasked symptoms by how well they differentiate among the top-k candidate diseases.
    all_candidates = set()
    for d in top_diseases:
        all_candidates.update(disease_profiles.get(d, {}).keys())
    for s in all_candidates - sym_set - neg_set:
        freqs = [disease_profiles.get(d, {}).get(s, 0.0) for d in top_diseases]
        if not freqs:
            continue
        max_f, min_f = max(freqs), min(freqs)
        disc_score = (max_f - min_f) * max_f if len(freqs) > 1 else max_f
        if max_f >= 0.3:
            assoc = [d for d in top_diseases if disease_profiles.get(d, {}).get(s, 0.0) >= 0.3]
            candidate_scores[s] = (disc_score, assoc)

    top_follow_ups = sorted(candidate_scores.items(), key=lambda kv: kv[1][0], reverse=True)[:5]
    follow_ups = [
        {"id": s, "label": tr_symptom(s, lang), "associated_with": [tr_disease(d, lang) for d in assoc]}
        for s, (_, assoc) in top_follow_ups
    ]

    return {
        "language": lang,
        "negated_labels": [tr_symptom(s, lang) for s in negated],
        "durations": meta.get("durations", []),
        "intensities": meta.get("intensities", []),
        "symptom_breakdown": symptom_breakdown,
        "disease_explanations": explanations,
        "follow_up_symptoms": follow_ups,
    }
