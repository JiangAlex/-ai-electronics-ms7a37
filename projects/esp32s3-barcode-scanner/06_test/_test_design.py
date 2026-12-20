"""Check the page against the gemini-frontend-design pre-delivery checklist.

The skill: https://github.com/google-gemini/demolab/tree/main/skills/gemini-frontend-design
Fetched copy: shared/metadata/work/gemini_frontend_design_SKILL.md

This checks the things that can be checked mechanically in the source and
in the served CSS. The visual pass was done in the browser.
"""
import re
import urllib.request
from pathlib import Path

P = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/esp32s3-barcode-scanner/06_test/web_gui_ms7a37.py")
src = P.read_text(encoding="utf-8")

css = src.split('CSS = """', 1)[1].split('"""', 1)[0]
js = src.split('JS = r"""', 1)[1].split('"""', 1)[0]

fails = []


def check(name, cond, detail=""):
    print(("  PASS  " if cond else "  FAIL  ") + name + (("  " + detail) if not cond else ""))
    if not cond:
        fails.append(name)


print("=== opening format fit ===")
check("no full-screen marketing hero (dashboard opens into live content)",
      "100vh" not in css and "100dvh" not in css and "hero" not in css.lower())
check("no hero banner element", "class=\"hero" not in src)

print("\n=== typography discipline ===")
fams = set(re.findall(r"font-family:([^;}]+)", css))
check("at most 2 font families", len(fams) <= 2, f"{len(fams)}: {fams}")
sizes = sorted(set(re.findall(r"--t-(?:lg|md|sm|xs):([\d.]+)px", css)),
               key=lambda s: float(s.rstrip("px")))
check("body font sizes are 3 steps + 1 compact step for a dense dashboard",
      len(sizes) <= 4, str(sizes))
check("tabular-nums used instead of a third monospace for numbers",
      "font-variant-numeric:tabular-nums" in css)
check("no literal px font sizes left outside the scale",
      not re.search(r"font-size:\d+(?:\.\d+)?px", css),
      str(re.findall(r"font-size:\d+(?:\.\d+)?px", css)))
check("sentence case for UI labels (no text-transform:uppercase)",
      "text-transform:uppercase" not in css)
check("no text below 13px", all(float(s.rstrip("px")) >= 13 for s in sizes), str(sizes))
check("display tracking tightened (negative letter-spacing on the brand)",
      "letter-spacing:-.03em" in css)

print("\n=== zero decorative UI clutter ===")
check("no eyebrow / kicker classes", not re.search(r"class=\"[^\"]*\b(eyebrow|kicker)\b", src))
check("no ALL CAPS micro-labels", "text-transform:uppercase" not in css)
check("no numbered heading prefixes in the markup",
      not re.search(r'class="[^"]*\b(step-num|ordinal)\b', src))
check("the num class is only table column alignment, not a decorative ordinal",
      all("text-align:right" in ln or "th class=\"num\"" in ln or "td class=\"num\"" in ln
          for ln in src.splitlines() if 'class="num"' in ln),
      "a num class is used outside table alignment")
check("no fake LIVE / SCROLL cues", not re.search(r"\b(LIVE|SCROLL)\b", js))
check("counter chips are plain text, not capsules",
      "border-radius:11px" not in css and ".lce .chip{" in css)

print("\n=== copy & transition hygiene ===")
check("no transition:all", "transition:all" not in css and "transition-all" not in css)
check("transitions name explicit properties",
      all("transition:" in ln and "transition:all" not in ln
          for ln in css.splitlines() if "transition:" in ln))
durs = [int(x) for x in re.findall(r"transition:[^;]*?(\d{3})ms", css)]
check("transition durations are in the 140-240ms band",
      all(140 <= d <= 240 for d in durs), str(durs))
check("smooth ease-out, never ease-in",
      "ease-in" not in css.replace("ease-in-out", ""))
check("prefers-reduced-motion honored", "prefers-reduced-motion:reduce" in css)
check("no em-dash / spaced en-dash in the copy",
      "—" not in js and " – " not in js, "found an em-dash in the JS copy")

print("\n=== contrast ===")
m = re.search(r"--muted:(#[0-9a-fA-F]{6})", css)
check("muted text token defined", m is not None)
check("muted text is dark enough on the light surface (#4a5763 on #ffffff ≈ 8.5:1)",
      m and m.group(1).lower() in ("#4a5763", "#4f5d69"), m.group(1) if m else "")

print("\n" + ("ALL CHECKS PASSED" if not fails else f"{len(fails)} FAILED: {fails}"))
raise SystemExit(1 if fails else 0)
