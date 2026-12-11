# Computational Geometry

Lab solutions for the **Computational Geometry** course (*Algorytmy geometryczne*) at AGH University of Krakow, Computer Science, academic year 2026/2027.
Each lab has its own folder with a Jupyter notebook, Python code, a LaTeX report and the compiled PDF.

**Author:** Karol Ozga

> The reports and code comments are written in Polish.

<p align="center">
  <img src="lab2/graham_gifA.gif" width="32%" alt="Graham scan step by step">
  <img src="lab3/img/choinka.gif" width="32%" alt="Triangulation of a y-monotone polygon">
  <img src="lab4/gif/wszystkie_losowe.gif" width="32%" alt="Sweep line: all segment intersections">
</p>

## 📄 Reports

| Lab | Topic | Report (final) | In-class version | Code |
|:---:|-------|----------------|------------------|------|
| 1 | Geometric predicates | [📄 view](lab1/ozga_1_spr.pdf) · [⬇️ download](https://github.com/KarolOzga/Algorytmy-Geometryczne/raw/main/lab1/ozga_1_spr.pdf) | – | [`ozga_kod_1.ipynb`](lab1/ozga_kod_1.ipynb) |
| 2 | Convex hull (Graham, Jarvis) | [📄 view](lab2/ozga_2_spr_v2.pdf) · [⬇️ download](https://github.com/KarolOzga/Algorytmy-Geometryczne/raw/main/lab2/ozga_2_spr_v2.pdf) | [📄 PDF](lab2/ozga_2_spr_zajecia.pdf) | [`ozga_kod_2.ipynb`](lab2/ozga_kod_2.ipynb) |
| 3 | Triangulation of y-monotone polygons | [📄 view](lab3/ozga_3_spr_v2.pdf) · [⬇️ download](https://github.com/KarolOzga/Algorytmy-Geometryczne/raw/main/lab3/ozga_3_spr_v2.pdf) | [📄 PDF](lab3/ozga_3_spr_zajecia.pdf) | [`ozga_kod_3.ipynb`](lab3/ozga_kod_3.ipynb) |
| 4 | Line segment intersection (sweep line) | [📄 view](lab4/ozga_4_spr_v2.pdf) · [⬇️ download](https://github.com/KarolOzga/Algorytmy-Geometryczne/raw/main/lab4/ozga_4_spr_v2.pdf) | [📄 PDF](lab4/ozga_4_spr_zajecia.pdf) | [`ozga_4_kod.ipynb`](lab4/ozga_4_kod.ipynb) |

"View" opens the PDF in GitHub's viewer, "download" fetches the file directly.
The in-class version is the report submitted during the lab; the final version (`_v2`) is the revised and extended one.

---

## Lab 1: Geometric predicates

📄 [Report](lab1/ozga_1_spr.pdf) · 💻 [Notebook](lab1/ozga_kod_1.ipynb)

Determining which side of a line a point lies on, using 2×2 and 3×3 determinants:

- generating point sets: uniform in a square, over a very large range (up to 10¹⁴), on a circle and on a line,
- custom determinant implementations compared with library ones in terms of speed and accuracy,
- classifying points (left, on the line, right) with an `eps` tolerance,
- the effect of precision (`float64` vs `float32`) on the classification.

## Lab 2: Convex hull

📄 [Report](lab2/ozga_2_spr_v2.pdf) · 💻 [Notebook](lab2/ozga_kod_2.ipynb) · [`graham.py`](lab2/graham.py) · [`jarvis.py`](lab2/jarvis.py) · 🎞️ [animations (zip)](lab2/ozga_2_gify.zip)

- **Graham scan**: angular sort and a stack, O(n log n),
- **Jarvis march** (gift wrapping): O(nh), where h is the number of hull vertices.

Test sets A–D (uniform in a square, circle, rectangle perimeter, square with its sides and diagonals),
step-by-step visualizations and a running-time comparison of both algorithms ([`czasy.txt`](lab2/czasy.txt)).

## Lab 3: Triangulation of y-monotone polygons

📄 [Report](lab3/ozga_3_spr_v2.pdf) · 💻 [Notebook](lab3/ozga_kod_3.ipynb)

- checking whether a polygon is y-monotone: [`is_y_monotonic.py`](lab3/is_y_monotonic.py),
- classifying vertices as start, end, merge, split or regular: [`color_vertex.py`](lab3/color_vertex.py),
- triangulating a monotone polygon: [`triangulation.py`](lab3/triangulation.py),
- [`mouseVisualizer.py`](lab3/mouseVisualizer.py): drawing your own polygons with the mouse.

Test polygons are stored in [`lab3/json/`](lab3/json), triangulation animations in [`lab3/img/`](lab3/img)
(e.g. [tree](lab3/img/choinka.gif), [Loch Ness monster](lab3/img/loch_ness.gif), [stack](lab3/img/stos.gif)).

## Lab 4: Line segment intersection

📄 [Report](lab4/ozga_4_spr_v2.pdf) · 💻 [Notebook](lab4/ozga_4_kod.ipynb) · [`ozga_4_kod.py`](lab4/ozga_4_kod.py)

Sweep line algorithm:

- status structure **T**: segments crossing the sweep line, ordered by y,
- event queue **Q**: segment endpoints and detected intersections, ordered by x,
- intersections are only checked between neighbouring segments in T,
- a decision version (does any pair intersect?) and a version that reports all intersections,
- complexity O((n + P) log n), where P is the number of intersections.

Test sets in [`lab4/json/`](lab4/json), animations in [`lab4/gif/`](lab4/gif)
(e.g. [random](lab4/gif/wszystkie_losowe.gif), [grid](lab4/gif/wszystkie_krata.gif), [fan](lab4/gif/jedno_wachlarz.gif)).

---

## Repository structure

```
.
├── lab1/          # geometric predicates
├── lab2/          # convex hull
├── lab3/          # monotone polygon triangulation
├── lab4/          # line segment intersection
├── tests/         # lab tests (test1.py … test4.py + .in/.out data)
└── visualizer/    # visualization of points, segments, polygons and animations
```

The `tests/` and `visualizer/` folders come from the course's teaching package.
The notebooks import them as `bitalg.tests.testN` and `bitalg.visualizer.main`.

## Running

Requirements: Python 3.9+, `numpy`, `pandas`, `matplotlib`, `jupyter`.

```bash
git clone https://github.com/KarolOzga/Algorytmy-Geometryczne.git
cd Algorytmy-Geometryczne
conda activate bit-alg
jupyter notebook
```

Notebook functions are checked with the `Test` class, e.g.:

```python
from bitalg.tests.test2 import Test
Test().runtest(1, graham_algorithm)   # 1 = task number
```

Test data lives in `tests/testN_tests/taskM/` (`.in` input, `.out` expected output).

## Building the reports

```bash
cd lab2
pdflatex ozga_2_spr_v2.tex
```

Requires a LaTeX distribution with Polish language support.
