"""KP-032 stage 0, item 6: exactly ONE plain GET to each of the five venue URLs the desk study of 2026-11-28 could not
reach. Status or error class only; the body is neither read nor saved (the client never reads it); no retry; a
redirect is not followed (its 3xx status is the result). Writes studies/kp032/venue_status.json.
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import s0_client as S  # noqa: E402


def err_class(err):
    if not err:
        return None
    up = err.upper()
    if "CERTIFICATE_VERIFY_FAILED" in up:
        return "certificate verification failed"
    if "SSL" in up or "TLS" in up:
        return "TLS error (not a certificate verification failure)"
    if "TIMED OUT" in up or "TIMEOUT" in up:
        return "timeout"
    if "GETADDRINFO" in up or "NAME OR SERVICE" in up or "11001" in up:
        return "DNS resolution failed"
    if "REFUSED" in up:
        return "connection refused"
    if "RESET" in up:
        return "connection reset"
    return "other network error"


def main():
    out = {"rule": "one plain GET each, status or error only, body neither saved nor read, no retry, no redirect "
                   "followed", "results": []}
    done = set(S.counts()["venue_urls_done"])
    for url in S.VENUE_URLS:
        if url in done:
            print("already requested once, skipped:", url)
            continue
        st, h, body, row = S.get(url, tag="venue_status", save=False, read_body=False)
        rec = {"url": url, "utc": row["utc"], "http_status": st, "error_class": err_class(row["error"]),
               "error_detail": row["error"], "location_header_present": "location" in h}
        out["results"].append(rec)
        print(rec)
    if out["results"]:
        (HERE / "venue_status.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n", encoding="ascii",
                                                newline="\n")


if __name__ == "__main__":
    main()
