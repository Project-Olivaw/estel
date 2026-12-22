#!/usr/bin/env bash
# Rebuilds every CAD output from params.toml: the assembly STEP, one STEP and one STL per printed
# part, CAD_REPORT.md, and the print plates in ../print/ (make.py). Needs uv.
set -euo pipefail
cd "$(dirname "$0")"
uv run --python 3.12 --with cadquery --with fonttools --with shapely python build.py
python3 ../print/make.py
