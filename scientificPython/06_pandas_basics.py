"""
Moduł 06. pandas: wczytywanie, eksploracja i selekcja danych tabelarycznych.

Cele:
- wczytać dane z pliku CSV do obiektu DataFrame,
- obejrzeć strukturę danych i typy kolumn,
- wybierać wiersze i kolumny (loc, iloc, filtrowanie warunkami),
- tworzyć nowe zmienne i sortować dane.
"""
from pathlib import Path

import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).resolve().parent / "data"

# ---------------------------------------------------------------------------
# 1. Series i DataFrame
# ---------------------------------------------------------------------------
s = pd.Series([44.1, 39.8, 50.2], index=["Ala", "Ola", "Ewa"], name="vo2max")
print(s)
print(s["Ola"], s.mean(), s.idxmax())

small = pd.DataFrame({
    "id": [1, 2, 3],
    "group": ["T", "K", "T"],
    "vo2max": [44.1, 39.8, 50.2],
})
print(small)

# ---------------------------------------------------------------------------
# 2. Wczytanie danych i pierwszy przegląd
# ---------------------------------------------------------------------------
df = pd.read_csv(DATA_DIR / "study.csv")
# Inne formaty: pd.read_excel("plik.xlsx", sheet_name="Arkusz1"),
# pd.read_csv("plik.csv", sep=";", decimal=",") dla polskich ustawień Excela.

print(df.shape)              # (wiersze, kolumny)
print(df.head())
print(df.tail(3))
print(df.columns.tolist())
print(df.dtypes)
df.info()
print(df.describe().round(2))                    # zmienne liczbowe
print(df.select_dtypes(exclude="number").describe())  # zmienne tekstowe
print(df["group"].value_counts())
print(df["sex"].unique())                        # niespójne etykiety!
print(df.isna().sum())                           # braki danych w kolumnach

# ---------------------------------------------------------------------------
# 3. Wybór kolumn
# ---------------------------------------------------------------------------
print(df["age"].head())                          # jedna kolumna -> Series
print(df[["id", "group", "vo2max_pre"]].head())  # lista kolumn -> DataFrame
vo2_cols = [c for c in df.columns if c.startswith("vo2")]
print(df[vo2_cols].head(3))
print(df.filter(like="sprint").head(3))

# ---------------------------------------------------------------------------
# 4. Wybór wierszy: loc (etykiety) i iloc (pozycje)
# ---------------------------------------------------------------------------
print(df.iloc[0])                                # pierwszy wiersz
print(df.iloc[:5, :4])                           # 5 wierszy, 4 kolumny
print(df.loc[10:12, ["id", "age", "group"]])     # loc: zakres włącznie!

# Filtrowanie warunkami logicznymi
training = df[df["group"] == "treningowa"]
print(len(training))

older_training = df[(df["group"] == "treningowa") & (df["age"] >= 30)]
print(older_training[["id", "age", "vo2max_pre"]])

print(df[df["club"].isin(["A", "C"])].shape)
print(df[df["vo2max_post"].isna()][["id", "group", "vo2max_post"]])

# query: czytelna alternatywa dla złożonych warunków
print(df.query("group == 'treningowa' and sessions < 18")[["id", "sessions"]])

# loc z warunkiem i wyborem kolumn
print(df.loc[df["injury"] == 1, ["id", "sessions", "mass_kg"]].head())

# ---------------------------------------------------------------------------
# 5. Nowe zmienne
# ---------------------------------------------------------------------------
df["bmi"] = df["mass_kg"] / (df["height_cm"] / 100) ** 2
df["vo2_change"] = df["vo2max_post"] - df["vo2max_pre"]
df["vo2_change_pct"] = 100 * df["vo2_change"] / df["vo2max_pre"]
df["age_group"] = pd.cut(df["age"], bins=[17, 24, 29, 35],
                         labels=["18-24", "25-29", "30-35"])
df["improved"] = np.where(df["vo2_change"] > 0, "tak", "nie")
df["is_training"] = (df["group"] == "treningowa").astype(int)
print(df[["id", "bmi", "vo2_change", "vo2_change_pct", "age_group"]]
      .head().round(2))

# assign: tworzenie kolumn w łańcuchu operacji, bez modyfikacji oryginału
summary_view = (
    df.assign(speed_pre=lambda d: 30 / d["sprint30_pre"])
      .loc[:, ["id", "sprint30_pre", "speed_pre"]]
      .head()
)
print(summary_view)

# Zmiana nazw kolumn
renamed = df.rename(columns={"vo2max_pre": "VO2_pre", "vo2max_post": "VO2_post"})
print(renamed.columns[:9].tolist())

# ---------------------------------------------------------------------------
# 6. Sortowanie i ranking
# ---------------------------------------------------------------------------
print(df.sort_values("vo2_change", ascending=False)
        [["id", "group", "vo2_change"]].head())
print(df.sort_values(["group", "vo2max_pre"], ascending=[True, False])
        [["group", "vo2max_pre"]].head())
print(df.nlargest(3, "vo2max_pre")[["id", "vo2max_pre"]])
df["vo2_rank"] = df["vo2max_pre"].rank(ascending=False)

# ---------------------------------------------------------------------------
# 7. Podstawowe statystyki kolumn
# ---------------------------------------------------------------------------
print(df["vo2max_pre"].mean(), df["vo2max_pre"].std())   # pandas: ddof=1
print(df["vo2_change"].mean())     # pandas domyślnie pomija NaN
print(df["vo2_change"].count(), len(df))
print(df[["vo2max_pre", "vo2max_post"]].agg(["mean", "std", "min", "max"]))
print(pd.crosstab(df["group"], df["injury"]))
print(pd.crosstab(df["group"], df["injury"], normalize="index").round(3))

# ---------------------------------------------------------------------------
# 8. Zapis wyników
# ---------------------------------------------------------------------------
OUTPUT_DIR = Path(__file__).resolve().parent / "output"
OUTPUT_DIR.mkdir(exist_ok=True)
df.to_csv(OUTPUT_DIR / "study_with_new_vars.csv", index=False)
# df.to_excel(OUTPUT_DIR / "study.xlsx", index=False)  # wymaga openpyxl

# ---------------------------------------------------------------------------
# ĆWICZENIA (rozwiązania: solutions/sol_06.py)
# ---------------------------------------------------------------------------
# 1. Wczytaj dane i wypisz liczbę zawodników w każdym klubie oraz grupie.
# 2. Wybierz zawodników z klubu B, którzy mieli kontuzję. Ilu ich jest?
# 3. Utwórz kolumnę sprint_change (post - pre) i znajdź 5 zawodników
#    z największą poprawą czasu (najbardziej ujemna zmiana).
# 4. Oblicz średnie VO2max przed i po interwencji oddzielnie dla zawodników
#    w wieku poniżej 25 lat i co najmniej 25 lat.
# 5. Ile procent zawodników grupy treningowej opuściło więcej niż 4 sesje
#    (sessions < 20)?
