"""
Moduł 08. Wizualizacja danych: matplotlib i seaborn.

Cele:
- zbudować wykres od podstaw w matplotlib (figura, osie, etykiety),
- dobrać typ wykresu do pytania badawczego,
- pokazywać rozkład danych, a nie tylko średnie,
- zapisywać wykresy w jakości publikacyjnej.

Wykresy zapisywane są w katalogu output/figures.
"""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

BASE_DIR = Path(__file__).resolve().parent
FIG_DIR = BASE_DIR / "output" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(BASE_DIR / "data" / "study.csv")
df["sex"] = df["sex"].str.strip().str.upper()
df.loc[df["sprint30_pre"] > 7, "sprint30_pre"] = np.nan
df["vo2_change"] = df["vo2max_post"] - df["vo2max_pre"]

# Wspólne ustawienia wyglądu
plt.rcParams.update({
    "figure.dpi": 100,
    "savefig.dpi": 300,
    "font.size": 10,
    "axes.spines.top": False,
    "axes.spines.right": False,
})
GROUP_COLORS = {"kontrolna": "#7f7f7f", "treningowa": "#1f77b4"}

# ---------------------------------------------------------------------------
# 1. Anatomia wykresu: Figure i Axes
# ---------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(5, 3.5))
x = np.linspace(0, 4 * np.pi, 200)
ax.plot(x, np.sin(x), label="sin(x)")
ax.plot(x, np.cos(x), linestyle="--", label="cos(x)")
ax.set_xlabel("x [rad]")
ax.set_ylabel("wartość")
ax.set_title("Interfejs obiektowy matplotlib")
ax.axhline(0, color="black", linewidth=0.5)
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(FIG_DIR / "01_anatomy.png")
plt.close(fig)

# ---------------------------------------------------------------------------
# 2. Rozkład jednej zmiennej: histogram i wykres gęstości
# ---------------------------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(9, 3.5))
axes[0].hist(df["vo2max_pre"], bins=15, color="#1f77b4", edgecolor="white")
axes[0].set_xlabel("VO2max przed [ml/kg/min]")
axes[0].set_ylabel("liczba zawodników")
axes[0].set_title("Histogram")

sns.kdeplot(data=df, x="vo2max_pre", hue="sex", fill=True, ax=axes[1])
axes[1].set_xlabel("VO2max przed [ml/kg/min]")
axes[1].set_title("Gęstość w podziale na płeć")
fig.tight_layout()
fig.savefig(FIG_DIR / "02_distribution.png")
plt.close(fig)

# ---------------------------------------------------------------------------
# 3. Porównanie grup: pokaż obserwacje, nie tylko słupki
# ---------------------------------------------------------------------------
# Wykres słupkowy ze średnią ukrywa rozkład i liczebność. Lepiej użyć
# wykresu pudełkowego lub skrzypcowego z nałożonymi punktami.
fig, axes = plt.subplots(1, 2, figsize=(9, 3.8), sharey=True)
sns.barplot(data=df, x="group", y="vo2_change", hue="group",
            palette=GROUP_COLORS, errorbar=("ci", 95), ax=axes[0])
axes[0].set_title("Średnia i 95% CI")

sns.boxplot(data=df, x="group", y="vo2_change", hue="group",
            palette=GROUP_COLORS, width=0.5, showfliers=False, ax=axes[1])
sns.stripplot(data=df, x="group", y="vo2_change", color="black",
              alpha=0.5, size=3, jitter=0.15, ax=axes[1])
axes[1].set_title("Wykres pudełkowy z obserwacjami")
for ax in axes:
    ax.set_xlabel("")
    ax.axhline(0, color="black", linewidth=0.5)
axes[0].set_ylabel("zmiana VO2max [ml/kg/min]")
fig.tight_layout()
fig.savefig(FIG_DIR / "03_group_comparison.png")
plt.close(fig)

# ---------------------------------------------------------------------------
# 4. Pomiary powtarzane: wykres przed-po
# ---------------------------------------------------------------------------
fig, axes = plt.subplots(1, 2, figsize=(8, 4), sharey=True)
for ax, (group, data) in zip(axes, df.groupby("group")):
    data = data.dropna(subset=["vo2max_post"])
    for _, row in data.iterrows():
        ax.plot([0, 1], [row["vo2max_pre"], row["vo2max_post"]],
                color=GROUP_COLORS[group], alpha=0.3, linewidth=0.8)
    ax.plot([0, 1], [data["vo2max_pre"].mean(), data["vo2max_post"].mean()],
            color="black", linewidth=2.5, marker="o")
    ax.set_xticks([0, 1], ["przed", "po"])
    ax.set_xlim(-0.2, 1.2)
    ax.set_title(f"grupa {group}")
axes[0].set_ylabel("VO2max [ml/kg/min]")
fig.tight_layout()
fig.savefig(FIG_DIR / "04_pre_post.png")
plt.close(fig)

# ---------------------------------------------------------------------------
# 5. Zależność dwóch zmiennych: wykres rozrzutu z linią regresji
# ---------------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(5, 4))
sns.regplot(data=df, x="vo2max_pre", y="vo2max_post",
            scatter_kws={"s": 15, "alpha": 0.6}, ax=ax)
lims = [df[["vo2max_pre", "vo2max_post"]].min().min() - 1,
        df[["vo2max_pre", "vo2max_post"]].max().max() + 1]
ax.plot(lims, lims, color="grey", linestyle=":", label="y = x")
ax.set_xlabel("VO2max przed")
ax.set_ylabel("VO2max po")
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(FIG_DIR / "05_scatter.png")
plt.close(fig)

# Wiele paneli według kategorii (seaborn tworzy własną figurę)
g = sns.lmplot(data=df, x="vo2max_pre", y="vo2max_post", hue="group",
               col="sex", palette=GROUP_COLORS, height=3.5,
               scatter_kws={"s": 12})
g.set_axis_labels("VO2max przed", "VO2max po")
g.savefig(FIG_DIR / "06_facets.png")
plt.close(g.figure)

# ---------------------------------------------------------------------------
# 6. Macierz korelacji
# ---------------------------------------------------------------------------
num_cols = ["age", "height_cm", "mass_kg", "vo2max_pre",
            "sprint30_pre", "sessions"]
corr = df[num_cols].corr()
fig, ax = plt.subplots(figsize=(5.5, 4.5))
sns.heatmap(corr, annot=True, fmt=".2f", cmap="RdBu_r", vmin=-1, vmax=1,
            square=True, cbar_kws={"label": "r Pearsona"}, ax=ax)
fig.tight_layout()
fig.savefig(FIG_DIR / "07_correlation.png")
plt.close(fig)

# ---------------------------------------------------------------------------
# 7. Wykres kwantyl-kwantyl (ocena normalności)
# ---------------------------------------------------------------------------
from scipy import stats

fig, ax = plt.subplots(figsize=(4, 4))
stats.probplot(df["vo2_change"].dropna(), dist="norm", plot=ax)
ax.set_title("Q-Q: zmiana VO2max")
fig.tight_layout()
fig.savefig(FIG_DIR / "08_qq.png")
plt.close(fig)

# ---------------------------------------------------------------------------
# 8. Figura wielopanelowa do publikacji
# ---------------------------------------------------------------------------
fig, axes = plt.subplots(2, 2, figsize=(7.5, 6))
sns.histplot(df, x="vo2max_pre", hue="sex", element="step", ax=axes[0, 0])
axes[0, 0].set_xlabel("VO2max przed [ml/kg/min]")
axes[0, 0].set_ylabel("liczba zawodników")

sns.boxplot(df, x="club", y="vo2_change", hue="group", order=["A", "B", "C"],
            palette=GROUP_COLORS, ax=axes[0, 1])
axes[0, 1].set_xlabel("klub")
axes[0, 1].set_ylabel("zmiana VO2max")
axes[0, 1].legend(title="", frameon=False, loc="lower right", fontsize=8)

trained = df[df["group"] == "treningowa"]
sns.scatterplot(trained, x="sessions", y="vo2_change", hue="injury",
                ax=axes[1, 0], s=20)
axes[1, 0].set_xlabel("liczba sesji (grupa treningowa)")
axes[1, 0].set_ylabel("zmiana VO2max")
axes[1, 0].legend(title="kontuzja", frameon=False, fontsize=8)
injury_rate = df.groupby("group")["injury"].mean() * 100
axes[1, 1].bar(injury_rate.index, injury_rate.values,
               color=[GROUP_COLORS[g] for g in injury_rate.index])
axes[1, 1].set_ylabel("kontuzje [%]")
for ax, letter in zip(axes.flat, "ABCD"):
    ax.text(-0.15, 1.05, letter, transform=ax.transAxes,
            fontsize=12, fontweight="bold")
fig.tight_layout()
fig.savefig(FIG_DIR / "09_multipanel.png")
fig.savefig(FIG_DIR / "09_multipanel.pdf")   # format wektorowy
plt.close(fig)

print("Zapisano wykresy:", sorted(p.name for p in FIG_DIR.iterdir()))

# Przy pracy interaktywnej (np. w Jupyter lub IDE) zamiast plt.close(fig)
# można wywołać plt.show(), aby wyświetlić wykres na ekranie.

# ---------------------------------------------------------------------------
# ĆWICZENIA (rozwiązania: solutions/sol_08.py)
# ---------------------------------------------------------------------------
# 1. Narysuj histogram czasu sprintu przed interwencją z pionową linią
#    w miejscu średniej i mediany (różne style linii, legenda).
# 2. Przygotuj wykres skrzypcowy zmiany czasu sprintu w grupach z nałożonymi
#    punktami obserwacji.
# 3. Narysuj wykres rozrzutu masy ciała względem wzrostu, kolorując punkty
#    według płci, i dodaj osobne linie regresji dla każdej płci.
# 4. Przygotuj figurę 1 x 3 z wykresami Q-Q dla VO2max przed, VO2max po
#    i zmiany VO2max. Zapisz ją w formacie PNG (300 dpi) i PDF.
