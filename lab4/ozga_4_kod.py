import heapq
import random


def generate_uniform_sections(max_x, max_y, n):
    """
    Funkcja generuje odcinki o współrzędnych rzeczywistych w postaci par punktów.
    Żaden wygenerowany odcinek nie jest odcinkiem pionowym.
    Żadne dwa odcinki nie mają swoich końców o takiej samej współrzędnej x.
    Zakres współrzędnych: x -> (0, max_x), y -> (0, max_y)
    :param max_x: określa maksymalną wartość współrzednej x jaka może zostać wylosowana
    :param max_y: określa maksymalną wartość współrzednej y jaka może zostać wylosowana
    :param n: ilość generowanych odcinków
    :return: tablica odcinków w postaci krotek zawierających parę krotek współrzędnych punktów końcowych odcinków
    np. [((x1, y1), (x2, y2)), ((x3, y3), (x4, y4)),...]
    """
    used_x = set()
    odcinki = []

    for _ in range(n):
        randomXVal = random.uniform(0, max_x)
        odcinek = []

        while randomXVal in used_x:
            randomXVal = random.uniform(0, max_x)

        randomYVal = random.uniform(0, max_y)
        used_x.add(randomXVal)
        odcinek.append((randomXVal, randomYVal))

        while randomXVal in used_x:
            randomXVal = random.uniform(0, max_x)

        randomYVal = random.uniform(0, max_y)
        used_x.add(randomXVal)
        odcinek.append((randomXVal, randomYVal))
        odcinek.sort()
        odcinki.append(tuple(odcinek))

    return odcinki


def orient(a, b, c, eps=1e-12):
    det = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    if det > eps:
        return 1
    if det < -eps:
        return -1
    return 0


def on_segment(a, b, c):
    rightTopCornerX = max(a[0], b[0])
    rightTopCornerY = max(a[1], b[1])

    leftBottomCornerX = min(a[0], b[0])
    leftBottomCornerY = min(a[1], b[1])

    return (rightTopCornerX >= c[0] >= leftBottomCornerX) and (rightTopCornerY >= c[1] >= leftBottomCornerY)


def build_events(sections):
    events = []
    for i, (p, q) in enumerate(sections):
        if p[0] > q[0]:
            p, q = q, p
        events.append((p[0], 0, i))  # 0 to start
        events.append((q[0], 1, i))  # 1 to koniec
    events.sort()
    return events


def find_position(T, sections, i, x):
    y_new = y_at(sections[i], x)
    low, high = 0, len(T)

    while low < high:
        mid = (low + high) // 2
        y_mid = y_at(sections[T[mid]], x)

        if y_mid < y_new:
            low = mid + 1
        else:
            high = mid

    return low


def segments_intersect(s1, s2):
    a, b = s1
    c, d = s2
    o1 = orient(a, b, c)
    o2 = orient(a, b, d)
    o3 = orient(c, d, a)
    o4 = orient(c, d, b)

    if o1 * o2 < 0 and o3 * o4 < 0:
        return True

    if o1 == 0 and on_segment(a, b, c): return True
    if o2 == 0 and on_segment(a, b, d): return True
    if o3 == 0 and on_segment(c, d, a): return True
    if o4 == 0 and on_segment(c, d, b): return True

    return False


def y_at(seg, x):
    a, b = seg
    xb, yb = b[0], b[1]
    xa, ya = a[0], a[1]
    return x * (yb - ya) / (xb - xa) + (ya * xb - yb * xa) / (xb - xa)


def is_intersection(sections):
    """
    Funkcja sprawdza czy jakakolwiek para podanych odcinków się przecina
    :param sections: tablica odcinków w postaci krotek krotek współrzędnych punktów końcowych odcinków
    :param eps: epsilon będący dokładnością, z jaką porównujemy liczby zmiennoprzecinkowe
    :return: True / False
    """
    events = build_events(sections)
    T = []

    for x, typ, idx in events:
        pos = find_position(T, sections, idx, x)

        if typ == 0:
            T.insert(pos, idx)
            if pos - 1 >= 0:
                if segments_intersect(sections[T[pos - 1]], sections[T[pos]]): return True
            if pos + 1 < len(T):
                if segments_intersect(sections[T[pos]], sections[T[pos + 1]]): return True
        else:

            if pos >= len(T) or T[pos] != idx: pos = T.index(idx)
            if pos - 1 >= 0 and pos + 1 < len(T):
                if segments_intersect(sections[T[pos - 1]], sections[T[pos + 1]]): return True

            T.pop(pos)
    return False


def find_point_of_intersection(section1, section2):
    a1, b1 = section1
    a2, b2 = section2

    x1, y1 = a1[0], a1[1]
    x2, y2 = b1[0], b1[1]
    x3, y3 = a2[0], a2[1]
    x4, y4 = b2[0], b2[1]

    a1 = (y2 - y1) / (x2 - x1)
    b1 = y1 - a1 * x1
    a2 = (y4 - y3) / (x4 - x3)
    b2 = y3 - a2 * x3

    xp = (b2 - b1) / (a1 - a2)
    return (xp, a1 * xp + b1)


def try_add_cross(Q, seen, sections, i, j, current_x):
    key = (min(i, j), max(i, j))
    if key in seen:
        return
    if not segments_intersect(sections[i], sections[j]):
        return
    p = find_point_of_intersection(sections[i], sections[j])
    if p[0] <= current_x:
        return
    seen.add(key)
    heapq.heappush(Q, (p[0], 2, key[0], key[1]))


def find_intersections(sections):
    """
    Funkcja znajduje wszystkie przecięcia zadanych odcinków
    :param sections: tablica odcinków w postaci krotek ktorek współrzędnych punktów końcowych odcinków
    :return: tablica punktów przecięć w postaci trzyelementowych krotek w których pierwszym elementem są współrzędne danego punktu, a drugim i trzecim indeksy prostych z listy wejściowej, które się przecinają w tym punkcie współrzędnych np.:
    [((x1, y1), id1,id2),
    ((x2, y2), id3, id4),
    ...]
    """
    events = build_events(sections)  # format (x, typ, indeks_odcinka)
    Q = [(current_x, typ, section_id, -1) for current_x, typ, section_id in events]
    T = []
    result = []
    seen = set()  # na pary juz dodane do Q, format (i, j) i < j

    while len(Q) > 0:

        current_x, typ, section_id, second_section_id = heapq.heappop(Q)
        if typ == 0:  # START
            pos = find_position(T, sections, section_id, current_x)  # pozycja w T na aktualny odcinek - trzymane w porządku y rosnącym
            T.insert(pos, section_id)

            if pos - 1 >= 0:
                try_add_cross(Q, seen, sections, T[pos - 1], T[pos], current_x)
            if pos + 1 < len(T):
                try_add_cross(Q, seen, sections, T[pos], T[pos + 1], current_x)
        elif typ == 1:
            pos = find_position(T, sections, section_id, current_x)

            if pos - 1 >= 0 and pos + 1 < len(T):
                try_add_cross(Q, seen, sections, T[pos - 1], T[pos + 1], current_x)

            T.pop(pos)
        else:
            i, j = section_id, second_section_id
            x, y = find_point_of_intersection(sections[i], sections[j])

            result.append(((x, y), i, j))

            lower_id = min(T.index(i), T.index(j))
            upper_id = lower_id + 1
            T[lower_id], T[upper_id] = T[upper_id], T[lower_id]

            if upper_id + 1 < len(T):
                try_add_cross(Q, seen, sections, T[upper_id], T[upper_id + 1], current_x)

            if lower_id - 1 >= 0:
                try_add_cross(Q, seen, sections, T[lower_id - 1], T[lower_id], current_x)

    return result
