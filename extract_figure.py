"""Read the plotted markers of Figure 3 (page 5) from the paper's PDF.

Optional: needs PyMuPDF (pip install pymupdf) and the PDF in sources/ (not distributed).
It rewrites the two CSV files that the other scripts read, so it is only needed to check
that the committed CSV files really come from the PDF.

  python extract_figure.py [path/to/paper.pdf]
"""
import csv
import sys
from pathlib import Path

import fitz  # PyMuPDF
import numpy as np

HERE = Path(__file__).resolve().parent
PDF = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "sources" / "10.3390--ma17020379.pdf"
NAME = HERE.name

page = fitz.open(PDF)[4]  # page 5
draws = page.get_drawings()

# --- axis calibration of panel (a), from the black tick marks drawn in the PDF ---------------
# y axis: ten major ticks at 0, 40, ..., 360 degrees (x = 68.542, length 1.5 pt)
yt = sorted(
    d["rect"].y0
    for d in draws
    if d["type"] == "s" and d["color"] == (0, 0, 0) and abs(d["rect"].x0 - 68.542) < 0.01
    and abs(d["rect"].width - 1.5) < 0.01 and abs(d["rect"].height) < 0.01
)
assert len(yt) == 10, yt
yt = np.array(yt[::-1])  # 0 degrees is the lowest tick, i.e. the largest y
deg_per_pt, deg_at_y0 = np.polyfit(yt, np.arange(0, 361, 40), 1)
# x axis: six major ticks at 0, 100, ..., 500 control points
xt = sorted(
    d["rect"].x0
    for d in draws
    if d["type"] == "s" and d["color"] == (0, 0, 0) and abs(d["rect"].y0 - 206.245) < 0.01
    and abs(d["rect"].height - 1.5) < 0.01 and d["rect"].width < 0.01
)
assert len(xt) == 6, xt
pt_per_cp, x_at_0 = np.polyfit(np.arange(0, 501, 100), xt, 1)  # pt per control point, x of point 0

def markers(match):
    """centres of the 4-curve circle markers whose stroke colour satisfies match(color)"""
    out = []
    for d in draws:
        if d["type"] == "fs" and len(d["items"]) == 4 and d["color"] and match(d["color"]):
            r = d["rect"]
            out.append(((r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2))
    return np.array(out)

onpage = lambda m: m[(m[:, 0] > 60) & (m[:, 0] < 600)]
blue = lambda c: c[0] < 0.01 and c[1] < 0.01 and c[2] > 0.99
a_all = markers(blue)
assert len(a_all) == 1000  # the page draws panel (a) twice, 500 markers each
copies = [a_all[:500], a_all[500:]]
copies.sort(key=lambda m: -m[:, 0].min())
a, a_off = copies                                          # visible copy; copy lying (partly) outside the page
assert a[:, 0].min() > 60 and a_off[:, 0].min() < 0
assert len(a) == 500 and len(a_off) == 500

rows = []
for i, (x, y) in enumerate(a):
    n_cp = (x - x_at_0) / pt_per_cp
    rows.append((int(round(n_cp)), round(deg_at_y0 + deg_per_pt * y, 6), round(x, 4), round(y, 4)))
assert [r[0] for r in rows] == list(range(1, 501))
with open(HERE / f"{NAME}.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Number of control point", "Angle/°", "marker_x_pt", "marker_y_pt"])
    w.writerows(rows)

others = []
for panel, match in [
    ("b relative length (red)", lambda c: c[0] > 0.99 and 0.0001 < c[1] < 0.001 and c[2] < 0.001),
    ("c long/short-axis ratio (orange)", lambda c: c[0] > 0.99 and 0.504 < c[1] < 0.52 and c[2] < 0.01),
    ("d number of control points (teal)", lambda c: c[0] < 0.01 and 0.504 < c[1] < 0.52 and 0.504 < c[2] < 0.52),
]:
    m = markers(match)
    for k, (x, y) in enumerate(m):
        others.append((panel, k, round(x, 4), round(y, 4)))
for k, (x, y) in enumerate(a_off):
    others.append(("a off-page copy", k, round(x, 4), round(y, 4)))
with open(HERE / "figure3_other_markers.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["panel", "index_in_pdf", "marker_x_pt", "marker_y_pt"])
    w.writerows(others)
print(f"panel (a): {len(rows)} markers; other panels: {len(others)} markers; "
      f"y axis {deg_per_pt:.4f} deg/pt, x axis {pt_per_cp:.4f} pt per control point")
