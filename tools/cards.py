"""Monochrome card system for Samyak's LinkedIn/X visuals.

Matches samyak-jn.com: white and near-black only, IBM Plex Sans 400/600,
Plex Mono only for real commands and package names, square corners,
hairlines, one inverted black block per card for emphasis.

Cards are laid out at 540 x 675 CSS px and rendered at 2x (1080 x 1350).
"""
import html
from pathlib import Path

import os
FONTS = Path(os.environ.get("PLEX_FONTS", Path(__file__).resolve().parent.parent / "fonts"))
SANS = FONTS / "ibm-plex-sans-1.1.0/package/fonts/complete/woff2"
MONO = FONTS / "ibm-plex-mono-1.1.0/package/fonts/complete/woff2"

LIGHT = {"bg": "#ffffff", "surface": "#f2f2f2", "text": "#111111", "muted": "#555555", "line": "#dddddd"}
DARK = {"bg": "#101010", "surface": "#1b1b1b", "text": "#f0f0f0", "muted": "#b0b0b0", "line": "#2e2e2e"}


def font_faces(embed_local=True):
    if not embed_local or not (SANS / 'IBMPlexSans-Regular.woff2').exists():
        return ('<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=IBM+Plex+Mono:wght@400'
                '&family=IBM+Plex+Sans:wght@400;600&display=swap">')
    faces = []
    for fam, d, prefix in (("IBM Plex Sans", SANS, "IBMPlexSans"), ("IBM Plex Mono", MONO, "IBMPlexMono")):
        for w, name in ((400, "Regular"), (600, "SemiBold")):
            faces.append(f"@font-face{{font-family:'{fam}';font-weight:{w};"
                         f"src:url('file://{d}/{prefix}-{name}.woff2') format('woff2')}}")
    return "<style>" + "".join(faces) + "</style>"


BASE_CSS = """
:root{--bg:#ffffff;--surface:#f2f2f2;--text:#111111;--muted:#555555;--line:#dddddd}
html,body{margin:0;padding:0;background:var(--bg)}
.card{width:540px;height:675px;box-sizing:border-box;padding:40px;background:var(--bg);
  border:0.5px solid var(--line);position:relative;font-family:'IBM Plex Sans',system-ui,sans-serif;
  color:var(--text);font-variant-numeric:tabular-nums;overflow:hidden}
.ctx{font-size:13px;line-height:18px;color:var(--muted);margin:0 0 8px;font-weight:400}
h1{font-size:30px;line-height:34px;font-weight:600;margin:0 0 24px;letter-spacing:-0.3px}
.m{font-family:'IBM Plex Mono',ui-monospace,monospace;font-weight:400}
.block{background:var(--text);color:var(--bg);font-weight:600;padding:2px 6px}
.foot{position:absolute;left:40px;right:40px;bottom:30px;border-top:0.5px solid var(--line);
  padding-top:12px;font-size:12px;line-height:17px}
.foot b{display:block;font-weight:600}
.foot span{color:var(--muted)}
table{border-collapse:collapse;width:100%}
td{font-size:14px;line-height:18px;padding:9px 0;border-bottom:0.5px solid var(--line);vertical-align:top}
td.k{width:150px;color:var(--muted)}
tr.strong td.v{font-weight:600}
.close{font-size:15px;line-height:22px;margin:22px 0 0}
svg text{font-family:'IBM Plex Sans',system-ui,sans-serif}
"""

FOOTER = '<div class="foot"><b>Samyak Jain</b><span>samyak-jn.com</span></div>'


def page(body, embed_local=True, extra_css=""):
    return ("<!doctype html><html><head><meta charset='utf-8'>" + font_faces(embed_local) +
            f"<style>{BASE_CSS}{extra_css}</style></head><body>{body}</body></html>")


def rich(text):
    """Escape text, then turn `code` spans into Plex Mono."""
    parts = text.split("`")
    out = []
    for i, p in enumerate(parts):
        out.append(f'<span class="m">{html.escape(p)}</span>' if i % 2 else html.escape(p))
    return "".join(out)


def svg_rich(text, base_attrs=""):
    """Same for SVG: `code` becomes a Plex Mono tspan."""
    parts = text.split("`")
    out = []
    for i, p in enumerate(parts):
        if i % 2:
            out.append(f'<tspan font-family="IBM Plex Mono, monospace" font-weight="400">{html.escape(p)}</tspan>')
        else:
            out.append(html.escape(p))
    return "".join(out)


# ---------------------------------------------------------------- StatusCard
def status_card(context, headline, rows, closing="", embed_local=True):
    """rows: list of (key, value, kind) where kind in {None, 'strong', 'go'}."""
    trs = []
    for key, value, kind in rows:
        if kind == "go":
            v = f'<span class="block">{html.escape(value)}</span>'
        else:
            v = rich(value)
        cls = ' class="strong"' if kind == "strong" else ""
        trs.append(f'<tr{cls}><td class="k">{html.escape(key)}</td><td class="v">{v}</td></tr>')
    body = (f'<div class="card"><p class="ctx">{html.escape(context)}</p><h1>{rich(headline)}</h1>'
            f'<table>{"".join(trs)}</table>'
            + (f'<p class="close">{rich(closing)}</p>' if closing else "") + FOOTER + "</div>")
    return page(body, embed_local)


# ---------------------------------------------------------------- DiagramCard
def diagram_svg(steps, focus, box_w=200, box_h=40, gap=26, width=460):
    pitch = box_h + gap
    height = len(steps) * pitch - gap + 2
    parts = []
    for i, (label, notes) in enumerate(steps):
        y = i * pitch + 1
        is_focus = i == focus
        fill = "#111111" if is_focus else "#f2f2f2"
        stroke = "#111111" if is_focus else "#dddddd"
        tcol = "#ffffff" if is_focus else "#111111"
        parts.append(f'<g class="step" data-i="{i}" data-focus="{int(is_focus)}">'
                     f'<rect class="box" x="0.5" y="{y}" width="{box_w}" height="{box_h}" fill="{fill}" '
                     f'stroke="{stroke}" stroke-width="1"/>'
                     f'<text class="lbl" x="14" y="{y + 25}" font-size="15" font-weight="600" fill="{tcol}">'
                     f'{svg_rich(label)}</text>')
        ncol = "#111111" if is_focus else "#555555"
        nw = "600" if is_focus else "400"
        ny = y + 25 if len(notes) == 1 else y + 18
        for j, n in enumerate(notes):
            parts.append(f'<text class="note" x="{box_w + 14}" y="{ny + j * 15}" font-size="12" '
                         f'font-weight="{nw}" fill="{ncol}">{svg_rich(n)}</text>')
        if i < len(steps) - 1:
            x = box_w / 2
            y1, y2 = y + box_h, y + pitch - 1
            parts.append(f'<g class="arrow"><line x1="{x}" y1="{y1}" x2="{x}" y2="{y2 - 5}" stroke="#111111" '
                         f'stroke-width="1"/><path d="M{x - 4} {y2 - 6} L{x + 4} {y2 - 6} L{x} {y2} z" '
                         f'fill="#111111"/></g>')
        parts.append("</g>")
    return (f'<svg width="{width}" height="{height}" viewBox="0 0 {width} {height}" role="img">'
            + "".join(parts) + "</svg>")


def diagram_card(context, headline, steps, focus, embed_local=True, box_w=200):
    body = (f'<div class="card"><p class="ctx">{html.escape(context)}</p><h1>{rich(headline)}</h1>'
            + diagram_svg(steps, focus, box_w=box_w) + FOOTER + "</div>")
    return page(body, embed_local)


# ---------------------------------------------------------------- ReleaseCard
def release_card(context, headline, rows, footnote="", embed_local=True):
    """rows: list of dicts: label, note, lane ('side'|'main'|'future'), focus (bool).
    Drawn as a vertical release line, newest at the bottom."""
    pitch = 36
    top = 6
    n = len(rows)
    height = n * pitch + 4
    main_x, side_x = 26, 6
    parts = []
    ys = [top + i * pitch + 10 for i in range(n)]
    main_idx = [i for i, r in enumerate(rows) if r["lane"] == "main"]
    side_idx = [i for i, r in enumerate(rows) if r["lane"] == "side"]
    fut_idx = [i for i, r in enumerate(rows) if r["lane"] == "future"]
    # side lane: hairline, curving into the main lane at the first main row
    if side_idx and main_idx:
        s, m0 = side_idx[-1], main_idx[0]
        parts.append(f'<path d="M{side_x} {ys[side_idx[0]]} V{ys[s] + 8} C{side_x} {ys[m0] - 6} {main_x} '
                     f'{ys[s] + 14} {main_x} {ys[m0]}" fill="none" stroke="#111111" stroke-width="1"/>')
    if main_idx:
        parts.append(f'<line x1="{main_x}" y1="{ys[main_idx[0]]}" x2="{main_x}" y2="{ys[main_idx[-1]]}" '
                     f'stroke="#111111" stroke-width="1"/>')
    if fut_idx and main_idx:
        parts.append(f'<line x1="{main_x}" y1="{ys[main_idx[-1]]}" x2="{main_x}" y2="{ys[fut_idx[-1]]}" '
                     f'stroke="#dddddd" stroke-width="1"/>')
    for i, r in enumerate(rows):
        y = ys[i]
        x = side_x if r["lane"] == "side" else main_x
        if r["lane"] == "future":
            parts.append(f'<rect x="{x - 4}" y="{y - 4}" width="8" height="8" fill="#ffffff" stroke="#111111" '
                         f'stroke-width="1"/>')
        else:
            parts.append(f'<rect x="{x - 4}" y="{y - 4}" width="8" height="8" fill="#111111"/>')
        tx = 52
        if r.get("focus"):
            text = r["label"] + (f": {r['note']}" if r.get("note") else "")
            w = 14 + len(text) * 7.6
            parts.append(f'<rect x="{tx - 6}" y="{y - 13}" width="{w}" height="26" fill="#111111"/>'
                         f'<text x="{tx}" y="{y + 5}" font-size="14" font-weight="600" fill="#ffffff">'
                         f'{html.escape(text)}</text>')
        else:
            col = "#555555" if r["lane"] == "future" else "#111111"
            parts.append(f'<text x="{tx}" y="{y + 5}" font-size="14" font-weight="400" fill="{col}">'
                         f'{html.escape(r["label"])}'
                         + (f'<tspan fill="#555555" dx="8">{html.escape(r["note"])}</tspan>' if r.get("note") else "")
                         + "</text>")
    svg = (f'<svg width="460" height="{height}" viewBox="0 0 460 {height}" role="img">' + "".join(parts) + "</svg>")
    foot = (f'<p class="close" style="font-size:13px;line-height:19px;color:#555555;border-top:0.5px solid #dddddd;'
            f'padding-top:10px;margin-top:14px">{rich(footnote)}</p>') if footnote else ""
    body = (f'<div class="card"><p class="ctx">{html.escape(context)}</p><h1>{rich(headline)}</h1>'
            + svg + foot + FOOTER + "</div>")
    return page(body, embed_local)


# ---------------------------------------------------------------- end card (dark)
END_CARD_LINE = "I lead release engineering for Fedora."


def end_card_html():
    return (f'<div id="endcard" style="position:absolute;inset:0;background:#101010;color:#f0f0f0;'
            f'display:flex;flex-direction:column;justify-content:flex-end;padding:40px 40px 30px;box-sizing:border-box;'
            f'opacity:0;font-family:IBM Plex Sans,system-ui,sans-serif">'
            f'<div style="font-size:28px;line-height:32px;font-weight:600;margin-bottom:22px">{html.escape(END_CARD_LINE)}</div>'
            f'<div style="border-top:0.5px solid #2e2e2e;padding-top:12px;font-size:12px;line-height:17px">'
            f'<b style="display:block;font-weight:600">Samyak Jain</b><span style="color:#b0b0b0">samyak-jn.com</span>'
            f'</div></div>')
