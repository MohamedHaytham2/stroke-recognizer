"""Twelve one-stroke gestures, each written as a list of points."""

import math


def circle():
    return [(50 + 40 * math.cos(t / 24 * 2 * math.pi), 50 + 40 * math.sin(t / 24 * 2 * math.pi)) for t in range(25)]


def line():
    return [(10 + i * 3.3, 50) for i in range(25)]


def caret():
    return [(20, 80), (50, 20), (80, 80)]


def zigzag():
    return [(10, 80), (30, 25), (50, 80), (70, 25), (90, 80)]


def arrow_right():
    return [(20, 50), (80, 50), (62, 34), (80, 50), (62, 66)]


def arrow_left():
    return [(80, 50), (20, 50), (38, 34), (20, 50), (38, 66)]


def check():
    return [(20, 55), (42, 78), (82, 22)]


def cross():
    return [(25, 25), (75, 75), (75, 25), (25, 75)]


def rectangle():
    return [(20, 20), (80, 20), (80, 80), (20, 80), (20, 20)]


def triangle():
    return [(50, 20), (82, 80), (18, 80), (50, 20)]


def v_shape():
    return [(20, 25), (50, 80), (80, 25)]


def s_curve():
    return [(75, 25), (35, 25), (35, 50), (65, 50), (65, 75), (25, 75)]


GESTURES = [
    ("circle", circle), ("line", line), ("caret", caret), ("zigzag", zigzag),
    ("arrow right", arrow_right), ("arrow left", arrow_left), ("check", check),
    ("cross", cross), ("rectangle", rectangle), ("triangle", triangle),
    ("v", v_shape), ("s curve", s_curve),
]


def all_gestures():
    return [{"name": name, "points": fn()} for name, fn in GESTURES]
