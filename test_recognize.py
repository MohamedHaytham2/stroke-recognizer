"""Tests for the recognizer and the template set."""

import math
import unittest

import recognizer as R
import templates as T


def variants(points, n=8):
    """The same stroke rotated, scaled and shifted."""
    out = []
    for i in range(n):
        theta = 2 * math.pi * i / n
        k = 0.6 + 0.1 * i
        cos, sin = math.cos(theta), math.sin(theta)
        out.append([((p[0] * cos - p[1] * sin) * k + 30, (p[0] * sin + p[1] * cos) * k + 12) for p in points])
    return out


class RecognizerTest(unittest.TestCase):
    def setUp(self):
        self.templates = [{"name": g["name"], "normalized": R.normalize(g["points"])} for g in T.all_gestures()]

    def test_twelve_templates(self):
        self.assertEqual(len(self.templates), 12)

    def test_resample_gives_fixed_length(self):
        for g in T.all_gestures():
            self.assertEqual(len(R.resample(g["points"])), R.N)

    def test_resample_keeps_endpoints(self):
        pts = T.line()
        out = R.resample(pts)
        self.assertLess(R.distance(out[0], pts[0]), 2.0)
        self.assertLess(R.distance(out[-1], pts[-1]), 2.0)

    def test_normalize_is_centred_and_bounded(self):
        norm = R.normalize(T.circle())
        self.assertEqual(len(norm), R.N)
        cx, cy = R.centroid(norm)
        self.assertLess(abs(cx), 1e-6)
        self.assertLess(abs(cy), 1e-6)
        xs = [p[0] for p in norm]
        ys = [p[1] for p in norm]
        self.assertAlmostEqual(max(xs) - min(xs), R.SIZE, places=6)
        self.assertAlmostEqual(max(ys) - min(ys), R.SIZE, places=6)

    def test_score_bounds(self):
        self.assertAlmostEqual(R.score_of(0.0), 1.0)
        self.assertEqual(R.score_of(R.HALF_DIAGONAL * 2), 0.0)
        self.assertGreater(R.score_of(1.0), 0.0)

    def test_every_shape_matches_itself(self):
        for g in T.all_gestures():
            best = R.recognize(g["points"], self.templates, top=1)[0]
            self.assertEqual(best["name"], g["name"], g["name"])

    def test_rotated_and_scaled_shapes_still_match(self):
        hits = 0
        total = 0
        for g in T.all_gestures():
            for v in variants(g["points"]):
                total += 1
                if R.recognize(v, self.templates, top=1)[0]["name"] == g["name"]:
                    hits += 1
        self.assertGreaterEqual(hits / total, 0.9, "%d of %d" % (hits, total))

    def test_top_three_are_ordered(self):
        res = R.recognize(T.circle(), self.templates, top=3)
        self.assertEqual(len(res), 3)
        self.assertEqual([r["score"] for r in res], sorted([r["score"] for r in res], reverse=True))

    def test_results_json_matches_bench_shape(self):
        import json
        import os
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results.json")
        with open(path) as fh:
            data = json.load(fh)
        self.assertEqual(data["gestures"], 12)
        for cond in ("steady hand", "wild stroke"):
            block = data["conditions"][cond]
            self.assertEqual(block["trials"], 480)
            self.assertGreater(block["correct"], 0)
            self.assertAlmostEqual(block["accuracy"], block["correct"] / block["trials"], places=3)


if __name__ == "__main__":
    unittest.main()
