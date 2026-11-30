points = [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6)]



def is_y_monotonic(points, epsilon=1e-9):
    n = len(points)
    if n <= 3:
        return True

    max_idx = max(range(n), key=lambda i: points[i][1])
    min_idx = min(range(n), key=lambda i: points[i][1])

    curr = max_idx
    while curr != min_idx:
        nxt = (curr + 1) % n
        if points[nxt][1] > points[curr][1] + epsilon:
            return False
        curr = nxt

    curr = max_idx
    while curr != min_idx:
        prev = (curr - 1) % n
        if points[prev][1] > points[curr][1] + epsilon:
            return False
        curr = prev

    return True

