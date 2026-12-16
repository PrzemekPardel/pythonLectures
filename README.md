# pythonLectures

Materiały dydaktyczne do zajęć z programowania w języku Python: krótkie skrypty ilustrujące podstawy języka oraz kurs Pythona dla naukowców i statystyków.

Autor: Przemysław Pardel

## Zawartość repozytorium

### `partW1` – podstawy języka

| Plik | Zakres |
|---|---|
| `1_comments.py` | komentarze, przypisanie wartości, `print` |
| `2_numbers.py` | liczby całkowite i zmiennoprzecinkowe, wartości logiczne, operatory arytmetyczne, zaokrąglanie |
| `strings.py` | napisy: indeksowanie, wycinki, łączenie, metody (`find`, `count`, `split`, `strip` i inne) |
| `4_lists.py` | listy: tworzenie, indeksowanie, łączenie, modyfikacja, listy zagnieżdżone |
| `5_conditions_and_loops.py` | instrukcje `if`/`elif`/`else`, pętle `while` i `for`, `break`, `continue` |

### `partW2` – funkcje, kolekcje i moduły

| Plik | Zakres |
|---|---|
| `1_def.py` | definiowanie funkcji, argumenty domyślne, wartość zwracana |
| `2_list.py` | losowanie z modułem `random` (6 z 49), metody list, kopiowanie list |
| `3_other.py` | stos i kolejka (`collections.deque`), `del`, zbiory, słowniki |
| `4_modules.py`, `pack/` | import własnego modułu i pakietu |

### `scientificPython` – Python dla naukowców i statystyków

Kurs podstawowy złożony z 14 modułów: od składni języka, przez NumPy, pandas i wizualizację danych, po statystykę opisową, testowanie hipotez, regresję, metody bootstrap i analizę mocy oraz powtarzalny przepływ pracy analitycznej. Kurs zawiera syntetyczny zbiór danych badawczych, ćwiczenia z rozwiązaniami i testy jednostkowe.

Szczegółowy program, instrukcja instalacji i proponowany harmonogram zajęć znajdują się w pliku [`scientificPython/README.md`](scientificPython/README.md).

## Wymagania

- `partW1`, `partW2`: Python 3 bez dodatkowych bibliotek.
- `scientificPython`: Python 3.10 lub nowszy oraz pakiety wymienione w [`scientificPython/requirements.txt`](scientificPython/requirements.txt).

## Uruchamianie

Każdy plik jest samodzielnym skryptem:

```bash
python partW1/2_numbers.py
```

Skrypt `partW2/4_modules.py` importuje moduł `tmp` z katalogu `partW2/pack`, dlatego ten katalog musi znajdować się na ścieżce wyszukiwania modułów:

```bash
PYTHONPATH=partW2/pack python partW2/4_modules.py
```

W PyCharm ten sam efekt daje oznaczenie katalogu `pack` jako *Sources Root*.

Najlepsze efekty daje wykonywanie kodu fragmentami w środowisku interaktywnym (PyCharm, VS Code, JupyterLab) i samodzielne modyfikowanie przykładów.
