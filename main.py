#!/usr/bin/env python3
"""SOL Tomorrow: The Sharpest Call Wins - make.fun entry.

A short Solana price call for tomorrow (5 December 2026): a specific
SOL/USD range, the market thesis behind it, and the invalidation
level that would prove it wrong.

The gate wants /output/entry.txt to hold UTF-8 text of 1 to 300
characters, not only whitespace, in one or two sentences. The call
is fixed, so every run writes byte-identical output: no randomness,
no clock, no network, pure Python 3.13 standard library.

Data behind the call (CoinGecko, checked 2026-12-04 ~18:10 WIB):
SOL $66.75, up 3.8% in 24 hours after bouncing from $64.45, with a
7-day range of $63.20-$73.87. The call prices follow-through toward
$69-$71, through the $68 resistance, with the risk named: a daily
close back below $64.50 breaks the bounce and invalidates the call.

How it works: FORECAST holds the call. validate() checks it
against the gate - 1 to 300 characters, not blank, two sentences.
destination() picks the output directory from MAKEFUN_OUTPUT_DIR
(default "/output"). write_entry() writes the call and reads it
back to prove the file on disk is exactly the text that was
validated.
"""

from pathlib import Path

import os
import sys

FORECAST = (
    "SOL closes tomorrow at $69-$71: today's bounce from $64.45 to "
    "$66.75 (+3.8%) carries through $68 resistance on follow-through "
    "buying. The call fails if SOL closes back below $64.50."
)

LIMIT = 300


def count_sentences(text):
    """Count sentences by sentence-ending '. ' boundaries.

    A plain '.' count would also count the decimal points in prices
    like $64.45, so split on period-plus-space instead: each chunk
    is one sentence, and the final chunk keeps its trailing period.
    """
    parts = [p.strip() for p in text.split(". ") if p.strip()]
    return len(parts)


def validate(text):
    """Check the call against the gate: 1-300 chars, not blank."""
    if not text.strip():
        raise ValueError("call must not be only whitespace")
    if "\n" in text or "\r" in text:
        raise ValueError("call must be a single line, no line breaks")
    if len(text) > LIMIT:
        raise ValueError(
            "call is %d chars, over the %d limit" % (len(text), LIMIT)
        )
    if "$" not in text or not any(c.isdigit() for c in text):
        raise ValueError("call must name a specific dollar price")
    sentences = count_sentences(text)
    if sentences < 1 or sentences > 2:
        raise ValueError(
            "call must be one or two sentences, found %d" % sentences
        )
    text.encode("utf-8")
    return text


def destination():
    """Return the output directory: MAKEFUN_OUTPUT_DIR, or "/output"."""
    return Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))


def write_entry(text, out_dir):
    """Write text to entry.txt in out_dir, then read it back."""
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / "entry.txt"
    path.write_text(text, encoding="utf-8", newline="\n")
    if path.read_text(encoding="utf-8") != text:
        raise ValueError("read-back mismatch: entry.txt differs from the call")
    return path


def main():
    text = validate(FORECAST)
    path = write_entry(text, destination())
    print("wrote %d chars to %s" % (len(text), path))
    return 0


if __name__ == "__main__":
    sys.exit(main())
