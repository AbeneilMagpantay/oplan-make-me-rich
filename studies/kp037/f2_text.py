"""KP-037 stage F2: read the old project's documents and code as masked text.

Usage:
  python -I f2_text.py show <folder> <relpath> [first_line] [last_line]
  python -I f2_text.py grep <folder> <pattern_file> <ext> [<ext> ...]
  python -I f2_text.py keys <folder> <relpath>
  python -I f2_text.py showd|grepd ...   (same as show|grep, and every run of
      digits is replaced with '#', except calendar days written YYYY-MM-DD;
      the only mode used for documents in the follow-up)

show: prints the lines of one text file (documents and source code only) with
      every address-like, host-like, e-mail-like, credential-like and
      token-like piece masked, and the home folder masked as <home>.
grep: for each regular expression in <pattern_file> (one per line), prints the
      masked matching lines (file:line) in files with the given extensions;
      counted-only blocks (.git, venv, build output, caches) are skipped.
keys: for a configuration file, prints only the NAMES of its settings (JSON
      keys, TOML/INI/YAML keys, KEY= assignments); every value is masked.

The program refuses data files, logs, archives, databases and files whose name
may point to a secret (F3). It writes nothing. It is read-only.
"""
import fnmatch
import json
import os
import re
import sys

TEXT_EXT = {".md", ".py", ".rs", ".cpp", ".hpp", ".h", ".bat", ".sh", ".txt", ".toml",
            ".ini", ".cfg", ".yaml", ".yml", ".service", ".gitignore", ".ps1", ".example_never"}
REFUSE_EXT = {".csv", ".parquet", ".jsonl", ".log", ".gz", ".zip", ".tar", ".db", ".pkl",
              ".joblib", ".bin", ".sqlite", ".feather", ".arrow", ".npy", ".npz", ".h5"}
SECRET = [".env", ".env.*", "*.env", "*.pem", "*.key", "*.ppk", "id_rsa*", "id_ed25519*",
          "known_hosts", "authorized_keys", "*credential*", "*secret*", "*token*", "*.session",
          "*.keystore", "*.pfx", "*.p12", ".netrc", "*apikey*", "*api_key*", "*password*",
          "*passwd*", "*cookie*", "*wallet*"]
SKIP_DIRS = {".git", "node_modules", "venv", ".venv", "__pycache__", "target", ".ruff_cache",
             ".pytest_cache", "site-packages", ".cache", "data", "Deep Research"}
PUBLIC_HOST_WORDS = ("binance", "okx", "bybit", "deribit", "coinbase", "kraken", "bitget",
                     "hyperliquid", "bitmex", "gate", "huobi", "htx", "mexc", "kucoin",
                     "coinglass", "github", "googleapis", "python", "pypi", "rust-lang",
                     "crates", "docs.rs", "example", "localhost", "upbit", "bitfinex")

RX_IP4 = re.compile(r"\b(?:\d{1,3}\.){3}\d{1,3}\b")
RX_IP6 = re.compile(r"\b(?:[0-9a-fA-F]{1,4}:){4,7}[0-9a-fA-F]{1,4}\b")
RX_EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
RX_URL = re.compile(r"\b([a-zA-Z][a-zA-Z0-9+.-]*)://([^\s'\"<>)]+)")
RX_USERHOST = re.compile(r"\b[A-Za-z0-9._-]+@[A-Za-z0-9._-]+")
RX_LONGTOK = re.compile(r"[A-Za-z0-9+/_=-]{32,}")
RX_ASSIGN = re.compile(r"(?i)((?:api[_-]?key|secret|passphrase|password|passwd|token|auth|bearer|private[_-]?key|access[_-]?key)[A-Za-z0-9_]*['\"]?\s*[:=]\s*)(['\"]?)([^'\"\s,)]+)")
RX_HOME = re.compile(r"(?i)[A-Z]:[\\/]+users[\\/]+[^\\/\s'\"]+")
RX_HOME2 = re.compile(r"(?i)/home/[^/\s'\"]+|/root\b")


def mask_url(m):
    scheme, rest = m.group(1), m.group(2)
    hostpart = rest.split("/", 1)[0]
    path = rest[len(hostpart):]
    if "@" in hostpart:
        return scheme + "://<cred-masked>@<host>" + "<path>"
    host = hostpart.split(":")[0].lower()
    if any(w in host for w in PUBLIC_HOST_WORDS) and not RX_IP4.search(host):
        return scheme + "://" + hostpart + path
    return scheme + "://<host>" + ("<path>" if path else "")


RX_DAY = re.compile(r"(?<!\d)\d{4}-\d{2}-\d{2}(?!\d)")
RX_DIGITS = re.compile(r"\d+")


def hide_digits(line):
    """Replaces every run of digits with '#', except calendar days written YYYY-MM-DD."""
    out = []
    pos = 0
    for m in RX_DAY.finditer(line):
        out.append(RX_DIGITS.sub("#", line[pos:m.start()]))
        out.append(m.group(0))
        pos = m.end()
    out.append(RX_DIGITS.sub("#", line[pos:]))
    return "".join(out)


def mask(line):
    line = RX_HOME.sub("<home>", line)
    line = RX_HOME2.sub("<home>", line)
    line = RX_URL.sub(mask_url, line)
    line = RX_EMAIL.sub("<email>", line)
    line = RX_USERHOST.sub("<user>@<host>", line)
    line = RX_IP4.sub("<ip>", line)
    line = RX_IP6.sub("<ip6>", line)
    line = RX_ASSIGN.sub(lambda m: m.group(1) + m.group(2) + "<masked>", line)
    line = RX_LONGTOK.sub("<long-token-masked>", line)
    return line.encode("ascii", "replace").decode("ascii")


def refused(relpath):
    name = os.path.basename(relpath).lower()
    for p in SECRET:
        if fnmatch.fnmatchcase(name, p):
            return "secret-like name"
    ext = os.path.splitext(name)[1]
    if name == ".gitignore":
        return None
    if ext in REFUSE_EXT:
        return "data/log/archive kind"
    if ext not in TEXT_EXT and ext != ".json":
        return "not a document or source kind"
    return None


def show(root, rel, a=None, b=None, digits=False):
    why = refused(rel)
    if why or rel.lower().endswith(".json"):
        print("refused: %s" % (why or "json: use keys"))
        return 2
    with open(os.path.join(root, rel), "r", encoding="utf-8", errors="replace") as f:
        for i, ln in enumerate(f, 1):
            if a is not None and i < a:
                continue
            if b is not None and i > b:
                break
            t = mask(ln.rstrip("\n"))
            if digits:
                t = hide_digits(t)
            print("%5d: %s" % (i, t))
    return 0


def grep(root, pattern_file, exts, digits=False):
    with open(pattern_file, "r", encoding="utf-8") as f:
        pats = [re.compile(p.rstrip("\n")) for p in f if p.strip()]
    exts = set(e.lower() for e in exts)
    for dp, dn, fn in os.walk(root, followlinks=False):
        dn[:] = sorted(d for d in dn if d not in SKIP_DIRS)
        for name in sorted(fn):
            rel = os.path.relpath(os.path.join(dp, name), root)
            if os.path.splitext(name)[1].lower() not in exts:
                continue
            if refused(rel):
                continue
            try:
                with open(os.path.join(dp, name), "r", encoding="utf-8", errors="replace") as f:
                    for i, ln in enumerate(f, 1):
                        for p in pats:
                            if p.search(ln):
                                t = mask(ln.strip())[:220]
                                if digits:
                                    t = hide_digits(t)
                                print("%s:%d: %s" % (rel.replace(os.sep, "/"), i, t))
                                break
            except OSError:
                pass
    return 0


def keys(root, rel):
    name = os.path.basename(rel).lower()
    for p in SECRET:
        if fnmatch.fnmatchcase(name, p):
            print("refused: secret-like name")
            return 2
    path = os.path.join(root, rel)
    ext = os.path.splitext(name)[1]
    if ext == ".json":
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            obj = json.load(f)

        def walk(o, prefix, depth):
            if depth > 4:
                return
            if isinstance(o, dict):
                for k, v in o.items():
                    t = type(v).__name__
                    print("%s%s : %s" % ("  " * depth, mask(str(k)), t))
                    walk(v, prefix + "." + str(k), depth + 1)
            elif isinstance(o, list) and o:
                print("%s[list of %d, first item type %s]" % ("  " * depth, len(o), type(o[0]).__name__))
                walk(o[0], prefix + "[0]", depth + 1)
        walk(obj, "", 0)
        return 0
    rx = re.compile(r"^\s*(\[[^\]]+\]|[A-Za-z_][A-Za-z0-9_.\-]*\s*[=:])")
    with open(path, "r", encoding="utf-8", errors="replace") as f:
        for i, ln in enumerate(f, 1):
            m = rx.match(ln)
            if m:
                print("%5d: %s <value masked>" % (i, mask(m.group(1))))
    return 0


def main():
    mode = sys.argv[1]
    root = os.path.abspath(sys.argv[2])
    if mode in ("show", "showd"):
        a = int(sys.argv[4]) if len(sys.argv) > 4 else None
        b = int(sys.argv[5]) if len(sys.argv) > 5 else None
        return show(root, sys.argv[3], a, b, digits=(mode == "showd"))
    if mode in ("grep", "grepd"):
        return grep(root, sys.argv[3], sys.argv[4:], digits=(mode == "grepd"))
    if mode == "keys":
        return keys(root, sys.argv[3])
    print("unknown mode")
    return 2


if __name__ == "__main__":
    sys.exit(main())
