import json
import subprocess
import sys

pairs = [l.split(".") for l in sys.argv[1:]]
for cls, meth in pairs:
    with open(".sig.out", "w") as fh:
        subprocess.run(["easyeda-pro", "doc", "api", "--class-name", cls, "--method-name", meth],
                       stdout=fh, stderr=subprocess.DEVNULL, timeout=60)
    v = {}
    for line in open(".sig.out", errors="replace"):
        if line.startswith("{"):
            v = json.loads(line).get("value", {})
    params = ", ".join(f"{p['name']}{'' if p.get('required') else '?'}: {p['type']}" for p in v.get("params", []))
    ret = (v.get("returns") or {}).get("type")
    rem = (v.get("remarks") or "").replace("\n", " ")[:260]
    print(f"== {cls}.{meth}({params}) -> {ret}\n   {v.get('title')} | {rem}")
