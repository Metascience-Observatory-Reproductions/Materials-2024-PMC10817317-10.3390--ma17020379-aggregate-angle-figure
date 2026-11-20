# Reproducing data in "Predicting the Elastic Modulus of Recycled Concrete Considering Material Nonuniformity: Mesoscale Numerical Method" with a random number generator

**Summary**

- The 500 angles plotted in Figure 3a (y axis "Angle/°", against "Number of control point" 1 to 500) are equal, point for point, to `360 * u`, where `u` are 500 consecutive uniform draws of MATLAB's default stream (Mersenne Twister, seed 5489), taken after discarding the first 15,936 draws.
- The "published" values are not printed numbers. They are the marker positions read from the vector graphics of the paper's PDF and converted to degrees with the figure's own axis ticks. All 500 agree with the generated values to within 0.2 degrees, which is about the resolution of the figure; the Pearson correlation is 0.9999997.
- The paper presents the figure as "the recognition results of concrete feature Angle θ" identified from CT images of concrete. It does not say that the angles were generated.
- Panels (b), (c) and (d) of the same figure were searched against the same generators and do not match.

## Paper

Zhang J., Zhu X., Zhou M., Huang X. "Predicting the Elastic Modulus of Recycled Concrete Considering Material Nonuniformity: Mesoscale Numerical Method." *Materials* 2024, 17, 379.
[doi:10.3390/ma17020379](https://doi.org/10.3390/ma17020379) ·
[Europe PMC](https://europepmc.org/article/PMC/PMC10817317).

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## Figure

Figure 3 (page 5) has four scatter plots with histogram insets. This repository concerns panel (a). Its caption is "Figure 3 Identification results of feature parameters. (a) feature angles; (b) relative length; (c) long-axis/short-axis ratio; (d) the number of control points." Panel (a) plots one angle for each of 500 numbered control points, between 0 and 360 degrees.

What the paper says about these values (section 2.1, "Identification for Concrete Model"):

- "In order to reconstruct the geometric model of concrete coarse aggregate, based on a set of CT scan results, the identification method proposed in this paper was adopted to identify and extract the geometric features of coarse aggregate, and the results are shown in Figure 3."
- "Figure 3a shows the recognition results of concrete feature Angle θ. It can be found that the spatial distribution of the feature angle is significantly random and presents the characteristics of random distribution".
- The angle is defined as "Angle θ between the line segment and horizontal line", the line from the midpoint of a particle's outer rectangle to one of its feature points, with the analysis done in "Matlab software (2018)".
- Data availability: "Data are contained within the article." There is no supplementary file, no table of these angles, and no statement that any values were simulated.

## Finding

The angles of Figure 3a are reproduced by these lines, run in a fresh MATLAB session (the authors state that they used MATLAB; this is not known to be how the angles were made):

```matlab
rng('default');                          % MATLAB's default Mersenne Twister, seed 5489
rand(15936, 1);                          % the first 15936 draws are not used
controlPoint = (1:500)';                 % x axis of Figure 3a, "Number of control point"
angle = 360 * rand(500, 1);              % y axis of Figure 3a, "Angle/°"
```

- The angles are uniform draws on 0 to 360 degrees (`360 * u`, no other constant). They are draws 15,937 to 16,436 of the stream counted from 1, in the order of the control point numbers.
- What used the first 15,936 draws is unknown (see "Not explained").
- The paper's text does not say the angles were generated. It describes them as identification results from CT images.
- `replay.py` (NumPy) and `replay.m` (MATLAB or GNU Octave) regenerate the draws and compare every point with the figure. Pass means all 500 differences are within 0.25 degrees. The tolerance is set by the figure, not by a printed precision: the PDF stores marker positions on a 0.03 pt grid, and 0.03 pt is 0.14 degrees on this axis. `python replay.py` prints:

```
500 of 500 plotted angles reproduced within 0.25 degrees (stream positions 15937-16436, 360 * u)
```

- `extract_figure.py` (optional; needs PyMuPDF and the PDF in `sources/`) writes the two CSV files from the PDF; the other scripts read only those.

### Published vs generated values

"Published" is the angle read from the figure; "generated" is `360 * u` from the script above. Both are shown to two decimals; `compare.csv` has the unrounded generated values and the differences for all 500 points.

<table>
  <thead>
    <tr><th rowspan="2">Number of control point</th><th colspan="3">Angle/° (Figure 3a, y axis)</th></tr>
    <tr><th>published</th><th>generated</th><th>difference</th></tr>
  </thead>
  <tbody>
    <tr><td align="center">1</td><td align="right">154.63</td><td align="right">154.61</td><td align="right">+0.03</td></tr>
    <tr><td align="center">2</td><td align="right">305.77</td><td align="right">305.82</td><td align="right">-0.05</td></tr>
    <tr><td align="center">3</td><td align="right">235.37</td><td align="right">235.52</td><td align="right">-0.15</td></tr>
    <tr><td align="center">4</td><td align="right">181.73</td><td align="right">181.53</td><td align="right">+0.20</td></tr>
    <tr><td align="center">5</td><td align="right">132.56</td><td align="right">132.67</td><td align="right">-0.10</td></tr>
    <tr><td align="center">6</td><td align="right">246.82</td><td align="right">246.69</td><td align="right">+0.13</td></tr>
    <tr><td align="center" colspan="4">points 7 to 494: see <code>compare.csv</code></td></tr>
    <tr><td align="center">495</td><td align="right">293.76</td><td align="right">293.89</td><td align="right">-0.13</td></tr>
    <tr><td align="center">496</td><td align="right">30.18</td><td align="right">30.15</td><td align="right">+0.03</td></tr>
    <tr><td align="center">497</td><td align="right">4.06</td><td align="right">4.13</td><td align="right">-0.08</td></tr>
    <tr><td align="center">498</td><td align="right">131.73</td><td align="right">131.62</td><td align="right">+0.10</td></tr>
    <tr><td align="center">499</td><td align="right">148.49</td><td align="right">148.60</td><td align="right">-0.11</td></tr>
    <tr><td align="center">500</td><td align="right">149.88</td><td align="right">149.77</td><td align="right">+0.12</td></tr>
  </tbody>
</table>

## Figure overlays

Red ring: a published dot that `replay.py` reproduces. Black `+`: the generated value `360 * u`, at the dot's own x position. Grey ring: an extracted dot of the figure that is not reproduced (panels b, c and d). Panel (a) has dots under its histogram inset; they are drawn in the PDF beneath the inset and are marked there too (`python make_overlays.py`).

![Figure 3: 500 of 1399 points reproduced](overlays/figure_3_overlay.png)

Figure 3 of Zhang et al. 2024 (CC BY 4.0), with markers added.

![Figure 3a: 500 of 500 points reproduced](overlays/figure_3_zoom_a.png)

Figure 3a of Zhang et al. 2024 (CC BY 4.0), with markers added (close-up of panel a).

## Supporting observations (`python checks.py`)

1. **A free line fit gives the same map.** Fitting the plotted angles on the draws gives `angle = 0.011 + 360.007 * u` with r = 0.9999997. The largest difference from `360 * u` is 0.199 degrees.
2. **The differences are the figure's resolution.** All 500 marker y coordinates are multiples of 0.005 pt, and the smallest gap between two distinct values is 0.030 pt (0.14 degrees). The largest difference is about 1.4 grid steps.
3. **The alignment is exact.** One draw earlier or later the correlation is only 0.0154 to 0.0480 (offsets 15,934, 15,935, 15,937 and 15,938); at offset 15,936 it is 1.0000.
4. **No other place in the stream fits.** Against every window of the first 400,000 draws, the first 30 angles fit best at offset 15,936 (r = 1.0000); the next best window has |r| = 0.707.
5. **The angles are close to uniform.** Minimum 0.14, maximum 359.97, mean 182.53, SD 108.27 (uniform on 0 to 360: 180 and 103.92). Counts in nine 40-degree bins: 66, 52, 52, 53, 36, 57, 59, 66, 59.
6. **A second copy of the panel.** The page's graphics draw panel (a) twice; one copy lies partly outside the page. Its y coordinates are also reproduced (r = -1.0000000 against the same draws, because PDF y runs downward), with a different scale (-85.036 pt per unit of `u`, against -77.320 for the visible copy).
7. **Panels (b), (c), (d) do not match.** The markers of panel (b) (500), (c) (200) and (d) (199) were searched against the first 400,000 uniform draws and the first 400,000 standard-normal draws of the same seed. The best |r| over all windows for their first 30 values is 0.73 to 0.80, like the runner-up window for panel (a) (0.707); a match gives about 1.

## Not explained

- **What the first 15,936 draws were used for.** They may be other computations in the same session, or earlier figures.
- **Panels (b), (c) and (d).** They are not reproduced by these generators (check 7). They may come from another generator, another seed or a transformation of draws that these checks did not try (for example, truncated or rounded normal draws).
- **What the 500 control points are.** The text says panel (d) shows "the number of control points N in 200 particles" with values from 4 to 23, and the PDF has 199 markers there. Panel (a) has 500 angles. The paper does not say how the 500 angles relate to the 200 particles.
- **Precision.** The values are marker positions, not printed numbers, so agreement is limited to the 0.14 degree resolution of the figure; the exact digits of the underlying values cannot be recovered from it.

## Open checks

- Ask the authors for the data behind Figure 3 (the identified angles, relative lengths, axis ratios and numbers of control points) and compare it with `360 * rand(500, 1)`.
- Check whether the reconstruction step (section 2.2, Figure 4, "Generation of control points") draws random angles for the generated particles. That would be a legitimate use of a generator, and would make Figure 3a a plot of generated input rather than of identification results.
- Read the source of the figure (the authors' MATLAB script, if available) to see whether the angles plotted are measured or generated.

## Technical notes

- MATLAB's `rand` double and NumPy's `RandomState.random_sample` come from the same Mersenne Twister with the same two-word construction, so `rng('default')` followed by `rand` equals `np.random.seed(5489)` followed by `random_sample`. `replay.py` uses `np.random.seed(5489)`, discards 15,936 draws and takes the next 500 (positions 15,937 to 16,436 counting from 1).
- GNU Octave's own `rng('default')` is a different stream, so `replay.m` loads the MATLAB-equivalent state from `mt19937_seed5489_state.txt` (624 words from `RandomState(5489).get_state()`, then `1`) when it runs in Octave.
- The screen's stream index holds the first 16,000 draws of each seed, so it could only test draws 15,937 to 16,000 of this series (64 of the 500 points). It reported 24 matching markers there, in two short blocks (positions 15,945 to 15,953 and 15,971 to 15,985, counting from 0). Why it did not flag the other 40 was not examined; the full series matches here.
- The generated replay kit in `rngdetect_replay_kit/` (below) works on the screen's own 24 flagged markers in PDF coordinates (the off-page copy of the panel, map `209.24 - 85.04 * u`). It counts a value as reproduced only to the rounding of a printed number (about 1e-8 here), so it reports 0 of 22 claimed values and 18 more within the screen's fit tolerance. Marker positions carry no printed precision, so `replay.py` uses a tolerance based on the figure's resolution instead.
- Pixel positions: the y axis is calibrated from the ten major ticks (0 to 360, step 40; 4.6561 degrees per pt) and the x axis from the six ticks (0 to 500; 0.1886 pt per control point). The x positions recover control point numbers 1 to 500 exactly.

## Status

- Found with `rngdetect` version 0.1.0 (PDF vector-figure screen, 2026-11-18). The screen flagged 24 of the 500 markers; the other 476 were found here by extracting all markers from the PDF.
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match. It does not establish how or why the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper
presents as data or results exactly from a standard random-number generator with a
well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
authors probably used that language), so you do not need to trust any detection tool: run
them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and
this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every
cell it reports as reproduced equals the published value, and any published cell that does
not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's
output. It does not show how they got there. There can be innocent explanations, such as a
placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
anonymisation. The sections above state what the paper says about the values and what is
still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | https://pmc-oa-opendata.s3.amazonaws.com/PMC10817317.1/PMC10817317.1.pdf [page 5], y 'p5-fam4' | `np.random.seed(5489)`, then `209.24339866974833 + -85.03619786823855 * np.random.random_sample(15986)` | `rng('default')`, then `209.24339866974833 + -85.03619786823855 * rand(15986, 1)` | 15971–15985 | 0 of 14 |
| F1B2 | https://pmc-oa-opendata.s3.amazonaws.com/PMC10817317.1/PMC10817317.1.pdf [page 5], y 'p5-fam4' | `np.random.seed(5489)`, then `209.23762738349004 + -85.0405512538243 * np.random.random_sample(15954)` | `rng('default')`, then `209.23762738349004 + -85.0405512538243 * rand(15954, 1)` | 15945–15953 | 0 of 8 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `Materials-2024-PMC10817317-10.3390--ma17020379-aggregate-angle-figure.csv` | the 500 plotted angles of Figure 3a, read from the PDF (control point, angle in degrees, marker position in pt) |
| `figure3_other_markers.csv` | marker positions of panels (b), (c), (d) and of the second copy of panel (a), used only by `checks.py` |
| `extract_figure.py` | optional: rebuilds the two CSV files from the paper's PDF (needs PyMuPDF) |
| `replay.py` | regenerates the angles with NumPy and compares them; writes `compare.csv` |
| `replay.m`, `mt19937_seed5489_state.txt` | the same in MATLAB or GNU Octave |
| `checks.py` | the supporting observations above |
| `compare.csv` | published, generated and difference for each control point |
| `make_overlays.py`, `overlays/` | draws the figure overlays shown above from the PDF in `sources/`, `compare.csv` and the CSV files (needs PyMuPDF and matplotlib) |
| `requirements.txt` | `numpy` |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
python make_overlays.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Funding). "This project was supported by Natural Science Research Project of Colleges and Universities of Jiangsu Province (22KJD560007). A Project Supportedby Scientific Research Fund of Yancheng Polytechni College (ygy1911)."
