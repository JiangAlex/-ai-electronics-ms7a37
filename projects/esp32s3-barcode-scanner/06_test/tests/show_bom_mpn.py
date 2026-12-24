"""Does the metadata BOM already carry the part numbers for the G2 passives?

Read-only. Prints the bom_items rows (refdes, mpn, component_key) so the PM
can tell the rd role where to get LCSC codes without a 45-minute search.
"""
import os
import subprocess

DSN = os.environ.get("MS7A37_PG_DSN", "")
cmd = [
    "docker", "exec", "ms7a37-pg", "psql", "-U", "orgarch", "-d", "orgarch",
    "-c", "select refdes, qty, mpn, component_key from bom_items order by refdes;",
]
r = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
print(r.stdout or r.stderr)
