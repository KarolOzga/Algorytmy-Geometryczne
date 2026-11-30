import json

from is_y_monotonic import is_y_monotonic
try:
    from .color_vertex import mat_det_3x3
except ImportError:
    from color_vertex import mat_det_3x3


def my_triangulation(polygon, *, allow_non_monotone=False):
    """
    Funkcja dokonuje triangulacji wielokąta y-monotonicznego.
    :param polygon: tablica krotek punktów na płaszczyźnie euklidesowej podanych przeciwnie do ruchu wskazówek zegara
    :param allow_non_monotone: pozwala uruchomić algorytm dla innych wielokątów w celu wizualizacji jego ograniczeń
    :return: tablica krotek indeksów wierzchołków tworzących przekątne, np. [(1, 5), (2, 3)]
    """
    n = len(polygon)
    if n < 3:
        return []

    polygon = [(x, y) for x, y in polygon]
    epsilon = 1e-9

    if not allow_non_monotone and not is_y_monotonic(polygon):
        raise ValueError("Wielokąt nie jest monotoniczny względem osi Y.")

    top_idx = max(range(n), key=lambda i: polygon[i][1])
    bottom_idx = min(range(n), key=lambda i: polygon[i][1])

    left_list = []
    curr = (top_idx + 1) % n
    while curr != bottom_idx:
        left_list.append(curr)
        curr = (curr + 1) % n

    right_list = []
    curr = (top_idx - 1) % n
    while curr != bottom_idx:
        right_list.append(curr)
        curr = (curr - 1) % n

    left_chain = set(left_list)
    right_chain = set(right_list)

    merged = []
    i, j = 0, 0
    while i < len(left_list) and j < len(right_list):
        if polygon[left_list[i]][1] >= polygon[right_list[j]][1]:
            merged.append(left_list[i])
            i += 1
        else:
            merged.append(right_list[j])
            j += 1
    merged.extend(left_list[i:])
    merged.extend(right_list[j:])

    stack = [top_idx, merged[0]]
    diagonals = []

    for idx in merged[1:]:
        prev_idx = stack[-1]
        same_chain = (idx in left_chain and prev_idx in left_chain) or (
            idx in right_chain and prev_idx in right_chain
        )

        if not same_chain:
            last_popped = stack[-1]
            while len(stack) > 1:
                popped = stack.pop()
                diagonals.append((popped, idx))
            stack.pop()
            stack.append(last_popped)
            stack.append(idx)
        else:
            while len(stack) >= 2:
                top_of_stack = stack[-1]
                second_top = stack[-2]
                det = mat_det_3x3(polygon[second_top], polygon[top_of_stack], polygon[idx])

                can_connect = (
                    (idx in left_chain and det > epsilon)
                    or (idx in right_chain and det < -epsilon)
                )

                if can_connect:
                    stack.pop()
                    diagonals.append((second_top, idx))
                else:
                    break
            stack.append(idx)

    for stack_idx in stack[1:-1]:
        diagonals.append((stack_idx, bottom_idx))

    return diagonals


def triangulation(polygon, *, allow_non_monotone=False):
    return my_triangulation(
        polygon,
        allow_non_monotone=allow_non_monotone
    )


def triangulation_with_steps(polygon, *, allow_non_monotone=False):
    """Return diagonals and snapshots describing the monotone triangulation sweep."""
    n = len(polygon)
    if n < 3:
        return [], []

    polygon = [(x, y) for x, y in polygon]
    epsilon = 1e-9

    if not allow_non_monotone and not is_y_monotonic(polygon):
        raise ValueError("Wielokąt nie jest monotoniczny względem osi Y.")

    top_idx = max(range(n), key=lambda i: polygon[i][1])
    bottom_idx = min(range(n), key=lambda i: polygon[i][1])

    left_list = []
    curr = (top_idx + 1) % n
    while curr != bottom_idx:
        left_list.append(curr)
        curr = (curr + 1) % n

    right_list = []
    curr = (top_idx - 1) % n
    while curr != bottom_idx:
        right_list.append(curr)
        curr = (curr - 1) % n

    left_chain = set(left_list)
    right_chain = set(right_list)

    merged = []
    i, j = 0, 0
    while i < len(left_list) and j < len(right_list):
        if polygon[left_list[i]][1] >= polygon[right_list[j]][1]:
            merged.append(left_list[i])
            i += 1
        else:
            merged.append(right_list[j])
            j += 1
    merged.extend(left_list[i:])
    merged.extend(right_list[j:])

    stack = [top_idx, merged[0]]
    diagonals = []
    frames = []
    processed = set()

    def add_frame(current_idx):
        frames.append({
            "current": current_idx,
            "processed": set(processed),
            "stack": set(stack),
            "diagonals": list(diagonals),
        })

    add_frame(top_idx)
    processed.add(top_idx)
    add_frame(merged[0])
    processed.add(merged[0])

    for idx in merged[1:]:
        prev_idx = stack[-1]
        same_chain = (idx in left_chain and prev_idx in left_chain) or (
            idx in right_chain and prev_idx in right_chain
        )

        if not same_chain:
            last_popped = stack[-1]
            while len(stack) > 1:
                popped = stack.pop()
                diagonals.append((popped, idx))
            stack.pop()
            stack.append(last_popped)
            stack.append(idx)
        else:
            while len(stack) >= 2:
                top_of_stack = stack[-1]
                second_top = stack[-2]
                det = mat_det_3x3(polygon[second_top], polygon[top_of_stack], polygon[idx])

                can_connect = (
                    (idx in left_chain and det > epsilon)
                    or (idx in right_chain and det < -epsilon)
                )

                if can_connect:
                    stack.pop()
                    diagonals.append((second_top, idx))
                else:
                    break
            stack.append(idx)

        add_frame(idx)
        processed.add(idx)

    for stack_idx in stack[1:-1]:
        diagonals.append((stack_idx, bottom_idx))

    add_frame(bottom_idx)
    processed.add(bottom_idx)
    add_frame(bottom_idx)

    return diagonals, frames


def diagonals_to_triangles(polygon, diagonals):
    """
    Zamienia listę przekątnych triangulacji na listę trójek indeksów wierzchołków
    w czasie O(n).

    Metoda: dla każdego wierzchołka v zbieramy sąsiadów (boki i przekątne) i
    porządkujemy ich według przesunięcia cyklicznego (u - v) mod n - w triangulacji
    wielokąta prostego jest to kolejność kątowa wokół v. Kolejni sąsiedzi u_i, u_{i+1}
    tworzą z v trójkąt; każdy trójkąt jest widziany z trzech wierzchołków, więc
    zapisujemy go tylko z wierzchołka o najmniejszym indeksie. Sortowanie jest
    wykonywane jednym przebiegiem sortowania przez zliczanie (klucze 1..n-1)
    po wszystkich krawędziach naraz, więc cała procedura jest liniowa.

    :param polygon: tablica krotek punktów (przeciwnie do ruchu wskazówek zegara)
    :param diagonals: tablica krotek indeksów (a, b), np. wynik my_triangulation
    :return: lista trójek (i, j, k), każda CCW i zaczynająca się od najmniejszego
             indeksu, uporządkowana rosnąco po tym indeksie. Długość: n - 2.
    :raises ValueError: gdy przekątna pokrywa się z bokiem lub przekątne nie tworzą
                        triangulacji (np. wielokąt niemonotoniczny).
    """
    n = len(polygon)
    if n < 3:
        return []
    if len(diagonals) != n - 3:
        raise ValueError(f"Oczekiwano {n - 3} przekątnych, otrzymano {len(diagonals)}.")

    edges = [(i, (i + 1) % n) for i in range(n)]
    for a, b in diagonals:
        if (a - b) % n in (0, 1, n - 1):
            raise ValueError(f"Przekątna ({a}, {b}) pokrywa się z bokiem wielokąta.")
        edges.append((a, b))

    # krawędzie skierowane (v, u) pogrupowane przez zliczanie po kluczu (u - v) mod n
    buckets = [[] for _ in range(n)]
    for a, b in edges:
        buckets[(b - a) % n].append((a, b))
        buckets[(a - b) % n].append((b, a))
    adj = [[] for _ in range(n)]
    for bucket in buckets:
        for v, u in bucket:
            adj[v].append(u)

    triangles = []
    for v in range(n):
        nb = adj[v]
        for i in range(len(nb) - 1):
            if v < nb[i] and v < nb[i + 1]:
                triangles.append((v, nb[i], nb[i + 1]))
    if len(triangles) != n - 2:
        raise ValueError(
            f"Przekątne nie tworzą triangulacji: znaleziono {len(triangles)} trójkątów zamiast {n - 2}."
        )
    return triangles


def triangulation_triples(polygon, *, allow_non_monotone=False):
    """
    Pełny wynik triangulacji w postaci: (współrzędne wierzchołków, trójki indeksów).
    Informacja geometryczna jest oddzielona od topologicznej.
    """
    diagonals = my_triangulation(polygon, allow_non_monotone=allow_non_monotone)
    vertices = [(x, y) for x, y in polygon]
    return vertices, diagonals_to_triangles(vertices, diagonals)


def polygon_area(polygon):
    """Pole wielokąta (wzór Gaussa); dodatnie dla kolejności przeciwnej do ruchu wskazówek zegara."""
    n = len(polygon)
    return sum(
        polygon[i][0] * polygon[(i + 1) % n][1] - polygon[(i + 1) % n][0] * polygon[i][1]
        for i in range(n)
    ) / 2


def check_triangulation(polygon, triangles, epsilon=1e-9):
    """
    Kontrola poprawności triangulacji:
    - liczba trójkątów równa n - 2,
    - każda trójka zorientowana przeciwnie do ruchu wskazówek zegara (wyznacznik > 0),
    - suma pól trójkątów równa polu wielokąta.
    """
    n = len(polygon)
    all_ccw = all(
        mat_det_3x3(polygon[i], polygon[j], polygon[k]) > epsilon for i, j, k in triangles
    )
    area_polygon = polygon_area(polygon)
    # pola bez znaku: przy znakach suma zawsze równałaby się polu wielokąta (wzór Gaussa),
    # także dla błędnej triangulacji, więc nie wykryłaby błędu
    area_triangles = sum(
        abs(mat_det_3x3(polygon[i], polygon[j], polygon[k])) / 2 for i, j, k in triangles
    )
    return {
        "count_ok": len(triangles) == n - 2,
        "all_ccw": all_ccw,
        "area_polygon": area_polygon,
        "area_triangles": area_triangles,
        "area_ok": abs(area_polygon - area_triangles) <= 1e-9 * max(1.0, abs(area_polygon)),
    }


def save_triangulation(polygon, triangles, path):
    """
    Zapisuje triangulację do pliku JSON: najpierw współrzędne punktów ("vertices"),
    potem tablica trójek indeksów ("triangles").
    """
    data = {
        "vertices": [[x, y] for x, y in polygon],
        "triangles": [list(t) for t in triangles],
    }
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4)