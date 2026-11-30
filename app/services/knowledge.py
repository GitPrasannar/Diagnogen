"""Canonical vocabulary, disease name cleaning, severity weights and guidance knowledge base."""
from __future__ import annotations
import csv, re
from functools import lru_cache
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[2] / "data"

COLUMN_FIXES = {
    "spotting_ urination": "spotting_urination",
    "dischromic _patches": "dischromic_patches",
    "foul_smell_of urine": "foul_smell_of_urine",
    "toxic_look_(typhos)": "toxic_look_typhos",
    "foul_smell_ofurine": "foul_smell_of_urine",
}

DISEASE_FIXES = {
    "(vertigo) Paroymsal  Positional Vertigo": "Benign Paroxysmal Positional Vertigo",
    "Diabetes ": "Diabetes",
    "Hypertension ": "Hypertension",
    "Osteoarthristis": "Osteoarthritis",
    "Peptic ulcer diseae": "Peptic Ulcer Disease",
    "Dimorphic hemmorhoids(piles)": "Haemorrhoids (Piles)",
    "Dimorphic hemorrhoids(piles)": "Haemorrhoids (Piles)",
    "hepatitis A": "Hepatitis A",
    "Paralysis (brain hemorrhage)": "Paralysis (Brain Haemorrhage)",
}

def clean_symptom(name: str) -> str:
    name = name.strip()
    name = COLUMN_FIXES.get(name, name)
    return re.sub(r"_+", "_", name.replace(" ", "_")).strip("_")

def clean_disease(name: str) -> str:
    return DISEASE_FIXES.get(name, DISEASE_FIXES.get(name.strip(), name.strip()))

# Specialist routing for each disease class (used by the guidance module, FR8).
SPECIALIST = {
    "Fungal infection": "Dermatologist", "Allergy": "Allergist / Immunologist", "GERD": "Gastroenterologist",
    "Chronic cholestasis": "Hepatologist", "Drug Reaction": "General Physician", "Peptic Ulcer Disease": "Gastroenterologist",
    "AIDS": "Infectious Disease Specialist", "Diabetes": "Endocrinologist", "Gastroenteritis": "General Physician",
    "Bronchial Asthma": "Pulmonologist", "Hypertension": "Cardiologist", "Migraine": "Neurologist",
    "Cervical spondylosis": "Orthopaedic Specialist", "Paralysis (Brain Haemorrhage)": "Neurologist (Emergency)",
    "Jaundice": "Hepatologist", "Malaria": "General Physician", "Chicken pox": "General Physician", "Dengue": "General Physician",
    "Typhoid": "General Physician", "Hepatitis A": "Hepatologist", "Hepatitis B": "Hepatologist", "Hepatitis C": "Hepatologist",
    "Hepatitis D": "Hepatologist", "Hepatitis E": "Hepatologist", "Alcoholic hepatitis": "Hepatologist",
    "Tuberculosis": "Pulmonologist", "Common Cold": "General Physician", "Pneumonia": "Pulmonologist",
    "Haemorrhoids (Piles)": "Proctologist / General Surgeon", "Heart attack": "Cardiologist (Emergency)",
    "Varicose veins": "Vascular Surgeon", "Hypothyroidism": "Endocrinologist", "Hyperthyroidism": "Endocrinologist",
    "Hypoglycemia": "Endocrinologist", "Osteoarthritis": "Orthopaedic Specialist", "Arthritis": "Rheumatologist",
    "Benign Paroxysmal Positional Vertigo": "ENT Specialist", "Acne": "Dermatologist",
    "Urinary tract infection": "Urologist", "Psoriasis": "Dermatologist", "Impetigo": "Dermatologist",
}

# Red-flag symptoms that must always trigger an emergency advisory (FR7), independent of the model.
RED_FLAGS = {
    "chest_pain": "Chest pain can indicate a cardiac emergency.",
    "breathlessness": "Difficulty in breathing needs urgent assessment.",
    "coma": "Loss of consciousness is a medical emergency.",
    "altered_sensorium": "Confusion or altered awareness needs urgent assessment.",
    "slurred_speech": "Slurred speech can be a sign of stroke.",
    "weakness_of_one_body_side": "One-sided weakness can be a sign of stroke.",
    "stomach_bleeding": "Internal bleeding needs emergency care.",
    "blood_in_sputum": "Coughing up blood needs urgent assessment.",
    "acute_liver_failure": "Liver failure is a medical emergency.",
    "fast_heart_rate": "A racing heart with other symptoms may need urgent care.",
}
SEVERITY_ESCALATION_SCORE = 30  # cumulative severity weight that escalates to "urgent"

@lru_cache
def severity() -> dict[str, int]:
    out = {}
    with open(DATA_DIR / "Symptom_severity.csv") as f:
        for row in csv.reader(f):
            if len(row) >= 2 and row[1].strip().isdigit():
                out[clean_symptom(row[0])] = int(row[1])
    return out

@lru_cache
def descriptions() -> dict[str, str]:
    out = {}
    with open(DATA_DIR / "symptom_Description.csv") as f:
        for row in csv.reader(f):
            if len(row) >= 2:
                out[clean_disease(row[0])] = row[1].strip()
    return out

@lru_cache
def precautions() -> dict[str, list[str]]:
    out = {}
    with open(DATA_DIR / "symptom_precaution.csv") as f:
        for row in csv.reader(f):
            if row:
                out[clean_disease(row[0])] = [p.strip().capitalize() for p in row[1:] if p.strip()]
    return out
