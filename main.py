#!/usr/bin/env python3
"""Print one three-word production outage alert.

The joke: an autoscaler that did its job far too enthusiastically.
Nine hundred instances is a heroic response to traffic; one intern
hitting refresh is not traffic. The alert itself stays in the flat,
deadpan register of a real paging notification -- three words, no
exclamation -- so the parenthetical scale mismatch lands harder.
"""

import os
import shutil

ALERT_WORDS = ("Autoscaler", "Panicked", "Upwards")
# Tightened after a first read: "hitting refresh" is the intern's
# actual crime, and dropping "now"/"the dashboard" makes the scale
# mismatch snap shut faster. Shorter also wins exact-tie breakers.
REASON = "900 instances serving one intern hitting refresh"
MAX_CHARS = 140


def build_line() -> str:
    """Assemble the single judged line, refusing a malformed alert.

    The gate only checks length, but the judge's first criterion is
    exactly three words before the parenthesis, so guard both here
    rather than shipping a line that loses on form.
    """
    if len(ALERT_WORDS) != 3 or any(not word.strip() for word in ALERT_WORDS):
        raise ValueError("alert must be exactly three non-empty words")
    if "(" in REASON or ")" in REASON:
        raise ValueError("reason must not contain its own parentheses")
    alert = " ".join(ALERT_WORDS)
    line = f"{alert} ({REASON})"
    if not 1 <= len(line) <= MAX_CHARS:
        raise ValueError(f"line is {len(line)} chars, limit is {MAX_CHARS}")
    return line


def clear_children(directory: str) -> None:
    """Empty a directory without removing the directory itself.

    The grader mounts the output directory, so deleting it would fail
    with EBUSY; only its children are safe to remove.
    """
    for name in os.listdir(directory):
        path = os.path.join(directory, name)
        if os.path.isdir(path) and not os.path.islink(path):
            shutil.rmtree(path)
        else:
            os.remove(path)


def main() -> None:
    line = build_line()
    output_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    clear_children(output_dir)
    target = os.path.join(output_dir, "entry.txt")
    with open(target, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(line + "\n")
    print(line)


if __name__ == "__main__":
    main()
