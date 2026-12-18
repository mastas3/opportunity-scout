#!/usr/bin/env python3
"""Render the eight BizCupid experiment social covers.

Usage
    python sitegen/render_covers.py [--only bridge,radius] [--out DIR]

Writes docs/blog/covers/{code}-{lang}.png at 1200x630 for codes
bridge, radius, memory, invent and langs en, he, plus a {code}-{lang}.webp
poster at 600x315 for index and next links. Everything is drawn here
as SVG and HTML type. Fonts come from docs/fonts as data URIs. Needs Python
Playwright with its bundled Chromium and Pillow. Runs offline. Not part of build.py.
"""

import argparse
import base64
import io
import math
import random
import sys
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FONT_DIR = ROOT / 'docs' / 'fonts'
OUT_DIR = ROOT / 'docs' / 'blog' / 'covers'
W, H = 1200, 630
POSTER = (W // 2, H // 2)

# Palette. Warm paper, deep ink, one accent family per experiment.
INK = '#241f1a'
INK2 = '#4b4035'
PAPER = '#f3e8d3'
PAPER2 = '#e6d5b4'
CREAM = '#fbf4e5'
CREAM2 = '#efe2c8'
TEAL = '#1c5661'
TEAL2 = '#3f8a88'
TEAL_L = '#a9cec7'
ORANGE = '#c44d16'
ORANGE_T = '#b3440f'
ORANGE_L = '#efb58f'
BLUE = '#33306e'
BLUE_L = '#bab6e4'
OCHRE = '#d69a24'
OCHRE_L = '#f1cf84'
VERM = '#d4412a'
VERM_T = '#bf381f'
SKINS = ['#e7b48c', '#8f5d3d', '#f0c9a4', '#c98d62']

COVERS = {
    'bridge': {
        'no': '01', 'acc': TEAL, 'accl': TEAL_L, 'ghost': TEAL2,
        'bar': [INK, TEAL, TEAL2, TEAL_L, OCHRE, VERM],
        'en': {'title': 'Who holds the group <em>together?</em>',
               'teaser': 'Take one person out. Watch the group split.'},
        'he': {'title': 'מי מחזיק את הקבוצה <em>ביחד?</em>',
               'teaser': 'הוציאו אדם אחד וראו את הקבוצה נפרדת.'},
    },
    'radius': {
        'no': '02', 'acc': ORANGE_T, 'accl': ORANGE_L, 'ghost': ORANGE,
        'bar': [INK, ORANGE, ORANGE_L, TEAL, TEAL_L, PAPER2],
        'en': {'title': '<em>600&nbsp;metres</em> apart. Why no match?',
               'teaser': 'A baker, a photographer and two search circles.'},
        'he': {'title': '<em>600&nbsp;מטר</em> זה מזה. למה אין התאמה?',
               'teaser': 'קונדיטורית, צלם ושני מעגלי חיפוש.'},
    },
    'memory': {
        'no': '03', 'acc': BLUE, 'accl': BLUE_L, 'ghost': '#5b56a8',
        'bar': [INK, BLUE, '#5b56a8', BLUE_L, VERM, OCHRE_L],
        'en': {'title': 'Did the agent <em>forget?</em>',
               'teaser': 'Read the handover. Find what is missing.'},
        'he': {'title': 'הסוכן <em>שכח?</em>',
               'teaser': 'קראו את ההעברה ומצאו מה חסר.'},
    },
    'invent': {
        'no': '04', 'acc': VERM_T, 'accl': OCHRE_L, 'ghost': VERM,
        'bar': [INK, VERM, OCHRE, OCHRE_L, TEAL2, CREAM2],
        'en': {'title': 'Invent something <em>by accident</em>',
               'teaser': 'Two cards. One idea nobody planned.'},
        'he': {'title': 'להמציא משהו <em>במקרה</em>',
               'teaser': 'שני קלפים. רעיון אחד שאף אחד לא תכנן.'},
    },
}

KICKER = {'en': 'Experiment', 'he': 'ניסוי'}

PAIR_ICON = (
    '<svg viewBox="0 0 64 44" fill="none" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<path d="M6 22l9 11L31 8" stroke="#1c5661" stroke-width="7"/>'
    '<g stroke="#26221d" stroke-width="2.6"><path d="M2 31 58 17"/>'
    '<path d="M8 29.5 3.5 25.5M8 29.5 5 34.8M13 28.2 8.5 24.2M13 28.2 10 33.5"/></g>'
    '<path d="M63 15.8 53.6 13.7 55.8 22.3Z" fill="#26221d"/>'
    '<path d="M27 22l9 11L52 8" stroke="#c44d16" stroke-width="7"/></svg>'
)


# ---------------------------------------------------------------- helpers

def n(v):
    s = f'{v:.1f}'
    return s[:-2] if s.endswith('.0') else s


def ghost(frag, dx=3, dy=2, op=0.8):
    """Second print plate, slightly off register, behind the ink plate."""
    return (f'<g transform="translate({n(dx)},{n(dy)})" filter="url(#ghost)" opacity="{op}">'
            f'{frag}</g>{frag}')


def rough(frag):
    return f'<g filter="url(#rough)">{frag}</g>'


def txt(x, y, s, lang, size, family='sans', weight=700, fill=INK, side='middle', extra=''):
    he = lang == 'he'
    if family == 'serif':
        fam = "'Suez One', Fraunces, serif" if he else 'Fraunces, serif'
        if he:
            weight = 400
    else:
        fam = "Assistant, 'DM Sans', sans-serif" if he else "'DM Sans', sans-serif"
    anchor = {'middle': 'middle',
              'left': 'end' if he else 'start',
              'right': 'start' if he else 'end'}[side]
    d = 'rtl' if he else 'ltr'
    return (f'<text x="{n(x)}" y="{n(y)}" font-family="{fam}" font-size="{size}" '
            f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" direction="{d}" {extra}>'
            f'{escape(s)}</text>')


def halftone(cx, cy, R, step, color, rmax, hx, hy, angle=15, rim=True):
    """Screen-printed halftone disc. Dots grow away from the highlight (hx, hy)."""
    a = math.radians(angle)
    ca, sa = math.cos(a), math.sin(a)
    k = int(R / step) + 2
    dots = []
    for i in range(-k, k + 1):
        for j in range(-k, k + 1):
            u, v = i * step, j * step
            x = cx + u * ca - v * sa
            y = cy + u * sa + v * ca
            d = math.hypot(x - cx, y - cy)
            if d > R:
                continue
            t = min(1.0, math.hypot(x - hx, y - hy) / (1.7 * R))
            r = rmax * (0.18 + 0.82 * t)
            if rim:
                r *= min(1.0, (R - d) / (step * 2.2) + 0.25)
            if r < 0.45:
                continue
            dots.append(f'<circle cx="{n(x)}" cy="{n(y)}" r="{r:.2f}"/>')
    return f'<g fill="{color}">{"".join(dots)}</g>'


def corner_dots(x0, y0, w, h, color, step, rmax, angle=20):
    """Halftone fade from the top right corner of a rectangle."""
    a = math.radians(angle)
    ca, sa = math.cos(a), math.sin(a)
    D = math.hypot(w, h)
    k = int(D / step) + 2
    dots = []
    for i in range(-k, k + 1):
        for j in range(-k, k + 1):
            u, v = i * step, j * step
            x = x0 + u * ca - v * sa
            y = y0 + u * sa + v * ca
            if not (x0 <= x <= x0 + w and y0 <= y <= y0 + h):
                continue
            t = 1 - min(1.0, math.hypot(x - (x0 + w), y - y0) / (0.85 * D))
            r = rmax * t
            if r < 0.4:
                continue
            dots.append(f'<circle cx="{n(x)}" cy="{n(y)}" r="{r:.2f}"/>')
    return f'<g fill="{color}">{"".join(dots)}</g>'


def rot_pt(x, y, ang, cx, cy, tx, ty):
    a = math.radians(ang)
    dx, dy = x - cx, y - cy
    return tx + cx + dx * math.cos(a) - dy * math.sin(a), ty + cy + dx * math.sin(a) + dy * math.cos(a)


def defs(ghost_color):
    return (
        '<defs>'
        f'<filter id="ghost" x="-10%" y="-10%" width="120%" height="120%" color-interpolation-filters="sRGB">'
        f'<feFlood flood-color="{ghost_color}"/><feComposite in2="SourceAlpha" operator="in"/></filter>'
        '<filter id="rough" x="-3%" y="-3%" width="106%" height="106%">'
        '<feTurbulence type="fractalNoise" baseFrequency="0.045" numOctaves="2" seed="11" result="nz"/>'
        '<feDisplacementMap in="SourceGraphic" in2="nz" scale="2.4" xChannelSelector="R" yChannelSelector="G"/></filter>'
        '<pattern id="hatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
        f'<path d="M0,0V6" stroke="{INK}" stroke-width="0.9"/></pattern>'
        '<pattern id="hatchV" width="5" height="5" patternUnits="userSpaceOnUse" patternTransform="rotate(-40)">'
        f'<path d="M0,0V5" stroke="{VERM}" stroke-width="1.3"/></pattern>'
        '<pattern id="dotsO" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(15)">'
        f'<circle cx="3.5" cy="3.5" r="1.5" fill="{ORANGE}"/></pattern>'
        '<pattern id="dotsT" width="7" height="7" patternUnits="userSpaceOnUse" patternTransform="rotate(-15)">'
        f'<circle cx="3.5" cy="3.5" r="1.5" fill="{TEAL}"/></pattern>'
        '<pattern id="lattice" width="18" height="18" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">'
        f'<rect width="18" height="18" fill="{INK}"/><path d="M0,0H18M0,0V18" stroke="{OCHRE}" stroke-width="1.6"/>'
        f'<circle cx="9" cy="9" r="1.6" fill="{OCHRE_L}"/></pattern>'
        '</defs>'
    )


def grain_pattern():
    rnd = random.Random(1987)
    s = []
    for _ in range(190):
        x, y = rnd.uniform(0, 240), rnd.uniform(0, 240)
        s.append(f'<circle cx="{n(x)}" cy="{n(y)}" r="{rnd.uniform(.35, 1.05):.2f}" '
                 f'fill="{INK}" opacity="{rnd.uniform(.05, .16):.2f}"/>')
    for _ in range(70):
        x, y = rnd.uniform(0, 240), rnd.uniform(0, 240)
        s.append(f'<circle cx="{n(x)}" cy="{n(y)}" r="{rnd.uniform(.5, 1.3):.2f}" '
                 f'fill="#fffaf0" opacity="{rnd.uniform(.25, .55):.2f}"/>')
    for _ in range(12):
        x, y = rnd.uniform(10, 230), rnd.uniform(10, 230)
        a = rnd.uniform(0, math.pi)
        L = rnd.uniform(6, 16)
        x2, y2 = x + L * math.cos(a), y + L * math.sin(a)
        s.append(f'<path d="M{n(x)},{n(y)} Q{n((x + x2) / 2 + 3)},{n((y + y2) / 2 - 3)} {n(x2)},{n(y2)}" '
                 f'fill="none" stroke="{INK}" stroke-width=".5" opacity=".09"/>')
    return ('<pattern id="grain" width="240" height="240" patternUnits="userSpaceOnUse">'
            + ''.join(s) + '</pattern>')


# ----------------------------------------------------------- shared props

def person(x, y, h, body, skin, hair=INK, style=0, arms=None):
    """A small printed figure standing on baseline y. Returns (svg, head centre)."""
    hr = h * 0.17
    cy = y - h + hr
    sh = cy + hr + h * 0.07
    hw = h * 0.24
    g = []
    if arms:
        for (hx, hy), sx in zip(arms, (-1, 1)):
            ax = x + sx * hw * 0.8
            ay = sh + h * 0.1
            g.append(f'<path d="M{n(ax)},{n(ay)} Q{n((ax + hx) / 2 + sx * 4)},{n((ay + hy) / 2 + 6)} {n(hx)},{n(hy)}" '
                     f'fill="none" stroke="{INK}" stroke-width="{n(h * 0.13)}" stroke-linecap="round"/>')
            g.append(f'<path d="M{n(ax)},{n(ay)} Q{n((ax + hx) / 2 + sx * 4)},{n((ay + hy) / 2 + 6)} {n(hx)},{n(hy)}" '
                     f'fill="none" stroke="{body}" stroke-width="{n(h * 0.07)}" stroke-linecap="round"/>')
            g.append(f'<circle cx="{n(hx)}" cy="{n(hy)}" r="{n(h * 0.07)}" fill="{skin}" stroke="{INK}" stroke-width="1.3"/>')
    d = (f'M{n(x - hw * .72)},{n(y)} L{n(x - hw)},{n(sh + h * .15)} '
         f'Q{n(x - hw)},{n(sh)} {n(x - hw * .45)},{n(sh)} L{n(x + hw * .45)},{n(sh)} '
         f'Q{n(x + hw)},{n(sh)} {n(x + hw)},{n(sh + h * .15)} L{n(x + hw * .72)},{n(y)} Z')
    g.append(f'<path d="{d}" fill="{body}" stroke="{INK}" stroke-width="1.8" stroke-linejoin="round"/>')
    g.append(f'<path d="M{n(x - hw * .32)},{n(sh)} L{n(x)},{n(sh + h * .11)} L{n(x + hw * .32)},{n(sh)}" '
             f'fill="none" stroke="{INK}" stroke-width="1.2"/>')
    g.append(f'<path d="M{n(x + hw * .35)},{n(sh + h * .3)} v{n(h * .25)}" stroke="{CREAM}" stroke-width="1.4" '
             f'stroke-linecap="round" opacity=".7"/>')
    g.append(f'<circle cx="{n(x)}" cy="{n(cy)}" r="{n(hr)}" fill="{skin}" stroke="{INK}" stroke-width="1.8"/>')
    if style == 0:
        g.append(f'<path d="M{n(x - hr)},{n(cy)} A{n(hr)},{n(hr)} 0 0 1 {n(x + hr)},{n(cy)} '
                 f'Q{n(x)},{n(cy - hr * .45)} {n(x - hr)},{n(cy)} Z" fill="{hair}"/>')
    elif style == 1:
        g.append(f'<circle cx="{n(x)}" cy="{n(cy - hr * 1.05)}" r="{n(hr * .45)}" fill="{hair}"/>')
        g.append(f'<path d="M{n(x - hr)},{n(cy)} A{n(hr)},{n(hr)} 0 0 1 {n(x + hr)},{n(cy)} '
                 f'Q{n(x)},{n(cy - hr * .3)} {n(x - hr)},{n(cy)} Z" fill="{hair}"/>')
    else:
        g.append(f'<path d="M{n(x - hr * 1.25)},{n(cy - hr * .45)} h{n(hr * 2.5)} '
                 f'M{n(x - hr * .8)},{n(cy - hr * .45)} Q{n(x)},{n(cy - hr * 1.8)} {n(x + hr * .8)},{n(cy - hr * .45)} Z" '
                 f'fill="{hair}" stroke="{hair}" stroke-width="2" stroke-linecap="round"/>')
    return ''.join(g), (x, cy)


def cloud(x, y, w):
    h = w * 0.32
    d = (f'M{n(x - w / 2)},{n(y)} q{n(w * .06)},{n(-h * .9)} {n(w * .22)},{n(-h * .7)} '
         f'q{n(w * .1)},{n(-h * .9)} {n(w * .3)},{n(-h * .4)} '
         f'q{n(w * .16)},{n(-h * .5)} {n(w * .26)},{n(h * .35)} '
         f'q{n(w * .14)},0 {n(w * .22)},{n(h * .75)} Z')
    return (f'<path d="{d}" fill="{CREAM}" stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/>'
            f'<path d="M{n(x - w * .28)},{n(y - h * .25)} h{n(w * .22)} M{n(x + w * .02)},{n(y - h * .5)} h{n(w * .18)}" '
            f'stroke="{INK}" stroke-width="1.2" stroke-linecap="round" opacity=".6"/>')


def birds(pts):
    return ''.join(
        f'<path d="M{n(x - 9)},{n(y)} q4.5,-6 9,0 q4.5,-6 9,0" fill="none" stroke="{INK}" '
        f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>' for x, y in pts)


def star4(x, y, r, color):
    q = r * 0.28
    return (f'<path d="M{n(x)},{n(y - r)} Q{n(x + q)},{n(y - q)} {n(x + r)},{n(y)} Q{n(x + q)},{n(y + q)} {n(x)},{n(y + r)} '
            f'Q{n(x - q)},{n(y + q)} {n(x - r)},{n(y)} Q{n(x - q)},{n(y - q)} {n(x)},{n(y - r)} Z" fill="{color}"/>')


# ------------------------------------------------------------------ bridge

def scene_bridge(lang):
    rnd = random.Random(4)
    back, art = [], []
    back.append(halftone(296, 200, 182, 8.5, '#98c3bb', 3.7, hx=210, hy=110))
    back.append(birds([(372, 64), (396, 80), (352, 88)]))
    back.append(cloud(176, 98, 70) + cloud(450, 86, 88))

    water = ('M18,452 Q150,436 280,446 Q410,456 542,444 Q562,486 530,512 '
             'Q400,532 280,526 Q150,532 34,516 Q2,488 18,452Z')
    art.append(f'<clipPath id="wclip"><path d="{water}"/></clipPath>')
    art.append(f'<path d="{water}" fill="{TEAL}"/>')
    waves = []
    for r, y in enumerate(range(462, 526, 10)):
        x = -10 + (r % 2) * 11 + rnd.uniform(0, 6)
        while x < 560:
            L = rnd.uniform(12, 22)
            if rnd.random() > .18:
                waves.append(f'M{n(x)},{n(y)} q{n(L / 2)},-5 {n(L)},0')
            x += L + rnd.uniform(6, 14)
    art.append(f'<g clip-path="url(#wclip)"><path d="{" ".join(waves)}" fill="none" stroke="{CREAM}" '
               f'stroke-width="1.6" stroke-linecap="round" opacity=".55"/>'
               + ''.join(f'<path d="M{n(x)},{n(y)} h{n(rnd.uniform(8, 22))}" stroke="{TEAL_L}" '
                         f'stroke-width="2.4" stroke-linecap="round" opacity=".6"/>'
                         for x, y in [(rnd.uniform(170, 380), rnd.uniform(456, 500)) for _ in range(9)])
               + '</g>')

    left = [(22, 330), (136, 330), (142, 348), (128, 372), (138, 404), (122, 436), (128, 470),
            (30, 478), (16, 440), (26, 400), (14, 366)]
    for idx, poly in enumerate((left, [(560 - x, y) for x, y in left])):
        pts = ' '.join(f'{n(x)},{n(y)}' for x, y in poly)
        cid = f'cliff{idx}'
        strata = ''.join(
            f'<path d="M0,{n(y)} Q140,{n(y + rnd.uniform(-8, 8))} 280,{n(y)} T560,{n(y)}" fill="none" '
            f'stroke="{INK}" stroke-width="1.4" opacity=".7"/>' for y in (356, 388, 420, 452))
        art.append(f'<clipPath id="{cid}"><polygon points="{pts}"/></clipPath>'
                   + ghost(f'<polygon points="{pts}" fill="#dcc49b" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>', 3, 3, .55)
                   + f'<g clip-path="url(#{cid})"><polygon points="{pts}" fill="url(#hatch)" opacity=".32"/>{strata}</g>')
    tufts = []
    for x in (28, 51, 74, 97, 120, 440, 466, 492, 520):
        tufts.append(f'M{x},330 l-3,-7 M{x},330 l0,-9 M{x},330 l3,-7')
    art.append(f'<path d="{" ".join(tufts)}" stroke="{TEAL}" stroke-width="1.5" stroke-linecap="round" fill="none"/>')

    TL, TR, TOP, CTRL, DECK = 124, 436, 150, 380, 322

    def cable_y(x):
        t = (x - TL) / (TR - TL)
        return TOP * (1 - t) ** 2 + 2 * CTRL * t * (1 - t) + TOP * t * t

    br = []
    br.append(f'<path d="M24,330 L{TL},{TOP} M536,330 L{TR},{TOP}" stroke="{INK}" stroke-width="2.6" fill="none" stroke-linecap="round"/>')
    for x in range(TL + 13, TR - 6, 13):
        if 262 < x < 298:
            continue
        br.append(f'<path d="M{x},{n(cable_y(x))} V{DECK}" stroke="{INK}" stroke-width="1.2"/>')
    br.append(f'<path d="M{TL},{TOP} Q280,{CTRL} {TR},{TOP}" stroke="{INK}" stroke-width="3.2" fill="none"/>')
    for tx in (TL, TR):
        legs = []
        def lx(y, s):
            return tx + s * (5 + 5 * (y - TOP) / (330 - TOP))
        legs.append(f'M{n(lx(330, -1))},330 L{n(lx(TOP, -1))},{TOP} M{n(lx(330, 1))},330 L{n(lx(TOP, 1))},{TOP}')
        lv = [170, 210, 250, 290, 322]
        for a, b in zip(lv, lv[1:]):
            legs.append(f'M{n(lx(a, -1))},{a} L{n(lx(b, 1))},{b} M{n(lx(a, 1))},{a} L{n(lx(b, -1))},{b}')
        br.append(f'<path d="{" ".join(legs)}" stroke="{INK}" stroke-width="2.2" fill="none" stroke-linecap="round"/>')
        br.append(f'<path d="M{n(lx(330, -1))},330 L{n(lx(TOP, -1))},{TOP} M{n(lx(330, 1))},330 L{n(lx(TOP, 1))},{TOP}" '
                  f'stroke="{INK}" stroke-width="4.6" stroke-linecap="round"/>')
        br.append(f'<rect x="{tx - 10}" y="{TOP - 8}" width="20" height="9" rx="2" fill="{INK}"/>')
        br.append(f'<path d="M{tx},{TOP - 8} V{TOP - 32}" stroke="{INK}" stroke-width="2"/>'
                  f'<path d="M{tx},{TOP - 32} L{tx + 20},{TOP - 26} L{tx},{TOP - 20} Z" fill="{VERM}" stroke="{INK}" stroke-width="1.2" stroke-linejoin="round"/>')
    zig = [f'M136,{DECK + 10}']
    up = False
    for x in range(136, 426, 18):
        zig.append(f'L{x},{DECK + (10 if up else 28)}')
        up = not up
    br.append(f'<path d="{" ".join(zig)} M136,{DECK + 28} H424" stroke="{INK}" stroke-width="1.6" fill="none" stroke-linejoin="round"/>')
    br.append(f'<path d="M{TL},{DECK - 14} H{TR}" stroke="{INK}" stroke-width="1.5"/>'
              + ''.join(f'<path d="M{x},{DECK - 14} V{DECK}" stroke="{INK}" stroke-width="1"/>' for x in range(TL + 6, TR, 11)))
    br.append(f'<rect x="116" y="{DECK}" width="328" height="10" rx="1.5" fill="{INK}"/>')
    br.append(''.join(f'<path d="M{x},{DECK + 3} h5" stroke="{CREAM}" stroke-width="1.2" opacity=".55"/>' for x in range(122, 440, 14)))
    art.append(ghost(''.join(br), 3, 2.5, .7))

    lc = [(38, 42, OCHRE, SKINS[0], 0), (62, 52, TEAL2, SKINS[1], 1), (86, 44, BLUE, SKINS[2], 2), (108, 38, CREAM2, SKINS[3], 0)]
    rc = [(456, 44, CREAM2, SKINS[2], 1), (481, 52, OCHRE, SKINS[3], 0), (507, 40, TEAL2, SKINS[0], 2)]
    figs, heads_l, heads_r = [], [], []
    for x, h, c, s, st in lc:
        f, hd = person(x, 330, h, c, s, style=st)
        figs.append(f)
        heads_l.append(hd)
    for x, h, c, s, st in rc:
        f, hd = person(x, 330, h, c, s, style=st)
        figs.append(f)
        heads_r.append(hd)
    links = []
    for hs, pairs in ((heads_l, [(0, 1), (1, 2), (2, 3), (0, 2), (1, 3)]), (heads_r, [(0, 1), (1, 2), (0, 2)])):
        for a, b in pairs:
            (x1, y1), (x2, y2) = hs[a], hs[b]
            links.append(f'M{n(x1)},{n(y1)} Q{n((x1 + x2) / 2)},{n(min(y1, y2) - 22)} {n(x2)},{n(y2)}')
    art.append(f'<path d="{" ".join(links)}" fill="none" stroke="{INK}" stroke-width="1.3" '
               f'stroke-dasharray="1.5 4" stroke-linecap="round"/>')
    art.append(''.join(figs))

    hero, hc = person(280, DECK, 50, VERM, SKINS[1], style=1,
                      arms=[(255, n_float(cable_y(255)) + 2), (305, n_float(cable_y(305)) + 2)])
    art.append(f'<circle cx="280" cy="{DECK - 26}" r="44" fill="none" stroke="{VERM}" stroke-width="2" stroke-dasharray="6 5" opacity=".9"/>')
    art.append(ghost(hero, 2.5, 2, .6))
    art.append(star4(332, 252, 7, OCHRE) + star4(226, 246, 5, VERM) + star4(318, 228, 4, INK))
    return rough(''.join(back) + ''.join(art))


def n_float(v):
    return float(f'{v:.1f}')


# ------------------------------------------------------------------ radius

def scene_radius(lang):
    he = lang == 'he'
    rnd = random.Random(21)
    MW, MH = 500, 380
    tr = 'translate(30,86) rotate(-4,250,190)'
    m = []
    m.append(f'<rect x="9" y="11" width="{MW}" height="{MH}" fill="{INK}" opacity=".18"/>')
    m.append(f'<rect width="{MW}" height="{MH}" fill="#ecd9b4"/>')
    xs, ys = [0, 60, 250, 440, 500], [0, 70, 200, 320, 380]
    hv = {60: 7.5, 250: 7.5, 440: 7.5}
    hh = {70: 7.5, 200: 12, 320: 7.5}
    lots_fill = ['#e2cba0', '#dcc398', '#e8d6b0', '#d6bb8c']
    for i in range(4):
        for j in range(4):
            x0 = xs[i] + hv.get(xs[i], 1) + 5
            x1 = xs[i + 1] - hv.get(xs[i + 1], 1) - 5
            y0 = ys[j] + hh.get(ys[j], 1) + 5
            y1 = ys[j + 1] - hh.get(ys[j + 1], 1) - 5
            w, h = x1 - x0, y1 - y0
            if (i, j) == (1, 2):
                m.append(f'<rect x="{n(x0)}" y="{n(y0)}" width="{n(w)}" height="{n(h)}" rx="6" fill="#bfd5c3" stroke="{INK}" stroke-width="1.2"/>')
                m.append(f'<path d="M{n(x0)},{n(y0 + h * .7)} C{n(x0 + w * .3)},{n(y0 + h * .2)} {n(x0 + w * .6)},{n(y1)} {n(x1)},{n(y0 + h * .35)}" '
                         f'fill="none" stroke="{CREAM}" stroke-width="5" stroke-linecap="round"/>')
                m.append(f'<ellipse cx="{n(x0 + w * .72)}" cy="{n(y0 + h * .68)}" rx="22" ry="12" fill="{TEAL_L}" stroke="{INK}" stroke-width="1.2"/>')
                m.append(f'<path d="M{n(x0 + w * .72 - 10)},{n(y0 + h * .68)} q5,-3 10,0 q5,-3 10,0" fill="none" stroke="{TEAL}" stroke-width="1"/>')
                for tx, ty, r in [(x0 + 18, y0 + 16, 9), (x0 + 40, y0 + 26, 7), (x0 + 22, y0 + 44, 8),
                                  (x0 + 70, y0 + 14, 8), (x0 + 108, y0 + 20, 10), (x0 + 140, y0 + 14, 7),
                                  (x0 + 156, y0 + 40, 9), (x0 + 60, y0 + 72, 8), (x0 + 30, y0 + 74, 6)]:
                    m.append(f'<circle cx="{n(tx)}" cy="{n(ty)}" r="{r}" fill="{TEAL2}" stroke="{INK}" stroke-width="1.2"/>'
                             f'<path d="M{n(tx - r * .5)},{n(ty - r * .15)} a{n(r * .5)},{n(r * .5)} 0 0 1 {n(r * .5)},{n(-r * .4)}" '
                             f'fill="none" stroke="{CREAM}" stroke-width="1.1" opacity=".8"/>')
                continue
            horiz = w >= h
            long = w if horiz else h
            k = 1 if long < 60 else rnd.choice([2, 2, 3])
            cuts = sorted(rnd.uniform(.25, .75) for _ in range(k - 1)) if k > 1 else []
            edges = [0] + cuts + [1]
            for a, b in zip(edges, edges[1:]):
                if horiz:
                    lx, ly, lw, lh = x0 + a * w + (2 if a else 0), y0, (b - a) * w - (2 if a else 0) - (2 if b < 1 else 0), h
                else:
                    lx, ly, lw, lh = x0, y0 + a * h + (2 if a else 0), w, (b - a) * h - (2 if a else 0) - (2 if b < 1 else 0)
                fill = ORANGE_L if rnd.random() < .16 else rnd.choice(lots_fill)
                m.append(f'<rect x="{n(lx)}" y="{n(ly)}" width="{n(lw)}" height="{n(lh)}" fill="{fill}" stroke="{INK}" stroke-width="1"/>')
                if rnd.random() < .5:
                    m.append(f'<rect x="{n(lx)}" y="{n(ly)}" width="{n(lw)}" height="{n(lh)}" fill="url(#hatch)" opacity=".28"/>')
                elif lw > 14 and lh > 14:
                    m.append(f'<rect x="{n(lx + 4)}" y="{n(ly + 4)}" width="{n(lw - 8)}" height="{n(lh - 8)}" fill="none" stroke="{INK}" stroke-width=".6" opacity=".7"/>')
                if lw > 20 and lh > 20 and rnd.random() < .5:
                    m.append(f'<rect x="{n(lx + lw - 9)}" y="{n(ly + 4)}" width="5" height="5" fill="{INK}" opacity=".75"/>')
    ink_l, pap_l = [], []
    for x, hw in hv.items():
        ink_l.append(f'<path d="M{x},0 V{MH}" stroke="{INK}" stroke-width="{n(hw * 2 + 3)}"/>')
        pap_l.append(f'<path d="M{x},0 V{MH}" stroke="#f7efdf" stroke-width="{n(hw * 2)}"/>')
    for y, hw in hh.items():
        ink_l.append(f'<path d="M0,{y} H{MW}" stroke="{INK}" stroke-width="{n(hw * 2 + 3)}"/>')
        pap_l.append(f'<path d="M0,{y} H{MW}" stroke="#f7efdf" stroke-width="{n(hw * 2)}"/>')
    m.extend(ink_l + pap_l)
    m.append(f'<path d="M0,200 H{MW}" stroke="{INK}" stroke-width="1.2" stroke-dasharray="9 7" opacity=".4"/>')
    zebra = []
    for cx in (60, 250, 440):
        for side in (-1, 1):
            bx = cx + side * 14 - (6 if side < 0 else 0)
            for k in range(5):
                zebra.append(f'<rect x="{bx}" y="{190 + k * 4.2:.1f}" width="6" height="2.2" fill="{INK}" opacity=".55"/>')
    m.append(''.join(zebra))
    m.append(f'<rect x="166" width="167" height="{MH}" fill="{INK}" opacity=".05"/>'
             f'<rect x="333" width="167" height="{MH}" fill="#fffaf0" opacity=".12"/>'
             f'<path d="M166,0 V{MH} M333,0 V{MH} M0,{MH / 2} H{MW}" stroke="#fffaf0" stroke-width="1.4" opacity=".6"/>')
    m.append(f'<rect width="{MW}" height="{MH}" fill="none" stroke="{INK}" stroke-width="2.4"/>')
    m.append(f'<circle cx="28" cy="31" r="17" fill="{CREAM}" stroke="{INK}" stroke-width="1.5"/>'
             f'<path d="M28,17 L33,31 L23,31Z" fill="{VERM}"/><path d="M28,45 L33,31 L23,31Z" fill="{INK}"/>'
             f'<circle cx="28" cy="31" r="2" fill="{CREAM}"/>')

    A, B = (140, 200), (360, 200)
    R = 400 / 600 * (B[0] - A[0])
    c = []
    c.append(f'<clipPath id="lens"><circle cx="{A[0]}" cy="{A[1]}" r="{n(R)}"/></clipPath>')
    for (px, py), col, pat in ((A, ORANGE, 'dotsO'), (B, TEAL, 'dotsT')):
        c.append(f'<circle cx="{px}" cy="{py}" r="{n(R)}" fill="url(#{pat})" opacity=".42"/>')
    c.append(f'<circle cx="{B[0]}" cy="{B[1]}" r="{n(R)}" fill="url(#hatchV)" clip-path="url(#lens)" opacity=".75"/>')
    for (px, py), col in ((A, ORANGE), (B, TEAL)):
        c.append(f'<circle cx="{px}" cy="{py}" r="{n(R)}" fill="none" stroke="{col}" stroke-width="3.2" stroke-dasharray="12 7"/>')
    ex = R * math.cos(math.radians(45))
    c.append(f'<path d="M{A[0]},{A[1]} L{n(A[0] - ex)},{n(A[1] + ex)}" stroke="{ORANGE}" stroke-width="1.8" stroke-dasharray="4 4"/>'
             f'<path d="M{B[0]},{B[1]} L{n(B[0] + ex)},{n(B[1] + ex)}" stroke="{TEAL}" stroke-width="1.8" stroke-dasharray="4 4"/>')
    c.append(f'<path d="M{A[0]},96 V132 M{B[0]},96 V132" stroke="{INK}" stroke-width="1.3" stroke-dasharray="3 3"/>'
             f'<path d="M{A[0] + 2},106 H{B[0] - 2}" stroke="{INK}" stroke-width="1.8"/>'
             f'<path d="M{A[0]},106 l10,-5 v10Z M{B[0]},106 l-10,-5 v10Z" fill="{INK}"/>')

    def pin(px, py, col, icon):
        d = (f'M{px},{py} C{px - 5},{py - 12} {px - 22},{py - 24} {px - 22},{py - 42} '
             f'A22,22 0 1 1 {px + 22},{py - 42} C{px + 22},{py - 24} {px + 5},{py - 12} {px},{py} Z')
        cy = py - 42
        if icon == 'cake':
            ic = (f'<rect x="{px - 8}" y="{cy - 1}" width="16" height="9" rx="1.5" fill="{col}" stroke="{INK}" stroke-width="1.4"/>'
                  f'<path d="M{px - 8},{cy - 1} q2,4 4,0 q2,4 4,0 q2,4 4,0 q2,4 4,0" fill="{CREAM}" stroke="{INK}" stroke-width="1.2"/>'
                  f'<path d="M{px},{cy - 2} V{cy - 7}" stroke="{INK}" stroke-width="1.6"/>'
                  f'<path d="M{px},{cy - 12} q2.4,2.4 0,4 q-2.4,-1.6 0,-4Z" fill="{OCHRE}"/>')
        else:
            ic = (f'<rect x="{px - 4}" y="{cy - 8}" width="8" height="4" rx="1" fill="{INK}"/>'
                  f'<rect x="{px - 10}" y="{cy - 5}" width="20" height="13" rx="2.5" fill="{INK}"/>'
                  f'<circle cx="{px}" cy="{cy + 1.5}" r="4.6" fill="{CREAM}"/><circle cx="{px}" cy="{cy + 1.5}" r="2.2" fill="{col}"/>'
                  f'<circle cx="{px + 6.5}" cy="{cy - 2}" r="1.1" fill="{CREAM}"/>')
        return (f'<ellipse cx="{px}" cy="{py + 1}" rx="11" ry="3.4" fill="{INK}" opacity=".3"/>'
                + ghost(f'<path d="{d}" fill="{col}" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>'
                        f'<circle cx="{px}" cy="{cy}" r="14.5" fill="{CREAM}" stroke="{INK}" stroke-width="1.5"/>', 2.5, 2, .5)
                + ic)

    c.append(pin(A[0], A[1], ORANGE, 'cake') + pin(B[0], B[1], TEAL, 'camera'))

    lab = []
    names = ('מאפייה', 'סטודיו') if he else ('Bakery', 'Studio')
    unit = ' מ׳' if he else ' m'
    for (px, py), name, col in ((A, names[0], ORANGE), (B, names[1], TEAL)):
        lab.append(f'<rect x="{px - 44}" y="{py + 12}" width="88" height="28" rx="14" fill="{CREAM}" stroke="{INK}" stroke-width="1.6"/>'
                   + txt(px, py + 31.5, name, lang, 16, weight=700, fill=INK))
    lab.append(f'<rect x="200" y="89" width="100" height="34" rx="17" fill="{CREAM}" stroke="{INK}" stroke-width="1.8"/>'
               + txt(250, 113, '600' + unit, lang, 21, family='serif', weight=650))
    for (mx, my), col in (((A[0] - ex / 2, A[1] + ex / 2), ORANGE_T), ((B[0] + ex / 2, B[1] + ex / 2), TEAL)):
        lab.append(f'<rect x="{n(mx - 33)}" y="{n(my - 12)}" width="66" height="24" rx="12" fill="{CREAM}" stroke="{col}" stroke-width="1.6"/>'
                   + txt(mx, my + 5, '400' + unit, lang, 14, weight=800, fill=col))

    return (f'<g transform="{tr}">' + rough(''.join(m) + ''.join(c)) + ''.join(lab) + '</g>'
            + rough(star4(510, 60, 9, ORANGE) + star4(48, 492, 7, TEAL) + star4(530, 500, 5, INK)))


# ------------------------------------------------------------------ memory

def scribble(x0, y, w, rnd, d=1):
    p = [f'M{n(x0)},{n(y)}']
    x = x0
    up = True
    while abs(x - x0) < w:
        step = rnd.uniform(5, 9)
        if rnd.random() < .13:
            x += d * rnd.uniform(6, 9)
            p.append(f'M{n(x)},{n(y)}')
            continue
        h = rnd.uniform(4, 8) * (1.9 if rnd.random() < .14 else 1)
        cy = y - h if up else y + 2.2
        p.append(f'Q{n(x + d * step / 2)},{n(cy)} {n(x + d * step)},{n(y)}')
        x += d * step
        up = not up
    return ' '.join(p)


def scene_memory(lang):
    he = lang == 'he'
    rnd = random.Random(417)
    back = []
    back.append(halftone(384, 172, 166, 8.5, BLUE_L, 3.7, hx=470, hy=80))
    back.append(star4(70, 60, 8, BLUE) + star4(520, 470, 6, VERM) + star4(40, 330, 5, OCHRE))

    TW, TH = 260, 420
    tr = 'translate(92,58) rotate(-7,130,210)'
    zig = ['M0,7']
    for i, x in enumerate(range(0, TW + 1, 13)):
        zig.append(f'L{x},{0 if i % 2 else 7}')
    torn = []
    x = TW
    while x > 0:
        x -= rnd.uniform(9, 16)
        torn.append(f'L{n(max(0, x))},{n(TH + rnd.uniform(-5, 4))}')
    shape = ' '.join(zig) + f' L{TW},{TH} ' + ' '.join(torn) + ' Z'
    t = []
    t.append(f'<path d="{shape}" transform="translate(8,10)" fill="{INK}" opacity=".18"/>')
    t.append(f'<clipPath id="tclip"><path d="{shape}"/></clipPath>')
    t.append(f'<path d="{shape}" fill="{CREAM}"/>')
    stripes = ''.join(f'<rect x="{x}" y="0" width="13" height="78" fill="{BLUE}"/>' for x in range(-6, TW + 13, 26))
    t.append(f'<g clip-path="url(#tclip)">{stripes}<rect y="78" width="{TW}" height="5" fill="{BLUE}"/>'
             f'<rect y="88" width="{TW}" height="1.4" fill="{BLUE}"/></g>')
    t.append(f'<rect x="44" y="22" width="172" height="36" rx="3" fill="{CREAM}" stroke="{INK}" stroke-width="1.6"/>')
    t.append(f'<path d="{shape}" fill="none" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>')

    rows_y = [112, 164, 216, 268]
    labels = ['שם', 'עוגה', 'כיתוב', 'איסוף'] if he else ['NAME', 'CAKE', 'MESSAGE', 'PICKUP']
    widths = [96, 150, 0, 120]
    lx = TW - 22 if he else 22
    d = -1 if he else 1
    pen = '#2c3d8f'
    tl = []
    tl.append(txt(130, 46, 'הזמנה 417' if he else 'ORDER 417', lang, 18, family='serif', weight=650,
                  extra='' if he else 'letter-spacing="2.5"'))
    lens_local = None
    for y, lab, w in zip(rows_y, labels, widths):
        tl.append(txt(lx, y, lab, lang, 13 if not he else 15, weight=800, fill=INK2,
                      side='right' if he else 'left',
                      extra='' if he else 'letter-spacing="1.6"'))
        t.append(f'<path d="M22,{y + 30} H{TW - 22}" stroke="{INK}" stroke-width="1.1" stroke-dasharray="1.5 3.5" stroke-linecap="round"/>')
        if w:
            t.append(f'<path d="{scribble(lx, y + 22, w, rnd, d)}" fill="none" stroke="{pen}" stroke-width="1.7" '
                     f'stroke-linecap="round" stroke-linejoin="round"/>')
        else:
            bx = TW - 22 - 122 if he else 22
            t.append(f'<rect x="{bx}" y="{y + 6}" width="122" height="22" rx="3" fill="{VERM}" fill-opacity=".08" '
                     f'stroke="{VERM}" stroke-width="1.8" stroke-dasharray="5 4"/>')
            tl.append(txt(bx + 61, y + 25.5, '?', 'en', 24, family='serif', weight=800, fill=VERM))
            lens_local = (bx + 61, y + 17)
    t.append(f'<path d="M22,306 H{TW - 22} M22,310 H{TW - 22}" stroke="{INK}" stroke-width="1.1"/>')
    bars = []
    x = 122
    while x < 238:
        bw = rnd.choice([1.2, 1.2, 2.4, 3.4])
        bars.append(f'<rect x="{n(x)}" y="330" width="{bw}" height="42" fill="{INK}"/>')
        x += bw + rnd.choice([1.6, 2.4, 3.2])
    t.append(''.join(bars))
    t.append(f'<g transform="rotate(-14,66,358)" opacity=".85"><circle cx="66" cy="358" r="30" fill="none" stroke="{VERM}" stroke-width="2.6"/>'
             f'<circle cx="66" cy="358" r="23" fill="none" stroke="{VERM}" stroke-width="1.2" stroke-dasharray="2 3"/>'
             f'<path d="M54,364 L66,346 L78,364 Z M54,364 H78" fill="none" stroke="{VERM}" stroke-width="2.2" stroke-linejoin="round"/>'
             f'<circle cx="66" cy="343" r="2.4" fill="{VERM}"/></g>')
    ticket = f'<g transform="{tr}">' + rough(''.join(t)) + ''.join(tl) + '</g>'

    O, T, P = (318, 372), (515, 402), (400, 306)
    Ob, Tb = (318, 490), (515, 508)

    def at(u, f):
        top = (O[0] + (T[0] - O[0]) * u, O[1] + (T[1] - O[1]) * u)
        bot = (Ob[0] + (Tb[0] - Ob[0]) * u, Ob[1] + (Tb[1] - Ob[1]) * u)
        return top[0] + (bot[0] - top[0]) * f, top[1] + (bot[1] - top[1]) * f

    def band(f0, f1):
        a, b, cc, dd = at(0, f0), at(1, f0), at(1, f1), at(0, f1)
        return f'M{n(a[0])},{n(a[1])} L{n(b[0])},{n(b[1])} L{n(cc[0])},{n(cc[1])} L{n(dd[0])},{n(dd[1])} Z'

    k = []
    k.append(f'<ellipse cx="420" cy="512" rx="122" ry="12" fill="{INK}" opacity=".2"/>')
    front = band(0, 1)
    sponge = '#e9c47e'
    layers = [(0, .16, '#cfc9f1'), (.16, .42, sponge), (.42, .5, VERM), (.5, .6, CREAM), (.6, .92, sponge), (.92, 1, '#c9975a')]
    cake = []
    k.append(f'<clipPath id="front"><path d="{front}"/></clipPath>')
    inner = []
    for f0, f1, col in layers:
        inner.append(f'<path d="{band(f0, f1)}" fill="{col}"/>')
    for _ in range(46):
        u = rnd.uniform(.04, .96)
        f = rnd.choice([rnd.uniform(.2, .39), rnd.uniform(.64, .89)])
        x, y = at(u, f)
        inner.append(f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{rnd.uniform(1.2, 2.8):.1f}" ry="{rnd.uniform(.8, 1.6):.1f}" fill="#c8964f"/>')
    for _ in range(10):
        u = rnd.uniform(.05, .95)
        x, y = at(u, .55)
        inner.append(f'<circle cx="{n(x)}" cy="{n(y)}" r="2" fill="{VERM}" opacity=".7"/>')
    drips = [(.1, .1), (.3, .19), (.52, .08), (.74, .16), (.92, .07)]
    pts_top = [at(0, 0), at(1, 0)]
    bottom = []
    for s in range(51):
        u = 1 - s / 50
        f = .16 + sum(a * math.exp(-((u - c0) / .035) ** 2) for c0, a in drips)
        bottom.append(at(u, f))
    drip_d = (f'M{n(pts_top[0][0])},{n(pts_top[0][1])} L{n(pts_top[1][0])},{n(pts_top[1][1])} '
              + ' '.join(f'L{n(x)},{n(y)}' for x, y in bottom) + ' Z')
    inner.append(f'<path d="{drip_d}" fill="#cfc9f1" stroke="{INK}" stroke-width="1.4" stroke-linejoin="round"/>')
    inner.append(''.join(f'<path d="M{n(at(u, .03)[0])},{n(at(u, .03)[1])} l6,1" stroke="{CREAM}" stroke-width="1.6" stroke-linecap="round"/>'
                         for u in (.18, .44, .63, .85)))
    cake.append(f'<g clip-path="url(#front)">{"".join(inner)}</g>')
    cake.append(f'<path d="{front}" fill="none" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>')
    top = f'M{O[0]},{O[1]} Q308,316 {P[0]},{P[1]} L{T[0]},{T[1]} Z'
    cake.append(f'<path d="{top}" fill="#dcd7f6" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>')
    cake.append(f'<path d="M334,360 Q330,330 382,318" fill="none" stroke="{BLUE_L}" stroke-width="3" stroke-linecap="round"/>')
    for _ in range(18):
        x, y = rnd.uniform(350, 470), rnd.uniform(334, 386)
        below_front = (y - O[1]) * (T[0] - O[0]) - (x - O[0]) * (T[1] - O[1]) < -300
        inside_back = (T[0] - P[0]) * (y - P[1]) - (T[1] - P[1]) * (x - P[0]) > 300
        inside_side = (P[0] - O[0]) * (y - O[1]) - (P[1] - O[1]) * (x - O[0]) > 300
        if below_front and inside_back and inside_side:
            a = rnd.uniform(0, math.pi)
            cake.append(f'<path d="M{n(x)},{n(y)} l{n(4 * math.cos(a))},{n(4 * math.sin(a))}" stroke="{rnd.choice([VERM, OCHRE, BLUE])}" '
                        f'stroke-width="1.8" stroke-linecap="round"/>')
    cake.append(f'<path d="M434,372 q14,-16 30,-6 q-12,14 -30,6Z" fill="{TEAL2}" stroke="{INK}" stroke-width="1.3"/>'
                f'<path d="M434,372 q14,-4 26,-5" fill="none" stroke="{INK}" stroke-width=".9"/>')
    for bx, by, r in ((394, 350, 12), (420, 340, 10.5), (412, 364, 11)):
        cake.append(f'<circle cx="{bx}" cy="{by}" r="{r}" fill="{BLUE}" stroke="{INK}" stroke-width="1.5"/>'
                    f'<path d="M{bx - 3},{by - r + 4} l3,2.4 l3,-2.4 M{bx},{by - r + 3} v4" stroke="{BLUE_L}" stroke-width="1.2" fill="none" stroke-linecap="round"/>'
                    f'<circle cx="{n(bx - r * .45)}" cy="{n(by - r * .1)}" r="1.8" fill="{CREAM}" opacity=".85"/>')
    k.append(ghost(''.join(cake), 3, 2.5, .55))
    for bx, by, r in ((506, 292, 10), (528, 312, 8.5)):
        k.append(f'<circle cx="{bx}" cy="{by}" r="{r}" fill="{BLUE}" stroke="{INK}" stroke-width="1.5"/>'
                 f'<path d="M{bx - 3},{by - r + 4} l3,2.4 l3,-2.4" stroke="{BLUE_L}" stroke-width="1.2" fill="none"/>')
    k.append(''.join(f'<circle cx="{n(rnd.uniform(300, 540))}" cy="{n(rnd.uniform(505, 526))}" r="{rnd.uniform(1, 2.4):.1f}" fill="#c9975a"/>'
                     for _ in range(9)))

    lx_, ly_ = rot_pt(lens_local[0], lens_local[1], -7, 130, 210, 92, 58)
    r = 46
    a = math.radians(-45)
    hx1, hy1 = lx_ + (r + 3) * math.cos(a), ly_ + (r + 3) * math.sin(a)
    hx2, hy2 = lx_ + (r + 72) * math.cos(a), ly_ + (r + 72) * math.sin(a)
    fx, fy = lx_ + (r + 22) * math.cos(a), ly_ + (r + 22) * math.sin(a)
    lens = (f'<path d="M{n(hx1)},{n(hy1)} L{n(hx2)},{n(hy2)}" stroke="{INK}" stroke-width="15" stroke-linecap="round"/>'
            f'<path d="M{n(hx1)},{n(hy1)} L{n(fx)},{n(fy)}" stroke="{OCHRE}" stroke-width="11" stroke-linecap="butt"/>'
            f'<circle cx="{n(lx_)}" cy="{n(ly_)}" r="{r}" fill="{BLUE_L}" fill-opacity=".28" stroke="{INK}" stroke-width="7"/>'
            f'<path d="M{n(lx_ - 31)},{n(ly_ - 12)} A33,33 0 0 1 {n(lx_ - 10)},{n(ly_ - 32)}" fill="none" stroke="{CREAM}" stroke-width="3.4" stroke-linecap="round"/>')
    return (rough(''.join(back)) + ticket + rough(''.join(k)) + rough(ghost(lens, 3, 2.5, .6)))


# ------------------------------------------------------------------ invent

def dog_art():
    BR = '#7a4b2c'
    return (
        f'<path d="M40,206 Q46,150 98,146 Q150,150 156,206 Z" fill="{BR}" stroke="{INK}" stroke-width="2"/>'
        f'<path d="M58,62 C28,58 18,112 38,134 C50,146 66,120 68,96 Z" fill="{BR}" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>'
        f'<path d="M138,62 C168,58 178,112 158,134 C146,146 130,120 128,96 Z" fill="{BR}" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>'
        f'<path d="M40,92 q4,14 2,28 M48,84 q3,16 1,32 M156,92 q-4,14 -2,28 M148,84 q-3,16 -1,32" fill="none" stroke="{CREAM}" '
        f'stroke-width="1.3" stroke-linecap="round" opacity=".55"/>'
        f'<ellipse cx="98" cy="96" rx="44" ry="46" fill="#f3ddc0" stroke="{INK}" stroke-width="2.2"/>'
        f'<path d="M66,80 q14,-16 28,-2 q2,16 -12,20 q-16,0 -16,-18Z" fill="{BR}"/>'
        f'<path d="M82,58 q16,-6 32,0" fill="none" stroke="{INK}" stroke-width="1.2" opacity=".5"/>'
        f'<circle cx="81" cy="88" r="5.6" fill="{INK}"/><circle cx="115" cy="88" r="5.6" fill="{INK}"/>'
        f'<circle cx="83" cy="86" r="1.8" fill="{CREAM}"/><circle cx="117" cy="86" r="1.8" fill="{CREAM}"/>'
        f'<ellipse cx="98" cy="119" rx="23" ry="17" fill="{CREAM}" stroke="{INK}" stroke-width="1.6"/>'
        f'<path d="M87,107 Q98,100 109,107 Q105,117 98,118 Q91,117 87,107Z" fill="{INK}"/>'
        f'<path d="M98,118 v6" stroke="{INK}" stroke-width="1.8"/>'
        f'<path d="M92,127 Q98,145 105,127 Z" fill="{VERM}" stroke="{INK}" stroke-width="1.5" stroke-linejoin="round"/>'
        f'<path d="M86,124 Q98,133 110,124" fill="none" stroke="{INK}" stroke-width="1.8" stroke-linecap="round"/>'
        f'<path d="M62,136 Q98,154 134,136 L136,147 Q98,167 60,147Z" fill="{TEAL}" stroke="{INK}" stroke-width="1.8" stroke-linejoin="round"/>'
        f'<circle cx="98" cy="164" r="8.5" fill="{OCHRE_L}" stroke="{INK}" stroke-width="1.8"/>'
        f'<path d="M95,162 l3,4 l3,-4" fill="none" stroke="{INK}" stroke-width="1.2"/>'
        f'<circle cx="162" cy="180" r="13" fill="{VERM}" stroke="{INK}" stroke-width="1.8"/>'
        f'<path d="M150,175 q12,6 24,0 M150,186 q12,-5 24,0" fill="none" stroke="{CREAM}" stroke-width="1.6"/>'
    )


def chair_art():
    return (
        f'<rect x="20" y="18" width="40" height="32" rx="2" fill="{CREAM}" stroke="{INK}" stroke-width="1.6"/>'
        f'<path d="M26,44 l9,-12 l7,8 l5,-5 l8,9Z" fill="{TEAL2}"/><circle cx="50" cy="27" r="3" fill="{OCHRE}"/>'
        f'<clipPath id="chairback"><path d="M54,44 Q98,20 142,44 L144,124 L52,124 Z"/></clipPath>'
        f'<path d="M54,44 Q98,20 142,44 L144,124 L52,124 Z" fill="{CREAM2}" stroke="{INK}" stroke-width="2"/>'
        f'<g clip-path="url(#chairback)">'
        + ''.join(f'<rect x="{x}" y="20" width="7" height="110" fill="{OCHRE_L}"/>' for x in range(56, 146, 16))
        + f'</g><path d="M54,44 Q98,20 142,44 L144,124 L52,124 Z" fill="none" stroke="{INK}" stroke-width="2"/>'
        f'<path d="M52,60 Q28,62 30,94 L34,126 L58,126 Z" fill="{CREAM2}" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>'
        f'<path d="M144,60 Q168,62 166,94 L162,126 L138,126 Z" fill="{CREAM2}" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>'
        f'<rect x="72" y="62" width="52" height="34" rx="11" fill="{TEAL2}" stroke="{INK}" stroke-width="1.8"/>'
        f'<circle cx="98" cy="79" r="2.6" fill="{CREAM}" stroke="{INK}" stroke-width="1"/>'
        f'<path d="M76,66 l8,6 M120,66 l-8,6 M76,92 l8,-6 M120,92 l-8,-6" stroke="{INK}" stroke-width="1" opacity=".55"/>'
        f'<rect x="22" y="106" width="40" height="42" rx="15" fill="{CREAM2}" stroke="{INK}" stroke-width="2"/>'
        f'<rect x="134" y="106" width="40" height="42" rx="15" fill="{CREAM2}" stroke="{INK}" stroke-width="2"/>'
        f'<rect x="52" y="118" width="92" height="26" rx="9" fill="{CREAM}" stroke="{INK}" stroke-width="2"/>'
        f'<path d="M30,148 H166 V164 Q98,172 30,164 Z" fill="{OCHRE}" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>'
        f'<path d="M40,154 q6,6 12,0 q6,6 12,0 q6,6 12,0 q6,6 12,0 q6,6 12,0 q6,6 12,0 q6,6 12,0 q6,6 12,0 q6,6 12,0 q6,6 12,0 q6,6 12,0" '
        f'fill="none" stroke="{INK}" stroke-width="1" opacity=".6"/>'
        f'<path d="M42,165 L46,186 L52,186 L54,166 M142,166 L144,186 L150,186 L154,165" fill="{INK}" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>'
        f'<path d="M170,166 C150,190 120,184 110,194" fill="none" stroke="{TEAL}" stroke-width="1.6"/>'
        f'<circle cx="172" cy="172" r="13" fill="{TEAL2}" stroke="{INK}" stroke-width="1.8"/>'
        f'<path d="M162,166 q10,8 20,2 M161,175 q11,6 22,0 M166,162 q-2,10 4,22" fill="none" stroke="{CREAM}" stroke-width="1.3"/>'
        f'<path d="M156,148 L184,186 M188,150 L160,188" stroke="{INK}" stroke-width="2.2" stroke-linecap="round"/>'
        f'<circle cx="156" cy="148" r="2.6" fill="{OCHRE}" stroke="{INK}"/><circle cx="188" cy="150" r="2.6" fill="{OCHRE}" stroke="{INK}"/>'
    )


def card(cid, cx, cy, ang, panel, art, label, num, lang):
    shell = (f'<rect x="-102" y="-145" width="220" height="310" rx="14" fill="{INK}" opacity=".2"/>'
             f'<rect x="-110" y="-155" width="220" height="310" rx="14" fill="{CREAM}" stroke="{INK}" stroke-width="2.2"/>'
             f'<rect x="-103" y="-148" width="206" height="296" rx="10" fill="none" stroke="{INK}" stroke-width=".7" opacity=".4"/>'
             f'<clipPath id="{cid}"><rect x="-98" y="-143" width="196" height="206" rx="8"/></clipPath>'
             f'<g clip-path="url(#{cid})"><rect x="-98" y="-143" width="196" height="206" fill="{panel}"/>'
             + corner_dots(-98, -143, 196, 206, CREAM, 7, 2.6)
             + f'<g transform="translate(-98,-143)">{art}</g></g>'
             f'<rect x="-98" y="-143" width="196" height="206" rx="8" fill="none" stroke="{INK}" stroke-width="1.6"/>'
             + star4(-84, -129, 6, CREAM) + star4(84, 49, 6, CREAM)
             + f'<path d="M-60,118 H-10 M10,118 H60" stroke="{INK}" stroke-width="1"/>'
             f'<path d="M0,113 l5,5 l-5,5 l-5,-5Z" fill="{panel}" stroke="{INK}" stroke-width="1"/>')
    texts = (txt(0, 100, label, lang, 24 if lang == 'en' else 25, family='serif', weight=640)
             + txt(0, 142, num, lang, 11 if lang == 'en' else 13, weight=800, fill=INK2,
                   extra='letter-spacing="2.4"' if lang == 'en' else ''))
    return (f'<g transform="translate({cx},{cy}) rotate({ang})">' + rough(shell) + texts + '</g>')


def scene_invent(lang):
    he = lang == 'he'
    back = []
    cx, cy = 280, 262
    rays = []
    for i in range(32):
        a0 = 2 * math.pi * i / 32
        R = 244 if i % 2 == 0 else 196
        a1, a2 = a0 - .045, a0 + .045
        rays.append(f'M{cx},{cy} L{n(cx + R * math.cos(a1))},{n(cy + R * math.sin(a1))} '
                    f'L{n(cx + R * math.cos(a2))},{n(cy + R * math.sin(a2))} Z')
    back.append(f'<path d="{" ".join(rays)}" fill="{OCHRE_L}" opacity=".85"/>')
    back.append(halftone(cx, cy, 120, 8, '#eb9a82', 3.1, hx=cx - 80, hy=cy - 90))
    back.append(f'<g transform="translate(284,322) rotate(-3)">'
                f'<rect x="-100" y="-148" width="210" height="300" rx="14" fill="{INK}" opacity=".18"/>'
                f'<rect x="-105" y="-150" width="210" height="300" rx="14" fill="{CREAM}" stroke="{INK}" stroke-width="2"/>'
                f'<rect x="-93" y="-138" width="186" height="276" rx="9" fill="url(#lattice)" stroke="{INK}" stroke-width="1.4"/>'
                f'<circle cx="0" cy="0" r="30" fill="{CREAM}" stroke="{INK}" stroke-width="1.6"/>'
                + star4(0, 0, 18, VERM) + '</g>')
    names = ('בעלי כלבים', 'בתי אבות') if he else ('Dog owners', 'Care homes')
    nums = ('קלף 05', 'קלף 10') if he else ('NO. 05', 'NO. 10')
    a = card('cardA', 158, 288, -13, '#e3a63a', dog_art(), names[0], nums[0], lang)
    b = card('cardB', 402, 276, 10, '#d9583e', chair_art(), names[1], nums[1], lang)
    top = []
    sparks = []
    for i, ang in enumerate(range(-160, -10, 25)):
        r0, r1 = 34, 46 if i % 2 else 52
        t = math.radians(ang)
        sparks.append(f'<path d="M{n(281 + r0 * math.cos(t))},{n(72 + r0 * math.sin(t))} L{n(281 + r1 * math.cos(t))},{n(72 + r1 * math.sin(t))}" '
                      f'stroke="{VERM if i % 2 else INK}" stroke-width="2.6" stroke-linecap="round"/>')
    top.append(''.join(sparks))
    top.append(ghost(f'<circle cx="281" cy="72" r="25" fill="{VERM}" stroke="{INK}" stroke-width="2.2"/>'
                     f'<path d="M281,60 V84 M269,72 H293" stroke="{CREAM}" stroke-width="5" stroke-linecap="round"/>', 3, 2.5, .5))
    bulb = (f'<path d="M262,492 l-12,-4 M298,492 l12,-4 M280,470 v-10 M266,476 l-7,-7 M294,476 l7,-7" stroke="{INK}" stroke-width="2" stroke-linecap="round"/>'
            f'<circle cx="280" cy="498" r="15" fill="{OCHRE_L}" stroke="{INK}" stroke-width="2"/>'
            f'<path d="M274,500 q3,-6 6,0 q3,-6 6,0" fill="none" stroke="{VERM}" stroke-width="1.6"/>'
            f'<rect x="272" y="512" width="16" height="10" rx="2" fill="{INK2}" stroke="{INK}" stroke-width="1.4"/>'
            f'<path d="M272,516 h16" stroke="{CREAM}" stroke-width="1"/>')
    top.append(bulb)
    top.append(star4(470, 70, 9, VERM) + star4(92, 92, 7, INK) + star4(508, 440, 6, OCHRE) + star4(60, 470, 8, VERM))
    return rough(''.join(back)) + a + b + rough(''.join(top))


SCENES = {'bridge': scene_bridge, 'radius': scene_radius, 'memory': scene_memory, 'invent': scene_invent}


# ------------------------------------------------------------------ page

def font_faces():
    faces = [
        ('Fraunces', 'fraunces-latin-wght-normal.woff2', '100 900'),
        ('DM Sans', 'dm-sans-latin-wght-normal.woff2', '100 1000'),
        ('Suez One', 'suez-one-hebrew-400-normal.woff2', '400'),
        ('Assistant', 'assistant-hebrew-wght-normal.woff2', '200 800'),
    ]
    css = []
    for fam, file, wt in faces:
        path = FONT_DIR / file
        if not path.is_file():
            sys.exit(f'Missing font {path}')
        b64 = base64.b64encode(path.read_bytes()).decode('ascii')
        css.append('@font-face{font-family:"' + fam + '";src:url(data:font/woff2;base64,' + b64
                   + ') format("woff2");font-weight:' + wt + ';font-style:normal;font-display:block}')
    return ''.join(css)


CSS = """
*{box-sizing:border-box;margin:0;padding:0}
html,body{width:1200px;height:630px;overflow:hidden}
body{position:relative;color:#241f1a;font-family:"DM Sans",sans-serif;-webkit-font-smoothing:antialiased;
 background:radial-gradient(ellipse 62% 78% at 22% 20%,#faf3e6 0,rgba(250,243,230,0) 72%),
 radial-gradient(ellipse 50% 60% at 86% 90%,#ecdfc6 0,rgba(236,223,198,0) 70%),#f3e8d3}
.frame{position:absolute;inset:22px;border:1px solid rgba(36,31,26,.62)}
.frame:after{content:"";position:absolute;inset:6px;border:1px solid rgba(36,31,26,.16)}
.art{position:absolute;top:40px;width:560px;height:550px;overflow:visible}
[dir=ltr] .art{right:30px}
[dir=rtl] .art{left:30px}
.col{position:absolute;top:66px;bottom:62px;width:500px;display:flex;flex-direction:column}
[dir=ltr] .col{left:78px}
[dir=rtl] .col{right:78px}
.kicker{display:flex;align-items:center;gap:14px;color:var(--acc);font:700 14px/1 "DM Sans",sans-serif;letter-spacing:.2em;text-transform:uppercase}
.kicker i{flex:1;height:1px;background:currentColor;opacity:.5}
.kicker b{color:#241f1a;letter-spacing:.14em;font-weight:700}
.main{margin-block:auto;padding-block:14px}
.title{font-family:Fraunces,serif;font-weight:640;font-size:108px;line-height:.97;letter-spacing:-.03em;
 text-wrap:balance;color:#241f1a;text-shadow:3px 3px 0 var(--accl)}
.title em{font-style:normal;color:var(--acc)}
.teaser{margin-top:26px;max-width:440px;font:500 25px/1.32 "DM Sans",sans-serif;color:#4b4035}
.foot{display:flex;align-items:center;gap:12px;padding-top:16px;border-top:1px solid rgba(36,31,26,.42)}
.foot svg{width:46px;height:32px;flex:none}
.word{font:640 25px/1 Fraunces,serif;letter-spacing:-.01em}
.url{margin-inline-start:auto;font:600 15px/1 "DM Sans",sans-serif;letter-spacing:.08em;color:#4b4035}
[lang=he] body{font-family:Assistant,"DM Sans",sans-serif}
[lang=he] .title{font-family:"Suez One",Fraunces,serif;font-weight:400;line-height:1.08;letter-spacing:0;text-shadow:-3px 3px 0 var(--accl)}
[lang=he] .kicker{font-family:Assistant,"DM Sans",sans-serif;font-size:18px;font-weight:800;letter-spacing:.04em;text-transform:none}
[lang=he] .kicker b{font-family:"DM Sans",sans-serif;font-size:14px;letter-spacing:.14em}
[lang=he] .teaser{font:600 28px/1.32 Assistant,"DM Sans",sans-serif}
.over{position:absolute;inset:0;width:1200px;height:630px;pointer-events:none}
"""


def overlay(cfg, he):
    acc = cfg['acc']
    o = [f'<defs>{grain_pattern()}</defs>']
    crop = []
    for x, y, sx, sy in ((22, 22, -1, -1), (1178, 22, 1, -1), (22, 608, -1, 1), (1178, 608, 1, 1)):
        crop.append(f'M{x},{y + sy * 8} V{y + sy * 20} M{x + sx * 8},{y} H{x + sx * 20}')
    o.append(f'<path d="{" ".join(crop)}" stroke="{INK}" stroke-width="1" fill="none"/>')

    def reg(x, y):
        m = (f'<circle cx="{x}" cy="{y}" r="5.5" fill="none" stroke-width="1"/>'
             f'<path d="M{x - 9},{y} H{x + 9} M{x},{y - 9} V{y + 9}" stroke-width="1"/>')
        return (f'<g stroke="{acc}" transform="translate(1.4,1)" opacity=".8">{m}</g>'
                f'<g stroke="{INK}">{m}</g>')

    o.append(reg(11, 315) + reg(1189, 315) + reg(600, 11))
    bar = cfg['bar']
    x0 = 50 if he else 1150 - len(bar) * 13
    o.append(''.join(f'<rect x="{x0 + i * 13}" y="613" width="10" height="9" fill="{c}"/>' for i, c in enumerate(bar)))
    o.append(f'<rect width="{W}" height="{H}" fill="url(#grain)"/>')
    return f'<svg class="over" viewBox="0 0 {W} {H}" aria-hidden="true">{"".join(o)}</svg>'


def page_html(code, lang, fonts):
    cfg = COVERS[code]
    he = lang == 'he'
    t = cfg[lang]
    art = SCENES[code](lang)
    return (
        f'<!doctype html><html lang="{lang}" dir="{"rtl" if he else "ltr"}"><head><meta charset="utf-8">'
        f'<style>{fonts}{CSS}</style></head>'
        f'<body style="--acc:{cfg["acc"]};--accl:{cfg["accl"]}">'
        '<div class="frame"></div>'
        f'<svg class="art" viewBox="0 0 560 550" aria-hidden="true">{defs(cfg["ghost"])}{art}</svg>'
        '<div class="col">'
        f'<div class="kicker"><b dir="ltr">{cfg["no"]} / 04</b><i></i><span>{KICKER[lang]}</span></div>'
        f'<div class="main"><h1 class="title" data-max="{112 if he else 108}" data-h="318">{t["title"]}</h1>'
        f'<p class="teaser">{escape(t["teaser"])}</p></div>'
        f'<div class="foot">{PAIR_ICON}<span class="word" dir="ltr">BizCupid</span>'
        '<span class="url" dir="ltr">bizcupid.com</span></div>'
        '</div>'
        f'{overlay(cfg, he)}'
        '</body></html>'
    )


LOAD_FONTS_JS = """async () => {
  const want = [['640 40px Fraunces','Ab'],['500 20px "DM Sans"','Ab'],['40px "Suez One"','אב'],['600 20px Assistant','אב']];
  await Promise.all(want.map(([f,t]) => document.fonts.load(f, t)));
  await document.fonts.ready;
  return want.map(([f,t]) => document.fonts.check(f, t));
}"""

FIT_JS = """() => {
  const t = document.querySelector('.title'), col = document.querySelector('.col');
  let s = +t.dataset.max;
  const fits = () => t.scrollWidth <= t.clientWidth + 1 && t.offsetHeight <= +t.dataset.h
    && col.scrollHeight <= col.clientHeight + 1;
  t.style.fontSize = s + 'px';
  while (!fits() && s > 40) { s -= 2; t.style.fontSize = s + 'px'; }
  return s;
}"""


def main():
    ap = argparse.ArgumentParser(description='Render BizCupid experiment covers.')
    ap.add_argument('--only', default='', help='comma separated codes, for example bridge,invent')
    ap.add_argument('--out', default=str(OUT_DIR), help='output folder')
    args = ap.parse_args()
    codes = [c for c in args.only.split(',') if c] or list(COVERS)
    bad = [c for c in codes if c not in COVERS]
    if bad:
        sys.exit(f'Unknown code {", ".join(bad)}')

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit('Python Playwright is required. Install it with pip install playwright and playwright install chromium')
    try:
        from PIL import Image
    except ImportError:
        sys.exit('Pillow is required for the WebP posters. Install it with pip install pillow')

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    fonts = font_faces()
    clip = {'x': 0, 'y': 0, 'width': W, 'height': H}

    def prepare(page, code, lang):
        page.set_content(page_html(code, lang, fonts), wait_until='load')
        ok = page.evaluate(LOAD_FONTS_JS)
        if not all(ok):
            sys.exit(f'Fonts failed to load for {code}-{lang}: {ok}')
        size = page.evaluate(FIT_JS)
        page.wait_for_timeout(60)
        return size

    def report(target, note):
        name = target.relative_to(ROOT) if target.is_relative_to(ROOT) else target
        print(f'{name}  {note}  {target.stat().st_size // 1024} KB')

    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={'width': W, 'height': H}, device_scale_factor=1,
                                  java_script_enabled=True, offline=True)
        small = browser.new_context(viewport={'width': W, 'height': H}, device_scale_factor=0.5,
                                    java_script_enabled=True, offline=True)
        page = ctx.new_page()
        poster_page = small.new_page()
        for code in codes:
            for lang in ('en', 'he'):
                size = prepare(page, code, lang)
                target = out / f'{code}-{lang}.png'
                page.screenshot(path=str(target), clip=clip, type='png', animations='disabled')
                report(target, f'title {size}px')

                prepare(poster_page, code, lang)
                raw = poster_page.screenshot(clip=clip, type='png', animations='disabled')
                img = Image.open(io.BytesIO(raw)).convert('RGB')
                if img.size != POSTER:
                    img = img.resize(POSTER, Image.LANCZOS)
                poster = out / f'{code}-{lang}.webp'
                img.save(poster, 'WEBP', quality=82, method=6)
                report(poster, f'poster {POSTER[0]}x{POSTER[1]}')
        small.close()
        ctx.close()
        browser.close()


if __name__ == '__main__':
    main()
