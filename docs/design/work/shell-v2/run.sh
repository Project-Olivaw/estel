#!/usr/bin/env bash
# Stage C shells: build and check the three concepts on the real frame, simulate them, render them.
#   ./run.sh              everything (about 15 minutes on an M3: the renders are most of it)
#   ./run.sh build        CAD, checks and the simulator only
# Scratch output (STL meshes, mass.toml, reports, Blender jobs, panels) goes to OUT (default: a temporary
# folder); the pictures go to ../../img/v2-*.png. Nothing in hardware/ is written.
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$(cd "${HERE}/../../../.." && pwd)"
OUT="${OUT:-$(mktemp -d)}"
IMG="${HERE}/../../img"
BLENDER="${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}"
CAD=(uv run --python 3.12 --with cadquery --with fonttools --with shapely python)
mkdir -p "${OUT}/base"
cp "${REPO}/hardware/cad/mass.toml" "${OUT}/base/mass.toml"      # the bare frame (fitted = false), for the old-gains run
for c in a b c; do
  echo ">> concept ${c}"
  "${CAD[@]}" "${HERE}/assemble.py" "concept_${c}" "${OUT}/${c}" | tail -3
done
(cd "${REPO}/sim" && uv run python "${HERE}/../sim_check.py" "${OUT}" > "${OUT}/sim.log")
(cd "${REPO}/sim" && uv run python "${HERE}/sim_trade.py" "${OUT}" 4.5 > "${OUT}/trade.log")
[[ "${1:-}" == "build" ]] && { echo ">> reports in ${OUT}"; exit 0; }
uv run --python 3.12 --with pillow python "${HERE}/pictures.py" jobs "${OUT}" "${IMG}"
for job in "${OUT}"/job_*.json; do
  echo ">> render $(basename "${job}")"
  "${BLENDER}" -b --factory-startup -P "${HERE}/render_blender.py" -- "${job}" > "${OUT}/$(basename "${job}" .json).log" 2>&1
done
uv run --python 3.12 --with pillow python "${HERE}/pictures.py" sheets "${OUT}" "${IMG}"
echo ">> pictures in ${IMG}, reports in ${OUT}"
