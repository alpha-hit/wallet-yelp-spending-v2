#!/usr/bin/env python3
"""A wallet leaves a two-star Yelp review of its owner's Friday night.

Round-2 polish. Round 1 scored in the top ~6% with an alibi angle:
a Friday-evening promise of "emergencies only" broken within hours
by incriminating purchases, ending on the wallet-as-alibi twist.
This version keeps that arc and sharpens every beat.

Three candidate lines were drafted for this round:

1. CHOSEN:
   "Two stars: Friday at 6:02 he swore I was 'emergencies only,'
   by 9:17 I'd paid $63 for gas-station roses, motel parking, and
   a second toothbrush for Jess -- I'm not his wallet, I'm the
   receipt his wife hasn't found yet."
   Both timestamps are now minute-precise, the three purchases
   escalate (romance, location, overnight stay), and the alibi
   twist gains stakes: the evidence has a specific reader coming.

2. REJECTED:
   "One star: Friday 6 p.m. I'm 'emergencies only,' by 9:40 I've
   paid $58 for two toothbrushes, motel parking, and roses for
   Jess -- he doesn't carry a wallet, he carries an alibi with
   a zipper."
   The zipper gag is cute but smaller than the round-1 payoff,
   "carry" repeats, and dropping to one star reads as generic
   outrage instead of the colder, funnier two-star verdict.

3. REJECTED:
   "Two stars: 'Emergencies only,' he said at 6; by 9:40 I'd
   bought $51 of gas-station sushi, scratch cards, and apology
   flowers for Jess, plus the alibi -- funny, emergencies never
   need a second toothbrush."
   The closing implication is sly, but it only implies what
   candidate 1 states outright, the semicolon slows the first
   beat, and sushi/scratch cards repeat round 1 too closely.

The program rebuilds the chosen line from a small itemised ledger
(the three purchases must sum to the $63 the line claims), runs
its gates, prints the line, and writes it to entry.txt inside
$MAKEFUN_OUTPUT_DIR when that variable is set, else ./entry.txt.
Standard library only; fully deterministic.
"""

import hashlib
import os
import sys
from pathlib import Path

# The Friday-night ledger: (item, price in whole dollars).
# The line's claimed total is checked against this sum, so the
# review can never accuse its owner of spending money it did
# not actually hand over.
LEDGER = (
    ("gas-station roses", 24),
    ("motel parking", 32),
    ("a second toothbrush for Jess", 7),
)

PROMISE_TIME = "6:02"   # when "emergencies only" was sworn
BETRAYAL_TIME = "9:17"  # when the last purchase cleared
STARS = "Two stars"

# Pinned shape of the finished line, verified on every run.
EXPECTED_CHARS = 217
EXPECTED_WORDS = 40
EXPECTED_SHA256 = (
    "a11f8ed0c2d9c2187a1f205d4ab2a6ffad40f2e4e62274e9bccddb10bbbd428d"
)
MAX_CHARS = 220         # one-line review, not a memoir

BANNED = ("would not recommend", "never again", "0/10", "lol")


def build_line() -> str:
    items = [name for name, _ in LEDGER]
    total = sum(price for _, price in LEDGER)
    shopping = f"{items[0]}, {items[1]}, and {items[2]}"
    return (
        f"{STARS}: Friday at {PROMISE_TIME} he swore I was "
        f"'emergencies only,' by {BETRAYAL_TIME} I'd paid ${total} "
        f"for {shopping} \u2014 I'm not his wallet, I'm the receipt "
        f"his wife hasn't found yet."
    )


def check(line: str) -> None:
    """Fail loudly if the review drifts from its pinned form."""
    problems = []
    if "\n" in line or "\r" in line:
        problems.append("line must be a single line")
    if line.count(".") != 1 or not line.endswith("."):
        problems.append("line must be exactly one sentence")
    if len(line) > MAX_CHARS:
        problems.append(f"line is {len(line)} chars, cap is {MAX_CHARS}")
    if EXPECTED_CHARS and len(line) != EXPECTED_CHARS:
        problems.append(f"expected {EXPECTED_CHARS} chars, got {len(line)}")
    if EXPECTED_WORDS and len(line.split()) != EXPECTED_WORDS:
        problems.append(
            f"expected {EXPECTED_WORDS} words, got {len(line.split())}")
    digest = hashlib.sha256(line.encode("utf-8")).hexdigest()
    if EXPECTED_SHA256 and digest != EXPECTED_SHA256:
        problems.append("sha256 drifted from the pinned line")
    if not line.startswith(STARS + ":"):
        problems.append("review must open with its star rating")
    beats = [PROMISE_TIME, "emergencies only", BETRAYAL_TIME,
             "Jess", "receipt", "wife"]
    positions = [line.find(beat) for beat in beats]
    if -1 in positions or positions != sorted(positions):
        problems.append("story beats missing or out of order")
    lowered = line.lower()
    for phrase in BANNED:
        if phrase in lowered:
            problems.append(f"banned generic phrase present: {phrase!r}")
    if problems:
        raise SystemExit("gate failure: " + "; ".join(problems))


def main() -> int:
    line = build_line()
    check(line)
    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or ".")
    out_dir.mkdir(parents=True, exist_ok=True)
    target = out_dir / "entry.txt"
    target.write_text(line + "\n", encoding="utf-8")
    read_back = target.read_bytes()
    if read_back != (line + "\n").encode("utf-8"):
        raise SystemExit("entry.txt read-back is not byte-exact")
    print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
