"""Render the public figures, or verify mathematical examples without running a model."""
from pathlib import Path
import argparse
import os
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
PUBLIC = ('1', '4', '6', 'S1', 'S4', 'S6', 'S7', 'S8', 'B1')

def run(relative):
    path = ROOT / relative
    subprocess.run([sys.executable, '-B', '-X', 'utf8', str(path)], cwd=path.parent,
                   env=dict(os.environ, SOURCE_DATE_EPOCH='0'), check=True)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument('--check', action='store_true', help='run the finite mathematical examples')
    group.add_argument('--only', choices=PUBLIC, help='render a single public figure')
    args = parser.parse_args()
    if args.check:
        if not __debug__ or os.environ.get('PYTHONOPTIMIZE'):
            parser.error('Enable assertions before running the mathematical checks.')
        for name in ('bounds', 'couplings', 'threshold', 'zero_regret'):
            run(f'evidence/{name}.py')
        print('PASS. Finite examples and numerical checks completed.')
        return
    if not shutil.which('inkscape'):
        parser.error('Install Inkscape and put its executable on PATH.')
    names = (args.only,) if args.only else PUBLIC
    target = ROOT / 'fig'
    target.mkdir(exist_ok=True)
    for key in names:
        run(f'src/fig{key}.py')
        for suffix in ('svg', 'pdf'):
            if not (target / f'fig{key}.{suffix}').stat().st_size:
                raise RuntimeError(f'Empty file for {key}')
    print(f'Rendered {len(names)} SVG/PDF pairs in {target}.')

if __name__ == '__main__':
    main()
