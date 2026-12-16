"""Rozwiązania ćwiczeń z modułu 07."""
from pathlib import Path

import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"


# 5. Funkcja czyszcząca (używana w pozostałych punktach)
def clean_study(path):
    df = pd.read_csv(path)
    df["sex"] = df["sex"].str.strip().str.upper()
    df["group"] = pd.Categorical(df["group"], categories=["kontrolna", "treningowa"])
    df.loc[(df["sprint30_pre"] < 3) | (df["sprint30_pre"] > 7), "sprint30_pre"] = np.nan
    df["mass_kg_imputed"] = df.groupby("sex")["mass_kg"].transform(
        lambda s: s.fillna(s.median()))
    df["vo2_change"] = df["vo2max_post"] - df["vo2max_pre"]
    df["sprint_change"] = df["sprint30_post"] - df["sprint30_pre"]
    return df


df = clean_study(DATA_DIR / "study.csv")
clubs = pd.read_csv(DATA_DIR / "clubs.csv")

# 1. Kontuzje w klubach
print(df.groupby("club").agg(n=("id", "count"),
                             injuries=("injury", "sum"),
                             injury_pct=("injury", lambda s: 100 * s.mean()))
        .round(1))

# 2. Zmiana czasu sprintu: grupa x płeć
print(df.groupby(["group", "sex"], observed=True)["sprint_change"]
        .agg(["mean", "std"]).round(3))

# 3. Doświadczenie trenera a efekt treningu
merged = df.merge(clubs, on="club", how="left", validate="many_to_one")
effect = (merged[merged["group"] == "treningowa"]
          .groupby(["club", "coach_experience_years"])["vo2_change"]
          .mean().round(2).reset_index()
          .sort_values("coach_experience_years"))
print(effect)
# Przy trzech klubach nie da się wiarygodnie ocenić zależności; to
# jedynie opis, a nie dowód wpływu doświadczenia trenera.

# 4. Format długi dla sprintu
long = df.melt(id_vars=["id", "group"], value_vars=["sprint30_pre", "sprint30_post"],
               var_name="time", value_name="sprint")
long["time"] = long["time"].str.replace("sprint30_", "")
print(long.groupby(["group", "time"], observed=True)["sprint"].median().unstack())
