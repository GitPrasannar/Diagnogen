"""FR4: multilingual free-text symptom extraction, normalisation, and modifier parsing.

Pipeline: Unicode-safe normalisation -> language detection -> clause segmentation ->
lexicon lookup over 1-4 word n-grams (canonical + English lay aliases + 10-language aliases) ->
fuzzy matching for misspellings -> NegEx-style multilingual negation scoping -> duration & intensity extraction.
"""
from __future__ import annotations
import re
from dataclasses import dataclass, field
from rapidfuzz import fuzz, process
from app.services.multilingual import (
    MULTILINGUAL_ALIASES,
    MULTILINGUAL_NEGATION_CUES,
    MULTILINGUAL_TERMINATORS,
    POST_NEGATION_CUES,
    PRE_NEGATION_CUES,
    detect_language,
)

# Lay-language aliases mapped to canonical dataset symptoms (curated by the team).
ALIASES: dict[str, str] = {
    "not feeling well": "malaise", "feeling sick": "malaise", "feeling weak": "fatigue", "body heat": "high_fever", "heating my body": "high_fever", "body is heating": "high_fever", "body is hot": "high_fever", "hot body": "high_fever", "body feels hot": "high_fever", "feeling hot": "high_fever",
    "fever": "high_fever", "high temperature": "high_fever", "feverish": "high_fever", "temperature": "high_fever",
    "slight fever": "mild_fever", "low grade fever": "mild_fever", "mild temperature": "mild_fever",
    "throwing up": "vomiting", "vomit": "vomiting", "puking": "vomiting", "threw up": "vomiting",
    "feel like vomiting": "nausea", "queasy": "nausea", "nauseous": "nausea",
    "tired": "fatigue", "tiredness": "fatigue", "exhausted": "fatigue", "weakness": "fatigue", "no energy": "lethargy",
    "head ache": "headache", "head pain": "headache", "head is paining": "headache",
    "loose motion": "diarrhoea", "loose motions": "diarrhoea", "diarrhea": "diarrhoea", "watery stool": "diarrhoea",
    "stomach ache": "stomach_pain", "tummy ache": "stomach_pain", "stomach pain": "stomach_pain",
    "belly ache": "belly_pain", "abdomen pain": "abdominal_pain", "pain in abdomen": "abdominal_pain",
    "short of breath": "breathlessness", "shortness of breath": "breathlessness", "difficulty breathing": "breathlessness",
    "breathing problem": "breathlessness", "cant breathe": "breathlessness", "can not breathe": "breathlessness",
    "chest ache": "chest_pain", "pain in chest": "chest_pain", "chest tightness": "chest_pain",
    "itchy": "itching", "itchiness": "itching", "scratching": "itching",
    "rash": "skin_rash", "rashes": "skin_rash", "red patches on skin": "skin_rash",
    "sneezing": "continuous_sneezing", "keep sneezing": "continuous_sneezing",
    "shaking": "shivering", "shivers": "shivering", "feeling cold": "chills",
    "joint ache": "joint_pain", "pain in joints": "joint_pain", "aching joints": "joint_pain",
    "heartburn": "acidity", "acid reflux": "acidity", "burning in chest": "acidity",
    "burning urination": "burning_micturition", "burning while urinating": "burning_micturition", "pain while peeing": "burning_micturition",
    "losing weight": "weight_loss", "lost weight": "weight_loss", "gaining weight": "weight_gain",
    "anxious": "anxiety", "nervous": "anxiety", "worried": "anxiety",
    "restless": "restlessness", "cough": "cough", "coughing": "cough",
    "yellow skin": "yellowish_skin", "yellow eyes": "yellowing_of_eyes", "eyes are yellow": "yellowing_of_eyes",
    "dark pee": "dark_urine", "not hungry": "loss_of_appetite", "no appetite": "loss_of_appetite", "dont feel like eating": "loss_of_appetite",
    "pain behind eyes": "pain_behind_the_eyes", "backache": "back_pain", "back ache": "back_pain", "lower back pain": "back_pain",
    "cannot pass stool": "constipation", "constipated": "constipation",
    "swollen glands": "swelled_lymph_nodes", "swollen lymph nodes": "swelled_lymph_nodes",
    "unwell": "malaise", "feeling unwell": "malaise", "blurry vision": "blurred_and_distorted_vision", "blurred vision": "blurred_and_distorted_vision",
    "mucus": "phlegm", "sore throat": "throat_irritation", "throat pain": "throat_irritation", "scratchy throat": "throat_irritation",
    "red eyes": "redness_of_eyes", "pink eyes": "redness_of_eyes", "blocked nose": "congestion", "stuffy nose": "congestion",
    "runny nose": "runny_nose", "nose is running": "runny_nose", "racing heart": "fast_heart_rate", "heart racing": "fast_heart_rate",
    "rapid heartbeat": "fast_heart_rate", "dizzy": "dizziness", "light headed": "dizziness", "lightheaded": "dizziness",
    "muscle cramps": "cramps", "bruises": "bruising", "overweight": "obesity", "swollen legs": "swollen_legs", "puffy face": "puffy_face_and_eyes",
    "always hungry": "excessive_hunger", "very hungry": "excessive_hunger", "slurring": "slurred_speech", "stiff neck": "stiff_neck",
    "neck stiffness": "stiff_neck", "room spinning": "spinning_movements", "spinning": "spinning_movements", "losing balance": "loss_of_balance",
    "one side weak": "weakness_of_one_body_side", "cannot smell": "loss_of_smell", "smelly urine": "foul_smell_of_urine",
    "frequent urination": "polyuria", "urinating often": "polyuria", "peeing a lot": "polyuria", "gas": "passage_of_gases", "bloating": "distention_of_abdomen",
    "sad": "depression", "depressed": "depression", "irritable": "irritability", "body ache": "muscle_pain", "body pain": "muscle_pain",
    "muscle ache": "muscle_pain", "confused": "altered_sensorium", "confusion": "altered_sensorium", "red spots": "red_spots_over_body",
    "irregular periods": "abnormal_menstruation", "watery eyes": "watering_from_eyes", "eyes watering": "watering_from_eyes",
    "cannot concentrate": "lack_of_concentration", "unconscious": "coma", "passed out": "coma", "blood in stool": "bloody_stool",
    "coughing blood": "blood_in_sputum", "blood in cough": "blood_in_sputum", "palpitation": "palpitations", "pimples": "pus_filled_pimples",
    "peeling skin": "skin_peeling", "blisters": "blister", "sweaty": "sweating", "sweating a lot": "sweating", "dehydrated": "dehydration",
    "knee ache": "knee_pain", "hip pain": "hip_joint_pain", "weak muscles": "muscle_weakness", "swollen joints": "swelling_joints",
    "pain while walking": "painful_walking", "mood changes": "mood_swings", "cold hands": "cold_hands_and_feets",
    "thyroid swelling": "enlarged_thyroid", "drinks alcohol": "history_of_alcohol_consumption", "alcohol": "history_of_alcohol_consumption",
}

NEGATION_CUES = MULTILINGUAL_NEGATION_CUES
NEGATION_WINDOW = 3  # tokens before a symptom that a negation cue can cover
EDGE_STOP = {"no", "not", "without", "never", "nor", "and", "or", "but", "i", "im", "have", "has", "had", "a", "an", "the",
             "my", "from", "since", "with", "am", "is", "are", "feeling", "having", "also", "very", "some",
             "nahi", "illa", "illai", "ledu", "sin", "pas", "sans", "con", "avec", "de", "la", "el", "en"}
TERMINATORS = MULTILINGUAL_TERMINATORS

DURATION_RE = re.compile(
    r"\b(?:for\s+(?:the\s+past\s+)?(\d+\s+(?:day|days|week|weeks|month|months|hour|hours))|"
    r"since\s+(yesterday|morning|night|last\s+night|\d+\s+(?:day|days|week|weeks))|"
    r"(\d+\s+(?:दिन|दिनों|हफ्ते|सप्ताह|ಮೂರು|ದಿನ|ವಾರ|நாள்|நாள்கள்|రోజులు|días|dias|semaines|jours)))\b",
    re.IGNORECASE,
)
INTENSITY_WORDS: dict[str, str] = {
    "severe": "severe", "extreme": "severe", "intense": "severe", "unbearable": "severe",
    "high": "severe", "acute": "severe", "तेज": "severe", "तीव्र": "severe", "ತೀವ್ರ": "severe", "fuerte": "severe", "forte": "severe",
    "moderate": "moderate", "significant": "moderate", "persistent": "moderate",
    "mild": "mild", "slight": "mild", "light": "mild", "low": "mild", "हल्का": "mild", "ಸ್ವಲ್ಪ": "mild", "leve": "mild", "légère": "mild",
}

def _norm(text: str) -> str:
    text = text.lower().replace("’", "'").replace("'", "")
    # Preserve ASCII, Latin-extended (Spanish/French accents), and Indic Unicode blocks (including matras/virama).
    text = re.sub(r"[^a-z0-9\u00c0-\u024f\u0900-\u0d7f\s,;.!?।॥]", " ", text)
    return re.sub(r"\s+", " ", text).strip()

@dataclass
class Extraction:
    symptoms: list[str] = field(default_factory=list)
    negated: list[str] = field(default_factory=list)
    unmatched_tokens: list[str] = field(default_factory=list)
    matches: list[dict] = field(default_factory=list)
    language: str = "en"
    durations: list[str] = field(default_factory=list)
    intensities: list[str] = field(default_factory=list)

class SymptomExtractor:
    def __init__(self, vocabulary: list[str], fuzzy_threshold: int = 85, use_fuzzy: bool = True, use_negation: bool = True,
                 use_aliases: bool = True, use_multilingual: bool = True):
        self.vocabulary = list(vocabulary)
        self.lexicon: dict[str, str] = {}
        for s in self.vocabulary:
            self.lexicon[_norm(s.replace("_", " "))] = s
        if use_aliases:
            for k, v in ALIASES.items():
                if v in self.vocabulary:
                    self.lexicon.setdefault(_norm(k), v)
        if use_multilingual:
            for k, v in MULTILINGUAL_ALIASES.items():
                if v in self.vocabulary:
                    self.lexicon.setdefault(_norm(k), v)
        self.keys = list(self.lexicon)
        self.fuzzy_threshold, self.use_fuzzy, self.use_negation = fuzzy_threshold, use_fuzzy, use_negation

    def _negated(self, tokens: list[str], start: int, end: int, used: list[bool] | None = None) -> bool:
        if not self.use_negation:
            return False
        # Pre-nominal negation lookback (English, Spanish, French, etc.: "no cough", "sin tos")
        lo = start
        for i in range(start - 1, max(-1, start - 1 - NEGATION_WINDOW - 2), -1):
            if tokens[i] in TERMINATORS and i < start - 1:
                break
            lo = i
        pre_window = " ".join(t for k, t in enumerate(tokens[lo:start], lo) if not (used and used[k]))
        if any(re.search(rf"(^|\s){re.escape(c)}(\s|$)", pre_window) for c in PRE_NEGATION_CUES):
            return True
        # Post-nominal negation lookahead (SOV Indian languages: "खांसी नहीं है", "ಕೆಮ್ಮು ಇಲ್ಲ", "khansi nahi")
        hi = end
        for i in range(end, min(len(tokens), end + NEGATION_WINDOW)):
            if tokens[i] in TERMINATORS:
                break
            hi = i + 1
        post_window = " ".join(t for k, t in enumerate(tokens[end:hi], end) if not (used and used[k]))
        return any(re.search(rf"(^|\s){re.escape(c)}(\s|$)", post_window) for c in POST_NEGATION_CUES)

    def extract(self, text: str, language: str | None = None) -> Extraction:
        detected = language if language and language != "auto" else detect_language(text)
        normed = _norm(text)
        durations = [next(g for g in m.groups() if g) for m in DURATION_RE.finditer(normed)]
        intensities = list(dict.fromkeys(INTENSITY_WORDS[t] for t in normed.split() if t in INTENSITY_WORDS))
        out = Extraction(language=detected, durations=durations, intensities=intensities)
        pos, neg = [], []
        for clause in re.split(r"[,;.!?।॥]| but | however | पर | लेकिन | ಆದರೆ | ஆனால் | కానీ | pero | mais ", normed):
            tokens = clause.split()
            used = [False] * len(tokens)
            for n in (4, 3, 2, 1):
                for i in range(len(tokens) - n + 1):
                    if any(used[i:i + n]):
                        continue
                    gram = " ".join(tokens[i:i + n])
                    hit, score = self.lexicon.get(gram), 100
                    if hit is None and self.use_fuzzy and len(gram) >= 5 and tokens[i] not in EDGE_STOP and tokens[i + n - 1] not in EDGE_STOP:
                        m = process.extractOne(gram, self.keys, scorer=fuzz.ratio, score_cutoff=self.fuzzy_threshold)
                        if m:
                            hit, score = self.lexicon[m[0]], int(m[1])
                    if hit:
                        for j in range(i, i + n):
                            used[j] = True
                        is_neg = self._negated(tokens, i, i + n, used)
                        (neg if is_neg else pos).append(hit)
                        out.matches.append({"phrase": gram, "symptom": hit, "score": score, "negated": is_neg})
            out.unmatched_tokens += [t for t, u in zip(tokens, used) if not u]
        out.symptoms = list(dict.fromkeys(s for s in pos if s not in neg))
        out.negated = list(dict.fromkeys(neg))
        return out
