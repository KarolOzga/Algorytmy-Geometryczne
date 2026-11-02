from functools import cmp_to_key
# import numpy

punkty = [
    [0, 0], [1, -4], [-1, -5], [-5, -3], [-3, -1],
    [-1, -3], [-2, -2], [-1, -1], [-2, -1], [-1, 1]
]


def mat_det_3x3(a, b, c):
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    # m = [
    #     [a[0], a[1], 1],
    #     [b[0], b[1], 1],
    #     [c[0], c[1], 1],
    # ]
    # plus = (
    #         (m[0][0] * m[1][1] * m[2][2]) +
    #         (m[0][1] * m[1][2] * m[2][0]) +
    #         (m[0][2] * m[1][0] * m[2][1])
    # )
    # minus = (
    #         (m[0][2] * m[1][1] * m[2][0]) +
    #         (m[0][0] * m[1][2] * m[2][1]) +
    #         (m[0][1] * m[1][0] * m[2][2])
    # )

    # # return numpy.linalg.det(m)
    # return plus - minus
    


def find_convex_hull_graham(points: list[list[int]], epsilon: float) -> list[list[int]]:
    min_y_point = min(points, key=lambda cords: (cords[1], cords[0]))

    def compare_points(point1, point2):
        det = mat_det_3x3(min_y_point, point1, point2)
        if det > epsilon:
            return -1
        elif det < -epsilon:
            return 1
        else:

            distance1 = (point1[0] - min_y_point[0]) ** 2 + (point1[1] - min_y_point[1]) ** 2
            distance2 = (point2[0] - min_y_point[0]) ** 2 + (point2[1] - min_y_point[1]) ** 2

            if distance1 < distance2:
                return -1
            elif distance1 > distance2:
                return 1
            return 0


    sorted_points_with_collinear_points = sorted(points, key=cmp_to_key(compare_points))
    n = len(sorted_points_with_collinear_points)
    sorted_points = [min_y_point]

    i = 1
    while i < n:
        while i+1 < n and abs(mat_det_3x3(min_y_point, sorted_points_with_collinear_points[i], sorted_points_with_collinear_points[i+1])) <= epsilon:
            i += 1
        sorted_points.append(sorted_points_with_collinear_points[i])
        i += 1

    if len(sorted_points) < 3: return sorted_points

    stos = [sorted_points[0], sorted_points[1], sorted_points[2]]
    m = len(sorted_points)
    i = 3
    while i < m:
        while len(stos) >= 2 and mat_det_3x3(stos[-2], stos[-1], sorted_points[i]) <= epsilon:
            stos.pop()
        stos.append(sorted_points[i])
        i += 1


    return stos


# print(find_convex_hull_graham(punkty, 10**-16))