#!/usr/bin/env python3
"""The face (features `eyes` and `voice`) must never delay the control loop. What can be checked
without a board, from the source:

1. The control task and the core know nothing of the face: no line in them names it.
2. Every face task is spawned from `face/`, whose only spawner is the second core's executor, and
   `main.rs` touches the face only through `face::start`.
3. The eyes' I2C controller is not the IMU's.
4. No face code awaits the robot or holds the core's mutex across an await: the face task's only
   use of the core is one `with_core` call that copies a snapshot.

The timing itself is measured on the bench (`face` on the console prints each kit's longest
wake-up). See docs/08-voice-and-eyes.md.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FW = ROOT / "firmware" / "estel-fw" / "src"
BOARD = ROOT / "firmware" / "estel-board" / "src"
CORE = ROOT / "firmware" / "estel-core" / "src"
WORDS = re.compile(r"\b(face|eyes|voice|estel_face|eyes_esp|voice_core)\b", re.IGNORECASE)


def fail(msg: str) -> None:
    print(f"check_face: {msg}")
    sys.exit(1)


def code_lines(path: Path) -> list[str]:
    """Lines without comments (good enough for this code base: no `//` inside strings here)."""
    return [line.split("//", 1)[0] for line in path.read_text().splitlines()]


def main() -> None:
    # 1. The control loop and the core.
    for path in [FW / "tasks" / "control.rs", *sorted(CORE.rglob("*.rs"))]:
        for n, line in enumerate(code_lines(path), 1):
            if WORDS.search(line):
                fail(f"{path.relative_to(ROOT)}:{n} names the face: {line.strip()}")

    # 2. Where the face tasks are spawned.
    face_dir = FW / "face"
    for path in sorted(FW.rglob("*.rs")):
        if face_dir in path.parents:
            continue
        text = "\n".join(code_lines(path))
        for m in re.finditer(r"\bface::(\w+)", text):
            allowed = {"main.rs": {"start"}, "console.rs": {"command"}}.get(path.name, set())
            if m.group(1) not in allowed:
                fail(f"{path.relative_to(ROOT)} uses face::{m.group(1)}")
    spawns = [p for p in sorted(face_dir.rglob("*.rs")) if "spawner.spawn" in p.read_text()]
    if spawns:
        fail(f"spawn face tasks through crate::spawn from face/mod.rs's executor: {spawns}")
    mod_rs = (face_dir / "mod.rs").read_text()
    if "start_second_core" not in mod_rs or "executor.run" not in mod_rs:
        fail("face/mod.rs must run the face's executor on the second core")

    # 3. The buses.
    if "I2C0" not in (BOARD / "i2c.rs").read_text():
        fail("the IMU is expected on I2C0")
    face_rs = (BOARD / "face.rs").read_text()
    if "I2C1" not in face_rs or "I2C0" in face_rs:
        fail("the eyes must be on I2C1, alone")

    # 4. The face task's use of the core.
    decide = mod_rs[mod_rs.index("async fn decide") :]
    if decide.count("with_core") != 1 or ".await" in decide.split("with_core", 1)[1].split(";", 1)[0]:
        fail("the face task reads the core once per period, without awaiting inside the lock")

    print("check_face: control loop untouched, face on the second core, eyes on their own bus")


if __name__ == "__main__":
    main()
