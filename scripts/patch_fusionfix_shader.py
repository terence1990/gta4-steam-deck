#!/usr/bin/env python3
"""
Silence the X3571 shader-compile popup in FusionFix under Wine/Proton.

FusionFix compiles its own HLSL at startup. One line,

    return pow(fFarDivNear, logDepth) * fNearPlane;

makes the shader compiler warn "pow(f, e) will not work for negative f".
On Windows nobody sees that warning. Under Proton it becomes a message box
("...\\resource(77,12): warning X3571...") that blocks the game until you
press OK, which is hard on a Steam Deck.

fFarDivNear is a far/near plane ratio and is always positive, so wrapping it
in abs() does not change the result; it only makes the warning go away.

The replacement text is exactly the same length as the original (spaces are
removed and the tail is padded), so no offsets in the .asi change.

Usage:
    python3 patch_fusionfix_shader.py GTAIV.EFLC.FusionFix.asi [patched.asi]

With one argument the file is patched in place and a copy of the original is
kept next to it as <name>.original. Tested against FusionFix 5.1.2.0.
"""
import re
import shutil
import sys

OLD = re.compile(rb"([ \t]*)return pow\(fFarDivNear, logDepth\) \* fNearPlane;")
NEW_CORE = b"return pow(abs(fFarDivNear),logDepth)*fNearPlane;"
DONE = b"return pow(abs(fFarDivNear),logDepth)*fNearPlane;"


def main():
    if len(sys.argv) not in (2, 3):
        sys.exit(__doc__)
    src = sys.argv[1]
    dst = sys.argv[2] if len(sys.argv) == 3 else src
    data = bytearray(open(src, "rb").read())

    if data.count(DONE) == 1 and not OLD.search(data):
        print("Already patched, nothing to do.")
        return

    matches = list(OLD.finditer(data))
    if len(matches) != 1:
        sys.exit(
            f"Expected exactly 1 matching shader line, found {len(matches)}. "
            "This FusionFix build is different from the one this script was written for "
            "(5.1.2.0); not touching the file."
        )
    m = matches[0]
    original = m.group(0)
    replacement = NEW_CORE + b" " * (len(original) - len(NEW_CORE))
    assert len(replacement) == len(original)
    data[m.start():m.end()] = replacement

    if dst == src:
        shutil.copyfile(src, src + ".original")
        print(f"Saved original as {src}.original")
    open(dst, "wb").write(data)
    print(f"Patched {dst} ({len(original)} bytes replaced in place).")


if __name__ == "__main__":
    main()
