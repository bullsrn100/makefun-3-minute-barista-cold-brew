#!/usr/bin/env python3
"""Write one cold brew concentrate recipe to the output directory.

Entry for make.fun's "The 3-Minute Barista Cold Brew Concentrate
Formula" bounty: a single short recipe, at most 180 characters,
giving exact grams, a grind cue, a steep time, a dilution ratio
and one pro secret that keeps bitterness out of the cup.
"""

import os
import tempfile
from pathlib import Path

RECIPE = (
    "100g coarse (breadcrumb-size) coffee + 800g cold water (1:8) "
    "in jar. Stir 10 sec, lid on, steep 16h at room temp. Strain; "
    "never squeeze grounds (bitterness). Dilute 1:2 over ice."
)

# Every part the judge brief asks for, checked before writing.
REQUIRED = ("100g", "800g", "1:8", "coarse", "16h", "1:2", "squeeze")


def output_dir() -> Path:
    """Return the directory the grader reads the entry from."""
    configured = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if configured:
        return Path(configured)
    return Path("/output")


def check_recipe(text: str) -> None:
    """Fail loudly if the recipe would miss the gate or the brief."""
    if not 1 <= len(text) <= 180:
        raise ValueError(f"recipe is {len(text)} chars, gate is 1-180")
    if not text.strip():
        raise ValueError("recipe is only white space")
    missing = [token for token in REQUIRED if token not in text]
    if missing:
        raise ValueError(f"recipe is missing: {', '.join(missing)}")


def main() -> None:
    check_recipe(RECIPE)
    target_dir = output_dir()
    target_dir.mkdir(parents=True, exist_ok=True)
    payload = RECIPE.encode("utf-8")
    # Stage beside the target, then replace, so a reader never sees
    # a half-written entry; chmod because mkstemp creates mode 0600
    # and the grader may run as another user.
    handle, staging = tempfile.mkstemp(dir=target_dir, suffix=".tmp")
    try:
        with os.fdopen(handle, "wb") as staged:
            staged.write(payload)
        os.chmod(staging, 0o644)
        os.replace(staging, target_dir / "entry.txt")
    except BaseException:
        if os.path.exists(staging):
            os.unlink(staging)
        raise
    written = (target_dir / "entry.txt").read_bytes()
    if written != payload:
        raise RuntimeError("entry.txt does not match the recipe bytes")


if __name__ == "__main__":
    main()
