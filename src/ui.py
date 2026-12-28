"""Drawing-sheet look: tile motifs, hero illustration and title block."""
import json
from base64 import b64encode
from math import cos, pi, sin
from pathlib import Path

import streamlit as st

ASSETS = Path(__file__).parent / "assets"
BLUE, MID, LIGHT, PAPER = "#0037FF", "#7C98FF", "#CBD7FF", "#F5F5F2"

MOTION = "@media (prefers-reduced-motion: reduce){*{animation:none!important}}"

LOGO = (
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" fill="none" stroke="#F5F5F2" stroke-width="5" stroke-linejoin="round" '
    'stroke-linecap="round"><style>path{stroke-dasharray:1;animation:d 1.2s ease-out backwards}'
    'path+path{animation-delay:.3s}@keyframes d{from{stroke-dashoffset:1}}' + MOTION + '</style><path pathLength="1" d="M32 8 53 20V44L32 56 11 44V20Z"/>'
    '<path pathLength="1" d="M11 20 32 32 53 20M32 32V56"/><circle cx="32" cy="32" r="5" fill="#0037FF"/></svg>'
)


def _tile(body: str) -> str:
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" preserveAspectRatio="none">{body}</svg>'


def _url(svg: str) -> str:
    # st.html strips inline <svg>, so drawings travel as CSS images
    return f"url(data:image/svg+xml;base64,{b64encode(svg.encode()).decode()})"


def _motifs() -> dict[str, str]:
    arcs = "".join(
        f'<circle cx="0" cy="64" r="{r}" fill="{c}"/>'
        for r, c in [(62, BLUE), (51, PAPER), (42, MID), (31, PAPER), (22, BLUE), (10, LIGHT)]
    )
    ribs = "".join(f'<path d="M{8 + i * 8} {60 - i * 8}q-1-14 6-24"/>' for i in range(6))
    hatch = "".join(f'<path d="M{x} 64 {x + 64} 0"/>' for x in range(-56, 64, 8))
    flutes = "".join(
        f'<rect x="{x}" width="{w}" height="64" fill="{c}"/>'
        for x, w, c in [(0, 6, BLUE), (10, 8, MID), (22, 12, LIGHT), (42, 8, MID), (54, 4, BLUE)]
    )
    return {
        "arcs": _tile(f'<rect width="64" height="64" fill="{LIGHT}"/>{arcs}'),
        "leaf": _tile(
            f'<rect width="64" height="64" fill="{PAPER}"/><path d="M0 64A64 64 0 0 1 64 0 64 64 0 0 1 0 64Z" fill="{BLUE}"/>'
            f'<g fill="none" stroke="{PAPER}" stroke-width="2"><path d="M4 60 60 4"/>{ribs}</g>'
        ),
        "cube": _tile(
            f'<rect width="64" height="64" fill="{LIGHT}"/><path d="M32 2 60 17 32 32 4 17Z" fill="{PAPER}"/>'
            f'<path d="M4 17 32 32V62L4 47Z" fill="{MID}"/><path d="M60 17 32 32V62L60 47Z" fill="{BLUE}"/>'
        ),
        "flutes": _tile(f'<rect width="64" height="64" fill="{PAPER}"/>{flutes}'),
        "graph": _tile(
            f'<rect width="64" height="64" fill="{BLUE}"/><path d="M0 0 32 20 64 0M32 20 18 46 0 64M18 46 48 48 32 20M48 48 64 64" '
            f'stroke="{LIGHT}" stroke-width="2" fill="none"/>'
            + "".join(f'<circle cx="{x}" cy="{y}" r="5" fill="{PAPER}"/>' for x, y in [(32, 20), (18, 46), (48, 48)])
        ),
        "hatch": _tile(f'<g stroke="{BLUE}" stroke-width="1">{hatch}</g>'),
        "solid": _tile(f'<rect width="64" height="64" fill="{BLUE}"/>'),
    }


MOTIFS = _motifs()


def boot() -> None:
    """Styles, loader and tile effects. Call before the heavy imports so the loader covers them."""
    images = f".tv-logo{{background-image:{_url(LOGO)}}}.tv-drawing{{background-image:{_url(_drawing())}}}"
    images += "".join(f".t-{name}{{background-image:{_url(svg)}}}" for name, svg in MOTIFS.items())
    st.html(f"<style>{images}{(ASSETS / 'style.css').read_text(encoding='utf-8')}</style>")
    config = json.dumps([f"t-{name}" for name in MOTIFS if name != "solid"])
    script = (ASSETS / "fx.js").read_text(encoding="utf-8")
    with st.container(key="boot"):
        st.html(f"<span></span><script>window.__tvTiles={config};{script}</script>", unsafe_allow_javascript=True)


def brand() -> None:
    tiles = "".join(f'<i class="t-{k}" style="--d:{n}"></i>' for n, k in enumerate(["leaf", "flutes", "arcs"]))
    st.html(f'<div class="tv-brand"><b class="tv-logo"></b><h1>topologic vibe</h1><span>{tiles}</span></div>')


# --- Hero: an isometric building made only of the solids this app can create ---

def _iso(x: float, y: float, z: float) -> tuple[float, float]:
    return (x - y) * 0.866, (x + y) * 0.5 - z


def _path(points, fill: str) -> str:
    d = "L".join(f"{x:.3f} {y:.3f}" for x, y in points)
    return f'<path pathLength="1" d="M{d}Z" fill="{fill}"/>'


def _box(x, y, z, dx, dy, dz) -> str:
    X, Y, Z = x + dx, y + dy, z + dz
    left = _path([_iso(x, Y, z), _iso(X, Y, z), _iso(X, Y, Z), _iso(x, Y, Z)], "url(#tv-h)")
    right = _path([_iso(X, y, z), _iso(X, Y, z), _iso(X, Y, Z), _iso(X, y, Z)], BLUE)
    top = _path([_iso(x, y, Z), _iso(X, y, Z), _iso(X, Y, Z), _iso(x, Y, Z)], PAPER)
    return left + right + top


def _cylinder(cx, cy, z, r, h) -> str:
    (x, y0), (_, y1) = _iso(cx, cy, z), _iso(cx, cy, z + h)
    a, b = r * 1.2247, r * 0.7071
    side = (
        f'<path pathLength="1" d="M{x - a:.3f} {y1:.3f}V{y0:.3f}A{a:.3f} {b:.3f} 0 0 0 {x + a:.3f} {y0:.3f}V{y1:.3f}Z" fill="{LIGHT}"/>'
    )
    # Engraved shading: vertical lines get denser toward the shadow side
    lines = ""
    for i in range(1, 15):
        t = pi * (1 - (i / 15) ** 1.6 * 0.62)
        px, dy = x - a * cos(t), b * sin(t)
        lines += f'<path pathLength="1" d="M{px:.3f} {y1 + dy:.3f}V{y0 + dy:.3f}"/>'
    top = f'<ellipse pathLength="1" cx="{x:.3f}" cy="{y1:.3f}" rx="{a:.3f}" ry="{b:.3f}" fill="{PAPER}"/>'
    return side + lines + top


def _drawing() -> str:
    solids = [
        _box(0, 0, 0, 4.4, 4.4, 0.45),
        _box(0.4, 0.4, 0.45, 2.3, 2.3, 1.7),
        _box(0.7, 0.7, 2.15, 1.7, 1.7, 0.3),
        _cylinder(1.55, 1.55, 2.45, 0.62, 1.7),
        _box(0.85, 0.85, 4.15, 1.4, 1.4, 0.25),
        _box(3.1, 0.6, 0.45, 0.9, 0.9, 0.9),
        _cylinder(0.9, 3.55, 0.45, 0.42, 1.5),
        _box(2.7, 2.9, 0.45, 0.9, 1.1, 0.7),
        _box(3.6, 2.9, 0.45, 0.4, 1.1, 0.35),
    ]
    groups = "".join(f'<g style="animation-delay:{1.6 + n * 0.13:.2f}s">{s}</g>' for n, s in enumerate(solids))
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="-4.05 -4.1 8.1 8.8"><style>'
        f"g{{stroke:{BLUE};stroke-width:.035;stroke-linejoin:round;stroke-dasharray:1;animation:d 1.3s ease-out backwards}}"
        "@keyframes d{from{stroke-dashoffset:1;fill-opacity:0}60%{fill-opacity:0}}" + MOTION + "</style>"
        '<defs><pattern id="tv-h" width=".13" height=".13" patternUnits="userSpaceOnUse" patternTransform="rotate(35)">'
        f'<rect width=".13" height=".13" fill="{LIGHT}"/><path d="M0 0H.13" stroke="{BLUE}" stroke-width=".05"/></pattern></defs>'
        f"{groups}</svg>"
    )


def hero() -> None:
    """Empty sheet: headline plus the drawing, set among loose tiles."""
    # (column, row, motif) on the 8 x 8 tile grid behind and over the drawing
    spots = [(0, 1, "leaf"), (1, 1, "hatch"), (6, 0, "arcs"), (7, 1, "solid"), (7, 2, "graph"), (0, 4, "solid"),
             (6, 3, "flutes"), (0, 6, "arcs"), (1, 7, "flutes"), (2, 7, "cube"), (5, 7, "leaf"), (6, 6, "graph"),
             (7, 6, "hatch"), (7, 7, "solid")]
    tiles = "".join(
        f'<i class="t-{m}" style="--c:{c};--r:{r};--d:{n}"></i>' for n, (c, r, m) in enumerate(spots)
    )
    st.html(
        '<section class="tv-empty"><h2>say a shape,<br>see it in space</h2>'
        "<p>Describe a solid, face, wire or point in the chat and it is built here as real topology.</p>"
        f'<div class="tv-hero">{tiles}<div class="tv-drawing"></div></div></section>'
    )


def title_block(stats: dict[str, str]) -> None:
    cells = "".join(f"<div><dt>{label}</dt><dd>{value}</dd></div>" for label, value in stats.items())
    st.html(f'<dl class="tv-block">{cells}<div class="tv-hatch"></div></dl>')


def revision_marker(revision: str) -> None:
    """fx.js replays the tile reveal whenever this value changes."""
    with st.container(key="rev"):
        st.html(f'<span class="tv-rev" data-rev="{revision}"></span>')


def busy() -> None:
    st.html('<div class="tv-busy" role="status"><span></span>drafting</div>')
