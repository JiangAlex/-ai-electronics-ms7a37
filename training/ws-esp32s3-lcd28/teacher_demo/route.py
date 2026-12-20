#!/usr/bin/env python3
"""Kiro teacher tool (2026-12-11): wire one schematic block on a grid, for tools/draw.js.

Rules (so that nothing joins by accident in EasyEDA):
  * wires run horizontally / vertically on a 5-unit grid;
  * a wire never enters a part body, never touches another net's pin, never bends or ends on
    another net's wire; it may cross another net's straight wire at a right angle (EasyEDA does
    not join plain crossings);
  * every pin leaves its body straight out for one stub (20) before turning;
  * ground pins get their own ground symbol; each other power net gets one power symbol;
    nets that also exist outside the block get one net label; one-pin nets get stub + label.
Usage: route(spec) -> draw.js args.  spec = {parts:[{ref,code,x,y,rot}], nets:{pin:net}, nc:[pin],
       power:[...], ground:[...], external:[nets that leave the block]}
"""
import heapq
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
PINS = json.loads((HERE / "probe" / "pins.json").read_text())
CODES = json.loads((HERE / "probe" / "codes.json").read_text())
G = 5
STUB = 20
# parts drawn in lessons 1-3 (not in the probe run): offsets at rot 0 from those lessons
EXTRA = {
    "C427602": {"1": (-40, 10), "2": (-40, 0), "3": (-40, -10), "4": (40, -10), "5": (40, 10)},
    "C19702": {"1": (-20, 0), "2": (20, 0)},
    "C97521": {"1": (-50, 15), "2": (-50, 5), "3": (-50, -5), "4": (-50, -15), "5": (50, -15), "6": (50, -5), "7": (50, 5), "8": (50, 15)},
}
DIRV = {"left": (-1, 0), "right": (1, 0), "up": (0, 1), "down": (0, -1)}


def rel_pins(code):
    if code in EXTRA:
        return dict(EXTRA[code])
    i = CODES.index(code)
    ax, ay = 300 + (i % 9) * 400, -3000 - (i // 9) * 600
    out = {}
    for s in PINS[code]:
        num, rest = s.split(":", 1)
        x, y = map(int, rest.rsplit("@", 1)[1].split(","))
        out[num] = (x - ax, y - ay)
    return out


def rotate(v, rot):
    x, y = v
    return {0: (x, y), 90: (y, -x), 180: (-x, -y), 270: (-y, x)}[rot]


def pin_dirs(pts, ax, ay):
    """Same rule as block_build.js / draw.js."""
    xs, ys = [p[0] for p in pts.values()], [p[1] for p in pts.values()]
    mnx, mxx, mny, mxy = min(xs), max(xs), min(ys), max(ys)
    cx, cy = (mnx + mxx) / 2, (mny + mxy) / 2
    out = {}
    for n, (x, y) in pts.items():
        if mxx - mnx < 0.5 and len(pts) > 2: d = "left" if x < ax else "right"
        elif mxx - mnx > 0.5 and abs(x - mnx) < 0.5: d = "left"
        elif mxx - mnx > 0.5 and abs(x - mxx) < 0.5: d = "right"
        elif mxy - mny > 0.5 and abs(y - mxy) < 0.5: d = "up"
        elif mxy - mny > 0.5 and abs(y - mny) < 0.5: d = "down"
        else:
            dx, dy = x - cx, y - cy
            d = ("left" if dx < 0 else "right") if abs(dx) >= abs(dy) else ("up" if dy > 0 else "down")
        out[n] = d
    return out


class Router:
    def __init__(self, spec):
        self.spec = spec
        self.pins = {}      # "R1-1" -> (x, y, dir)
        self.body = set()   # blocked cells (part bodies, symbol graphics)
        self.pin_net = {}   # cell -> net of the pin there ("" for nc)
        self.wire = {}      # cell -> {"net", "dirs": set, "node": bool}
        self.paths, self.flags, self.labels = [], [], []
        for p in spec["parts"]:
            rp = {n: rotate(v, p["rot"]) for n, v in rel_pins(p["code"]).items()}
            pts = {n: (p["x"] + v[0], p["y"] + v[1]) for n, v in rp.items()}
            dirs = pin_dirs(pts, p["x"], p["y"])
            xs, ys = [v[0] for v in pts.values()], [v[1] for v in pts.values()]
            x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
            sides = set(dirs.values())
            if x1 - x0 < 0.5: x0, x1 = x0 - 10, x1 + 10
            if y1 - y0 < 0.5: y0, y1 = y0 - 10, y1 + 10
            if sides <= {"left", "right"}: y0, y1 = y0 - 10, y1 + 10
            if sides <= {"up", "down"}: x0, x1 = x0 - 10, x1 + 10
            if len(pts) > 2 and x1 - x0 < 25:   # one-column connector: body on the anchor side
                x0, x1 = min(x0, p["x"]), max(x1, p["x"] + 10)
            for cx in range(int(x0 // G), int(x1 // G) + 1):
                for cy in range(int(y0 // G), int(y1 // G) + 1):
                    self.body.add((cx * G, cy * G))
            for n, (x, y) in pts.items():
                key = f"{p['ref']}-{n}"
                self.pins[key] = (x, y, dirs[n])
                self.body.discard((x, y))
                self.pin_net[(x, y)] = spec["nets"].get(key, "")
        # reserve every connected pin's stub for its own net (nobody else may route there)
        self.reserved = {}
        for key, (x, y, d) in self.pins.items():
            net = spec["nets"].get(key)
            if not net: continue
            dx, dy = DIRV[d]
            for i in range(1, STUB // G + 2):
                self.reserved[(x + dx * G * i, y + dy * G * i)] = net
        allx = [v[0] for v in self.pins.values()]; ally = [v[1] for v in self.pins.values()]
        self.box = (min(allx) - 150, max(allx) + 150, min(ally) - 150, max(ally) + 150)

    # ---- occupancy helpers
    def free_for(self, c, net):
        if not (self.box[0] <= c[0] <= self.box[1] and self.box[2] <= c[1] <= self.box[3]): return False
        if c in self.body: return False
        pn = self.pin_net.get(c)
        if pn is not None and pn != net: return False
        rv = self.reserved.get(c)
        if rv is not None and rv != net: return False
        return True

    def mark(self, pts, net):
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            o = "h" if ay == by else "v"
            n = max(abs(bx - ax), abs(by - ay)) // G
            sx, sy = (bx > ax) - (bx < ax), (by > ay) - (by < ay)
            for i in range(n + 1):
                c = (ax + sx * G * i, ay + sy * G * i)
                w = self.wire.setdefault(c, {"net": net, "dirs": set(), "node": False})
                w["dirs"].add(o)
                if i in (0, n): w["node"] = True
        self.paths.append({"net": net, "pts": [list(p) for p in pts]})

    def block_graphic(self, c, d, depth, half):
        """Cells under a flag / label symbol: nobody else may route there."""
        dx, dy = DIRV[d]
        for k in range(1, depth + 1):
            for s in range(-half, half + 1):
                x = c[0] + dx * G * k + (dy != 0) * s * G
                y = c[1] + dy * G * k + (dx != 0) * s * G
                self.body.add((x, y))

    # ---- search
    def search(self, net, starts, goal):
        """Dijkstra over (cell, dir). starts: [(cell, dir, path)]. goal(cell, dir) -> bool."""
        pq, seen, k = [], {}, 0
        for c, d, path in starts:
            heapq.heappush(pq, (0, k, c, d, path)); k += 1
        while pq:
            cost, _, c, d, path = heapq.heappop(pq)
            if seen.get((c, d), 1e9) <= cost: continue
            seen[(c, d)] = cost
            w = self.wire.get(c)
            crossing = w is not None and w["net"] != net
            if not crossing and len(path) > 1 and goal(c, d): return path
            for nd, (dx, dy) in DIRV.items():
                if d and (DIRV[d][0] == -dx and DIRV[d][1] == -dy): continue
                if crossing and nd != d: continue          # no turning on another net's wire
                n = (c[0] + dx * G, c[1] + dy * G)
                if not self.free_for(n, net): continue
                wn = self.wire.get(n)
                step = 1
                if wn is not None and wn["net"] != net:
                    o = "h" if dy == 0 else "v"
                    if wn["node"] or o in wn["dirs"] or len(wn["dirs"]) != 1: continue
                    step = 4
                if self.pin_net.get(n) == net and not goal(n, nd): continue
                bend = 6 if d and nd != d else 0
                heapq.heappush(pq, (cost + step + bend, k, n, nd, path + [n])); k += 1
        return None

    @staticmethod
    def simplify(path):
        out = [path[0]]
        for a, b, c in zip(path, path[1:], path[2:]):
            if (b[0] - a[0], b[1] - a[1]) and ((b[0] - a[0]) * (c[1] - b[1]) != (b[1] - a[1]) * (c[0] - b[0])):
                out.append(b)
        out.append(path[-1])
        return out

    def stub(self, key):
        x, y, d = self.pins[key]
        dx, dy = DIRV[d]
        return [(x, y)] + [(x + dx * G * i, y + dy * G * i) for i in range(1, STUB // G + 1)], d

    def stub_free(self, cells, net):
        return all(self.free_for(c, net) and (c not in self.wire or self.wire[c]["net"] == net) for c in cells[1:])

    # ---- one net
    def route_net(self, net, keys, kind):
        tree = set()
        if kind == "ground":
            for key in keys:
                cells, d = self.stub(key)
                if not self.stub_free(cells, net): raise RuntimeError(f"stub of {key} blocked")
                end = cells[-1]
                if d == "down" and self.flag_room(end, "down", net):
                    self.mark([cells[0], end], net); self.add_flag(end, "down", net, "Ground"); continue
                path = self.search(net, [(end, d, cells)], lambda c, dd: dd == "down" and self.flag_room(c, "down", net))
                if not path: raise RuntimeError(f"no ground path for {key}")
                pts = self.simplify(path); self.mark(pts, net); self.add_flag(pts[-1], "down", net, "Ground")
            return
        first = True
        for key in keys:
            cells, d = self.stub(key)
            if not self.stub_free(cells, net): raise RuntimeError(f"stub of {key} blocked")
            if first:
                self.mark([cells[0], cells[-1]], net); tree.update(cells[1:]); first = False; continue
            path = self.search(net, [(cells[-1], d, cells)], lambda c, dd: c in tree)
            if not path: raise RuntimeError(f"no path for {key} on {net}")
            pts = self.simplify(path); self.mark(pts, net); tree.update(path)
        if kind == "power":
            starts = [(c, None, [c]) for c in tree if c not in self.pin_net]
            path = self.search(net, starts, lambda c, dd: dd == "up" and self.flag_room(c, "up", net))
            if not path: raise RuntimeError(f"no room for the {net} flag")
            pts = self.simplify(path); self.mark(pts, net); self.add_flag(pts[-1], "up", net, "Power")
        elif kind == "label":
            starts = [(c, None, [c]) for c in tree if c not in self.pin_net]
            path = self.search(net, starts, lambda c, dd: dd in ("left", "right") and self.label_room(c, dd, net))
            if not path: raise RuntimeError(f"no room for the {net} label")
            pts = self.simplify(path); self.mark(pts, net); self.add_label(pts[-1], net)

    def flag_room(self, c, d, net):
        dx, dy = DIRV[d]
        if c in self.wire and self.wire[c]["net"] != net: return False
        for k in range(1, 5):
            for s in (-2, -1, 0, 1, 2):
                x, y = c[0] + dx * G * k + (dy != 0) * s * G, c[1] + dy * G * k + (dx != 0) * s * G
                if (x, y) in self.body or (x, y) in self.wire or (x, y) in self.pin_net: return False
        return True

    def label_room(self, c, d, net):
        if c in self.wire and self.wire[c]["net"] != net: return False
        for k in range(1, 3):
            x, y = c[0] + DIRV[d][0] * G * k, c[1]
            if (x, y) in self.body or (x, y) in self.wire or (x, y) in self.pin_net: return False
        return True

    def add_flag(self, c, d, net, kind):
        self.flags.append({"kind": kind, "net": net, "x": c[0], "y": c[1], "dir": d})
        self.block_graphic(c, d, 4, 2)

    def add_label(self, c, net):
        self.labels.append({"net": net, "x": c[0], "y": c[1]})
        self.block_graphic(c, "right", 2, 1)

    def run(self):
        s = self.spec
        by_net = {}
        for k, n in s["nets"].items():
            by_net.setdefault(n, []).append(k)
        order = sorted(by_net, key=lambda n: (n in s["ground"], -len(by_net[n])))
        for net in order:
            keys = by_net[net]
            if net in s["ground"]: kind = "ground"
            elif net in s["power"]: kind = "power"
            elif net in s.get("external", []) or len(keys) == 1: kind = "label"
            else: kind = "wire"
            self.route_net(net, keys, kind)
        named = set(s["power"]) | set(s["ground"])
        return {"parts": s["parts"],
                "wires": [{"net": p["net"], "named": p["net"] in named, "pts": p["pts"]} for p in self.paths],
                "flags": self.flags, "labels": self.labels, "nc": s.get("nc", []),
                "groups": by_net, "pinPos": {k: [v[0], v[1]] for k, v in self.pins.items()}}


def route(spec):
    return Router(spec).run()


if __name__ == "__main__":
    import sys
    spec = json.load(open(sys.argv[1]))
    print(json.dumps(route(spec), ensure_ascii=False))
