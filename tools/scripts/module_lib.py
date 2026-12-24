#!/usr/bin/env python3
"""電路圖模組庫：先查庫（lookup），查不到才回填草稿（backfill）。只讀寫 PostgreSQL。

  module_lib.py lookup [--category CAT] [--q 關鍵字]   命中 exit 0，未命中 exit 3
  module_lib.py parts [--code C編號 ...] [--q 關鍵字] [--type 類型]   查元件庫（components / supplier_parts）
                                                       命中 exit 0，未命中 exit 3；唯讀
  module_lib.py backfill FILE.json [--apply]           預設只試跑（ROLLBACK），--apply 才寫入

規則：
- 只連 .env 指定的 PostgreSQL（經 docker postgres:18-alpine 的 psql），不碰 SQLite（SQLite 是過期備份，沒有 010 之後的資料）。
- lookup / parts 以唯讀連線執行（default_transaction_read_only=on），不會改資料。
- backfill 只能新增 status='draft' 的模組；module_key 已存在就拒絕，不覆蓋、不刪除。
- 改成 released 不在此腳本內，需 PM / 老闆核准。
- module_components 以 component_key 對應 components；找不到元件就整筆失敗（不自動建元件）。

FILE.json 格式：
{"module_key": "power.ldo_3v3", "name": "...", "category": "power_ldo",
 "description": "...", "source_path": null,
 "ports": [{"port_name": "VIN", "direction": "in", "net_type": "pwr", "description": ""}],
 "components": [{"component_key": "TI-TPS63020", "refdes": "U1", "quantity": 1,
                 "role": "regulator", "value": "", "notes": ""}]}
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CATEGORIES = {"power_ldo", "power_buck_boost", "power_charger", "power_protection",
              "mcu_core", "sensor_i2c", "storage", "scanner", "usb", "connector", "other"}
DIRECTIONS = {"in", "out", "bidir"}
KEY_RE = re.compile(r"^[a-z0-9_]+\.[a-z0-9_]+$")


def q(v):
    """SQL 字串字面值；None → NULL。"""
    if v is None:
        return "NULL"
    s = str(v)
    if "\x00" in s:
        raise ValueError("字串不可含 NUL")
    return "'" + s.replace("'", "''") + "'"


def psql(sql, fmt=("-At",), ro=False):
    env = ["-e", "PGOPTIONS=-c default_transaction_read_only=on"] if ro else []
    cmd = ["docker", "run", "--rm", "-i", "--env-file", str(ROOT / ".env"), *env,
           "postgres:18-alpine", "psql", "-v", "ON_ERROR_STOP=1", *fmt]
    r = subprocess.run(cmd, input=sql, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"psql 失敗：\n{r.stderr.strip()}")
    return r.stdout


def cmd_lookup(a):
    where = ["TRUE"]
    if a.category:
        if a.category not in CATEGORIES:
            sys.exit(f"未知分類：{a.category}；可用：{', '.join(sorted(CATEGORIES))}")
        where.append(f"m.category = {q(a.category)}")
    if a.q:
        like = q(f"%{a.q}%")
        where.append(f"(m.module_key ILIKE {like} OR m.name ILIKE {like} OR m.description ILIKE {like})")
    sql = f"""
SELECT COALESCE(json_agg(x), '[]'::json) FROM (
  SELECT m.module_key, m.name, m.category, m.revision, m.status, m.source_path,
    (SELECT COALESCE(json_agg(json_build_object('port',p.port_name,'dir',p.direction,'net',p.net_type)
                     ORDER BY p.id),'[]'::json) FROM module_ports p WHERE p.module_id = m.id) AS ports,
    (SELECT COALESCE(json_agg(json_build_object('refdes',mc.refdes,'component_key',c.component_key,
                     'mpn',c.mpn,'qty',mc.quantity,'role',mc.role,'value',mc.value) ORDER BY mc.id),'[]'::json)
       FROM module_components mc JOIN components c ON c.id = mc.component_id
      WHERE mc.module_id = m.id) AS components
  FROM modules m WHERE {' AND '.join(where)} AND m.status <> 'obsolete' ORDER BY m.module_key
) x;"""
    rows = json.loads(psql(sql, ro=True).strip())
    print(json.dumps(rows, ensure_ascii=False, indent=2))
    sys.exit(0 if rows else 3)


CODE_RE = re.compile(r"^C\d{1,9}$")


def cmd_parts(a):
    where = ["TRUE"]
    if a.code:
        for c in a.code:
            if not CODE_RE.match(c):
                sys.exit(f"C 編號格式不對：{c}（應為 C 加數字）")
        where.append("EXISTS (SELECT 1 FROM supplier_parts x WHERE x.component_id = c.id AND x.supplier_code IN ("
                     + ",".join(q(c) for c in a.code) + "))")
    if a.q:
        like = q(f"%{a.q}%")
        where.append(f"(c.component_key ILIKE {like} OR c.mpn ILIKE {like} OR c.description ILIKE {like} "
                     f"OR c.package ILIKE {like} OR c.value ILIKE {like})")
    if a.type:
        where.append(f"c.component_type = {q(a.type)}")
    if len(where) == 1:
        sys.exit("至少要給 --code、--q、--type 其中一個")
    sql = f"""
SELECT COALESCE(json_agg(x), '[]'::json) FROM (
  SELECT c.component_key, c.mpn, m.name AS manufacturer, c.component_type, c.package, c.value,
         c.voltage_rating, c.lifecycle_status, c.mpn_confidence, c.source_tier,
         (SELECT COALESCE(json_agg(json_build_object('supplier',sp.supplier,'code',sp.supplier_code,
                          'pseudo',sp.is_pseudo) ORDER BY sp.id),'[]'::json)
            FROM supplier_parts sp WHERE sp.component_id = c.id) AS supplier_parts
  FROM components c JOIN manufacturers m ON m.id = c.manufacturer_id
  WHERE {' AND '.join(where)} ORDER BY c.component_key LIMIT 50
) x;"""
    rows = json.loads(psql(sql, ro=True).strip())
    print(json.dumps(rows, ensure_ascii=False, indent=2))
    sys.exit(0 if rows else 3)


def validate(d):
    errs = []
    if not KEY_RE.match(d.get("module_key", "")):
        errs.append("module_key 須為 <類別>.<名稱>，只含小寫英數與底線")
    if not d.get("name"):
        errs.append("缺 name")
    if d.get("category") not in CATEGORIES:
        errs.append(f"category 須為：{', '.join(sorted(CATEGORIES))}")
    if not d.get("ports"):
        errs.append("至少要有一個 port")
    if not d.get("components"):
        errs.append("至少要有一個 component")
    seen = set()
    for p in d.get("ports", []):
        if p.get("direction") not in DIRECTIONS:
            errs.append(f"port {p.get('port_name')}: direction 須為 in/out/bidir")
        if not p.get("port_name") or p["port_name"] in seen:
            errs.append(f"port 名稱缺漏或重複：{p.get('port_name')}")
        seen.add(p.get("port_name"))
    refs = set()
    for c in d.get("components", []):
        if not c.get("component_key") or not c.get("refdes") or c["refdes"] in refs:
            errs.append(f"component 缺 component_key/refdes 或 refdes 重複：{c.get('refdes')}")
        refs.add(c.get("refdes"))
        if not isinstance(c.get("quantity", 1), int) or c.get("quantity", 1) < 1:
            errs.append(f"{c.get('refdes')}: quantity 須為正整數")
    return errs


def cmd_backfill(a):
    d = json.loads(Path(a.file).read_text(encoding="utf-8"))
    errs = validate(d)
    if errs:
        sys.exit("驗證失敗：\n- " + "\n- ".join(errs))
    out = ["BEGIN;"]
    out.append(
        "INSERT INTO modules(module_key,name,category,description,source_path,status,owner_role,revision) "
        f"VALUES ({q(d['module_key'])},{q(d['name'])},{q(d['category'])},{q(d.get('description'))},"
        f"{q(d.get('source_path'))},'draft','electronics','v0.1');")  # module_key 已存在 → UNIQUE 違反 → 整筆失敗
    mid = f"(SELECT id FROM modules WHERE module_key={q(d['module_key'])})"
    for p in d["ports"]:
        out.append(
            "INSERT INTO module_ports(module_id,port_name,direction,net_type,description) "
            f"VALUES ({mid},{q(p['port_name'])},{q(p['direction'])},{q(p.get('net_type'))},{q(p.get('description'))});")
    for c in d["components"]:
        cid = f"(SELECT id FROM components WHERE component_key={q(c['component_key'])})"
        out.append(
            "INSERT INTO module_components(module_id,component_id,refdes,quantity,role,value,notes) "
            f"VALUES ({mid},{cid},{q(c['refdes'])},{int(c.get('quantity', 1))},{q(c.get('role'))},"
            f"{q(c.get('value'))},{q(c.get('notes'))});")  # component_key 查不到 → NOT NULL 違反 → 整筆失敗
    out.append("COMMIT;" if a.apply else "ROLLBACK;")
    psql("\n".join(out) + "\n")
    print(f"{'已寫入（draft）' if a.apply else '試跑通過（已 ROLLBACK，未寫入）'}：{d['module_key']}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    l = sub.add_parser("lookup")
    l.add_argument("--category")
    l.add_argument("--q")
    l.set_defaults(fn=cmd_lookup)
    pt = sub.add_parser("parts")
    pt.add_argument("--code", nargs="+")
    pt.add_argument("--q")
    pt.add_argument("--type")
    pt.set_defaults(fn=cmd_parts)
    b = sub.add_parser("backfill")
    b.add_argument("file")
    b.add_argument("--apply", action="store_true")
    b.set_defaults(fn=cmd_backfill)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
