"""
Rozwiązania ćwiczeń z modułu 14.

Rozwiązanie korzysta z funkcji modułu 14 i rozszerza je bez kopiowania kodu.
Rozwiązanie ćwiczenia 2 znajduje się w tests/test_workflow.py
(test_clean_data_rejects_unknown_sex).
"""
import importlib.util
import sys
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

# Nazwa pliku zaczyna się od cyfry, więc importujemy go przez importlib
spec = importlib.util.spec_from_file_location(
    "workflow", BASE_DIR / "14_reproducible_workflow.py")
wf = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wf)


# 1. Analiza per protocol
@dataclass(frozen=True)
class ConfigPP(wf.Config):
    min_sessions: int = 20


def per_protocol(df, cfg):
    keep = (df["group"] == "kontrolna") | (df["sessions"] >= cfg.min_sessions)
    return df[keep]


cfg = ConfigPP()
rng = np.random.default_rng(cfg.seed)
df = wf.clean_data(wf.load_data(cfg.data_file), cfg)
itt = wf.compare_groups(df, "vo2_change", cfg, rng)
pp_df = per_protocol(df, cfg)
pp = wf.compare_groups(pp_df, "vo2_change", cfg, rng)
print(f"wszyscy: różnica = {itt['difference']:.2f} (n_tren = {itt['n_training']})")
print(f"per protocol: różnica = {pp['difference']:.2f} (n_tren = {pp['n_training']})")


# 3. Porównanie odsetka kontuzji
def compare_injuries(df):
    table = pd.crosstab(df["group"], df["injury"])
    odds_ratio, p = stats.fisher_exact(table)
    rates = df.groupby("group", observed=True)["injury"].mean()
    return pd.DataFrame([{
        "injury_rate_control": rates["kontrolna"],
        "injury_rate_training": rates["treningowa"],
        "odds_ratio": odds_ratio,
        "p_fisher": p,
    }])


injuries = compare_injuries(df)
print(injuries.round(3).to_string(index=False))
cfg.output_dir.mkdir(parents=True, exist_ok=True)
injuries.to_csv(cfg.output_dir / "injuries.csv", index=False)
