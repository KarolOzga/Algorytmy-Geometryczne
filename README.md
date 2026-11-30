# Algorytmy geometryczne

Rozwiązania laboratoriów z przedmiotu **Algorytmy geometryczne** (AGH, Informatyka, Kraków).
Każde laboratorium to osobny katalog z notatnikiem Jupyter, a tam, gdzie było wymagane
sprawozdanie, także z jego źródłem w LaTeX-u i skompilowanym PDF-em.

Autor: Karol Ozga

## Spis laboratoriów

| Lab | Temat |
|-----|-------|
| [lab1](lab1) | Predykaty geometryczne |
| [lab2](lab2) | Otoczka wypukła (Graham, Jarvis) |
| [lab3](lab3) | Triangulacja wielokątów y-monotonicznych |
| [lab4](lab4) | Przecinanie się odcinków (algorytm zamiatania) |

### Lab 1: predykaty geometryczne

Wyznaczanie, po której stronie prostej leży punkt, na podstawie wyznacznika 2×2 i 3×3.
Zakres:

- generowanie zbiorów punktów: jednostajnie w kwadracie, w bardzo dużym zakresie
  (do 10¹⁴), na okręgu i na prostej,
- własne wyznaczniki i porównanie ich z bibliotecznymi pod względem czasu i dokładności,
- klasyfikacja punktów (lewa strona, prosta, prawa strona) z tolerancją `eps`,
- wpływ precyzji (`float64` a `float32`) na wynik klasyfikacji.

### Lab 2: otoczka wypukła

Dwa algorytmy wyznaczania otoczki wypukłej zbioru punktów na płaszczyźnie:

- **Graham**: sortowanie kątowe punktów i stos, złożoność O(n log n),
- **Jarvis** (owijanie paczki): złożoność O(nh), gdzie h to liczba wierzchołków otoczki.

Do tego generatory zbiorów testowych (jednostajny, okrąg, obwód prostokąta, kwadrat
z bokami i przekątnymi), wizualizacja krok po kroku (animacje `*.gif`) i porównanie
czasów działania obu algorytmów dla różnych zbiorów danych.

### Lab 3: triangulacja wielokątów y-monotonicznych

Zakres ćwiczenia:

- sprawdzanie y-monotoniczności wielokąta (`is_y_monotonic`),
- podział wierzchołków na kategorie: początkowe, końcowe, łączące, dzielące
  i prawidłowe (`color_vertex`),
- triangulacja wielokąta monotonicznego algorytmem z wykładu (`triangulation`).

### Lab 4: przecinanie się odcinków

Algorytm zamiatania (*sweep line*) dla zbioru odcinków na płaszczyźnie:

- struktura stanu **T**: odcinki przecinające miotłę, uporządkowane po współrzędnej y,
- struktura zdarzeń **Q**: końce odcinków i wykryte punkty przecięcia, uporządkowane po x,
- sprawdzanie przecięć tylko dla odcinków sąsiadujących w T,
- wersja decyzyjna (czy jakakolwiek para się przecina) oraz wersja wyznaczająca wszystkie
  przecięcia, obie z wizualizacją kroków,
- złożoność O((n + P) log n), gdzie P to liczba przecięć.

## Struktura repozytorium

```
.
├── lab1/            # predykaty geometryczne
├── lab2/            # otoczka wypukła
├── lab3/            # triangulacja wielokątów monotonicznych
├── lab4/            # przecinanie się odcinków
├── tests/           # testy automatyczne do laboratoriów (test1.py ... test4.py + dane .in/.out)
├── visualizer/      # narzędzie do wizualizacji (punkty, odcinki, wielokąty, animacje)
└── __init__.py
```

Katalogi `tests/` i `visualizer/` pochodzą z pakietu dydaktycznego dołączonego do
przedmiotu. Notebooki importują je jako `bitalg.tests.testN` oraz
`bitalg.visualizer.main`. Opis danych testowych do lab 2 znajduje się w
[tests/test2_tests/README.md](tests/test2_tests/README.md).

## Wymagania

- Python 3.9 lub nowszy
- `numpy`, `pandas`, `matplotlib`, `jupyter` (razem z `IPython`)
- do kompilacji sprawozdań: LaTeX (np. `pdflatex`) z polskimi pakietami językowymi

## Uruchamianie

Notebooki uruchamiam w środowisku conda o nazwie `bit-alg`:

```bash
git clone https://github.com/KarolOzga/Algorytmy-Geometryczne.git
cd Algorytmy-Geometryczne

conda activate bit-alg
jupyter notebook
```

Następnie otwórz wybrany notebook, np. `lab2/main.ipynb`. Pliki `lab2/graham.py`
i `lab2/jarvis.py` zawierają te same implementacje jako samodzielne moduły.

Sprawozdania kompiluje się w katalogu danego laboratorium:

```bash
cd lab2
pdflatex ozga_2_spr.tex
```

## Testy

Funkcje w notebookach są sprawdzane przez klasę `Test` z `tests/`, np.:

```python
from bitalg.tests.test2 import Test
Test().runtest(1, graham_algorithm)
```

Pierwszy argument to numer zadania w danym laboratorium. Testy czytają dane
z katalogów `tests/testN_tests/taskM/` (pliki `.in` z wejściem i `.out`
z oczekiwanym wynikiem).
