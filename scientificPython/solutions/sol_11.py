"""Rozwiązania ćwiczeń z modułu 11."""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

BASE_DIR = Path(__file__).resolve().parent.parent
df = pd.read_csv(BASE_DIR / "data" / "study.csv")
df["sex"] = df["sex"].str.strip().str.upper()
df.loc[df["sprint30_pre"] > 7, "sprint30_pre"] = np.nan
df["sprint_change"] = df["sprint30_post"] - df["sprint30_pre"]
df["vo2_change"] = df["vo2max_post"] - df["vo2max_pre"]


def cohens_d(x, y):
    nx, ny = len(x), len(y)
    pooled = np.sqrt(((nx - 1) * np.var(x, ddof=1) + (ny - 1) * np.var(y, ddof=1))
                     / (nx + ny - 2))
    return (np.mean(x) - np.mean(y)) / pooled


# 1. Zmiana czasu sprintu między grupami
a = df.loc[df["group"] == "treningowa", "sprint_change"].dropna()
b = df.loc[df["group"] == "kontrolna", "sprint_change"].dropna()
res = stats.ttest_ind(a, b, equal_var=False)
ci = res.confidence_interval()
print(f"t({res.df:.1f}) = {res.statistic:.2f}, p = {res.pvalue:.2g}, "
      f"różnica = {a.mean() - b.mean():.3f} s [{ci.low:.3f}; {ci.high:.3f}], "
      f"d = {cohens_d(a, b):.2f}")

# 2. Sprint przed-po w grupie treningowej
t = df[df["group"] == "treningowa"].dropna(subset=["sprint30_pre", "sprint30_post"])
print(stats.ttest_rel(t["sprint30_post"], t["sprint30_pre"]))
print(stats.wilcoxon(t["sprint30_post"], t["sprint30_pre"]))
# Oba testy wskazują istotne skrócenie czasu; wnioski są zgodne.

# 3. Płeć a klub
table = pd.crosstab(df["club"], df["sex"])
chi = stats.chi2_contingency(table)
v = np.sqrt(chi.statistic / (table.values.sum() * (min(table.shape) - 1)))
print(table)
print(f"chi2({chi.dof}) = {chi.statistic:.2f}, p = {chi.pvalue:.3f}, V = {v:.3f}")

# 4. Zmiana VO2max między klubami w grupie treningowej
tr = df[df["group"] == "treningowa"]
groups = [g["vo2_change"].dropna().values for _, g in tr.groupby("club")]
print(stats.f_oneway(*groups, equal_var=False))
print(stats.kruskal(*groups))

# 5. Błąd I rodzaju w symulacji
rng = np.random.default_rng(11)
x = rng.normal(0, 1, size=(1000, 30))
y = rng.normal(0, 1, size=(1000, 30))
p = stats.ttest_ind(x, y, axis=1).pvalue
print(f"odsetek p < 0.05 przy prawdziwej H0: {np.mean(p < 0.05):.3f}")
