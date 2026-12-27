#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
python -B qc/input_audit.py
python -B qc/bank_audit.py
python -B scripts/report.py --groups
python -B scripts/extra.py --groups
python -B scripts/interaction.py --groups
python -B scripts/k1.py --groups
python -B mix/gates.py --groups
python -B mix/regress.py --groups
(cd opt; python -B summarize.py; python -B summarize_deploy.py)
python -B scripts/verify.py
