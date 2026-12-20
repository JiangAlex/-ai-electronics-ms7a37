"""Grid router for tools/scripts/sch_draw.py (Kiro 2026-12-11; moved from the Waveshare course).

Rules, so that nothing joins by accident in EasyEDA:
  * wires run horizontally / vertically on a 5-unit grid (SCH unit = 10 mil);
  * a wire never enters a part body, never touches another net's pin or its stub, never bends or
    ends on another net's wire; it may cross another net's straight wire at a right angle
    (EasyEDA does not join plain crossings);
  * every pin leaves its body straight out for one stub (20) before turning;
  * each ground pin gets its own ground symbol; each other power net gets one power symbol per
    group of nearby pins (2026-12-14: pins further apart than POWER_GROUP get their own symbol,
    same name = same net, instead of one long wire across the block);
    nets that also exist outside the block get one net label; one-pin nets get stub + label;
  * a net with no clean path falls back to stub + label on every pin (reported, still connected).
"""
import heapq
import math
import os

G = 5
STUB = 20
# 2026-12-14 (Redmine #155, G2 Z1 ran >150 s / 400 MB on one net): searches are A* with a
# node budget; over budget the net falls back to stub + label instead of searching forever.
SEARCH_MAX_POPS = int(os.environ.get("SCH_ROUTE_MAX_POPS", "150000"))
POWER_GROUP = int(os.environ.get("SCH_ROUTE_POWER_GROUP", "300"))  # SCH units


class SearchBudget(RuntimeError):
    """A single search used up SEARCH_MAX_POPS; the caller falls back to labels."""


def pin_dirs(pts, ax, ay):
    """Which way each pin leaves the body (same rule as the course block_build.js)."""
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


DIRV = {"left": (-1, 0), "right": (1, 0), "up": (0, 1), "down": (0, -1)}


class Router:
    def __init__(self, spec, pins, anchors):
        self.spec = spec
        self.pins = {}      # "R1-1" -> (x, y, dir)
        self.body = set()   # blocked cells (part bodies, symbol graphics)
        self.owner = {}     # blocked cell -> what blocks it (for error messages)
        self.pin_net = {}   # cell -> net of the pin there ("" for nc)
        self.wire = {}      # cell -> {"net", "dirs": set, "node": bool}
        self.paths, self.flags, self.labels = [], [], []
        for p in spec["parts"]:
            pts = {q["num"]: (round(q["x"] / G) * G, round(q["y"] / G) * G) for q in pins[p["ref"]]}
            ax, ay = anchors[p["ref"]]
            geo = [q for q in pins[p["ref"]] if q.get("side") and q.get("bbox")]
            if len(geo) == len(pins[p["ref"]]) and geo:
                # 2026-12-12: official geometry from SCH_SourcePin.getGeometry (side + body box)
                dirs = {q["num"]: q["side"] for q in geo}
                cells = set()
                for bx0, by0, bx1, by1 in {tuple(q["bbox"]) for q in geo}:   # one box per unit
                    cells |= {(cx * G, cy * G) for cx in range(math.floor(bx0 / G), math.ceil(bx1 / G) + 1)
                              for cy in range(math.floor(by0 / G), math.ceil(by1 / G) + 1)}
                # 2026-12-12: some symbols (e.g. J9 C2941233 mounting pads) put a pin end inside
                # their own body box; keep that pin's outward stub free of its own body
                for q in geo:
                    if not spec["nets"].get(f"{p['ref']}-{q['num']}"): continue   # nc: keep body
                    x, y = pts[q["num"]]
                    dx, dy = DIRV[q["side"]]
                    for i in range(1, STUB // G + 2):
                        cells.discard((x + dx * G * i, y + dy * G * i))
                for q in geo:   # the drawn pin line between the body edge and the pin end
                    x, y = pts[q["num"]]
                    dx, dy = DIRV[q["side"]]
                    for i in range(1, max(1, int(round((q.get("length") or 10) / G))) + 1):
                        cells.add((x - dx * G * i, y - dy * G * i))
                for c in cells:
                    self.body.add(c)
                    self.owner.setdefault(c, f"{p['ref']} 的本體")
                for n, (x, y) in pts.items():
                    key = f"{p['ref']}-{n}"
                    self.pins[key] = (x, y, dirs[n])
                    self.body.discard((x, y))
                    self.pin_net[(x, y)] = spec["nets"].get(key, "")
                continue
            dirs = pin_dirs(pts, ax, ay)
            xs, ys = [v[0] for v in pts.values()], [v[1] for v in pts.values()]
            x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
            sides = set(dirs.values())
            if x1 - x0 < 0.5: x0, x1 = x0 - 10, x1 + 10
            if y1 - y0 < 0.5: y0, y1 = y0 - 10, y1 + 10
            if sides <= {"left", "right"}: y0, y1 = y0 - 10, y1 + 10
            if sides <= {"up", "down"}: x0, x1 = x0 - 10, x1 + 10
            if len(pts) > 2 and x1 - x0 < 25:   # one-column connector: body on the anchor side
                x0, x1 = min(x0, ax), max(x1, ax + 10)
            for cx in range(int(x0 // G), int(x1 // G) + 1):
                for cy in range(int(y0 // G), int(y1 // G) + 1):
                    self.body.add((cx * G, cy * G))
                    self.owner.setdefault((cx * G, cy * G), f"{p['ref']} 的本體")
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

    def block_graphic(self, c, d, depth, half, what="符號"):
        """Cells under a flag / label symbol: nobody else may route there."""
        dx, dy = DIRV[d]
        for k in range(1, depth + 1):
            for s in range(-half, half + 1):
                x = c[0] + dx * G * k + (dy != 0) * s * G
                y = c[1] + dy * G * k + (dx != 0) * s * G
                self.body.add((x, y))
                self.owner.setdefault((x, y), what)

    # ---- search
    def search(self, net, starts, goal, min_len=2, target=None):
        """A* over (cell, dir). starts: [(cell, dir, path)] where path ends at cell.
        goal(cell, dir) -> bool. A goal only counts once the path has at least min_len cells.
        target: optional set of goal cells; its bounding box gives an admissible estimate.
        Parents are stored per state (no path copies); over SEARCH_MAX_POPS -> SearchBudget."""
        if target:
            xs = [c[0] for c in target]; ys = [c[1] for c in target]
            bx0, bx1, by0, by1 = min(xs), max(xs), min(ys), max(ys)

            def h(c):
                dx = bx0 - c[0] if c[0] < bx0 else (c[0] - bx1 if c[0] > bx1 else 0)
                dy = by0 - c[1] if c[1] < by0 else (c[1] - by1 if c[1] > by1 else 0)
                return (dx + dy) // G
        else:
            def h(c):
                return 0
        pq, seen, parent, depth0, k = [], {}, {}, {}, 0
        for si, (c, d, path) in enumerate(starts):
            heapq.heappush(pq, (h(c), 0, k, c, d, None, si, len(path))); k += 1
        pops = 0
        while pq:
            _, cost, _, c, d, par, si, depth = heapq.heappop(pq)
            key = (c, d)
            if key in seen and seen[key] <= cost: continue
            seen[key] = cost
            parent[key] = par
            depth0[key] = si
            pops += 1
            if pops > SEARCH_MAX_POPS:
                raise SearchBudget(f"{net} 的繞線搜尋超過上限（{SEARCH_MAX_POPS} 步）")
            w = self.wire.get(c)
            crossing = w is not None and w["net"] != net
            if not crossing and depth >= min_len and goal(c, d):
                cells, kk = [], key
                while kk is not None:
                    cells.append(kk[0]); kk = parent[kk]
                cells.reverse()
                return list(starts[si][2][:-1]) + cells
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
                g2 = cost + step + bend
                if seen.get((n, nd), 1e18) <= g2: continue
                heapq.heappush(pq, (g2 + h(n), g2, k, n, nd, key, si, depth + 1)); k += 1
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

    def blocker(self, cells, net):
        for c in cells[1:]:
            if c in self.body: return self.owner.get(c, "元件本體")
            if self.pin_net.get(c, net) != net: return f"網路 {self.pin_net[c] or '（NC 腳）'} 的引腳"
            if self.reserved.get(c, net) != net: return f"網路 {self.reserved[c]} 的引腳出線區"
            w = self.wire.get(c)
            if w and w["net"] != net: return f"網路 {w['net']} 的線"
            if not (self.box[0] <= c[0] <= self.box[1] and self.box[2] <= c[1] <= self.box[3]): return "區塊範圍外"
        return "?"

    # ---- one net
    def route_net(self, net, keys, kind):
        tree = set()
        if kind == "ground":
            for key in keys:
                cells, d = self.stub(key)
                if not self.stub_free(cells, net): raise RuntimeError(f"{key} 的引腳前方被「{self.blocker(cells, net)}」擋住")
                end = cells[-1]
                if d == "down" and self.flag_room(end, "down", net):
                    self.mark([cells[0], end], net); self.add_flag(end, "down", net, "Ground"); continue
                path = self.search(net, [(end, d, cells)], lambda c, dd: dd == "down" and self.flag_room(c, "down", net))
                if not path: raise RuntimeError(f"no ground path for {key}")
                pts = self.simplify(path); self.mark(pts, net); self.add_flag(pts[-1], "down", net, "Ground")
            return
        if kind == "label" and len(keys) == 1:
            # one-pin net: label right on the stub end (cannot be a junction there)
            cells, d = self.stub(keys[0])
            if not self.stub_free(cells, net): raise RuntimeError(f"{keys[0]} 的引腳前方被「{self.blocker(cells, net)}」擋住")
            self.mark([cells[0], cells[-1]], net); self.add_label(cells[-1], net)
            return
        # 2026-12-14: power nets are drawn as one tree per group of nearby pins, each with its
        # own power symbol (same name = same net), instead of one long wire across the block
        groups = self.power_groups(keys) if kind == "power" else [keys]
        for gkeys in groups:
            self.route_tree(net, gkeys, kind)

    def power_groups(self, keys):
        """Single-linkage groups of pins closer than POWER_GROUP (Manhattan)."""
        pos = {k: self.pins[k][:2] for k in keys}
        left, groups = list(keys), []
        while left:
            grp = [left.pop(0)]
            changed = True
            while changed:
                changed = False
                for k in list(left):
                    if any(abs(pos[k][0] - pos[g][0]) + abs(pos[k][1] - pos[g][1]) <= POWER_GROUP for g in grp):
                        grp.append(k); left.remove(k); changed = True
            groups.append(grp)
        return groups

    def route_tree(self, net, keys, kind):
        tree = set()
        first = True
        for key in keys:
            cells, d = self.stub(key)
            if not self.stub_free(cells, net): raise RuntimeError(f"{key} 的引腳前方被「{self.blocker(cells, net)}」擋住")
            if first:
                self.mark([cells[0], cells[-1]], net); tree.update(cells[1:]); first = False; continue
            path = self.search(net, [(cells[-1], d, cells)], lambda c, dd: c in tree, target=tree)
            if not path: raise RuntimeError(f"no path for {key} on {net}")
            pts = self.simplify(path); self.mark(pts, net); tree.update(path)
        # 2026-12-11: flags and labels hang off a plain wire cell (not a junction dot, bend or pin)
        # through a lead of at least 20, so their text does not sit on a junction
        def plain(c):
            w = self.wire.get(c)
            return c not in self.pin_net and not (w and w["node"])
        lead = STUB // G + 1
        if kind == "power":
            starts = [(c, None, [c]) for c in tree if plain(c)] or [(c, None, [c]) for c in tree if c not in self.pin_net]
            path = self.search(net, starts, lambda c, dd: dd == "up" and self.flag_room(c, "up", net), min_len=lead)
            if not path:
                path = self.search(net, starts, lambda c, dd: dd == "up" and self.flag_room(c, "up", net))
            if not path: raise RuntimeError(f"no room for the {net} flag")
            pts = self.simplify(path); self.mark(pts, net); self.add_flag(pts[-1], "up", net, "Power")
        elif kind == "label":
            starts = [(c, None, [c]) for c in tree if plain(c)] or [(c, None, [c]) for c in tree if c not in self.pin_net]
            goal = lambda c, dd, _n=net: dd in ("left", "right") and self.label_room(c, dd, _n)
            path = self.search(net, starts, goal, min_len=lead) or self.search(net, starts, goal)
            if not path: raise RuntimeError(f"no room for the {net} label")
            pts = self.simplify(path); self.mark(pts, net); self.add_label(pts[-1], net)

    def stub_only(self, net, keys, kind):
        """Fallback when the router finds no clean path: a stub on every pin, ending in a label
        (or a power / ground symbol). Same name = same net, so it is still connected."""
        for key in keys:
            cells, d = self.stub(key)
            if not self.stub_free(cells, net): raise RuntimeError(f"{key} 的引腳前方被「{self.blocker(cells, net)}」擋住，連標籤都放不下：把它拉開（引腳前方要留 ≥ 25 的空間）")
            self.mark([cells[0], cells[-1]], net)
            if kind == "ground": self.add_flag(cells[-1], d, net, "Ground")
            elif kind == "power": self.add_flag(cells[-1], d, net, "Power")
            else: self.add_label(cells[-1], net)

    def taken(self, c, net):
        """True if c is used by anything that is not this net (body, symbol, pin, stub, wire)."""
        if c in self.body: return True
        if self.pin_net.get(c, net) != net: return True
        if self.reserved.get(c, net) != net: return True
        w = self.wire.get(c)
        return bool(w and w["net"] != net)

    def flag_room(self, c, d, net):
        dx, dy = DIRV[d]
        if self.taken(c, net): return False
        for k in range(1, 5):
            for s in (-2, -1, 0, 1, 2):
                x, y = c[0] + dx * G * k + (dy != 0) * s * G, c[1] + dy * G * k + (dx != 0) * s * G
                if (x, y) in self.body or (x, y) in self.wire or (x, y) in self.pin_net or (x, y) in self.reserved: return False
        return True

    def label_room(self, c, d, net):
        """The label's text area (same footprint add_label blocks) must be free of other nets."""
        if self.taken(c, net): return False
        for k in range(1, max(2, len(net)) + 1):
            for s in (-1, 0, 1):
                if self.taken((c[0] + G * k, c[1] + s * G), net): return False
        return True

    def add_flag(self, c, d, net, kind):
        self.flags.append({"kind": kind, "net": net, "x": c[0], "y": c[1], "dir": d})
        self.block_graphic(c, d, 4, 2, f"{net} 的{'地' if kind == 'Ground' else '電源'}符號")

    def add_label(self, c, net):
        self.labels.append({"net": net, "x": c[0], "y": c[1]})
        self.block_graphic(c, "right", max(2, len(net)), 1, f"{net} 的網路標籤")

    def run(self):
        s = self.spec
        by_net = {}
        for k, n in s["nets"].items():
            by_net.setdefault(n, []).append(k)
        order = sorted(by_net, key=lambda n: (n in s["ground"], -len(by_net[n])))
        self.fallback = []
        for net in order:
            keys = by_net[net]
            if net in s["ground"]: kind = "ground"
            elif net in s["power"]: kind = "power"
            elif net in s.get("external", []) or len(keys) == 1: kind = "label"
            else: kind = "wire"
            snap = (len(self.paths), len(self.flags), len(self.labels), dict(self.wire), set(self.body))
            try:
                self.route_net(net, keys, kind)
            except RuntimeError as e:
                self.paths, self.flags, self.labels = self.paths[:snap[0]], self.flags[:snap[1]], self.labels[:snap[2]]
                self.wire, self.body = snap[3], snap[4]
                self.stub_only(net, keys, kind)
                self.fallback.append({"net": net, "why": str(e)})
        return {"wires": [{"net": p["net"], "pts": p["pts"]} for p in self.paths],
                "flags": self.flags, "labels": self.labels, "nc": s.get("nc", []),
                "groups": by_net, "fallback": self.fallback, "box": self.box}


def route(spec, pins, anchors):
    return Router(spec, pins, anchors).run()


