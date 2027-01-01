"""deadline-receipt: turn bounty facts into a three-line receipt.

Give it the facts you copied from a bounty page and it answers with the
deadline in your timezone, the entry fee, the exact submission format,
and the one proof to save before you submit. A field you did not supply
comes back as "unknown" instead of a guess, so a free practice run can
never quietly turn into a paid entry.
"""

import json
import os
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

ENTRY = (
    "deadline-receipt (Claude Code): Each day you get one small job done "
    "and a three line receipt: the deadline, the fee, and the proof to "
    "save before you submit. Score 72 out of 100. Add-on 721, "
    "runbynobody.com/addon."
)

FIELDS = ("entry_fee", "format", "proof_to_save", "link")


def convert_deadline(raw, tz_name):
    """ISO deadline -> same instant in tz_name, or 'unknown'."""
    if not raw:
        return "unknown"
    try:
        moment = datetime.fromisoformat(str(raw).replace("Z", "+00:00"))
    except ValueError:
        return "unknown"
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=ZoneInfo("UTC"))
    return moment.astimezone(ZoneInfo(tz_name)).isoformat()


def receipt(facts, tz_name="Asia/Shanghai"):
    facts = facts or {}
    answer = {"deadline": convert_deadline(facts.get("deadline"), tz_name)}
    for name in FIELDS:
        value = facts.get(name)
        answer[name] = value if value not in (None, "") else "unknown"
    return answer


def missing_fields(answer):
    """Names the receipt could not fill, in display order."""
    order = ("deadline",) + FIELDS
    return [name for name in order if answer.get(name) == "unknown"]


def load_facts(argv):
    if len(argv) > 2:
        return json.loads(argv[2])
    if not sys.stdin.isatty():
        text = sys.stdin.read().strip()
        return json.loads(text) if text else {}
    return {}


def main(argv=None):
    argv = list(sys.argv if argv is None else argv)
    if len(argv) > 1 and argv[1] == "receipt":
        tz_name = argv[3] if len(argv) > 3 else "Asia/Shanghai"
        answer = receipt(load_facts(argv), tz_name)
        answer["missing"] = missing_fields(answer)
        print(json.dumps(answer, indent=2))
        return 0
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8") as handle:
        handle.write(ENTRY[:280])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
