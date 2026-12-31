# Stroke

A one-stroke gesture recognizer you can draw into: sketch a shape with the mouse or a finger and it names the shape, with the score it gave each of the top three candidates.

![Stroke](card-en.jpg)

## What it does

You draw one continuous line on a pad. The page resamples that line, compares it with twelve templates (circle, line, caret, zigzag, arrow right, arrow left, check, cross, rectangle, triangle, v, s curve) and returns the three best matches with a score from 0 to 1. Clicking a template draws it on the pad so you can see how the recognizer reads a clean stroke.

The whole page is in English and Arabic. The switch is in the header and it changes the language and the text direction, not just the labels.

## How to run it

```
pip install -r requirements.txt
python app.py
```

Then open http://localhost:8100. Set `PORT` if 8100 is taken. It is Python standard library only, no framework and no build step.

To re-measure the accuracy numbers below:

```
python bench.py
```

That writes `results.json`, which the page reads for its benchmark strip.

To run the tests:

```
python -m unittest test_recognize
```

## How it works

The recognizer follows the $1 algorithm (Wobbrock, Wilson and Li, 2007):

1. **Resample** the stroke to 64 evenly spaced points, so a fast stroke and a slow one look the same.
2. **Rotate** it to its indicative angle, the angle from the centroid to the first point, so the same shape drawn tilted still lines up.
3. **Scale** it to a 100 by 100 reference square and **translate** it to the origin, so size and position stop mattering.
4. **Compare** it point by point with each normalized template and take the mean point distance. The score is `1 - distance / half-diagonal`, so 1.0 is a perfect match.

`recognizer.py` holds the algorithm, `templates.py` the twelve shapes, `app.py` the small HTTP server and three endpoints: `/api/recognize`, `/api/templates` and `/api/results`.

## Measured result

`bench.py` builds 40 variants of every gesture and runs both conditions, 480 strokes each, on this machine. Steady hand is a clean stroke with small jitter. Wild stroke is the same shape drawn badly: rotated up to 25 degrees, scaled between 0.7 and 1.3, jittered by 3 units and with points dropped.

| Condition | Correct | Accuracy | Mean time per recognition |
| --- | --- | --- | --- |
| Steady hand | 470 / 480 | 97.9% | 0.239 ms |
| Wild stroke | 278 / 480 | 57.9% | 0.221 ms |

Every miss in the steady condition is a straight line read as a check or a zigzag, which is what a line looks like once you rotate it to its own indicative angle. The full per-gesture breakdown and the list of misses are in `results.json`.

## Limitations

- Twelve templates, all one stroke. A shape outside the set is still matched to the closest one it has, with no way to say "none of these".
- The score is relative. 0.87 means "closer than the others", not "87% sure".
- Rotation invariance is what costs the straight line its accuracy: rotating a line to its indicative angle makes its direction meaningless.
- It is a single-user demo with no storage. Nothing is saved between page loads.
- The Arabic font is Changa, embedded in the repo as `Changa.ttf`. The Arabic copy is Egyptian Arabic.

## If someone asks about it in an interview

**What is this?** A recognizer for one-stroke shapes. You draw, it tells you what you drew and how sure it is.

**Why the $1 algorithm and not a neural network?** A network needs a training set per shape and a GPU to train on. $1 needs twelve example strokes and runs in a quarter of a millisecond in plain Python. For twelve fixed shapes that is the right trade: I could explain every step of it on a whiteboard, and I could measure it honestly.

**What did you measure?** Two conditions, 480 strokes each. On clean strokes it gets 97.9%. On deliberately sloppy strokes it drops to 57.9%. I report both because the second one is the number a real finger produces.

**Why does it fail on sloppy strokes?** Because of the rotation step. It rotates every stroke to its own indicative angle before comparing, which makes it forgiving of tilt but destroys information: a straight line and a check start to look alike. Fixing that properly means comparing with rotation search rather than a single canonical angle, which is what $1's successor, the $P recognizer, does.

**What would you do next?** Add a rejection threshold so it can say "not one of mine", and swap the single-angle rotation for a search over a few rotations, then re-run the same benchmark to see what the accuracy costs.

## Files

```
app.py             HTTP server and JSON endpoints
recognizer.py      the $1 algorithm
templates.py       the twelve gestures as point lists
bench.py           the two-condition benchmark, writes results.json
results.json       the measured output the page displays
test_recognize.py  unit tests for the recognizer
index.html         the page
style.css          its styling
app.js             drawing pad, language switch, rendering
Changa.ttf         the embedded Arabic and Latin typeface
demo.mp4           screen recording of the app running
card-en.jpg        the card image
```
