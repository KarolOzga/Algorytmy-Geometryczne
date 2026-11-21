from is_y_monotonic import is_y_monotonic
try:
    from .color_vertex import mat_det_3x3
except ImportError:
    from color_vertex import mat_det_3x3


def my_triangulation(polygon):
    """
    Funkcja dokonuje triangulacji wielokąta y-monotonicznego.
    :param polygon: tablica krotek punktów na płaszczyźnie euklidesowej podanych przeciwnie do ruchu wskazówek zegara
    :return: tablica krotek indeksów wierzchołków tworzących przekątne, np. [(1, 5), (2, 3)]
    """
    n = len(polygon)
    if n < 3:
        return []

    polygon = [(x, y) for x, y in polygon]
    epsilon = 1e-9

    if not is_y_monotonic(polygon):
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


def triangulation(polygon):
    return my_triangulation(polygon)


def triangulation_with_steps(polygon):
    """Return diagonals and snapshots describing the monotone triangulation sweep."""
    n = len(polygon)
    if n < 3:
        return [], []

    polygon = [(x, y) for x, y in polygon]
    epsilon = 1e-9

    if not is_y_monotonic(polygon):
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