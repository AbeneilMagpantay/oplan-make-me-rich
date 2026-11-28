"""KP-031 stage 0, A3 step 3: batched existence check of title VARIANTS for coins without a found article
(identity only; prop=info|description, redirects resolved). Prints only titles that exist.

    .venv\\Scripts\\python.exe -I studies\\kp031\\a3_variants.py <out.json>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
import a3_titles as T  # noqa: E402
import s0_client as CL  # noqa: E402

# RECORD NOTE: after the stage-0 gate, the later (post-2022-06-30) project names that were also tried here were removed
# from NAMES and EXTRA (held-back rule); the requests as actually sent are in the git-ignored request log, and this
# script's output and input files are kept under _build/kp031_stage0/work/. It no longer reproduces those requests.
NAMES = ["Internet Computer", "VeChain", "THORChain", "Fantom", "Elrond", "Harmony", "Theta", "Kusama",
         "Waves", "Ontology", "Celo", "Compound", "Curve", "Gala", "Holochain", "Holo", "Kava", "Zilliqa", "Qtum",
         "Storj", "Synthetix", "SushiSwap", "Loopring", "Aragon", "Balancer", "Ocean", "Oasis", "Reef", "Ren", "Serum",
         "Gitcoin", "DYdX", "1inch", "Ankr", "Celer", "IoTeX", "IOST", "Kyber", "OMG", "Origin", "Tellor", "TomoChain",
         "Horizen", "Maker", "MakerDAO", "Yearn", "ApeCoin", "STEPN", "Audius", "Bluzelle", "Band", "Coin98",
         "COTI", "Enjin", "Flamingo", "Metal", "Reserve", "Swipe", "Unifi", "Dent", "DODO", "BZx", "BakerySwap", "IExec",
         "Chromia", "Alien Worlds", "Arweave", "Bittorrent"]
VARIANTS = ["{} (blockchain platform)", "{} (blockchain)", "{} (network)", "{} (cryptocurrency)", "{} (protocol)",
            "{} (company)"]
EXTRA = ["Internet Computer Protocol", "STEPN (app)", "StepN", "Stepn (app)", "The Sandbox (video game)",
         "The Sandbox (metaverse)", "Bored Ape Yacht Club", "Alien Worlds (blockchain game)", "Yearn Finance (protocol)",
         "Curve (decentralized exchange)", "Compound (decentralized finance)", "Ethereum Name Service (ENS)", "ENS (protocol)",
         "Synthetix (protocol)", "SushiSwap (decentralized exchange)", "Holo (blockchain)", "Avalanche (protocol)",
         "Ouroboros (protocol)", "Dai (stablecoin)", "Maker Protocol", "Gala Games (company)",
         "BitTorrent Token (BTT)", "Rainberry, Inc.", "OMG Network (blockchain)", "Ocean Protocol (blockchain)",
         "Elrond (company)", "Chromia (blockchain platform)", "ChromaWay",
         "Kava (blockchain platform)", "Celo (blockchain platform)"]


def main():
    sys.stdout.reconfigure(errors="backslashreplace")
    out = Path(sys.argv[1])
    titles = sorted({v.format(n) for n in NAMES for v in VARIANTS} | set(EXTRA))
    print(f"{len(titles)} titles, {(len(titles) + 49) // 50} requests")
    res = T.resolve(titles, "a3v")
    out.write_text(json.dumps({"titles": res}, indent=1, sort_keys=True) + "\n", encoding="ascii", newline="\n")
    for t in titles:
        r = res[t]
        if r["exists"]:
            via = f" [redirect -> {r['final']}{'#' + r['fragment'] if r['fragment'] else ''}]" if r["redirect_to"] else ""
            print(f"   {t}{via} id={r['pageid']} | {r['description']}{' DISAMBIG' if r['disambiguation'] else ''}")
    print(CL.counts())


if __name__ == "__main__":
    main()
