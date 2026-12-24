#!/usr/bin/env bash
# The single gate: everything that can be checked without a robot.
#   ./scripts/verify.sh            # all
#   FAST=1 ./scripts/verify.sh     # skip the CAD rebuild and the ESP32 build
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
step() { printf '\n==> %s\n' "$*"; }

step "sim: generated files are current (codegen, fixtures, numbers.md)"
(cd "$ROOT/sim" && uv run estel codegen >/dev/null && uv run estel report --write >/dev/null)
if ! git -C "$ROOT" diff --quiet -- firmware/estel-params/src/generated.rs fixtures docs/derivations/numbers.md; then
  echo "generated files changed: commit them, they are part of the contract"
  git -C "$ROOT" diff --stat -- firmware/estel-params/src/generated.rs fixtures docs/derivations/numbers.md
  exit 1
fi

step "sim: ruff + pytest"
(cd "$ROOT/sim" && uv run ruff check src tests && uv run pytest -q)

step "firmware host crates: fmt + clippy + test"
(cd "$ROOT/firmware" && cargo fmt --all --check && cargo clippy -q --all-targets -- -D warnings && cargo test -q 2>&1 | grep -E "^test result|FAILED|panicked|error" )

step "estel-face (the shell's face): fmt + clippy + test, each kit alone, both, neither"
(cd "$ROOT/firmware/estel-face" || exit 1
  cargo fmt --check || exit 1
  for f in "" eyes voice "eyes,voice"; do
    cargo clippy -q --all-targets --features "$f" -- -D warnings || exit 1
    cargo test -q --features "$f" 2>&1 | grep -E "^test result|FAILED|panicked|error" | sed "s/^/[${f:-none}] /" || exit 1
  done)
python3 "$ROOT/scripts/check_face.py"

if [ -z "${FAST:-}" ] && [ -f "$HOME/export-esp.sh" ]; then
  step "firmware: ESP32 build + fmt + clippy (built, not flashed)"
  # shellcheck disable=SC1091
  (. "$HOME/export-esp.sh" \
    && cd "$ROOT/firmware/estel-board" && cargo fmt --check \
    && cd "$ROOT/firmware/estel-fw" && cargo fmt --check \
    && cargo build --release -q --features eyes,voice && cargo clippy --release -q --features eyes,voice -- -D warnings \
    && cargo build --release -q && cargo clippy --release -q -- -D warnings)
  SZ=$(find "$HOME/.rustup/toolchains/esp" -name xtensa-esp32-elf-size 2>/dev/null | head -1)
  [ -n "$SZ" ] && "$SZ" "$ROOT/firmware/target-xtensa/xtensa-esp32-none-elf/release/estel-fw"
  echo "(the binary above is the default build; the face build, --features eyes,voice, was built and linted first)"
else
  echo "(ESP32 build skipped)"
fi

if [ -z "${FAST:-}" ]; then
  step "cad: rebuild, interference, printer bed, torque budget"
  "$ROOT/hardware/cad/cad.sh" | tail -4
  # A STEP file carries the time it was written. Put back the ones where nothing else changed,
  # and fail if the geometry did: then the committed CAD is stale.
  # The assembly's bought parts are sub-assemblies, and the STEP writer lists their colours in a
  # different order on every run: there, compare the geometry and the set of colours instead.
  for f in $(git -C "$ROOT" diff --name-only -- hardware/cad | grep '\.step$' || true); do
    if git -C "$ROOT" diff --quiet -I'^FILE_NAME' -- "$f" ||
      git -C "$ROOT" show "HEAD:$f" | python3 "$ROOT/scripts/step_same.py" "$ROOT/$f"; then
      git -C "$ROOT" checkout -q -- "$f"
    fi
  done
  if ! git -C "$ROOT" diff --quiet -- hardware/cad; then
    echo "the CAD outputs changed: commit them"; git -C "$ROOT" diff --stat -- hardware/cad; exit 1
  fi
else
  echo "(CAD rebuild skipped)"
fi

step "print files: every part of the CAD, today's STLs, the pauses"
python3 "$ROOT/hardware/print/check.py"

step "docs: links between files resolve"
python3 "$ROOT/scripts/check_links.py"

if [ -d "$ROOT/video/node_modules" ]; then
  step "video: pnpm verify"
  (cd "$ROOT/video" && pnpm verify)
else
  echo "(video skipped: cd video && pnpm install)"
fi

step "all green"
