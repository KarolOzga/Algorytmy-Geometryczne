points = [(1, 2), (2, 3), (3, 4), (4, 5), (5, 6)]

def mat_det_3x3(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])



def is_y_monotonic(points: list[tuple[int, int]], epsilon: float) -> bool:
    if len(points) < 2: return True
    n = len(points)

    for i in range(n):
        currentPoint = points[i]

        prevPoint = points[(i - 1) % n]
        nextPoint = points[(i + 1) % n]

        if prevPoint[1] == currentPoint[1] or nextPoint[1] == currentPoint[1]:
            continue

        det = mat_det_3x3(prevPoint, nextPoint, currentPoint)

        if prevPoint[1] > currentPoint[1] and nextPoint[1] > currentPoint[1] and det > epsilon:
            return False

        if prevPoint[1] < currentPoint[1] and nextPoint[1] < currentPoint[1] and det > epsilon:
            return False

    return True


