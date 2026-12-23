"""Shared look of every picture on the profile: colours, font and small helpers."""
import json
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

BG, PANEL, INK, DIM = "#0b0718", "#1a1130", "#fdf6ff", "#b9aecb"
# The "magma" colour scale that spectrograms are usually drawn in, quiet to loud.
MAGMA = ["#221446", "#4f127b", "#812581", "#b5367a", "#e55064", "#fb8761", "#fec287", "#fcfdbf"]
HOT, GOLD = "#fb8761", "#fec287"

# Headings are drawn as outlines, so they look the same on every device.
FONT = json.loads((ROOT / "assets" / "unbounded.json").read_text(encoding="utf-8"))
SANS = "-apple-system,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,'SF Mono',Consolas,'Liberation Mono',monospace"


def text(x, y, content, size, fill=INK, font="s", extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" class="{font}" {extra}>{escape(content)}</text>'


def heading(x, y, content, size, fill=INK, center=False):
    scale = size / FONT["unitsPerEm"]
    glyphs = [FONT["glyphs"].get(ch, FONT["glyphs"]["?"]) for ch in content]
    if center:
        x -= sum(advance for advance, _ in glyphs) * scale / 2
    out, at = "", 0
    for advance, path in glyphs:
        if path:
            out += f'<path transform="translate({at} 0)" d="{path}"/>'
        at += advance
    return f'<g transform="translate({x:.1f} {y}) scale({scale:.5f} -{scale:.5f})" fill="{fill}">{out}</g>'


def document(width, height, label, body, css="", radius=18, bg=BG):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
        f'role="img" aria-label="{escape(label)}"><style>'
        f".s{{font-family:{SANS}}}.m{{font-family:{MONO}}}{css}"
        "@media(prefers-reduced-motion:reduce){*{animation:none!important}}</style>"
        f'<clipPath id="r"><rect width="{width}" height="{height}" rx="{radius}"/></clipPath>'
        f'<g clip-path="url(#r)"><rect width="{width}" height="{height}" fill="{bg}"/>{body}</g></svg>\n'
    )


def save(name, content):
    path = ROOT / name
    path.parent.mkdir(exist_ok=True)
    path.write_text(content, encoding="utf-8")
