punkty = [
    [0, 0], [1, -4], [-1, -5], [-5, -3], [-3, -1],
    [-1, -3], [-2, -2], [-1, -1], [-2, -1], [-1, 1]
]

def mat_det_3x3(a, b, c):
    m = [
        [a[0], a[1], 1],
        [b[0], b[1], 1],
        [c[0], c[1], 1],
    ]
    plus = (
            (m[0][0] * m[1][1] * m[2][2]) +
            (m[0][1] * m[1][2] * m[2][0]) +
            (m[0][2] * m[1][0] * m[2][1])
    )
    minus = (
            (m[0][2] * m[1][1] * m[2][0]) +
            (m[0][0] * m[1][2] * m[2][1]) +
            (m[0][1] * m[1][0] * m[2][2])
    )

    return plus - minus

def find_convex_hull(points: list[list[int]], epsilon: float) -> list[list[int]]:
    n = len(points)
    if n < 3: return points
    min_y_point = min(points, key=lambda cords: (cords[1], cords[0]))
    idx = points.index(min_y_point)
    hull = [min_y_point]
    best_candidate_idx = (idx + 1)% n

    while best_candidate_idx != idx:
        best_candidate_idx = (best_candidate_idx + 1) % n

        for j in range(n):
            if best_candidate_idx == j: continue
            if mat_det_3x3(hull[-1], points[best_candidate_idx], points[j]) < -epsilon:
                best_candidate_idx = j
            elif abs(mat_det_3x3(hull[-1], points[best_candidate_idx], points[j])) <= epsilon:
                dist_best = (points[best_candidate_idx][0] - hull[-1][0]) ** 2 + (points[best_candidate_idx][1] - hull[-1][1]) ** 2
                dist_j = (points[j][0] - hull[-1][0]) ** 2 + (points[j][1] - hull[-1][1]) ** 2

                if dist_j > dist_best:
                    best_candidate_idx = j

        hull.append(points[best_candidate_idx])

    hull.pop()
    return hull


print(find_convex_hull(punkty, 0))
