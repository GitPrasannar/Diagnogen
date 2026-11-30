"""E6: evaluate free-text symptom extraction (ablation) and end-to-end text-to-disease accuracy."""
from __future__ import annotations
import json, random
import numpy as np
from app.services.extractor import ALIASES, SymptomExtractor
from ml.data_prep import load_dedup, split_xy

TEMPLATES = ["I have {L}.", "I have been suffering from {L} for the past two days.", "{L}", "my son has {L} since yesterday",
             "Feeling {L} from morning", "symptoms: {L}", "for 3 days i am having {L}", "Doctor, I get {L} frequently"]
NEG_TEMPLATES = [" but no {n}", ". I do not have {n}", ", without {n}", ". no {n}"]

# Held-out, hand-written descriptions (phrasings written independently of the alias table).
HANDWRITTEN = [
    ("my skin is very itchy and there are red rashes on my arms", ["itching", "skin_rash"]),
    ("i keep sneezing and my nose is running, eyes watering too", ["continuous_sneezing", "runny_nose", "watering_from_eyes"]),
    ("burning sensation in chest after food and stomach ache", ["acidity", "stomach_pain"]),
    ("high fever with shivering and chills, also headache", ["high_fever", "shivering", "chills", "headache"]),
    ("i have fever but no cough", ["high_fever"]),
    ("pain behind my eyes, joint pain and red spots over body", ["pain_behind_the_eyes", "joint_pain", "red_spots_over_body"]),
    ("vomitting and loose motions since night, feeling dehydrated", ["vomiting", "diarrhoea", "dehydration"]),
    ("yellow eyes, dark urine and no appetite", ["yellowing_of_eyes", "dark_urine", "loss_of_appetite"]),
    ("chest pain with sweating and breathlessness", ["chest_pain", "sweating", "breathlessness"]),
    ("frequent urination, always hungry and blurred vision", ["polyuria", "excessive_hunger", "blurred_and_distorted_vision"]),
    ("neck pain and dizziness, back pain as well", ["neck_pain", "dizziness", "back_pain"]),
    ("the room is spinning, i feel nauseous and lose balance", ["spinning_movements", "nausea", "loss_of_balance"]),
    ("burning while urinating and smelly urine, bladder discomfort", ["burning_micturition", "foul_smell_of_urine", "bladder_discomfort"]),
    ("pimples with pus and blackheads on face", ["pus_filled_pimples", "blackheads"]),
    ("cough with mucus, high fever, breathlessness and chest pain", ["cough", "phlegm", "high_fever", "breathlessness", "chest_pain"]),
    ("tiredness, weight gain, feeling cold and puffy face", ["fatigue", "weight_gain", "chills", "puffy_face_and_eyes"]),
    ("i dont have a headache, only stomach pain and acidity", ["stomach_pain", "acidity"]),
    ("swollen legs and prominent veins on calf, painful walking", ["swollen_legs", "prominent_veins_on_calf", "painful_walking"]),
    ("knee pain and hip joint pain, joints are swollen and stiff", ["knee_pain", "hip_joint_pain", "swelling_joints"]),
    ("constipation, pain during bowel movements and blood in stool", ["constipation", "pain_during_bowel_movements", "bloody_stool"]),
    ("anxiety, sweating, fast heart rate and slurred speech", ["anxiety", "sweating", "fast_heart_rate", "slurred_speech"]),
    ("skin rash and blisters, mild fever, no itching", ["skin_rash", "blister", "mild_fever"]),
    ("fatigue and weight loss with restlessness and lethargy", ["fatigue", "weight_loss", "restlessness", "lethargy"]),
    ("headache, nausea, blurred vision and acidity", ["headache", "nausea", "blurred_and_distorted_vision", "acidity"]),
    ("throat irritation, congestion and sinus pressure", ["throat_irritation", "congestion", "sinus_pressure"]),
    ("muscle pain, high fever and diarrhoea", ["muscle_pain", "high_fever", "diarrhoea"]),
    ("weakness of one body side and altered sensorium", ["weakness_of_one_body_side", "altered_sensorium"]),
    ("silver like dusting on skin, small dents in nails", ["silver_like_dusting", "small_dents_in_nails"]),
    ("red sore around nose with yellow crust ooze", ["red_sore_around_nose", "yellow_crust_ooze"]),
    ("loss of smell, cough, fatigue but no fever", ["loss_of_smell", "cough", "fatigue"]),
]

MULTILINGUAL_HANDWRITTEN = [
    ("मुझे बुखार और सिरदर्द है लेकिन खांसी नहीं है", ["high_fever", "headache"]),
    ("mujhe bukhar aur sir dard hai lekin khansi nahi", ["high_fever", "headache"]),
    ("ನನಗೆ ಜ್ವರ ಮತ್ತು ತಲೆನೋವು ಇದೆ ಆದರೆ ಕೆಮ್ಮು ಇಲ್ಲ", ["high_fever", "headache"]),
    ("nanage jvara matthu tale novu ide aadare kemmu illa", ["high_fever", "headache"]),
    ("எனக்கு காய்ச்சல் மற்றும் தலைவலி உள்ளது ஆனால் இருமல் இல்லை", ["high_fever", "headache"]),
    ("నాకు జ్వరం మరియు తలనొప్పి ఉంది కానీ దగ్గు లేదు", ["high_fever", "headache"]),
    ("എനിക്ക് പനി ഉണ്ട് പക്ഷേ ചുമ ഇല്ല", ["high_fever"]),
    ("আমার জ্বর এবং মাথাব্যথা আছে কিন্তু কাশি নেই", ["high_fever", "headache"]),
    ("मला ताप आणि डोकेदुखी आहे पण खोकला नाही", ["high_fever", "headache"]),
    ("tengo fiebre y dolor de cabeza pero sin tos", ["high_fever", "headache"]),
    ("j'ai de la fièvre et mal de tête sans toux", ["high_fever", "headache"]),
]

def typo(word, rng):
    if len(word) < 6: return word
    i = rng.randrange(1, len(word) - 2)
    return word[:i] + word[i + 1] + word[i] + word[i + 2:]

def synth_corpus(n=600, seed=11):
    rng = random.Random(seed)
    df = load_dedup(); X, y = split_xy(df); cols = list(X.columns)
    rev = {}
    for k, v in ALIASES.items(): rev.setdefault(v, []).append(k)
    out = []
    for _ in range(n):
        r = rng.randrange(len(df)); on = [cols[i] for i in np.flatnonzero(X.values[r])]
        pick = rng.sample(on, k=min(len(on), rng.randint(2, 5)))
        phrases = []
        for s in pick:
            p = rng.choice(rev[s]) if s in rev and rng.random() < 0.5 else s.replace("_", " ")
            if rng.random() < 0.15:
                ws = p.split(); j = rng.randrange(len(ws)); ws[j] = typo(ws[j], rng); p = " ".join(ws)
            phrases.append(p)
        L = ", ".join(phrases[:-1]) + " and " + phrases[-1] if len(phrases) > 1 else phrases[0]
        text = rng.choice(TEMPLATES).format(L=L); neg = None
        if rng.random() < 0.3:
            cand = [c for c in cols if c not in on]; neg = rng.choice(cand)
            text += rng.choice(NEG_TEMPLATES).format(n=neg.replace("_", " "))
        out.append({"text": text, "gold": pick, "disease": y.iloc[r], "negated": neg})
    return out

def prf(ex, corpus):
    tp = fp = fn = 0
    for c in corpus:
        p, g = set(ex.extract(c["text"]).symptoms), set(c["gold"])
        tp += len(p & g); fp += len(p - g); fn += len(g - p)
    P = tp / (tp + fp) if tp + fp else 0; R = tp / (tp + fn); return round(P, 4), round(R, 4), round(2 * P * R / (P + R), 4)

def main():
    df = load_dedup(); X, _ = split_xy(df); vocab = list(X.columns)
    corpus = synth_corpus(); hand = [{"text": t, "gold": g} for t, g in HANDWRITTEN]
    configs = {
        "Exact keyword match": dict(use_aliases=False, use_fuzzy=False, use_negation=False),
        "+ Lay-term aliases": dict(use_aliases=True, use_fuzzy=False, use_negation=False),
        "+ Fuzzy matching": dict(use_aliases=True, use_fuzzy=True, use_negation=False),
        "+ Negation scoping (full)": dict(use_aliases=True, use_fuzzy=True, use_negation=True),
    }
    res = {"synthetic_n": len(corpus), "handwritten_n": len(hand), "ablation": {}}
    for name, cfg in configs.items():
        ex = SymptomExtractor(vocab, **cfg)
        res["ablation"][name] = {"synthetic": prf(ex, corpus), "handwritten": prf(ex, hand)}
        print(name, res["ablation"][name])
    neg_cases = [c for c in corpus if c["negated"]]
    ex = SymptomExtractor(vocab)
    res["negation_cases"] = len(neg_cases)
    res["negation_leak_rate_full"] = round(np.mean([c["negated"] in ex.extract(c["text"]).symptoms for c in neg_cases]), 4)
    ex0 = SymptomExtractor(vocab, use_negation=False)
    res["negation_leak_rate_without_scoping"] = round(np.mean([c["negated"] in ex0.extract(c["text"]).symptoms for c in neg_cases]), 4)
    # end-to-end: text -> extraction -> production model (note: partial symptom mentions, 2-5 per text)
    from app.services.predictor import Predictor
    pr = Predictor(); hit1 = hit3 = 0
    for c in corpus:
        out = pr.predict(ex.extract(c["text"]).symptoms)
        names = [t["disease"] for t in out["top_k"]]
        hit1 += names[0] == c["disease"]; hit3 += c["disease"] in names
    res["end_to_end_top1"] = round(hit1 / len(corpus), 4); res["end_to_end_top3"] = round(hit3 / len(corpus), 4)
    import timeit
    res["extract_ms"] = round(timeit.timeit(lambda: ex.extract(corpus[0]["text"]), number=200) / 200 * 1000, 3)
    multi = [{"text": t, "gold": g} for t, g in MULTILINGUAL_HANDWRITTEN]
    res["multilingual_handwritten_n"] = len(multi)
    res["multilingual_prf"] = prf(ex, multi)
    print({k: v for k, v in res.items() if k != "ablation"})
    json.dump(res, open("reports/extractor.json", "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    json.dump(corpus[:15], open("reports/corpus_sample.json", "w"), indent=1)

if __name__ == "__main__":
    main()
