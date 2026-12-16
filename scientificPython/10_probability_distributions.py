"""
Moduł 10. Rozkłady prawdopodobieństwa i rozkład z próby.

Cele:
- posługiwać się funkcjami gęstości, dystrybuantami i kwantylami (scipy.stats),
- znać podstawowe rozkłady ciągłe i dyskretne,
- rozumieć centralne twierdzenie graniczne i błąd standardowy,
- oceniać zgodność danych z rozkładem normalnym.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

BASE_DIR = Path(__file__).resolve().parent
FIG_DIR = BASE_DIR / "output" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(10)

# ---------------------------------------------------------------------------
# 1. Rozkład normalny: pdf, cdf, ppf, sf
# ---------------------------------------------------------------------------
# Obiekty rozkładów w scipy mają wspólny interfejs:
#   pdf/pmf - gęstość / funkcja prawdopodobieństwa
#   cdf     - dystrybuanta P(X <= x)
#   sf      - funkcja przeżycia P(X > x) = 1 - cdf
#   ppf     - kwantyl (odwrotność dystrybuanty)
#   rvs     - losowanie
vo2 = stats.norm(loc=45, scale=5)
print(f"gęstość w 45: {vo2.pdf(45):.4f}")
print(f"P(X < 40) = {vo2.cdf(40):.4f}")
print(f"P(X > 55) = {vo2.sf(55):.4f}")
print(f"P(40 < X < 50) = {vo2.cdf(50) - vo2.cdf(40):.4f}")   # ok. 68%
print(f"90. percentyl = {vo2.ppf(0.90):.2f}")
print(f"wartości krytyczne z: {stats.norm.ppf([0.025, 0.975]).round(3)}")
print(vo2.rvs(size=5, random_state=rng).round(1))

# Reguła 68-95-99.7
for k in (1, 2, 3):
    print(k, round(stats.norm.cdf(k) - stats.norm.cdf(-k), 4))

# ---------------------------------------------------------------------------
# 2. Rozkłady używane w testach: t, chi-kwadrat, F
# ---------------------------------------------------------------------------
for df_ in (2, 5, 30, 1000):
    print(f"t({df_}): wartość krytyczna dwustronna = {stats.t.ppf(0.975, df_):.3f}")
print(f"chi2(3), wartość krytyczna: {stats.chi2.ppf(0.95, 3):.3f}")
print(f"F(2, 57), wartość krytyczna: {stats.f.ppf(0.95, 2, 57):.3f}")

# Wartość p z obserwowanej statystyki
t_obs, df_t = 2.31, 58
print(f"p dwustronne = {2 * stats.t.sf(abs(t_obs), df_t):.4f}")

# ---------------------------------------------------------------------------
# 3. Rozkłady dyskretne
# ---------------------------------------------------------------------------
# Dwumianowy: liczba sukcesów w n próbach
b = stats.binom(n=20, p=0.15)
print(f"P(X = 3) = {b.pmf(3):.4f}, P(X >= 6) = {b.sf(5):.4f}, E[X] = {b.mean()}")

# Poissona: liczba zdarzeń w jednostce czasu
pois = stats.poisson(mu=2.5)
print([round(pois.pmf(k), 3) for k in range(6)])

# ---------------------------------------------------------------------------
# 4. Wykres rozkładów
# ---------------------------------------------------------------------------
fig, axes = plt.subplots(1, 3, figsize=(11, 3.2))
xs = np.linspace(-4, 4, 300)
axes[0].plot(xs, stats.norm.pdf(xs), label="N(0, 1)", color="black")
for df_ in (1, 3, 10):
    axes[0].plot(xs, stats.t.pdf(xs, df_), label=f"t({df_})", alpha=0.8)
axes[0].legend(frameon=False)
axes[0].set_title("Normalny i t-Studenta")

xs = np.linspace(0, 20, 300)
for df_ in (2, 4, 8):
    axes[1].plot(xs, stats.chi2.pdf(xs, df_), label=f"chi2({df_})")
axes[1].legend(frameon=False)
axes[1].set_title("Chi-kwadrat")

ks = np.arange(0, 11)
axes[2].bar(ks, stats.binom.pmf(ks, 10, 0.3), color="#1f77b4")
axes[2].set_title("Dwumianowy (n = 10, p = 0.3)")
fig.tight_layout()
fig.savefig(FIG_DIR / "10_distributions.png")
plt.close(fig)

# ---------------------------------------------------------------------------
# 5. Centralne twierdzenie graniczne
# ---------------------------------------------------------------------------
# Populacja silnie skośna (rozkład wykładniczy, średnia 1, SD 1).
# Rozkład średnich z prób zbliża się do normalnego wraz ze wzrostem n,
# a jego odchylenie standardowe wynosi sigma / sqrt(n).
fig, axes = plt.subplots(1, 4, figsize=(12, 3))
for ax, n in zip(axes, (1, 5, 30, 100)):
    means = rng.exponential(scale=1, size=(10_000, n)).mean(axis=1)
    ax.hist(means, bins=50, density=True, color="#1f77b4", alpha=0.7)
    grid = np.linspace(means.min(), means.max(), 200)
    ax.plot(grid, stats.norm.pdf(grid, 1, 1 / np.sqrt(n)), color="black")
    ax.set_title(f"n = {n}")
    print(f"n = {n:3d}: SD średnich = {means.std():.3f}, "
          f"teoretyczny SE = {1 / np.sqrt(n):.3f}")
fig.suptitle("Rozkład średniej z próby (populacja wykładnicza)")
fig.tight_layout()
fig.savefig(FIG_DIR / "10_clt.png")
plt.close(fig)

# ---------------------------------------------------------------------------
# 6. Interpretacja przedziału ufności (symulacja)
# ---------------------------------------------------------------------------
# 95% przedziałów skonstruowanych tą metodą obejmuje prawdziwą średnią.
true_mu, sigma, n, reps = 45, 5, 20, 5000
samples = rng.normal(true_mu, sigma, size=(reps, n))
m = samples.mean(axis=1)
se = samples.std(axis=1, ddof=1) / np.sqrt(n)
t_crit = stats.t.ppf(0.975, n - 1)
covered = (m - t_crit * se <= true_mu) & (true_mu <= m + t_crit * se)
print(f"pokrycie 95% CI w symulacji: {covered.mean():.3f}")

# ---------------------------------------------------------------------------
# 7. Ocena normalności
# ---------------------------------------------------------------------------
df = pd.read_csv(BASE_DIR / "data" / "study.csv")
change = (df["vo2max_post"] - df["vo2max_pre"]).dropna()

w, p_sw = stats.shapiro(change)
print(f"Shapiro-Wilk: W = {w:.3f}, p = {p_sw:.3f}")
k2 = stats.normaltest(change)          # test D'Agostino-Pearsona
print(f"D'Agostino-Pearson: K2 = {k2.statistic:.3f}, p = {k2.pvalue:.3f}")

# Testy normalności przy dużych próbach wykrywają nieistotne praktycznie
# odchylenia, a przy małych mają niską moc. Decyzję warto opierać przede
# wszystkim na wykresie Q-Q i znajomości mechanizmu generującego dane.
for n in (20, 5000):
    sample = rng.standard_t(df=10, size=n)   # prawie normalny
    print(f"t(10), n = {n}: p Shapiro-Wilka = {stats.shapiro(sample).pvalue:.3f}")

# Dopasowanie parametrów rozkładu metodą największej wiarygodności
mu_hat, sigma_hat = stats.norm.fit(change)
print(f"dopasowany N({mu_hat:.2f}, {sigma_hat:.2f})")

# ---------------------------------------------------------------------------
# ĆWICZENIA (rozwiązania: solutions/sol_10.py)
# ---------------------------------------------------------------------------
# 1. Wzrost kobiet ma rozkład N(167, 6.5). Jaki odsetek kobiet ma ponad
#    180 cm? Jaki wzrost wyznacza górne 5% populacji?
# 2. Odsetek kontuzji w sezonie wynosi 12%. Jakie jest prawdopodobieństwo,
#    że w drużynie 25 zawodników kontuzji dozna co najmniej 6 osób?
# 3. Powtórz symulację pokrycia przedziału ufności dla n = 5 z populacji
#    wykładniczej (scale = 1). Czy pokrycie nadal wynosi około 95%?
# 4. Wyznacz wartość p dla statystyki chi2 = 9.2 przy 3 stopniach swobody.
