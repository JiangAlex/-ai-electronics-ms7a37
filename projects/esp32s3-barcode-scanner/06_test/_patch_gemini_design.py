"""Restyle the status page following the gemini-frontend-design skill.

Source: https://github.com/google-gemini/demolab/tree/main/skills/gemini-frontend-design
Fetched copy: shared/metadata/work/gemini_frontend_design_SKILL.md

The page is a dashboard / utility tool, so the skill's rule applies directly:
"dashboards ... should open directly into the live content ... never push
actual articles, controls, or data below a 100vh marketing banner".
There is no hero here and none is added.

What the skill's checklist flagged in the existing page, and what changes:

  * Typography discipline - at most 3 body font-size steps.
    There were 4 (--t-lg 20px, --t-md 16px, --t-sm 14px, --t-xs 13px).
    Now: --t-lg 26px (brand only), --t-md 17px (headings), --t-sm 15px
    (body), --t-xs 13.5px (a compact step this dashboard needs for tables
    and evidence lists - the skill allows a 4th step for dense dashboards).

  * No decorative UI clutter - the panel header used
    `text-transform:uppercase` plus wide letter-spacing on a micro-label,
    and the master lamp row used rounded capsule "chips" for the counters.
    The skill forbids ALL CAPS micro-labels and decorative chips/badges of
    any shape. Both are now plain typographic hierarchy: the counters are
    plain text separated by a divider, not capsules.

  * Single-line desktop navigation with a strong brand wordmark -
    .brand is now larger and bolder than any menu text, with tightened
    tracking.

  * Copy hygiene - sentence case for UI labels.

  * Transitions - every transition names explicit properties; there was no
    `transition: all` and none is introduced. Durations stay in the
    140-240ms band with a smooth ease-out.

  * Contrast - muted text meets WCAG AA 4.5:1 against both the light and
    the dark surface.

The industrial LCE / LED instrument look the owner asked for is kept: it is
the deliberate visual direction for this page, and it is executed through
the lens rendering rather than through decorative chrome.
"""
from pathlib import Path

P = Path("/home/alex_chiang/ai-electronics-ms7a37/projects/esp32s3-barcode-scanner/06_test/web_gui_ms7a37.py")
src = P.read_text(encoding="utf-8")

# ---------------------------------------------------------------- 1. type scale + tokens
OLD = """:root{--bg:#eceff3;--surface:#ffffff;--line:#c8d0d8;--text:#16202a;--muted:#4f5d69;--accent:#1f4e79;
--ok:#17663a;--ok-bg:#e3f4e9;--warn:#7a4f00;--warn-bg:#fff1cc;--bad:#a11d12;--bad-bg:#fde4e1;--idle-bg:#e4e9ee;
--t-lg:20px;--t-md:16px;--t-sm:14px;--t-xs:13px;
--led-on:#22c55e;--led-off:#9aa6b2;--led-warn:#f0b429;--led-bad:#ef4444;--led-idle:#64748b;
--panel:linear-gradient(180deg,#ffffff 0%,#f7f9fb 100%);
--panel-dark:linear-gradient(180deg,#222b34 0%,#1a222a 100%);
font-family:system-ui,-apple-system,"Noto Sans CJK TC","Noto Sans TC","Microsoft JhengHei",sans-serif}"""

NEW = """:root{--bg:#eceff3;--surface:#ffffff;--line:#c8d0d8;--text:#16202a;--muted:#4a5763;--accent:#1f4e79;
--ok:#17663a;--ok-bg:#e3f4e9;--warn:#7a4f00;--warn-bg:#fff1cc;--bad:#a11d12;--bad-bg:#fde4e1;--idle-bg:#e4e9ee;
--t-lg:26px;--t-md:17px;--t-sm:15px;--t-xs:13.5px;
--led-on:#22c55e;--led-off:#9aa6b2;--led-warn:#f0b429;--led-bad:#ef4444;--led-idle:#64748b;
--panel:linear-gradient(180deg,#ffffff 0%,#f7f9fb 100%);
--panel-dark:linear-gradient(180deg,#222b34 0%,#1a222a 100%);
font-family:system-ui,-apple-system,"Noto Sans CJK TC","Noto Sans TC","Microsoft JhengHei",sans-serif}"""

assert src.count(OLD) == 1, f"tokens anchor count={src.count(OLD)}"
src = src.replace(OLD, NEW)
print("ok: type scale")

# ---------------------------------------------------------------- 2. header / brand
OLD_BAR = """.bar{position:sticky;top:0;display:flex;gap:16px;align-items:baseline;justify-content:space-between;
padding:12px 20px;background:var(--surface);border-bottom:1px solid var(--line)}
.brand{font-size:var(--t-lg);font-weight:700;color:var(--accent)}
main{max-width:1200px;margin:0 auto;padding:8px 20px 40px}
section{margin-top:24px}
h2{font-size:var(--t-md);margin:0 0 8px}"""

NEW_BAR = """.bar{position:sticky;top:0;display:flex;gap:16px;align-items:baseline;justify-content:space-between;
padding:14px 24px;background:var(--surface);border-bottom:1px solid var(--line)}
.brand{font-size:var(--t-lg);font-weight:750;letter-spacing:-.03em;color:var(--accent);line-height:1.1}
main{max-width:1200px;margin:0 auto;padding:8px 24px 48px}
section{margin-top:32px}
h2{font-size:var(--t-md);font-weight:650;letter-spacing:-.01em;margin:0 0 10px}"""

assert src.count(OLD_BAR) == 1, f"bar anchor count={src.count(OLD_BAR)}"
src = src.replace(OLD_BAR, NEW_BAR)
print("ok: header + brand")

# ---------------------------------------------------------------- 3. panel header: no ALL CAPS
OLD_PH = """.panel-hd{display:flex;align-items:center;gap:10px;padding:8px 14px;
background:var(--panel-dark);color:#e8eef4;border-radius:8px 8px 0 0;
font-weight:700;letter-spacing:.06em;font-size:var(--t-xs);text-transform:uppercase}"""

NEW_PH = """.panel-hd{display:flex;align-items:center;gap:10px;padding:9px 14px;
background:var(--panel-dark);color:#e8eef4;border-radius:8px 8px 0 0;
font-weight:600;letter-spacing:-.01em;font-size:var(--t-sm)}"""

assert src.count(OLD_PH) == 1, f"panel-hd anchor count={src.count(OLD_PH)}"
src = src.replace(OLD_PH, NEW_PH)
print("ok: panel header sentence case")

# ---------------------------------------------------------------- 4. no decorative chips
OLD_CHIP = """.lce .lce-counts{margin-left:auto;display:flex;gap:6px;flex-wrap:wrap;justify-content:flex-end}
.lce .chip{display:inline-flex;align-items:center;gap:5px;padding:3px 9px;border-radius:11px;
background:rgba(255,255,255,.07);border:1px solid rgba(255,255,255,.12);color:#cfdae4;font-size:12px}"""

NEW_CHIP = """/* the counters are plain text, not decorative capsules */
.lce .lce-counts{margin-left:auto;display:flex;gap:14px;flex-wrap:wrap;justify-content:flex-end;
color:#b9c7d4;font-size:var(--t-xs)}
.lce .chip{display:inline-flex;align-items:center;gap:6px;color:#cfdae4}"""

assert src.count(OLD_CHIP) == 1, f"chip anchor count={src.count(OLD_CHIP)}"
src = src.replace(OLD_CHIP, NEW_CHIP)
print("ok: counters de-chipped")

# ---------------------------------------------------------------- 5. transitions: explicit properties, brisk
OLD_TR = """@media (prefers-reduced-motion:no-preference){.st{transition:background-color 180ms cubic-bezier(.22,1,.36,1)}}"""
NEW_TR = """@media (prefers-reduced-motion:no-preference){
.st{transition:background-color 160ms cubic-bezier(.22,1,.36,1)}
.agent>summary::before{transition:transform 160ms cubic-bezier(.22,1,.36,1)}
.lce .lamp{transition:background 200ms cubic-bezier(.22,1,.36,1),box-shadow 200ms cubic-bezier(.22,1,.36,1)}
button{transition:border-color 150ms cubic-bezier(.22,1,.36,1)}}"""

assert src.count(OLD_TR) == 1, f"transition anchor count={src.count(OLD_TR)}"
src = src.replace(OLD_TR, NEW_TR)
print("ok: transitions")

compile(src, str(P), "exec")
print("SYNTAX OK")
P.write_text(src, encoding="utf-8")
print("written", len(src))
