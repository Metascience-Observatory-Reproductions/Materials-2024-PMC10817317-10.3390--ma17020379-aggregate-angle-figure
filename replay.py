"""Regenerate the 500 angles plotted in Figure 3a and compare them with the figure.

Plain NumPy. The published values are the angles read from the vector graphics of the
paper's PDF (page 5, Figure 3a, y axis "Angle/°"), see extract_figure.py.
"""
import csv
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
TOL = 0.25  # degrees: the PDF stores marker positions on a 0.03 pt grid (about 0.14 degrees)
SKIP = 15936  # draws discarded after seeding
N = 500

with open(HERE / f"{HERE.name}.csv", newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
ids = [r["Number of control point"] for r in rows]
published = np.array([float(r["Angle/°"]) for r in rows])
assert len(published) == N

np.random.seed(5489)
u = np.random.random_sample(SKIP + N)[SKIP:]
generated = 360.0 * u

diff = published - generated
with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Number of control point", "published", "generated", "diff"])
    for i, p, g, d in zip(ids, published, generated, diff):
        w.writerow([i, repr(float(p)), repr(float(g)), "0" if d == 0 else f"{d:.2e}"])

ok = int(np.sum(np.abs(diff) <= TOL))
print(f"largest |published - generated| = {np.abs(diff).max():.3f} degrees; mean {diff.mean():.3f}; SD {diff.std():.3f}")
print(f"{ok} of {N} plotted angles reproduced within {TOL} degrees (stream positions {SKIP + 1}-{SKIP + N}, 360 * u)")
sys.exit(0 if ok == N else 1)
