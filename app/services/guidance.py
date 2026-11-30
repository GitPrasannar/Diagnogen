"""FR8: knowledge-grounded healthcare guidance with mandatory safety disclaimer."""
from __future__ import annotations
from app.services.knowledge import SPECIALIST, descriptions, precautions
from app.services.multilingual import localize_guidance
from app.services.translations import get_ui, tr_confidence, tr_disease, tr_specialist, tr_triage

DISCLAIMER = ("DiagnoGen provides preliminary, educational decision support only. It is not a medical diagnosis. "
              "Please consult a registered medical practitioner for confirmation and treatment.")

def build(prediction: dict, triage: dict, lang: str = "en") -> dict:
    top = prediction["top_k"][0]["disease"]
    specialist = SPECIALIST.get(top, "General Physician")
    top_display = tr_disease(top, lang)
    spec_display = tr_specialist(specialist, lang)
    headline, disclaimer = localize_guidance(triage["level"], top_display, spec_display, prediction["abstained"], lang)
    return {
        "headline": headline,
        "about": descriptions().get(top, ""),
        "precautions": precautions().get(top, []),
        "specialist": specialist,
        "specialist_display": spec_display,
        "top_disease_display": top_display,
        "triage_display": tr_triage(triage["level"], lang),
        "confidence_display": tr_confidence(prediction["confidence_band"], lang),
        "ui": get_ui(lang),
        "disclaimer": disclaimer,
        "language": lang,
    }
