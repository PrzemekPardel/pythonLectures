"""Rozwiązania ćwiczeń z modułu 09."""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

BASE_DIR = Path(__file__).resolve().parent.parent
df = pd.read_csv(BASE_DIR / "data" / "study.csv")
df["sex"] = df["sex"].str.strip().str.upper()
df.loc[df["sprint30_pre"] > 7, "sprint30_pre"] = np.nan

# 1. Opis czasu sprintu
s = df["sprint30_pre"].dropna()
ci = stats.t.interval(0.95, len(s) - 1, loc=s.mean(), scale=stats.sem(s))
print(f"M = {s.mean():.3f}, Me = {s.median():.3f}, SD = {s.std():.3f}, "
      f"IQR = {stats.iqr(s):.3f}, skośność = {stats.skew(s, bias=False):.3f}, "
      f"95% CI [{ci[0]:.3f}; {ci[1]:.3f}]")

# 2. SD a MAD
mass = df["mass_kg"].dropna()
mass_out = pd.concat([mass, pd.Series([250.0])])
for label, v in (("bez", mass), ("z 250 kg", mass_out)):
    print(f"{label}: SD = {v.std():.2f}, MAD = {stats.median_abs_deviation(v):.2f}")
# SD rośnie ponad dwukrotnie, MAD praktycznie się nie zmienia.

# 3. Odsetek kontuzji w grupach (przedział Wilsona)
for group, d in df.groupby("group"):
    k, n = int(d["injury"].sum()), len(d)
    ci = stats.binomtest(k, n).proportion_ci(method="wilson")
    print(f"{group}: {k}/{n} = {k / n:.1%} [{ci.low:.1%}; {ci.high:.1%}]")


# 4. Rozszerzona Tabela 1
def mean_sd(s):
    return f"{s.mean():.1f} ({s.std():.1f})"


def median_iqr(s):
    if s.notna().sum() == 0:
        return "-"
    q1, q2, q3 = s.quantile([0.25, 0.5, 0.75])
    return f"{q2:.1f} [{q1:.1f}; {q3:.1f}]"


def n_pct(s, level):
    k = (s == level).sum()
    return f"{k} ({100 * k / s.notna().sum():.0f}%)"


rows = {
    "Kobiety, n (%)": lambda d: n_pct(d["sex"], "K"),
    "Wiek [lata], M (SD)": lambda d: mean_sd(d["age"]),
    "VO2max [ml/kg/min], M (SD)": lambda d: mean_sd(d["vo2max_pre"]),
    "Klub A, n (%)": lambda d: n_pct(d["club"], "A"),
    "Liczba sesji, Me [Q1; Q3]": lambda d: median_iqr(
        d.loc[d["group"] == "treningowa", "sessions"]),
}
table1 = pd.DataFrame({
    f"{name} (n = {len(d)})": {label: f(d) for label, f in rows.items()}
    for name, d in [("Ogółem", df), *df.groupby("group")]
})
print(table1.to_string())
