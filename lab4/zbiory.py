"""Tworzy zbiory testowe do laboratorium 4 i zapisuje je w katalogu json/.

Format plików jest zgodny z mouseVisualizer.py, plansza ma wymiary 100 x 100.
"""
import json
import math
import random
from pathlib import Path

from ozga_4_kod import generate_uniform_sections

JSON_DIR = Path(__file__).resolve().parent / "json"


def wachlarz(n=12, r1=12, r2=42, start=10):
    """Promienie skierowane do punktu (50, 50), ale do niego niedochodzące."""
    odcinki = []
    for i in range(n):
        kat = math.radians(start + 360 * i / n)
        konce = [(round(50 + r * math.cos(kat), 2), round(50 + r * math.sin(kat), 2))
                 for r in (r1, r2)]
        odcinki.append(konce)
    return odcinki


def kolejnosc():
    return [[(10, 80), (82, 44)],
            [(6, 62), (78, 26)],
            [(36, 52), (92, 71.6)],
            [(68, 14), (72, 96)]]


def sieczna():
    lewe = [8, 20, 10, 22, 12, 24, 14]
    prawe = [70, 82, 72, 92, 74, 86, 76]
    poziome = [[(l, 14 + 12 * i), (p, 14 + 12 * i)]
               for i, (l, p) in enumerate(zip(lewe, prawe))]
    return poziome + [[(36, 8), (64, 92)]]


def wielokrotne():
    return [[(18, 83), (90, 29)], [(14, 14), (94, 74)],      # ramiona
            [(50, 72), (76, 72)], [(52, 28), (78, 28)],      # nad i pod przecięciem
            [(6, 50), (26, 50)], [(32, 50), (44, 50)],       # między ramionami, przed
            [(72, 50), (80, 50)], [(86, 50), (98, 50)]]      # między ramionami, za


def krata():
    poziome = [[(11 + 4 * i, 14 + 12 * i), (65 + 4 * i, 14 + 12 * i)] for i in range(7)]
    ukosne = [[(18 + 12 * j, 8), (46 + 12 * j, 92)] for j in range(4)]
    return poziome + ukosne


def losowe(n=12, ziarno=943):
    random.seed(ziarno)
    return generate_uniform_sections(100, 100, n)


def stycznosc():
    return [[(10, 20), (90, 80)], [(50, 50), (78, 22)]]


def wspolny_punkt():
    return [[(10, 20), (90, 80)], [(12, 50), (88, 50)], [(14, 79), (86, 21)]]


ZBIORY = {
    "wachlarz": wachlarz, "kolejnosc": kolejnosc, "sieczna": sieczna,
    "wielokrotne": wielokrotne, "krata": krata, "losowe": losowe,
    # poniższe celowo łamią założenia algorytmu
    "stycznosc": stycznosc, "wspolny_punkt": wspolny_punkt,
}


def popraw(odcinki):
    wynik = []
    for p, q in odcinki:
        p, q = (float(p[0]), float(p[1])), (float(q[0]), float(q[1]))
        wynik.append((p, q) if p[0] < q[0] else (q, p))
    xs = [c[0] for o in wynik for c in o]
    assert len(xs) == len(set(xs)), "powtórzona współrzędna x końców"
    return wynik


def wczytaj(nazwa):
    dane = json.loads((JSON_DIR / f"{nazwa}.json").read_text(encoding="utf-8"))
    return [(tuple(p), tuple(q)) for p, q in dane["sections"]]


if __name__ == "__main__":
    JSON_DIR.mkdir(exist_ok=True)
    for nazwa, funkcja in ZBIORY.items():
        odcinki = popraw(funkcja())
        (JSON_DIR / f"{nazwa}.json").write_text(
            json.dumps({"sections": odcinki}, indent=4), encoding="utf-8")
        print(f"{nazwa}: {len(odcinki)} odcinków")
