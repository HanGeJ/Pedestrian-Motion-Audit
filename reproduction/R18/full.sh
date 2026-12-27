#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 NJ=${NJ:-4}
python -B scripts/fit.py
python -B qc/input_audit.py
python -B qc/bank_audit.py
python -B scripts/expanded.py data
python -B scripts/score.py
python -B scripts/report.py
python -B scripts/extra.py
python -B scripts/interaction.py
python -B scripts/k1.py
python -B mix/gates.py
python -B mix/regress.py
(cd opt; python -B check_routes.py ../data; python -B fit_opt.py ../data --jobs 2; python -B fit_routes.py ../data --jobs 2; python -B fit_deploy.py ../data --banks ../frozen --jobs 2; python -B summarize.py; python -B summarize_deploy.py)
python -B scripts/verify.py
