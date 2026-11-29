"""KP-033 stage 0: from facts/upbit.json and facts/deribit.json only (no network), report any answer in which a
column had fewer values present than the answer had rows, and the minutes-of-hour seen in Deribit's hourly ticks."""
from __future__ import annotations

import json
from pathlib import Path

F = Path(__file__).resolve().parents[2] / "_build" / "kp033_stage0" / "facts"
for svc in ("upbit", "deribit"):
    d = json.loads((F / f"{svc}.json").read_text(encoding="ascii"))
    short = 0
    total = 0
    for mkt, m in d["markets"].items():
        answers = (m["daily"] if isinstance(m["daily"], list) else [m["daily"]]) + m["hourly_samples"]
        for a in answers:
            total += 1
            for col, n in a["present_per_column"].items():
                if n < a["rows"]:
                    short += 1
                    print(svc, mkt, a.get("label", "daily"), col, n, "of", a["rows"])
        if svc == "deribit":
            print(svc, mkt, "minutes of hourly ticks:", sorted({x for s in m["hourly_samples"] for x in s["minutes_of_ticks"]}),
                  "| daily tick hours:", m["daily"]["hour_of_day_of_ticks"])
    print(svc, "answers checked:", total, "| column shortfalls:", short)
