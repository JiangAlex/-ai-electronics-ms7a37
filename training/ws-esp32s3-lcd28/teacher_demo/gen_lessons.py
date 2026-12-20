#!/usr/bin/env python3
"""Kiro teacher tool (2026-12-11): generate lessons 4-13 for the Waveshare course.

Inputs : ../reference/answer_key.json, probe/pins.json (pins of every part code, placed at rot 0
         by the probe run), probe/codes.json (probe placement order -> anchor positions).
Outputs: ../reference/pin_map.json  (EasyEDA pin -> Waveshare pin, for grade.py)
         ../lessons/args/lessonNN_partK.json  (exact block_build.js args; page uuid filled in)
         probe/plan.json  (per lesson: refs, codes, positions, rot, nc, notes)
Run again after changing PARTS / LESSONS; it never touches EasyEDA.
"""
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
COURSE = HERE.parent
KEY = json.loads((COURSE / "reference" / "answer_key.json").read_text())
PINS = json.loads((HERE / "probe" / "pins.json").read_text())
CODES = json.loads((HERE / "probe" / "codes.json").read_text())
PAGE = "63f479142d597cdd"
POWER = ["3V3", "VCC", "USB_5V", "BAT", "5V_PCM", "VDD3V3", "VDD_SPI", "VLED+"]
GROUND = ["GND", "GGND"]
DONE = {"U4", "C8", "C11", "C9", "C10", "U2", "C7", "Key2", "Key3", "R20", "R21", "C28", "C29", "C30"}

R = {"0R": "C17168", "1K": "C11702", "100K": "C25741", "5.1K": "C25905", "2.2K": "C25879",
     "470R": "C25117", "22R": "C25092", "10R": "C25077", "2K": "C4109", "10K": "C25744",
     "3K": "C25784", "82K": "C4142", "200K": "C25764", "499R": "C4125"}
C = {"1uF": "C52923", "10uF": "C19702", "47uF": "C1880968", "100nF": "C307331", "NC": "C307331",
     "22pF": "C1555", "10pF": "C32949", "10nF": "C15195", "2.2uF": "C12530", "2.2nF": "C2171924"}
RV = dict(R1="10K", R2="100K", R3="0R", R4="5.1K", R5="200K", R6="3K", R7="82K", R8="0R", R9="1K",
          R10="5.1K", R11="100K", R12="10K", R13="0R", R14="0R", R15="499R", R16="22R", R17="22R", R18="0R",
          R19="1K", R22="10R", R23="10R", R24="10R", R25="10R", R26="0R", R27="0R", R28="2.2K",
          R29="100K", R30="10K", R31="10K", R32="10K", R33="10K", R34="10K", R35="10K", R36="10K",
          R37="0R", R38="0R", R39="0R", R40="0R", R41="0R", R42="0R", R43="10K", R44="10K", R45="10K",
          R46="1K", R47="1K", R48="10K", R49="470R", R50="1K", R51="470R", R54="1K", R55="2K")
CV = dict(C1="1uF", C2="1uF", C3="47uF", C4="10uF", C5="100nF", C6="100nF", C12="100nF", C13="100nF",
          C14="NC", C15="NC", C16="22pF", C17="10pF", C18="22pF", C19="1uF", C20="10pF", C21="100nF",
          C22="100nF", C23="10nF", C24="1uF", C25="100nF", C26="1uF", C27="10uF", C31="47uF",
          C32="100nF", C33="100nF", C34="100nF", C35="1uF", C36="10uF", C37="100nF", C38="100nF",
          C39="2.2uF", C40="100nF", C41="2.2uF", C42="2.2uF", C43="100nF", C44="10uF", C45="2.2nF",
          C46="2.2nF")
PARTS = {**{r: R[v] for r, v in RV.items()}, **{c: C[v] for c, v in CV.items()},
         "L1": "C354540", "L2": "C279820", "L3": "C5798802", "D2": "C191023", "D3": "C191023",
         "D4": "C191023", "D5": "C191023", "LED1": "C2286", "LED2": "C2286", "Q1": "C15127",
         "Q2": "C15127", "T2": "C2146", "T3": "C2146", "Key1": "C720477", "Y1": "C6256994",
         "Y2": "C47089401", "U1": "C3033061", "U3": "C2842151", "U5": "C2913194", "U6": "C404360",
         "U7": "C11147", "U8": "C2667024", "J1": "C2688769", "J2": "C2765186", "J3": "C434808",
         "J4": "C2838842", "J5": "C160390", "J6": "C160390", "J7": "C160388", "J8": "C160411",
         "R13": "C5047", "J9": "C2941233", "TF1": "C266613", "L4": "C262666", "L5": "C262655", "R53": "C5047"}
VALUE = {**RV, **CV, "R53": "10K pot", "R13": "0R 3-pad",
         **{d: "B5819WS" for d in ("D2", "D3", "D4", "D5")}, "LED1": "Red", "LED2": "Red",
         "Q1": "AO3401", "Q2": "AO3401", "T2": "8050", "T3": "8050", "Key1": "按鍵", "Y1": "32.768kHz",
         "Y2": "40MHz", "L1": "2.2uH", "L2": "24nH", "L3": "2nH", "U1": "ETA6098", "U3": "QMI8658C",
         "U5": "ESP32-S3R8", "U6": "PCF85063ATL", "U7": "APA2068KAI-TRG", "U8": "PCM5101APWR",
         "J1": "PH1.25 2P（電池）", "J2": "USB Type-C 16P", "J3": "U.FL IPEX", "J4": "CA-C03 陶瓷天線",
         "J5": "SH1.0 4P（I2C）", "J6": "SH1.0 4P（UART）", "J7": "SH1.0 2P（RTC 電池）",
         "J8": "SH1.0 12P", "J9": "1.25 4P（喇叭）", "TF1": "TF-110", "L4": "FPC 0.5mm 18P（LCD）",
         "L5": "FPC 0.5mm 6P（觸控）"}
# EasyEDA pin -> Waveshare pin where they differ (None = not in the official netlist)
PINMAP = {
    "C191023": {"1": "2", "2": "1"},                       # EasyEDA 1=K 2=A; Waveshare 1=A 2=K
    "C2286": {"1": "A", "2": "K"},
    "C11147": {"17": "0"},                                 # exposed pad
    "C2765186": {"A1B12": "A1/B12", "A4B9": "A4/B9", "B4A9": "A9/B4", "B1A12": "A12/B1",
                 "13": "MTB", "14": "MTB"},
    "C266613": {str(i): None for i in range(11, 19)},      # shell pads: tied to GND, not graded
    "C3033061": {"4": None},                               # NC pin
    "C160388": {"3": "0", "4": "0"}, "C160411": {"13": "0", "14": "0"},
    "C2688769": {"3": "0", "4": "0"}, "C2941233": {"5": "0", "6": "0"},
    "C262666": {"19": "0", "20": "0"}, "C262655": {"7": "0", "8": "0"},
}
EXTRA_NET = {("C266613", str(i)): "GND" for i in range(11, 19)}
SUBST = {"L3": "官方 2nH，用 1.6nH C5798802（接腳相同）", "C3": "47uF 用 0805 C1880968",
         "C31": "47uF 用 0805 C1880968", "J5": "官方 SH1.0 臥式，用直立 BM04B C160390（接腳相同）",
         "J6": "同 J5", "J7": "SH1.0-2P 用 BM02B C160388", "R53": "官方 10K 可變電阻，用 3362P C5047",
         "C14": "官方 NC，放 100nF 只為畫接線", "C15": "官方 NC，同 C14",
         "R43": "官方 NC/10K，放 10K", "R44": "同 R43", "R45": "同 R43",
         "R47": "官方 NC/1K，放 1K", "R50": "同 R47", "R54": "同 R47",
         "R13": "官方是 3 腳天線切換 0R（焊接選陶瓷天線或 IPEX），練習用 3 腳元件 C5047 代替，接腳 1/2/3 相同"}

LESSONS = [
    (4, "TF 卡", ["TF1", "R26", "R27", "R30", "R31", "R32", "R33", "R34", "R35", "R37", "R38", "R39",
                 "R40", "R41", "R42", "R43", "R44", "R45"]),
    (5, "RTC", ["U6", "Y1", "C16", "C18", "C19", "D5", "J7"]),
    (6, "IMU 與 I2C 接頭", ["U3", "C12", "C13", "J5"]),
    (7, "Type-C", ["J2", "D3", "R4", "R10", "R28", "LED2", "C2"]),
    (8, "充電", ["U1", "C1", "C3", "C4", "L1", "LED1", "R6", "R7"]),
    (9, "電池開關", ["J1", "Q1", "Q2", "T2", "Key1", "D2", "D4", "R1", "R2", "R5", "R9", "R11", "R12",
                   "R29", "C5", "C6"]),
    (10, "LCD / 觸控 FPC、背光", ["L4", "L5", "T3", "R18", "R19", "R22", "R23", "R24", "R25"]),
    (11, "音訊", ["U8", "U7", "J9", "R3", "R8", "R36", "R46", "R47", "R48", "R49", "R50", "R51", "R53",
                "R54", "R55", "C31", "C32", "C33", "C34", "C35", "C36", "C37", "C38", "C39", "C40",
                "C41", "C42", "C43", "C44", "C45", "C46"]),
    (12, "ESP32-S3R8 主晶片", ["U5", "Y2", "J3", "J4", "L2", "L3", "C14", "C15", "C17", "C20", "C21",
                             "C22", "C23", "C24", "C25", "C26", "C27", "R13", "R14", "R15", "R16", "R17"]),
    (13, "對外接頭", ["J6", "J8"]),
]
MAX_PARTS_PER_CALL = 8


def rel_pins(code):
    i = CODES.index(code)
    ax, ay = 300 + (i % 9) * 400, -3000 - (i // 9) * 600
    out = {}
    for s in PINS[code]:
        num, rest = s.split(":", 1)
        xy = rest.rsplit("@", 1)[1]
        x, y = map(int, xy.split(","))
        out[num] = (x - ax, y - ay)
    return out


def rotate(v, rot):  # EasyEDA rot is clockwise with y up (checked in lessons 1-3)
    x, y = v
    return {0: (x, y), 90: (y, -x), 180: (-x, -y), 270: (-y, x)}[rot]


def ans_pin(code, pin):
    m = PINMAP.get(code, {})
    return m[pin] if pin in m else pin


def main():
    comps, p2n, nets = KEY["components"], KEY["pin_to_net"], KEY["nets"]
    todo = set(comps) - DONE - {"logo1"}
    assigned = [r for _, _, refs in LESSONS for r in refs]
    assert len(assigned) == len(set(assigned)), "ref in two lessons"
    assert set(assigned) == todo, (sorted(todo - set(assigned)), sorted(set(assigned) - todo))
    assert set(assigned) <= set(PARTS), sorted(set(assigned) - set(PARTS))

    pin_map, plan = {}, {}
    y_top = 2900
    (COURSE / "lessons" / "args").mkdir(parents=True, exist_ok=True)
    for no, title, refs in LESSONS:
        items = []
        for ref in refs:
            code = PARTS[ref]
            rp = rel_pins(code)
            want = {p.split("-", 1)[1] for p in comps[ref]}
            got = {ans_pin(code, p) for p in rp} - {None}
            assert want <= got, f"{ref} {code}: Waveshare pins {sorted(want - got)} missing on EasyEDA symbol"
            pmap = {p: ans_pin(code, p) for p in rp if ans_pin(code, p) != p}
            if pmap:
                pin_map[ref] = pmap
            pn, nc = {}, []
            for p in rp:
                a = ans_pin(code, p)
                if a is None:
                    if (code, p) in EXTRA_NET:
                        pn[p] = EXTRA_NET[(code, p)]
                    else:
                        nc.append(p)
                    continue
                net = p2n[f"{ref}-{a}"]
                if net.startswith("Net") and len(nets[net]) == 1:
                    nc.append(p)
                else:
                    pn[p] = net
            # rotation: 2-pin parts vertical (ground down / power up); others as drawn
            rot = 0
            if len(rp) == 2:
                (p1, v1), (p2, v2) = rp.items()
                n1, n2 = pn.get(p1), pn.get(p2)
                up = None
                if n1 in GROUND or n2 in POWER: up = p2
                if n2 in GROUND or n1 in POWER: up = p1
                if up is not None:
                    rot = next(r for r in (0, 90, 180, 270) if rotate(rp[up], r)[1] > 0)
            pts = {p: rotate(v, rot) for p, v in rp.items()}
            xs, ys = [v[0] for v in pts.values()], [v[1] for v in pts.values()]
            cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
            left = right = 0
            mnx, mxx = min(xs), max(xs)
            for p, (x, y) in pts.items():
                if p not in pn: continue
                w = 20 + 8 * len(pn[p]) + 10
                if mxx - mnx < 0.5 and len(pts) > 2:
                    if x < 0: left = max(left, w)
                    else: right = max(right, w)
                elif mxx - mnx > 0.5 and abs(x - mnx) < 0.5: left = max(left, w)
                elif mxx - mnx > 0.5 and abs(x - mxx) < 0.5: right = max(right, w)
            box = (min(xs) - left - 20, max(xs) + right + 20, min(ys) - 70, max(ys) + 70)
            items.append(dict(ref=ref, code=code, rot=rot, nets=pn, nc=nc, box=box))
        # row layout inside the lesson band
        x, row_top, row_h, placed = 300.0, y_top, 0.0, []
        for it in items:
            bx0, bx1, by0, by1 = it["box"]
            w, h = bx1 - bx0, by1 - by0
            if x + w > 6200 and x > 300:
                x, row_top, row_h = 300.0, row_top - row_h - 60, 0.0
            ax, ay = x - bx0, row_top - by1
            it["x"], it["y"] = int(round(ax / 10) * 10), int(round(ay / 10) * 10)
            x += w + 60
            row_h = max(row_h, h)
            placed.append(it)
        band = (300, row_top - row_h, 6300, y_top)
        y_top = int(row_top - row_h - 150)
        calls = []
        for k in range(0, len(placed), MAX_PARTS_PER_CALL):
            chunk = placed[k:k + MAX_PARTS_PER_CALL]
            args = {"page": PAGE,
                    "parts": [{"ref": i["ref"], "code": i["code"], "x": i["x"], "y": i["y"], "rot": i["rot"]} for i in chunk],
                    "nets": {f"{i['ref']}-{p}": n for i in chunk for p, n in i["nets"].items()},
                    "power": POWER, "ground": GROUND,
                    "nc": [f"{i['ref']}-{p}" for i in chunk for p in i["nc"]]}
            f = COURSE / "lessons" / "args" / f"lesson{no:02d}_part{k // MAX_PARTS_PER_CALL + 1}.json"
            f.write_text(json.dumps(args, ensure_ascii=False), encoding="utf-8")
            # code file with the args built in: the student passes only {"page": "<pageUuid>"}
            src = (COURSE / "tools" / "block_build.js").read_text(encoding="utf-8")
            head = "const A = __CLI__.args;"
            assert src.count(head) == 1
            embed = dict(args)
            embed.pop("page")
            code = src.replace(head, "const A = Object.assign(" + json.dumps(embed, ensure_ascii=False)
                               + ", __CLI__.args || {});\nif (!A.page) throw new Error(\"args.page is required\");")
            code = f"// GENERATED by teacher_demo/gen_lessons.py from tools/block_build.js — lesson {no} part {k // MAX_PARTS_PER_CALL + 1}. Do not edit.\n" + code
            cf = COURSE / "lessons" / "code" / f"lesson{no:02d}_part{k // MAX_PARTS_PER_CALL + 1}.js"
            cf.parent.mkdir(exist_ok=True)
            cf.write_text(code, encoding="utf-8")
            calls.append(cf.name)
        plan[no] = {"title": title, "refs": refs, "calls": calls,
                    "region": [int(band[0]), int(band[1]), int(band[2]), int(band[3])],
                    "parts": [{k: i[k] for k in ("ref", "code", "x", "y", "rot")} | {"value": VALUE.get(i["ref"], ""), "note": SUBST.get(i["ref"], "")} for i in placed]}
    (COURSE / "reference" / "pin_map.json").write_text(json.dumps(pin_map, ensure_ascii=False, indent=1), encoding="utf-8")
    (HERE / "probe" / "plan.json").write_text(json.dumps(plan, ensure_ascii=False, indent=1), encoding="utf-8")
    for no, p in plan.items():
        write_lesson(no, p)
        print(no, p["title"], len(p["refs"]), "parts", p["calls"], "region", p["region"])


ABOUT = {
    4: "TF（microSD）卡座 TF1，SD 的 6 條訊號經 0R 串接（R26、R27、R37、R39、R41）接到 ESP32-S3，R30–R35 10K 上拉到 3V3；R38、R40、R42、R43–R45 是與 LCD 共用腳位的選配電阻。",
    5: "RTC 時鐘 U6 PCF85063ATL，Y1 32.768kHz 晶振與 C16、C18 負載電容；D5 讓 3V3 給 RTC 供電，J7 接備用電池，C19 去耦。INT 接 IO9，I2C 與 IMU 共用。",
    6: "六軸 IMU U3 QMI8658C 接 I2C（IMU_SCL / IMU_SDA），C12、C13 去耦；J5 是 SH1.0 4P I2C 對外接頭。",
    7: "USB-C 接頭 J2：VBUS 經 D3（B5819WS）給 VCC，CC1 / CC2 各接 5.1K（R4、R10）下拉，D+ / D− 接到 U_P / U_N；LED2 + R28 是 USB 電源指示燈，C2 濾波。",
    8: "鋰電池充電 U1 ETA6098：USB_5V 進、BAT 出，L1 2.2uH 是開關電感，R7 設定充電電流，LED1 + R6 是充電指示燈，C1、C3、C4 濾波。",
    9: "電池接頭 J1 與電源開關：Key1 長按開機，Q1、Q2（AO3401）控制電池或 USB 供電到 VCC，D2 讓 IO6 讀按鍵狀態，T2（8050）由 BAT_CONTROL 經 R9 鎖住電源；R5、R11 分壓量電池電壓（BAT_ADC），C5、C6 濾波。",
    10: "LCD 排線 L4（18P）與觸控排線 L5（6P）：LCD SPI 與控制腳、觸控 I2C；背光 VLED+ 由 R18（0R）從 3V3 接入，VLED− 由 T3（8050）開關（IO5 經 R19 控制），R22–R25 是背光電阻。",
    11: "音訊：U8 PCM5101A（I2S DAC）把 IO 的 I2S 轉成類比，U7 APA2068（喇叭功放）推 J9 喇叭接頭；5V_PCM 由 R8 從 VCC 引入，GGND 是音訊地，R53 是音量可變電阻。",
    12: "主晶片 U5 ESP32-S3R8：Y2 40MHz 晶振（C17、C20、L2）、天線匹配（J3 IPEX、J4 陶瓷天線、R13 切換、R14、C14、C15）、VDD3V3 經 L3 濾波、C21–C27 去耦、R16 / R17 是 USB D− / D+ 串接電阻、R15 是 TXD 串接電阻。",
    13: "對外接頭：J6 SH1.0 4P UART（TXD、RXD），J8 SH1.0 12P 擴充（USB、I2C、UART、GPIO15 / 18）。",
}


def write_lesson(no, p):
    rows = "\n".join(f"| {x['ref']} | {x['value']} | {x['code']} | ({x['x']}, {x['y']}) | {x['rot']} | {x['note']} |" for x in p["parts"])
    calls = "\n".join(f"   {i + 1}. `{{\"path\": \"invoke\", \"input\": {{\"session\": \"<sessionId>\", \"codeFile\": \"/home/alex_chiang/ai-electronics/training/ws-esp32s3-lcd28/lessons/code/{c}\", \"args\": {{\"page\": \"63f479142d597cdd\"}}, \"timeout\": 170000}}}}`"
                      for i, c in enumerate(p["calls"]))
    x1, y1, x2, y2 = p["region"]
    md = f"""# 第 {no} 課：{p['title']}

先複習 `lesson00_tools.md`（0.2 呼叫格式、0.6 完成標準、0.8 失敗規則）。第 1 課到第 {no - 1} 課已通過，那些區塊不要動。

## {no}.1 這塊電路在做什麼

{ABOUT[no]}

參考圖：`reference/ws_grid.png`（官方原理圖）。

## {no}.2 元件（老師已查料號、已在老師專案實測接腳與方向）

本課 {len(p['parts'])} 個元件，區域 x {x1}–{x2}、y {y1}–{y2}。

| 位號 | 值 | 料號 | 位置 | rot | 備註 |
|---|---|---|---|---|---|
{rows}

接線（每支腳接哪條網路、哪些腳空接）已經寫在老師的程式裡，依官方原理圖產生，老師已在老師專案逐腳驗證過。部分元件的 EasyEDA 腳號跟官方不同（例如 USB-C 的 A1B12、接頭固定腳、二極體 1/2 腳相反），老師批改時會換算，你不用處理。

## {no}.3 你要做的事

1. **開專案**（0.2「開練習專案」），記下 sessionId。
2. **`init_docs.js`**，確認 `pageUuid` 是 `63f479142d597cdd`。
3. **依序執行這 {len(p['calls'])} 個程式**（每個都要回傳 `mismatches: []` 才做下一個；不要改 args、不要自己加元件）：
{calls}
4. **檢查**：`check.js`（`{{"page": "63f479142d597cdd"}}`），確認 `shorted` = 0。網路只有一端的 `SHOWDANDLING` 在別的區塊畫好之前是正常的；其他警告要寫出來。
5. **關 session**，照第 0 課 0.6 回報（料號填上表即可）。

出現錯誤：照 0.8，同一個錯誤 2 次就停，回報錯誤代碼與原文。程式回 `designator did not stick` 或 `is already on the page` 時也停下回報，不要自己 clear_region。
"""
    (COURSE / "lessons" / f"lesson{no:02d}.md").write_text(md, encoding="utf-8")


if __name__ == "__main__":
    main()
