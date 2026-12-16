"""Rozwiązania ćwiczeń z modułu 13."""
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.power import TTestIndPower

BASE_DIR = Path(__file__).resolve().parent.parent
df = pd.read_csv(BASE_DIR / "data" / "study.csv")
df["vo2_change"] = df["vo2max_post"] - df["vo2max_pre"]
trained = df.loc[df["group"] == "treningowa", "vo2_change"].dropna().to_numpy()
control = df.loc[df["group"] == "kontrolna", "vo2_change"].dropna().to_numpy()
rng = np.random.default_rng(13)

# 1. CI dla SD w grupie kontrolnej
sd = lambda x: np.std(x, ddof=1)
for method in ("percentile", "BCa"):
    res = stats.bootstrap((control,), sd, n_resamples=5000,
                          method=method, random_state=rng)
    ci = res.confidence_interval
    print(f"SD = {sd(control):.3f}, {method}: [{ci.low:.3f}; {ci.high:.3f}]")


# 2. Test permutacyjny dla różnicy median
def median_diff(x, y):
    return np.median(x) - np.median(y)


res = stats.permutation_test((trained, control), median_diff,
                             n_resamples=10_000, random_state=rng)
print(f"różnica median = {median_diff(trained, control):.2f}, p = {res.pvalue:.4f}")

# 3. Liczebność dla d = 0.4 i mocy 90%
n = TTestIndPower().solve_power(effect_size=0.4, alpha=0.05, power=0.9)
print(f"n = {np.ceil(n):.0f} na grupę")


# 4. Moc przy nierównych grupach i wariancjach
def power_unequal(reps=5000):
    small = rng.normal(0.6, 2.0, size=(reps, 20))
    large = rng.normal(0.0, 1.0, size=(reps, 40))
    p = stats.ttest_ind(small, large, axis=1, equal_var=False).pvalue
    return np.mean(p < 0.05)


print(f"moc symulacyjna: {power_unequal():.3f}")
# Różnica 0.6 SD odnosi się tu do SD większej grupy (1.0); duża wariancja
# w mniejszej grupie znacząco obniża moc.
