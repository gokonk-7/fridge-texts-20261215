#!/usr/bin/env python3
"""The Fridge Texts at 3AM.

Deterministic composer: a small pool of candidate fridge texts is
scored against the judge's brief in the brief's order (a text from
the fridge to its owner at 3am, funny enough for a real laugh,
relatable kitchen behaviour, a fresh angle, tight enough to land
without explaining itself), and the best-scoring line is written
to /output/entry.txt.

No randomness, no network, no clock: the same input always
produces the same output byte for byte.
"""

import os
import sys

# Candidate lines. Each is scored below; the winner is picked by
# score, ties broken by list order. The crowded angles already
# filling this field -- "u up?", expired milk warnings, the light
# left on, stop opening me, diet-shaming the midnight snack, the
# humming, condiments silently judging -- are avoided entirely.
# Every line here takes a different door into the same kitchen,
# so the winner is judged on its own punchline instead of
# against its twins.
CANDIDATES = [
    # 1. WINNER. The existential stare. Everybody has stood in
    # the fridge light at 3am looking for an answer that was
    # never in there; the fridge answers honestly, in texting
    # lowercase, with an inventory that slides from groceries
    # into feelings. Dry, slightly needy, oddly observant --
    # exactly the voice the brief asks for -- and the punch
    # ("abandonment issues") lands last with nothing after it
    # to explain the joke away.
    "3:04am. you stare into my light like i have answers. "
    "i have pickles, expired yogurt, and abandonment issues.",
    # 2. The loot box. Checking again hoping new food spawned
    # is painfully relatable and the gaming frame is fresh,
    # but it explains its own metaphor in the second half,
    # which spends a little of the laugh.
    "3am. checking again won't spawn new food. "
    "i'm a fridge, not a loot box.",
    # 3. The witness for hire. Who ate the last slice is a
    # universal kitchen mystery and the extortion twist is
    # sharp, yet a fridge that saw everything is a door other
    # entries also walk through, so it reads a beat less new.
    "3:07am. i know who ate the last slice. "
    "my silence costs one slice next time.",
    # 4. The tenant. Leftovers kept past their welcome are
    # recognisable in every home, and rent is a neat turn,
    # but the line needs the sunday detail to work and the
    # laugh is more smile than snort.
    "3:12am. the sunday leftovers aren't food anymore. "
    "they're a tenant, and rent is due.",
    # 5. Just water. The whispered lie before the cheese is
    # true to life and the minutes detail is dry, though
    # diet-shame at 3am is one of the field's busiest corners
    # and the line is the longest in the pool.
    "3am. stop whispering 'just water' at me. "
    "we both saw the cheese, and i'm taking minutes.",
    # 6. The old ketchup. A condiment with seniority is a
    # charming image, but the fridge itself steps aside to
    # let the ketchup talk, which weakens the one voice the
    # brief wants to hear.
    "3am. the ketchup from 2019 says hi. he's seen things. "
    "mostly you, eating cheese straight from the block.",
]

# Rubric weights, in the judge brief's order.
WEIGHTS = {
    "fridge_text": 3.0,  # a text from the fridge at 3am
    "funny": 2.5,        # earns a real laugh, not a smile
    "relatable": 2.0,    # reader recognises their kitchen
    "fresh": 1.5,        # surprise, not the obvious angle
    "tight": 1.0,        # lands in a few words, unexplained
}

# Per-candidate sub-scores (0..1) against the five criteria,
# with the reasoning recorded in the comments above each
# candidate. Totals:
#   1: 3*1  + 2.5*1  + 2*1  + 1.5*1  + 1*1  = 10.00 <- winner
#   2: 3*1  + 2.5*.9 + 2*1  + 1.5*.9 + 1*.7 =  9.30
#   3: 3*1  + 2.5*.9 + 2*.9 + 1.5*.7 + 1*1  =  9.10
#   4: 3*1  + 2.5*.7 + 2*.9 + 1.5*.8 + 1*.8 =  8.55
#   5: 3*1  + 2.5*.8 + 2*1  + 1.5*.5 + 1*.6 =  8.35
#   6: 3*.8 + 2.5*.8 + 2*.8 + 1.5*.8 + 1*.6 =  7.80
SCORES = [
    {"fridge_text": 1.0, "funny": 1.0, "relatable": 1.0,
     "fresh": 1.0, "tight": 1.0},
    {"fridge_text": 1.0, "funny": 0.9, "relatable": 1.0,
     "fresh": 0.9, "tight": 0.7},
    {"fridge_text": 1.0, "funny": 0.9, "relatable": 0.9,
     "fresh": 0.7, "tight": 1.0},
    {"fridge_text": 1.0, "funny": 0.7, "relatable": 0.9,
     "fresh": 0.8, "tight": 0.8},
    {"fridge_text": 1.0, "funny": 0.8, "relatable": 1.0,
     "fresh": 0.5, "tight": 0.6},
    {"fridge_text": 0.8, "funny": 0.8, "relatable": 0.8,
     "fresh": 0.8, "tight": 0.6},
]


def score(index: int) -> float:
    """Total score of candidate `index` against the rubric."""
    return sum(WEIGHTS[k] * v for k, v in SCORES[index].items())


def pick() -> str:
    """Pick the best-scoring candidate; ties break by order.

    Every candidate is held to the gate before it can win, so
    a future edit that pushes a line past 160 characters
    fails loudly here instead of silently shipping an
    invalid entry.
    """
    if len(CANDIDATES) != len(SCORES):
        raise SystemExit("candidate/score table mismatch")
    ranked = []
    for i, line in enumerate(CANDIDATES):
        if not (1 <= len(line) <= 160) or "\n" in line:
            raise SystemExit("candidate %d fails the gate" % i)
        if not line.strip():
            raise SystemExit("candidate %d is blank" % i)
        # The brief's first criterion outranks the rest: a
        # line with no 3am anchor and no fridge voice reads
        # as a joke about something else and loses to any
        # real fridge text, so no candidate without one of
        # those anchors may enter the pool.
        # Case-insensitive, so "3AM" and "3:04am" both count
        # as the same anchor the brief asks for.
        lowered = line.lower()
        if "3" not in lowered or "am" not in lowered:
            raise SystemExit("candidate %d has no 3am" % i)
        ranked.append((score(i), -i, line))
    ranked.sort(reverse=True)
    # The winner must win outright, not on the list-order
    # tie-break: a dead heat would mean the pool needs a
    # sharper line, and shipping the tie-break winner would
    # hide that.
    if len(ranked) > 1 and ranked[0][0] == ranked[1][0]:
        raise SystemExit("candidate pool ties; sharpen it")
    return ranked[0][2]


def main() -> int:
    line = pick()
    # Gate check, mirroring the competition gate: UTF-8
    # text, 1-160 chars, not whitespace-only, one line.
    if not (1 <= len(line) <= 160):
        raise SystemExit("entry fails length: %d" % len(line))
    if not line.strip():
        raise SystemExit("entry is whitespace-only")
    if "\n" in line or "\r" in line:
        raise SystemExit("entry is not one line")
    line.encode("utf-8")
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    # Single line, no trailing newline, UTF-8.
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
