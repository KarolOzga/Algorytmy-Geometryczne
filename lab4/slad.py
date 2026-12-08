"""Przebieg obu algorytmów krok po kroku (do rysunków, animacji i testów).

Kolejność działań jest taka sama jak w ozga_4_kod.py. Parametr `blad` pozwala
celowo zepsuć jeden element algorytmu i sprawdzić, który zbiór to wykryje.
"""
import heapq

from ozga_4_kod import (build_events, find_position, find_point_of_intersection,
                        segments_intersect, y_at)

BLEDY = {
    "koniec": "brak badania nowych sąsiadów po końcu odcinka",
    "po_przecieciu": "brak badania nowych sąsiadów po przecięciu",
    "jedna_strona": "po przecięciu badany tylko górny sąsiad",
    "zamiana": "brak zamiany odcinków w T",
    "klucz": "porządek w T według y początku odcinka",
    "powtorzenia": "brak zbioru wykrytych par",
    "wspolne_x": "zdarzenia o równym x traktowane jak jedno",
    "proste": "badanie przecięcia prostych zamiast odcinków",
}


def pozycja(T, odcinki, i, x, blad):
    if blad != "klucz":
        return find_position(T, odcinki, i, x)
    poz = 0
    while poz < len(T) and odcinki[T[poz]][0][1] < odcinki[i][0][1]:
        poz += 1
    return poz


def przecinaja_sie(a, b, blad):
    if blad != "proste":
        return segments_intersect(a, b)
    m = [(q[1] - p[1]) / (q[0] - p[0]) for p, q in (a, b)]
    return abs(m[0] - m[1]) > 1e-9


def jedno_przeciecie(odcinki):
    """Algorytm is_intersection: kolejne kroki (x, typ, ids, T, badane pary)."""
    T = []
    for x, typ, i in build_events(odcinki):
        pos = find_position(T, odcinki, i, x)
        pary = []
        if typ == 0:
            T.insert(pos, i)
            kandydaci = [(pos - 1, pos), (pos, pos + 1)]
        else:
            pos = T.index(i)
            kandydaci = [(pos - 1, pos + 1)]
        for a, b in kandydaci:
            if a >= 0 and b < len(T):
                tak = segments_intersect(odcinki[T[a]], odcinki[T[b]])
                pary.append((T[a], T[b], "nowe" if tak else "brak"))
                if tak:
                    break
        if typ == 1:
            T.remove(i)
        yield x, typ, (i,), list(T), pary
        if any(s == "nowe" for _, _, s in pary):
            return


def wszystkie_przeciecia(odcinki, blad=None):
    """Algorytm find_intersections: kolejne kroki (x, typ, ids, T, badane pary)."""
    Q = [(x, typ, i, -1) for x, typ, i in build_events(odcinki)]
    T, widziane = [], set()

    def badaj(a, b, x):
        if not (a >= 0 and b < len(T)):
            return
        i, j = sorted((T[a], T[b]))
        if (i, j) in widziane and blad != "powtorzenia":
            pary.append((i, j, "powtorne"))
            return
        if not przecinaja_sie(odcinki[i], odcinki[j], blad):
            pary.append((i, j, "brak"))
            return
        p = find_point_of_intersection(odcinki[i], odcinki[j])
        if p[0] <= x:
            pary.append((i, j, "minione"))
            return
        if blad == "wspolne_x" and any(z[0] == p[0] for z in Q):
            return
        widziane.add((i, j))
        pary.append((i, j, "nowe"))
        heapq.heappush(Q, (p[0], 2, i, j))

    while Q:
        x, typ, i, j = heapq.heappop(Q)
        pary = []
        if typ == 0:
            pos = pozycja(T, odcinki, i, x, blad)
            T.insert(pos, i)
            badaj(pos - 1, pos, x)
            badaj(pos, pos + 1, x)
        elif typ == 1:
            pos = T.index(i)
            if blad != "koniec":
                badaj(pos - 1, pos + 1, x)
            T.pop(pos)
        elif i in T and j in T:
            d = min(T.index(i), T.index(j))
            g = d + 1
            if blad != "zamiana" and g < len(T):
                T[d], T[g] = T[g], T[d]
            if blad != "po_przecieciu":
                badaj(g, g + 1, x)
                if blad != "jedna_strona":
                    badaj(d - 1, d, x)
        yield x, typ, (i, j) if typ == 2 else (i,), list(T), pary
