"""
Moduł 07. pandas: czyszczenie, agregacja i przekształcanie danych.

Cele:
- ujednolicać kategorie, wykrywać błędy i obsługiwać braki danych,
- agregować dane w grupach (groupby),
- łączyć tabele (merge),
- przechodzić między formatem szerokim i długim (melt, pivot).
"""
from pathlib import Path

import numpy as np
import pandas as pd

DATA_DIR = Path(__file__).resolve().parent / "data"
df = pd.read_csv(DATA_DIR / "study.csv")
clubs = pd.read_csv(DATA_DIR / "clubs.csv")

# ---------------------------------------------------------------------------
# 1. Ujednolicenie zmiennych kategorialnych
# ---------------------------------------------------------------------------
print(df["sex"].value_counts())
df["sex"] = df["sex"].str.strip().str.upper()
print(df["sex"].value_counts())

# Typ category oszczędza pamięć i pozwala ustalić kolejność poziomów
df["group"] = pd.Categorical(df["group"], categories=["kontrolna", "treningowa"])
df["club"] = df["club"].astype("category")
print(df["group"].cat.categories)

# ---------------------------------------------------------------------------
# 2. Wartości nieprawdopodobne
# ---------------------------------------------------------------------------
print(df["sprint30_pre"].describe())
suspicious = df[(df["sprint30_pre"] < 3) | (df["sprint30_pre"] > 7)]
print(suspicious[["id", "sprint30_pre", "sprint30_post"]])

# Decyzję o korekcie dokumentujemy w kodzie. Tutaj wartość 47.1 to oczywisty
# błąd zapisu (4.71 s), ale w razie wątpliwości bezpieczniej wstawić NaN.
df.loc[df["sprint30_pre"] > 7, "sprint30_pre"] = np.nan

# Reguła IQR do oznaczania wartości odstających
def iqr_outliers(series, k=1.5):
    q1, q3 = series.quantile([0.25, 0.75])
    iqr = q3 - q1
    return (series < q1 - k * iqr) | (series > q3 + k * iqr)

df["mass_outlier"] = iqr_outliers(df["mass_kg"])
print("odstające wartości masy:", df["mass_outlier"].sum())

# ---------------------------------------------------------------------------
# 3. Braki danych
# ---------------------------------------------------------------------------
print(df.isna().sum()[lambda s: s > 0])
print(df.isna().mean().round(3)[lambda s: s > 0])   # odsetek braków

complete = df.dropna(subset=["vo2max_pre", "vo2max_post"])
print(len(df), "->", len(complete))

# Imputacja medianą w obrębie płci (tylko jako przykład techniki;
# w analizie właściwej warto rozważyć imputację wielokrotną)
df["mass_kg_imputed"] = df.groupby("sex")["mass_kg"].transform(
    lambda s: s.fillna(s.median()))
print(df.loc[df["mass_kg"].isna(), ["id", "sex", "mass_kg", "mass_kg_imputed"]])

# ---------------------------------------------------------------------------
# 4. Duplikaty
# ---------------------------------------------------------------------------
print("zduplikowane id:", df["id"].duplicated().sum())
with_dup = pd.concat([df, df.iloc[[0]]], ignore_index=True)
print(len(with_dup), len(with_dup.drop_duplicates()))

# ---------------------------------------------------------------------------
# 5. Agregacja w grupach
# ---------------------------------------------------------------------------
df["vo2_change"] = df["vo2max_post"] - df["vo2max_pre"]

print(df.groupby("group", observed=True)["vo2_change"].mean().round(2))
print(df.groupby(["group", "sex"], observed=True)["vo2_change"]
        .agg(["count", "mean", "std"]).round(2))

# Nazwane agregacje: czytelna tabela wyników
table1 = (
    df.groupby("group", observed=True)
      .agg(n=("id", "count"),
           age_mean=("age", "mean"),
           age_sd=("age", "std"),
           women_pct=("sex", lambda s: 100 * (s == "K").mean()),
           vo2_pre=("vo2max_pre", "mean"),
           vo2_post=("vo2max_post", "mean"),
           injuries=("injury", "sum"))
      .round(1)
)
print(table1)

# transform: wynik o tej samej długości co dane (np. centrowanie w grupach)
df["vo2_pre_centered"] = (df["vo2max_pre"]
                          - df.groupby("sex")["vo2max_pre"].transform("mean"))
print(df[["sex", "vo2max_pre", "vo2_pre_centered"]].head().round(2))

# Tabela przestawna
print(pd.pivot_table(df, values="vo2_change", index="club", columns="group",
                     aggfunc="mean", observed=True).round(2))

# ---------------------------------------------------------------------------
# 6. Łączenie tabel
# ---------------------------------------------------------------------------
df["club"] = df["club"].astype(str)
merged = df.merge(clubs, on="club", how="left", validate="many_to_one")
print(merged[["id", "club", "city", "coach_experience_years"]].head())
# validate sprawdza zakładaną relację i zgłasza błąd, gdy klucz w tabeli
# klubów nie jest unikalny. how: "left", "right", "inner", "outer".

# Sklejanie tabel o tych samych kolumnach
part1, part2 = df.iloc[:60], df.iloc[60:]
print(len(pd.concat([part1, part2], ignore_index=True)))

# ---------------------------------------------------------------------------
# 7. Format szeroki i długi
# ---------------------------------------------------------------------------
# Wiele funkcji statystycznych i wykresów (seaborn, modele mieszane)
# wymaga formatu długiego: jeden wiersz = jedna obserwacja.
long = df.melt(id_vars=["id", "group", "sex"],
               value_vars=["vo2max_pre", "vo2max_post"],
               var_name="time", value_name="vo2max")
long["time"] = long["time"].str.replace("vo2max_", "")
print(long.sort_values("id").head(6))
print(long.shape)

wide = long.pivot(index="id", columns="time", values="vo2max")
print(wide.head())

# Oba pomiary (VO2max i sprint) jednocześnie
long2 = pd.wide_to_long(
    df[["id", "group", "vo2max_pre", "vo2max_post",
        "sprint30_pre", "sprint30_post"]],
    stubnames=["vo2max", "sprint30"], i="id", j="time",
    sep="_", suffix=r"\w+",
).reset_index()
print(long2.sort_values(["id", "time"]).head(4))

# ---------------------------------------------------------------------------
# 8. Łańcuch przekształceń (method chaining)
# ---------------------------------------------------------------------------
result = (
    pd.read_csv(DATA_DIR / "study.csv")
      .assign(sex=lambda d: d["sex"].str.strip().str.upper(),
              vo2_change=lambda d: d["vo2max_post"] - d["vo2max_pre"])
      .dropna(subset=["vo2_change"])
      .query("age >= 20")
      .groupby(["group", "sex"])["vo2_change"]
      .agg(["count", "mean"])
      .round(2)
      .reset_index()
)
print(result)

# Zapis oczyszczonych danych do dalszych modułów
OUTPUT_DIR = Path(__file__).resolve().parent / "output"
OUTPUT_DIR.mkdir(exist_ok=True)
df.to_csv(OUTPUT_DIR / "study_clean.csv", index=False)

# ---------------------------------------------------------------------------
# ĆWICZENIA (rozwiązania: solutions/sol_07.py)
# ---------------------------------------------------------------------------
# 1. Przygotuj tabelę z liczbą i odsetkiem kontuzji w każdym klubie.
# 2. Oblicz zmianę czasu sprintu i podaj średnią oraz SD zmiany w podziale
#    na grupę i płeć.
# 3. Połącz dane z tabelą klubów i sprawdź, czy średnia zmiana VO2max
#    w grupie treningowej rośnie wraz z doświadczeniem trenera.
# 4. Przekształć zmienne sprintu do formatu długiego i oblicz medianę czasu
#    dla każdej kombinacji grupa x pomiar.
# 5. Napisz funkcję clean_study(path), która wczytuje plik i wykonuje
#    wszystkie kroki czyszczenia z punktów 1-3 tego modułu.
