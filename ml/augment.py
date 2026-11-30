"""Symptom-dropout augmentation: simulates patients who report only part of their symptoms."""
from __future__ import annotations
import numpy as np

def drop_symptoms(X: np.ndarray, frac: float, rng: np.random.Generator, min_keep: int = 1) -> np.ndarray:
    Xc = X.copy()
    if frac <= 0:
        return Xc
    for r in range(Xc.shape[0]):
        on = np.flatnonzero(Xc[r])
        n_drop = min(int(round(frac * len(on))), max(0, len(on) - min_keep))
        if n_drop:
            Xc[r, rng.choice(on, n_drop, replace=False)] = 0
    return Xc

def augment(X: np.ndarray, y: np.ndarray, copies: int = 20, max_frac: float = 0.6, seed: int = 7):
    rng = np.random.default_rng(seed)
    Xs, ys = [X], [y]
    for _ in range(copies):
        fr = rng.uniform(0.0, max_frac)
        Xs.append(drop_symptoms(X, fr, rng, min_keep=2)); ys.append(y)
    return np.vstack(Xs), np.concatenate(ys)
