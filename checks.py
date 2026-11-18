"""Consistency checks that go beyond the replay. NumPy only; reads the two CSV files."""
import csv
from pathlib import Path

import numpy as np
from numpy.lib.stride_tricks import sliding_window_view

HERE = Path(__file__).resolve().parent
SKIP, N = 15936, 500

with open(HERE / f"{HERE.name}.csv", newline="", encoding="utf-8") as f:
    rows = list(csv.DictReader(f))
ang = np.array([float(r["Angle/°"]) for r in rows])
y_pt = np.array([float(r["marker_y_pt"]) for r in rows])
with open(HERE / "figure3_other_markers.csv", newline="", encoding="utf-8") as f:
    other = list(csv.DictReader(f))

def series(panel):
    return np.array([float(r["marker_y_pt"]) for r in other if r["panel"].startswith(panel)])

STREAM = np.random.RandomState(5489).random_sample(400_000)
u = STREAM[SKIP:SKIP + N]

def corr(a, b):
    return float(np.corrcoef(a, b)[0, 1])

def scan(y, A, n=30):
    """best |Pearson r| between the first n values of y and every length-n window of A"""
    y = np.asarray(y[:n], float)
    y = (y - y.mean()) / y.std()
    W = sliding_window_view(A, n)
    W = (W - W.mean(1, keepdims=True)) / (W.std(1, keepdims=True) + 1e-12)
    c = W @ y / n
    order = np.argsort(-np.abs(c))
    return int(order[0]), float(c[order[0]]), float(np.abs(c[order[1]]))

print("1. Straight-line fit of the plotted angles on the generated draws u (draws 15937-16436)")
b, a = np.polyfit(u, ang, 1)
res = ang - (a + b * u)
print(f"   angle = {a:.3f} + {b:.3f} * u; Pearson r = {corr(u, ang):.7f}; largest residual {np.abs(res).max():.3f} degrees")
print(f"   (a fit of 360 * u needs no free parameters: largest |difference| {np.abs(ang - 360 * u).max():.3f} degrees)")

print("2. Resolution of the figure: the marker y coordinates lie on a coarse grid")
gaps = np.diff(np.unique(np.round(y_pt, 4)))
print(f"   all {len(y_pt)} y coordinates are multiples of 0.005 pt: "
      f"{bool(np.all(np.abs(y_pt / 0.005 - np.round(y_pt / 0.005)) < 1e-6))}; smallest gap between distinct values {gaps.min():.3f} pt")
print(f"   0.03 pt = {0.03 * 4.6561:.2f} degrees on the y axis (4.6561 degrees per pt, from the axis ticks); the largest difference "
      f"published - generated is {np.abs(ang - 360 * u).max():.3f} degrees, about 1.4 grid steps")

print("3. Alignment: the same comparison one draw earlier or later")
for k in (-2, -1, 0, 1, 2):
    uu = STREAM[SKIP + k:SKIP + k + N]
    print(f"   offset {SKIP + k:>6}: r = {corr(uu, ang):+.4f}")

print("4. Search of the first 400,000 draws (first 30 plotted angles against every window)")
off, r1, r2 = scan(ang, STREAM)
print(f"   best offset {off} (r = {r1:+.4f}); the next best window has |r| = {r2:.3f}")

print("5. Distribution of the plotted angles")
print(f"   min {ang.min():.2f}, max {ang.max():.2f}, mean {ang.mean():.2f} (uniform on 0-360: 180), "
      f"SD {ang.std():.2f} (uniform: {360 / np.sqrt(12):.2f})")
cnt, _ = np.histogram(ang, bins=np.arange(0, 361, 40))
print("   counts per 40-degree bin:", cnt.tolist())

print("6. The page also draws panel (a) a second time, partly outside the page")
off_pg = series("a off-page")
print(f"   r between its y coordinates and the same draws: {corr(off_pg, u):+.7f} (draws 15937-16436); "
      f"slope {np.polyfit(u, off_pg, 1)[0]:.3f} pt per unit u (visible copy: {np.polyfit(u, y_pt, 1)[0]:.3f})")

print("7. Panels (b), (c), (d): search of the first 400,000 uniform draws and standard-normal draws")
N_STREAM = np.random.RandomState(5489).standard_normal(400_000)
for tag, name in (("b", "b relative length"), ("c", "c long"), ("d", "d number")):
    y = series(name)
    print(f"   panel ({tag}), {len(y)} markers: uniform best offset {scan(y, STREAM)[0]}, |r| = {abs(scan(y, STREAM)[1]):.3f}; "
          f"normal best offset {scan(y, N_STREAM)[0]}, |r| = {abs(scan(y, N_STREAM)[1]):.3f}")
print("   (compare the runner-up window of check 4, |r| = 0.707; a match gives about 1)")
