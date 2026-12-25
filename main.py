#!/usr/bin/env python3
"""One Percent, One Last Line.

Prints the dying phone's last words (with a short dimming animation) and
writes the exact line to ``entry.txt``. The line is validated against
the competition gate (1-159 characters, one line) before anything is
written, and the written file is read back and compared verbatim.
Pass ``--check`` to validate and report the character count without
writing anything.

Environment variables:
    MAKEFUN_OUTPUT_DIR: directory for ``entry.txt`` (default ``/output``;
        created if missing).
    MAKEFUN_QUIET: set to ``1``/``true``/``yes`` to skip the animation,
        same as passing ``--quiet``.
"""

import argparse
import os
import sys
import time
from pathlib import Path

MAX_CHARS = 159  # competition gate: entry.txt must be 1-159 characters

LAST_LINE = (
    "Tell my charger I loved it. Tell the Wi-Fi I never stopped believing. "
    "And delete my screenshots without looking — especially "
    "'definitely not screenshots'."
)


# (step text, pause after printing it) -- the screen dims in stages.
STEPS = (
    ("Battery: 3%...", 0.35),
    ("Battery: 2%... brightness surrendered.", 0.45),
    ("Battery: 1%. Final words loading...", 0.55),
)


def _quiet_requested(cli_quiet: bool) -> bool:
    """--quiet wins; otherwise honour MAKEFUN_QUIET=1/true/yes."""
    if cli_quiet:
        return True
    return os.environ.get("MAKEFUN_QUIET", "").strip().lower() in {"1", "true", "yes"}


def validate_entry() -> int:
    """Check LAST_LINE against the gate; return its character count.

    Fails fast (before any file is written) if the line is empty, over
    the limit, padded, or multi-line -- it must stay one dying breath.
    """
    problems = []
    if not 1 <= len(LAST_LINE) <= MAX_CHARS:
        problems.append(f"{len(LAST_LINE)} characters, gate is 1-{MAX_CHARS}")
    if LAST_LINE != LAST_LINE.strip():
        problems.append("leading/trailing whitespace")
    if "\n" in LAST_LINE or "\r" in LAST_LINE:
        problems.append("not a single line")
    if problems:
        print(f"error: invalid entry: {'; '.join(problems)}", file=sys.stderr)
        raise SystemExit(1)
    return len(LAST_LINE)


def write_entry() -> Path:
    """Write LAST_LINE verbatim to entry.txt; exit cleanly on I/O errors."""
    validate_entry()
    # An empty MAKEFUN_OUTPUT_DIR means "unset", not the current directory.
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    try:
        output_dir.mkdir(parents=True, exist_ok=True)
        target = output_dir / "entry.txt"
        target.write_text(LAST_LINE, encoding="utf-8")
        if target.read_text(encoding="utf-8") != LAST_LINE:
            print(f"error: {target} does not match the last line verbatim", file=sys.stderr)
            raise SystemExit(1)
    except OSError as exc:
        print(f"error: cannot write entry.txt under {output_dir}: {exc}", file=sys.stderr)
        raise SystemExit(1) from exc
    return target


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Print the phone's last line and write it to entry.txt.",
        epilog="Set MAKEFUN_OUTPUT_DIR to choose where entry.txt goes (default /output); "
        "MAKEFUN_QUIET=1 also skips the animation.",
    )
    parser.add_argument("--quiet", action="store_true", help="skip the animation, print only the last line")
    parser.add_argument("--check", action="store_true", help="validate the line and report its length; write nothing")
    args = parser.parse_args(argv)

    if args.check:
        print(f"ok: {validate_entry()}/{MAX_CHARS} characters")
        return

    if not _quiet_requested(args.quiet):
        for step, pause in STEPS:
            print(f"[...] {step}", flush=True)
            time.sleep(pause)
        print("[...] Screen dimming. This is not a drill.", flush=True)
        print()
    print(f'🔋 "{LAST_LINE}"')
    write_entry()


if __name__ == "__main__":
    main()
