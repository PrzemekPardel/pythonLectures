"""Rozwiązania ćwiczeń z modułu 08."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy import stats

BASE_DIR = Path(__file__).resolve().parent.parent
FIG_DIR = BASE_DIR / "output" / "figures" / "solutions"
FIG_DIR.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(BASE_DIR / "data" / "study.csv")
df["sex"] = df["sex"].str.strip().str.upper()
df.loc[df["sprint30_pre"] > 7, "sprint30_pre"] = np.nan
df["sprint_change"] = df["sprint30_post"] - df["sprint30_pre"]
df["vo2_change"] = df["vo2max_post"] - df["vo2max_pre"]

# 1. Histogram z liniami średniej i mediany
s = df["sprint30_pre"].dropna()
fig, ax = plt.subplots(figsize=(5, 3.5))
ax.hist(s, bins=15, color="#cccccc", edgecolor="white")
ax.axvline(s.mean(), color="black", linestyle="-", label=f"średnia {s.mean():.2f}")
ax.axvline(s.median(), color="black", linestyle="--", label=f"mediana {s.median():.2f}")
ax.set_xlabel("czas 30 m przed [s]")
ax.set_ylabel("liczba zawodników")
ax.legend(frameon=False)
fig.tight_layout()
fig.savefig(FIG_DIR / "ex1_hist.png", dpi=300)
plt.close(fig)

# 2. Wykres skrzypcowy z punktami
fig, ax = plt.subplots(figsize=(4.5, 3.8))
sns.violinplot(df, x="group", y="sprint_change", inner=None, color="#dddddd", ax=ax)
sns.stripplot(df, x="group", y="sprint_change", color="black", size=3,
              alpha=0.6, ax=ax)
ax.axhline(0, color="black", linewidth=0.5)
ax.set_xlabel("")
ax.set_ylabel("zmiana czasu 30 m [s]")
fig.tight_layout()
fig.savefig(FIG_DIR / "ex2_violin.png", dpi=300)
plt.close(fig)

# 3. Masa a wzrost z liniami regresji dla płci
g = sns.lmplot(df, x="height_cm", y="mass_kg", hue="sex", height=4,
               scatter_kws={"s": 15})
g.set_axis_labels("wzrost [cm]", "masa [kg]")
g.savefig(FIG_DIR / "ex3_lmplot.png", dpi=300)
plt.close(g.figure)

# 4. Trzy wykresy Q-Q
fig, axes = plt.subplots(1, 3, figsize=(11, 3.5))
for ax, col in zip(axes, ["vo2max_pre", "vo2max_post", "vo2_change"]):
    stats.probplot(df[col].dropna(), dist="norm", plot=ax)
    ax.set_title(col)
fig.tight_layout()
fig.savefig(FIG_DIR / "ex4_qq.png", dpi=300)
fig.savefig(FIG_DIR / "ex4_qq.pdf")
plt.close(fig)

print(sorted(p.name for p in FIG_DIR.iterdir()))
