"""Weryfikacja wyników: porównanie z metodą siłową i z celowo błędnymi wersjami."""
import random
from fractions import Fraction

import ozga_4_kod as kod
from slad import BLEDY, jedno_przeciecie, wszystkie_przeciecia
from zbiory import wczytaj

PODSTAWOWE = ["wachlarz", "kolejnosc", "sieczna", "wielokrotne", "krata", "losowe"]
POZA_ZALOZENIAMI = ["stycznosc", "wspolny_punkt"]


def silowo(odcinki):
    """Wszystkie przecinające się pary; każda para badana w arytmetyce dokładnej."""
    F = [[(Fraction(x), Fraction(y)) for x, y in o] for o in odcinki]

    def znak(a, b, c):
        d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        return (d > 0) - (d < 0)

    def na(a, b, c):
        return (min(a[0], b[0]) <= c[0] <= max(a[0], b[0])
                and min(a[1], b[1]) <= c[1] <= max(a[1], b[1]))

    pary = set()
    for i in range(len(F)):
        for j in range(i + 1, len(F)):
            (a, b), (c, d) = F[i], F[j]
            o = znak(a, b, c), znak(a, b, d), znak(c, d, a), znak(c, d, b)
            if (o[0] * o[1] < 0 and o[2] * o[3] < 0
                    or o[0] == 0 and na(a, b, c) or o[1] == 0 and na(a, b, d)
                    or o[2] == 0 and na(c, d, a) or o[3] == 0 and na(c, d, b)):
                pary.add((i, j))
    return pary


def poprawny(odcinki, wynik):
    pary = [(i, j) for _, i, j in wynik]
    na_odcinkach = all(abs(kod.y_at(odcinki[k], p[0]) - p[1]) < 1e-6
                       for p, i, j in wynik for k in (i, j))
    return (len(pary) == len(set(pary)) and set(pary) == silowo(odcinki)
            and na_odcinkach and kod.is_intersection(odcinki) == bool(pary))


def wypisz(nazwa):
    odcinki = wczytaj(nazwa)
    wynik = kod.find_intersections(odcinki)
    n, k = len(odcinki), len(wynik)
    slad = list(wszystkie_przeciecia(odcinki))
    pary = [p for krok in slad for p in krok[4]]
    powtorne = sum(s == "powtorne" for _, _, s in pary)
    testy = len(pary) - powtorne
    stop = list(jedno_przeciecie(odcinki))
    assert [kr[2] for kr in slad if kr[1] == 2] == [(i, j) for _, i, j in wynik]
    assert kod.is_intersection(odcinki) == any(s == "nowe" for *_, s in stop[-1][4])
    print(f"\n=== {nazwa}: n={n}, liczba przecięć k={k}, "
          f"zgodność z metodą siłową: {poprawny(odcinki, wynik)}")
    print(f"    czy istnieje przecięcie: {kod.is_intersection(odcinki)} "
          f"(po {len(stop)} z {2 * n} zdarzeń, typ ostatniego: {stop[-1][1]})")
    print(f"    zdarzeń: {len(slad)}, zbadanych par: {testy} z {n * (n - 1) // 2}, "
          f"odrzuconych powtórzeń: {powtorne}, max |T|: {max(len(s[3]) for s in slad)}")
    for (x, y), i, j in wynik:
        print(f"    ({x:8.4f}, {y:8.4f})  odcinki {i + 1} i {j + 1}")


def main():
    for nazwa in PODSTAWOWE:
        wypisz(nazwa)

    print("\n=== Zbiory poza założeniami")
    for nazwa in POZA_ZALOZENIAMI:
        odcinki = wczytaj(nazwa)
        try:
            wynik = kod.find_intersections(odcinki)
        except Exception as e:                       # chcemy zobaczyć dowolny błąd
            wynik = repr(e)
        print(f"    {nazwa}: is_intersection={kod.is_intersection(odcinki)}, "
              f"metoda siłowa={sorted(silowo(odcinki))}, find_intersections={wynik}")

    print("\n=== Celowo błędne wersje: liczba zgłoszonych przecięć")
    print(f"{'':48}" + "".join(f"{z:>13}" for z in PODSTAWOWE))
    for blad in [None, *BLEDY]:
        wiersz = []
        for nazwa in PODSTAWOWE:
            o = wczytaj(nazwa)
            zgl = [s[2] for s in wszystkie_przeciecia(o, blad) if s[1] == 2]
            ok = len(zgl) == len(set(zgl)) and set(zgl) == silowo(o)
            wiersz.append(f"{len(zgl)}{'' if ok else ' *'}")
        print(f"{BLEDY.get(blad, 'wersja poprawna'):48}" + "".join(f"{w:>13}" for w in wiersz))

    print("\n=== Zbiory losowe")
    for n, ile in [(5, 100), (10, 100), (20, 100), (50, 100), (100, 100), (200, 30)]:
        zgodne, ks = 0, []
        for s in range(ile):
            random.seed(1000 * n + s)
            o = kod.generate_uniform_sections(100, 100, n)
            w = kod.find_intersections(o)
            ks.append(len(w))
            zgodne += poprawny(o, w)
        print(f"    n={n}: zgodnych {zgodne}/{ile}, k od {min(ks)} do {max(ks)}, "
              f"średnio {sum(ks) / ile:.1f}, zbiorów bez przecięć: {ks.count(0)}")


if __name__ == "__main__":
    main()
