"""FR7: rule-based red-flag (emergency) detection. Runs independently of the ML model (defence in depth)."""
from __future__ import annotations
from app.services.knowledge import RED_FLAGS, SEVERITY_ESCALATION_SCORE, severity

def assess(symptoms: list[str]) -> dict:
    flags = [{"symptom": s, "reason": RED_FLAGS[s]} for s in symptoms if s in RED_FLAGS]
    score = sum(severity().get(s, 3) for s in symptoms)
    if flags:
        level = "emergency"
    elif score >= SEVERITY_ESCALATION_SCORE:
        level = "urgent"
    else:
        level = "routine"
    return {"level": level, "severity_score": score, "red_flags": flags}
