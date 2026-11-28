"""KP-031 stage 0: the repository copy of the coin-to-article map, DEV facts only (no network).

    .venv\\Scripts\\python.exe -I -B studies\\kp031\\make_article_map_dev.py _build\\kp031_stage0\\work\\article_map.json

Input: the working map built from today's page metadata (kept out of the repository, under _build/kp031_stage0/work/,
because today's metadata carry names and dates from after 2022-06-30). Output: studies/kp031/article_map_dev.json
(ASCII, sorted keys), one entry per perpetual of the 114:
  status            article | flagged | none (rules R1-R4 of the stage-0 brief, applied by identity, blind to counts)
  reason            the rule's application, written without any name, title or date from after 2022-06-30
  page_id           the page id; "after 2022-06-30" when the page itself was created after that date
  titles_during_dev [title, UTC date the title began] for every title the page held at some time in DEV
  later_title       "after 2022-06-30" when the page took another title after DEV (that title is not named)
  start_L           the page's first revision (any namespace)                        } the three start readings of
  start_M           the start in the article namespace as an article                } coverage_count.py; a date up
  start_T           the dates at which the T series (re)starts: start of each DEV title } to 2022-06-30 or AFTER
Every name and date is taken from the input; nothing after 2022-06-30 is written except the word AFTER.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
AFTER = "after 2022-06-30"
DEV_START, DEV_END = "2020-01-01T00:00:00Z", "2022-06-30T23:00:00Z"

R1_NET = "R1: the network, protocol or ledger whose own token is {}"
R1_COIN = "R1: the coin itself"
LATE = "R1: an article on the coin's protocol or network exists, created after 2022-06-30; no series in DEV"
NOART = "no English Wikipedia article found by the stage-0 title checks and searches"
REASON = {
    "1000SHIBUSDT": "R1: the coin itself; R4: the 1000-prefixed perpetual maps to SHIB",
    "AAVEUSDT": LATE, "ATOMUSDT": LATE, "GRTUSDT": LATE, "MATICUSDT": LATE, "NEARUSDT": LATE,
    "BNBUSDT": LATE + "; the coin's names redirect to a section of the exchange's article (R2)",
    "CHZUSDT": LATE + "; R3: a second candidate (an application article), also created after 2022-06-30",
    "HNTUSDT": "R1: an article on the coin's network exists; during DEV it was only a draft (from 2022-03-06); in "
               "the article namespace only after 2022-06-30",
    "AXSUSDT": "R1: an application (a game) whose own token is AXS",
    "MANAUSDT": "R1: an application (a virtual world) whose own token is MANA",
    "LUNAUSDT": R1_NET.format("LUNA") + "; created in May 2022, after the collapse (hindsight-prone)",
    "BATUSDT": "JUDGEMENT CALL (moot after the coverage verdict): BAT redirects to a section of 'Brave (web browser)' "
               "(R2: a section does not count); whether BAT is the browser's own token under R1 was not ruled",
    "HBARUSDT": "JUDGEMENT CALL (moot): during DEV the page was titled 'Hashgraph' and its subject was the hashgraph "
                "technology, naming Hedera Hashgraph as its only ledger and HBAR as that ledger's token",
    "MKRUSDT": "JUDGEMENT CALL (moot; likely not R1): no MKR or Maker-protocol article; 'Dai (cryptocurrency)' is the "
               "article of a different coin of the same protocol, titled 'MakerDAO' from 2020-11-14 to 2020-12-24",
    "PEOPLEUSDT": "JUDGEMENT CALL (moot): the article is about a DAO (an organization, R2-like) that issued PEOPLE to "
                  "its contributors",
    "SANDUSDT": "JUDGEMENT CALL (moot; likely not R1): the article is about the 2012 mobile game; the SAND token "
                "belongs to the later blockchain game of the same brand, which had no article",
    "UNIUSDT": "JUDGEMENT CALL (moot): a protocol whose own token is UNI (R1), described as a decentralized exchange "
               "(R2 excludes an exchange)",
    "APEUSDT": "no article on the coin; the related NFT collection's article is neither the coin nor its network",
    "ARUSDT": "the coin's name redirects to a section of another article (R2)",
    "AUDIOUSDT": "the coin's name redirects to an unrelated subject; no article",
    "BTTUSDT": "only a company article (R2); the BitTorrent protocol predates the token and is not its network",
    "CELOUSDT": "the name is a disambiguation page; no article",
    "CHRUSDT": "the name redirects to a section of a company article (R2)",
    "COMPUSDT": "the name redirects to a list (R2); no article",
    "ENJUSDT": "the name is taken by an unrelated subject; no article",
    "HOTUSDT": "the name is taken by an unrelated subject; no article",
    "ROSEUSDT": "the name is taken by an unrelated subject; no article",
    "ZENUSDT": "the name is taken by an unrelated subject; no article",
    "IMXUSDT": "only a company article (R2)",
    "ICPUSDT": "no article found under the project's or its foundation's name",
}
COIN = {"BCHUSDT", "BTCUSDT", "DASHUSDT", "DOGEUSDT", "LTCUSDT", "XMRUSDT", "ZECUSDT"}


def dev(ts):
    return ts if (ts is not None and ts != AFTER and ts <= DEV_END) else AFTER


def main():
    src = json.loads(Path(sys.argv[1]).read_text(encoding="ascii"))["perps"]
    out = {}
    for perp, e in sorted(src.items()):
        st = e["status"]
        if st == "none":
            reason = REASON.get(perp, NOART)
            out[perp] = {"status": st, "reason": reason, "page_id": None, "titles_during_dev": [],
                         "later_title": None, "start_L": None, "start_M": None, "start_T": []}
            continue
        tok = perp.replace("USDT", "").replace("1000", "")
        reason = REASON.get(perp, R1_COIN if perp in COIN else R1_NET.format(tok))
        a = e["articles"][0]
        segs = [(t, f) for t, f in a["titles_in_dev"] if f != AFTER and f <= DEV_END]
        kept = []
        for k, (t, f) in enumerate(segs):
            end = segs[k + 1][1] if k + 1 < len(segs) else "9999"
            if end > DEV_START:                                   # held at some time in DEV
                kept.append([t, f])
        first = dev(a["first_revision_utc"])
        rec = {"status": st, "reason": reason,
               "page_id": a["pageid"] if first != AFTER else AFTER,
               "titles_during_dev": kept,
               "later_title": AFTER if (kept and a["title_now"] != kept[-1][0]) else None,
               "start_L": first, "start_M": dev(a["mainspace_article_start_utc"]),
               "start_T": [f for _, f in kept]}
        if perp == "CHZUSDT":
            rec["r3_second_candidate_start_L"] = dev(e["articles"][1]["first_revision_utc"])
        out[perp] = rec
    doc = {"_about": "KP-031 stage 0: coin -> English Wikipedia article by identity (rules R1-R4), DEV facts only; "
                     "metadata fetched 2026-11-28 UTC; anything after 2022-06-30 is written 'after 2022-06-30' and not "
                     "named. start_T: the T reading starts at start_M and restarts at each of these dates.",
           "perps": out}
    txt = json.dumps(doc, indent=1, sort_keys=True, ensure_ascii=True) + "\n"
    (HERE / "article_map_dev.json").write_text(txt, encoding="ascii", newline="\n")
    n = {k: sum(1 for v in out.values() if v["status"] == k) for k in ("article", "flagged", "none")}
    print(len(out), n)
    for p, v in out.items():
        if v["status"] != "none":
            print(p, v["status"], v["page_id"], v["start_L"][:10], v["start_M"][:10],
                  [f"{t} {f[:10]}" for t, f in v["titles_during_dev"]], v["later_title"])


if __name__ == "__main__":
    main()
