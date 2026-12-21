#!/usr/bin/env python3
"""Pixel RPG profile asset builder - "Green Meadow" theme, standard library only.

Every SVG in assets/ is generated from profile.json, so you never edit SVG by hand.

    python tools/build_assets.py              # rebuild all SVGs from profile.json
    python tools/build_assets.py --fetch-exp  # first store your last-12-month GitHub
                                              # contributions as EXP (needs GH_TOKEN)

All text is drawn with the built-in 5x7 pixel font below, so the SVGs look the same
everywhere (GitHub serves README images without web fonts). The font is UPPERCASE only.
Animations are CSS keyframes inside the SVG: GitHub shows SVG through <img>, where
CSS animation runs but JavaScript does not.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import random
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
PROFILE = ROOT / "profile.json"

# --------------------------------------------------------------------------- font
# 5x7 bitmap glyphs, '#' = pixel. Unknown characters render as '?'.
FONT: dict[str, tuple[str, ...]] = {
    "A": (".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".###.", "#...#", "#....", "#....", "#....", "#...#", ".###."),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".###.", "#...#", "#....", "#.###", "#...#", "#...#", ".####"),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "#.#.#", ".#.#."),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#...#", "#..##", "#.#.#", "##..#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....",) * 7,
    ".": (".....", ".....", ".....", ".....", ".....", ".....", "..#.."),
    ",": (".....", ".....", ".....", ".....", ".....", "..#..", ".#..."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    ":": (".....", "..#..", ".....", ".....", ".....", "..#..", "....."),
    ";": (".....", "..#..", ".....", ".....", ".....", "..#..", ".#..."),
    "-": (".....", ".....", ".....", ".###.", ".....", ".....", "....."),
    "_": (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "/": ("....#", "...#.", "...#.", "..#..", ".#...", ".#...", "#...."),
    "|": ("..#..",) * 7,
    "'": ("..#..", "..#..", ".....", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    "*": (".....", "#.#.#", ".###.", "#####", ".###.", "#.#.#", "....."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "%": ("##..#", "##..#", "...#.", "..#..", ".#...", "#..##", "#..##"),
    "#": (".#.#.", "#####", ".#.#.", ".#.#.", ".#.#.", "#####", ".#.#."),
    "@": (".###.", "#...#", "#.###", "#.#.#", "#.###", "#....", ".####"),
    "<": ("....#", "...#.", "..#..", ".#...", "..#..", "...#.", "....#"),
    ">": ("#....", ".#...", "..#..", "...#.", "..#..", ".#...", "#...."),
    "[": (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
    "]": (".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "►": ("#....", "##...", "###..", "####.", "###..", "##...", "#...."),
    "◄": ("....#", "...##", "..###", ".####", "..###", "...##", "....#"),
    "▼": (".....", "#####", ".###.", "..#..", ".....", ".....", "....."),
    "♥": (".....", ".#.#.", "#####", "#####", ".###.", "..#..", "....."),
    "★": ("..#..", "..#..", "#####", ".###.", ".#.#.", "#...#", "....."),
    "◆": (".....", "..#..", ".###.", "#####", ".###.", "..#..", "....."),
    "·": (".....", ".....", ".....", "..#..", ".....", ".....", "....."),
}


def glyph(ch: str) -> tuple[str, ...]:
    return FONT.get(ch) or FONT.get(ch.upper()) or FONT["?"]


# ------------------------------------------------------------------------ helpers
def esc(s: str) -> str:
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def runs(row: str):
    """Yield (start, length, char) for runs of equal, non-transparent characters."""
    c, n = 0, len(row)
    while c < n:
        ch, s = row[c], c
        while c < n and row[c] == ch:
            c += 1
        if ch not in ". ":
            yield s, c - s, ch


def px(x, y, w, h) -> str:
    return f"M{x} {y}h{w}v{h}h{-w}z"


def rect(x, y, w, h, fill, extra="") -> str:
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}"{extra}/>'


def tw(s: str, sc: int) -> int:
    """Pixel width of a string at scale sc (6 units per character, minus trailing gap)."""
    return max(0, len(s) * 6 * sc - sc)


def text_d(s: str, x: int, y: int, sc: int) -> str:
    out = []
    for i, ch in enumerate(s):
        gx = x + i * 6 * sc
        for r, row in enumerate(glyph(ch)):
            for st, ln, _ in runs(row):
                out.append(px(gx + st * sc, y + r * sc, ln * sc, sc))
    return "".join(out)


def text(s, x, y, sc, fill, anchor="start", extra="") -> str:
    if anchor == "middle":
        x = round(x - tw(s, sc) / 2)
    elif anchor == "end":
        x = round(x - tw(s, sc))
    d = text_d(s, x, y, sc)
    return f'<path d="{d}" fill="{fill}"{extra}/>' if d else ""


def sprite(rows, x, y, sc, cmap, extra="") -> str:
    width = max(len(r) for r in rows)
    acc: dict[str, list[str]] = {}
    for r, row in enumerate(rows):
        for st, ln, ch in runs(row.ljust(width, ".")):
            acc.setdefault(ch, []).append(px(x + st * sc, y + r * sc, ln * sc, sc))
    paths = "".join(f'<path d="{"".join(v)}" fill="{cmap[k]}"/>' for k, v in acc.items())
    return f"<g{extra}>{paths}</g>"


FONT["~"] = (".....", ".....", ".#...", "#.#.#", "...#.", ".....", ".....")


def notched(x, y, w, h, t=4) -> str:
    """Rectangle with 1-pixel-step 'cut' corners - the classic pixel dialog shape."""
    return (f"M{x + t} {y}h{w - 2 * t}v{t}h{t}v{h - 2 * t}h{-t}v{t}"
            f"h{-(w - 2 * t)}v{-t}h{-t}v{-(h - 2 * t)}h{t}z")


def qz(v: float) -> int:
    """Snap to the 4px pixel grid."""
    return int(v // 4 * 4)


def path(parts, fill, extra="") -> str:
    return f'<path d="{"".join(parts)}" fill="{fill}"{extra}/>' if parts else ""


def disc(cx, cy, r, fill, extra="", step=4) -> str:
    parts = []
    for yy in range(-qz(r), qz(r) + step, step):
        half = qz(math.sqrt(max(0.0, r * r - (yy + step / 2) ** 2)))
        if half > 0:
            parts.append(px(cx - half, cy + yy, 2 * half, step))
    return path(parts, fill, extra)


def lerp_color(a: str, b: str, t: float) -> str:
    a_, b_ = int(a[1:], 16), int(b[1:], 16)
    ch = [round(((a_ >> s) & 255) + (((b_ >> s) & 255) - ((a_ >> s) & 255)) * t) for s in (16, 8, 0)]
    return "#%02x%02x%02x" % tuple(ch)


BASE_CSS = (
    "@keyframes blink{0%{opacity:1}50%{opacity:0}100%{opacity:0}}"
    ".blink{animation:blink 1s steps(1,end) infinite}"
    "@keyframes tw{0%,100%{opacity:.15}50%{opacity:1}}"
    ".tw{animation:tw 3s ease-in-out infinite}"
    "@keyframes bob{0%{transform:translateY(0)}50%{transform:translateY(-4px)}100%{transform:translateY(-4px)}}"
    ".bob{animation:bob 1.2s steps(1,end) infinite}"
    "@keyframes pulse{0%,100%{opacity:.35}50%{opacity:.85}}"
    ".pulse{animation:pulse 1.8s ease-in-out infinite}"
    "@keyframes sg{0%{opacity:0}100%{opacity:1}}"
    ".sg{animation:sg .15s steps(1,end) both}"
    "@keyframes eyes{0%,92%{opacity:0}93%,96%{opacity:1}97%,100%{opacity:0}}"
    ".eyes{animation:eyes 4.5s steps(1,end) infinite}"
    "@keyframes spk{0%{opacity:1}50%{opacity:0}100%{opacity:0}}"
    ".spa{animation:spk 1.2s steps(1,end) infinite}.spb{animation:spk 1.2s steps(1,end) -.6s infinite}"
    "@media (prefers-reduced-motion:reduce){*{animation:none!important}.cov{display:none}}"
)


class Doc:
    """Collects body, CSS and defs for one SVG file."""

    def __init__(self, w, h, label):
        self.w, self.h, self.label = w, h, label
        self.b: list[str] = []
        self.css: list[str] = []
        self.defs: list[str] = []
        self.n = 0

    def uid(self, prefix="u"):
        self.n += 1
        return f"{prefix}{self.n}"

    def add(self, *parts):
        self.b.extend(p for p in parts if p)

    def svg(self, clip=True) -> str:
        w, h = self.w, self.h
        clip_def = f'<clipPath id="outer"><path d="{notched(0, 0, w, h, 8)}"/></clipPath>' if clip else ""
        og, cg = ('<g clip-path="url(#outer)">', "</g>") if clip else ("", "")
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{w}" height="{h}" viewBox="0 0 {w} {h}" shape-rendering="crispEdges" role="img" '
            f'aria-label="{esc(self.label)}"><title>{esc(self.label)}</title>'
            f"<style>{BASE_CSS}{''.join(self.css)}</style><defs>{clip_def}{''.join(self.defs)}</defs>"
            f"{og}{''.join(self.b)}{cg}</svg>\n"
        )


def use(pid, x, y, fill) -> str:
    return f'<use href="#{pid}" xlink:href="#{pid}" x="{x}" y="{y}" fill="{fill}"/>'


def outlined(doc, s, x, y, sc, fill, outline, o=None, anchor="start", drop=None, drop_fill=None) -> str:
    """Pixel text with a solid outline (8 offsets) and an optional drop shadow."""
    if anchor == "middle":
        x = round(x - tw(s, sc) / 2)
    elif anchor == "end":
        x = round(x - tw(s, sc))
    pid = doc.uid("t")
    doc.defs.append(f'<path id="{pid}" d="{text_d(s, 0, 0, sc)}"/>')
    o = o or max(2, sc // 2 * 2 if sc > 3 else sc)
    out = []
    if drop:
        for dx, dy in ((0, 0), (-o, 0), (o, 0), (0, -o), (0, o)):
            out.append(use(pid, x + drop[0] + dx, y + drop[1] + dy, drop_fill or outline))
    for dx in (-o, 0, o):
        for dy in (-o, 0, o):
            if dx or dy:
                out.append(use(pid, x + dx, y + dy, outline))
    out.append(use(pid, x, y, fill))
    return "".join(out)


def frame(x, y, w, h, P, line=None, panel=None, inner=True) -> str:
    """StudioUS-style parchment panel: thick ink border, bevel, faint inner rule."""
    line = line or P["ink"]
    panel = panel or P["parchment"]
    out = (f'<path d="{notched(x, y, w, h)}" fill="{line}"/>'
           f'<path d="{notched(x + 4, y + 4, w - 8, h - 8)}" fill="{panel}"/>'
           + rect(x + 8, y + 4, w - 16, 4, "#ffffff", ' opacity=".5"')
           + rect(x + 8, y + h - 8, w - 16, 4, "#000000", ' opacity=".08"'))
    if inner and w > 40 and h > 40:
        out += (f'<rect x="{x + 11}" y="{y + 11}" width="{w - 22}" height="{h - 22}" fill="none" '
                f'stroke="{P["ink_dim"]}" stroke-opacity=".3" stroke-width="2"/>')
    return out


def typing(lines, x, y, sc, lh, bg, fill, cycle, uid, start=0.6, cps=16, gap=0.35):
    """Typewriter effect: a background-coloured cover slides right one character per step."""
    body, css, t = [], [], start
    for i, line in enumerate(lines):
        n = max(1, len(line))
        w = n * 6 * sc
        dur = n / cps
        s, e = t / cycle * 100, (t + dur) / cycle * 100
        ly = y + i * lh
        cid = f"{uid}c{i}"
        body.append(f'<clipPath id="{cid}"><rect x="{x}" y="{ly - sc}" width="{w}" height="{9 * sc}"/></clipPath>')
        body.append(
            f'<g clip-path="url(#{cid})">{text(line, x, ly, sc, fill)}'
            f'<rect class="cov {uid}{i}" x="{x}" y="{ly - sc}" width="{w}" height="{9 * sc}" fill="{bg}"/></g>'
        )
        css.append(
            f"@keyframes {uid}k{i}{{0%,{s:.3f}%{{transform:translateX(0);animation-timing-function:steps({n},end)}}"
            f"{e:.3f}%,100%{{transform:translateX({w}px)}}}}.{uid}{i}{{animation:{uid}k{i} {cycle}s infinite}}"
        )
        t += dur + gap
    return "".join(body), "".join(css), t


def next_arrow(x, y, sc, fill, cycle, t_end, uid):
    """Blinking ▼ that appears once the dialog finished typing."""
    p = min(99.0, t_end / cycle * 100)
    css = (f"@keyframes {uid}a{{0%,{p:.3f}%{{opacity:0}}{p + 0.01:.3f}%,100%{{opacity:1}}}}"
           f".{uid}a{{animation:{uid}a {cycle}s steps(1,end) infinite}}")
    return f'<g class="{uid}a"><g class="bob" style="animation-duration:.8s">{text("▼", x, y, sc, fill)}</g></g>', css


def seg_bar(x, y, n, filled, color, empty, uid, pitch=12, h=12, delay0=0.3, step=0.04, ink="#3a2414"):
    """Chunky segmented gauge; filled segments pop in one by one, then a shine sweeps over."""
    w = pitch - 2
    out = [rect(x - 2, y - 2, n * pitch + 2, h + 4, ink)]
    out += [rect(x + i * pitch, y, w, h, empty) for i in range(n)]
    for i in range(filled):
        sx = x + i * pitch
        out.append(
            f'<g class="sg" style="animation-delay:{delay0 + i * step:.2f}s">'
            + rect(sx, y, w, h, color) + rect(sx, y, w, 2, "#ffffff", ' opacity=".45"')
            + rect(sx, y + h - 2, w, 2, "#000000", ' opacity=".2"') + "</g>"
        )
    css = ""
    if filled:
        fw = filled * pitch
        start = delay0 + filled * step
        out.append(
            f'<clipPath id="{uid}clip"><rect x="{x}" y="{y}" width="{fw}" height="{h}"/></clipPath>'
            f'<g clip-path="url(#{uid}clip)"><rect class="{uid}sh" x="{x - 12}" y="{y}" width="6" height="{h}" '
            f'fill="#ffffff" opacity=".6"/></g>'
        )
        css = (f"@keyframes {uid}sh{{0%{{transform:translateX(0)}}60%,100%{{transform:translateX({fw + 24}px)}}}}"
               f".{uid}sh{{animation:{uid}sh 3s steps({max(4, filled)},end) {start:.2f}s infinite}}")
    return "".join(out), css


# ------------------------------------------------------------------------ sprites
# One character = one pixel, '.' = transparent. Colours: see cat_colors().
CAT_HEAD = (  # 32x32 pixel portrait of the profile cat
    "...........................K....",
    "....K.....................KK....",
    "...KPK...................KPK....",
    "...KPPK.................KPPK....",
    "..KWPPPK..............KPPPWK....",
    "..KWPPPPK............KPPPPWK....",
    "..KWPPPPWKKKKKKKKKKKKWPPPPWK....",
    ".KWWPPPWHHHHHHHHHHHHHHWPPPWWK...",
    ".KWWWPPHHHHHHHHHHHHHHHHPPWWWK...",
    ".KWWWWHHHHhHHHHHHhHHHHHHWWWWK...",
    "KWWWWWWHHHWHHHHWHHHHWHHWWWWWWK..",
    "KWWWWWWWHWWHHWWWHWWHHWWHWWWWWWK.",
    "KWWWWKKKKKKWWWWWWWWWKKKKKKWWWWK.",
    "KWWWWKEeeEKWWWWWWWWWWKeeKWWWWWK.",
    "KWWWWWKKKKWWWWWWWWWWWWKKWWWWWWK.",
    "KWWWBBBWWWWWWWWWWWWWWWWBBBWWWWK.",
    "KWWBBBWWWWWWWNNNNNNWWWWWBBBWWWK.",
    "KWWWWWWWWWWWNNnNNnNNWWWWWWWWWWK.",
    "KWWWWWWWWWWWWNNNNNNWWWWWWWWWWWK.",
    "KWWWWWWWWWWKKKKKKKKKKWWWWWWWWWK.",
    "KWWWWWWWWWKMMMMMMMMMMKWWWWWWWWK.",
    "KWgggWWWWKMMMMMMMMMMMMKWWWgggWK.",
    ".KWWWWWWWKMMMTTTTTTMMMKWWWWWWK..",
    ".KWgggWWWKMMTTTTTTTTMMKWWgggWK..",
    "..KWWWWWWKMTTTTtTTTTMKWWWWWK....",
    "...KWWWWWWKTTTTtTTTKWWWWK.......",
    "....KKWWWWKTTTtTTTTKWWKK........",
    "......KKKKKKTTTtTTTKKKK.........",
    ".......WWWWKTTTtTTKWWWWDDD......",
    "......KWWWWKTTtTTKWWWDDDDDK.....",
    ".....KWWWWWWKTTTKWWDDDDDDDK.....",
    ".....KWWWWWWWKKKWWDDDDDDDDK.....",
)
CAT_BODY = (  # sitting body holding an open book (appended under CAT_HEAD in the banner)
    "....KWWWWWWWWWWWWWWDDDDDDDDDK...",
    "...KWWWWWWWWWWWWWWWDDDDDDDDDDK..",
    "..KWOOOOOOOOOOOOOOOOOOOOOOOOWK..",
    "..KWOQQQQQQQQQQOOQQQQQQQQQQOWK..",
    "..KWOQqqqqqqqQQOOQQqqqqqqqQOWK..",
    "..KWOQQQQQQQQQQOOQQQQQQQQQQOWK..",
    "..KWOQqqqqqQQQQOOQQqqqqqqqQOWK..",
    "..KWOQQQQQQQQQQOOQQQQQQQQQQOWK..",
    "..KWOQqqqqqqqQQOOQQqqqqQQQQOWK..",
    "..KWOOOOOOOOOOOOOOOOOOOOOOOOWK..",
    "..KKKKKKKKKKKKKKKKKKKKKKKKKKKK..",
    "...KWWWK................KWWWK...",
    "...KKKKK................KKKKK...",
)
CAT_BLINK = [(13, c) for c in (6, 7, 8, 9, 22, 23)]  # pixels painted ink when the cat blinks

SPARKLE_BIG = ("...W...", "...W...", "..WWW..", "WWWWWWW", "..WWW..", "...W...", "...W...")
SPARKLE_SMALL = (".......", ".......", "...W...", "..WWW..", "...W...", ".......", ".......")

BULB = ("..KKKK..", ".KYYYYK.", "KYYWYYYK", "KYWYYYYK", "KYYYYYYK",
        ".KYYYYK.", "..KYYK..", "..KGGK..", "..KGGK..", "...KK...")
LAMBDA = ("KK.....", ".K.....", ".KK....", "..K....", "..KK...", ".K.K...", ".K..K..", "K...K..", "K....KK")

BUTTERFLY_OPEN = ("PP...PP", "PPPKPPP", ".PPKPP.", "PP.K.PP")
BUTTERFLY_SHUT = ("..P.P..", "..PKP..", "..PKP..", "...K...")
BIRD_UP = ("K.....K", ".K...K.", "..K.K..")
BIRD_DOWN = ("..KKK..", ".K...K.", "K.....K")

BUNNY = ("......K.K..", ".....KPKPK.", ".....KPKPK.", "..KKKKWWWWK", ".KWWWWWWeWK",
         "KWWWWWWWWPK", "KWWWWWWWWK.", ".KWWKKWWK..", ".KKK..KKK..")
FLOWER = (".p.", "pyp", ".p.", ".g.", ".g.")
TUFT_A = ("..g..", "g.g.g", ".ggg.", "ggggg")
TUFT_B = ("...g.", ".g.g.", "g.gg.", "ggggg")

CRYSTAL = (".....KK.....", "....KWcK....", "...KWccCK...", "..KWcccCCK..", ".KWccccCCCK.",
           "KWcccccCCCDK", "KWcccccCCCDK", "KcccccCCCCDK", "KcccccCCCCDK", "KccccCCCCDDK",
           "KccccCCCCDDK", ".KcccCCCDDK.", "..KccCCDDK..", "...KcCDDK...", "....KCDK....", ".....KK.....")
PEDESTAL = ("...KKKKKKKKKKKKKK...", "..KhhhhhhhhhhhhhhK..", ".KHHHHHHHHHHHHHHHHK.", "KKKKKKKKKKKKKKKKKKKK")

BUG = (
    "....K............K....", ".....K..........K.....", "......K.KKKKKK.K......",
    ".......KGGGGGGK.......", "......KGRRGGRRGK......", "......KGRWGGRWGK......",
    "......KGGGKKGGGK......", "....KKKKKKKKKKKKKK....", "KK.KBBBBBBKKBBBBBBK.KK",
    "..KKBbbBBBKKBBBbbBKK..", "...KBbbBBBKKBBBbbBK...", "KKKKBBBBBBKKBBBBBBKKKK",
    "...KBBBbbBKKBbbBBBK...", "..KKBBBbbBKKBbbBBBKK..", "KK.KBBBBBBKKBBBBBBK.KK",
    "....KBBBBBKKBBBBBK....", ".....KKKKKKKKKKKK.....",
)


def cat_colors(P):
    return {"K": "#2a2230", "W": "#ffffff", "H": "#26212b", "h": "#4a4256", "P": "#f7a1c0",
            "E": "#ffffff", "e": "#3b2a2a", "B": "#ffb3c7", "N": "#f59ab8", "n": "#7a2e48",
            "M": "#8e1f3c", "T": "#ff7aa6", "t": "#e0507f", "g": "#a7a2b4", "D": "#26212b",
            "O": P["pine"][2], "Q": P["parchment_hi"], "q": "#b89a6a"}


def check_sprites():
    for name, rows in list(globals().items()):
        if isinstance(rows, tuple) and rows and all(isinstance(r, str) for r in rows) and name.isupper():
            widths = {len(r) for r in rows}
            if len(widths) > 1:
                print(f"  warning: sprite {name} has uneven rows {sorted(widths)}", file=sys.stderr)


def cat_portrait(doc, P, x, y, sc, blink=True):
    cm = cat_colors(P)
    out = sprite(CAT_HEAD, x, y, sc, cm)
    if blink:
        lids = "".join(rect(x + c * sc, y + r * sc, sc, sc, cm["K"]) for r, c in CAT_BLINK)
        out += f'<g class="eyes">{lids}</g>'
    return out


def sparkle(x, y, sc, fill="#ffffff", delay=0.0):
    big = sprite(SPARKLE_BIG, x, y, sc, {"W": fill})
    small = sprite(SPARKLE_SMALL, x, y, sc, {"W": fill})
    return (f'<g class="spa" style="animation-delay:{delay:.2f}s">{big}</g>'
            f'<g class="spb" style="animation-delay:{delay - .6:.2f}s">{small}</g>')


def mini_meadow(x, y, w, h, P):
    """Sky + grass backdrop used behind portraits."""
    sky = P["sky"]
    out = [rect(x, y, w, h, sky[-1])]
    band = qz(h * 0.55 / 4) or 4
    for i in range(4):
        out.append(rect(x, y + i * band, w, band, sky[3 + i]))
    gy = y + h - qz(h * 0.22)
    out.append(rect(x, gy, w, y + h - gy, P["hill_near"][1]))
    out.append(rect(x, gy, w, 4, P["hill_near"][0]))
    return "".join(out)


# ------------------------------------------------------------------------- banner
class Land:
    """Tracks, per 4px column, the highest point of the landscape (for the night overlay)."""

    def __init__(self, w, h):
        self.h = h
        self.tops = [h] * (w // 4)

    def mark(self, x, top):
        c = x // 4
        if 0 <= c < len(self.tops):
            self.tops[c] = min(self.tops[c], top)

    def silhouette(self) -> str:
        return "".join(px(c * 4, t, 4, self.h - t) for c, t in enumerate(self.tops) if t < self.h)


def mountains(land, W, peaks, base, light, dark):
    out = []
    for pxk, pyk, slope in peaks:
        lp, dp = [], []
        for col in range(W // 4):
            x = col * 4
            top = qz(pyk + abs(x + 2 - pxk) * slope)
            if top >= base:
                continue
            (lp if x + 2 < pxk else dp).append(px(x, top, 4, base - top))
            land.mark(x, top)
        out.append(path(lp, light) + path(dp, dark))
    return "".join(out)


def hills(land, W, H, base, amp, freq, phase, cols, rnd):
    top_c, body_c, shade_c = cols
    tops, bodies, specks, lights = [], [], [], []
    for col in range(W // 4):
        x = col * 4
        top = qz(base + amp * math.sin(freq * x + phase))
        tops.append(px(x, top, 4, 4))
        bodies.append(px(x, top + 4, 4, H - top - 4))
        land.mark(x, top)
        for yy in range(top + 8, H, 4):
            r = rnd.random()
            if r < .05:
                specks.append(px(x, yy, 4, 4))
            elif r < .08:
                lights.append(px(x, yy, 4, 4))
    return path(bodies, body_c) + path(specks, shade_c) + path(lights, top_c, ' opacity=".6"') + path(tops, top_c)


def pine(land, x, base, h, cols):
    light, dark, trunk = cols
    top = base - h
    lp, dp = [], []
    for yy in range(top, base - 8, 4):
        k = (yy - top) // 4
        half = 4 + qz((yy - top) * 0.42)
        if k and k % 3 == 0:
            half = max(4, half - 8)
        lp.append(px(x - half, yy, half, 4))
        dp.append(px(x, yy, half, 4))
        for cx in range(x - half, x + half, 4):
            land.mark(cx, yy)
    return path(lp, light) + path(dp, dark) + rect(x - 4, base - 8, 8, 8, trunk)


def cloud(cx, cy, w, h, rnd, cols):
    puffs = [(cx - w * .3, cy, h * .42), (cx + w * .3, cy, h * .42), (cx, cy - h * .1, h * .55)]
    puffs += [(cx + rnd.uniform(-w * .3, w * .3), cy - rnd.uniform(0, h * .3), rnd.uniform(h * .3, h * .5))
              for _ in range(3)]
    flat = qz(cy + h * .32)
    cells = {}
    for gx in range(qz(cx - w * .8), qz(cx + w * .8) + 4, 4):
        for gy in range(qz(cy - h), flat + 4, 4):
            if any((gx + 2 - pxk) ** 2 + (gy + 2 - pyk) ** 2 <= r * r for pxk, pyk, r in puffs):
                cells.setdefault(gx, []).append(gy)
    parts = {0: [], 1: [], 2: []}
    for gx, ys in cells.items():
        bottom = max(ys)
        for gy in ys:
            k = 2 if gy == bottom else (1 if gy >= bottom - 8 else 0)
            parts[k].append(px(gx, gy, 4, 4))
    return "".join(path(parts[k], cols[k]) for k in (0, 1, 2))


def build_banner(p, P):
    W, H = 960, 400
    d = Doc(W, H, "")
    rnd = random.Random(23)
    land = Land(W, H)
    CYCLE = 40  # seconds for one day -> dusk -> night -> dawn loop

    d.css.append(
        f"@keyframes dusk{{0%,47%{{opacity:0}}54%{{opacity:.34}}61%,100%{{opacity:0}}}}"
        f".dusk{{animation:dusk {CYCLE}s steps(1,end) infinite}}"
        f"@keyframes night{{0%,54%{{opacity:0}}57%{{opacity:.2}}60%{{opacity:.4}}64%,85%{{opacity:.6}}"
        f"89%{{opacity:.4}}92%{{opacity:.2}}95%,100%{{opacity:0}}}}"
        f".night{{animation:night {CYCLE}s steps(1,end) infinite}}"
        f"@keyframes nshow{{0%,59%{{opacity:0}}66%,84%{{opacity:1}}91%,100%{{opacity:0}}}}"
        f".nshow{{animation:nshow {CYCLE}s steps(4,end) infinite}}"
        f"@keyframes dshow{{0%,55%{{opacity:1}}61%,89%{{opacity:0}}95%,100%{{opacity:1}}}}"
        f".dshow{{animation:dshow {CYCLE}s steps(4,end) infinite}}"
    )
    d.css.append(
        f".sun{{animation:sunp {CYCLE}s infinite}}.moon{{animation:moonp {CYCLE}s infinite}}"
        f"@keyframes sunp{{0%,47%{{transform:translateY(0);animation-timing-function:steps(65,end)}}"
        f"60%,88%{{transform:translateY(260px);animation-timing-function:steps(65,end)}}100%{{transform:translateY(0)}}}}"
        f"@keyframes moonp{{0%,58%{{transform:translateY(240px);animation-timing-function:steps(60,end)}}"
        f"68%,84%{{transform:translateY(0);animation-timing-function:steps(60,end)}}94%,100%{{transform:translateY(240px)}}}}"
    )

    # --- sky: banded gradient with checker dithering, like the StudioUS meadow scene
    sky = P["sky"]
    band = 34
    for i, c in enumerate(sky):
        d.add(rect(0, i * band, W, (band if i < len(sky) - 1 else H - i * band), c))
    for i in range(1, len(sky)):
        d.defs.append(f'<pattern id="dz{i}" width="8" height="8" patternUnits="userSpaceOnUse">'
                      f'{rect(0, 0, 4, 4, sky[i])}{rect(4, 4, 4, 4, sky[i])}</pattern>')
        d.add(f'<rect x="0" y="{i * band - 8}" width="{W}" height="8" fill="url(#dz{i})"/>')

    # --- sun with alternating pixel rays (sets at dusk, rises at dawn)
    sx, sy, sr = 872, 60, 26
    sun = [disc(sx, sy, sr * 1.7, P["sun"][2], ' opacity=".25"'), disc(sx, sy, sr * 1.3, P["sun"][1], ' opacity=".5"'),
           disc(sx, sy, sr, P["sun"][0])]
    ray_a = "".join(rect(sx - 2 + dx, sy - 2 + dy, 4, 4, P["sun"][2])
                    for dx, dy in [(0, -52), (0, -48), (0, -44), (0, 44), (0, 48), (0, 52),
                                   (-52, 0), (-48, 0), (-44, 0), (44, 0), (48, 0), (52, 0)])
    ray_b = "".join(rect(sx - 2 + dx, sy - 2 + dy, 4, 4, P["sun"][2])
                    for k in (32, 36, 40) for dx, dy in [(-k, -k), (k, -k), (-k, k), (k, k)])
    sun.append(f'<g class="blink" style="animation-duration:1.6s">{ray_a}</g>'
               f'<g class="blink" style="animation-duration:1.6s;animation-delay:-.8s">{ray_b}</g>')
    d.add(f'<g class="sun">{"".join(sun)}</g>')

    # --- drifting clouds, two parallax layers, seamless loop (copy at +W)
    for layer, (count, ymin, ymax, wmin, wmax, speed) in enumerate([(4, 30, 120, 70, 110, 140), (3, 70, 160, 110, 170, 80)]):
        shapes = []
        for k in range(count):
            cx = qz(W / count * k + rnd.uniform(20, W / count - 40))
            cy = qz(rnd.uniform(ymin, ymax))
            cw = rnd.uniform(wmin, wmax)
            c = cloud(cx, cy, cw, cw * .32, rnd, P["cloud"])
            shapes.append(c + f'<g transform="translate({W} 0)">{c}</g>')
        cls = f"cl{layer}"
        d.css.append(f"@keyframes {cls}{{0%{{transform:translateX(0)}}100%{{transform:translateX(-{W}px)}}}}"
                     f".{cls}{{animation:{cls} {speed}s steps({W // 4},end) infinite}}")
        d.add(f'<g class="{cls}" opacity="{0.85 if layer == 0 else 1}">{"".join(shapes)}</g>')

    # --- flock of birds (daytime)
    birds = []
    for k, (bx, by) in enumerate([(0, 0), (-28, 12), (-28, -12)]):
        up = sprite(BIRD_UP, bx, by, 3, {"K": "#2b3f6b"})
        down = sprite(BIRD_DOWN, bx, by, 3, {"K": "#2b3f6b"})
        birds.append(f'<g class="blink" style="animation-duration:.5s;animation-delay:{-k * .15:.2f}s">{up}</g>'
                     f'<g class="blink" style="animation-duration:.5s;animation-delay:{-k * .15 - .25:.2f}s">{down}</g>')
    d.css.append("@keyframes fly{0%{transform:translate(-60px,150px)}25%{transform:translate(240px,128px)}"
                 "50%{transform:translate(520px,146px)}75%{transform:translate(780px,124px)}"
                 "100%{transform:translate(1040px,140px)}}.fly{animation:fly 22s steps(260,end) infinite}")

    # --- night sky layer 1: overlay over sky + clouds
    d.add(f'<g class="dshow"><g class="fly">{"".join(birds)}</g></g>')
    d.add(rect(0, 0, W, H, P["dusk"], ' class="dusk"'), rect(0, 0, W, H, P["night"], ' class="night"'))
    stars = []
    for _ in range(46):
        x, y = rnd.randrange(0, W, 4), rnd.randrange(0, 200, 4)
        cls = f' class="tw" style="animation-delay:{rnd.uniform(0, 3):.2f}s"' if rnd.random() < .6 else ""
        stars.append(rect(x, y, rnd.choice([4, 4, 2]), rnd.choice([4, 4, 2]), rnd.choice(["#ffffff", "#fff3c4", "#cfe8ff"]), cls))
    moon_x, moon_y = 96, 64
    moon = []
    for yy in range(-24, 24, 4):
        for xx in range(-24, 24, 4):
            in1 = (xx + 2) ** 2 + (yy + 2) ** 2 <= 22 * 22
            in2 = (xx + 2 - 10) ** 2 + (yy + 2 - 6) ** 2 <= 18 * 18
            if in1 and not in2:
                moon.append(px(moon_x + xx, moon_y + yy, 4, 4))
    d.add(f'<g class="nshow">{"".join(stars)}</g>')
    moon_glow = disc(moon_x, moon_y, 40, "#fff3c4", ' opacity=".18"')
    d.add(f'<g class="moon">{moon_glow}{path(moon, "#fff3c4")}</g>')

    # --- landscape (same layering as the StudioUS meadow background)
    d.add(mountains(land, W, [(160, 150, .75), (430, 140, .7), (690, 162, .8)], 280, *P["mount_back"]))
    d.add(mountains(land, W, [(560, 104, .95), (820, 134, .8), (80, 176, .8), (330, 168, .8)], 290, *P["mount_front"]))
    d.add(hills(land, W, H, 262, 6, .021, 1, P["hill_far"], rnd))
    for i in range(20):
        d.add(pine(land, qz(380 + i * 18 + rnd.uniform(0, 8)), 268 + qz(rnd.uniform(0, 6)), qz(rnd.uniform(24, 38)), P["pine"]))
    d.add(hills(land, W, H, 300, 6, .03, 4, P["hill_near"], rnd))
    for x, h in [(252, 84), (292, 56), (12, 96), (900, 92), (936, 64), (866, 52)]:
        d.add(pine(land, x, 316, h, P["pine"]))
    # dirt path winding toward the horizon
    pp = []
    for y in range(300, H, 4):
        mid = qz(560 - (y - 300) * 0.9)
        half = qz(8 + (y - 300) * 0.8)
        pp.append(px(mid - half, y, 2 * half, 4))
    d.add(path(pp, P["path"][0]))
    pebbles = [px(qz(560 - (y - 300) * 0.9 + rnd.uniform(-1, 1) * (8 + (y - 300) * .8)), y, 4, 4)
               for y in range(304, H, 8) for _ in range(2)]
    d.add(path(pebbles, P["path"][1]))
    # wooden signpost
    d.add(rect(340, 262, 12, 70, P["ink"]), rect(344, 262, 4, 70, P["wood_dark"]))
    sign = "HCMUS ►"
    d.add(f'<path d="{notched(292, 254, tw(sign, 2) + 28, 30)}" fill="{P["ink"]}"/>'
          f'<path d="{notched(296, 258, tw(sign, 2) + 20, 22)}" fill="{P["wood"]}"/>'
          + rect(300, 258, tw(sign, 2) + 12, 4, P["wood_light"]) + text(sign, 306, 262, 2, P["cream"]))
    # flowers and swaying grass tufts
    fcols = [("#ffffff", "#f6d365"), ("#d9482b", "#f6d365"), ("#f7a1c0", "#fff5e0"), ("#f6d365", "#d97b1c")]
    for _ in range(26):
        fx, fy = qz(rnd.uniform(0, W)), qz(rnd.uniform(312, 384))
        if 200 < fx < 760 and fy > 340:
            continue
        pc, yc = rnd.choice(fcols)
        f = sprite(FLOWER, fx, fy, 4, {"p": pc, "y": yc, "g": P["green"]})
        d.add(f'<g class="bob" style="animation-duration:{rnd.uniform(1.6, 2.6):.1f}s;animation-delay:-{rnd.uniform(0, 2):.1f}s">{f}</g>')
    for _ in range(30):
        gx, gy = qz(rnd.uniform(0, W)), qz(rnd.uniform(304, 392))
        cm = {"g": rnd.choice(P["hill_near"][1:] + [P["green"]])}
        dl = rnd.uniform(0, 1.4)
        d.add(f'<g class="blink" style="animation-duration:1.4s;animation-delay:-{dl:.2f}s">{sprite(TUFT_A, gx, gy, 4, cm)}</g>'
              f'<g class="blink" style="animation-duration:1.4s;animation-delay:-{dl + .7:.2f}s">{sprite(TUFT_B, gx, gy, 4, cm)}</g>')

    # --- hopping bunny crossing the meadow
    bun = sprite(BUNNY, 0, 0, 3, {"K": P["ink"], "W": "#ffffff", "P": "#f7a1c0", "e": P["ink"]})
    d.css.append("@keyframes hopx{0%{transform:translate(1000px,358px)}70%,100%{transform:translate(-60px,358px)}}"
                 ".hopx{animation:hopx 18s steps(180,end) infinite}"
                 "@keyframes hopy{0%,100%{transform:translateY(0)}50%{transform:translateY(-16px)}}"
                 ".hopy{animation:hopy .6s steps(4,end) infinite}")
    d.add(f'<g class="hopx"><g class="hopy">{bun}</g></g>')

    # --- butterflies
    for k, (bx, by, cols, dur) in enumerate([(400, 236, ("#f4a259", "#3a2414"), 9), (640, 320, ("#ffffff", "#3a2414"), 11),
                                             (150, 140, ("#f7a1c0", "#3a2414"), 13)]):
        cm = {"P": cols[0], "K": cols[1]}
        wings = (f'<g class="blink" style="animation-duration:.3s">{sprite(BUTTERFLY_OPEN, 0, 0, 3, cm)}</g>'
                 f'<g class="blink" style="animation-duration:.3s;animation-delay:-.15s">{sprite(BUTTERFLY_SHUT, 0, 0, 3, cm)}</g>')
        d.css.append(f"@keyframes bf{k}{{0%,100%{{transform:translate({bx}px,{by}px)}}25%{{transform:translate({bx + 70}px,{by - 34}px)}}"
                     f"50%{{transform:translate({bx + 130}px,{by + 6}px)}}75%{{transform:translate({bx + 54}px,{by + 30}px)}}}}"
                     f".bf{k}{{animation:bf{k} {dur}s steps({dur * 8},end) infinite}}")
        d.add(f'<g class="dshow"><g class="bf{k}">{wings}</g></g>')

    # --- the cat scholar: reads a book, blinks, breathes, flips pages
    cm = cat_colors(P)
    cx, cy, cs = 56, 176, 4
    cat = sprite(CAT_HEAD + CAT_BODY, cx, cy, cs, cm)
    lids = "".join(rect(cx + c * cs, cy + r * cs, cs, cs, cm["K"]) for r, c in CAT_BLINK)
    by = cy + 32 * cs  # top of the body block
    flip = []
    for k, (fx0, fy0, fw, fh) in enumerate([(18, 1, 8, 8), (15, -2, 2, 11), (6, 1, 8, 8)]):
        x0, y0 = cx + fx0 * cs, by + (2 + fy0) * cs
        flip.append(f'<g class="pf{k}">{rect(x0 - 4, y0 - 4, fw * cs + 8, fh * cs + 8, P["ink"])}'
                    f'{rect(x0, y0, fw * cs, fh * cs, P["parchment_hi"])}</g>')
        a, b = 80 + k * 4, 84 + k * 4
        d.css.append(f"@keyframes pf{k}{{0%,{a}%{{opacity:0}}{a + .01}%,{b}%{{opacity:1}}{b + .01}%,100%{{opacity:0}}}}"
                     f".pf{k}{{animation:pf{k} 6s steps(1,end) infinite}}")
    d.add(rect(cx + 16, cy + 45 * cs - 4, 96, 8, P["ink"], ' opacity=".22"'))
    d.css.append("@keyframes breathe{0%,100%{transform:translateY(0)}50%{transform:translateY(-4px)}}"
                 ".breathe{animation:breathe 2.4s steps(1,end) infinite}")
    d.add(f'<g class="breathe">{cat}<g class="eyes">{lids}</g>{"".join(flip)}</g>')
    d.add(sparkle(28, 196, 4, "#ffffff"), sparkle(196, 300, 3, P["gold"], .4))
    land.tops[cx // 4:(cx + 128) // 4] = [min(t, cy) for t in land.tops[cx // 4:(cx + 128) // 4]]

    # --- drifting petals (daytime)
    petals = []
    for k in range(9):
        y0 = qz(rnd.uniform(150, 330))
        col = rnd.choice(["#f7a1c0", "#ffffff", P["hill_near"][0], "#ffd6e5"])
        dur = rnd.uniform(11, 17)
        petals.append(f'<g class="pt" style="animation-duration:{dur:.1f}s;animation-delay:-{rnd.uniform(0, dur):.1f}s">'
                      f'{rect(0, y0, 8, 4, col)}{rect(4, y0 + 4, 4, 4, col)}</g>')
    d.css.append("@keyframes pt{0%{transform:translate(-20px,0)}25%{transform:translate(240px,28px)}"
                 "50%{transform:translate(480px,4px)}75%{transform:translate(720px,36px)}100%{transform:translate(990px,12px)}}"
                 ".pt{animation-name:pt;animation-iteration-count:infinite;animation-timing-function:steps(120,end)}")
    d.add(f'<g class="dshow">{"".join(petals)}</g>')

    # --- night sky layer 2: overlay over the landscape only, then fireflies
    sil = land.silhouette()
    d.add(f'<path d="{sil}" fill="{P["dusk"]}" class="dusk"/><path d="{sil}" fill="{P["night"]}" class="night"/>')
    flies = []
    for _ in range(16):
        fx, fy = qz(rnd.uniform(20, 940)), qz(rnd.uniform(220, 390))
        dl = rnd.uniform(0, 3)
        glow = disc(fx + 2, fy + 2, 9, "#eaff8a", ' opacity=".3"')
        flies.append(f'<g class="ff" style="animation-delay:-{dl:.2f}s">{glow}{rect(fx, fy, 4, 4, "#f6ffb8")}</g>')
    d.css.append("@keyframes ff{0%,100%{opacity:.1;transform:translate(0,0)}50%{opacity:1;transform:translate(8px,-12px)}}"
                 ".ff{animation:ff 3.2s steps(8,end) infinite}")
    d.add(f'<g class="nshow">{"".join(flies)}</g>')

    # --- thought bubble cycling through ideas
    d.add(f'<path d="{notched(184, 198, 12, 12)}" fill="{P["ink"]}"/><path d="{notched(186, 200, 8, 8, 2)}" fill="#ffffff"/>')
    d.add(f'<path d="{notched(194, 176, 20, 20)}" fill="{P["ink"]}"/><path d="{notched(198, 180, 12, 12)}" fill="#ffffff"/>')
    d.add(f'<path d="{notched(212, 126, 116, 52, 8)}" fill="{P["ink"]}"/><path d="{notched(216, 130, 108, 44, 8)}" fill="#ffffff"/>')
    bx, byy = 270, 152
    ideas = [
        text("?", bx - 10, byy - 14, 4, P["blue"]),
        sprite(BULB, bx - 12, byy - 15, 3, {"K": P["ink"], "Y": P["gold"], "W": "#ffffff", "G": "#9a96a6"}),
        text("</>", bx, byy - 10, 3, P["green"], "middle"),
        sprite(LAMBDA, bx - 10, byy - 13, 3, {"K": P["accent"]}),
        text("!", bx - 10, byy - 14, 4, P["accent"]),
    ]
    n_id, slot = len(ideas), 1.5
    d.css.append(f"@keyframes idea{{0%{{opacity:1}}{100 / n_id:.3f}%{{opacity:0}}100%{{opacity:0}}}}"
                 f".idea{{animation:idea {n_id * slot}s steps(1,end) infinite}}")
    for k, g in enumerate(ideas):
        delay = -((n_id - k) % n_id) * slot
        d.add(f'<g class="idea" style="animation-delay:{delay:.2f}s"><g class="bob" style="animation-duration:.75s">{g}</g></g>')

    # --- title with a per-letter wave + subtitle
    name = p["display_name"]
    d.defs.append(f'<linearGradient id="tg" x1="0" y1="0" x2="0" y2="1"><stop offset=".5" stop-color="{P["accent_hi"]}"/>'
                  f'<stop offset=".5" stop-color="{P["title"]}"/></linearGradient>')
    tx = round(480 - tw(name, 8) / 2)
    d.css.append("@keyframes wave{0%,100%{transform:translateY(0)}25%{transform:translateY(-8px)}50%{transform:translateY(0)}}"
                 ".wave{animation:wave 2.4s steps(6,end) infinite}")
    for i, ch in enumerate(name):
        letter = outlined(d, ch, tx + i * 48, 20, 8, "url(#tg)", P["ink"], o=4, drop=(6, 6), drop_fill=P["gold"])
        d.add(f'<g class="wave" style="animation-delay:{i * .12:.2f}s">{letter}</g>')
    sub = f'{p["class"]} ★ LV.{p["level"]} ★ {p["location"]}'
    ssc = 3 if tw(sub, 3) < 900 else 2
    d.add(outlined(d, sub, 480, 98, ssc, P["cream"], P["ink"], o=3, anchor="middle"))

    # --- NPC dialog (parchment) with typewriter text
    dx, dy, dw, dh = 432, 148, 500, 146
    d.add(frame(dx, dy, dw, dh, P))
    plate = p["display_name"]
    d.add(f'<path d="{notched(dx + 18, dy - 16, tw(plate, 2) + 28, 30)}" fill="{P["ink"]}"/>'
          f'<path d="{notched(dx + 22, dy - 12, tw(plate, 2) + 20, 22)}" fill="{P["accent"]}"/>'
          + text(plate, dx + 32, dy - 8, 2, P["cream"]))
    cycle = 14
    body, tcss, t_end = typing(p["banner_dialog"], dx + 26, dy + 34, 2, 30, P["parchment"], P["ink"], cycle, "bt")
    d.add(body)
    d.css.append(tcss)
    arrow, acss = next_arrow(dx + dw - 36, dy + dh - 30, 2, P["accent"], cycle, t_end, "bt")
    d.add(arrow)
    d.css.append(acss)

    # --- PRESS START button (gets "pressed" every few seconds)
    ps = "PRESS START TO EXPLORE"
    bw = tw(ps, 3) + 48
    bx0 = round(480 - bw / 2)
    btn = (f'<path d="{notched(bx0, 348, bw, 44)}" fill="{P["ink"]}"/>'
           f'<path d="{notched(bx0 + 4, 352, bw - 8, 36)}" fill="{P["accent"]}"/>'
           + rect(bx0 + 8, 352, bw - 16, 4, P["accent_hi"]) + rect(bx0 + 8, 382, bw - 16, 6, P["accent_lo"])
           + outlined(d, ps, 480, 360, 3, P["cream"], P["accent_lo"], o=3, anchor="middle"))
    d.css.append("@keyframes press{0%,88%,100%{transform:translateY(0)}90%,96%{transform:translateY(4px)}}"
                 ".press{animation:press 3s steps(1,end) infinite}"
                 "@keyframes nudgeL{0%,100%{transform:translateX(0)}50%{transform:translateX(8px)}}"
                 "@keyframes nudgeR{0%,100%{transform:translateX(0)}50%{transform:translateX(-8px)}}"
                 ".nl{animation:nudgeL .8s steps(2,end) infinite}.nr{animation:nudgeR .8s steps(2,end) infinite}")
    d.add(f'<g class="press">{btn}</g>')
    d.add(f'<g class="nl">{outlined(d, "►", bx0 - 36, 360, 3, P["gold"], P["ink"], o=3)}</g>'
          f'<g class="nr">{outlined(d, "◄", bx0 + bw + 18, 360, 3, P["gold"], P["ink"], o=3)}</g>')

    # --- outer ink border
    d.add(f'<path d="{notched(0, 0, W, H, 8)}{notched(4, 4, W - 8, H - 8, 8)}" fill="{P["ink"]}" fill-rule="evenodd"/>')
    d.label = (f'{p["display_name"]} - {p["class"].title()}, {p["location"]}. A pixel cat reads a book in a green meadow. '
               + " ".join(s.strip(" *") for s in p["banner_dialog"]))
    return d.svg()


# ------------------------------------------------------------------- other assets
def resolve_bar(bar):
    v = int(bar["value"])
    m = bar["max"]
    if m == "auto":
        m = max(500, math.ceil((v + 1) / 500) * 500)
    return v, int(m)


def portrait_box(d, P, x, y, size=152, sc=4):
    """Framed portrait: ink frame, mini meadow backdrop, cat, sparkle."""
    inner = size - 8
    out = [f'<path d="{notched(x, y, size, size)}" fill="{P["ink"]}"/>',
           mini_meadow(x + 4, y + 4, inner, inner, P)]
    off = (inner - 32 * sc) // 2
    out.append(cat_portrait(d, P, x + 4 + off, y + 4 + off + 4, sc))
    out.append(sparkle(x + 10, y + 12, 3))
    return "".join(out)


def build_status(p, P):
    W, H = 460, 310
    d = Doc(W, H, "")
    d.add(frame(0, 0, W, H, P))
    d.add(portrait_box(d, P, 20, 20))
    d.add(outlined(d, p["display_name"], 188, 28, 4, P["title"], P["parchment"], o=1, drop=(4, 4), drop_fill=P["gold"]))
    d.add(text(p["class"], 188, 72, 2, P["forest"]))
    d.add(text(f'LV.{p["level"]}', 188, 98, 3, P["ink"]))
    d.add(text(p["location"], 188, 132, 2, P["ink_dim"]))
    for i, bar in enumerate(p["bars"]):
        y = 186 + i * 40
        v, m = resolve_bar(bar)
        col = P[bar["color"]]
        d.add(text(f'{bar["key"]} {bar["name"]}', 28, y, 2, col))
        d.add(text(f"{v}/{m}", 432, y, 2, P["ink"], "end"))
        n = 34
        filled = max(0, min(n, round(v / m * n))) if m else 0
        bar_svg, bcss = seg_bar(30, y + 18, n, filled, col, P["empty"], f"b{i}", delay0=0.3 + i * 0.5, step=0.03,
                                ink=P["ink"])
        d.add(bar_svg)
        d.css.append(bcss)
    d.label = f'{p["display_name"]}, {p["class"].title()}, {p["location"]}. ' + ", ".join(
        f'{x["key"]} {x["name"].lower()} {resolve_bar(x)[0]} of {resolve_bar(x)[1]}' for x in p["bars"])
    return d.svg()


def build_stats(p, P):
    W, H = 460, 310
    d = Doc(W, H, "")
    d.add(frame(0, 0, W, H, P))
    d.add(outlined(d, "ATTRIBUTES", 28, 26, 3, P["title"], P["parchment"], o=1, drop=(3, 3), drop_fill=P["gold"]))
    total = sum(int(s["value"]) for s in p["stats"])
    d.add(text(f"TOTAL {total}", 432, 32, 2, P["ink_dim"], "end"))
    for i, st in enumerate(p["stats"][:4]):
        y = 70 + i * 52
        col = P[st["color"]]
        v = max(0, min(20, int(st["value"])))
        d.add(text(st["key"], 28, y, 3, col))
        bar_svg, bcss = seg_bar(98, y + 2, 20, v, col, P["empty"], f"s{i}", h=16, delay0=0.3 + i * 0.35,
                                step=0.03, ink=P["ink"])
        d.add(bar_svg)
        d.css.append(bcss)
        d.add(text(f"{v:>2}", 432, y, 3, P["ink"], "end"))
        d.add(text(st["desc"], 98, y + 26, 2, P["ink_dim"]))
    d.add(sparkle(400, 272, 2, P["gold"]))
    d.label = "Attributes: " + ", ".join(f'{s["key"]} {s["value"]} of 20 ({s["desc"].lower()})' for s in p["stats"])
    return d.svg()


def build_dialog(p, P):
    W, H = 960, 84 + 38 * len(p["bio_dialog"])
    d = Doc(W, H, " ".join(s.strip(" *~") for s in p["bio_dialog"]))
    d.add(frame(0, 14, W, H - 14, P))
    name = p["display_name"]
    d.add(f'<path d="{notched(200, 0, tw(name, 2) + 28, 30)}" fill="{P["ink"]}"/>'
          f'<path d="{notched(204, 4, tw(name, 2) + 20, 22)}" fill="{P["accent"]}"/>'
          + text(name, 214, 8, 2, P["cream"]))
    cycle = 18
    body, tcss, t_end = typing(p["bio_dialog"], 40, 54, 3, 38, P["parchment"], P["ink"], cycle, "dt", start=0.5, cps=18)
    d.add(body)
    d.css.append(tcss)
    arrow, acss = next_arrow(916, H - 32, 2, P["accent"], cycle, t_end, "dt")
    d.add(arrow)
    d.css.append(acss)
    return d.svg(clip=False)


def build_header(title, icon, P, accent):
    W, H = 960, 64
    d = Doc(W, H, title.title())
    rnd = random.Random(title)
    d.add(f'<path d="{notched(0, 0, W, H, 8)}" fill="{P["ink"]}"/>',
          f'<path d="{notched(4, 4, W - 8, H - 8, 4)}" fill="{P["wood"]}"/>',
          rect(8, 4, W - 16, 4, P["wood_light"]), rect(8, H - 12, W - 16, 8, P["wood_dark"]))
    grain = [px(qz(rnd.uniform(16, W - 80)), qz(rnd.uniform(14, 46)), qz(rnd.uniform(24, 90)), 2) for _ in range(34)]
    d.add(path(grain, P["wood_dark"], ' opacity=".55"'))
    for nx in (20, W - 28):
        d.add(rect(nx, 26, 8, 8, P["ink"]), rect(nx, 26, 4, 4, P["wood_light"]))
    t = f"{icon}  {title}  {icon}"
    width = tw(t, 3)
    x0 = round(480 - width / 2)
    d.add(outlined(d, title, 480, 20, 3, P["cream"], P["ink"], o=3, anchor="middle"))
    d.add(f'<g class="bob" style="animation-duration:1.6s">{outlined(d, icon, x0, 20, 3, accent, P["ink"], o=3)}</g>')
    d.add(f'<g class="bob" style="animation-duration:1.6s;animation-delay:-.8s">'
          f'{outlined(d, icon, x0 + width - tw(icon, 3), 20, 3, accent, P["ink"], o=3)}</g>')
    return d.svg()


def build_save(P):
    W, H = 960, 244
    d = Doc(W, H, "Save point: progress saved. Keep moving forward! Choose a portal below.")
    d.add(frame(0, 0, W, H, P))
    d.defs.append('<radialGradient id="cg"><stop offset="0" stop-color="#7ff5d6" stop-opacity=".75"/>'
                  '<stop offset="1" stop-color="#7ff5d6" stop-opacity="0"/></radialGradient>')
    d.add('<circle class="pulse" cx="480" cy="66" r="78" fill="url(#cg)"/>')
    # grassy mound under the pedestal
    mound = []
    for xx in range(380, 584, 4):
        top = qz(132 + ((xx + 2 - 480) / 100) ** 2 * 14)
        mound.append(px(xx, top, 4, 148 - top))
    d.add(path(mound, P["hill_near"][1]), rect(384, 146, 196, 4, P["hill_near"][2]))
    cm = {"K": P["ink"], "W": "#ffffff", "c": "#c6fff0", "C": "#3fd6b0", "D": "#1f8a7a", "h": "#b9b2a6", "H": "#8c857a"}
    d.css.append("@keyframes fl{0%,100%{transform:translateY(0)}50%{transform:translateY(-8px)}}"
                 ".float{animation:fl 2.4s steps(4,end) infinite}")
    d.add(f'<g class="float">{sprite(CRYSTAL, 450, 22, 5, cm)}</g>')
    d.add(sprite(PEDESTAL, 430, 114, 5, cm))
    # three sparks orbiting the crystal
    pts = [(math.cos(a) * 80, math.sin(a) * 22) for a in [i * math.pi / 4 for i in range(8)]]
    frames = "".join(f"{i * 12.5:.1f}%{{transform:translate({qz(x)}px,{qz(y)}px)}}" for i, (x, y) in enumerate(pts))
    d.css.append(f"@keyframes orb{{{frames}100%{{transform:translate({qz(pts[0][0])}px,{qz(pts[0][1])}px)}}}}"
                 ".orb{animation:orb 3.6s steps(1,end) infinite}")
    for k, col in enumerate([P["gold"], "#7ff5d6", "#f7a1c0"]):
        d.add(f'<g class="orb" style="animation-delay:-{k * 1.2:.1f}s">{rect(476, 62, 8, 8, P["ink"])}{rect(478, 64, 4, 4, col)}</g>')
    rnd = random.Random(3)
    for _ in range(10):
        sx, sy = rnd.randrange(300, 660, 4), rnd.randrange(16, 120, 4)
        if 400 < sx < 560:
            continue
        d.add(sparkle(sx, sy, 2, rnd.choice([P["gold"], "#7ff5d6", P["accent_hi"]]), rnd.uniform(0, 1.2)))
    d.add(outlined(d, "★ SAVE POINT ★", 480, 158, 3, P["title"], P["parchment"], o=1, anchor="middle", drop=(3, 3),
                   drop_fill=P["gold"]))
    d.add(text("PROGRESS SAVED. KEEP MOVING FORWARD!", 480, 190, 2, P["green"], "middle"))
    d.add(f'<g class="blink" style="animation-duration:1.4s">'
          f'{text("CHOOSE A PORTAL BELOW TO CONTINUE ▼", 480, 212, 2, P["ink_dim"], "middle")}</g>')
    return d.svg()


def build_avatar(P):
    """Plain square avatar you can also upload as your GitHub profile picture."""
    W = H = 256
    d = Doc(W, H, "Pixel art cat avatar")
    d.add(mini_meadow(0, 0, W, H, P))
    d.add(cat_portrait(d, P, 16, 28, 7, blink=True))
    d.add(sparkle(14, 18, 5))
    return d.svg(clip=False)


# ------------------------------------------------------------------ icon sprites
ICON_FILM = (  # video retrieval: film frame + magnifying glass
    "KKKKKKKKKKKK....",
    "KwKwKwKwKwKK....",
    "KSSSSSSSSSSK....",
    "KSSSSSSyySSK....",
    "KSSSSSSyySSK....",
    "KSSSGSSSSSSK....",
    "KSSGGGSSKKKKK...",
    "KSGGGGGKLLLLLK..",
    "KGGGGGKLLlLLLLK.",
    "KwKwKwKLlLLLLLK.",
    "KKKKKKKLLLLLLLK.",
    "......KLLLLLLLK.",
    ".......KLLLLLK..",
    "......KKKKKKK...",
    ".....KHK........",
    "....KHK.........",
)
ICON_BOOK = (
    "................",
    ".KKKKK....KKKKK.",
    "KQQQQQKKKKQQQQQK",
    "KQqqqQQKKQQqqqQK",
    "KQQQQQQKKQQQQQQK",
    "KQqqqqQKKQqqqqQK",
    "KQQQQQQKKQQQQQQK",
    "KQqqqQQKKQQqqqQK",
    "KQQQQQQKKQQQQQQK",
    "KQqqqqQKKQqqqqQK",
    "KQQQQQQKKQQQQQQK",
    "KKKKKQQKKQQKKKKK",
    ".RRRRKKKKKKRRRR.",
    "..RRRRRRRRRRRR..",
    "................",
    "................",
)
ICON_CHEST = (
    "................",
    "..KKKKKKKKKKKK..",
    ".KPPPPPPPPPPPPK.",
    "KPpPPPPPPPPPPpPK",
    "KPPPPPPPPPPPPPPK",
    "KKKKKKKGGKKKKKKK",
    "KPPPPPKGGKPPPPPK",
    "KPpPPKGKKGKPPpPK",
    "KPPPPKGKKGKPPPPK",
    "KPpPPKGGGGKPPpPK",
    "KPPPPPKKKKPPPPPK",
    "KPpPPPPPPPPPPpPK",
    "KPPPPPPPPPPPPPPK",
    "KKKKKKKKKKKKKKKK",
    "................",
    "................",
)
ICON_BRAIN = (
    "....KKKK.KKKK...",
    "..KKPPPPKPPPPKK.",
    ".KPPpPPPKPPpPPPK",
    "KPPPPPpPKPPPPpPK",
    "KPpPPPPPKPPpPPPK",
    "KPPPPpPPKPPPPPpK",
    "KPpPPPPPKPpPPPPK",
    ".KPPPpPPKPPPpPK.",
    "..KKPPPPKPPPPKK.",
    "....KKKKKKKKK...",
    "......KCCK......",
    "......KCCK......",
    ".......KK.......",
)
ICON_EYE = (
    ".....KKKKKK.....",
    "...KKWWWWWWKK...",
    "..KWWWWBBWWWWK..",
    ".KWWWBBBBBBWWWK.",
    "KWWWBBDDDDBBWWWK",
    "KWWWBBDlDDBBWWWK",
    ".KWWWBBBBBBWWWK.",
    "..KWWWWBBWWWWK..",
    "...KKWWWWWWKK...",
    ".....KKKKKK.....",
)
ICON_BUBBLE = (
    ".KKKKKKKKKKKKKK.",
    "KWWWWWWWWWWWWWWK",
    "KWqqqWqqqqqWqqWK",
    "KWWWWWWWWWWWWWWK",
    "KWqqqqqWqqqWqqWK",
    "KWWWWWWWWWWWWWWK",
    "KWqqqWqqqqqqWWWK",
    "KWWWWWWWWWWWWWWK",
    ".KKKKWWKKKKKKKK.",
    "....KWK.........",
    "....KK..........",
)
ICON_HAND = (
    "....KK........",
    "...KWWK.......",
    "...KWWK.......",
    "...KWWK.......",
    "...KWWKKKKK...",
    "...KWWKWWKWWK.",
    ".KKKWWWWWWWWWK",
    "KWWKWWWWWWWWWK",
    "KWWWWWWWWWWWWK",
    ".KWWWWWWWWWWWK",
    ".KWWWWWWWWWWK.",
    "..KWWWWWWWWWK.",
    "...KWWWWWWWK..",
    "...KKKKKKKKK..",
)
FLAME = (
    "...RR...", "..RRR...", "..ROR.R.", ".ROORRR.", ".ROYYOR.",
    "RROYYORR", "ROYYYYOR", "ROYWWYOR", ".RYWWYR.", "..RRRR..",
)
CAT_HEAD_MINI = (  # caterpillar head / body (8x8, drawn at 2x)
    ".K....K.", "..KKKK..", ".KRRRRK.", "KRWRRWRK", "KRKRRKRK", "KRRRRRRK", ".KRRRRK.", "..KKKK..",
)
CAT_SEG = ("........", "..KKKK..", ".KOOOOK.", "KOOYOOOK", "KOOOOOOK", "KOOOOYOK", ".KOOOOK.", "..KKKK..")
TILE_DECOR = {
    1: (".......", ".......", "...g...", ".g.g.g.", "..ggg..", "...g...", "......."),
    2: (".......", "...p...", "..pyp..", "...p...", "...g...", "..gg...", "......."),
    3: (".p.....", "pyp..w.", ".p..wyw", ".g...w.", ".g...g.", "gg..gg.", "......."),
    4: ("...G...", "..GGG..", ".GGGGG.", "..GGG..", ".GGGGG.", "...T...", "...T..."),
}
TILE_BG = {0: "#e7d2a2", 1: "#c5e8a0", 2: "#8fd16a", 3: "#4fa83f", 4: "#2f7a32"}
TILE_C = {1: {"g": "#3f9a52"}, 2: {"p": "#f7a1c0", "y": "#f6d365", "g": "#2f7a32"},
          3: {"p": "#f7a1c0", "y": "#f6d365", "w": "#ffffff", "g": "#1f5e44"},
          4: {"G": "#b9ea6a", "T": "#5a3a26"}}
LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}


def plate(x, y, label, fill, P, sc=2, ink_text=None):
    w = tw(label, sc) + 24
    h = 7 * sc + 12
    return (f'<path d="{notched(x, y, w, h)}" fill="{P["ink"]}"/>'
            f'<path d="{notched(x + 3, y + 3, w - 6, h - 6, 3)}" fill="{fill}"/>'
            + rect(x + 6, y + 3, w - 12, 2, "#ffffff", ' opacity=".35"')
            + text(label, x + 12, y + 6, sc, ink_text or P["cream"])), w


def pin(x, y, P, color):
    return (f'<path d="{notched(x, y, 20, 20)}" fill="{P["ink"]}"/>'
            f'<path d="{notched(x + 3, y + 3, 14, 14, 3)}" fill="{color}"/>' + rect(x + 6, y + 6, 4, 4, "#ffffff", ' opacity=".7"'))


# ------------------------------------------------------------------- quest board
def build_quest(q, P):
    W, H = 960, 184
    status = q["status"].upper()
    d = Doc(W, H, f'{q["tag"]}: {q["title"]} - {status}. ' + " ".join(q["desc"]))
    mystery = q.get("mystery", False)
    d.add(frame(0, 12, W, H - 12, P))
    d.add(pin(40, 2, P, P["accent"]), pin(W - 60, 2, P, P["accent"]))

    # icon tile
    d.add(f'<path d="{notched(24, 40, 120, 120)}" fill="{P["ink"]}"/>')
    if mystery:
        d.add(rect(28, 44, 112, 112, "#1d1640"))
        rnd = random.Random(q["title"])
        for _ in range(14):
            d.add(rect(rnd.randrange(32, 132, 4), rnd.randrange(48, 150, 4), 4, 4, "#fff3c4",
                       f' class="tw" style="animation-delay:{rnd.uniform(0, 3):.1f}s"'))
        d.defs.append('<radialGradient id="mg"><stop offset="0" stop-color="#b48cff" stop-opacity=".7"/>'
                      '<stop offset="1" stop-color="#b48cff" stop-opacity="0"/></radialGradient>')
        d.add('<circle class="pulse" cx="84" cy="104" r="54" fill="url(#mg)"/>')
    else:
        d.add(mini_meadow(28, 44, 112, 112, P))
    icon = {"film": ICON_FILM, "book": ICON_BOOK, "chest": ICON_CHEST}[q["icon"]]
    cm = {"K": P["ink"], "w": P["parchment_hi"], "S": "#7fbdea", "y": P["gold"], "G": P["mount_front"][0],
          "L": "#cfe8ff", "l": "#ffffff", "H": P["wood"], "Q": P["parchment_hi"], "q": "#b89a6a", "R": P["accent"],
          "P": "#6b4fa0", "p": "#9b7fd0"}
    if mystery:
        d.css.append("@keyframes shake{0%,84%,100%{transform:translateX(0)}86%,94%{transform:translateX(-4px)}"
                     "90%,98%{transform:translateX(4px)}}.shake{animation:shake 3s steps(1,end) infinite}"
                     "@keyframes rise{0%{transform:translateY(0);opacity:0}20%{opacity:1}100%{transform:translateY(-36px);opacity:0}}"
                     ".rise{animation:rise 2.4s steps(9,end) infinite}")
        d.add(f'<g class="shake">{sprite(icon, 36, 60, 6, cm)}</g>')
        for k, (qx, qy) in enumerate([(44, 92), (118, 84), (80, 70)]):
            d.add(f'<g class="rise" style="animation-delay:-{k * .8:.1f}s">{text("?", qx, qy, 2, "#fff3c4")}</g>')
    else:
        d.add(f'<g class="bob" style="animation-duration:1.6s">{sprite(icon, 36, 54, 6, cm)}</g>')
        d.add(sparkle(118, 50, 2, P["gold"]))

    # text block
    tag_fill = P[q["tag_color"]] if q.get("tag_color") else (P["accent"] if q["tag"].startswith("MAIN") else "#6b4fa0")
    tag_svg, _ = plate(168, 28, q["tag"], tag_fill, P)
    d.add(tag_svg)
    title_fill = "#6b4fa0" if mystery else P["ink"]
    title_svg = text(q["title"], 168, 68, 3, title_fill)
    d.add(f'<g class="flick">{title_svg}</g>' if mystery else title_svg)
    for i, line in enumerate(q["desc"][:2]):
        d.add(text(line, 168, 100 + i * 20, 2, P["ink_dim"]))
    d.add(text("LOOT", 168, 150, 2, P["ink_dim"]))
    x = 226
    for item in q["loot"]:
        w = tw(item, 2) + 16
        d.add(f'<path d="{notched(x, 144, w, 26, 3)}" fill="{P["ink"]}"/>'
              f'<path d="{notched(x + 2, 146, w - 4, 22, 3)}" fill="{P["well"]}"/>'
              + text(item, x + 8, 150, 2, P["ink"]))
        x += w + 8

    # right column: difficulty, status stamp, button
    d.add(text("DIFFICULTY", 756, 32, 2, P["ink_dim"]))
    diff = q.get("difficulty")
    for i in range(5):
        if diff is None:
            d.add(f'<g class="blink" style="animation-duration:1.2s;animation-delay:-{i * .24:.2f}s">'
                  f'{text("?", 756 + i * 22, 54, 3, "#6b4fa0")}</g>')
        elif i < diff:
            d.add(outlined(d, "★", 756 + i * 22, 54, 3, P["gold"], P["ink"], o=2))
        else:
            d.add(text("★", 756 + i * 22, 54, 3, P["empty"]))
    done = status == "COMPLETED"
    stamp_fill = P["green"] if done else P["orange"]
    sx, sw = 756, 180
    d.add(f'<path d="{notched(sx, 88, sw, 32)}" fill="{P["ink"]}"/><path d="{notched(sx + 3, 91, sw - 6, 26, 3)}" fill="{stamp_fill}"/>')
    if done:
        d.add(text("★ COMPLETED", sx + sw // 2, 97, 2, P["cream"], "middle"))
        d.add(f'<clipPath id="stc"><rect x="{sx + 3}" y="91" width="{sw - 6}" height="26"/></clipPath>'
              f'<g clip-path="url(#stc)"><rect class="shine" x="{sx - 20}" y="91" width="8" height="26" fill="#fff" opacity=".5"/></g>')
        d.css.append(f"@keyframes shine{{0%{{transform:translateX(0)}}50%,100%{{transform:translateX({sw + 40}px)}}}}"
                     ".shine{animation:shine 3s steps(20,end) infinite}")
    else:
        d.add(text("IN PROGRESS", sx + 14, 97, 2, P["cream"]))
        for k in range(3):
            d.add(rect(sx + 152 + k * 8, 107, 4, 4, P["cream"],
                       f' class="blink" style="animation-duration:1.2s;animation-delay:-{(2 - k) * .3:.1f}s"'))
    by = 130
    if q.get("url"):
        btn = (f'<path d="{notched(sx, by, sw, 40)}" fill="{P["ink"]}"/>'
               f'<path d="{notched(sx + 3, by + 3, sw - 6, 34, 3)}" fill="{P["accent"]}"/>'
               + rect(sx + 6, by + 3, sw - 12, 3, P["accent_hi"]) + rect(sx + 6, by + 31, sw - 12, 6, P["accent_lo"])
               + text("VIEW REPO ►", sx + sw // 2, by + 12, 2, P["cream"], "middle"))
        d.css.append("@keyframes press{0%,86%,100%{transform:translateY(0)}88%,95%{transform:translateY(3px)}}"
                     ".press{animation:press 3.2s steps(1,end) infinite}")
        d.add(f'<g class="press">{btn}</g>')
    else:
        d.add(f'<path d="{notched(sx, by, sw, 40)}" fill="{P["ink"]}"/>'
              f'<path d="{notched(sx + 3, by + 3, sw - 6, 34, 3)}" fill="{P["ink_dim"]}"/>'
              + f'<g class="blink" style="animation-duration:1.6s">{text("LOCKED · SOON", sx + sw // 2, by + 13, 2, P["cream"], "middle")}</g>')
    return d.svg()


# ------------------------------------------------------------------- skill tree
def build_skill_tree(p, P):
    tree = p["interests"]
    W, H = 960, 444
    ai, hci, kids = tree["ai"], tree["hci"], tree["ai_children"]
    d = Doc(W, H, "Research skill tree. Passionate about and currently exploring: Artificial Intelligence ("
            + ", ".join(k["alt"] for k in kids) + ") and Human-Computer Interaction.")
    d.add(frame(0, 0, W, H, P))
    d.add(outlined(d, tree["title"], 480, 24, 3, P["title"], P["parchment"], o=1, anchor="middle", drop=(3, 3),
                   drop_fill=P["gold"]))
    d.add(text(tree["subtitle"], 480, 54, 2, P["ink_dim"], "middle"))

    icons = {"brain": (ICON_BRAIN, {"K": P["ink"], "P": "#f7a1c0", "p": "#e0679a", "C": "#d0559a"}, 4),
             "eye": (ICON_EYE, {"K": P["ink"], "W": "#ffffff", "B": P["blue"], "D": P["ink"], "l": "#ffffff"}, 4),
             "bubble": (ICON_BUBBLE, {"K": P["ink"], "W": "#ffffff", "q": P["ink_dim"]}, 4),
             "hand": (ICON_HAND, {"K": P["ink"], "W": "#ffffff"}, 4),
             "bulb": (BULB, {"K": P["ink"], "Y": P["gold"], "W": "#ffffff", "G": "#9aa3ad"}, 6)}

    def node(cx, top, n, accent):
        rows, cm, sc = icons[n["icon"]]
        size = 92
        x0 = cx - size // 2
        out = [f'<path d="{notched(x0 - 6, top - 6, size + 12, size + 12, 6)}" fill="{accent}" class="pulse"/>',
               f'<path d="{notched(x0, top, size, size)}" fill="{P["ink"]}"/>',
               mini_meadow(x0 + 4, top + 4, size - 8, size - 8, P)]
        sw, sh = max(len(r) for r in rows) * sc, len(rows) * sc
        out.append(f'<g class="bob" style="animation-duration:1.4s;animation-delay:-{random.Random(n["name"]).uniform(0, 1.4):.2f}s">'
                   f'{sprite(rows, cx - sw // 2, top + (size - sh) // 2, sc, cm)}</g>')
        out.append(text(n["name"], cx + 2, top + size + 18, 2, P["gold"], "middle")
                   + text(n["name"], cx, top + size + 16, 2, accent, "middle"))
        taglines = n["tagline"] if isinstance(n["tagline"], list) else [n["tagline"]]
        for i, line in enumerate(taglines):
            out.append(text(line, cx, top + size + 38 + i * 20, 2, P["ink_dim"], "middle"))
        return "".join(out)

    ax, ai_top = 400, 92
    xs = [150, 400, 650]
    hx, hci_top = 836, 186
    child_top, bus_y, edge0 = 280, 256, 244
    link_y = ai_top + 42
    ink, well = P["ink"], P["well"]
    # AI -> children: trunk, bus, drops
    edges = [rect(ax - 4, edge0, 8, bus_y - edge0 + 8, ink), rect(xs[0] - 4, bus_y, xs[-1] - xs[0] + 8, 8, ink)]
    edges += [rect(x - 4, bus_y, 8, child_top - 6 - bus_y, ink) for x in xs]
    edges += [rect(ax - 2, edge0 + 2, 4, bus_y - edge0 + 4, well), rect(xs[0] - 2, bus_y + 2, xs[-1] - xs[0] + 4, 4, well)]
    edges += [rect(x - 2, bus_y + 2, 4, child_top - 8 - bus_y, well) for x in xs]
    # AI & HCI: elbow link from the AI node to the HCI node
    lx0 = ax + 46 + 6
    edges += [rect(lx0, link_y, hx + 4 - lx0, 8, ink), rect(hx - 4, link_y, 8, hci_top - 6 - link_y, ink),
              rect(lx0, link_y + 2, hx + 2 - lx0, 4, well), rect(hx - 2, link_y + 2, 4, hci_top - 8 - link_y, well)]
    d.add("".join(edges))
    routes = [[(ax - 4, edge0), (ax - 4, bus_y), (x - 4, bus_y), (x - 4, child_top - 14)] for x in xs]
    routes.append([(lx0, link_y), (hx - 4, link_y), (hx - 4, hci_top - 14)])
    for k, pts in enumerate(routes):
        lengths = [abs(bx - ax_) + abs(by - ay) for (ax_, ay), (bx, by) in zip(pts, pts[1:])]
        total, acc = sum(lengths) or 1, 0
        frames = [f"0%{{transform:translate({pts[0][0]}px,{pts[0][1]}px)}}"]
        for (bx, by), seg in zip(pts[1:], lengths):
            acc += seg
            frames.append(f"{acc / total * 100:.1f}%{{transform:translate({bx}px,{by}px)}}")
        d.css.append(f"@keyframes en{k}{{{''.join(frames)}}}.en{k}{{animation:en{k} 2.4s steps(24,end) infinite}}")
        for j in range(2):
            d.add(f'<g class="en{k}" style="animation-delay:-{j * 1.2:.1f}s">{rect(0, 0, 8, 8, P["ink"])}'
                  f'{rect(2, 2, 4, 4, P["gold"])}</g>')
    # the "&" badge on the AI-HCI link
    bx = (lx0 + hx) // 2 - 22
    d.add(f'<g class="bob" style="animation-duration:1.8s"><path d="{notched(bx, link_y - 18, 44, 44)}" fill="{ink}"/>'
          f'<path d="{notched(bx + 3, link_y - 15, 38, 38, 3)}" fill="{P["gold"]}"/>'
          + text("&", bx + 22, link_y - 6, 3, ink, "middle") + "</g>")
    d.add(node(ax, ai_top, ai, P["accent"]))
    for x, n, col in zip(xs, kids, [P["blue"], P["green"], P["orange"]]):
        d.add(node(x, child_top, n, col))
    d.add(node(hx, hci_top, hci, P["pink"]))
    for x, y in [(60, 110), (900, 100), (760, 380), (560, 90), (200, 150)]:
        d.add(sparkle(x, y, 3, P["gold"], random.Random(x).uniform(0, 1.2)))
    return d.svg()


SWORD = ("..........KK", ".........KWK", "........KWLK", ".......KWLK.", "......KWLK..", ".K...KWLK...",
         "KYK.KWLK....", ".KYKWLK.....", "..KYYK......", "..KBKYK.....", ".KBK.KYK....", "KBK...K.....")
SHIELD = ("KKKKKKKKKKKK", "KBBBBBYYYYYK", "KBWBBBYYYYYK", "KBBBBBYYYYYK", "KBBBBBYYYYYK", "KYYYYYBBBBBK",
          "KYYYYYBBBBBK", ".KYYYYBBBBK.", ".KYYYYBBBBK.", "..KYYYBBBK..", "...KYYBBK...", "....KKKK....")
POTION = ("....KK....", "...KBBK...", "...KKKK...", "...KWWK...", "..KWWWWK..", ".KWWWWWWK.", "KWGGGGGGWK",
          "KGGWGGGGGK", "KGGGGGGGGK", "KGGGGGWGGK", ".KGGGGGGK.", "..KKKKKK..")


def build_inventory(p, P):
    bags = p["inventory"]
    W, pw, gap = 960, 304, 24
    y0, pitch, n = 88, 50, max(len(b["items"]) for b in bags)
    H = y0 + n * pitch + 14
    d = Doc(W, H, "Inventory. " + " ".join(f'{b["title"].title()} ({b["subtitle"].lower()}): '
                                           + ", ".join(i["name"].title() for i in b["items"]) + "." for b in bags))
    icon_maps = {
        "sword": (SWORD, {"K": P["ink"], "W": "#ffffff", "L": "#b8c4cf", "Y": P["gold"], "B": P["wood_dark"]}),
        "shield": (SHIELD, {"K": P["ink"], "B": P["blue"], "Y": P["gold"], "W": "#ffffff"}),
        "potion": (POTION, {"K": P["ink"], "B": P["wood"], "W": "#dff3ff", "G": P["green"]}),
    }
    steps = len(bags[0]["items"])
    frames = "".join(f"{i * 100 / steps:.1f}%{{transform:translateY({i * pitch}px)}}" for i in range(steps))
    period = steps * 1.1
    d.css.append(f"@keyframes cur{{{frames}100%{{transform:translateY(0)}}}}"
                 f".cur{{animation:cur {period:.1f}s steps(1,end) infinite}}")
    for b_i, bag in enumerate(bags):
        x = b_i * (pw + gap)
        d.add(frame(x, 0, pw, H, P))
        rows, cm = icon_maps[bag["icon"]]
        d.add(f'<g class="bob" style="animation-duration:1.6s;animation-delay:-{b_i * .5:.1f}s">{sprite(rows, x + 22, 22, 3, cm)}</g>')
        d.add(outlined(d, bag["title"], x + 68, 20, 3, P["title"], P["parchment"], o=1, drop=(3, 3), drop_fill=P["gold"]))
        d.add(text(bag["subtitle"], x + 68, 50, 2, P["ink_dim"]))
        d.add("".join(rect(xx, 74, 8, 4, P["ink_dim"], ' opacity=".35"') for xx in range(x + 20, x + pw - 24, 14)))
        delay = f"animation-delay:-{b_i * period / 3:.2f}s"
        # moving highlight row (drawn below the items) and the blinking cursor (drawn above)
        hl = rect(x + 14, y0 - 4, pw - 28, pitch - 2, P["well"]) + rect(x + 14, y0 - 4, pw - 28, 2, P["ink_dim"], ' opacity=".25"')
        d.add(f'<g class="cur" style="{delay}">{hl}</g>')
        for i, item in enumerate(bag["items"]):
            sy = y0 + i * pitch
            sx = x + 40
            d.add(f'<path d="{notched(sx, sy - 2, 50, 46)}" fill="{P["ink"]}"/>'
                  f'<path d="{notched(sx + 3, sy + 1, 44, 40, 3)}" fill="{item["bg"]}"/>'
                  + rect(sx + 6, sy + 1, 38, 3, "#ffffff", ' opacity=".35"')
                  + rect(sx + 6, sy + 35, 38, 3, "#000000", ' opacity=".2"')
                  + text(item["abbr"], sx + 25, sy + 14, 2, item.get("fg", "#ffffff"), "middle"))
            d.add(text(item["name"], sx + 64, sy + 15, 2, P["ink"]))
        tw_x, tw_y = x + 40 + 42, y0 + random.Random(bag["title"]).randrange(n) * pitch - 2
        d.add(sparkle(tw_x, tw_y, 2, "#ffffff", 0.4 * b_i))
        d.add(f'<g class="cur" style="{delay}"><g class="blink" style="animation-duration:.8s">'
              f'{outlined(d, "►", x + 20, y0 + 14, 2, P["accent"], P["ink"], o=1)}</g></g>')
    return d.svg()


# ------------------------------------------------------------- github statistics
STATS_QUERY = """
query($l:String!){ user(login:$l){
  followers{totalCount}
  pullRequests{totalCount}
  issues{totalCount}
  repositoriesContributedTo(contributionTypes:[COMMIT,PULL_REQUEST,ISSUE,REPOSITORY]){totalCount}
  repositories(first:100, ownerAffiliations:OWNER, isFork:false, privacy:PUBLIC){
    totalCount
    nodes{ name stargazerCount
      languages(first:10, orderBy:{field:SIZE, direction:DESC}){ edges{ size node{ name color } } } } }
  contributionsCollection{
    totalCommitContributions
    contributionCalendar{ totalContributions
      weeks{ contributionDays{ date contributionCount contributionLevel } } } }
} }"""


def fetch_stats(login: str, token: str) -> dict:
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": STATS_QUERY, "variables": {"l": login}}).encode(),
        headers={"Authorization": f"bearer {token}", "Content-Type": "application/json",
                 "User-Agent": "pixel-profile-builder"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.load(resp)
    if data.get("errors"):
        raise RuntimeError(data["errors"])
    u = data["data"]["user"]
    langs: dict[str, dict] = {}
    for repo in u["repositories"]["nodes"]:
        if repo["name"].lower() == login.lower():  # skip this profile repo's own tooling
            continue
        for e in repo["languages"]["edges"]:
            item = langs.setdefault(e["node"]["name"], {"name": e["node"]["name"], "color": e["node"]["color"] or "#8b7f6a", "size": 0})
            item["size"] += e["size"]
    cc = u["contributionsCollection"]
    weeks = [[{"date": day["date"], "count": day["contributionCount"], "level": LEVELS.get(day["contributionLevel"], 0)}
              for day in w["contributionDays"]] for w in cc["contributionCalendar"]["weeks"]]
    return {
        "stars": sum(r["stargazerCount"] for r in u["repositories"]["nodes"]),
        "repos": u["repositories"]["totalCount"],
        "followers": u["followers"]["totalCount"],
        "prs": u["pullRequests"]["totalCount"],
        "issues": u["issues"]["totalCount"],
        "contributed_to": u["repositoriesContributedTo"]["totalCount"],
        "commits": cc["totalCommitContributions"],
        "contributions": cc["contributionCalendar"]["totalContributions"],
        "weeks": weeks,
        "languages": sorted(langs.values(), key=lambda x: -x["size"]),
    }


def streaks(weeks):
    days = [d for w in weeks for d in w]
    longest = run = 0
    for day in days:
        run = run + 1 if day["count"] else 0
        longest = max(longest, run)
    current = 0
    tail = days[:]
    if tail and tail[-1]["count"] == 0:
        tail = tail[:-1]  # today may simply not have a contribution yet
    for day in reversed(tail):
        if not day["count"]:
            break
        current += 1
    return current, longest


def build_world_map(stats, P):
    weeks = stats["weeks"]
    W, H = 960, 236
    d = Doc(W, H, f'World map: {stats["contributions"]} contributions in the last year, drawn as a meadow. '
                  "A pixel caterpillar grazes the flowers and they grow back.")
    d.add(frame(0, 0, W, H, P))
    x0, y0, pitch = 72, 74, 16
    d.add(outlined(d, f'★ {stats["contributions"]} CONTRIBUTIONS IN THE LAST YEAR', 24, 24, 2, P["title"],
                   P["parchment"], o=1, drop=(2, 2), drop_fill=P["gold"]))
    months = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
    last_m, last_x = None, -99
    for c, w in enumerate(weeks):
        m = int(w[0]["date"][5:7])
        if m != last_m:
            x = x0 + c * pitch
            if x - last_x >= 44 and c < len(weeks) - 2:
                d.add(text(months[m - 1], x, 52, 2, P["ink_dim"]))
                last_x = x
            last_m = m
    for r, lab in ((1, "MON"), (3, "WED"), (5, "FRI")):
        d.add(text(lab, 24, y0 + r * pitch + 1, 2, P["ink_dim"]))
    # path of the caterpillar: column by column, alternating direction
    cells = []
    for c, w in enumerate(weeks):
        rows = range(len(w)) if c % 2 == 0 else range(len(w) - 1, -1, -1)
        cells += [(c, r) for r in rows]
    dt = 0.07
    T = round(len(cells) * dt + 3, 2)
    d.css.append(f"@keyframes eat{{0%,42%{{opacity:0}}42.1%,100%{{opacity:1}}}}.eat{{animation:eat {T}s steps(1,end) infinite}}")
    soil, grow = [], []
    for c, w in enumerate(weeks):
        for r, day in enumerate(w):
            x, y = x0 + c * pitch, y0 + r * pitch
            soil.append(px(x + 1, y + 1, 14, 14))
    d.add(path(soil, TILE_BG[0]))
    index = {cell: i for i, cell in enumerate(cells)}
    for c, w in enumerate(weeks):
        for r, day in enumerate(w):
            lv = day["level"]
            if not lv:
                continue
            x, y = x0 + c * pitch, y0 + r * pitch
            tile = rect(x + 1, y + 1, 14, 14, TILE_BG[lv]) + sprite(TILE_DECOR[lv], x + 1, y + 1, 2, TILE_C[lv])
            grow.append(f'<g class="eat" style="animation-delay:{index[(c, r)] * dt:.2f}s">{tile}</g>')
    d.add("".join(grow))
    # caterpillar keyframes (head) - body segments reuse them with a time lag
    pts = [(-1, 0)] + cells + [(len(weeks), cells[-1][1])]
    total = len(pts) * dt
    frames = []
    for i, (c, r) in enumerate(pts):
        frames.append(f"{i * dt / T * 100:.3f}%{{transform:translate({x0 + c * pitch}px,{y0 + r * pitch}px)}}")
    frames.append(f"100%{{transform:translate({x0 + pts[-1][0] * pitch}px,{y0 + pts[-1][1] * pitch}px)}}")
    d.css.append(f"@keyframes crawl{{{''.join(frames)}}}.crawl{{animation:crawl {T}s steps(1,end) infinite}}")
    cm = {"K": P["ink"], "R": P["accent"], "W": "#ffffff", "O": "#f4a259", "Y": P["gold"]}
    for k in range(4, 0, -1):
        d.add(f'<g class="crawl" style="animation-delay:-{T - k * dt:.2f}s">{sprite(CAT_SEG, 0, 0, 2, cm)}</g>')
    d.add(f'<g class="crawl">{sprite(CAT_HEAD_MINI, 0, 0, 2, cm)}</g>')
    # legend
    lx = W - 24 - (5 * pitch + tw("LESS", 2) + tw("MORE", 2) + 24)
    d.add(text("LESS", lx, 200, 2, P["ink_dim"]))
    for lv in range(5):
        x = lx + tw("LESS", 2) + 12 + lv * pitch
        d.add(rect(x + 1, 197, 14, 14, TILE_BG[lv]))
        if lv:
            d.add(sprite(TILE_DECOR[lv], x + 1, 197, 2, TILE_C[lv]))
    d.add(text("MORE", lx + tw("LESS", 2) + 24 + 5 * pitch, 200, 2, P["ink_dim"]))
    d.add(text("UPDATED DAILY BY GITHUB ACTIONS", 24, 200, 2, P["ink_dim"]))
    return d.svg()


def build_battle_stats(stats, P):
    W, H = 960, 312
    d = Doc(W, H, "")
    cur, longest = streaks(stats["weeks"])
    # left panel: battle stats
    d.add(frame(0, 0, 472, 204, P))
    d.add(outlined(d, "BATTLE STATS", 24, 24, 3, P["title"], P["parchment"], o=1, drop=(3, 3), drop_fill=P["gold"]))
    rows = [("★", P["gold"], "STARS EARNED", stats["stars"]),
            ("►", P["green"], "COMMITS (LAST YEAR)", stats["commits"]),
            ("◆", P["blue"], "PULL REQUESTS", stats["prs"]),
            ("!", P["accent"], "ISSUES OPENED", stats["issues"]),
            ("♥", P["pink"], "PUBLIC REPOS", stats["repos"]),
            ("+", P["orange"], "CONTRIBUTED TO", stats["contributed_to"])]
    for i, (ic, col, label, val) in enumerate(rows):
        y = 64 + i * 22
        d.add(outlined(d, ic, 24, y, 2, col, P["ink"], o=1))
        d.add(text(label, 46, y, 2, P["ink"]))
        d.add(text(str(val), 446, y, 2, P["ink"], "end"))
        d.add(rect(46 + tw(label, 2) + 8, y + 10, max(0, 446 - tw(str(val), 2) - 8 - (46 + tw(label, 2) + 8)), 2,
                   P["ink_dim"], ' opacity=".25"'))
    # right panel: language bar
    d.add(frame(488, 0, 472, 204, P))
    d.add(outlined(d, "SPELL AFFINITY", 512, 24, 3, P["title"], P["parchment"], o=1, drop=(3, 3), drop_fill=P["gold"]))
    langs = stats["languages"][:6]
    total = sum(item["size"] for item in stats["languages"]) or 1
    n, pitch = 30, 14
    d.add(rect(510, 62, n * pitch + 2, 20, P["ink"]))
    cum, seg_cols = 0.0, []
    for item in stats["languages"]:
        cum += item["size"] / total
        seg_cols.append((cum, item["color"]))
    for i in range(n):
        mid = (i + .5) / n
        col = next((c for edge, c in seg_cols if mid <= edge + 1e-9), seg_cols[-1][1] if seg_cols else P["empty"])
        seg = rect(512 + i * pitch, 64, pitch - 2, 16, col) + rect(512 + i * pitch, 64, pitch - 2, 3, "#ffffff", ' opacity=".4"')
        d.add(f'<g class="sg" style="animation-delay:{.3 + i * .03:.2f}s">{seg}</g>')
    for i, item in enumerate(langs):
        x = 512 + (i % 2) * 216
        y = 104 + (i // 2) * 30
        pct = item["size"] / total * 100
        d.add(rect(x, y, 14, 14, P["ink"]), rect(x + 2, y + 2, 10, 10, item["color"]))
        name = item["name"].upper()[:10]
        d.add(text(name, x + 22, y + 1, 2, P["ink"]))
        d.add(text(f"{pct:.1f}%", x + 200, y + 1, 2, P["ink_dim"], "end"))
    # bottom panel: streaks
    d.add(frame(0, 216, 960, 96, P))
    blocks = [(160, str(stats["contributions"]), "CONTRIBUTIONS (1Y)", P["ink"]),
              (480, str(cur), "CURRENT STREAK", P["accent"]),
              (800, str(longest), "LONGEST STREAK (1Y)", P["ink"])]
    for cx, num, label, col in blocks:
        d.add(outlined(d, num, cx, 234, 5, col, P["parchment"], o=1, anchor="middle", drop=(4, 4), drop_fill=P["gold"]))
        d.add(text(label, cx, 280, 2, P["ink_dim"], "middle"))
    for x in (320, 640):
        d.add("".join(rect(x - 2, y, 4, 8, P["ink_dim"], ' opacity=".35"') for y in range(232, 296, 14)))
    fx = 480 - tw(blocks[1][1], 5) // 2 - 44
    fc = {"R": P["accent"], "O": P["orange"], "Y": P["gold"], "W": "#fffbe8"}
    d.add(f'<g class="blink" style="animation-duration:.5s">{sprite(FLAME, fx, 230, 4, fc)}</g>'
          f'<g class="blink" style="animation-duration:.5s;animation-delay:-.25s">'
          f'{sprite(tuple(r[::-1] for r in FLAME), fx, 230, 4, fc)}</g>')
    lang_txt = ", ".join(f'{x["name"]} {x["size"] / total * 100:.0f}%' for x in langs)
    d.label = (f'Battle stats: {stats["stars"]} stars, {stats["commits"]} commits last year, {stats["prs"]} pull requests, '
               f'{stats["issues"]} issues, {stats["repos"]} public repos. Languages: {lang_txt}. '
               f'{stats["contributions"]} contributions in the last year, current streak {cur}, longest streak {longest}.')
    return d.svg()


HEADERS = [
    ("status", "CHARACTER STATUS", "♥", "accent"),
    ("inventory", "INVENTORY & SKILL TREE", "◆", "blue"),
    ("quests", "QUEST LOG", "★", "gold"),
    ("worldmap", "WORLD MAP & BATTLE STATS", "►", "green"),
    ("save", "SAVE POINT & PORTALS", "◆", "gold"),
]
STATS_FILE = ROOT / "data" / "github-stats.json"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--fetch", "--fetch-exp", dest="fetch", action="store_true",
                    help="refresh data/github-stats.json and the EXP bar from the GitHub API (needs GH_TOKEN)")
    args = ap.parse_args()
    check_sprites()

    profile = json.loads(PROFILE.read_text(encoding="utf-8"))
    if args.fetch:
        token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
        if not token:
            sys.exit("GH_TOKEN (or GITHUB_TOKEN) is required for --fetch")
        stats = fetch_stats(profile["username"], token)
        STATS_FILE.parent.mkdir(parents=True, exist_ok=True)
        STATS_FILE.write_text(json.dumps(stats, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
        for bar in profile["bars"]:
            if bar["key"] == "EXP":
                bar["value"] = stats["contributions"]
        PROFILE.write_text(json.dumps(profile, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f'Stats updated: {stats["contributions"]} contributions, {stats["stars"]} stars')

    P = profile["palette"]
    out = {
        "pixel-banner.svg": build_banner(profile, P),
        "pixel-dialog.svg": build_dialog(profile, P),
        "status-card.svg": build_status(profile, P),
        "stats-card.svg": build_stats(profile, P),
        "inventory.svg": build_inventory(profile, P),
        "skill-tree.svg": build_skill_tree(profile, P),
        "save-point.svg": build_save(P),
        "avatar.svg": build_avatar(P),
    }
    for q in profile["quests"]:
        out[f'quests/{q["slug"]}.svg'] = build_quest(q, P)
    if STATS_FILE.exists():
        stats = json.loads(STATS_FILE.read_text(encoding="utf-8"))
        out["world-map.svg"] = build_world_map(stats, P)
        out["battle-stats.svg"] = build_battle_stats(stats, P)
    else:
        print("  (no data/github-stats.json yet: run with --fetch to draw the world map and battle stats)")
    for slug, title, icon, color in HEADERS:
        out[f"headers/{slug}.svg"] = build_header(title, icon, P, P[color])

    for name, svg in out.items():
        target = ASSETS / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(svg, encoding="utf-8", newline="\n")
        print(f"  wrote assets/{name}  ({len(svg) / 1024:.1f} KB)")


if __name__ == "__main__":
    main()
