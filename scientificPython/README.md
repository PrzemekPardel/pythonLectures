# Python dla naukowców i statystyków – kurs podstawowy

Kurs prowadzi od podstaw języka Python do samodzielnej analizy danych badawczych: przygotowania danych, statystyki opisowej, testowania hipotez, regresji, metod symulacyjnych i powtarzalnego przepływu pracy. Nie zakłada wcześniejszej znajomości programowania, zakłada natomiast podstawową wiedzę statystyczną na poziomie kursu uniwersyteckiego.

Wszystkie przykłady korzystają z jednego, syntetycznego zbioru danych opisującego badanie interwencyjne w sporcie (120 zawodników, grupa kontrolna i treningowa, pomiary przed i po 8-tygodniowym okresie). Zbiór celowo zawiera typowe problemy prawdziwych danych: braki, niespójne kodowanie kategorii i błąd wprowadzania.

## Program

| Moduł | Plik | Zakres |
|---|---|---|
| 01 | `01_basics.py` | typy danych, operatory, arytmetyka zmiennoprzecinkowa, formatowanie wyników (APA) |
| 02 | `02_data_structures.py` | listy, krotki, słowniki, zbiory, wyrażenia listowe |
| 03 | `03_control_flow_functions.py` | instrukcje warunkowe, pętle, funkcje, wyjątki |
| 04 | `04_files_modules.py` | ścieżki (`pathlib`), pliki tekstowe, CSV, JSON, daty, moduły |
| 05 | `05_numpy.py` | tablice, wektoryzacja, osie, indeksowanie logiczne, broadcasting, liczby losowe |
| 06 | `06_pandas_basics.py` | `DataFrame`, wczytywanie danych, selekcja, nowe zmienne, sortowanie |
| 07 | `07_pandas_wrangling.py` | czyszczenie danych, braki, `groupby`, `merge`, format długi i szeroki |
| 08 | `08_visualization.py` | matplotlib i seaborn, wykresy rozkładów, porównań, przed-po, figury publikacyjne |
| 09 | `09_descriptive_statistics.py` | miary położenia, rozproszenia i kształtu, przedziały ufności, Tabela 1 |
| 10 | `10_probability_distributions.py` | rozkłady w `scipy.stats`, centralne twierdzenie graniczne, ocena normalności |
| 11 | `11_hypothesis_testing.py` | testy t, Welcha, Manna-Whitneya, Wilcoxona, ANOVA, chi-kwadrat, wielkość efektu, wielokrotne porównania |
| 12 | `12_correlation_regression.py` | korelacje, regresja liniowa i logistyczna (`statsmodels`), diagnostyka, ANCOVA |
| 13 | `13_resampling_power.py` | bootstrap, testy permutacyjne, analiza mocy analityczna i symulacyjna |
| 14 | `14_reproducible_workflow.py` | struktura skryptu analitycznego, konfiguracja, walidacja, zapis wyników i metadanych, testy |

Każdy moduł kończy się zestawem ćwiczeń. Przykładowe rozwiązania znajdują się w katalogu `solutions/` (`sol_01.py` … `sol_14.py`).

## Struktura katalogu

```
scientificPython/
├── 01_basics.py … 14_reproducible_workflow.py   moduły kursu
├── stats_utils.py                                przykładowy własny moduł
├── data/
│   ├── generate_data.py                          generator danych (ziarno 2026)
│   ├── study.csv                                 dane badania
│   └── clubs.csv                                 dane klubów (do łączenia tabel)
├── solutions/                                    rozwiązania ćwiczeń
├── tests/                                        testy jednostkowe (pytest)
├── requirements.txt
└── output/                                       wyniki i wykresy (tworzone automatycznie)
```

## Przygotowanie środowiska

Wymagany jest Python 3.10 lub nowszy.

```bash
cd scientificPython
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Alternatywnie z użyciem conda:

```bash
conda create -n sci-python python=3.12 numpy pandas scipy statsmodels matplotlib seaborn jupyterlab pytest
conda activate sci-python
```

## Praca z kursem

Moduły są zwykłymi skryptami i można je uruchamiać z dowolnego katalogu:

```bash
python 01_basics.py
python 11_hypothesis_testing.py
```

Zalecany sposób nauki to wykonywanie kodu fragmentami (sekcja po sekcji) w środowisku interaktywnym, np. w PyCharm (Python Console, „Execute Selection in Console”), VS Code (Jupyter: `# %%`) albo JupyterLab, i modyfikowanie przykładów. Wykresy są zapisywane w katalogu `output/figures`; przy pracy interaktywnej można je dodatkowo wyświetlić poleceniem `plt.show()`.

Dane można odtworzyć w dowolnym momencie:

```bash
python data/generate_data.py
```

Testy uruchamia się poleceniem:

```bash
pytest tests/
```

## Proponowany harmonogram

Kurs odpowiada około 30 godzinom zajęć (15 spotkań po 2 godziny):

| Spotkanie | Moduły |
|---|---|
| 1–2 | 01, 02 |
| 3 | 03 |
| 4 | 04 |
| 5 | 05 |
| 6–7 | 06, 07 |
| 8 | 08 |
| 9 | 09 |
| 10 | 10 |
| 11–12 | 11 |
| 13 | 12 |
| 14 | 13 |
| 15 | 14, projekt zaliczeniowy |

## Projekt zaliczeniowy (propozycja)

Na podstawie danych `study.csv` przygotuj kompletną, powtarzalną analizę efektu interwencji na czas sprintu na 30 m:

1. oczyszczenie danych z udokumentowaniem każdej decyzji,
2. Tabela 1 z charakterystyką grup,
3. wykres przed-po oraz wykres porównujący zmiany w grupach,
4. analiza główna (ANCOVA) z wielkością efektu i 95% przedziałem ufności,
5. analiza wrażliwości (per protocol, test nieparametryczny lub bootstrap),
6. krótki raport (1–2 strony) w formacie artykułu naukowego,
7. co najmniej trzy testy jednostkowe funkcji użytych w analizie.

## Literatura uzupełniająca

- McKinney W. *Python for Data Analysis*, 3rd ed. O'Reilly, 2022.
- VanderPlas J. *Python Data Science Handbook*. O'Reilly, 2016.
- Field A. *Discovering Statistics Using IBM SPSS Statistics*, 6th ed. SAGE, 2024 (rozdziały teoretyczne).
- Cumming G. *Understanding the New Statistics: Effect Sizes, Confidence Intervals, and Meta-Analysis*. Routledge, 2012.
- Dokumentacja: [NumPy](https://numpy.org/doc/), [pandas](https://pandas.pydata.org/docs/), [SciPy](https://docs.scipy.org/doc/scipy/), [statsmodels](https://www.statsmodels.org/), [Matplotlib](https://matplotlib.org/stable/), [seaborn](https://seaborn.pydata.org/).
