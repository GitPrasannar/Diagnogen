"""Complete same-language result translations for UI labels, triage, confidence, symptoms, diseases, and specialists."""
from __future__ import annotations

UI_STRINGS: dict[str, dict[str, str]] = {
    "en": {
        "possible_conditions": "Possible conditions (add more symptoms to narrow down)",
        "most_likely": "Most likely conditions",
        "symptom_analysis": "Symptom Analysis",
        "ruled_out": "Ruled out (negated)",
        "duration": "Duration",
        "intensity": "Intensity",
        "not_specified": "not specified",
        "none": "none",
        "triage": "Triage",
        "level": "Level",
        "severity_score": "severity score",
        "suggested_specialist": "Suggested specialist",
        "precautions": "Precautions",
        "about": "About",
        "explainability": "Deep Explainability: Why these conditions were ranked",
        "matched_symptoms": "Matched symptoms",
        "missing_hallmarks": "Missing hallmark symptoms",
        "profile_coverage": "profile coverage",
        "refine_analysis": "Refine analysis — are you also experiencing any of these?",
        "confidence": "Confidence",
        "language": "Language",
    },
    "kn": {
        "possible_conditions": "ಸಂಭಾವ್ಯ ರೋಗಗಳು (ಖಚಿತಪಡಿಸಲು ಹೆಚ್ಚಿನ ಲಕ್ಷಣಗಳನ್ನು ಸೇರಿಸಿ)",
        "most_likely": "ಹೆಚ್ಚು ಸಂಭಾವ್ಯ ರೋಗಗಳು",
        "symptom_analysis": "ರೋಗಲಕ್ಷಣಗಳ ವಿಶ್ಲೇಷಣೆ",
        "ruled_out": "ನೀವು ನಿರಾಕರಿಸಿದ ಲಕ್ಷಣಗಳು",
        "duration": "ಅವಧಿ",
        "intensity": "ತೀವ್ರತೆ",
        "not_specified": "ನಮೂದಿಸಿಲ್ಲ",
        "none": "ಯಾವುದೂ ಇಲ್ಲ",
        "triage": "ತುರ್ತು ಮಟ್ಟ (ಟ್ರಯಾಜ್)",
        "level": "ಮಟ್ಟ",
        "severity_score": "ತೀವ್ರತೆ ಅಂಕ",
        "suggested_specialist": "ಸೂಚಿಸಿದ ತಜ್ಞ ವೈದ್ಯರು",
        "precautions": "ಮುನ್ನೆಚ್ಚರಿಕೆಗಳು",
        "about": "ಮಾಹಿತಿ",
        "explainability": "ವಿವರವಾದ ವಿಶ್ಲೇಷಣೆ: ಈ ರೋಗಗಳನ್ನು ಏಕೆ ಸೂಚಿಸಲಾಗಿದೆ",
        "matched_symptoms": "ಹೊಂದಿಕೆಯಾದ ಲಕ್ಷಣಗಳು",
        "missing_hallmarks": "ಕಾಣಿಸದ ಪ್ರಮುಖ ಲಕ್ಷಣಗಳು",
        "profile_coverage": "ಲಕ್ಷಣ ಹೊಂದಾಣಿಕೆ",
        "refine_analysis": "ವಿಶ್ಲೇಷಣೆಯನ್ನು ಸುಧಾರಿಸಿ — ನಿಮಗೆ ಈ ಲಕ್ಷಣಗಳೂ ಇವೆಯೇ?",
        "confidence": "ವಿಶ್ವಾಸಾರ್ಹತೆ",
        "language": "ಭಾಷೆ",
    },
    "hi": {
        "possible_conditions": "संभावित स्थितियाँ (सटीक जानकारी के लिए और लक्षण जोड़ें)",
        "most_likely": "सबसे संभावित स्थितियाँ",
        "symptom_analysis": "लक्षण विश्लेषण",
        "ruled_out": "नकारे गए लक्षण",
        "duration": "अवधि",
        "intensity": "तीव्रता",
        "not_specified": "उल्लिखित नहीं",
        "none": "कोई नहीं",
        "triage": "आपातकालीन स्तर (ट्राइएज)",
        "level": "स्तर",
        "severity_score": "गंभीरता स्कोर",
        "suggested_specialist": "सुझाए गए विशेषज्ञ",
        "precautions": "सावधानियाँ",
        "about": "जानकारी",
        "explainability": "विस्तृत विश्लेषण: इन स्थितियों को क्यों चुना गया",
        "matched_symptoms": "मेल खाने वाले लक्षण",
        "missing_hallmarks": "अनुपस्थित मुख्य लक्षण",
        "profile_coverage": "प्रोफ़ाइल मिलान",
        "refine_analysis": "विश्लेषण सुधारें — क्या आपको इनमें से कोई लक्षण भी है?",
        "confidence": "विश्वास स्तर",
        "language": "भाषा",
    },
    "ta": {
        "possible_conditions": "சாத்தியமான நோய்கள் (மேலும் அறிகுறிகளைச் சேர்க்கவும்)",
        "most_likely": "மிகவும் சாத்தியமான நோய்கள்",
        "symptom_analysis": "அறிகுறி பகுப்பாய்வு",
        "ruled_out": "மறுக்கப்பட்ட அறிகுறிகள்",
        "duration": "கால அளவு",
        "intensity": "தீவிரம்",
        "not_specified": "குறிப்பிடப்படவில்லை",
        "none": "ஏதுமில்லை",
        "triage": "அவசர நிலை",
        "level": "நிலை",
        "severity_score": "தீவிர மதிப்பெண்",
        "suggested_specialist": "பரிந்துரைக்கப்பட்ட மருத்துவர்",
        "precautions": "முன்னெச்சரிக்கைகள்",
        "about": "விவரம்",
        "explainability": "ஆழமான விளக்கம்: இந்த நோய்கள் ஏன் வரிசைப்படுத்தப்பட்டன",
        "matched_symptoms": "பொருந்திய அறிகுறிகள்",
        "missing_hallmarks": "காணப்படாத முக்கிய அறிகுறிகள்",
        "profile_coverage": "பொருத்தம்",
        "refine_analysis": "பகுப்பாய்வை மேம்படுத்தவும் — இவற்றில் ஏதேனும் உள்ளதா?",
        "confidence": "நம்பகத்தன்மை",
        "language": "மொழி",
    },
    "te": {
        "possible_conditions": "సంభావ్య వ్యాధులు (మరిన్ని లక్షణాలను జోడించండి)",
        "most_likely": "అత్యంత సంభావ్య వ్యాధులు",
        "symptom_analysis": "లక్షణాల విశ్లేషణ",
        "ruled_out": "లేవని చెప్పిన లక్షణాలు",
        "duration": "వ్యవధి",
        "intensity": "తీవ్రత",
        "not_specified": "పేర్కొనలేదు",
        "none": "ఏమీ లేవు",
        "triage": "అత్యవసర స్థాయి",
        "level": "స్థాయి",
        "severity_score": "తీవ్రత స్కోరు",
        "suggested_specialist": "సూచించిన వైద్య నిపుణులు",
        "precautions": "జాగ్రత్తలు",
        "about": "వివరాలు",
        "explainability": "లోతైన విశ్లేషణ: ఈ వ్యాధులు ఎందుకు సూచించబడ్డాయి",
        "matched_symptoms": "సరిపోలిన లక్షణాలు",
        "missing_hallmarks": "కనిపించని ముఖ్య లక్షణాలు",
        "profile_coverage": "లక్షణాల సరిపోలిక",
        "refine_analysis": "విశ్లేషణను మెరుగుపరచండి — మీకు ఇవి కూడా ఉన్నాయా?",
        "confidence": "విశ్వసనీయత",
        "language": "భాష",
    },
    "es": {
        "possible_conditions": "Posibles afecciones (agregue más síntomas para precisar)",
        "most_likely": "Afecciones más probables",
        "symptom_analysis": "Análisis de síntomas",
        "ruled_out": "Síntomas descartados",
        "duration": "Duración",
        "intensity": "Intensidad",
        "not_specified": "no especificado",
        "none": "ninguno",
        "triage": "Triaje",
        "level": "Nivel",
        "severity_score": "puntuación de gravedad",
        "suggested_specialist": "Especialista sugerido",
        "precautions": "Precauciones",
        "about": "Acerca de",
        "explainability": "Explicabilidad: Por qué se clasificaron estas afecciones",
        "matched_symptoms": "Síntomas coincidentes",
        "missing_hallmarks": "Síntomas clave ausentes",
        "profile_coverage": "cobertura del perfil",
        "refine_analysis": "Refinar análisis — ¿presenta también alguno de estos?",
        "confidence": "Confianza",
        "language": "Idioma",
    },
    "fr": {
        "possible_conditions": "Affections possibles (ajoutez des symptômes pour préciser)",
        "most_likely": "Affections les plus probables",
        "symptom_analysis": "Analyse des symptômes",
        "ruled_out": "Symptômes exclus",
        "duration": "Durée",
        "intensity": "Intensité",
        "not_specified": "non précisé",
        "none": "aucun",
        "triage": "Triage",
        "level": "Niveau",
        "severity_score": "score de gravité",
        "suggested_specialist": "Spécialiste suggéré",
        "precautions": "Précautions",
        "about": "À propos",
        "explainability": "Explicabilité : Pourquoi ces affections ont été classées",
        "matched_symptoms": "Symptômes correspondants",
        "missing_hallmarks": "Symptômes clés absents",
        "profile_coverage": "couverture du profil",
        "refine_analysis": "Affiner l'analyse — ressentez-vous aussi ceci ?",
        "confidence": "Confiance",
        "language": "Langue",
    },
}

TRIAGE_LEVELS: dict[str, dict[str, str]] = {
    "en": {"routine": "ROUTINE", "urgent": "URGENT", "emergency": "EMERGENCY"},
    "kn": {"routine": "ಸಾಮಾನ್ಯ", "urgent": "ತುರ್ತು", "emergency": "ಅತ್ಯಂತ ತುರ್ತು"},
    "hi": {"routine": "सामान्य", "urgent": "अति आवश्यक", "emergency": "आपातकालीन"},
    "ta": {"routine": "சாதாரண", "urgent": "அவசரம்", "emergency": "மிக அவசரம்"},
    "te": {"routine": "సాధారణ", "urgent": "తక్షణం", "emergency": "అత్యవసరం"},
    "es": {"routine": "RUTINA", "urgent": "URGENTE", "emergency": "EMERGENCIA"},
    "fr": {"routine": "ROUTINE", "urgent": "URGENT", "emergency": "URGENCE"},
}

CONFIDENCE_BANDS: dict[str, dict[str, str]] = {
    "en": {"high": "high", "moderate": "moderate", "low": "low"},
    "kn": {"high": "ಹೆಚ್ಚು", "moderate": "ಮಧ್ಯಮ", "low": "ಕಡಿಮೆ"},
    "hi": {"high": "उच्च", "moderate": "मध्यम", "low": "कम"},
    "ta": {"high": "அதிகம்", "moderate": "நடுத்தரம்", "low": "குறைவு"},
    "te": {"high": "అధికం", "moderate": "మధ్యస్థం", "low": "తక్కువ"},
    "es": {"high": "alta", "moderate": "moderada", "low": "baja"},
    "fr": {"high": "élevée", "moderate": "modérée", "low": "faible"},
}

SYMPTOM_LABELS: dict[str, dict[str, str]] = {
    "kn": {
        "high_fever": "ತೀವ್ರ ಜ್ವರ", "mild_fever": "ಸ್ವಲ್ಪ ಜ್ವರ", "cough": "ಕೆಮ್ಮು", "runny_nose": "ನೆಗಡಿ / ಶೀತ",
        "headache": "ತಲೆನೋವು", "vomiting": "ವಾಂತಿ", "nausea": "ವಾಂತಿ ಭಾವನೆ", "diarrhoea": "ಭೇದಿ",
        "stomach_pain": "ಹೊಟ್ಟೆ ನೋವು", "chest_pain": "ಎದೆ ನೋವು", "breathlessness": "ಉಸಿರಾಟದ ತೊಂದರೆ",
        "fatigue": "ಸುಸ್ತು / ಆಯಾಸ", "chills": "ಚಳಿ", "shivering": "ನಡುಕ", "sweating": "ಬೆವರು",
        "itching": "ತುರಿಕೆ", "skin_rash": "ಚರ್ಮದ ದದ್ದು", "joint_pain": "ಕೀಲು ನೋವು", "back_pain": "ಬೆನ್ನು ನೋವು",
        "muscle_pain": "ಮೈ ಕೈ ನೋವು", "throat_irritation": "ಗಂಟಲು ನೋವು", "continuous_sneezing": "ನಿರಂತರ ಸೀನು",
        "dizziness": "ತಲೆ ಸುತ್ತು", "loss_of_appetite": "ಹಸಿವಿಲ್ಲದಿರುವಿಕೆ", "acidity": "ಹೊಟ್ಟೆ ಉರಿ / ಆಮ್ಲೀಯತೆ",
        "constipation": "ಮಲಬದ್ಧತೆ", "congestion": "ಮೂಗು ಕಟ್ಟುವುದು", "sinus_pressure": "ಸೈನಸ್ ಒತ್ತಡ",
        "redness_of_eyes": "ಕಣ್ಣು ಕೆಂಪಾಗುವುದು", "loss_of_smell": "ವಾಸನೆ ಗ್ರಹಿಕೆ ನಷ್ಟ", "phlegm": "ಕಫ",
        "watering_from_eyes": "ಕಣ್ಣಿನಲ್ಲಿ ನೀರು", "malaise": "ಅಸ್ವಸ್ಥತೆ", "swelled_lymph_nodes": "ಊದಿಕೊಂಡ ಗ್ರಂಥಿಗಳು",
    },
    "hi": {
        "high_fever": "तेज बुखार", "mild_fever": "हल्का बुखार", "cough": "खांसी", "runny_nose": "नाक बहना / जुकाम",
        "headache": "सिरदर्द", "vomiting": "उल्टी", "nausea": "मतली", "diarrhoea": "दस्त",
        "stomach_pain": "पेट दर्द", "chest_pain": "सीने में दर्द", "breathlessness": "सांस फूलना",
        "fatigue": "थकान", "chills": "ठंड लगना", "shivering": "कंपकंपी", "sweating": "पसीना",
        "itching": "खुजली", "skin_rash": "त्वचा पर दाने", "joint_pain": "जोड़ों में दर्द", "back_pain": "कमर दर्द",
        "muscle_pain": "मांसपेशियों में दर्द", "throat_irritation": "गले में खराश", "continuous_sneezing": "लगातार छींकें",
        "dizziness": "चक्कर आना", "loss_of_appetite": "भूख न लगना", "acidity": "एसिडिटी",
        "constipation": "कब्ज", "congestion": "नाक बंद होना", "sinus_pressure": "साइनस दबाव",
        "redness_of_eyes": "आंखें लाल होना", "loss_of_smell": "सूंघने की क्षमता कम होना", "phlegm": "बलगम",
    },
    "es": {
        "high_fever": "Fiebre alta", "mild_fever": "Febrícula", "cough": "Tos", "runny_nose": "Secreción nasal",
        "headache": "Dolor de cabeza", "vomiting": "Vómitos", "nausea": "Náuseas", "diarrhoea": "Diarrea",
        "stomach_pain": "Dolor de estómago", "chest_pain": "Dolor en el pecho", "breathlessness": "Falta de aire",
        "fatigue": "Fatiga", "chills": "Escalofríos", "muscle_pain": "Dolor muscular", "throat_irritation": "Dolor de garganta",
    },
    "fr": {
        "high_fever": "Forte fièvre", "mild_fever": "Fièvre légère", "cough": "Toux", "runny_nose": "Nez qui coule",
        "headache": "Mal de tête", "vomiting": "Vomissements", "nausea": "Nausées", "diarrhoea": "Diarrhée",
        "stomach_pain": "Mal au ventre", "chest_pain": "Douleur thoracique", "breathlessness": "Essoufflement",
        "fatigue": "Fatigue", "chills": "Frissons", "muscle_pain": "Douleur musculaire", "throat_irritation": "Mal de gorge",
    },
}

DISEASE_NAMES: dict[str, dict[str, str]] = {
    "kn": {
        "Common Cold": "ಸಾಮಾನ್ಯ ಶೀತ (Common Cold)", "Malaria": "ಮಲೇರಿಯಾ (Malaria)", "Dengue": "ಡೆಂಗ್ಯೂ (Dengue)",
        "Typhoid": "ಟೈಫಾಯಿಡ್ (Typhoid)", "Migraine": "ಮೈಗ್ರೇನ್ (Migraine)", "Hypertension": "ಅಧಿಕ ರಕ್ತದೊತ್ತಡ (Hypertension)",
        "Diabetes": "ಮಧುಮೇಹ (Diabetes)", "Pneumonia": "ನ್ಯುಮೋನಿಯಾ (Pneumonia)", "Tuberculosis": "ಕ್ಷಯರೋಗ (Tuberculosis)",
        "Bronchial Asthma": "ಆಸ್ತಮಾ (Bronchial Asthma)", "GERD": "ಆಮ್ಲೀಯತೆ / GERD", "Allergy": "ಅಲರ್ಜಿ (Allergy)",
        "Fungal infection": "ಶಿಲೀಂಧ್ರ ಸೋಂಕು (Fungal infection)", "Jaundice": "ಕಾಮಾಲೆ (Jaundice)",
        "Heart attack": "ಹೃದಯಾಘಾತ (Heart attack)", "Gastroenteritis": "ಗ್ಯಾಸ್ಟ್ರೋಎಂಟರೈಟಿಸ್",
        "Urinary tract infection": "ಮೂತ್ರನಾಳದ ಸೋಂಕು (UTI)", "Arthritis": "ಸಂಧಿವಾತ (Arthritis)",
    },
    "hi": {
        "Common Cold": "सामान्य सर्दी-जुकाम (Common Cold)", "Malaria": "मलेरिया (Malaria)", "Dengue": "डेंगू (Dengue)",
        "Typhoid": "टाइफाइड (Typhoid)", "Migraine": "माइग्रेन (Migraine)", "Hypertension": "उच्च रक्तचाप (Hypertension)",
        "Diabetes": "मधुमेह (Diabetes)", "Pneumonia": "निमोनिया (Pneumonia)", "Tuberculosis": "तपेदिक / टीबी (Tuberculosis)",
        "Bronchial Asthma": "दमा (Bronchial Asthma)", "GERD": "एसिडिटी / GERD", "Allergy": "एलर्जी (Allergy)",
        "Fungal infection": "फंगल इन्फेक्शन", "Jaundice": "पीलिया (Jaundice)", "Heart attack": "हार्ट अटैक (Heart attack)",
        "Urinary tract infection": "मूत्र मार्ग संक्रमण (UTI)", "Arthritis": "गठिया (Arthritis)",
    },
    "es": {
        "Common Cold": "Resfriado común", "Malaria": "Malaria", "Dengue": "Dengue", "Typhoid": "Fiebre tifoidea",
        "Migraine": "Migraña", "Hypertension": "Hipertensión", "Diabetes": "Diabetes", "Pneumonia": "Neumonía",
        "Heart attack": "Ataque al corazón", "Allergy": "Alergia", "Urinary tract infection": "Infección urinaria",
    },
    "fr": {
        "Common Cold": "Rhume banal", "Malaria": "Paludisme", "Dengue": "Dengue", "Typhoid": "Fièvre typhoïde",
        "Migraine": "Migraine", "Hypertension": "Hypertension", "Diabetes": "Diabète", "Pneumonia": "Pneumonie",
        "Heart attack": "Crise cardiaque", "Allergy": "Allergie", "Urinary tract infection": "Infection urinaire",
    },
}

SPECIALIST_NAMES: dict[str, dict[str, str]] = {
    "kn": {
        "General Physician": "ಸಾಮಾನ್ಯ ವೈದ್ಯರು (General Physician)",
        "Dermatologist": "ಚರ್ಮರೋಗ ತಜ್ಞರು (Dermatologist)",
        "Cardiologist": "ಹೃದ್ರೋಗ ತಜ್ಞರು (Cardiologist)",
        "Cardiologist (Emergency)": "ಹೃದ್ರೋಗ ತಜ್ಞರು - ತುರ್ತು",
        "Neurologist": "ನರರೋಗ ತಜ್ಞರು (Neurologist)",
        "Pulmonologist": "ಶ್ವಾಸಕೋಶ ತಜ್ಞರು (Pulmonologist)",
        "Gastroenterologist": "ಜಠರ ಮತ್ತು ಕರುಳು ತಜ್ಞರು",
        "ENT Specialist": "ಕಿವಿ, ಮೂಗು ಮತ್ತು ಗಂಟಲು ತಜ್ಞರು (ENT)",
    },
    "hi": {
        "General Physician": "सामान्य चिकित्सक (General Physician)",
        "Dermatologist": "त्वचा रोग विशेषज्ञ (Dermatologist)",
        "Cardiologist": "हृदय रोग विशेषज्ञ (Cardiologist)",
        "Cardiologist (Emergency)": "हृदय रोग विशेषज्ञ (आपातकालीन)",
        "Neurologist": "न्यूरोलॉजिस्ट (Neurologist)",
        "Pulmonologist": "फेफड़े के रोग विशेषज्ञ (Pulmonologist)",
        "Gastroenterologist": "गैस्ट्रोएंटेरोलॉजिस्ट",
        "ENT Specialist": "ईएनटी विशेषज्ञ (ENT)",
    },
    "es": {"General Physician": "Médico General", "Dermatologist": "Dermatólogo", "Cardiologist": "Cardiólogo", "Neurologist": "Neurólogo"},
    "fr": {"General Physician": "Médecin généraliste", "Dermatologist": "Dermatologue", "Cardiologist": "Cardiologue", "Neurologist": "Neurologue"},
}


def get_ui(lang: str) -> dict[str, str]:
    base = UI_STRINGS["en"].copy()
    base.update(UI_STRINGS.get(lang, {}))
    return base


def tr_symptom(symptom_id: str, lang: str) -> str:
    return SYMPTOM_LABELS.get(lang, {}).get(symptom_id, symptom_id.replace("_", " ").capitalize())


def tr_disease(disease: str, lang: str) -> str:
    return DISEASE_NAMES.get(lang, {}).get(disease, disease)


def tr_specialist(specialist: str, lang: str) -> str:
    return SPECIALIST_NAMES.get(lang, {}).get(specialist, specialist)


def tr_triage(level: str, lang: str) -> str:
    return TRIAGE_LEVELS.get(lang, TRIAGE_LEVELS["en"]).get(level.lower(), level.upper())


def tr_confidence(band: str, lang: str) -> str:
    return CONFIDENCE_BANDS.get(lang, CONFIDENCE_BANDS["en"]).get(band.lower(), band)
