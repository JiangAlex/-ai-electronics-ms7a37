#!/usr/bin/env python3
"""Teacher helper: build d4 args (pin -> net from the answer key) for the placed parts."""
import json, sys
D = "/home/alex_chiang/ai-electronics/training/ws-esp32s3-lcd28/"
parts = json.load(open(sys.argv[1]))["value"]
key = json.load(open(D + "reference/answer_key.json"))
POWER = {"VCC", "3V3", "BAT", "USB_5V", "5V_PCM", "VDD_SPI", "VLED+", "VDD3V3"}
GROUND = {"GND", "GGND"}
conns = []
for p in parts:
    for q in p["pins"]:
        pin = f"{p['ref']}-{q['num']}"; net = key["pin_to_net"][pin]
        if net.startswith("Net") and len(key["nets"][net]) == 1: continue   # NC pin
        flag = "Power" if net in POWER else "Ground" if net in GROUND else None
        conns.append({"pin": pin, "net": net, **({"flag": flag} if flag else {})})
json.dump({"parts": parts, "conns": conns}, open(sys.argv[2], "w"))
print(len(conns), "connections")
