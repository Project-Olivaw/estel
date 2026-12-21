"""Exit 0 when the STEP file named on the command line and the one on stdin hold the same model.

The geometry (everything before the presentation section) must match line for line, except the
FILE_NAME timestamp. The colours must match as a set: the STEP writer orders the styled items of
sub-assemblies differently from run to run, so their entity numbers move.
"""

import re
import sys

MARK = "MECHANICAL_DESIGN_GEOMETRIC_PRESENTATION_REPRESENTATION"


def split(text):
    lines = [ln for ln in text.splitlines() if not ln.startswith("FILE_NAME(")]
    cut = next((i for i, ln in enumerate(lines) if MARK in ln), len(lines))
    styles = "\n".join(lines[cut:])
    colours = sorted(re.findall(r"COLOUR_RGB\('',([^)]*)\)", styles))
    return lines[:cut], colours, styles.count("STYLED_ITEM"), len(lines)


def main():
    new = open(sys.argv[1], encoding="utf-8", errors="replace").read()
    old = sys.stdin.read()
    return 0 if split(new) == split(old) else 1


if __name__ == "__main__":
    sys.exit(main())
