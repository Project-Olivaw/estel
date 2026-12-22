#!/usr/bin/env bash
# The Lantern shell's colour pictures (Blender, Cycles): the README and manual hero, the face, the sheet.
#   ./run.sh        about 10 minutes on an M3; the renders are most of it
# Scratch output (meshes, Blender jobs, panels) goes to OUT (default: a temporary folder). Reads the
# production CAD (hardware/cad); writes only pictures (docs/manual/img/hero-shell-color.png, docs/design/img/d-*.png).
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO="$(cd "${HERE}/../../../.." && pwd)"
OUT="${OUT:-$(mktemp -d)}"
BLENDER="${BLENDER:-/Applications/Blender.app/Contents/MacOS/Blender}"
uv run --python 3.12 --with cadquery --with fonttools --with shapely python "${HERE}/meshes.py" "${OUT}/mesh"
python3 - "${REPO}/hardware/cad/CAD_REPORT.md" "${OUT}/numbers.json" <<'PY'
import json, re, sys
t = open(sys.argv[1]).read().split("## The shell", 1)[1]
body = re.search(r"Body \(everything that tilts\) \| \d+ g \| (\d+) g", t).group(1)
com = re.search(r"Centre of mass above the axle, l \| [\d.]+ mm \| ([\d.]+) mm", t).group(1)
tq = re.search(r"Torque per motor at [\d.]+ m/s2 \| \| [\d.]+ of [\d.]+ N m \((\d+) %\)", t).group(1)
n = re.search(r"(\d+) printed pieces, (\d+) g", t)
line = (f"Body {body} g (budget 1320)   CoM {com} mm (budget 42)   torque at 5 m/s2 {tq} %   "
        f"{n.group(1)} printed pieces, {n.group(2)} g   rest 56.8 / 53.7 deg")
json.dump(dict(line=line), open(sys.argv[2], "w"))
PY
python3 "${HERE}/pictures.py" jobs "${OUT}" "${REPO}"
for job in "${OUT}"/job_*.json; do
  echo ">> render $(basename "${job}")"
  "${BLENDER}" -b --factory-startup -P "${HERE}/../shell-v2/render_blender.py" -- "${job}" > "${OUT}/$(basename "${job}" .json).log" 2>&1
done
uv run --python 3.12 --with pillow python "${HERE}/pictures.py" sheet "${OUT}" "${REPO}"
echo ">> pictures written; scratch in ${OUT}"
