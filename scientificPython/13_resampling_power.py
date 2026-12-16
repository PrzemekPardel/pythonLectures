"""
Moduł 13. Metody symulacyjne: bootstrap, testy permutacyjne, moc testu.

Cele:
- szacować niepewność dowolnej statystyki metodą bootstrap,
- wykonywać testy permutacyjne bez założeń o rozkładzie,
- planować liczebność próby (analiza mocy analityczna i symulacyjna).
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.power import TTestIndPower, TTestPower

BASE_DIR = Path(__file__).resolve().parent
FIG_DIR = BASE_DIR / "output" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(13)

df = pd.read_csv(BASE_DIR / "data" / "study.csv")
df["vo2_change"] = df["vo2max_post"] - df["vo2max_pre"]
trained = df.loc[df["group"] == "treningowa", "vo2_change"].dropna().to_numpy()
control = df.loc[df["group"] == "kontrolna", "vo2_change"].dropna().to_numpy()

# ---------------------------------------------------------------------------
# 1. Bootstrap: implementacja krok po kroku
# ---------------------------------------------------------------------------
# Losujemy ze zwracaniem próby o tej samej liczebności i za każdym razem
# liczymy statystykę. Rozkład tych wartości przybliża rozkład z próby.
B = 10_000
boot_medians = np.array([
    np.median(rng.choice(trained, size=len(trained), replace=True))
    for _ in range(B)
])
ci_low, ci_high = np.percentile(boot_medians, [2.5, 97.5])
print(f"mediana = {np.median(trained):.2f}, "
      f"bootstrap 95% CI (percentylowy) [{ci_low:.2f}; {ci_high:.2f}]")
print(f"bootstrapowy SE mediany = {boot_medians.std(ddof=1):.3f}")

# Wersja wektorowa (szybsza)
idx = rng.integers(0, len(trained), size=(B, len(trained)))
boot_means = trained[idx].mean(axis=1)
print(f"SE średniej: bootstrap {boot_means.std(ddof=1):.3f}, "
      f"wzór {stats.sem(trained):.3f}")

# ---------------------------------------------------------------------------
# 2. Bootstrap w scipy (metoda BCa)
# ---------------------------------------------------------------------------
res = stats.bootstrap((trained,), np.median, n_resamples=B,
                      method="BCa", random_state=rng)
print(f"BCa 95% CI mediany: [{res.confidence_interval.low:.2f}; "
      f"{res.confidence_interval.high:.2f}]")

# Statystyka dla dwóch prób: różnica średnich
def mean_diff(x, y):
    return np.mean(x) - np.mean(y)

res2 = stats.bootstrap((trained, control), mean_diff, n_resamples=B,
                       method="BCa", random_state=rng)
print(f"różnica średnich = {mean_diff(trained, control):.2f}, BCa 95% CI "
      f"[{res2.confidence_interval.low:.2f}; {res2.confidence_interval.high:.2f}]")

# Bootstrap dla współczynnika korelacji (próbkujemy pary obserwacji)
pairs = df[["vo2max_pre", "vo2max_post"]].dropna().to_numpy()
def corr(x, y):
    return np.corrcoef(x, y)[0, 1]
res3 = stats.bootstrap((pairs[:, 0], pairs[:, 1]), corr, paired=True,
                       vectorized=False, n_resamples=2000, random_state=rng)
print(f"r = {corr(pairs[:, 0], pairs[:, 1]):.3f}, 95% CI "
      f"[{res3.confidence_interval.low:.3f}; {res3.confidence_interval.high:.3f}]")

# ---------------------------------------------------------------------------
# 3. Test permutacyjny
# ---------------------------------------------------------------------------
# Przy prawdziwej H0 etykiety grup są wymienne. Mieszamy je wielokrotnie
# i sprawdzamy, jak często różnica jest co najmniej tak duża jak obserwowana.
observed = mean_diff(trained, control)
pooled = np.concatenate([trained, control])
n_t = len(trained)
perm_diffs = np.empty(B)
for i in range(B):
    perm = rng.permutation(pooled)
    perm_diffs[i] = perm[:n_t].mean() - perm[n_t:].mean()
p_perm = (np.sum(np.abs(perm_diffs) >= abs(observed)) + 1) / (B + 1)
print(f"test permutacyjny (własny): p = {p_perm:.4f}")

res4 = stats.permutation_test((trained, control), mean_diff,
                              n_resamples=B, alternative="two-sided",
                              random_state=rng)
print(f"test permutacyjny (scipy): p = {res4.pvalue:.4f}")

fig, ax = plt.subplots(figsize=(5, 3.3))
ax.hist(perm_diffs, bins=50, color="#bbbbbb")
ax.axvline(observed, color="#d62728", label="różnica obserwowana")
ax.set_xlabel("różnica średnich przy permutacji etykiet")
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(FIG_DIR / "13_permutation.png")
plt.close(fig)

# ---------------------------------------------------------------------------
# 4. Analiza mocy: podejście analityczne
# ---------------------------------------------------------------------------
power_ind = TTestIndPower()
n_per_group = power_ind.solve_power(effect_size=0.5, alpha=0.05, power=0.8)
print(f"d = 0.5, moc 80%: n = {np.ceil(n_per_group):.0f} na grupę")
for d in (0.2, 0.5, 0.8):
    n = power_ind.solve_power(effect_size=d, alpha=0.05, power=0.8)
    print(f"  d = {d}: n = {np.ceil(n):.0f} na grupę")

achieved = power_ind.power(effect_size=0.5, nobs1=30, alpha=0.05)
print(f"moc dla n = 30 na grupę i d = 0.5: {achieved:.2f}")

n_paired = TTestPower().solve_power(effect_size=0.5, alpha=0.05, power=0.8)
print(f"pomiary zależne, d_z = 0.5: n = {np.ceil(n_paired):.0f}")

# Krzywe mocy
fig, ax = plt.subplots(figsize=(5, 3.5))
ns = np.arange(5, 151)
for d in (0.2, 0.5, 0.8):
    ax.plot(ns, power_ind.power(effect_size=d, nobs1=ns, alpha=0.05),
            label=f"d = {d}")
ax.axhline(0.8, color="grey", linestyle=":")
ax.set_xlabel("n na grupę")
ax.set_ylabel("moc")
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(FIG_DIR / "13_power_curves.png")
plt.close(fig)

# ---------------------------------------------------------------------------
# 5. Analiza mocy: symulacja
# ---------------------------------------------------------------------------
# Symulacja pozwala ocenić moc dowolnego planu badania, także wtedy,
# gdy nie istnieje gotowy wzór (nierówne grupy, rozkłady nienormalne,
# braki danych, złożone modele).
def simulated_power(n, effect, sd=1.0, reps=2000, test="welch"):
    x = rng.normal(effect, sd, size=(reps, n))
    y = rng.normal(0, sd, size=(reps, n))
    if test == "welch":
        p = stats.ttest_ind(x, y, axis=1, equal_var=False).pvalue
    else:
        p = np.array([stats.mannwhitneyu(a, b).pvalue for a, b in zip(x, y)])
    return np.mean(p < 0.05)

print(f"moc symulacyjna (n = 64, d = 0.5): {simulated_power(64, 0.5):.3f}")
print(f"Mann-Whitney (n = 64, d = 0.5): "
      f"{simulated_power(64, 0.5, reps=500, test='mw'):.3f}")

# Błąd I rodzaju przy prawdziwej H0
print(f"odsetek wyników fałszywie dodatnich przy H0: {simulated_power(30, 0.0):.3f}")

# ---------------------------------------------------------------------------
# 6. Pułapka: zawyżone efekty w badaniach o niskiej mocy
# ---------------------------------------------------------------------------
true_d, n = 0.3, 15
x = rng.normal(true_d, 1, size=(5000, n))
y = rng.normal(0, 1, size=(5000, n))
res = stats.ttest_ind(x, y, axis=1)
d_obs = (x.mean(1) - y.mean(1)) / np.sqrt((x.var(1, ddof=1) + y.var(1, ddof=1)) / 2)
significant = res.pvalue < 0.05
print(f"moc = {significant.mean():.2f}; średnie d wśród istotnych wyników = "
      f"{d_obs[significant].mean():.2f} (prawdziwe d = {true_d})")

# ---------------------------------------------------------------------------
# ĆWICZENIA (rozwiązania: solutions/sol_13.py)
# ---------------------------------------------------------------------------
# 1. Oblicz bootstrapowy 95% CI dla odchylenia standardowego zmiany VO2max
#    w grupie kontrolnej (metoda percentylowa i BCa).
# 2. Wykonaj test permutacyjny dla różnicy median zmiany VO2max między
#    grupami.
# 3. Ile osób na grupę potrzeba, aby z mocą 90% wykryć efekt d = 0.4
#    przy alfa = 0.05 (test dwustronny)?
# 4. Symulacyjnie oszacuj moc testu Welcha dla grup 20 i 40 osób, gdy
#    różnica średnich wynosi 0.6 SD, a SD w mniejszej grupie jest dwa razy
#    większe.
