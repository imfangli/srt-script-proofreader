#!/usr/bin/env python3
"""Validate that a corrected SRT preserves the source cue structure and timing."""

from __future__ import annotations

import argparse
import codecs
import re
import sys
import unicodedata
from dataclasses import dataclass
from pathlib import Path

TIMESTAMP_RE = re.compile(
    r"^(?P<start>\d{2}:\d{2}:\d{2},\d{3})\s+-->\s+"
    r"(?P<end>\d{2}:\d{2}:\d{2},\d{3})(?P<settings>.*)$"
)
ASCII_CLOSING_QUOTES = frozenset("\"'")


@dataclass(frozen=True)
class Cue:
    index: str
    timestamp: str
    text: str


def read_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError as exc:
        raise ValueError(f"{path}: not valid UTF-8: {exc}") from exc


def has_utf8_bom(path: Path) -> bool:
    with path.open("rb") as file:
        return file.read(len(codecs.BOM_UTF8)) == codecs.BOM_UTF8


def ends_with_forbidden_punctuation(text: str) -> bool:
    """Return whether a cue ends with punctuation, ignoring retained closing marks."""
    position = len(text.rstrip()) - 1
    while position >= 0:
        character = text[position]
        category = unicodedata.category(character)
        if character in ASCII_CLOSING_QUOTES or category in {"Pe", "Pf"}:
            position -= 1
            continue
        return category.startswith("P")
    return False


def parse_srt(path: Path) -> list[Cue]:
    raw = read_text(path).replace("\r\n", "\n").replace("\r", "\n").strip()
    if not raw:
        raise ValueError(f"{path}: file is empty")

    blocks = re.split(r"\n[ \t]*\n+", raw)
    cues: list[Cue] = []
    for position, block in enumerate(blocks, start=1):
        lines = block.split("\n")
        if len(lines) < 3:
            raise ValueError(
                f"{path}: cue block {position} must contain index, timestamp, and text"
            )

        index = lines[0].strip()
        timestamp = lines[1]
        text = "\n".join(lines[2:]).strip()
        if not index.isdigit():
            raise ValueError(
                f"{path}: cue block {position} has invalid index {index!r}"
            )
        if not TIMESTAMP_RE.fullmatch(timestamp.strip()):
            raise ValueError(
                f"{path}: cue {index} has invalid timestamp line {timestamp!r}"
            )
        if not text:
            raise ValueError(f"{path}: cue {index} has empty subtitle text")
        cues.append(Cue(index=index, timestamp=timestamp, text=text))

    return cues


def validate(source: list[Cue], corrected: list[Cue]) -> list[str]:
    errors: list[str] = []
    if len(source) != len(corrected):
        errors.append(
            f"cue count changed: source={len(source)}, corrected={len(corrected)}"
        )

    for position, (before, after) in enumerate(zip(source, corrected), start=1):
        if before.index != after.index:
            errors.append(
                f"cue {position}: index changed from {before.index!r} to {after.index!r}"
            )
        if before.timestamp != after.timestamp:
            errors.append(
                f"cue {before.index}: timestamp changed from "
                f"{before.timestamp!r} to {after.timestamp!r}"
            )
    for after in corrected:
        if ends_with_forbidden_punctuation(after.text):
            errors.append(
                f"cue {after.index}: subtitle text ends with forbidden punctuation"
            )
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Verify that corrected SRT indices and timestamps match the source."
    )
    parser.add_argument("source", type=Path, help="Original ASR-generated SRT")
    parser.add_argument("corrected", type=Path, help="Corrected SRT to validate")
    args = parser.parse_args()

    try:
        source = parse_srt(args.source)
        corrected = parse_srt(args.corrected)
    except (OSError, ValueError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2

    errors = validate(source, corrected)
    if has_utf8_bom(args.source) and not has_utf8_bom(args.corrected):
        errors.append("corrected file does not preserve the source UTF-8 BOM")
    if errors:
        print("SRT preservation validation failed:", file=sys.stderr)
        for error in errors:
            print(f"- {error}", file=sys.stderr)
        return 1

    print(
        f"OK: {len(source)} cues preserved with identical indices and timestamps; "
        "terminal punctuation check passed."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
