"""A one-stroke gesture recognizer, following the $1 algorithm.

Resample the stroke to a fixed number of points, rotate it to its indicative
angle, scale it to a reference square, then compare it point by point with each
template. The closest template wins, and the average point distance is the score.
"""

import math

N = 64          # points every stroke is resampled to
SIZE = 100.0    # reference square the stroke is scaled into
HALF_DIAGONAL = 0.5 * math.sqrt(SIZE * SIZE + SIZE * SIZE)


def path_length(points):
    return sum(distance(points[i], points[i + 1]) for i in range(len(points) - 1))


def distance(a, b):
    return math.hypot(b[0] - a[0], b[1] - a[1])


def resample(points, n=N):
    points = list(points)
    total = path_length(points)
    if total == 0 or len(points) < 2:
        return [points[0]] * n
    step = total / (n - 1)
    out = [points[0]]
    acc = 0.0
    i = 1
    current = points[0]
    while i < len(points):
        d = distance(current, points[i])
        if acc + d >= step:
            t = (step - acc) / d if d else 0
            new = (current[0] + t * (points[i][0] - current[0]),
                   current[1] + t * (points[i][1] - current[1]))
            out.append(new)
            current = new
            acc = 0.0
        else:
            acc += d
            current = points[i]
            i += 1
    while len(out) < n:
        out.append(points[-1])
    return out[:n]


def centroid(points):
    return (sum(p[0] for p in points) / len(points), sum(p[1] for p in points) / len(points))


def indicative_angle(points):
    c = centroid(points)
    return math.atan2(c[1] - points[0][1], c[0] - points[0][0])


def rotate_by(points, theta):
    c = centroid(points)
    cos, sin = math.cos(theta), math.sin(theta)
    return [((p[0] - c[0]) * cos - (p[1] - c[1]) * sin + c[0],
             (p[0] - c[0]) * sin + (p[1] - c[1]) * cos + c[1]) for p in points]


def scale_to(points, size=SIZE):
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]
    w = max(max(xs) - min(xs), 1e-6)
    h = max(max(ys) - min(ys), 1e-6)
    return [(p[0] * size / w, p[1] * size / h) for p in points]


def translate_to_origin(points):
    c = centroid(points)
    return [(p[0] - c[0], p[1] - c[1]) for p in points]


def normalize(points):
    pts = resample(points)
    pts = rotate_by(pts, -indicative_angle(pts))
    pts = scale_to(pts)
    return translate_to_origin(pts)


def path_distance(a, b):
    return sum(distance(a[i], b[i]) for i in range(len(a))) / len(a)


def score_of(distance_value):
    """Turn a mean point distance into a 0-1 score, as the $1 paper does."""
    return max(0.0, 1.0 - distance_value / HALF_DIAGONAL)


def recognize(points, templates, top=3):
    if len(points) < 2:
        return []
    candidate = normalize(points)
    scored = []
    for t in templates:
        d = path_distance(candidate, t["normalized"])
        scored.append({"name": t["name"], "distance": round(d, 3), "score": round(score_of(d), 3)})
    scored.sort(key=lambda r: r["distance"])
    return scored[:top]
