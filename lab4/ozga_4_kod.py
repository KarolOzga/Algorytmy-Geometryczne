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
        if typ == 0:
            pos = find_position(T, sections, idx, x)
            T.insert(pos, idx)

            if pos - 1 >= 0:
                if segments_intersect(sections[T[pos-1]], sections[T[pos]]): return True
            if pos + 1 < len(T):
                if segments_intersect(sections[T[pos]], sections[T[pos + 1]]): return True
        else:

            pos = find_position(T, sections, idx, x)

            if pos >= len(T) or T[pos] != idx: pos = T.index(idx)

            if pos -1 >= 0 and pos + 1 < len(T):
                if segments_intersect(sections[T[pos-1]], sections[T[pos+1]]): return True

            T.pop(pos)
    return False

