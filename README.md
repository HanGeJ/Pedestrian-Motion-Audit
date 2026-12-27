# Redefining success in pedestrian trajectory prediction

**Does a forecast that places a pedestrian closer to the recorded path also predict speed more accurately?** This repository accompanies the study of position and motion under shared endpoints. It contains analysis code, mathematical examples, figure scripts and aggregate results.

## Check the main comparisons

From this directory, run the following commands with Python 3.10 or later. The first two commands need only the Python standard library. No GPU, model weights or external data are required.

```shell
python -B verify_records.py
python -B validation_margins.py
```

The first command checks table digests and the count of 103,813 windows across ten known-destination settings. It compares the two Spanish group forecasts in Fig. 3d and recovers the 16 pairs of validation choices in Fig. 6 from 576 stored means. It checks the arithmetic of 160 test contrasts and 48 simultaneous intervals using archived standard errors and critical values. The last line begins with `PASS`. The second command prints the 32 validation rankings and margins for Supplementary Table 10. On Windows, `py` can replace `python` if the Python launcher is installed.

### Reading the signs

For Spanish group walks, minimum jerk minus D24 gives **−2.51 cm** in average displacement error (ADE) and **+16.40 cm/s** in speed error. In Fig. 6 the subtraction follows a different convention. Each row compares the method selected by ADE with the method selected by drift-invariant motion error (DIME) under the same validation policy.

| Validation policy | ADE choice | DIME choice | Speed error of ADE choice | Speed error of DIME choice | Difference |
| --- | --- | --- | ---: | ---: | ---: |
| Search | D24 | Variable-speed arc | 18.49 | 26.37 | −7.88 |
| Fixed | Minimum jerk | J24 | 34.89 | 19.13 | +15.76 |

Errors and differences are in cm/s. Both methods change between rows. D24 has the lowest absolute speed error of the four choices. The simultaneous intervals refer to comparisons within each policy. They do not test the difference between policies.

![How the two validation policies select different forecasting methods](docs/figure6.svg)

## Find the code

| Task | Entry point |
| --- | --- |
| Finite examples and numerical zero-regret test | [Analytical examples](artwork/evidence/) and [zero_regret.py](artwork/evidence/zero_regret.py) |
| R18 endpoint selection, completion and motion scoring | [Training](reproduction/R18/scripts/fit.py), [completion rules](reproduction/R18/scripts/expanded.py), [scoring](reproduction/R18/scripts/score.py) and [results](reproduction/R18/results/) |
| R20 DIME and validation policies | [Velocity discrepancy](reproduction/R20/exact/r19metric.py), [scoring](reproduction/R20/exact/score_exact.py), [selection and inference](reproduction/R20/src/analysis.py) |
| 288 validation rows, two scores per row | [Validation table](reproduction/R20/tables/validation.csv) and [chosen methods](reproduction/R20/tables/decisions.csv) |
| Test comparisons including 32 zero endpoint differences | [Outcomes](reproduction/R20/tables/results.csv) |
| Plotting and archived inputs | [Figure programs](artwork/src/) and [input map](Replay_Map.csv) |

In R20, `common18` denotes Search and `index18` denotes Fixed. Both use the history-based classifier to select the held-out endpoint. The 18 methods receive the same 20 proposals for each observation and fit. In the results, view 0 denotes withheld timestamps, view 1 averages the two camera directions, and views 2 and 3 give the directions separately. The two-camera test uses 528 paired windows from nine track identities and is separate from the known-destination comparison.

## Run the analytical examples and redraw figures

The analysis examples were checked on Python 3.12 with NumPy and SciPy. Use a fresh environment for the following commands.

```shell
python -m pip install -r requirements.txt
python -B artwork/rebuild.py --check
```

The numerical test can return an inconclusive result near a boundary. The proofs in the paper cover the exact boundary cases.

For rendering, install Inkscape on the system path and the Liberation Sans fonts. The following commands draw Fig. 6 alone or all nine figures supported by the public tables, respectively.

```shell
python -B artwork/rebuild.py --only 6
python -B artwork/rebuild.py
```

Output goes to `artwork/fig/`. The public set comprises Figs. 1, 4 and 6, Supplementary Figs. 1, 4, 6, 7 and 8, and Supplementary Box 1. Scripts for the remaining panels use example paths or group records supplied separately where permitted.

## Reproduction scope and access

The public checks start from aggregate tables. Reconstructing validation means from individual windows, refitting models, reproducing grouped uncertainty estimates and running inference require additional inputs. [Reproduction notes](docs/replay.md) identify the archives and the relevant scripts. The benchmark and forecast-horizon controls are represented by archived summaries. The training code here covers the R18 and shared-endpoint R20 analyses.

See [Data sources and conditions of use](DATA_SOURCES.md) for attribution, processing and provider terms. The repository excludes the original recordings, individual walk tables, model states and per-window score arrays. The R18 and R20 protocol summaries link to the earlier records.

The separate review archive includes a root checker (`verify_review.py`). Rebuilding Fig. 5 and Supplementary Fig. 5 there requires a local copy of the BIWI annotations from ETH Zurich. The public checks and the nine illustrations above require no ETH download. See [Reproduction notes](docs/replay.md) for the two workflows.
