"""Multilingual symptom lexicons, negation cues, script detection, and guidance localization.

Supports 10 languages (with native scripts and romanized/transliterated variants for Indian languages):
English (en), Hindi/Hinglish (hi), Kannada/Kanglish (kn), Tamil/Tanglish (ta), Telugu (te),
Malayalam (ml), Bengali (bn), Marathi (mr), Spanish (es), and French (fr).
"""
from __future__ import annotations
import re

SUPPORTED_LANGUAGES: dict[str, dict[str, str]] = {
    "en": {"name": "English", "native": "English", "script": "Latin"},
    "hi": {"name": "Hindi / Hinglish", "native": "हिन्दी", "script": "Devanagari / Latin"},
    "kn": {"name": "Kannada / Kanglish", "native": "ಕನ್ನಡ", "script": "Kannada / Latin"},
    "ta": {"name": "Tamil / Tanglish", "native": "தமிழ்", "script": "Tamil / Latin"},
    "te": {"name": "Telugu", "native": "తెలుగు", "script": "Telugu / Latin"},
    "ml": {"name": "Malayalam", "native": "മലയാളം", "script": "Malayalam / Latin"},
    "bn": {"name": "Bengali", "native": "বাংলা", "script": "Bengali / Latin"},
    "mr": {"name": "Marathi", "native": "मराठी", "script": "Devanagari / Latin"},
    "es": {"name": "Spanish", "native": "Español", "script": "Latin"},
    "fr": {"name": "French", "native": "Français", "script": "Latin"},
}

# Pre-nominal negation cues (SVO languages: English, Spanish, French — appear BEFORE the symptom).
PRE_NEGATION_CUES: tuple[str, ...] = (
    "no", "not", "without", "denies", "deny", "never", "dont have", "do not have", "free of", "absence of", "nor",
    "no tengo", "sin", "ningun", "ninguna", "ningún", "nunca", "tampoco",
    "pas de", "pas", "sans", "aucun", "aucune", "jamais", "ni",
    "बिना", "बगैर", "bina",
)

# Post-nominal negation cues (SOV Indian languages — appear AFTER the symptom).
POST_NEGATION_CUES: tuple[str, ...] = (
    "नहीं", "नही", "ना", "नाही", "नाहीये", "नाहीत", "शिवाय", "nahi", "nahin", "nhi", "naahi",
    "ಇಲ್ಲ", "ಇಲ್ಲದೆ", "ಬೇಡ", "illa", "illade",
    "இல்லை", "இல்லாமல்", "illai", "illaamal",
    "లేదు", "లేకుండా", "ledu", "lekunda",
    "ഇല്ല", "ഇല്ലാതെ", "illaathe",
    "নেই", "না", "ছাড়া", "nei", "chhara",
)

MULTILINGUAL_NEGATION_CUES: tuple[str, ...] = PRE_NEGATION_CUES + POST_NEGATION_CUES

MULTILINGUAL_TERMINATORS: set[str] = {
    "but", "however", "although", "though", "except", "yet", "and", "also", "plus",
    "पर", "लेकिन", "मगर", "किंतु", "और", "भी", "तथा", "आणि", "पण", "परंतु",
    "ಆದರೆ", "ಮತ್ತು", "ಹಾಗೂ",
    "ஆனால்", "மற்றும்",
    "కానీ", "మరియు",
    "പക്ഷേ", "എന്നാൽ", "കൂടാതെ",
    "কিন্তু", "এবং", "আর",
    "pero", "sin embargo", "aunque", "y", "también",
    "mais", "cependant", "toutefois", "et", "aussi",
    "lekin", "par", "aur", "aadare", "matthu", "aanaal", "kaani",
}

# Curated multilingual aliases mapped to canonical dataset symptom IDs.
MULTILINGUAL_ALIASES: dict[str, str] = {
    # --- Hindi (Devanagari) ---
    "बुखार": "high_fever", "तेज बुखार": "high_fever", "ज्वर": "high_fever", "हल्का बुखार": "mild_fever",
    "खांसी": "cough", "खाँसी": "cough", "जुकाम": "runny_nose", "सर्दी": "chills",
    "सिरदर्द": "headache", "सिर दर्द": "headache", "सर दर्द": "headache",
    "उल्टी": "vomiting", "मतली": "nausea", "जी मिचलाना": "nausea",
    "दस्त": "diarrhoea", "पतले दस्त": "diarrhoea", "पेचिश": "diarrhoea",
    "पेट दर्द": "stomach_pain", "पेट में दर्द": "stomach_pain", "कब्ज": "constipation", "गैस": "passage_of_gases",
    "सीने में दर्द": "chest_pain", "छाती में दर्द": "chest_pain",
    "सांस फूलना": "breathlessness", "सांस लेने में तकलीफ": "breathlessness", "दम घुटना": "breathlessness",
    "थकान": "fatigue", "कमजोरी": "fatigue", "सुस्ती": "lethargy",
    "ठंड लगना": "chills", "कंपकंपी": "shivering", "पसीना आना": "sweating", "पसीना": "sweating",
    "खुजली": "itching", "दाने": "skin_rash", "चकत्ते": "skin_rash", "लाल धब्बे": "red_spots_over_body",
    "जोड़ों में दर्द": "joint_pain", "कमर दर्द": "back_pain", "बदन दर्द": "muscle_pain", "मांसपेशियों में दर्द": "muscle_pain",
    "गले में खराश": "throat_irritation", "गला दर्द": "throat_irritation", "छींक आना": "continuous_sneezing",
    "नाक बहना": "runny_nose", "नाक बंद": "congestion", "चक्कर आना": "dizziness",
    "भूख न लगना": "loss_of_appetite", "एसिडिटी": "acidity", "जलन": "acidity",
    "पेशाब में जलन": "burning_micturition", "बार बार पेशाब": "polyuria", "पीला पेशाब": "dark_urine",
    "पीली आंखें": "yellowing_of_eyes", "पीलिया": "yellowish_skin", "धुंधला दिखना": "blurred_and_distorted_vision",
    "वजन घटना": "weight_loss", "वजन बढ़ना": "weight_gain", "घबराहट": "anxiety", "उदासी": "depression",
    "दिल की धड़कन तेज": "fast_heart_rate", "गर्दन में दर्द": "neck_pain", "घुटने में दर्द": "knee_pain",
    # --- Hinglish (Romanized Hindi) ---
    "bukhar": "high_fever", "tez bukhar": "high_fever", "halka bukhar": "mild_fever",
    "khansi": "cough", "khasi": "cough", "zukam": "runny_nose", "sardi": "chills",
    "sir dard": "headache", "sar dard": "headache", "sirdard": "headache",
    "ulti": "vomiting", "matli": "nausea", "dast": "diarrhoea", "pet dard": "stomach_pain",
    "seene mein dard": "chest_pain", "chhati mein dard": "chest_pain", "saans phoolna": "breathlessness",
    "thakan": "fatigue", "kamzori": "fatigue", "thand lagna": "chills", "kampkampi": "shivering",
    "pasina": "sweating", "khujli": "itching", "dane": "skin_rash",
    "jodon mein dard": "joint_pain", "kamar dard": "back_pain", "badan dard": "muscle_pain",
    "gale mein kharash": "throat_irritation", "chheenk": "continuous_sneezing", "chakkar": "dizziness",
    "bhookh nahi": "loss_of_appetite", "peshab mein jalan": "burning_micturition",

    # --- Kannada (Native Script) ---
    "ಜ್ವರ": "high_fever", "ತೀವ್ರ ಜ್ವರ": "high_fever", "ಸ್ವಲ್ಪ ಜ್ವರ": "mild_fever",
    "ಕೆಮ್ಮು": "cough", "ನೆಗಡಿ": "runny_nose", "ಶೀತ": "chills",
    "ತಲೆನೋವು": "headache", "ತಲೆ ನೋವು": "headache",
    "ವಾಂತಿ": "vomiting", "ವಾಂತಿ ಭಾವನೆ": "nausea", "ಬೇಧಿ": "diarrhoea", "ಭೇದಿ": "diarrhoea",
    "ಹೊಟ್ಟೆ ನೋವು": "stomach_pain", "ಮಲಬದ್ಧತೆ": "constipation",
    "ಎದೆ ನೋವು": "chest_pain", "ಉಸಿರಾಟದ ತೊಂದರೆ": "breathlessness", "ಉಸಿರು ಕಟ್ಟುವುದು": "breathlessness",
    "ಸುಸ್ತು": "fatigue", "ಆಯಾಸ": "fatigue", "ನಿಶ್ಯಕ್ತಿ": "fatigue",
    "ಚಳಿ": "chills", "ನಡುಕ": "shivering", "ಬೆವರು": "sweating",
    "ತುರಿಕೆ": "itching", "ಚರ್ಮದ ದದ್ದು": "skin_rash", "ದದ್ದು": "skin_rash",
    "ಕೀಲು ನೋವು": "joint_pain", "ಬೆನ್ನು ನೋವು": "back_pain", "ಮೈ ಕೈ ನೋವು": "muscle_pain",
    "ಗಂಟಲು ನೋವು": "throat_irritation", "ಸೀನು": "continuous_sneezing", "ತಲೆ ಸುತ್ತು": "dizziness",
    "ಹಸಿವಿಲ್ಲ": "loss_of_appetite", "ಕಣ್ಣು ಹಳದಿ": "yellowing_of_eyes", "ಮೂತ್ರ ಉರಿ": "burning_micturition",
    # --- Kanglish (Romanized Kannada) ---
    "jvara": "high_fever", "jwara": "high_fever", "theevra jwara": "high_fever", "jvara ide": "high_fever", "jwara ide": "high_fever",
    "swalpa jwara": "mild_fever", "manda jwara": "mild_fever",
    "kemmu": "cough", "kemmu ide": "cough", "kapha": "phlegm", "gantalu kapha": "phlegm",
    "sheeta": "runny_nose", "seeta": "runny_nose", "shita": "runny_nose", "sheeta ide": "runny_nose", "seeta ide": "runny_nose",
    "negadi": "runny_nose", "negadi ide": "runny_nose", "moogu soruvudu": "runny_nose", "moogu bandh": "congestion",
    "tale novu": "headache", "talenovu": "headache", "tale novu ide": "headache",
    "vaanti": "vomiting", "vaanti aagutide": "vomiting", "vaanti bhavane": "nausea", "okarike": "nausea",
    "bhedi": "diarrhoea", "loose motion": "diarrhoea", "hotte bhedi": "diarrhoea",
    "hotte novu": "stomach_pain", "hottenovu": "stomach_pain", "hotte uri": "acidity", "gastric": "acidity",
    "malabaddhate": "constipation",
    "ede novu": "chest_pain", "edenovu": "chest_pain", "usirata tondare": "breathlessness", "usiru kattuvudu": "breathlessness",
    "sustu": "fatigue", "ayasa": "fatigue", "aayasa": "fatigue", "nishakti": "fatigue",
    "chali": "chills", "chali aagutide": "chills", "naduka": "shivering", "bevaru": "sweating",
    "turike": "itching", "kajji": "itching", "daddu": "skin_rash", "charma daddu": "skin_rash",
    "keelu novu": "joint_pain", "bennu novu": "back_pain", "mai kai novu": "muscle_pain", "angai novu": "muscle_pain",
    "gantalu novu": "throat_irritation", "seenu": "continuous_sneezing", "seenuvudu": "continuous_sneezing",
    "tale suttu": "dizziness", "talesuttu": "dizziness", "tale suttutide": "dizziness",
    "hasivilla": "loss_of_appetite", "mootra uri": "burning_micturition", "kannu haladi": "yellowing_of_eyes",

    # --- Tamil (Native + Tanglish) ---
    "காய்ச்சல்": "high_fever", "இருமல்": "cough", "சளி": "phlegm", "மூக்கு ஒழுகுதல்": "runny_nose",
    "தலைவலி": "headache", "வாந்தி": "vomiting", "குமட்டல்": "nausea", "வயிற்றுப்போக்கு": "diarrhoea",
    "வயிற்று வலி": "stomach_pain", "மலச்சிக்கல்": "constipation",
    "நெஞ்சு வலி": "chest_pain", "மூச்சு திணறல்": "breathlessness", "சோர்வு": "fatigue", "பலவீனம்": "fatigue",
    "குளிர்": "chills", "நடுக்கம்": "shivering", "வியர்வை": "sweating",
    "அரிப்பு": "itching", "தோல் தடிப்பு": "skin_rash", "மூட்டு வலி": "joint_pain", "முதுகு வலி": "back_pain",
    "தொண்டை வலி": "throat_irritation", "தும்மல்": "continuous_sneezing", "தலைச்சுற்றல்": "dizziness",
    "kaichal": "high_fever", "irumal": "cough", "thalaivali": "headache", "vayitru vali": "stomach_pain",
    "nenju vali": "chest_pain", "moochu thinaral": "breathlessness", "sorvu": "fatigue",

    # --- Telugu (Native + Romanized) ---
    "జ్వరం": "high_fever", "దగ్గు": "cough", "జలుబు": "runny_nose", "తలనొప్పి": "headache",
    "వాంతులు": "vomiting", "వికారం": "nausea", "విరేచనాలు": "diarrhoea", "కడుపు నొప్పి": "stomach_pain",
    "ఛాతీ నొప్పి": "chest_pain", "శ్వాస ఆడకపోవడం": "breathlessness", "అలసట": "fatigue", "నీరసం": "fatigue",
    "చలి": "chills", "వణుకు": "shivering", "చెమటలు": "sweating",
    "దురద": "itching", "దద్దుర్లు": "skin_rash", "కీళ్ల నొప్పులు": "joint_pain", "నడుము నొప్పి": "back_pain",
    "గొంతు నొప్పి": "throat_irritation", "తుమ్ములు": "continuous_sneezing", "తలతిరగడం": "dizziness",
    "jwaram": "high_fever", "daggu": "cough", "talanoppi": "headache", "kadupu noppi": "stomach_pain",

    # --- Malayalam ---
    "പനി": "high_fever", "ചുമ": "cough", "ജലദോഷം": "runny_nose", "തലവേദന": "headache",
    "ഛർദ്ദി": "vomiting", "ഓക്കാനം": "nausea", "വയറിളക്കം": "diarrhoea", "വയറുവേദന": "stomach_pain",
    "നെഞ്ചുവേദന": "chest_pain", "ശ്വാസംമുട്ടൽ": "breathlessness", "ക്ഷീണം": "fatigue",
    "തണുപ്പ്": "chills", "വിറയൽ": "shivering", "വിയർപ്പ്": "sweating",
    "ചൊറിച്ചിൽ": "itching", "സന്ധിവേദന": "joint_pain", "നടുവേദന": "back_pain", "തൊണ്ടവേദന": "throat_irritation",

    # --- Bengali ---
    "জ্বর": "high_fever", "কাশি": "cough", "সর্দি": "runny_nose", "মাথাব্যথা": "headache",
    "বমি": "vomiting", "বমি ভাব": "nausea", "ডায়রিয়া": "diarrhoea", "পেট ব্যথা": "stomach_pain",
    "বুকে ব্যথা": "chest_pain", "শ্বাসকষ্ট": "breathlessness", "ক্লান্তি": "fatigue", "দুর্বলতা": "fatigue",
    "শীত": "chills", "কাঁপুনি": "shivering", "ঘাম": "sweating",
    "চুলকানি": "itching", "ফুসকুড়ি": "skin_rash", "গাঁটে ব্যথা": "joint_pain", "কোমর ব্যথা": "back_pain",
    "গলা ব্যথা": "throat_irritation", "মাথা ঘোরা": "dizziness",

    # --- Marathi ---
    "ताप": "high_fever", "खोकला": "cough", "सर्दी": "runny_nose", "डोकेदुखी": "headache",
    "उलट्या": "vomiting", "मळमळ": "nausea", "जुलाब": "diarrhoea", "पोटदुखी": "stomach_pain",
    "छातीत दुखणे": "chest_pain", "श्वास लागणे": "breathlessness", "थकवा": "fatigue", "अशक्तपणा": "fatigue",
    "थंडी": "chills", "हुडहुडी": "shivering", "घाम येणे": "sweating",
    "खाज": "itching", "पुरळ": "skin_rash", "सांधेदुखी": "joint_pain", "पाठदुखी": "back_pain",
    "घसा दुखणे": "throat_irritation", "चक्कर येणे": "dizziness",

    # --- Spanish ---
    "fiebre": "high_fever", "fiebre alta": "high_fever", "febricula": "mild_fever", "tos": "cough",
    "dolor de cabeza": "headache", "cefalea": "headache", "vomito": "vomiting", "vómito": "vomiting",
    "vomitos": "vomiting", "vómitos": "vomiting", "nauseas": "nausea", "náuseas": "nausea",
    "diarrea": "diarrhoea", "dolor de estomago": "stomach_pain", "dolor de estómago": "stomach_pain",
    "dolor abdominal": "abdominal_pain", "estrenimiento": "constipation", "estreñimiento": "constipation",
    "dolor de pecho": "chest_pain", "dolor en el pecho": "chest_pain",
    "falta de aire": "breathlessness", "dificultad para respirar": "breathlessness",
    "fatiga": "fatigue", "cansancio": "fatigue", "debilidad": "fatigue",
    "escalofrios": "chills", "escalofríos": "chills", "temblores": "shivering", "sudoracion": "sweating", "sudoración": "sweating",
    "picazon": "itching", "picazón": "itching", "sarpullido": "skin_rash", "erupcion": "skin_rash",
    "dolor articular": "joint_pain", "dolor de espalda": "back_pain", "dolor muscular": "muscle_pain",
    "dolor de garganta": "throat_irritation", "estornudos": "continuous_sneezing", "congestion nasal": "congestion",
    "mareos": "dizziness", "acidez": "acidity", "ojos amarillos": "yellowing_of_eyes", "vision borrosa": "blurred_and_distorted_vision",

    # --- French ---
    "fievre": "high_fever", "fièvre": "high_fever", "fievre legere": "mild_fever", "toux": "cough",
    "mal de tete": "headache", "mal de tête": "headache", "maux de tete": "headache", "maux de tête": "headache",
    "vomissement": "vomiting", "vomissements": "vomiting", "nausée": "nausea", "nausées": "nausea", "nausee": "nausea",
    "diarrhee": "diarrhoea", "diarrhée": "diarrhoea", "mal au ventre": "stomach_pain", "douleur abdominale": "abdominal_pain",
    "constipation": "constipation", "douleur thoracique": "chest_pain", "douleur poitrine": "chest_pain",
    "essoufflement": "breathlessness", "difficulte a respirer": "breathlessness",
    "fatigue": "fatigue", "faiblesse": "fatigue", "frissons": "chills", "transpiration": "sweating", "sueurs": "sweating",
    "demangeaisons": "itching", "démangeaisons": "itching", "eruption cutanee": "skin_rash", "éruption cutanée": "skin_rash",
    "douleur articulaire": "joint_pain", "mal de dos": "back_pain", "douleur musculaire": "muscle_pain",
    "mal de gorge": "throat_irritation", "eternuements": "continuous_sneezing", "nez qui coule": "runny_nose",
    "vertiges": "dizziness", "etourdissements": "dizziness", "vision floue": "blurred_and_distorted_vision",
}

_ROMAN_MARKERS: dict[str, set[str]] = {
    "hi": {"bukhar", "khansi", "dard", "nahi", "nahin", "ulti", "dast", "thakan", "seene", "zukam", "sardi"},
    "kn": {"jvara", "jwara", "kemmu", "novu", "illa", "vaanti", "sustu", "chali", "sheeta", "seeta", "shita", "negadi", "ide", "nanage"},
    "ta": {"kaichal", "irumal", "vali", "illai", "sorvu", "moochu", "sali"},
    "te": {"jwaram", "daggu", "noppi", "ledu", "jalubu"},
    "es": {"fiebre", "dolor", "cabeza", "tos", "nauseas", "náuseas", "diarrea", "pecho", "tengo", "sin"},
    "fr": {"fievre", "fièvre", "toux", "douleur", "nausée", "nausées", "diarrhée", "essoufflement", "sans"},
}

_MARATHI_WORDS = {"आहे", "नाही", "मला", "ताप", "खोकला", "डोकेदुखी", "पोटदुखी", "थकवा", "छातीत"}


def detect_language(text: str) -> str:
    """Detect language from Unicode script block or romanized/Latin vocabulary markers."""
    if not text:
        return "en"
    if re.search(r"[\u0c80-\u0cff]", text):
        return "kn"
    if re.search(r"[\u0b80-\u0bff]", text):
        return "ta"
    if re.search(r"[\u0c00-\u0c7f]", text):
        return "te"
    if re.search(r"[\u0d00-\u0d7f]", text):
        return "ml"
    if re.search(r"[\u0980-\u09ff]", text):
        return "bn"
    if re.search(r"[\u0900-\u097f]", text):
        tokens = set(text.split())
        return "mr" if tokens & _MARATHI_WORDS else "hi"

    tokens = set(re.findall(r"[a-zA-ZÀ-ÿ]+", text.lower()))
    best_lang, best_hits = "en", 0
    for lang, markers in _ROMAN_MARKERS.items():
        hits = len(tokens & markers)
        if hits > best_hits:
            best_lang, best_hits = lang, hits
    return best_lang if best_hits > 0 else "en"


_DISCLAIMERS: dict[str, str] = {
    "en": "DiagnoGen provides preliminary, educational decision support only. It is not a medical diagnosis. Please consult a registered medical practitioner for confirmation and treatment.",
    "hi": "DiagnoGen केवल प्रारंभिक शैक्षिक सहायता प्रदान करता है, यह चिकित्सा निदान नहीं है। पुष्टि और उपचार के लिए कृपया पंजीकृत डॉक्टर से परामर्श करें।",
    "kn": "DiagnoGen ಪ್ರಾಥಮಿಕ ಶೈಕ್ಷಣಿಕ ಮಾಹಿತಿಗಾಗಿ ಮಾತ್ರ, ಇದು ವೈದ್ಯಕೀಯ ರೋಗನಿರ್ಣಯವಲ್ಲ. ದೃಢೀಕರಣ ಮತ್ತು ಚಿಕಿತ್ಸೆಗಾಗಿ ದಯವಿಟ್ಟು ನೋಂದಾಯಿತ ವೈದ್ಯರನ್ನು ಸಂಪರ್ಕಿಸಿ.",
    "ta": "DiagnoGen ஆரம்பகட்ட கல்வி உதவிக்காக மட்டுமே; இது மருத்துவ நோயறிதல் அல்ல. உறுதிப்படுத்தவும் சிகிச்சைக்கும் பதிவுசெய்யப்பட்ட மருத்துவரை அணுகவும்.",
    "te": "DiagnoGen ప్రాథమిక అవగాహన కోసం మాత్రమే, ఇది వైద్య నిర్ధారణ కాదు. నిర్ధారణ మరియు చికిత్స కోసం దయచేసి అర్హత కలిగిన వైద్యుడిని సంప్రదించండి.",
    "ml": "DiagnoGen പ്രാഥമിക വിവരങ്ങൾക്കായി മാത്രമാണ്, ഇത് ഒരു വൈദ്യനിർണയമല്ല. സ്ഥിരീകരണത്തിനും ചികിത്സയ്ക്കുമായി ദയവായി ഒരു ഡോക്ടറെ സമീപിക്കുക.",
    "bn": "DiagnoGen শুধুমাত্র প্রাথমিক শিক্ষামূলক সহায়তার জন্য, এটি কোনো চিকিৎসা নির্ণয় নয়। নিশ্চিতকরণ ও চিকিৎসার জন্য অনুগ্রহ করে নিবন্ধিত চিকিৎসকের পরামর্শ নিন।",
    "mr": "DiagnoGen केवळ प्राथमिक माहितीसाठी आहे, हे वैद्यकीय निदान नाही. खात्री आणि उपचारांसाठी कृपया नोंदणीकृत डॉक्टरांचा सल्ला घ्या.",
    "es": "DiagnoGen ofrece apoyo educativo preliminar únicamente y no constituye un diagnóstico médico. Consulte a un médico colegiado para confirmación y tratamiento.",
    "fr": "DiagnoGen fournit uniquement une aide éducative préliminaire et ne constitue pas un diagnostic médical. Veuillez consulter un médecin agréé.",
}

_EMERGENCY_HEADLINES: dict[str, str] = {
    "en": "Seek emergency medical care now (call 108 / 112 in India).",
    "hi": "तुरंत आपातकालीन चिकित्सा सहायता लें (भारत में 108 / 112 पर कॉल करें)।",
    "kn": "ತಕ್ಷಣ ತುರ್ತು ವೈದ್ಯಕೀಯ ನೆರವು ಪಡೆಯಿರಿ (ಭಾರತದಲ್ಲಿ 108 / 112 ಗೆ ಕರೆ ಮಾಡಿ).",
    "ta": "உடனடியாக அவசர மருத்துவ உதவியை நாடுங்கள் (இந்தியாவில் 108 / 112 அழைக்கவும்).",
    "te": "తక్షణమే అత్యవసర వైద్య సహాయం తీసుకోండి (భారతదేశంలో 108 / 112 కు కాల్ చేయండి).",
    "ml": "ഉടൻ അടിയന്തര വൈദ്യസഹായം തേടുക (ഇന്ത്യയിൽ 108 / 112 വിളിക്കുക).",
    "bn": "অবিলম্বে জরুরি চিকিৎসা সেবা নিন (ভারতে 108 / 112 নম্বরে কল করুন)।",
    "mr": "तातडीने आपत्कालीन वैद्यकीय मदत घ्या (भारतात 108 / 112 वर कॉल करा).",
    "es": "Busque atención médica de emergencia de inmediato.",
    "fr": "Consultez les urgences médicales immédiatement.",
}

_ABSTAIN_HEADLINES: dict[str, str] = {
    "en": "The symptoms are not specific enough for a reliable suggestion. Please add more symptoms or consult a doctor.",
    "hi": "विश्वसनीय सुझाव के लिए लक्षण पर्याप्त स्पष्ट नहीं हैं। कृपया अधिक लक्षण जोड़ें या डॉक्टर से सलाह लें।",
    "kn": "ನಿಖರವಾದ ಸಲಹೆಗಾಗಿ ರೋಗಲಕ್ಷಣಗಳು ಸಾಕಷ್ಟಿಲ್ಲ. ದಯವಿಟ್ಟು ಹೆಚ್ಚಿನ ಲಕ್ಷಣಗಳನ್ನು ಸೇರಿಸಿ ಅಥವಾ ವೈದ್ಯರನ್ನು ಸಂಪರ್ಕಿಸಿ.",
    "ta": "நம்பகமான பரிந்துரைக்கு அறிகுறிகள் போதுமானதாக இல்லை. மேலும் அறிகுறிகளைச் சேர்க்கவும் அல்லது மருத்துவரை அணுகவும்.",
    "te": "ఖచ్చితమైన సూచన కోసం లక్షణాలు సరిపోవడం లేదు. దయచేసి మరిన్ని లక్షణాలను జోడించండి లేదా వైద్యుడిని సంప్రదించండి.",
    "ml": "വിശ്വസനീയമായ നിർദ്ദേശത്തിന് ലക്ഷണങ്ങൾ പര്യാപ്തമല്ല. ദയവായി കൂടുതൽ ലക്ഷണങ്ങൾ ചേർക്കുക അല്ലെങ്കിൽ ഡോക്ടറെ സമീപിക്കുക.",
    "bn": "নির্ভরযোগ্য পরামর্শের জন্য লক্ষণগুলো পর্যাপ্ত নয়। অনুগ্রহ করে আরও লক্ষণ যোগ করুন অথবা চিকিৎসকের পরামর্শ নিন।",
    "mr": "विश्वसनीय सल्ल्यासाठी लक्षणे पुरेशी स्पष्ट नाहीत. कृपया आणखी लक्षणे जोडा किंवा डॉक्टरांचा सल्ला घ्या.",
    "es": "Los síntomas no son suficientemente específicos. Agregue más síntomas o consulte a un médico.",
    "fr": "Les symptômes ne sont pas assez spécifiques. Veuillez en ajouter ou consulter un médecin.",
}


def localize_guidance(triage_level: str, top_disease: str, specialist: str, abstained: bool, lang: str) -> tuple[str, str]:
    """Return (localized_headline, localized_disclaimer) with English fallback."""
    lang = lang if lang in SUPPORTED_LANGUAGES else "en"
    disclaimer = _DISCLAIMERS.get(lang, _DISCLAIMERS["en"])
    if triage_level == "emergency":
        return _EMERGENCY_HEADLINES.get(lang, _EMERGENCY_HEADLINES["en"]), disclaimer
    if abstained:
        return _ABSTAIN_HEADLINES.get(lang, _ABSTAIN_HEADLINES["en"]), disclaimer
    if triage_level == "urgent":
        if lang == "hi":
            return f"आपके लक्षण गंभीर हैं। कृपया 24 घंटे के भीतर {specialist} से मिलें।", disclaimer
        if lang == "kn":
            return f"ನಿಮ್ಮ ಲಕ್ಷಣಗಳು ಗಂಭೀರವಾಗಿವೆ. ದಯವಿಟ್ಟು 24 ಗಂಟೆಗಳಲ್ಲಿ {specialist} ಅವರನ್ನು ಭೇಟಿ ಮಾಡಿ.", disclaimer
        if lang == "es":
            return f"Sus síntomas son significativos. Consulte a un {specialist} en 24 horas.", disclaimer
        if lang == "fr":
            return f"Vos symptômes sont importants. Consultez un {specialist} sous 24 heures.", disclaimer
        return f"Your symptoms are significant. Please see a {specialist} within 24 hours.", disclaimer

    if lang == "hi":
        return f"संभावित स्थिति: {top_disease}। {specialist} से परामर्श करने पर विचार करें।", disclaimer
    if lang == "kn":
        return f"ಸಂಭಾವ್ಯ ಸ್ಥಿತಿ: {top_disease}. {specialist} ಅವರನ್ನು ಸಂಪರ್ಕಿಸಲು ಪರಿಗಣಿಸಿ.", disclaimer
    if lang == "es":
        return f"Posible afección: {top_disease}. Considere consultar a un {specialist}.", disclaimer
    if lang == "fr":
        return f"Affection possible : {top_disease}. Envisagez de consulter un {specialist}.", disclaimer
    return f"Possible condition: {top_disease}. Consider consulting a {specialist}.", disclaimer
