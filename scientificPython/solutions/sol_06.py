"""Rozwiązania ćwiczeń z modułu 06."""
from pathlib import Path

import numpy as np
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
df = pd.read_csv(BASE_DIR / "data" / "study.csv")

# 1. Liczebności klub x grupa
print(pd.crosstab(df["club"], df["group"], margins=True))

# 2. Kontuzje w klubie B
b_injured = df[(df["club"] == "B") & (df["injury"] == 1)]
print("kontuzje w klubie B:", len(b_injured))

# 3. Największa poprawa czasu sprintu
df.loc[df["sprint30_pre"] > 7, "sprint30_pre"] = np.nan   # błędna wartość
df["sprint_change"] = df["sprint30_post"] - df["sprint30_pre"]
print(df.nsmallest(5, "sprint_change")[["id", "group", "sprint_change"]])

# 4. VO2max w grupach wieku
df["age_25"] = np.where(df["age"] < 25, "< 25", ">= 25")
print(df.groupby("age_25")[["vo2max_pre", "vo2max_post"]].mean().round(2))

# 5. Opuszczone sesje
training = df[df["group"] == "treningowa"]
print(f"{(training['sessions'] < 20).mean():.1%}")
