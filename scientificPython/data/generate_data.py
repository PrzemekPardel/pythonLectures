"""
Generator syntetycznego zbioru danych wykorzystywanego w kursie.

Dane opisują fikcyjne badanie interwencyjne: 120 zawodników z trzech klubów
przydzielono losowo do grupy kontrolnej lub treningowej. Przed i po
8-tygodniowym okresie zmierzono VO2max oraz czas biegu na 30 m.

Zbiór celowo zawiera kilka problemów spotykanych w prawdziwych danych:
braki danych, niespójne etykiety kategorii i pojedyncze wartości odstające.
Uruchom skrypt ponownie, aby odtworzyć pliki CSV (ziarno jest stałe).
"""
from pathlib import Path

import numpy as np
import pandas as pd

SEED = 2026
N = 120
DATA_DIR = Path(__file__).resolve().parent


def generate_study(n=N, seed=SEED):
    rng = np.random.default_rng(seed)

    sex = rng.choice(["K", "M"], size=n)
    group = rng.permutation(np.repeat(["kontrolna", "treningowa"], n // 2))
    club = rng.choice(["A", "B", "C"], size=n, p=[0.4, 0.35, 0.25])
    age = rng.integers(18, 36, size=n)

    is_male = (sex == "M").astype(float)
    height = rng.normal(167, 6.5, n) + 12 * is_male
    bmi = rng.normal(22.5, 1.8, n)
    mass = bmi * (height / 100) ** 2

    vo2_pre = rng.normal(44, 5, n) + 6 * is_male - 0.15 * (age - 25)
    training_effect = np.where(group == "treningowa", 3.0, 0.4)
    vo2_post = vo2_pre + training_effect + rng.normal(0, 1.8, n)

    sprint_pre = 4.75 - 0.35 * is_male + rng.normal(0, 0.18, n)
    sprint_effect = np.where(group == "treningowa", -0.08, 0.0)
    sprint_post = sprint_pre + sprint_effect + rng.normal(0, 0.06, n)

    sessions = np.where(group == "treningowa",
                        rng.binomial(24, 0.85, n),
                        0)

    # Ryzyko kontuzji rośnie z liczbą sesji i masą ciała (model logistyczny)
    logit = -3.0 + 0.06 * sessions + 0.03 * (mass - 65)
    injury = rng.binomial(1, 1 / (1 + np.exp(-logit)))

    df = pd.DataFrame({
        "id": np.arange(1, n + 1),
        "sex": sex,
        "age": age,
        "club": club,
        "group": group,
        "height_cm": height.round(1),
        "mass_kg": mass.round(1),
        "vo2max_pre": vo2_pre.round(1),
        "vo2max_post": vo2_post.round(1),
        "sprint30_pre": sprint_pre.round(2),
        "sprint30_post": sprint_post.round(2),
        "sessions": sessions,
        "injury": injury,
    })

    # Problemy typowe dla rzeczywistych danych
    df["sex"] = df["sex"].astype(object)
    df.loc[3, "sex"] = df.loc[3, "sex"].lower()
    df.loc[17, "sex"] = " " + df.loc[17, "sex"]
    df.loc[58, "sex"] = df.loc[58, "sex"].lower() + " "
    df.loc[[5, 40, 77, 101], "vo2max_post"] = np.nan
    df.loc[[12, 66], "mass_kg"] = np.nan
    df.loc[90, "sprint30_pre"] = 47.1  # błąd wprowadzania (brak przecinka)
    return df


def generate_clubs():
    return pd.DataFrame({
        "club": ["A", "B", "C"],
        "city": ["Rzeszów", "Kraków", "Nowy Sącz"],
        "coach_experience_years": [12, 7, 3],
    })


if __name__ == "__main__":
    study = generate_study()
    clubs = generate_clubs()
    study.to_csv(DATA_DIR / "study.csv", index=False)
    clubs.to_csv(DATA_DIR / "clubs.csv", index=False)
    print(f"Zapisano {len(study)} wierszy do {DATA_DIR / 'study.csv'}")
    print(f"Zapisano {len(clubs)} wiersze do {DATA_DIR / 'clubs.csv'}")
