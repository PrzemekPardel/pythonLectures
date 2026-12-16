"""Rozwiązania ćwiczeń z modułu 12."""
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

BASE_DIR = Path(__file__).resolve().parent.parent
df = pd.read_csv(BASE_DIR / "data" / "study.csv")
df["sex"] = df["sex"].str.strip().str.upper()
df.loc[df["sprint30_pre"] > 7, "sprint30_pre"] = np.nan

# 1. Masa a wzrost w podziale na płeć
for sex, d in df.dropna(subset=["mass_kg"]).groupby("sex"):
    r = stats.pearsonr(d["height_cm"], d["mass_kg"])
    rho = stats.spearmanr(d["height_cm"], d["mass_kg"])
    print(f"{sex}: r = {r.statistic:.2f}, rho = {rho.statistic:.2f}")

# 2. Wpływ uwzględnienia płci
m1 = smf.ols("sprint30_pre ~ vo2max_pre", data=df).fit()
m2 = smf.ols("sprint30_pre ~ vo2max_pre + C(sex)", data=df).fit()
print(f"bez płci: {m1.params['vo2max_pre']:.4f}, z płcią: {m2.params['vo2max_pre']:.4f}")
# Płeć wpływa zarówno na VO2max, jak i na czas sprintu (zmienna zakłócająca).
# Po jej uwzględnieniu współczynnik VO2max praktycznie znika: zależność
# obserwowana w całej próbie wynikała głównie z różnic między płciami.

# 3. ANCOVA dla sprintu
anc = smf.ols("sprint30_post ~ sprint30_pre + C(group)", data=df).fit()
term = "C(group)[T.treningowa]"
ci = anc.conf_int().loc[term]
print(f"efekt: {anc.params[term]:.3f} s [{ci[0]:.3f}; {ci[1]:.3f}]")

# 4. Interakcja grupa x płeć
inter = smf.ols("vo2max_post ~ vo2max_pre + C(group) * C(sex)", data=df).fit()
print(inter.summary().tables[1])

# 5. Regresja logistyczna z wiekiem
base = smf.logit("injury ~ sessions + mass_kg + C(sex)", data=df).fit(disp=False)
with_age = smf.logit("injury ~ sessions + mass_kg + C(sex) + age",
                     data=df).fit(disp=False)
print(f"AIC: {base.aic:.1f} -> {with_age.aic:.1f}")
# Model z niższym AIC jest preferowany; dodanie wieku go nie poprawia,
# co jest zgodne ze sposobem wygenerowania danych.
