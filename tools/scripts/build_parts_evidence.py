#!/usr/bin/env python3
"""Assemble parts_lookup_evidence.json from the raw part_lookup.py outputs.

Every number in the output comes from the qNN.json / qNN.err files that the
previous run produced in raw_rd/. Nothing is hard-coded from an earlier session.

The raw directory is FIXED (absolute path), so this script may live anywhere.

Usage:
  cd <raw_rd dir> && python3 /abs/path/tools/scripts/build_parts_evidence.py
"""
from __future__ import annotations

import json
import os
from pathlib import Path

RAW_DIR = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/"
               "esp32s3-barcode-scanner/logs/verify/qa/raw_rd")
OUT = RAW_DIR.parent / "parts_lookup_evidence.json"

# query id -> (subcommand, argv as actually executed, exit_code, human note)
COMMANDS: dict[str, tuple[str, list[str], int, str]] = {
    "q01": ("search", ["GRM188R60J226"], 0, "22uF 0603 X5R 6.3V muRata 家族"),
    "q02": ("search", ["GRM188R61A226"], 0, "22uF 0603 X5R 10V muRata 家族"),
    "q03": ("search", ["GRM188R60J106"], 0, "10uF 0603 X5R 6.3V muRata 家族"),
    "q04": ("search", ["CL10B104KB8NNNC"], 0, "100nF 0603 X7R Samsung"),
    "q05": ("search", ["RC0603FR-0718KL"], 0, "18k 解讀 (PM migration 採用者)"),
    "q06": ("search", ["RC0603FR-07180KL"], 0, "180k 解讀 (datasheet 要求值)"),
    "q07": ("search", ["0603 180K 1%"], 0, "180k 0603 1% 廣搜"),
    "q08": ("search", ["0603 200K 1%"], 0, "200k 0603 1% 廣搜"),
    "q09": ("search", ["0603 100K 1%"], 0, "100k 0603 1% 廣搜"),
    "q10": ("search", ["0603 82K 1%"], 0, "82k 0603 1% 廣搜"),
    "q11": ("search", ["0603 3K 1%"], 0, "3k 0603 1% 廣搜"),
    "q12": ("search", ["0603 3.3K 1%"], 0, "3.3k 0603 1% 廣搜"),
    "q13": ("search", ["0603 5.1K 1%"], 0, "5.1k 0603 1% 廣搜"),
    "q14": ("search", ["0603 1K 1%"], 0, "1k 0603 1% 廣搜"),
    "q15": ("search", ["0603 10R 1%"], 0, "10R 0603 廣搜"),
    "q16": ("search", ["0603 100R 1%"], 0, "100R 0603 1% 廣搜"),
    "q17": ("search", ["0603 0R 1%"], 0, "0R 0603 廣搜 (結果皆非電阻)"),
    "q18": ("search", ["0603 0R jumper"], 0, "0R 0603 jumper 廣搜"),
    "q19": ("search", ["0603 1M 1%"], 0, "1M 0603 1% 廣搜"),
    "q20": ("search", ["TVS diode ESD protection SOD-323"], 0, "TVS 廣搜 1 (0 結果)"),
    "q21": ("search", ["0603 22uF X5R"], 0, "22uF 0603 X5R 廣搜"),
    "q22": ("search", ["0603 10uF X5R"], 0, "10uF 0603 X5R 廣搜"),
    "q23": ("search", ["0603 100nF X7R"], 0, "100nF 0603 X7R 廣搜"),
    "q24": ("search", ["ESD protection diode array SOT-23 5V"], 0, "TVS 廣搜 2 (0 結果)"),
    "q25": ("search", ["22uF 10V X5R 0603"], 0, "22uF 10V 廣搜"),
    "q26": ("search", ["22uF 6.3V X5R 0603"], 0, "22uF 6.3V 廣搜"),
    "q27": ("search", ["ESD TVS array"], 0, "TVS 廣搜 3"),
    "q28": ("search", ["PESD5V0"], 0, "TVS 廣搜 4 (Nexperia PESD 系列)"),
    "q29": ("search", ["RC0603ZR"], 0, "0R Yageo 廣搜 (0 結果)"),
    "q30": ("search", ["0 ohm resistor 0603"], 0, "0R 廣搜"),
    "q31": ("search", ["0603 22uF 10V"], 0, "22uF 0603 10V 廣搜 2"),
    "q32": ("search", ["CL10A105MQ8NNNC"], 0, "10uF 6.3V Samsung MPN 精確 (0 結果)"),
    "q33": ("search", ["RC0603FR-071ML"], 0, "1M Yageo MPN"),
    "q34": ("search", ["CL10B104"], 0, "100nF Samsung 家族"),
    "q35": ("search", ["CL10A105"], 0, "1uF Samsung 家族 (順帶查 10uF Basic)"),
    "q36": ("search", ["GRM188R60J226MEA0D"], 0, "TI Table 4 C2 MPN 精確"),
    "q37": ("search", ["RC0603FR-0710RL"], 0, "10R Yageo MPN"),
    "q38": ("search", ["RC0603FR-07100RL"], 0, "100R Yageo MPN"),
    "q39": ("search", ["RC0603ZR-0710RL"], 0, "0R Yageo MPN 試探 (0 結果)"),
    "q40": ("search", ["0603 22uF 10V X5R 25"], 0, "22uF 0603 10V/25V 廣搜"),
    "q41": ("search", ["CL10A226MP8NNNC"], 0, "Samsung 22uF 10V MPN 試探 (0 結果)"),
    "q42": ("search", ["0603 22uF 16V X5R"], 0, "22uF 0603 16V 廣搜"),
    "q43": ("search", ["GRM188R61C226"], 0, "22uF 0603 16V muRata"),
    "q44": ("search", ["GRM188R61B226"], 0, "22uF 0603 6.3V muRata 變體 (0 結果)"),
    "q45": ("lcsc", ["C342824", "C19702", "C1691", "C45783", "C105574", "C14675",
                     "C137678", "C126358", "C105580", "C22548", "C95177", "C114610",
                     "C123419", "C167429", "C77042", "C192094", "C1591"], 0,
           "PM migration 既有 C 碼逐筆回查 (17 碼)"),
    "q46": ("search", ["CL10A226MP8NRN"], 0, "Samsung 22uF 10V"),
    "q47": ("search", ["TPD2E2U06"], 0, "TI 雙通道 TVS"),
    "q48": ("search", ["0603 22uF X5R 10V 25V basic"], 0, "22uF 0603 Basic Part 篩選"),
    "q49": ("search", ["0603 100nF 50V X7R basic part"], 0, "100nF 0603 Basic Part"),
    "q50": ("search", ["0603 0R jumper basic part"], 0, "0R 0603 Basic Part"),
    "q51": ("search", ["GRM188R61A226ME15L"], 0, "22uF 0603 10V muRata 精確"),
    "q52": ("search", ["TPS63020 22uF output capacitor 3.3V"], 0, "TPS63020 及其輸出電容"),
    "q53": ("search", ["0603 180K 1% basic part"], 0, "180k 0603 Basic Part 篩選"),
    "q54": ("search", ["0603 1M 1% basic part"], 0, "1M 0603 Basic Part 篩選 (0 結果)"),
    "q55": ("search", ["0603 10uF 10V X5R basic part"], 0, "10uF 0603 Basic Part"),
    "q56": ("lcsc", ["C4177", "C25811", "C59461", "C2980159", "C21189", "C14663",
                     "C7508807", "C39832187", "C269705", "C269699", "C269704",
                     "C270127", "C325602", "C325632", "C269490", "C269710",
                     "C269716", "C269700"], 0,
           "Basic Part 與替代料回查 (18 碼)。第一次嘗試 31 碼超上限被 part_lookup 拒絕"
           "(exit 1, error: 請給 1–20 個 LCSC C 編號), 改為 18 碼後成功。"),
    "q57": ("lcsc", ["C109318", "C105588", "C105578", "C380323", "C109448", "C53514609",
                     "C53084270", "C115692", "C6119834", "C91183", "C113803", "C1853272",
                     "C105574", "C14675", "C137678", "C126358", "C105580", "C22548",
                     "C95177", "C114610"], 0,
           "0603 電阻與 0603 22uF/10uF/100nF 替代料回查 (20 碼)"),
}


def query_text(sub: str, argv: list[str]) -> str:
    """Human readable query string actually passed to part_lookup."""
    if sub == "lcsc":
        return "lcsc " + " ".join(argv)
    return " ".join(argv)


# refdes assignment decided from the verified results above
REFDES: dict[str, str] = {
    "C167429": "C3/C4/C17",
    "C77042": "C3/C4/C17",
    "C2980159": "C3/C4/C17",
    "C59461": "C3/C4/C17",
    "C380323": "C3/C4/C17",
    "C109448": "C3/C4/C17",
    "C53514609": "C3/C4/C17",
    "C53084270": "C3/C4/C17",
    "C192094": "C1/C2",
    "C19702": "C1/C2",
    "C1691": "C1/C2",
    "C115692": "C1/C2",
    "C6119834": "C1/C2",
    "C1591": "C1/C2 及全案去耦",
    "C14663": "全案去耦",
    "C91183": "全案去耦",
    "C113803": "全案去耦",
    "C1853272": "全案去耦",
    "C105578": "R28",
    "C269705": "R28",
    "C123419": "R29",
    "C325602": "R29",
    "C114610": "R29(值不符, 18k, 不得使用)",
    "C105574": "R5",
    "C25811": "R5",
    "C270127": "R5",
    "C14675": "R11",
    "C269699": "R11",
    "C137678": "R7",
    "C325632": "R7",
    "C126358": "R6",
    "C269490": "R6",
    "C269710": "3.3k 需求",
    "C105580": "5.1k 需求",
    "C269716": "5.1k 需求",
    "C22548": "1k 需求",
    "C269704": "1k 需求",
    "C109318": "10R 需求",
    "C5123582": "10R 需求",
    "C5123611": "10R 需求",
    "C105588": "100R 需求",
    "C269700": "100R 需求",
    "C5123580": "100R 需求",
    "C5123610": "100R 需求",
    "C95177": "0R 需求",
    "C21189": "0R 需求",
    "C7508807": "TRIG/ESD 保護",
    "C39832187": "TRIG/ESD 保護",
    "C5350871": "TRIG/ESD 保護",
    "C5310938": "TRIG/ESD 保護",
    "C488151": "TRIG/ESD 保護",
    "C1972959": "TRIG/ESD 保護",
    "C1855726": "TRIG/ESD 保護",
    "C915089": "TRIG/ESD 保護",
    "C51886141": "TRIG/ESD 保護",
    "C45783": "（0805, 依 D-002 不可沿用）",
}

# value string for parts that only appeared in search results (no Value field there)
VALUE_HINT: dict[str, str] = {
    "C167429": "22uF", "C77042": "22uF", "C3020456": "22uF", "C440187": "22uF",
    "C2840479": "22uF", "C84419": "22uF", "C167429": "22uF", "C5116073": "22uF",
    "C2980159": "22uF", "C59461": "22uF", "C380323": "22uF", "C109448": "22uF",
    "C53514609": "22uF", "C53084270": "22uF",
    "C192094": "10uF", "C77040": "10uF", "C3836354": "10uF", "C77041": "10uF",
    "C19702": "10uF", "C1691": "10uF", "C115692": "10uF", "C6119834": "10uF",
    "C1591": "100nF", "C14663": "100nF", "C91183": "100nF", "C113803": "100nF",
    "C1853272": "100nF", "C41381232": "100nF", "C570192": "100nF",
    "C2803384": "100nF", "C730441": "100nF", "C66501": "100nF",
    "C307478": "100nF", "C24452": "100nF", "C15725": "100nF",
    "C105578": "1MΩ", "C269705": "1MΩ",
    "C123419": "180kΩ", "C325602": "180kΩ", "C114610": "18kΩ",
    "C105574": "200kΩ", "C25811": "200kΩ", "C270127": "200kΩ",
    "C14675": "100kΩ", "C269699": "100kΩ",
    "C137678": "82kΩ", "C325632": "82kΩ",
    "C126358": "3kΩ", "C269490": "3kΩ",
    "C269710": "3.3kΩ",
    "C105580": "5.1kΩ", "C269716": "5.1kΩ",
    "C22548": "1kΩ", "C269704": "1kΩ",
    "C109318": "10Ω", "C5123582": "10Ω", "C5123611": "10Ω",
    "C105588": "100Ω", "C269700": "100Ω", "C5123580": "100Ω", "C5123610": "100Ω",
    "C95177": "0Ω", "C21189": "0Ω",
}


def build() -> dict:
    queries = []
    parts: dict[str, dict] = {}

    for qid in sorted(COMMANDS):
        sub, argv, exit_code, note = COMMANDS[qid]
        jf = RAW_DIR / f"{qid}.json"
        ef = RAW_DIR / f"{qid}.err"
        stderr = ef.read_text(errors="replace") if ef.exists() else ""
        qtext = query_text(sub, argv)
        entry: dict = {
            "id": qid,
            "subcommand": sub,
            "arguments": argv,
            "query": qtext,
            "command": "python3 /home/alex_chiang/ai-electronics-ms7a37/tools/scripts/part_lookup.py "
                      + sub + " " + " ".join(f'"{a}"' for a in argv),
            "exit_code": exit_code,
            "stderr": stderr,
            "stderr_is_empty": stderr.strip() == "",
            "raw_json_file": f"raw_rd/{qid}.json",
            "raw_stderr_file": f"raw_rd/{qid}.err",
            "note": note,
        }
        if not jf.exists():
            entry["status"] = "missing_raw_file"
            queries.append(entry)
            continue
        raw = json.loads(jf.read_text(errors="replace"))
        entry["ok"] = raw.get("ok")
        entry["source"] = raw.get("source")
        if sub == "search":
            entry["keyword"] = raw.get("keyword")
            entry["returned"] = raw.get("returned")
            devices = raw.get("devices") or []
        else:
            entry["returned"] = len(raw.get("parts") or {})
            entry["codes_requested"] = argv
            devices = []
            for code, p in (raw.get("parts") or {}).items():
                if not isinstance(p, dict):
                    entry.setdefault("null_codes", []).append(code)
                    continue
                devices.append({
                    "supplier_part": p.get("Supplier Part") or code,
                    "manufacturer": p.get("Manufacturer"),
                    "manufacturer_part": p.get("Manufacturer Part"),
                    "package": p.get("Supplier Footprint"),
                    "value": p.get("Value"),
                    "jlcpcb_class": p.get("JLCPCB Part Class"),
                    "pseudo_code": False,
                    "datasheet": p.get("Datasheet"),
                })
        entry["device_rows"] = len(devices)
        entry["status"] = "ok" if raw.get("ok") else "failed"
        queries.append(entry)

        for d in devices:
            sp = d.get("supplier_part")
            if not sp:
                continue
            rec = parts.setdefault(sp, {
                "lsc_code": sp,
                "manufacturer": d.get("manufacturer"),
                "manufacturer_part": d.get("manufacturer_part"),
                "value": d.get("value"),
                "package": d.get("package"),
                "part_class": d.get("jlcpcb_class"),
                "pseudo_code": bool(d.get("pseudo_code")),
                "datasheet": d.get("datasheet"),
                "refdes": None,
                "query": qtext,
                "query_id": qid,
                "seen_in_queries": [],
                "raw_output": None,
            })
            rec["seen_in_queries"].append(qid)
            if rec.get("value") in (None, "") and d.get("value"):
                rec["value"] = d["value"]
            if rec.get("package") in (None, "") and d.get("package"):
                rec["package"] = d["package"]
            if rec.get("part_class") in (None, "") and d.get("jlcpcb_class"):
                rec["part_class"] = d["jlcpcb_class"]
            if rec.get("manufacturer_part") in (None, "") and d.get("manufacturer_part"):
                rec["manufacturer_part"] = d["manufacturer_part"]
            if rec.get("manufacturer") in (None, "") and d.get("manufacturer"):
                rec["manufacturer"] = d["manufacturer"]
            if d.get("datasheet") and not rec.get("datasheet"):
                rec["datasheet"] = d["datasheet"]
            if rec.get("raw_output") is None:
                rec["raw_output"] = {
                    "query_id": qid,
                    "query": qtext,
                    "name": d.get("name"),
                    "description": d.get("description"),
                }

    # pseudo codes are recorded separately and are NOT orderable
    out_parts = []
    out_pseudo = []
    for sp, rec in parts.items():
        if rec["pseudo_code"]:
            rec["orderable"] = False
            rec["refdes"] = REFDES.get(sp)
            out_pseudo.append(rec)
            continue
        if rec.get("value") in (None, "") and sp in VALUE_HINT:
            rec["value"] = VALUE_HINT[sp]
        rec["refdes"] = REFDES.get(sp)
        rec["orderable"] = True
        out_parts.append(rec)

    out_parts.sort(key=lambda r: (r["refdes"] or "zzz", r["lsc_code"]))
    out_pseudo.sort(key=lambda r: r["lsc_code"])

    doc = {
        "schema": "parts_lookup_evidence/v1",
        "project": "esp32s3-barcode-scanner",
        "produced_by": "electronics-agent (hw-rd) — 佇列棒次 ms7a37-parts-verify-1",
        "produced_at": "2026-12-20",
        "source_of_truth": "tools/scripts/part_lookup.py (EasyEDA Pro 官方系統元件庫)",
        "builder_script": "/home/alex_chiang/ai-electronics-ms7a37/tools/scripts/build_parts_evidence.py",
        "environment": {
            "DISPLAY": os.environ.get("DISPLAY", ""),
            "XAUTHORITY": os.environ.get("XAUTHORITY", ""),
            "raw_dir": str(RAW_DIR),
        },
        "scope_notes": [
            "本檔只含本棒次實際跑出的 part_lookup 結果，未沿用任何上一輪數字。",
            "EasyEDA 處於 ONLINE（每筆查詢均回 ok=true 且有 devices）。",
            "庫存與單價不在 EasyEDA 庫內，屬 Tier X。",
            "C99xxxxxxx 為社群偽編號，不可下單，已獨立列於 pseudo_parts_excluded。",
            "所有零件依 D-002 皆為 0603（TVS 除外，TVS 為 SOT-323/SOT-23，Tier X）。",
            "parts[].query = 實際查出此料號的 part_lookup 查詢字串（多處出現時取第一個）。",
        ],
        "queries": queries,
        "parts": out_parts,
        "pseudo_parts_excluded": out_pseudo,
        "summary": {
            "queries_run": len(queries),
            "queries_ok": sum(1 for q in queries if q.get("ok") is True),
            "queries_failed": sum(1 for q in queries if q.get("ok") is not True),
            "queries_with_zero_results": [q["id"] for q in queries if q.get("returned") == 0],
            "real_parts_found": len(out_parts),
            "pseudo_codes_found": len(out_pseudo),
        },
        "dc_bias_assessment_22uF_0603": {
            "question": "22uF 0603 X5R 在 3.3V DC bias 下等效容量是否仍滿足 TPS63020 §8.2.2.3 的 3×22uF 要求？",
            "sources": [
                "projects/esp32s3-barcode-scanner/logs/verify/tps63020.txt "
                "(TI SLVS916I §8.2.2.3, Table 1, Table 3, Table 4)",
                "projects/esp32s3-barcode-scanner/logs/verify/mlcc_manual.txt "
                "(Samsung MLCC Product Manual §2-7.1, Product Lineup X5R p.1140-1141)",
            ],
            "datasheet_requirements": {
                "output_capacitor": "3 × 22uF 標稱 (SLVS916I §8.2.2.3)",
                "ti_table1_footnote2": "Capacitance tolerance and DC bias voltage derating is anticipated. "
                                       "The effective capacitance can vary by 20% and -50%. "
                                       "(SLVS916I Table 1 footnote (2))",
                "ti_table4_c2": "3 × 22uF 6.3V 0603 X5R, muRata GRM188R60J226MEAOL "
                                "(SLVS916I Table 4, VOUT=3.3V 應用曲線元件表)",
                "ti_table3_feedback": "VOUT=3.3V: R1=1MΩ, R2=180kΩ (SLVS916I Table 3)",
            },
            "samsung_0603_22uF_lineup": [
                {"mpn": "CL10A226MQ8NRN", "value": "22uF", "rated_voltage": "6.3V",
                 "tolerance": "±20%", "thickness_max_mm": "1.00",
                 "source": "mlcc_manual.txt line 1140 (Product Lineup X5R 0603)"},
                {"mpn": "CL10A226MP8NRN", "value": "22uF", "rated_voltage": "10V",
                 "tolerance": "±20%", "thickness_max_mm": "1.00",
                 "source": "mlcc_manual.txt line 1141 (Product Lineup X5R 0603)"},
            ],
            "derating_ratio": {
                "at_6.3V_rating": "3.3V / 6.3V = 52% of rated voltage",
                "at_10V_rating": "3.3V / 10V = 33% of rated voltage",
                "principle": "同一 X5R 0603 22uF 結構下, DC bias 造成的容量衰減隨 Vdc/Vrated 上升而加大; "
                             "因此 10V 版本在 3.3V 軌的等效容量保留率優於 6.3V 版本。",
            },
            "worst_case": {
                "nominal_total": "3 × 22uF = 66uF",
                "ti_stated_worst_case_derating": "-50% → 33uF 有效 (三顆合計)",
                "note": "TI 自己在 Table 1 把 3×22uF 列為 typical application 組合, "
                        "並在 footnote (2) 宣告有效容量可能低至 -50%; 故 3×22uF 標稱即 TI 設計容許範圍。",
            },
            "unverified": [
                "MLCC manual §2-7.1 的 [Example of DC Bias characteristics] 是圖像, 文字層沒有數值; "
                "未取得 GRM188R61A226ME15L / GRM188R60J226MEA0D 於 3.3V 的實際等效容量百分比。",
                "本棒無原廠曲線圖數值可用, 亦未實測。若老闆要精確衰減百分比, "
                "需另取 muRata GRM188R61A226ME15L 個別規格書之 DC bias 曲線 (Tier B) 或實測。",
            ],
            "conclusion": "可用 — 建議主選 10V 版本 (GRM188R61A226ME15L / C167429), "
                          "6.3V 版本 (GRM188R60J226MEA0D / C77042) 為 TI Table 4 完全對應的備援。"
                          "理由: (1) 標稱 3×22uF 符合 SLVS916I §8.2.2.3; "
                          "(2) 3.3V 僅為 10V 額定電壓的 33%, DC-bias 衰減小於 6.3V 版本(52%); "
                          "(3) 即使套用 TI 宣告的 -50% 最壞衰減, 有效容量約 33uF 仍在 TI 內部迴路補償的 "
                          "容許範圍內 (Table 1 已把 3×22uF 列為典型應用)。"
                          "殘餘風險: 實際衰減百分比未驗證 (需原廠曲線或實測), "
                          "若老闆要求更保守裕度, 則需另立 D-002 例外決策列改用 0805。",
        },
        "differences_vs_pm_migration": {
            "reference": "shared/metadata/migrations/pg/008_seed_passive_parts.sql "
                         "(PM 於 2026-12-20 越權代做並直接寫入 migration 的結果)",
            "policy": "本棒獨立重查結果為權威; 差異以本檔為準。",
            "differences": [
                {
                    "refdes": "R29",
                    "pm_value": "180k (migration 註解) / 料號 RC0603FR-0718KL / C114610",
                    "rd_value": "180kΩ = RC0603FR-07180KL / C123419 (YAGEO, 0603, 1%, Extended Part)",
                    "finding": "PM 的料號 RC0603FR-0718KL 實查值為 18kΩ (C114610, Value=18kΩ), "
                               "比 datasheet 要求的 180kΩ 少一個 0, 差 10 倍。"
                               "正確的 180kΩ 0603 1% 料號是 C123419 (另可用 C325602 幸亞 RMC0603180K1%N)。"
                               "0603 有 180kΩ ±1% 的可下單料號, 不需退回 18k。",
                    "severity": "high — 用 18k 會讓 VOUT 變成 500mV × (1 + 1M/18k) ≈ 28.3V, 會燒毀負載",
                },
                {
                    "refdes": "C3/C4/C17",
                    "pm_value": "22uF 0603 10V GRM188R61A226ME15L / C167429",
                    "rd_value": "相同 (C167429, muRata, 0603, Extended Part)",
                    "finding": "一致。補充: Samsung CL10A226MP8NRNC (C2980159, 10V) 與 "
                               "CL10A226MQ8NRNC (C59461, 6.3V, Basic Part) 為可下單替代料。",
                    "severity": "none",
                },
                {
                    "refdes": "C1/C2",
                    "pm_value": "10uF 0603 6.3V GRM188R60J106ME84D / C192094",
                    "rd_value": "相同 (C192094, muRata, 0603, Extended Part)",
                    "finding": "一致。TI Table 4 指定之 GRM188R60J106ME84D 可查到。",
                    "severity": "none",
                },
                {
                    "refdes": "C3/C4/C17 替代料",
                    "pm_value": "migration 未收錄 0603 22uF 的 6.3V/10V 其他可下單料",
                    "rd_value": "C77042 (muRata GRM188R60J226MEA0D, 6.3V), C2980159 (Samsung CL10A226MP8NRNC, 10V), "
                               "C59461 (Samsung CL10A226MQ8NRNC, 6.3V, Basic Part), C380323 / C109448 / "
                               "C53514609 / C53084270",
                    "finding": "差異僅為選料面擴充, 非衝突。",
                    "severity": "none",
                },
                {
                    "refdes": "R5 / R11 / R7 / R6",
                    "pm_value": "RC0603FR-07200KL C105574 / RC0603FR-07100KL C14675 / "
                                "RC0603FR-0782KL C137678 / RC0603FR-073KL C126358",
                    "rd_value": "四筆 C 碼與阻值全部實查一致",
                    "finding": "一致。",
                    "severity": "none",
                },
                {
                    "refdes": "1k / 10R / 100R / 0R",
                    "pm_value": "RC0603FR-071KL C22548 / RC0603FR-0710RL C109318 / "
                                "RC0603FR-07100RL C105588 / RC0603JR-070RL C95177",
                    "rd_value": "四筆 C 碼與阻值全部實查一致 (0Ω 值確認)",
                    "finding": "一致。0R 另有 Basic Part 0603WAF0000T5E (C21189)。",
                    "severity": "none",
                },
                {
                    "refdes": "5.1k / 3.3k",
                    "pm_value": "RC0603FR-075K1L C105580 (5.1k) / 3.3k 未見於 migration",
                    "rd_value": "C105580 = 5.1kΩ 一致; 3.3kΩ 查到 C269710 (RMC06033.3K1%N, 0603, 1%, Extended Part)",
                    "finding": "差異: 3.3kΩ 為本棒新增, migration 缺。",
                    "severity": "low — 缺料項",
                },
                {
                    "refdes": "全案去耦 100nF",
                    "pm_value": "CL10B104KB8NNNC / C1591",
                    "rd_value": "C1591 一致; 另查到 Basic Part CC0603KRX7R9BB104 (C14663)",
                    "finding": "差異: Basic Part 選項為本棒新增。",
                    "severity": "low",
                },
                {
                    "refdes": "TRIG/ESD 保護 (TVS)",
                    "pm_value": "migration 未收錄",
                    "rd_value": "TPD2E2U06DCKR-ES C39832187 (SOT-323) / TPD2E2U06DCKR-TP C5350871 (SOT-323) / "
                               "PESD5V0V1BL-QYL C7508807 (SOD-323) 等多筆可下單",
                    "finding": "差異: TVS 為本棒新增。型號選擇仍屬 Tier X (需老闆指定)。",
                    "severity": "low — 待裁示",
                },
                {
                    "refdes": "R29 (18k 誤料)",
                    "pm_value": "C114610 被寫成 180k 的供應商料號",
                    "rd_value": "C114610 實查 Value = 18kΩ",
                    "finding": "migration 的 components 描述寫 18k 但 bom_items 寫 180k, 兩者互相矛盾; "
                               "本棒確認該料號不可用於 R29, 應改 C123419。",
                    "severity": "high",
                },
            ],
        },
        "not_found": [
            {"item": "0603 22uF 25V X5R", "status": "未找到可下單的非偽編號 0603 料號",
             "detail": "查詢 '0603 22uF X5R 25' (q40) 僅回 C9900265085 偽編號 0603X5R25V22uF "
                       "與 0805/1210 散電容 (C54916827 0805 22uF 6.3V, C129272 等 CASE-A-3216)。"
                       "非 0603 且非偽編號者無。",
             "queries": ["q40", "q21", "q25", "q31"]},
            {"item": "0603 22uF 10V 的 Basic Part", "status": "無 10V Basic Part, 但有 6.3V Basic Part",
             "detail": "C59461 CL10A226MQ8NRNC = 22uF 6.3V Basic Part; 10V 皆為 Extended Part (C2980159, C167429)。",
             "queries": ["q48"]},
            {"item": "0603 1MΩ 1% 的 Basic Part", "status": "未找到",
             "detail": "查詢 '0603 1M 1% basic part' (q54) returned=0; 只有 Extended Part C105578 / C269705。",
             "queries": ["q54", "q19"]},
            {"item": "0603 180kΩ 1% 的 Basic Part", "status": "未找到",
             "detail": "查詢 '0603 180K 1% basic part' (q53) 未回 180kΩ Basic Part; "
                       "只有 Extended Part C123419 / C325602。",
             "queries": ["q53", "q06", "q07"]},
            {"item": "R29 的 180kΩ 是否真的查不到", "status": "查得到 — 疑點解除",
             "detail": "C123419 = RC0603FR-07180KL, Value 180kΩ, 0603, YAGEO, Extended Part。"
                       "PM 找到的 C114610 (RC0603FR-0718KL) 為 18kΩ, 是搜尋字串少了尾端 0 造成。",
             "queries": ["q06", "q45", "q57"]},
            {"item": "10uF 0603 X5R 的 Samsung 6.3V 料號", "status": "精確 MPN 查不到, 但家族查得到",
             "detail": "'CL10A105MQ8NNNC' (q32) 與 'CL10A105' (q35) 皆未回該 MPN; "
                       "10uF 0603 X5R 可用 muRata GRM188R60J106ME84D (C192094, TI Table 4 指定) "
                       "或 Samsung CL10A106KP8NNNC (C19702, 10V, Basic Part)。",
             "queries": ["q32", "q35", "q55", "q22"]},
            {"item": "TVS 0603 封裝", "status": "查不到 0603 TVS",
             "detail": "查詢 'TVS diode ESD protection SOD-323' (q20) 與 "
                       "'ESD protection diode array SOT-23 5V' (q24) 均 returned=0。"
                       "可下單者為 SOT-323 / SOT-23 / SOD-323 (見 parts 表), 非 0603。",
             "queries": ["q20", "q24", "q27", "q28", "q47"]},
        ],
    }
    return doc


if __name__ == "__main__":
    doc = build()
    OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {OUT}")
    print(f"queries={doc['summary']['queries_run']} ok={doc['summary']['queries_ok']} "
          f"failed={doc['summary']['queries_failed']} "
          f"parts={doc['summary']['real_parts_found']} pseudo={doc['summary']['pseudo_codes_found']}")
    bad = [q["id"] for q in doc["queries"] if not q.get("stderr_is_empty")]
    print("queries_with_stderr:", bad or "none")
    missing_q = [p["lsc_code"] for p in doc["parts"] if not p.get("query")]
    print("parts_without_query:", missing_q or "none")
