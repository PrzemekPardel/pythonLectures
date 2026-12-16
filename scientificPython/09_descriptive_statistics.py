"""
Moduł 09. Statystyka opisowa.

Cele:
- opisać rozkład zmiennej miarami położenia, rozproszenia i kształtu,
- dobrać miary do typu zmiennej i kształtu rozkładu,
- obliczyć przedziały ufności i przygotować tabelę charakterystyki próby.
"""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

BASE_DIR = Path(__file__).resolve().parent
df = pd.read_csv(BASE_DIR / "data" / "study.csv")
df["sex"] = df["sex"].str.strip().str.upper()
df.loc[df["sprint30_pre"] > 7, "sprint30_pre"] = np.nan
df["vo2_change"] = df["vo2max_post"] - df["vo2max_pre"]

x = df["vo2max_pre"].to_numpy()

# ---------------------------------------------------------------------------
# 1. Miary położenia
# ---------------------------------------------------------------------------
print(f"średnia:        {np.mean(x):.2f}")
print(f"mediana:        {np.median(x):.2f}")
print(f"średnia ucięta: {stats.trim_mean(x, 0.1):.2f}")   # 10% z każdej strony
print(f"średnia geom.:  {stats.gmean(x):.2f}")
print(f"średnia harm.:  {stats.hmean(x):.2f}")
print("dominanta (klub):", df["club"].mode().tolist())

# Średnia jest wrażliwa na wartości odstające, mediana nie
with_outlier = np.append(x, 400)
print(np.mean(with_outlier).round(2), np.median(with_outlier).round(2))

# ---------------------------------------------------------------------------
# 2. Miary rozproszenia
# ---------------------------------------------------------------------------
sd = np.std(x, ddof=1)
q1, q3 = np.percentile(x, [25, 75])
print(f"wariancja: {np.var(x, ddof=1):.2f}")
print(f"SD:        {sd:.2f}")
print(f"rozstęp:   {np.ptp(x):.2f}")
print(f"IQR:       {q3 - q1:.2f} = {stats.iqr(x):.2f}")
print(f"MAD:       {stats.median_abs_deviation(x):.2f}")
print(f"CV:        {100 * sd / np.mean(x):.1f}%")   # tylko dla skali ilorazowej
print(f"SEM:       {stats.sem(x):.3f}")

# SD opisuje rozproszenie obserwacji; SEM opisuje niepewność oszacowania
# średniej. W tabeli charakterystyki próby raportujemy SD.

# ---------------------------------------------------------------------------
# 3. Kształt rozkładu
# ---------------------------------------------------------------------------
print(f"skośność: {stats.skew(x, bias=False):.3f}")
print(f"kurtoza (nadwyżka): {stats.kurtosis(x, bias=False):.3f}")

skewed = np.random.default_rng(1).lognormal(mean=0, sigma=0.8, size=500)
print(f"rozkład log-normalny: skośność = {stats.skew(skewed):.2f}, "
      f"średnia = {skewed.mean():.2f}, mediana = {np.median(skewed):.2f}")

# ---------------------------------------------------------------------------
# 4. Kwantyle i percentyle
# ---------------------------------------------------------------------------
print(np.percentile(x, [5, 10, 25, 50, 75, 90, 95]).round(1))
print(df["vo2max_pre"].quantile([0.1, 0.5, 0.9]).round(1))
# Ranga percentylowa konkretnego wyniku
print(f"wynik 55 jest wyższy niż {stats.percentileofscore(x, 55):.0f}% próby")

# ---------------------------------------------------------------------------
# 5. Przedziały ufności dla średniej i proporcji
# ---------------------------------------------------------------------------
n = len(x)
mean = x.mean()
ci_t = stats.t.interval(0.95, df=n - 1, loc=mean, scale=stats.sem(x))
print(f"M = {mean:.2f}, 95% CI [{ci_t[0]:.2f}; {ci_t[1]:.2f}]")

# Ten sam wynik za pomocą nowszego API
res = stats.ttest_1samp(x, popmean=0)
print(res.confidence_interval(0.95))

# Proporcja: przedział Wilsona jest lepszy niż przybliżenie normalne (Wald)
k = int(df["injury"].sum())
binom = stats.binomtest(k, n)
ci_p = binom.proportion_ci(confidence_level=0.95, method="wilson")
print(f"kontuzje: {k}/{n} = {k / n:.1%}, 95% CI [{ci_p.low:.1%}; {ci_p.high:.1%}]")

# ---------------------------------------------------------------------------
# 6. Statystyki w grupach
# ---------------------------------------------------------------------------
def describe_numeric(s):
    s = s.dropna()
    return pd.Series({
        "n": s.count(),
        "M": s.mean(),
        "SD": s.std(),
        "Me": s.median(),
        "Q1": s.quantile(0.25),
        "Q3": s.quantile(0.75),
        "min": s.min(),
        "max": s.max(),
    })

print(df.groupby("group")["vo2_change"].apply(describe_numeric)
        .unstack().round(2))

# ---------------------------------------------------------------------------
# 7. Tabela 1: charakterystyka próby
# ---------------------------------------------------------------------------
def mean_sd(s):
    return f"{s.mean():.1f} ({s.std():.1f})"

def median_iqr(s):
    q1, q2, q3 = s.quantile([0.25, 0.5, 0.75])
    return f"{q2:.1f} [{q1:.1f}; {q3:.1f}]"

def n_pct(s, level):
    k = (s == level).sum()
    return f"{k} ({100 * k / s.notna().sum():.0f}%)"

rows = {
    "Kobiety, n (%)": lambda d: n_pct(d["sex"], "K"),
    "Wiek [lata], M (SD)": lambda d: mean_sd(d["age"]),
    "Wysokość [cm], M (SD)": lambda d: mean_sd(d["height_cm"]),
    "Masa [kg], M (SD)": lambda d: mean_sd(d["mass_kg"]),
    "VO2max [ml/kg/min], M (SD)": lambda d: mean_sd(d["vo2max_pre"]),
    "Sprint 30 m [s], Me [Q1; Q3]": lambda d: median_iqr(d["sprint30_pre"]),
}
table1 = pd.DataFrame({
    f"{name} (n = {len(d)})": {label: f(d) for label, f in rows.items()}
    for name, d in [("Ogółem", df), *df.groupby("group")]
})
print(table1.to_string())

OUTPUT_DIR = BASE_DIR / "output"
OUTPUT_DIR.mkdir(exist_ok=True)
table1.to_csv(OUTPUT_DIR / "table1.csv")

# ---------------------------------------------------------------------------
# 8. Zmienne jakościowe
# ---------------------------------------------------------------------------
print(df["club"].value_counts())
print(df["club"].value_counts(normalize=True).round(3))
ct = pd.crosstab(df["club"], df["group"], margins=True, margins_name="razem")
print(ct)

# ---------------------------------------------------------------------------
# ĆWICZENIA (rozwiązania: solutions/sol_09.py)
# ---------------------------------------------------------------------------
# 1. Dla czasu sprintu przed interwencją oblicz średnią, medianę, SD, IQR,
#    skośność i 95% CI dla średniej.
# 2. Porównaj SD i MAD dla masy ciała. Dodaj do danych sztuczną wartość 250 kg
#    i sprawdź, która miara zmieniła się bardziej.
# 3. Oblicz odsetek kontuzji z 95% przedziałem Wilsona osobno w każdej grupie.
# 4. Rozbuduj Tabelę 1 o wiersz "Liczba sesji, Me [Q1; Q3]" dla grupy
#    treningowej oraz o wiersz z liczbą i odsetkiem zawodników z klubu A.
