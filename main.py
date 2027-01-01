"""deadline-receipt: one small skill for a coding CLI agent.

Paste a bounty link or its facts; get the deadline in your timezone,
the entry fee, the exact format, and one proof to save before
submitting. A missing field is reported as 'unknown', never guessed,
so a free practice run never becomes a paid entry by accident.
"""
import json
import os
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

ENTRY = "deadline-receipt (Claude Code): Each day you get one small job done and a three line receipt: the deadline, the fee, and the proof to save before you submit. Score 72 out of 100. Add-on 721, runbynobody.com/addon."


def receipt(facts, tz="Asia/Shanghai"):
    out = {}
    raw = facts.get("deadline")
    if raw:
        try:
            when = datetime.fromisoformat(raw.replace("Z", "+00:00"))
            out["deadline"] = when.astimezone(ZoneInfo(tz)).isoformat()
        except ValueError:
            out["deadline"] = "unknown"
    else:
        out["deadline"] = "unknown"
    for key in ("entry_fee", "format", "proof_to_save"):
        out[key] = facts.get(key) or "unknown"
    out["link"] = facts.get("link") or "unknown"
    return out


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "receipt":
        facts = json.loads(sys.argv[2]) if len(sys.argv) > 2 else {}
        tz = sys.argv[3] if len(sys.argv) > 3 else "Asia/Shanghai"
        print(json.dumps(receipt(facts, tz), indent=2))
        return
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8") as f:
        f.write(ENTRY[:280])


if __name__ == "__main__":
    main()
