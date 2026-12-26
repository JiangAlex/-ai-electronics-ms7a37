"""Show what the 8766 "啟動佇列" panel lists right now.

The panel splits the request list into three buckets: what still has to
run, what is finished, and what was put away.  This script reads the
same API the page reads and prints the buckets, so we can see which
entries are dead weight before touching the filesystem.
"""
import json
import urllib.request

URL = "http://127.0.0.1:8766/api/requests.json"

with urllib.request.urlopen(URL, timeout=20) as r:
    d = json.loads(r.read().decode("utf-8"))

print("top keys:", list(d) if isinstance(d, dict) else type(d))
rs = d.get("requests") if isinstance(d, dict) else d

if isinstance(rs, dict):
    for bucket, items in rs.items():
        print(f"\nbucket [{bucket}] -> {len(items) if isinstance(items, list) else items}")
        if isinstance(items, list):
            for it in items:
                if not isinstance(it, dict):
                    print("    ", it)
                    continue
                print("    ", it.get("id"),
                      "| kind=", it.get("kind"),
                      "| startable=", it.get("startable"),
                      "| archived=", it.get("archived_reason"))
elif isinstance(rs, list):
    for it in rs:
        print(" ", it.get("id"),
              "| kind=", it.get("kind"),
              "| startable=", it.get("startable"),
              "| archived=", it.get("archived_reason"))
