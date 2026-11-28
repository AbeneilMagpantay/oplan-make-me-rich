"""KP-031 stage 0, B3: the PROPOSED (not sent) GDELT DOC 2.0 query per coin, under a written rule. No network.
Writes studies/kp031/gdelt_query_proposal.json.

RULE (proposal for the coordinator):
  Q(coin) = "<N>" (cryptocurrency OR crypto OR token OR blockchain)
  - <N> is the coin's own project name as used during DEV (never the ticker; tickers collide: SOL, LINK, DOT, ONE,
    SAND, MANA, GALA, COMP, PEOPLE, GMT, ...); an exact phrase in quotes.
  - Where the project changed its name INSIDE DEV, both names in one OR block: ("<old>" OR "<new>") plus the context
    block (two OR blocks in one query: syntax NOT verified; the API documents only that OR blocks cannot be nested).
  - The context block requires one of four fixed words anywhere in the article (the DOC API matches the full text).
  - Names: for the perpetuals whose article (or flagged article) existed during DEV (article_map_dev.json), the
    subject name the article used then (source "wikipedia_title"); for the rest the researcher's knowledge (source
    "researcher_knowledge", UNVERIFIED: the projects' own pages are not on the allowed hosts).
  Collision classes: A = a coined word with no other common meaning; B = a rare word or a name with other uses;
  C = an ordinary word or a major other subject (the context block may not separate it).
"""
from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
CTX = "(cryptocurrency OR crypto OR token OR blockchain)"
W, K = "wikipedia_title", "researcher_knowledge"
# perp: (names during DEV (old first), source, class, note)
N = {
    "1000SHIBUSDT": (["Shiba Inu"], W, "C", "the dog breed"),
    "1INCHUSDT": (["1inch"], K, "B", "'1 inch' as a length if tokenized apart"),
    "AAVEUSDT": (["Aave"], K, "C", "AAVE = African-American Vernacular English"),
    "ADAUSDT": (["Cardano"], W, "B", "Gerolamo Cardano; places"),
    "ALGOUSDT": (["Algorand"], W, "A", ""),
    "ALICEUSDT": (["My Neighbor Alice"], K, "A", ""),
    "ALPHAUSDT": (["Alpha Finance Lab"], K, "C", "'alpha' in finance; a later rename (date UNVERIFIED) is not used"),
    "ANKRUSDT": (["Ankr"], K, "A", ""),
    "ANTUSDT": (["Aragon"], K, "C", "the Spanish region"),
    "APEUSDT": (["ApeCoin"], K, "A", "launched 2022-03"),
    "ARUSDT": (["Arweave"], K, "A", ""),
    "ATOMUSDT": (["Cosmos"], K, "C", "generic word; sports team; magazine"),
    "AUDIOUSDT": (["Audius"], K, "B", "a personal name"),
    "AVAXUSDT": (["Avalanche"], W, "C", "snow avalanches; an ice-hockey team"),
    "AXSUSDT": (["Axie Infinity"], W, "A", ""),
    "BAKEUSDT": (["BakerySwap"], K, "A", ""),
    "BALUSDT": (["Balancer"], K, "C", "generic word"),
    "BANDUSDT": (["Band Protocol"], K, "B", ""),
    "BATUSDT": (["Basic Attention Token"], W, "A", "W = section title in 'Brave (web browser)'"),
    "BCHUSDT": (["Bitcoin Cash"], W, "A", "phrase contains 'Bitcoin'"),
    "BLZUSDT": (["Bluzelle"], K, "A", ""),
    "BNBUSDT": (["Binance Coin", "BNB"], K, "C", "'BNB' = bed and breakfast; renamed in 2022 (date UNVERIFIED); 'BNB' is 3 letters"),
    "BTCUSDT": (["Bitcoin"], W, "A", "the context block is redundant"),
    "BTTUSDT": (["BitTorrent Token"], K, "B", "'BitTorrent' alone = the protocol/company"),
    "BZRXUSDT": (["bZx"], K, "B", "3 characters"),
    "C98USDT": (["Coin98"], K, "A", ""),
    "CELOUSDT": (["Celo"], K, "B", "places and names"),
    "CELRUSDT": (["Celer Network"], K, "B", ""),
    "CHRUSDT": (["Chromia"], K, "B", "a moth genus; a fictional character"),
    "CHZUSDT": (["Chiliz"], K, "A", ""),
    "COMPUSDT": (["Compound"], K, "C", "generic word"),
    "COTIUSDT": (["COTI"], K, "B", "a surname; places"),
    "CRVUSDT": (["Curve Finance"], K, "B", "'Curve' alone is generic"),
    "DASHUSDT": (["Dash"], W, "C", "generic word; DoorDash; dash cams"),
    "DENTUSDT": (["Dent"], K, "C", "generic word; surname"),
    "DODOUSDT": (["DODO"], K, "C", "the bird"),
    "DOGEUSDT": (["Dogecoin"], W, "A", ""),
    "DOTUSDT": (["Polkadot"], W, "B", "'polka dot' pattern"),
    "DYDXUSDT": (["dYdX"], K, "A", ""),
    "EGLDUSDT": (["Elrond"], K, "C", "a Tolkien character"),
    "ENJUSDT": (["Enjin Coin"], K, "B", "'Enjin' alone collides"),
    "ENSUSDT": (["Ethereum Name Service"], K, "A", ""),
    "EOSUSDT": (["EOS"], W, "C", "Canon EOS cameras; Earth Observing System; 3 letters"),
    "ETCUSDT": (["Ethereum Classic"], W, "A", ""),
    "ETHUSDT": (["Ethereum"], W, "A", ""),
    "FILUSDT": (["Filecoin"], W, "A", ""),
    "FLMUSDT": (["Flamingo Finance"], K, "B", ""),
    "FTMUSDT": (["Fantom"], K, "B", "a programming language; films; synthesizers"),
    "GALAUSDT": (["Gala Games"], K, "C", "'gala' events"),
    "GMTUSDT": (["STEPN"], K, "B", "the ticker GMT = Greenwich Mean Time (never used)"),
    "GRTUSDT": (["The Graph"], K, "C", "generic phrase"),
    "GTCUSDT": (["Gitcoin"], K, "A", ""),
    "HBARUSDT": (["Hedera Hashgraph"], W, "B", "'Hedera' alone = the ivy genus"),
    "HNTUSDT": (["Helium"], K, "C", "helium the element"),
    "HOTUSDT": (["Holochain"], K, "B", "the token is Holo's; 'Holo' alone collides"),
    "ICPUSDT": (["Internet Computer", "DFINITY"], K, "C", "generic phrase; DFINITY is the foundation"),
    "ICXUSDT": (["ICON"], W, "C", "generic word"),
    "IMXUSDT": (["Immutable X"], K, "B", ""),
    "IOSTUSDT": (["IOST"], K, "A", ""),
    "IOTAUSDT": (["IOTA"], W, "C", "the Greek letter; 'not one iota'"),
    "IOTXUSDT": (["IoTeX"], K, "A", ""),
    "KAVAUSDT": (["Kava"], K, "C", "the drink/plant"),
    "KNCUSDT": (["Kyber Network"], K, "B", ""),
    "KSMUSDT": (["Kusama"], K, "C", "Yayoi Kusama (artist)"),
    "LINAUSDT": (["Linear Finance"], K, "B", ""),
    "LINKUSDT": (["Chainlink"], W, "B", "chain-link fencing"),
    "LRCUSDT": (["Loopring"], K, "A", ""),
    "LTCUSDT": (["Litecoin"], W, "A", ""),
    "LUNAUSDT": (["Terra Luna"], K, "C", "the article is 'Terra (blockchain)'; 'Terra' and 'Luna' alone collide heavily"),
    "MANAUSDT": (["Decentraland"], W, "A", ""),
    "MATICUSDT": (["Matic Network", "Polygon"], K, "C", "'Polygon' = geometry, a games site; renamed 2021-02 (UNVERIFIED)"),
    "MKRUSDT": (["MakerDAO"], K, "A", ""),
    "MTLUSDT": (["Metal Pay"], K, "B", "'Metal' alone generic"),
    "NEARUSDT": (["NEAR Protocol"], K, "B", "'near' generic"),
    "NEOUSDT": (["NEO"], W, "C", "The Matrix; near-Earth objects; 3 letters"),
    "OCEANUSDT": (["Ocean Protocol"], K, "B", ""),
    "OGNUSDT": (["Origin Protocol"], K, "B", ""),
    "OMGUSDT": (["OmiseGO", "OMG Network"], K, "C", "'OMG' interjection; renamed 2020 (UNVERIFIED)"),
    "ONEUSDT": (["Harmony ONE"], K, "C", "'Harmony' generic"),
    "ONTUSDT": (["Ontology"], K, "C", "philosophy; computer science"),
    "PEOPLEUSDT": (["ConstitutionDAO"], W, "A", ""),
    "QTUMUSDT": (["Qtum"], K, "A", ""),
    "REEFUSDT": (["Reef Finance"], K, "B", ""),
    "RENUSDT": (["Ren Protocol"], K, "B", "'Ren' alone a name"),
    "RLCUSDT": (["iExec"], K, "A", ""),
    "ROSEUSDT": (["Oasis Network"], K, "B", "a radio network"),
    "RSRUSDT": (["Reserve Rights"], K, "B", ""),
    "RUNEUSDT": (["THORChain"], K, "A", ""),
    "SANDUSDT": (["The Sandbox"], W, "C", "generic phrase"),
    "SNXUSDT": (["Synthetix"], K, "A", ""),
    "SOLUSDT": (["Solana"], W, "B", "Solana Beach; a surname"),
    "SRMUSDT": (["Serum"], K, "C", "generic word"),
    "STORJUSDT": (["Storj"], K, "A", ""),
    "SUSHIUSDT": (["SushiSwap"], K, "A", ""),
    "SXPUSDT": (["Swipe"], K, "C", "generic word; a later rename (date UNVERIFIED)"),
    "THETAUSDT": (["Theta Network"], K, "B", "'Theta' the Greek letter"),
    "TLMUSDT": (["Alien Worlds"], K, "C", "TV series, books"),
    "TOMOUSDT": (["TomoChain"], K, "A", ""),
    "TRBUSDT": (["Tellor"], K, "A", ""),
    "TRXUSDT": (["TRON"], W, "C", "the film franchise"),
    "UNFIUSDT": (["Unifi Protocol"], K, "C", "UniFi (network gear); UNFI = a listed grocery distributor's ticker"),
    "UNIUSDT": (["Uniswap"], W, "A", ""),
    "VETUSDT": (["VeChain"], K, "A", ""),
    "WAVESUSDT": (["Waves"], K, "C", "generic word"),
    "XLMUSDT": (["Stellar"], W, "C", "generic adjective"),
    "XMRUSDT": (["Monero"], W, "A", ""),
    "XRPUSDT": (["XRP"], W, "A", "'Ripple' is the company and a generic word; 3 letters"),
    "XTZUSDT": (["Tezos"], W, "A", ""),
    "YFIIUSDT": (["DFI.Money"], K, "A", "punctuation in the name: tokenization UNVERIFIED"),
    "YFIUSDT": (["yearn.finance"], K, "A", "punctuation in the name: tokenization UNVERIFIED"),
    "ZECUSDT": (["Zcash"], W, "A", ""),
    "ZENUSDT": (["Horizen"], K, "B", "a misspelling of 'horizon'"),
    "ZILUSDT": (["Zilliqa"], K, "A", ""),
    "ZRXUSDT": (["0x Protocol"], K, "C", "'0x' = hexadecimal prefix"),
}


def query(names):
    if len(names) == 1:
        return f'"{names[0]}" {CTX}'
    return "(" + " OR ".join(f'"{n}"' for n in names) + ") " + CTX


def main():
    root = HERE.parents[1]
    plan = json.loads((root / "studies" / "kp029" / "spot_symbols.json").read_text(encoding="ascii"))
    perps = sorted(r["perp"] for r in plan["symbols"])
    assert sorted(N) == perps, set(N) ^ set(perps)
    out = {p: {"names": v[0], "name_source": v[1], "collision_class": v[2], "note": v[3], "query": query(v[0])}
           for p, v in N.items()}
    cls = {c: sorted(p for p, v in out.items() if v["collision_class"] == c) for c in "ABC"}
    doc = {"_rule": __doc__.split("RULE (proposal for the coordinator):")[1].strip(), "sent": False,
           "classes": {c: len(v) for c, v in cls.items()}, "class_C": cls["C"], "perps": out}
    (HERE / "gdelt_query_proposal.json").write_text(json.dumps(doc, indent=1, sort_keys=True) + "\n", encoding="ascii",
                                                    newline="\n")
    print({c: len(v) for c, v in cls.items()})
    print("class C:", " ".join(p.replace("USDT", "") for p in cls["C"]))
    print("class B:", " ".join(p.replace("USDT", "") for p in cls["B"]))


if __name__ == "__main__":
    main()
