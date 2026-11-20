"""Overlay the generated values on Figure 3 of the article PDF (page 5).

Figure 3 has four panels. Panel (a) plots 500 angles; replay.py reproduces all 500 of them as
360 * u, with u the MATLAB default stream (Mersenne Twister, seed 5489) after 15,936 discarded
draws. The dots of panels (b), (c) and (d) are not reproduced.

Top: the figure as published. Bottom: the same crop with
  - every dot that replay.py reproduces circled in red,
  - the generated value drawn as a black cross at the dot's own x position and the y position
    of the generated value (the axis map is a line fitted to published angle against y_pt),
  - the other extracted dots of the figure (panels b, c, d) circled in grey,
  - the reproduced group labelled with its stream positions and constant.

Writes overlays/figure_3_overlay.png and overlays/figure_3_zoom_a.png (a close-up of panel a).
Needs PyMuPDF, NumPy and matplotlib. Run replay.py first: it writes compare.csv.
"""
import csv
from pathlib import Path

import fitz
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "10.3390--ma17020379.pdf"
POINTS = HERE / f"{HERE.name}.csv"
OTHERS = HERE / "figure3_other_markers.csv"
OUT = HERE / "overlays"
PAGE = 4          # page 5 (0-based index)
ZOOM = 6          # render scale (pixels per pt)
TOL = 0.25        # degrees, the tolerance of replay.py
RED = "#d62728"
LABEL = "draws 15937-16436\n360 u"
GENERATOR = "MATLAB rng('default'); rand()"


def render(page, clip, zoom=ZOOM):
    pix = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=clip)
    return np.frombuffer(pix.samples, np.uint8).reshape(pix.h, pix.w, pix.n)[..., :3]


def load():
    gen = {r["Number of control point"]: r for r in csv.DictReader(open(HERE / "compare.csv"))}
    a = []
    for r in csv.DictReader(open(POINTS)):
        g = gen[r["Number of control point"]]
        diff = float(g["diff"])
        a.append({"x": float(r["marker_x_pt"]), "y": float(r["marker_y_pt"]),
                  "value": float(r["Angle/°"]), "generated": float(g["generated"]), "diff": diff,
                  "ok": abs(diff) <= TOL})
    # y position (pt) of a value: linear in the angle (the angles were read from y_pt)
    slope, icpt = np.polyfit([r["value"] for r in a], [r["y"] for r in a], 1)
    for r in a:
        r["y_gen"] = slope * r["generated"] + icpt
    # extracted dots of panels b, c, d (the off-page copy of panel a is left out)
    other = [(float(r["marker_x_pt"]), float(r["marker_y_pt"]))
             for r in csv.DictReader(open(OTHERS)) if not r["panel"].startswith("a ")]
    return a, np.array(other)


def draw(ax, a, other, ms_ring, ms_plus, lw_ring=0.8, lw_plus=0.7):
    rep = [r for r in a if r["ok"]]
    non = [r for r in a if not r["ok"]]
    grey = np.vstack([other, np.array([[r["x"], r["y"]] for r in non]).reshape(-1, 2)])
    ax.scatter(grey[:, 0], grey[:, 1], s=ms_ring * 1.6, facecolors="none", edgecolors="0.35", linewidths=lw_ring * 0.8)
    ax.scatter([r["x"] for r in rep], [r["y"] for r in rep], s=ms_ring, facecolors="none",
               edgecolors=RED, linewidths=lw_ring)
    ax.scatter([r["x"] for r in rep], [r["y_gen"] for r in rep], s=ms_plus, marker="+",
               color="black", linewidths=lw_plus)
    return rep


def legend(fig_, a, y=0.01, fs=9):
    handles = [
        Line2D([], [], ls="", marker="o", mfc="none", mec=RED, label="published dot, reproduced"),
        Line2D([], [], ls="", marker="+", color="black", label="generated value (360 u)"),
        Line2D([], [], ls="", marker="o", mfc="none", mec="0.35", label="published dot, not reproduced"),
    ]
    fig_.legend(handles=handles, loc="lower center", ncol=3, fontsize=fs, frameon=False,
                bbox_to_anchor=(0.5, y))
    big = max(abs(r["diff"]) for r in a if r["ok"])
    fig_.text(0.5, y + 0.05, f"max |published - generated| in this figure: {big:.3f} degrees",
              ha="center", fontsize=fs - 1, color="0.3")


def main():
    OUT.mkdir(exist_ok=True)
    a, other = load()
    n_rep = sum(r["ok"] for r in a)
    n_all = len(a) + len(other)
    page = fitz.open(PDF)[PAGE]

    # --- whole figure: panels (a)-(d) with axes, tick labels and the histogram insets -----------
    clip = fitz.Rect(48, 114, 548, 238)
    img = render(page, clip)
    ext = [clip.x0, clip.x1, clip.y1, clip.y0]
    w_in = 13.0
    h_in = 2 * w_in * clip.height / clip.width + 1.0
    fig_, axes = plt.subplots(2, 1, figsize=(w_in, h_in), dpi=130)
    for ax in axes:
        ax.imshow(img, extent=ext, interpolation="lanczos")
        ax.set_xlim(clip.x0, clip.x1)
        ax.set_ylim(clip.y1, clip.y0)
        ax.axis("off")
    axes[0].set_title("Figure 3 as published", fontsize=11)
    axes[1].set_title(f"Figure 3: {n_rep} of {n_all} dots reproduced (the {n_rep} dots of panel a) by {GENERATOR}",
                      fontsize=11)
    draw(axes[1], a, other, ms_ring=11, ms_plus=6, lw_ring=0.5, lw_plus=0.5)
    xs = [r["x"] for r in a if r["ok"]]
    axes[1].annotate(LABEL, (np.mean(xs), clip.y0 + 3), ha="center", va="top", fontsize=6.5, color=RED,
                     bbox=dict(boxstyle="round,pad=0.15", fc="white", ec=RED, lw=0.4, alpha=0.9))
    legend(fig_, a)
    fig_.subplots_adjust(left=0.01, right=0.99, top=0.95, bottom=0.095, hspace=0.12)
    fig_.savefig(OUT / "figure_3_overlay.png")
    plt.close(fig_)

    # --- close-up of panel (a): 500 dots, crosses inside the rings ------------------------------
    zc = fitz.Rect(48, 116, 172, 238)
    zimg = render(page, zc, 14)
    fz, axs = plt.subplots(1, 2, figsize=(11, 11 * zc.height / zc.width / 2 + 1.0), dpi=170)
    for ax in axs:
        ax.imshow(zimg, extent=[zc.x0, zc.x1, zc.y1, zc.y0], interpolation="lanczos")
        ax.set_xlim(zc.x0, zc.x1)
        ax.set_ylim(zc.y1, zc.y0)
        ax.axis("off")
    axs[0].set_title("Figure 3a as published", fontsize=10)
    axs[1].set_title(f"Figure 3a: {n_rep} of {len(a)} dots reproduced by {GENERATOR}", fontsize=10)
    draw(axs[1], a, np.empty((0, 2)), ms_ring=26, ms_plus=14, lw_ring=0.6, lw_plus=0.6)
    axs[1].annotate(LABEL, (np.mean(xs), zc.y0 + 2), ha="center", va="top", fontsize=6.5, color=RED,
                    bbox=dict(boxstyle="round,pad=0.15", fc="white", ec=RED, lw=0.4, alpha=0.9))
    legend(fz, a, fs=8)
    fz.subplots_adjust(left=0.01, right=0.99, top=0.94, bottom=0.12, wspace=0.03)
    fz.savefig(OUT / "figure_3_zoom_a.png")
    plt.close(fz)
    print("wrote", sorted(p.name for p in OUT.glob("*.png")))


if __name__ == "__main__":
    main()
