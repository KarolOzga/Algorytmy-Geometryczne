def mat_det_3x3(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])



def color_vertex(polygon):
    """
    Funkcja dzieli wierzchołki na kategorie i przypisuje wierzchołkom odpowiednie numery: 0 - początkowy, 1 - końcowy, 2 - łączący, 3 - dzielący, 4 - prawdiłowy
    :param polygon: tablica krotek punktów na płaszczyźnie euklidesowej podanych przeciwnie do ruchu wskazówek zegara - nasz wielokąt
    :return: tablica o długości n, gdzie n = len(polygon), zawierająca cyfry z przedziału 0 - 4, gdzie T[i] odpowiada kategorii i-tego wierzchołka.
    """
    n = len(polygon)
    result = [0] * n

    for i in range(n):
        prev = polygon[(i - 1) % n]
        curr = polygon[i]
        next = polygon[(i + 1) % n]

        det = mat_det_3x3(prev, next, curr)

        if curr[1] > prev[1] and curr[1] > next[1] and det < 0:
            result[i] = 0  # początkowy
        elif curr[1] < prev[1] and curr[1] < next[1] and det < 0:
            result[i] = 1  # końcowy
        elif curr[1] < prev[1] and curr[1] < next[1] and det > 0:
            result[i] = 2  # łączący
        elif curr[1] > prev[1] and curr[1] > next[1] and det > 0:
            result[i] = 3  # dzielący
        else:
            result[i] = 4  # prawidłowy

    return result

