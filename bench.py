"""How often the recognizer names a gesture right when the stroke is imperfect.

Every gesture is turned into 40 variants: rotated up to 25 degrees either way,
scaled between 0.7 and 1.3, moved, jittered, and given a different number of
points. Each variant is recognized against the clean templates.
"""

import json
import random
import time

import recognizer as R
import templates as T

VARIANTS = 40


def variant(points, rnd, rotate, scale, jitter):
    theta = math.radians(rotate)
    cos, sin = math.cos(theta), math.sin(theta)
    cx = sum(p[0] for p in points) / len(points)
    cy = sum(p[1] for p in points) / len(points)
    out = []
    for x, y in points:
        x, y = (x - cx) * scale, (y - cy) * scale
        x, y = x * cos - y * sin, x * sin + y * cos
        out.append((x + cx + rnd.uniform(-jitter, jitter), y + cy + rnd.uniform(-jitter, jitter)))
    return out


import math  # noqa: E402  (used by variant)


CONDITIONS = {
    "steady hand": {"rotate": 8, "scale": (0.85, 1.15), "jitter": 1.5, "decimate": False},
    "wild stroke": {"rotate": 25, "scale": (0.7, 1.3), "jitter": 3.0, "decimate": True},
}


def run_condition(cfg):
    correct = total = 0
    times = []
    per_gesture = {}
    misses = []
    templates = [{"name": g["name"], "points": g["points"]} for g in T.all_gestures()]
    for t in templates:
        t["normalized"] = R.normalize(t["points"])
    for g in T.all_gestures():
        name = g["name"]
        hits = 0
        for i in range(VARIANTS):
            rnd = random.Random(hash((name, i)) & 0xFFFF)
            stroke = variant(g["points"], rnd, rnd.uniform(-cfg["rotate"], cfg["rotate"]),
                             rnd.uniform(*cfg["scale"]), rnd.uniform(0, cfg["jitter"]))
            if cfg["decimate"]:
                stroke = stroke[::rnd.choice([1, 1, 2, 3])] or stroke[:2]
            t0 = time.perf_counter()
            result = R.recognize(stroke, templates, top=3)
            times.append((time.perf_counter() - t0) * 1000.0)
            total += 1
            if result and result[0]["name"] == name:
                correct += 1
                hits += 1
            elif len(misses) < 12:
                misses.append({"gesture": name, "said": result[0]["name"] if result else None})
        per_gesture[name] = {"correct": hits, "total": VARIANTS}
    times.sort()
    return {
        "trials": total, "correct": correct, "accuracy": round(correct / total, 4),
        "mean_ms": round(sum(times) / len(times), 3),
        "p95_ms": round(times[int(len(times) * 0.95) - 1], 3),
        "per_gesture": per_gesture, "misses": misses,
    }


def run():
    conditions = {name: run_condition(cfg) for name, cfg in CONDITIONS.items()}
    results = {
        "gestures": len(T.GESTURES),
        "variants_per_gesture": VARIANTS,
        "conditions": conditions,
    }
    with open("results.json", "w") as fh:
        json.dump(results, fh, indent=2)
    for name, c in conditions.items():
        print(name, c["correct"], "/", c["trials"], c["accuracy"], c["mean_ms"], "ms")
    return results


def _old_run():
    templates = [{"name": g["name"], "points": g["points"]} for g in T.all_gestures()]
    for t in templates:
        t["normalized"] = R.normalize(t["points"])

    correct = 0
    total = 0
    times = []
    per_gesture = {}
    misses = []
    for g in T.all_gestures():
        name = g["name"]
        hits = 0
        for i in range(VARIANTS):
            rnd = random.Random(hash((name, i)) & 0xFFFF)
            stroke = variant(g["points"], rnd, rnd.uniform(-25, 25),
                             rnd.uniform(0.7, 1.3), rnd.uniform(0, 3))
            stroke = stroke[::rnd.choice([1, 1, 2, 3])] or stroke[:2]
            t0 = time.perf_counter()
            result = R.recognize(stroke, templates, top=3)
            times.append((time.perf_counter() - t0) * 1000.0)
            total += 1
            if result and result[0]["name"] == name:
                correct += 1
                hits += 1
            else:
                misses.append({
                    "gesture": name,
                    "said": result[0]["name"] if result else None,
                    "score": result[0]["score"] if result else None,
                })
        per_gesture[name] = {"correct": hits, "total": VARIANTS}

    times.sort()
    results = {
        "gestures": len(T.GESTURES),
        "variants_per_gesture": VARIANTS,
        "trials": total,
        "correct": correct,
        "accuracy": round(correct / total, 4),
        "mean_ms": round(sum(times) / len(times), 3),
        "p95_ms": round(times[int(len(times) * 0.95) - 1], 3),
        "per_gesture": per_gesture,
        "misses": misses[:20],
    }
    with open("results.json", "w") as fh:
        json.dump(results, fh, indent=2)
    print(json.dumps({k: v for k, v in results.items() if k not in ("misses", "per_gesture")}, indent=2))
    print(json.dumps(per_gesture, indent=1))


if __name__ == "__main__":
    run()
