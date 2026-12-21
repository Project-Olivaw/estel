#!/usr/bin/env bash
# Builds the concepts, simulates them and draws the pictures. Writes the STEP files, meshes and
# reports to a scratch folder (OUT, default: a temporary folder) and the pictures to ../img.
#   ./run.sh            all three, then the contact sheet
#   ./run.sh a          one concept
set -euo pipefail
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OUT="${OUT:-$(mktemp -d)}"
IMG="${HERE}/../img"
TOOLS="${HERE}/../../manual/tools"
CAD=(uv run --python 3.12 --with cadquery --with shapely python)
PY=(uv run --python 3.12 --with cadquery-ocp --with pyvista --with pillow --with numpy python)
mkdir -p "${IMG}"
for c in ${1:-base a b c}; do
  echo ">> ${c}"
  "${CAD[@]}" "${HERE}/make_concept.py" "${c}" "${OUT}/${c}" > "${OUT}/${c}.log"
  [[ "${c}" == "base" ]] && continue
  rm -rf "${OUT}/${c}/mesh"
  "${PY[@]}" "${TOOLS}/step2mesh.py" "${OUT}/${c}/assembly.step" "${OUT}/${c}/mesh" > /dev/null
  "${PY[@]}" "${HERE}/render.py" views "${c}" "${OUT}/${c}/mesh" "${IMG}"
done
(cd "${HERE}/../../../sim" && uv run python "${HERE}/sim_check.py" "${OUT}")
if [[ -z "${1:-}" ]]; then
  "${PY[@]}" "${HERE}/render.py" sheet "${IMG}" "${OUT}/a/mesh" "${OUT}/b/mesh" "${OUT}/c/mesh"
fi
echo ">> reports in ${OUT}"
