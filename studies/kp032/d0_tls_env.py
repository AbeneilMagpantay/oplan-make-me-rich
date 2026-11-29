"""KP-032 stage 0, D0: local TLS facts, no network. Prints the Python and OpenSSL versions, the size of the default
trust store, and the NAMES (never values) of environment variables that could change TLS or proxy behaviour."""
from __future__ import annotations

import os
import platform
import ssl
import sys

print("python", sys.version.split()[0], platform.platform())
print("openssl", ssl.OPENSSL_VERSION)
ctx = ssl.create_default_context()
print("default context cert_store_stats", ctx.cert_store_stats())
print("default verify paths", ssl.get_default_verify_paths())
names = sorted(k for k in os.environ if any(s in k.upper() for s in ("PROXY", "SSL_CERT", "CA_BUNDLE", "CURL_CA",
                                                                  "NODE_EXTRA_CA", "SSLKEYLOG")))
print("env var NAMES present (values not printed):", names)
