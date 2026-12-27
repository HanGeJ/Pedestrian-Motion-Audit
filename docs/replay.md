# Reproduction notes

## Public checks

Run the commands in the [main guide](../README.md) from the repository root. The public checker verifies derived tables without access to individual records. The root file `tables.sha256` covers all distributed CSV files. The separate manifest in `artwork/records/` describes the full figure archive, including inputs that are withheld from the public copy. Run `verify_records.py` at the root to check this release. Preserve the original line endings. The source and analysis plans in the R18 and R20 folders document the experiments, including exploratory comparisons.

## Additional inputs

[Replay_Map.csv](../Replay_Map.csv) lists file paths, sizes and checksums for the original replay assets. It is an inventory. The files themselves are distributed separately where permitted.

| Archive | Purpose |
| --- | --- |
| Source_Data_and_Code.zip | Full verification scripts, group sums, example walks, source code, plotting inputs and module guides |
| Frozen_Weights.zip | Fitted states under both module paths |
| Replay_Scores.zip | Endpoint banks, reference scores and grouping descriptors |
| R20_Full_Scores.zip | 72 per-window score files for model selection and test evaluation |
| Figure6_Validation.zip | Compact extract for checking the 576 validation means |
| Processed_Inputs.zip | Separate measurement inputs for authorised inference, subject to provider terms |

The compact extract duplicates selected fields from the other archives. The file map has 355 entries for the weights and score archives and another 18 for measurement inputs. The same underlying files may occur under more than one module path.

## Verification with authorised access

Use a separate working directory outside this repository. Extract the full source archive into its own subdirectory and leave the four weight and score archives compressed in the parent directory. In the **extracted full archive**, use Python 3.12 with NumPy and run

```shell
python -B verify_records.py --archives ..
```

The verifier in that archive checks the splits, the 576 means and 3,036 held-out group records without running any model. The public checker of the same name operates only on released tables. The processed measurement archive is optional for this verification.

## Replaying analyses

Full replay requires the corresponding authorised inputs in the paths listed in the map. The original analytical drivers write files and may overwrite tables. Use disposable copies of the complete source archive. Follow its R18 and R20 guides, including their environment requirements. The computational drivers were designed for Linux. They are separate from the portable checks in the repository root.

- R18 uses seeds 42, 43 and 44. Its historical squared-velocity control differs from the two-span DIME score in R20. The R18 scripts, mixture and optimisation controls depend on the original measurements or grouped records.
- R20 recomputes validation and test summaries with `src/analysis.py` using the extracted score and grouping arrays. The script `src/verify.py` checks the resulting tables including the grouped sums. Recomputing per-window predictions using `exact/score_exact.py` also requires fitted states and processed inputs.
- Fig. 2 and its records check require the example drawing and group totals. Figs. 3 and 5 and Supplementary Figs. 2, 3 and 5 require individual or session summaries, paired coordinates or example walks. Use the drawing instructions in the full archive if these inputs are available.
