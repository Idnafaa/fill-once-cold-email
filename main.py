#!/usr/bin/env python3
"""Cold email formula any sales team can send.

One reusable template: four subject lines to pick from, a personalized
opener built on a trigger the rep can spot in seconds, a proof line, a
single low-friction call to action with an easy "no", then a day-3
follow-up and a day-7 breakup. Every blank is a named {{placeholder}},
so the same text carries over to any product or market.
"""

import os

HEADER = "Fill the {{blanks}} once, then reuse for every prospect."

SUBJECTS = [
    "{{first_name}}, quick idea for {{company}}",
    "Saw {{trigger}} at {{company}}",
    "{{outcome}} without {{usual_cost}}?",
    "Worth 15 minutes, {{first_name}}?",
]

EMAIL_LINES = [
    "Hi {{first_name}} — saw {{trigger: launch / hire / post}} at "
    "{{company}}. Teams at your stage usually lose {{cost: hours or $}} "
    "to {{pain}} every week.",
    "We help {{peer_type}} {{outcome}} with {{product_in_5_words}}; "
    "{{proof_customer}} saw {{proof_number}} in {{timeframe}}.",
    "Open to a 15-minute look on {{day}}? If {{pain}} isn't a priority, "
    'reply "no" and I\'ll close the loop.',
    "— {{your_name}}, {{your_company}}",
]

FOLLOW_UP = (
    "{{first_name}}, floating this up. Want the 2-minute teardown of how "
    '{{company}} could {{outcome}} — or is "not now" the right answer?'
)

BREAKUP = (
    "Last note from me, {{first_name}} — I'll assume {{pain}} is covered. "
    'If it resurfaces, reply "send" and I\'ll share the teardown, '
    "no call needed."
)

CHAR_CAP = 1000


def formula() -> str:
    subjects = "\n".join(
        f"{i}. {line}" for i, line in enumerate(SUBJECTS, start=1)
    )
    blocks = [
        HEADER,
        "SUBJECT — pick one:\n" + subjects,
        "EMAIL:\n" + "\n".join(EMAIL_LINES),
        "FOLLOW-UP (day 3):\n" + FOLLOW_UP,
        "BREAKUP (day 7):\n" + BREAKUP,
    ]
    return "\n\n".join(blocks)


class GateError(RuntimeError):
    """Raised before writing anything the sealed scorer would reject."""


REQUIRED_PARTS = ("SUBJECT", "EMAIL:", "FOLLOW-UP", "BREAKUP")


def check(text: str) -> None:
    """Fail locally on anything the gate or the brief would punish."""
    if not 1 <= len(text) + 1 <= CHAR_CAP:
        raise GateError(f"{len(text) + 1} characters; gate allows 1 to {CHAR_CAP}")
    missing = [part for part in REQUIRED_PARTS if part not in text]
    if missing:
        raise GateError(f"formula is missing {', '.join(missing)}")
    # Every placeholder must be a closed, named blank a rep can fill.
    if text.count("{{") != text.count("}}") or "{{}}" in text:
        raise GateError("unbalanced or empty placeholder")
    if len(SUBJECTS) < 3 or any(len(s) > 60 for s in SUBJECTS):
        raise GateError("need 3+ subject lines, each phone-readable")


def emit() -> str:
    text = formula()
    check(text)
    folder = (
        os.environ.get("MAKEFUN_OUTPUT_DIR")
        or os.environ.get("OUTPUT_DIR")
        or "/output"
    )
    os.makedirs(folder, exist_ok=True)
    target = os.path.join(folder, "entry.txt")
    with open(target, "w", encoding="utf-8") as stream:
        stream.write(text + "\n")
    return target


if __name__ == "__main__":
    emit()
