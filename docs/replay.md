# Reproduction notes

## Public checks

Run the commands in the [main guide](../README.md) from the repository root. The public checker verifies derived tables without access to individual records. The root file `tables.sha256` covers all distributed CSV files. The separate manifest in `artwork/records/` describes the full figure archive, including inputs that are withheld from the public copy. Run `verify_records.py` at the root to check this release. Preserve the original line endings. The [R18 summary](../reproduction/R18/PLAN.md), [addendum](../reproduction/R18/ADDENDUM.md) and [R20 summary](../reproduction/R20/PLAN_EXCERPT.md) describe the order of the analyses and link to the earlier records.

## Additional inputs

[Replay_Map.csv](../Replay_Map.csv) lists file paths, sizes and checksums for the original replay assets. It is an inventory. The files themselves are distributed separately where permitted.

| Archive | Purpose |
| --- | --- |
| Source_Data_and_Code.zip | Full verification scripts, group sums, selected examples, local ETH preparation, source code, plotting inputs and module guides |
| Frozen_Weights.zip | Fitted states under both module paths |
| Replay_Scores.zip | Endpoint banks, reference scores and grouping descriptors |
| R20_Full_Scores.zip | 72 per-window score files for model selection and test evaluation |
| Figure6_Validation.zip | Compact extract for checking the 576 validation means |
| Processed_Inputs.zip | Separate measurement inputs for authorised inference, subject to provider terms |

The compact extract duplicates selected fields from the other archives. The file map has 355 entries for the weights and score archives and another 18 for measurement inputs. The same underlying files may occur under more than one module path.

## Review archive, revision 2

Keep the review files in a separate directory. After extracting the outer ZIP, leave the six inner archives compressed. In the directory containing `verify_review.py` run the standard check with Python 3.10 or later. The extended check also requires NumPy and SciPy.

```shell
python -B verify_review.py
python -B verify_review.py --full
```

The extended check reconstructs 576 validation means and 3,036 held-out group rows from stored scores. Both checks run without model inference, the ETH example or `Processed_Inputs.zip`. The public repository uses `verify_records.py` for aggregate checks. Neither the outer checker nor the review inputs are included here.

The review archive contains individual examples, group records and window-level scores. Combining the candidate endpoints and error records in `Replay_Scores.zip` can reveal the measured endpoints of 21,573 windows. See [Data sources and conditions of use](../DATA_SOURCES.md).

### Drawing from the review archive

The following commands apply only to the review archive. With Inkscape on the system path and Liberation Sans installed, these commands redraw 13 illustrations.

```shell
python -m zipfile -e Source_Data_and_Code.zip source
cd source
python -B artwork/rebuild.py
```

Fig. 5 and Supplementary Fig. 5 also require the annotation archive from [BIWI Walking Pedestrians](https://vision.ee.ethz.ch/datsets.html). Keep it outside this repository. From the extracted `source` directory, replace the example path with the local TGZ or `seq_eth/obsmat.txt` path.

```shell
python -B prepare_eth.py --input "/path/to/ewap_dataset_light.tgz"
python -B artwork/rebuild.py --require-all
```

This regenerates the plotting table locally and renders all 15 illustrations. The D24 example uses eleven stored interior offsets from the chord. The Table 1 checks run from `artwork/evidence/endpoint_policy.py` in the extracted source. The root review guide describes the archive layout.

## Replaying analyses

Full replay requires the corresponding authorised inputs in the paths listed in the map. The original analytical drivers write files and may overwrite tables. Use disposable copies of the complete source archive. Follow its R18 and R20 guides, including their environment requirements. The computational drivers were designed for Linux. They are separate from the portable checks in the repository root.

- R18 uses seeds 42, 43 and 44. Its historical squared-velocity control differs from the two-span DIME score in R20. The R18 scripts, mixture and optimisation controls depend on the original measurements or grouped records.
- R20 recomputes validation and test summaries with `src/analysis.py` using the extracted score and grouping arrays. The script `src/verify.py` checks the resulting tables including the grouped sums. Recomputing per-window predictions using `exact/score_exact.py` also requires fitted states and processed inputs.
- The Fig. 2 records check uses the Spanish example and group totals. Fig. 3 and Supplementary Figs. 2 and 3 use additional records from the review archive. Fig. 5 and Supplementary Fig. 5 share the locally generated walk table described above.
