"""Load the symptom-disease corpus, clean names, and remove duplicate profiles (leakage control)."""
from __future__ import annotations
import pandas as pd
from app.services.knowledge import DATA_DIR, clean_symptom, clean_disease

def load_raw(name: str = "training_data.csv") -> pd.DataFrame:
    df = pd.read_csv(DATA_DIR / name)
    df = df.loc[:, ~df.columns.str.startswith("Unnamed")]
    if "fluid_overload.1" in df.columns:  # duplicated column in the public file -> logical OR merge
        df["fluid_overload"] = (df["fluid_overload"] | df["fluid_overload.1"]).astype(int)
        df = df.drop(columns=["fluid_overload.1"])
    df.columns = [c if c == "prognosis" else clean_symptom(c) for c in df.columns]
    df["prognosis"] = df["prognosis"].map(clean_disease)
    return df

def load_dedup() -> pd.DataFrame:
    """Union of the train and test files, keeping only unique (symptom-vector, disease) profiles."""
    df = pd.concat([load_raw("training_data.csv"), load_raw("test_data.csv")], ignore_index=True)
    return df.drop_duplicates().reset_index(drop=True)

def split_xy(df: pd.DataFrame):
    return df.drop(columns=["prognosis"]).astype("int8"), df["prognosis"]
