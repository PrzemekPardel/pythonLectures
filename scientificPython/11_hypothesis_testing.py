"""
Moduł 11. Testowanie hipotez statystycznych.

Cele:
- dobrać test do pytania badawczego i rodzaju danych,
- wykonać testy parametryczne i nieparametryczne w scipy,
- raportować wielkość efektu i przedział ufności, a nie tylko wartość p,
- kontrolować błąd przy wielu porównaniach.

Schemat doboru testu (porównania średnich / rozkładów):
    dwie grupy niezależne      -> t-Welcha            | Manna-Whitneya
    dwa pomiary zależne        -> t dla par           | Wilcoxona
    >= 3 grupy niezależne      -> ANOVA (Welcha)      | Kruskala-Wallisa
    zmienne jakościowe         -> chi-kwadrat         | dokładny Fishera
"""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests

BASE_DIR = Path(__file__).resolve().parent
df = pd.read_csv(BASE_DIR / "data" / "study.csv")
df["sex"] = df["sex"].str.strip().str.upper()
df.loc[df["sprint30_pre"] > 7, "sprint30_pre"] = np.nan
df["vo2_change"] = df["vo2max_post"] - df["vo2max_pre"]
df["sprint_change"] = df["sprint30_post"] - df["sprint30_pre"]

trained = df.loc[df["group"] == "treningowa", "vo2_change"].dropna()
control = df.loc[df["group"] == "kontrolna", "vo2_change"].dropna()


def apa_p(p):
    return "p < .001" if p < 0.001 else "p = " + f"{p:.3f}".lstrip("0")


def cohens_d_independent(x, y):
    nx, ny = len(x), len(y)
    pooled = np.sqrt(((nx - 1) * np.var(x, ddof=1) + (ny - 1) * np.var(y, ddof=1))
                     / (nx + ny - 2))
    return (np.mean(x) - np.mean(y)) / pooled


# ---------------------------------------------------------------------------
# 1. Test t dla jednej próby
# ---------------------------------------------------------------------------
# H0: średnia zmiana VO2max w grupie treningowej wynosi 0
res = stats.ttest_1samp(trained, popmean=0)
ci = res.confidence_interval()
print(f"t({res.df}) = {res.statistic:.2f}, {apa_p(res.pvalue)}, "
      f"95% CI [{ci.low:.2f}; {ci.high:.2f}]")

# ---------------------------------------------------------------------------
# 2. Dwie grupy niezależne
# ---------------------------------------------------------------------------
# Test Welcha nie zakłada równości wariancji i jest bezpiecznym wyborem
# domyślnym. Klasyczny test Studenta: equal_var=True.
res = stats.ttest_ind(trained, control, equal_var=False)
ci = res.confidence_interval()
d = cohens_d_independent(trained, control)
print(f"Welch: t({res.df:.1f}) = {res.statistic:.2f}, {apa_p(res.pvalue)}, "
      f"różnica = {trained.mean() - control.mean():.2f} "
      f"[{ci.low:.2f}; {ci.high:.2f}], d = {d:.2f}")

# Homogeniczność wariancji (informacyjnie)
print(f"Levene: {apa_p(stats.levene(trained, control).pvalue)}")

# Alternatywa nieparametryczna: test Manna-Whitneya
mw = stats.mannwhitneyu(trained, control, alternative="two-sided")
# Wielkość efektu: korelacja rangowo-biseryjna r = 2U / (n1 n2) - 1
r_rb = 2 * mw.statistic / (len(trained) * len(control)) - 1
print(f"Mann-Whitney: U = {mw.statistic:.0f}, {apa_p(mw.pvalue)}, "
      f"r_rb = {r_rb:.2f}")

# ---------------------------------------------------------------------------
# 3. Dwa pomiary zależne (przed-po)
# ---------------------------------------------------------------------------
paired = df[df["group"] == "treningowa"].dropna(subset=["vo2max_post"])
res = stats.ttest_rel(paired["vo2max_post"], paired["vo2max_pre"])
diff = paired["vo2max_post"] - paired["vo2max_pre"]
dz = diff.mean() / diff.std()            # d_z dla pomiarów zależnych
print(f"t dla par: t({res.df}) = {res.statistic:.2f}, {apa_p(res.pvalue)}, "
      f"d_z = {dz:.2f}")

w = stats.wilcoxon(paired["vo2max_post"], paired["vo2max_pre"])
print(f"Wilcoxon: W = {w.statistic:.0f}, {apa_p(w.pvalue)}")

# Uwaga: test t dla par jest równoważny testowi t dla jednej próby
# na różnicach.
print(np.isclose(stats.ttest_1samp(diff, 0).pvalue, res.pvalue))

# ---------------------------------------------------------------------------
# 4. Trzy i więcej grup
# ---------------------------------------------------------------------------
groups = [g["vo2max_pre"].values for _, g in df.groupby("club")]
f = stats.f_oneway(*groups)
print(f"ANOVA: F = {f.statistic:.2f}, {apa_p(f.pvalue)}")

# ANOVA Welcha (bez założenia równych wariancji)
f_welch = stats.f_oneway(*groups, equal_var=False)
print(f"ANOVA Welcha: F = {f_welch.statistic:.2f}, {apa_p(f_welch.pvalue)}")

kw = stats.kruskal(*groups)
print(f"Kruskal-Wallis: H = {kw.statistic:.2f}, {apa_p(kw.pvalue)}")

# Porównania post hoc: test Tukeya HSD
tukey = stats.tukey_hsd(*groups)
print(tukey)

# Wielkość efektu eta^2 = SS_między / SS_całkowite
grand = df["vo2max_pre"].mean()
ss_between = sum(len(g) * (g.mean() - grand) ** 2 for g in groups)
ss_total = ((df["vo2max_pre"] - grand) ** 2).sum()
print(f"eta^2 = {ss_between / ss_total:.3f}")

# ---------------------------------------------------------------------------
# 5. Zmienne jakościowe
# ---------------------------------------------------------------------------
table = pd.crosstab(df["group"], df["injury"])
print(table)
chi2 = stats.chi2_contingency(table)
print(f"chi2({chi2.dof}) = {chi2.statistic:.2f}, {apa_p(chi2.pvalue)}")
print("liczebności oczekiwane:\n", chi2.expected_freq.round(1))

# Przy małych liczebnościach oczekiwanych (< 5) stosujemy test dokładny
odds_ratio, p_fisher = stats.fisher_exact(table)
print(f"Fisher: OR = {odds_ratio:.2f}, {apa_p(p_fisher)}")

# V Cramera
n = table.values.sum()
v = np.sqrt(chi2.statistic / (n * (min(table.shape) - 1)))
print(f"V Cramera = {v:.3f}")

# Test zgodności: czy kluby są równo liczne?
obs = df["club"].value_counts().sort_index()
print(stats.chisquare(obs))

# ---------------------------------------------------------------------------
# 6. Testy jednostronne
# ---------------------------------------------------------------------------
# Hipotezę kierunkową formułujemy przed zebraniem danych.
res = stats.ttest_ind(trained, control, equal_var=False, alternative="greater")
print(f"H1: trening > kontrola, {apa_p(res.pvalue)}")

# ---------------------------------------------------------------------------
# 7. Wiele porównań
# ---------------------------------------------------------------------------
# Przy m niezależnych testach na poziomie 0.05 prawdopodobieństwo
# co najmniej jednego fałszywie dodatniego wyniku wynosi 1 - 0.95^m.
for m in (1, 5, 10, 20):
    print(m, round(1 - 0.95 ** m, 3))

outcomes = ["vo2_change", "sprint_change", "mass_kg", "height_cm", "age"]
pvals = [stats.ttest_ind(df.loc[df["group"] == "treningowa", v].dropna(),
                         df.loc[df["group"] == "kontrolna", v].dropna(),
                         equal_var=False).pvalue
         for v in outcomes]
for method in ("bonferroni", "holm", "fdr_bh"):
    reject, p_adj, *_ = multipletests(pvals, alpha=0.05, method=method)
    print(method, np.round(p_adj, 4), reject)

# ---------------------------------------------------------------------------
# 8. Raport z porównań
# ---------------------------------------------------------------------------
report = []
for v in outcomes:
    a = df.loc[df["group"] == "treningowa", v].dropna()
    b = df.loc[df["group"] == "kontrolna", v].dropna()
    r = stats.ttest_ind(a, b, equal_var=False)
    report.append({"zmienna": v,
                   "M_tren": a.mean(), "M_kontr": b.mean(),
                   "t": r.statistic, "df": r.df, "p": r.pvalue,
                   "d": cohens_d_independent(a, b)})
report = pd.DataFrame(report)
report["p_holm"] = multipletests(report["p"], method="holm")[1]
print(report.round(3).to_string(index=False))

# ---------------------------------------------------------------------------
# ĆWICZENIA (rozwiązania: solutions/sol_11.py)
# ---------------------------------------------------------------------------
# 1. Sprawdź, czy zmiana czasu sprintu różni się między grupami. Podaj
#    wynik testu Welcha, 95% CI różnicy i d Cohena.
# 2. W grupie treningowej porównaj czas sprintu przed i po testem t dla par
#    oraz testem Wilcoxona. Czy wnioski są zgodne?
# 3. Sprawdź, czy odsetek kobiet różni się między klubami (chi-kwadrat).
#    Oblicz V Cramera.
# 4. Porównaj zmianę VO2max między klubami w grupie treningowej
#    (ANOVA Welcha i Kruskal-Wallis).
# 5. Zasymuluj 1000 eksperymentów, w których H0 jest prawdziwa (dwie grupy
#    po 30 osób z tego samego rozkładu). Jaki odsetek testów t dał p < 0.05?
