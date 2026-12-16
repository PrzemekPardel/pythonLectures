"""
Moduł 12. Korelacja i regresja.

Cele:
- obliczać i interpretować korelacje Pearsona, Spearmana i Kendalla,
- dopasowywać modele regresji liniowej i logistycznej (statsmodels),
- interpretować współczynniki, sprawdzać założenia modelu,
- analizować dane przed-po metodą ANCOVA.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf
from scipy import stats
from statsmodels.stats.outliers_influence import variance_inflation_factor

BASE_DIR = Path(__file__).resolve().parent
FIG_DIR = BASE_DIR / "output" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(BASE_DIR / "data" / "study.csv")
df["sex"] = df["sex"].str.strip().str.upper()
df.loc[df["sprint30_pre"] > 7, "sprint30_pre"] = np.nan
df["vo2_change"] = df["vo2max_post"] - df["vo2max_pre"]
df["bmi"] = df["mass_kg"] / (df["height_cm"] / 100) ** 2

# ---------------------------------------------------------------------------
# 1. Korelacja
# ---------------------------------------------------------------------------
sub = df[["vo2max_pre", "sprint30_pre"]].dropna()
r = stats.pearsonr(sub["vo2max_pre"], sub["sprint30_pre"])
ci = r.confidence_interval(0.95)
print(f"Pearson: r = {r.statistic:.2f}, 95% CI [{ci.low:.2f}; {ci.high:.2f}], "
      f"p = {r.pvalue:.4f}")
rho = stats.spearmanr(sub["vo2max_pre"], sub["sprint30_pre"])
print(f"Spearman: rho = {rho.statistic:.2f}, p = {rho.pvalue:.4f}")
tau = stats.kendalltau(sub["vo2max_pre"], sub["sprint30_pre"])
print(f"Kendall: tau = {tau.statistic:.2f}")

# Macierz korelacji w pandas
cols = ["age", "height_cm", "mass_kg", "vo2max_pre", "sprint30_pre"]
print(df[cols].corr(method="pearson").round(2))
print(df[cols].corr(method="spearman").round(2))

# Ta sama korelacja, różne relacje: kwartet Anscombe'a
anscombe = pd.DataFrame({
    "x": [10, 8, 13, 9, 11, 14, 6, 4, 12, 7, 5],
    "y1": [8.04, 6.95, 7.58, 8.81, 8.33, 9.96, 7.24, 4.26, 10.84, 4.82, 5.68],
    "y2": [9.14, 8.14, 8.74, 8.77, 9.26, 8.10, 6.13, 3.10, 9.13, 7.26, 4.74],
})
print(anscombe.corr().round(3))   # r ≈ 0.82 w obu przypadkach

# Korelacja częściowa: VO2max - sprint z kontrolą płci
resid = lambda y, X: sm.OLS(y, sm.add_constant(X)).fit().resid
part = df.dropna(subset=["vo2max_pre", "sprint30_pre"])
male = (part["sex"] == "M").astype(float)
r_partial = stats.pearsonr(resid(part["vo2max_pre"], male),
                           resid(part["sprint30_pre"], male))
print(f"korelacja częściowa (kontrola płci): r = {r_partial.statistic:.2f}")

# ---------------------------------------------------------------------------
# 2. Regresja liniowa prosta
# ---------------------------------------------------------------------------
lr = stats.linregress(sub["vo2max_pre"], sub["sprint30_pre"])
print(f"sprint = {lr.intercept:.3f} + {lr.slope:.4f} * VO2max, "
      f"R^2 = {lr.rvalue ** 2:.3f}")

# statsmodels: zapis formułowy jak w R
model = smf.ols("sprint30_pre ~ vo2max_pre", data=df).fit()
print(model.summary())
print(model.params, model.conf_int(), model.rsquared, sep="\n")

# ---------------------------------------------------------------------------
# 3. Regresja wieloraka i zmienne jakościowe
# ---------------------------------------------------------------------------
# C() oznacza zmienną kategorialną; poziom odniesienia ustalamy przez
# Treatment(reference=...)
model2 = smf.ols(
    "vo2max_pre ~ age + bmi + C(sex, Treatment(reference='K')) + C(club)",
    data=df).fit()
print(model2.summary().tables[1])

# Standaryzowane współczynniki (beta): model na zmiennych standaryzowanych
z = df[["vo2max_pre", "age", "bmi"]].dropna()
z = (z - z.mean()) / z.std()
print(smf.ols("vo2max_pre ~ age + bmi", data=z).fit().params.round(3))

# Interakcja: czy efekt wieku zależy od płci?
model3 = smf.ols("vo2max_pre ~ age * C(sex)", data=df).fit()
print(model3.params.round(3))

# Porównanie modeli zagnieżdżonych (test F)
m_small = smf.ols("vo2max_pre ~ age + C(sex)", data=df.dropna(subset=["bmi"])).fit()
m_big = smf.ols("vo2max_pre ~ age + C(sex) + bmi + C(club)",
                data=df.dropna(subset=["bmi"])).fit()
print(sm.stats.anova_lm(m_small, m_big))
print(f"AIC: {m_small.aic:.1f} vs {m_big.aic:.1f}")

# ---------------------------------------------------------------------------
# 4. Diagnostyka modelu
# ---------------------------------------------------------------------------
fitted, resid_ = model2.fittedvalues, model2.resid
fig, axes = plt.subplots(1, 3, figsize=(11, 3.3))
axes[0].scatter(fitted, resid_, s=12, alpha=0.7)
axes[0].axhline(0, color="black", linewidth=0.7)
axes[0].set_xlabel("wartości dopasowane")
axes[0].set_ylabel("reszty")
axes[0].set_title("Liniowość i homoskedastyczność")
sm.qqplot(resid_, line="s", ax=axes[1], markersize=3)
axes[1].set_title("Normalność reszt")
influence = model2.get_influence()
axes[2].stem(influence.cooks_distance[0], markerfmt=",")
axes[2].set_title("Odległość Cooka")
fig.tight_layout()
fig.savefig(FIG_DIR / "12_diagnostics.png")
plt.close(fig)

print(f"Breusch-Pagan p = {sm.stats.het_breuschpagan(resid_, model2.model.exog)[1]:.3f}")
print(f"Shapiro-Wilk reszt p = {stats.shapiro(resid_).pvalue:.3f}")

# Współliniowość: VIF > 5-10 sygnalizuje problem
X = model2.model.exog
vif = pd.Series([variance_inflation_factor(X, i) for i in range(1, X.shape[1])],
                index=model2.model.exog_names[1:])
print(vif.round(2))

# Odporne błędy standardowe (HC3) przy heteroskedastyczności
print(model2.get_robustcov_results(cov_type="HC3").summary().tables[1])

# ---------------------------------------------------------------------------
# 5. Analiza danych przed-po: ANCOVA
# ---------------------------------------------------------------------------
# W badaniu randomizowanym model z pomiarem wyjściowym jako kowariantą
# daje zwykle dokładniejsze oszacowanie efektu niż porównanie zmian.
ancova = smf.ols("vo2max_post ~ vo2max_pre + C(group)", data=df).fit()
effect = ancova.params["C(group)[T.treningowa]"]
ci = ancova.conf_int().loc["C(group)[T.treningowa]"]
print(f"efekt interwencji (ANCOVA): {effect:.2f} [{ci[0]:.2f}; {ci[1]:.2f}], "
      f"p = {ancova.pvalues['C(group)[T.treningowa]']:.2g}")

change_model = smf.ols("vo2_change ~ C(group)", data=df).fit()
print(f"efekt (analiza zmian): {change_model.params.iloc[1]:.2f}, "
      f"SE = {change_model.bse.iloc[1]:.3f} vs SE ANCOVA = "
      f"{ancova.bse['C(group)[T.treningowa]']:.3f}")

# Predykcja dla nowych obserwacji
new = pd.DataFrame({"vo2max_pre": [40, 50], "group": ["treningowa", "treningowa"]})
print(ancova.get_prediction(new).summary_frame(alpha=0.05).round(2))

# ---------------------------------------------------------------------------
# 6. Regresja logistyczna
# ---------------------------------------------------------------------------
logit = smf.logit("injury ~ sessions + mass_kg + C(sex)", data=df).fit(disp=False)
print(logit.summary().tables[1])
odds = pd.DataFrame({
    "OR": np.exp(logit.params),
    "CI_low": np.exp(logit.conf_int()[0]),
    "CI_high": np.exp(logit.conf_int()[1]),
}).round(3)
print(odds)
# OR dla sessions: zmiana szans kontuzji przy jednej dodatkowej sesji.
print(f"OR dla 10 sesji: {np.exp(10 * logit.params['sessions']):.2f}")

pred = logit.predict(pd.DataFrame({"sessions": [0, 24], "mass_kg": [70, 70],
                                   "sex": ["M", "M"]}))
print("przewidywane prawdopodobieństwo kontuzji:", pred.round(3).tolist())

# ---------------------------------------------------------------------------
# ĆWICZENIA (rozwiązania: solutions/sol_12.py)
# ---------------------------------------------------------------------------
# 1. Oblicz korelację Pearsona i Spearmana między masą ciała a wzrostem
#    osobno dla kobiet i mężczyzn.
# 2. Dopasuj model sprint30_pre ~ vo2max_pre + C(sex). Jak zmienia się
#    współczynnik VO2max po uwzględnieniu płci? Wyjaśnij dlaczego.
# 3. Wykonaj ANCOVA dla czasu sprintu (sprint30_post ~ sprint30_pre + grupa).
#    Podaj efekt interwencji z 95% CI.
# 4. Sprawdź w modelu ANCOVA dla VO2max, czy efekt interwencji różni się
#    między płciami (interakcja grupa x płeć).
# 5. W regresji logistycznej z punktu 6 dodaj wiek. Czy model się poprawił
#    (porównaj AIC)?
