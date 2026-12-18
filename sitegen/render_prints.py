#!/usr/bin/env python3
"""Render the eight BizCupid blog prints, one per older article.

Usage
    python sitegen/render_prints.py [--only ranking,remote] [--out DIR]

Writes docs/blog/prints/{metric}-{lang}.png at 1200x630 for social cards and a
matching {metric}-{lang}.webp at the same size for the pictures shown on the
site. Metrics are solo, counting, partner, ranking, remote, sound, handoff and
pricing. Langs are en and he. Nothing else is written.

Each print is drawn from the control inside its own article. The three runs,
the two accounts, the introduction, the label toggle, the remote keys, the two
clips, the handover and the calculator. Everything is inline SVG and HTML type.
Fonts come from docs/fonts as data URIs. Needs Python Playwright with its
bundled Chromium and Pillow. Runs offline. Not part of build.py.

Shared plates, palette and page chrome are imported from render_covers.py,
which is left untouched and still owns the four game covers.
"""

import argparse
import math
import random
import sys
from html import escape
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import render_covers as rc  # noqa: E402
from render_covers import (  # noqa: E402
    INK, INK2, PAPER2, CREAM, CREAM2, TEAL, TEAL2, TEAL_L, ORANGE, ORANGE_T, ORANGE_L,
    BLUE, BLUE_L, OCHRE, OCHRE_L, VERM, VERM_T, SKINS, W, H,
    n, ghost, rough, txt, halftone, star4, person, scribble,
)

ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = ROOT / 'docs' / 'blog' / 'prints'
AW = 560  # art box width

PLUM = '#7a2f4f'
PLUM_L = '#e2b9c6'
OLIVE = '#55682a'
OLIVE_L = '#cbd79b'
FOREST = '#1f5f4a'
FOREST_L = '#a8d3bd'
BRASS = '#8a5a0c'

KINDS = {
    'experiment': ('Experiment', 'ניסוי'),
    'graphic': ('Infographic', 'אינפוגרפיקה'),
    'method': ('Method', 'שיטה'),
    'app': ('App', 'אפליקציה'),
}
BLOG = {'en': 'Blog', 'he': 'בלוג'}

PRINTS = {
    'solo': {
        'kind': 'experiment', 'acc': PLUM, 'accl': PLUM_L, 'ghost': '#a8506f',
        'bar': [INK, PLUM, '#a8506f', PLUM_L, VERM, OCHRE_L],
        'en': {'title': 'What if I’m the <em>only person</em> here?',
               'teaser': 'Network off. Two made-up projects. One changed word.'},
        'he': {'title': 'ואם אני <em>היחיד</em> פה?',
               'teaser': 'הרשת כבויה. שני פרויקטים מומצאים. מילה אחת שהשתנתה.'},
    },
    'counting': {
        'kind': 'graphic', 'acc': TEAL, 'accl': TEAL_L, 'ghost': TEAL2,
        'bar': [INK, TEAL, TEAL2, TEAL_L, VERM, OCHRE],
        'en': {'title': 'Three agents. <em>How many people?</em>',
               'teaser': 'Each GitHub account counts once.'},
        'he': {'title': 'שלושה סוכנים. <em>כמה אנשים?</em>',
               'teaser': 'כל חשבון GitHub נספר פעם אחת.'},
    },
    'partner': {
        'kind': 'method', 'acc': ORANGE_T, 'accl': ORANGE_L, 'ghost': ORANGE,
        'bar': [INK, ORANGE, ORANGE_L, TEAL2, BLUE, PAPER2],
        'en': {'title': 'How to find a <em>marketing partner</em> for your app',
               'teaser': 'One introduction and one small paid pilot.'},
        'he': {'title': 'איך למצוא <em>שותף לשיווק</em> האפליקציה שלך',
               'teaser': 'היכרות אחת ופיילוט קטן בתשלום.'},
    },
    'ranking': {
        'kind': 'experiment', 'acc': VERM_T, 'accl': '#f1c2b4', 'ghost': VERM,
        'bar': [INK, VERM, '#f0aa9a', OCHRE, TEAL2, CREAM2],
        'en': {'title': 'I changed <em>one label</em>',
               'teaser': 'Same sentence. A different card came first.'},
        'he': {'title': 'שיניתי <em>תגית אחת</em>',
               'teaser': 'אותו משפט. כרטיס אחר עלה ראשון.'},
    },
    'remote': {
        'kind': 'app', 'acc': OLIVE, 'accl': OLIVE_L, 'ghost': '#7d9a3a',
        'bar': [INK, OLIVE, '#7d9a3a', OLIVE_L, OCHRE, VERM],
        'en': {'title': 'Can you serve <em>38 orders</em> with a TV remote?',
               'teaser': 'Two portions of tahini. Eight presses or five.'},
        'he': {'title': 'אפשר להגיש <em>38 מנות</em> עם שלט של טלוויזיה?',
               'teaser': 'פעמיים טחינה. שמונה לחיצות או חמש.'},
    },
    'sound': {
        'kind': 'experiment', 'acc': BLUE, 'accl': BLUE_L, 'ghost': '#5b56a8',
        'bar': [INK, BLUE, '#5b56a8', BLUE_L, VERM, OCHRE_L],
        'en': {'title': 'What just <em>hit the floor?</em>',
               'teaser': 'Two seconds of sound. One tiny edit.'},
        'he': {'title': 'מה <em>נפל</em> עכשיו על הרצפה?',
               'teaser': 'שתי שניות של סאונד ושינוי קטן אחד.'},
    },
    'handoff': {
        'kind': 'method', 'acc': FOREST, 'accl': FOREST_L, 'ghost': '#3d8a6f',
        'bar': [INK, FOREST, '#3d8a6f', FOREST_L, VERM, OCHRE],
        'en': {'title': 'What should my agent <em>tell yours?</em>',
               'teaser': 'One approved answer crossed. The drafts stayed home.'},
        'he': {'title': 'מה הסוכן שלי אמור <em>לספר לשלך?</em>',
               'teaser': 'תשובה מאושרת אחת עברה. הטיוטות נשארו בבית.'},
    },
    'pricing': {
        'kind': 'method', 'acc': BRASS, 'accl': OCHRE_L, 'ghost': OCHRE,
        'bar': [INK, BRASS, OCHRE, OCHRE_L, TEAL, VERM],
        'en': {'title': 'Would you pay for <em>40&nbsp;minutes</em> back?',
               'teaser': 'Time saved, less the setup, less the fee.'},
        'he': {'title': 'כמה הייתם משלמים כדי לקבל <em>40&nbsp;דקות</em> בחזרה?',
               'teaser': 'הזמן שנחסך, פחות ההקמה, פחות המחיר.'},
    },
}


# ---------------------------------------------------------------- helpers

def fx(x, he):
    """Mirror an x coordinate inside the art box for Hebrew."""
    return AW - x if he else x


def mirror(frag, he):
    """Flip drawn shapes for Hebrew so the picture reads right to left. Type is placed separately."""
    return f'<g transform="translate({AW},0) scale(-1,1)">{frag}</g>' if he else frag


def pill(x, y, s, lang, size=15, fill=CREAM, stroke=INK, color=INK, weight=700, family='sans', pad=12, sw=1.6):
    he = lang == 'he'
    k = (0.62 if family == 'serif' else 0.5) if he else 0.56
    w = len(s) * size * k + pad * 2
    h = size + 12
    return (f'<rect x="{n(x - w / 2)}" y="{n(y - h / 2)}" width="{n(w)}" height="{n(h)}" rx="{n(h / 2)}" '
            f'fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
            + txt(x, y + size * 0.34, s, lang, size, family=family, weight=weight, fill=color))


def arrow(x, y, ang, s, color):
    """Solid arrow head with its tip at (x, y), pointing along ang degrees."""
    a = math.radians(ang)
    bx, by = x - s * math.cos(a), y - s * math.sin(a)
    px, py = -math.sin(a) * s * .55, math.cos(a) * s * .55
    return (f'<path d="M{n(x)},{n(y)} L{n(bx + px)},{n(by + py)} L{n(bx - px)},{n(by - py)}Z" '
            f'fill="{color}"/>')


def check(x, y, s, color, sw=3):
    return (f'<path d="M{n(x - s)},{n(y)} l{n(s * .7)},{n(s * .75)} l{n(s * 1.3)},{n(-s * 1.5)}" fill="none" '
            f'stroke="{color}" stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round"/>')


def halo(color=CREAM, w=6):
    return f'stroke="{color}" stroke-width="{w}" paint-order="stroke" stroke-linejoin="round"'


def sector_dots(cx, cy, R, a0, a1, step, color, rmax, angle=18):
    """Halftone wedge between a0 and a1 degrees (clockwise from 3 o'clock). Dots grow outwards."""
    a = math.radians(angle)
    ca, sa = math.cos(a), math.sin(a)
    k = int(R / step) + 2
    dots = []
    for i in range(-k, k + 1):
        for j in range(-k, k + 1):
            u, v = i * step, j * step
            dx, dy = u * ca - v * sa, u * sa + v * ca
            d = math.hypot(dx, dy)
            if d > R - 3 or d < 10:
                continue
            ang = math.degrees(math.atan2(dy, dx)) % 360
            if not (a0 + 2 <= ang <= a1 - 2):
                continue
            r = rmax * (0.22 + 0.78 * d / R)
            dots.append(f'<circle cx="{n(cx + dx)}" cy="{n(cy + dy)}" r="{r:.2f}"/>')
    return f'<g fill="{color}">{"".join(dots)}</g>'


# ------------------------------------------------------------------- solo
# Control: three recorded runs with the network switched off. 0, 1, 0 suggestions.

def silhouette(x, y, h, color):
    hr = h * 0.17
    cy = y - h + hr
    sh = cy + hr + h * 0.07
    hw = h * 0.24
    d = (f'M{n(x - hw * .72)},{n(y)} L{n(x - hw)},{n(sh + h * .15)} '
         f'Q{n(x - hw)},{n(sh)} {n(x - hw * .45)},{n(sh)} L{n(x + hw * .45)},{n(sh)} '
         f'Q{n(x + hw)},{n(sh)} {n(x + hw)},{n(sh + h * .15)} L{n(x + hw * .72)},{n(y)} Z')
    return (f'<g fill="{CREAM}" fill-opacity=".35" stroke="{color}" stroke-width="1.6" stroke-dasharray="4 4" '
            f'stroke-linecap="round"><path d="{d}"/><circle cx="{n(x)}" cy="{n(cy)}" r="{n(hr)}"/></g>')


def scene_solo(lang):
    he = lang == 'he'
    art = [halftone(280, 268, 190, 8.5, PLUM_L, 3.6, hx=190, hy=160)]

    # The unplugged network.
    art.append(
        f'<path d="M210,65 C262,65 268,22 330,26 S430,64 480,38 S540,18 566,16" fill="none" stroke="{INK}" '
        f'stroke-width="4.5" stroke-linecap="round"/>'
        + ghost(f'<rect x="58" y="38" width="54" height="54" rx="9" fill="{CREAM}" stroke="{INK}" stroke-width="2.2"/>'
                f'<circle cx="85" cy="57" r="4.2" fill="{INK}"/><circle cx="85" cy="73" r="4.2" fill="{INK}"/>'
                f'<path d="M150,57 H172 M150,73 H172" stroke="{INK}" stroke-width="4.5" stroke-linecap="round"/>'
                f'<rect x="170" y="46" width="42" height="38" rx="8" fill="{PLUM}" stroke="{INK}" stroke-width="2.2"/>'
                f'<path d="M180,54 v22 M188,54 v22" stroke="{CREAM}" stroke-width="1.6" opacity=".7"/>', 3, 2.5, .6)
        + f'<path d="M122,48 l9,7 M120,65 h11 M122,82 l9,-7" stroke="{VERM}" stroke-width="2.8" stroke-linecap="round"/>')

    # A room of empty places and one person.
    rows = [(184, 46, 76, 68, 7), (252, 54, 85, 78, 6), (324, 62, 100, 90, 5), (402, 72, 76, 102, 5)]
    hero = None
    for r, (y, h, x0, dx, k) in enumerate(rows):
        for i in range(k):
            x = x0 + i * dx
            if r == 2 and i == 2:
                hero = (x, y, h)
                continue
            art.append(silhouette(x, y, h, PLUM))
    hx, hy, hh = hero
    fig, _ = person(hx, hy, hh + 6, VERM, SKINS[1], style=1)
    art.append(f'<ellipse cx="{hx}" cy="{hy + 2}" rx="44" ry="9" fill="{OCHRE_L}" stroke="{INK}" stroke-width="1.4"/>'
               + ghost(fig, 2.5, 2, .6)
               + star4(hx + 44, hy - hh - 6, 7, OCHRE) + star4(hx - 46, hy - hh + 8, 5, VERM))

    # Three run stubs.
    runs = [
        (('Game only', 'רק המשחק'), ('0 suggestions', '0 הצעות'), False),
        (('+ clip tool, building', '+ כלי בפיתוח'), ('1 suggestion', 'הצעה אחת'), True),
        (('+ clip tool, planned', '+ כלי בתכנון'), ('0 suggestions', '0 הצעות'), False),
    ]
    xs = [16, 198, 380]
    if he:
        xs.reverse()
    shapes, text = [], []
    for i, (x, (label, result, hot)) in enumerate(zip(xs, runs)):
        box = (f'<rect x="{x}" y="446" width="164" height="80" rx="5" fill="{PLUM_L if hot else CREAM}" '
               f'stroke="{INK}" stroke-width="2"/>'
               f'<path d="M{x + 8},478 H{x + 156}" stroke="{INK}" stroke-width="1.1" stroke-dasharray="1.5 4" stroke-linecap="round"/>')
        shapes.append(ghost(box, 3, 2.5, .6) if hot else box)
        bx = x + 164 - 14 if he else x + 14
        shapes.append(f'<circle cx="{bx}" cy="446" r="13" fill="{INK}"/>')
        text.append(txt(bx, 451.5, str(i + 1), 'en', 15, weight=800, fill=CREAM))
        text.append(txt(x + 82, 470, label[he], lang, 14 if he else 13, weight=700, fill=INK2))
        text.append(txt(x + 82, 510, result[he], lang, 23 if he else 19, family='serif', weight=650,
                        fill=PLUM if hot else INK))
    text.append(pill(404, 84, 'הרשת כבויה' if he else 'Network off', lang, 15, weight=800))
    return rough(''.join(art) + ''.join(shapes)) + ''.join(text)


# --------------------------------------------------------------- counting
# Control: the two-account diagram. Noa runs three agents, Dan joins from a guest chat.

def terminal(cx, cy, ang):
    body = (f'<rect x="-46" y="-33" width="92" height="66" rx="9" fill="{INK}"/>'
            f'<circle cx="-34" cy="-22" r="2.8" fill="{VERM}"/><circle cx="-25" cy="-22" r="2.8" fill="{OCHRE}"/>'
            f'<circle cx="-16" cy="-22" r="2.8" fill="{TEAL_L}"/>'
            f'<rect x="-40" y="-13" width="80" height="40" rx="4" fill="{TEAL}"/>'
            f'<path d="M-30,-3 l10,8 l-10,8" fill="none" stroke="{CREAM}" stroke-width="3.2" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="M-13,15 h15" stroke="{OCHRE_L}" stroke-width="3.2" stroke-linecap="round"/>'
            f'<path d="M-5,33 l5,8 l5,-8Z" fill="{INK}"/>')
    return f'<g transform="translate({n(cx)},{n(cy)}) rotate({n(ang)})">{ghost(body, 3, 2.5, .65)}</g>'


def scene_counting(lang):
    he = lang == 'he'
    s = -1 if he else 1

    def P(x):
        return fx(x, he)

    def arms(left, right):
        a, b = (P(left[0]), left[1]), (P(right[0]), right[1])
        return [b, a] if he else [a, b]

    art = [halftone(280, 232, 182, 8.5, TEAL_L, 3.6, hx=P(190), hy=130)]
    hand = (P(214), 316)
    strings = []
    for cx, cy, ang in ((92, 150, -8), (205, 100, 4), (305, 166, 9)):
        tx, ty = P(cx), cy + 40
        strings.append(f'M{n(hand[0])},{hand[1]} Q{n((hand[0] + tx) / 2 + s * 12)},{n((hand[1] + ty) / 2 + 22)} {n(tx)},{n(ty)}')
    dan_hand = (P(372), 314)
    strings.append(f'M{n(dan_hand[0])},{dan_hand[1]} Q{n(P(384))},250 {n(P(418))},193')
    art.append(f'<path d="{" ".join(strings)}" fill="none" stroke="{INK}" stroke-width="1.7" stroke-linecap="round"/>')
    for cx, cy, ang in ((92, 150, -8), (205, 100, 4), (305, 166, 9)):
        art.append(terminal(P(cx), cy, s * ang))
    bubble = (f'<path d="M-8,27 l4,16 l13,-16Z" fill="{CREAM}" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>'
              f'<rect x="-50" y="-33" width="100" height="62" rx="24" fill="{CREAM}" stroke="{INK}" stroke-width="2.2"/>'
              f'<path d="M-7,28 h15" stroke="{CREAM}" stroke-width="3"/>'
              f'<circle cx="-18" cy="-2" r="5" fill="{INK2}"/><circle cx="0" cy="-2" r="5" fill="{INK2}"/>'
              f'<circle cx="18" cy="-2" r="5" fill="{INK2}"/>')
    art.append(f'<g transform="translate({n(P(422))},150)">{ghost(bubble, 3, 2.5, .65)}</g>')

    for x in (170, 410):
        art.append(f'<ellipse cx="{n(P(x))}" cy="398" rx="74" ry="10" fill="{INK}" opacity=".16"/>')
    noa, _ = person(P(170), 396, 150, VERM, SKINS[1], style=1, arms=arms((128, 372), (214, 316)))
    dan, _ = person(P(410), 396, 136, OCHRE, SKINS[0], style=0, arms=arms((372, 314), (448, 372)))
    art.append(ghost(noa, 3, 2.5, .55) + ghost(dan, 3, 2.5, .55))
    art.append(star4(P(520), 60, 8, VERM) + star4(P(36), 262, 6, TEAL) + star4(P(524), 300, 5, INK))

    text = [txt(280, 36, 'דוגמה מומצאת עם שני חשבונות GitHub' if he else 'A made-up example with two GitHub accounts',
                lang, 16 if he else 15, weight=700, fill=INK2)]
    for x, name, cap in ((170, ('Noa', 'נועה'), ('3 coding agents', '3 סוכני קוד')),
                         (410, ('Dan', 'דן'), ('1 guest chat', 'צ׳אט אורח אחד'))):
        text.append(txt(P(x), 428, name[he], lang, 25, family='serif', weight=650))
        text.append(txt(P(x), 450, cap[he], lang, 17 if he else 15, weight=800, fill=TEAL))

    boxes = [16, 290]
    if he:
        boxes.reverse()
    tally = [('1', TEAL, (('account confirmed', 'installation'), ('חשבון אחד', 'שאישר התקנה'))),
             ('2', VERM_T, (('accounts with', 'active cards'), ('חשבונות עם', 'כרטיסים פעילים')))]
    shapes = []
    for x0, (num, col, lines) in zip(boxes, tally):
        shapes.append(f'<rect x="{x0}" y="466" width="254" height="66" rx="6" fill="{CREAM}" stroke="{INK}" stroke-width="2"/>')
        nx = x0 + 254 - 36 if he else x0 + 36
        lx = x0 + 254 - 70 if he else x0 + 70
        shapes.append(f'<path d="M{n((nx + lx) / 2)},476 V522" stroke="{INK}" stroke-width="1.1" stroke-dasharray="1.5 4" stroke-linecap="round"/>')
        text.append(txt(nx, 517, num, 'en', 50, family='serif', weight=650, fill=col))
        for k, line in enumerate(lines[he]):
            text.append(txt(lx, 494 + k * 21, line, lang, 17 if he else 16, weight=700,
                            side='right' if he else 'left'))
    return rough(''.join(art) + ''.join(shapes)) + ''.join(text)


# ---------------------------------------------------------------- partner
# Control: the prompt that looks for one person who already helps the next customer.

def scene_partner(lang):
    he = lang == 'he'
    art = [halftone(236, 214, 176, 8.5, ORANGE_L, 3.6, hx=150, hy=120)]

    bakery = [f'<rect x="360" y="232" width="176" height="168" fill="{CREAM}" stroke="{INK}" stroke-width="2.2"/>',
            f'<rect x="360" y="232" width="176" height="168" fill="url(#hatch)" opacity=".14"/>',
            f'<rect x="382" y="176" width="132" height="36" rx="3" fill="{INK}"/>',
            f'<path d="M402,212 V218 M494,212 V218" stroke="{INK}" stroke-width="2"/>']
    for i in range(8):
        x = 352 + i * 24
        bakery.append(f'<path d="M{x},216 h24 v24 a12,12 0 0 1 -24,0 Z" fill="{ORANGE if i % 2 == 0 else CREAM}" '
                    f'stroke="{INK}" stroke-width="1.5" stroke-linejoin="round"/>')
    bakery.append(f'<rect x="388" y="290" width="54" height="110" fill="{TEAL}" stroke="{INK}" stroke-width="2"/>'
                f'<rect x="396" y="300" width="38" height="42" fill="{TEAL_L}" stroke="{INK}" stroke-width="1.3"/>'
                f'<circle cx="434" cy="354" r="3.2" fill="{OCHRE}" stroke="{INK}" stroke-width="1"/>'
                f'<rect x="456" y="290" width="66" height="60" fill="{TEAL_L}" stroke="{INK}" stroke-width="2"/>'
                # A bread loaf in the window.
                f'<path d="M469,340 q-7,-1 -7,-10 q0,-16 27,-16 q27,0 27,16 q0,9 -7,10Z" fill="{OCHRE}" stroke="{INK}" '
                f'stroke-width="1.5" stroke-linejoin="round"/>'
                f'<path d="M476,320 q5,5 3,11 M487,318 q5,6 3,13 M498,320 q5,5 3,11" fill="none" stroke="{INK}" stroke-width="1.3" stroke-linecap="round"/>'
                f'<rect x="452" y="350" width="74" height="7" fill="{INK}"/>')
    art.append(ghost(''.join(bakery), 3, 2.5, .55))
    art.append(f'<path d="M16,400 H544" stroke="{INK}" stroke-width="2.4" stroke-linecap="round"/>'
               f'<rect x="16" y="400" width="528" height="9" fill="url(#hatch)" opacity=".32"/>')

    # The roster the developer offers to turn into a demo.
    sheet = [f'<rect x="-24" y="-30" width="48" height="60" fill="{CREAM}" stroke="{INK}" stroke-width="1.6"/>',
             f'<rect x="-24" y="-30" width="48" height="11" fill="{ORANGE}"/>',
             f'<path d="M-24,-19 H24 M-24,-7 H24 M-24,5 H24 M-24,17 H24 M-8,-30 V30 M8,-30 V30" stroke="{INK}" stroke-width=".9"/>',
             f'<rect x="8" y="-7" width="16" height="12" fill="{ORANGE_L}"/><rect x="-8" y="5" width="16" height="12" fill="{TEAL_L}"/>']
    art.append(f'<g transform="translate(140,318) rotate(9)">{"".join(sheet)}</g>')
    dev, _ = person(86, 400, 118, VERM, SKINS[0], style=0, arms=[(52, 356), (128, 334)])
    adv, _ = person(214, 400, 128, TEAL2, SKINS[1], style=1)
    mgr, _ = person(336, 400, 112, BLUE, SKINS[3], style=2)
    apron = (f'<path d="M322,344 h28 l3,48 h-34Z" fill="{CREAM}" stroke="{INK}" stroke-width="1.4" stroke-linejoin="round"/>'
             f'<path d="M329,362 h14" stroke="{INK}" stroke-width="1.1"/>')
    art.append(ghost(dev + adv + mgr + apron, 3, 2.5, .5))

    art.append(f'<path d="M92,268 Q150,186 204,254 M224,254 Q284,164 330,262" fill="none" stroke="{ORANGE_T}" '
               f'stroke-width="3.2" stroke-dasharray="1.5 8" stroke-linecap="round"/>'
               + arrow(207, 259, 56, 15, ORANGE_T) + arrow(332, 267, 68, 15, ORANGE_T))
    art.append(star4(40, 150, 7, ORANGE) + star4(516, 130, 6, INK) + star4(300, 60, 8, VERM))

    coupon = (f'<path d="M100,452 H460 V480 a10,10 0 0 0 0,20 V528 H100 V500 a10,10 0 0 0 0,-20 Z" fill="{CREAM}" '
              f'stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>')
    art.append(ghost(coupon, 3, 2.5, .6)
               + f'<path d="M182,458 V522" stroke="{INK}" stroke-width="1.2" stroke-dasharray="2 4" stroke-linecap="round"/>'
               f'<circle cx="142" cy="490" r="24" fill="{ORANGE_L}" stroke="{INK}" stroke-width="1.6"/>')

    text = [
        txt(fx(448, he), 201, 'מאפייה' if he else 'BAKERY', lang, 20 if he else 18, family='serif', weight=650, fill=CREAM,
            extra='' if he else 'letter-spacing="2"'),
        pill(fx(142, he), 200, 'משימה אחת' if he else 'One task', lang, 16 if he else 15, weight=800),
        pill(fx(280, he), 172, 'היכרות אחת' if he else 'One introduction', lang, 16 if he else 15, weight=800,
             fill=ORANGE_T, color=CREAM),
        txt(fx(86, he), 430, 'אתם' if he else 'You', lang, 17 if he else 15, weight=800),
        txt(fx(214, he), 430, 'יועצת' if he else 'Adviser', lang, 17 if he else 15, weight=800),
        txt(fx(336, he), 430, 'מנהל מאפייה' if he else 'Bakery manager', lang, 17 if he else 15, weight=800),
        txt(fx(142, he), 503, '1', 'en', 36, family='serif', weight=650, fill=ORANGE_T),
        txt(fx(320, he), 489, 'פיילוט בתשלום' if he else 'Paid pilot', lang, 27, family='serif', weight=650),
        txt(fx(320, he), 513, 'שבוע אחד · דוגמה מומצאת' if he else 'One week · Fictional example', lang,
            16 if he else 14, weight=700, fill=INK2),
    ]
    return mirror(rough(''.join(art)), he) + ''.join(text)


# ---------------------------------------------------------------- ranking
# Control: the label toggle. Distribution, then Design. The order of two cards flips.

def scene_ranking(lang):
    he = lang == 'he'
    s = -1 if he else 1
    art = [halftone(280, 222, 174, 8.5, '#f0aa9a', 3.5, hx=200, hy=126)]

    podium = (f'<rect x="110" y="300" width="180" height="150" fill="{CREAM}" stroke="{INK}" stroke-width="2.4"/>'
              f'<rect x="290" y="350" width="180" height="100" fill="{CREAM2}" stroke="{INK}" stroke-width="2.4"/>'
              f'<rect x="290" y="350" width="180" height="100" fill="url(#hatch)" opacity=".16"/>'
              f'<rect x="96" y="450" width="388" height="9" fill="{INK}"/>'
              f'<path d="M110,312 H290 M290,362 H470" stroke="{INK}" stroke-width="1.1" opacity=".55"/>')
    art.append(ghost(podium, 3, 2.5, .6))

    shop, _ = person(200, 300, 116, OCHRE, SKINS[3], style=2, arms=[(156, 198), (244, 198)])
    adviser, _ = person(380, 350, 112, TEAL2, SKINS[1], style=1)
    art.append(ghost(shop + adviser, 3, 2.5, .55))

    # The new label, tied on.
    art.append(f'<path d="M388,290 Q420,244 452,255" fill="none" stroke="{INK}" stroke-width="1.6" stroke-linecap="round"/>'
               f'<g transform="translate(436,258) rotate(-12)">'
               + ghost(f'<path d="M0,0 l18,-21 h84 v42 h-84Z" fill="{CREAM}" stroke="{VERM}" stroke-width="2.8" stroke-linejoin="round"/>', 3, 2.5, .6)
               + f'<circle cx="16" cy="0" r="4.2" fill="{CREAM}" stroke="{INK}" stroke-width="1.6"/></g>')
    # The old label, torn off.
    art.append(f'<g transform="translate(40,112) rotate(14)">'
               f'<path d="M16,0 q-12,-12 -6,-26 q4,-9 -6,-16" fill="none" stroke="{INK}" stroke-width="1.4" stroke-linecap="round"/>'
               f'<path d="M0,0 l16,-18 h108 v36 h-108Z" fill="{CREAM2}" stroke="{INK2}" stroke-width="1.8" '
               f'stroke-dasharray="6 4" stroke-linejoin="round"/>'
               f'<circle cx="14" cy="0" r="3.6" fill="{CREAM}" stroke="{INK2}" stroke-width="1.4"/></g>')
    # Swap.
    art.append(f'<path d="M264,224 A26,26 0 0 1 316,224 M316,232 A26,26 0 0 1 264,232" fill="none" stroke="{VERM}" '
               f'stroke-width="4.4" stroke-linecap="round"/>'
               f'<path d="M306,220 L316,236 L326,220Z M254,236 L264,220 L274,236Z" fill="{VERM}"/>')
    # The toggle.
    art.append(ghost(f'<rect x="90" y="474" width="380" height="50" rx="25" fill="{CREAM}" stroke="{INK}" stroke-width="2.4"/>', 3, 2.5, .6)
               + f'<rect x="282" y="479" width="183" height="40" rx="20" fill="{INK}"/>'
               f'<path d="M480,470 l10,-9 M486,484 l13,-2 M470,462 l3,-12" stroke="{VERM}" stroke-width="2.8" stroke-linecap="round"/>')
    art.append(star4(506, 96, 8, VERM) + star4(60, 250, 6, OCHRE) + star4(520, 420, 5, INK))

    tx, ty = fx(493.7, he), 245.7
    ox, oy = fx(107.9, he), 128.9
    text = [
        txt(280, 38, 'כרטיסים מומצאים · הרצה מקומית' if he else 'Fictional cards · local test run', lang,
            16 if he else 15, weight=700, fill=INK2),
        txt(fx(200, he), 388, '1', 'en', 66, family='serif', weight=650, fill=VERM_T),
        txt(fx(200, he), 428, 'מנהל הקהילה' if he else 'Shop group', lang, 18 if he else 16, weight=800),
        txt(fx(380, he), 410, '2', 'en', 46, family='serif', weight=650),
        txt(fx(380, he), 436, 'היועצת' if he else 'Café adviser', lang, 18 if he else 16, weight=800),
        txt(tx, ty + 7, 'עיצוב' if he else 'Design', lang, 22 if he else 20, weight=800, fill=VERM_T,
            extra=f'transform="rotate({-12 * s} {n(tx)} {n(ty)})"'),
        txt(ox, oy + 5.5, 'הפצה' if he else 'Distribution', lang, 18 if he else 16, weight=700, fill=INK2,
            extra=f'transform="rotate({14 * s} {n(ox)} {n(oy)})"'),
        f'<path transform="translate({n(fx(40, he))},112) rotate({14 * s})" d="M{26 * s},0 H{118 * s}" '
        f'stroke="{VERM}" stroke-width="2.6" stroke-linecap="round"/>',
        txt(fx(185, he), 505.5, 'הפצה' if he else 'Distribution', lang, 20 if he else 18, weight=700, fill=INK2),
        txt(fx(373, he), 505.5, 'עיצוב' if he else 'Design', lang, 20 if he else 18, weight=800, fill=CREAM),
    ]
    return mirror(rough(''.join(art)), he) + ''.join(text)


# ----------------------------------------------------------------- remote
# Control: arrows and OK over a row of four toppings. Two tahini in eight presses or five.

def bowl(cx, kind):
    y = 152
    g = [f'<ellipse cx="{cx}" cy="{y + 30}" rx="20" ry="3.4" fill="{INK}" opacity=".2"/>',
         f'<path d="M{cx - 29},{y} h58 a29,26 0 0 1 -58,0Z" fill="{CREAM2}" stroke="{INK}" stroke-width="1.9" stroke-linejoin="round"/>',
         f'<path d="M{cx - 22},{y + 12} q22,12 44,0" fill="none" stroke="{INK}" stroke-width="1" opacity=".5"/>']
    fill = {'salad': '#7d9a3a', 'pickles': '#a9b84e', 'chilli': VERM, 'tahini': '#f4e6c4'}[kind]
    g.append(f'<ellipse cx="{cx}" cy="{y}" rx="29" ry="9.5" fill="{fill}" stroke="{INK}" stroke-width="1.7"/>')
    if kind == 'salad':
        g.append(''.join(f'<circle cx="{cx + dx}" cy="{y + dy}" r="2.6" fill="{c}" stroke="{INK}" stroke-width=".8"/>'
                         for dx, dy, c in ((-14, -1, VERM), (-2, 3, CREAM), (9, -3, VERM), (18, 2, OCHRE_L), (-8, -4, OLIVE_L))))
    elif kind == 'pickles':
        g.append(''.join(f'<ellipse cx="{cx + dx}" cy="{y + dy}" rx="6" ry="3.2" fill="{OLIVE_L}" stroke="{INK}" stroke-width=".9"/>'
                         f'<ellipse cx="{cx + dx}" cy="{y + dy}" rx="2.4" ry="1.2" fill="{OLIVE}"/>'
                         for dx, dy in ((-13, 0), (2, -3), (14, 2))))
    elif kind == 'chilli':
        g.append(f'<path d="M{cx - 16},{y - 1} q8,-5 16,0 M{cx + 2},{y + 3} q8,-4 14,0" fill="none" stroke="{OCHRE_L}" '
                 f'stroke-width="1.8" stroke-linecap="round"/>'
                 f'<path d="M{cx + 6},{y - 12} q8,-12 20,-10 q-4,10 -20,10Z" fill="{VERM}" stroke="{INK}" stroke-width="1.3"/>'
                 f'<path d="M{cx + 26},{y - 22} l5,-5" stroke="{OLIVE}" stroke-width="2.4" stroke-linecap="round"/>')
    else:
        g.append(f'<path d="M{cx - 17},{y} q8,-6 17,0 q8,5 15,-1 M{cx - 8},{y + 4} q8,3 14,0" fill="none" stroke="{OCHRE}" '
                 f'stroke-width="2" stroke-linecap="round"/>'
                 f'<path d="M{cx + 10},{y - 4} L{cx + 34},{y - 28}" stroke="{INK}" stroke-width="3" stroke-linecap="round"/>')
    return ''.join(g)


def scene_remote(lang):
    he = lang == 'he'
    s = -1 if he else 1
    art = []
    tv = (f'<path d="M232,256 l-20,18 h136 l-20,-18Z" fill="{INK}"/>'
          f'<rect x="24" y="26" width="512" height="232" rx="14" fill="{INK}"/>')
    art.append(ghost(tv, 3.5, 3, .7))
    art.append(f'<clipPath id="screen"><rect x="36" y="38" width="488" height="208" rx="6"/></clipPath>'
               f'<rect x="36" y="38" width="488" height="208" rx="6" fill="#f6ecd6"/>'
               f'<g clip-path="url(#screen)">{rc.corner_dots(36, 38, 488, 208, OLIVE_L, 8, 3.2)}</g>')
    xs = [100, 220, 340, 460]
    kinds = ['salad', 'pickles', 'chilli', 'tahini']
    for cx, kind in zip(xs, kinds):
        art.append(f'<rect x="{cx - 46}" y="100" width="92" height="124" rx="10" fill="{CREAM}" stroke="{INK}" stroke-width="1.8"/>'
                   + bowl(cx, kind))
    art.append(ghost(f'<rect x="{460 - 53}" y="93" width="106" height="138" rx="15" fill="none" stroke="{OCHRE}" stroke-width="5.5"/>', 2.5, 2, .7))
    art.append(f'<path d="M100,93 Q160,60 220,91 M220,91 Q280,60 340,91 M340,91 Q400,60 448,84" fill="none" stroke="{INK}" '
               f'stroke-width="2.2" stroke-dasharray="2 6" stroke-linecap="round"/>' + arrow(452, 88, 34, 13, INK))
    art.append(f'<circle cx="100" cy="92" r="5" fill="{INK}"/>')

    # The remote.
    pad = '#3a332b'
    remote = [f'<rect x="-135" y="-56" width="270" height="112" rx="32" fill="{INK}"/>',
              f'<path d="M-104,-46 H96" stroke="{CREAM}" stroke-width="1.4" stroke-linecap="round" opacity=".28"/>',
              f'<circle cx="-70" cy="0" r="44" fill="{pad}" stroke="{CREAM}" stroke-width="1.5"/>',
              f'<path d="M-105,0 l12,-8 v16Z M-70,-35 l-8,12 h16Z M-70,35 l-8,-12 h16Z" fill="{CREAM}"/>',
              f'<path d="M-35,0 l-12,-8 v16Z" fill="{OCHRE}"/>',
              f'<circle cx="-70" cy="0" r="17" fill="{OCHRE}" stroke="{INK}" stroke-width="1.6"/>',
              f'<circle cx="106" cy="-30" r="9" fill="{VERM}" stroke="{CREAM}" stroke-width="1.2"/>',
              f'<path d="M106,-35 v5" stroke="{CREAM}" stroke-width="1.8" stroke-linecap="round"/>',
              f'<rect x="-6" y="-38" width="38" height="12" rx="6" fill="{CREAM2}"/>']
    for bx in (2, 30, 58, 86):
        for by in (0, 26):
            remote.append(f'<circle cx="{bx}" cy="{by}" r="7.5" fill="{pad}" stroke="{CREAM}" stroke-width="1"/>')
    art.append(f'<g transform="translate(178,412) rotate(-10)">'
               f'<rect x="-127" y="-44" width="270" height="112" rx="32" fill="{INK}" opacity=".18"/>'
               + ghost(''.join(remote), 3.5, 3, .7) + '</g>')
    art.append(f'<path d="M58,330 q-12,-16 -6,-34 M40,340 q-20,-24 -10,-52" fill="none" stroke="{OLIVE}" stroke-width="2.8" '
               f'stroke-linecap="round"/>')

    # Eight presses or five.
    art.append(f'<circle cx="372" cy="326" r="28" fill="{CREAM}" stroke="{INK}" stroke-width="2.2"/>'
               f'<path d="M372,362 V402" stroke="{INK}" stroke-width="2.4" stroke-dasharray="2 6" stroke-linecap="round"/>'
               + arrow(372, 410, 90, 13, INK)
               + ghost(f'<circle cx="372" cy="450" r="35" fill="{OCHRE}" stroke="{INK}" stroke-width="2.4"/>', 3, 2.5, .7)
               + star4(420, 412, 6, VERM) + star4(330, 500, 5, OLIVE))

    okx, oky = fx(178 - 68.9, he), 412 + 12.2
    names = ['סלט', 'חמוצים', 'חריף', 'טחינה'] if he else ['Salad', 'Pickles', 'Chilli', 'Tahini']
    side = 'right' if he else 'left'
    lx = fx(414, he)
    text = [txt(fx(cx, he), 212, name, lang, 17 if he else 15, weight=800) for cx, name in zip(xs, names)]
    text += [
        pill(fx(96, he), 58, 'טחינה ×2' if he else 'Tahini ×2', lang, 16 if he else 15, weight=800, fill=INK, color=CREAM),
        txt(okx, oky + 5, 'OK', 'en', 14, weight=800,
            extra=f'transform="rotate({-10 * s} {n(okx)} {n(oky)})"'),
        txt(fx(372, he), 338, '8', 'en', 34, family='serif', weight=650),
        txt(lx, 324, 'לחיצות' if he else 'presses', lang, 19 if he else 17, weight=800, side=side),
        txt(lx, 344, 'הסמן חוזר להתחלה' if he else 'cursor jumps back', lang, 15 if he else 14, weight=600, fill=INK2, side=side),
        txt(fx(372, he), 465, '5', 'en', 44, family='serif', weight=650),
        txt(lx + (10 if not he else -10), 448, 'לחיצות' if he else 'presses', lang, 19 if he else 17, weight=800, side=side),
        txt(lx + (10 if not he else -10), 468, 'הסמן נשאר במקום' if he else 'cursor stays put', lang, 15 if he else 14,
            weight=600, fill=INK2, side=side),
    ]
    return mirror(rough(''.join(art)), he) + ''.join(text)


# ------------------------------------------------------------------ sound
# Control: clip A and clip B. The same whoosh, then a thump or a bounce. Time runs left to right in both languages.

T0, TS = 50, 287            # x = T0 + seconds * TS, so 0.8 s sits at x = 279.6
BOUNCES = [(280, 356, 70), (356, 416, 44), (416, 462, 26), (462, 496, 14), (496, 520, 6)]


def wave(wy, kind):
    shared, tail = random.Random(8), random.Random(31)
    pulses = [(0.8, 26)] + [((x1 - T0) / TS, amp) for (_, x1, _), amp in zip(BOUNCES, (19, 13, 9, 6, 4))]
    out = []
    x = T0
    while x <= 530:
        t = (x - T0) / TS
        if t < .24:
            a, col = .9, BLUE
        elif t < .795:
            a, col = 3 + 18 * math.sin(math.pi * (t - .24) / .56) * (.62 + .38 * shared.random()), BLUE
        else:
            j = .7 + .3 * tail.random()
            if kind == 'a':
                a = 1.6 + 30 * math.exp(-(t - .8) / .17) * j
            else:
                a = 1.4 + sum(amp * math.exp(-(t - tp) / .05) for tp, amp in pulses if t >= tp - .004) * j
            col = VERM
        a = min(a, 31)
        out.append(f'<rect x="{n(x - 1.9)}" y="{n(wy - a)}" width="3.8" height="{n(2 * a)}" rx="1.9" fill="{col}"/>')
        x += 6
    return ''.join(out)


def lane(y0, kind):
    floor = y0 + 130
    g = []
    # The shared flight. Starts at 0.24 s, a little to the left.
    x0 = T0 + .24 * TS
    p0, pc, p1 = (x0, y0 + 30), (212, y0 + 18), (266, floor - 30)
    trail = []
    for i in range(15):
        t = i / 14
        x = (1 - t) ** 2 * p0[0] + 2 * t * (1 - t) * pc[0] + t * t * p1[0]
        y = (1 - t) ** 2 * p0[1] + 2 * t * (1 - t) * pc[1] + t * t * p1[1]
        trail.append(f'<circle cx="{n(x)}" cy="{n(y)}" r="{.8 + 3.6 * t:.2f}"/>')
    g.append(f'<g fill="{BLUE}">{"".join(trail)}</g>')
    for dy in (-12, 12):
        g.append(f'<path d="M{n(p0[0] + 8)},{n(p0[1] + dy)} Q{pc[0]},{n(pc[1] + dy)} {n(p1[0] - 14)},{n(p1[1] + dy * .7 - 6)}" '
                 f'fill="none" stroke="{BLUE}" stroke-width="1.8" stroke-dasharray="14 9" stroke-linecap="round" opacity=".75"/>')
    g.append(f'<path d="M24,{floor} H536" stroke="{INK}" stroke-width="2.6" stroke-linecap="round"/>'
             f'<rect x="24" y="{floor}" width="512" height="8" fill="url(#hatch)" opacity=".35"/>')
    if kind == 'a':
        weight = (f'<path d="M267,{floor - 42} q13,-26 26,0" fill="none" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>'
                  f'<path d="M252,{floor} L261,{floor - 44} H299 L308,{floor} Z" fill="{INK}" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>'
                  f'<path d="M268,{floor - 34} l-5,24" stroke="{CREAM}" stroke-width="2.4" stroke-linecap="round" opacity=".6"/>')
        g.append(f'<path d="M250,{floor + 1} l-20,11 M310,{floor + 1} l22,10 M280,{floor + 2} l-5,13 M232,{floor + 12} l-8,-2" '
                 f'stroke="{INK}" stroke-width="2" stroke-linecap="round"/>')
        for cx, r in ((232, 11), (216, 7.5), (328, 11), (345, 7.5)):
            g.append(f'<circle cx="{cx}" cy="{n(floor - r + 1)}" r="{r}" fill="{CREAM}" stroke="{INK}" stroke-width="1.6"/>')
        g.append(f'<path d="M226,{floor - 26} l-20,-9 M334,{floor - 26} l20,-9 M214,{floor - 46} l-12,-12 M346,{floor - 46} l12,-12" '
                 f'stroke="{VERM}" stroke-width="3" stroke-linecap="round"/>')
        g.append(ghost(weight, 3, 2.5, .7))
    else:
        base = floor - 17
        arcs = ' '.join(f'M{a},{base} Q{n((a + b) / 2)},{n(base - 2 * h)} {b},{base}' for a, b, h in BOUNCES)
        g.append(f'<path d="{arcs}" fill="none" stroke="{INK}" stroke-width="2" stroke-dasharray="2 6" stroke-linecap="round"/>')
        for (a, b, h), r in zip(BOUNCES[1:3], (17, 17)):
            g.append(f'<circle cx="{n((a + b) / 2)}" cy="{n(base - h)}" r="{r}" fill="{CREAM}" fill-opacity=".5" '
                     f'stroke="{VERM}" stroke-width="1.5" stroke-dasharray="3 4"/>')
        a, b, h = BOUNCES[0]
        ball = (f'<circle cx="{(a + b) // 2}" cy="{base - h}" r="17" fill="{VERM}" stroke="{INK}" stroke-width="2.2"/>'
                f'<path d="M{(a + b) // 2 - 10},{base - h - 4} a11,11 0 0 1 8,-8" fill="none" stroke="{CREAM}" stroke-width="2.4" stroke-linecap="round"/>')
        g.append(ghost(ball, 3, 2.5, .7))
        g.append(f'<path d="M264,{floor - 5} h32 M270,{floor - 11} h20" stroke="{VERM}" stroke-width="2.6" stroke-linecap="round"/>')
    g.append(wave(y0 + 178, kind))
    g.append(ghost(f'<circle cx="46" cy="{y0 + 30}" r="20" fill="{BLUE}" stroke="{INK}" stroke-width="2"/>', 2.5, 2, .7))
    return ''.join(g)


def scene_sound(lang):
    he = lang == 'he'
    art = [halftone(330, 250, 184, 9, '#cfcbee', 3.2, hx=250, hy=150),
           f'<path d="M280,26 V524" stroke="{INK}" stroke-width="1.5" stroke-dasharray="3 6" stroke-linecap="round"/>',
           lane(30, 'a'), lane(290, 'b'),
           star4(520, 40, 7, VERM) + star4(26, 270, 5, BLUE)]
    text = [
        txt(46, 38, 'A', 'en', 24, family='serif', weight=650, fill=CREAM),
        txt(46, 298, 'B', 'en', 24, family='serif', weight=650, fill=CREAM),
        pill(468, 62, 'חבטה כבדה' if he else 'Heavy thump', lang, 17 if he else 15, weight=800),
        pill(458, 314, 'קפיצה קפיצית' if he else 'Springy bounce', lang, 17 if he else 15, weight=800),
        pill(280, 264, 'זהה עד 0.8 שניות' if he else 'Identical up to 0.8 s', lang, 17 if he else 15, weight=800,
             fill=INK, color=CREAM),
    ]
    return rough(''.join(art)) + ''.join(text)


# ---------------------------------------------------------------- handoff
# Control: three rows. Drafts and notes stayed, one approved answer crossed, the file edit was denied.

def sheet(cx, cy, ang, seed):
    rnd = random.Random(seed)
    g = [f'<rect x="-70" y="-54" width="150" height="120" fill="{INK}" opacity=".16"/>',
         f'<rect x="-75" y="-60" width="150" height="120" fill="{CREAM}" stroke="{INK}" stroke-width="2"/>',
         f'<path d="M45,-66 v32 l-11,-8 l-11,8 v-32Z" fill="{VERM}" stroke="{INK}" stroke-width="1.3" stroke-linejoin="round"/>']
    for k, w in enumerate((104, 122, 86, 112)):
        g.append(f'<path d="{scribble(-62, -14 + k * 20, w, rnd)}" fill="none" stroke="{INK2}" stroke-width="1.6" '
                 f'stroke-linecap="round" stroke-linejoin="round"/>')
    return f'<g transform="translate({cx},{cy}) rotate({ang})">{"".join(g)}</g>'


def scene_handoff(lang):
    he = lang == 'he'
    rnd = random.Random(2061)
    art = [halftone(418, 262, 150, 8.5, FOREST_L, 3.5, hx=350, hy=170)]

    art.append(sheet(128, 142, -6, 5) + sheet(134, 334, 5, 9))
    art.append(f'<path d="M212,138 H236 M216,336 H236" stroke="{INK}" stroke-width="2.2" stroke-dasharray="2 6" stroke-linecap="round"/>'
               f'<path d="M240,131 l13,14 M253,131 l-13,14 M240,329 l13,14 M253,329 l-13,14" stroke="{VERM}" stroke-width="3.4" stroke-linecap="round"/>')
    art.append(f'<path d="M122,486 v-9 a10,10 0 0 1 20,0 v9" fill="none" stroke="{INK}" stroke-width="4.4"/>'
               f'<rect x="114" y="486" width="36" height="28" rx="5" fill="{INK}"/>'
               f'<circle cx="132" cy="498" r="3.6" fill="{OCHRE_L}"/><path d="M132,499 v7" stroke="{OCHRE_L}" stroke-width="2.4" stroke-linecap="round"/>')

    # The wall and its one slot.
    bricks = []
    for r, y in enumerate(range(24, 526, 22)):
        bricks.append(f'M262,{y} H298')
        bricks.append(f'M{280 if r % 2 else 271},{y} V{min(y + 22, 526)}')
        if not r % 2:
            bricks.append(f'M289,{y} V{min(y + 22, 526)}')
    wall = (f'<rect x="262" y="24" width="36" height="502" fill="#dba878" stroke="{INK}" stroke-width="2.4"/>'
            f'<path d="{" ".join(bricks)}" stroke="{INK}" stroke-width="1.1" opacity=".75"/>')
    art.append(ghost(wall, 3, 2.5, .6) + f'<rect x="258" y="182" width="44" height="74" rx="4" fill="{INK}"/>')
    env = (f'<rect x="268" y="188" width="122" height="62" fill="{CREAM}" stroke="{INK}" stroke-width="2.2" stroke-linejoin="round"/>'
           f'<path d="M268,188 L329,228 L390,188" fill="none" stroke="{INK}" stroke-width="1.8" stroke-linejoin="round"/>'
           f'<circle cx="329" cy="228" r="13" fill="{FOREST}" stroke="{INK}" stroke-width="1.6"/>'
           + check(327, 229, 5, CREAM, 2.6))
    art.append(f'<clipPath id="slot"><rect x="290" y="0" width="270" height="550"/></clipPath>'
               f'<g clip-path="url(#slot)">{ghost(env, 3, 2.5, .65)}</g>'
               f'<path d="M290,184 V254" stroke="{INK}" stroke-width="2.4"/>')
    art.append(f'<path d="M398,222 Q470,226 484,272" fill="none" stroke="{FOREST}" stroke-width="3" stroke-dasharray="1.5 8" stroke-linecap="round"/>'
               + arrow(486, 282, 78, 15, FOREST))

    # The fresh third copy.
    board = [f'<rect x="362" y="292" width="148" height="180" rx="8" fill="#c9975a" stroke="{INK}" stroke-width="2.2"/>',
             f'<rect x="372" y="306" width="128" height="156" fill="{CREAM}" stroke="{INK}" stroke-width="1.4"/>',
             f'<rect x="412" y="282" width="48" height="20" rx="6" fill="{INK}"/>',
             f'<circle cx="436" cy="290" r="3.4" fill="{CREAM2}"/>']
    for k, w in enumerate((104, 92, 108, 70)):
        board.append(f'<path d="{scribble(384, 356 + k * 20, w, rnd)}" fill="none" stroke="{INK2}" stroke-width="1.5" '
                     f'stroke-linecap="round" stroke-linejoin="round"/>')
    board.append(f'<circle cx="474" cy="436" r="21" fill="{FOREST}" stroke="{INK}" stroke-width="1.8"/>' + check(471, 437, 8, CREAM, 3.6))
    art.append(ghost(''.join(board), 3, 2.5, .55))

    # The denied file edit.
    art.append(f'<path d="M408,46 h44 l18,18 v62 h-62Z" fill="{CREAM}" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>'
               f'<path d="M452,46 v18 h18" fill="none" stroke="{INK}" stroke-width="1.6"/>'
               f'<path d="M418,78 h34 M418,92 h42 M418,106 h28" stroke="{INK2}" stroke-width="1.6" stroke-linecap="round"/>'
               f'<g transform="translate(462,96) rotate(38)"><rect x="-6" y="-42" width="12" height="60" fill="{OCHRE}" stroke="{INK}" stroke-width="1.5"/>'
               f'<rect x="-6" y="-50" width="12" height="9" fill="{VERM}" stroke="{INK}" stroke-width="1.5"/>'
               f'<path d="M-6,18 L0,33 L6,18Z" fill="{CREAM2}" stroke="{INK}" stroke-width="1.5" stroke-linejoin="round"/></g>'
               + ghost(f'<circle cx="440" cy="86" r="48" fill="none" stroke="{VERM}" stroke-width="6.5"/>'
                       f'<path d="M406,120 L474,52" stroke="{VERM}" stroke-width="6.5" stroke-linecap="round"/>', 2.5, 2, .6))
    art.append(star4(36, 44, 7, FOREST) + star4(524, 250, 6, OCHRE) + star4(214, 470, 5, VERM))

    text = [
        pill(fx(104, he), 76, 'טיוטה' if he else 'Draft', lang, 17 if he else 15, weight=800),
        pill(fx(112, he), 270, 'הערות עריכה' if he else 'Review notes', lang, 17 if he else 15, weight=800),
        pill(fx(132, he), 440, 'נשארו פרטיות' if he else 'Stayed private', lang, 18 if he else 16, weight=800,
             fill=INK, color=CREAM),
        txt(fx(440, he), 158, 'בלי עריכת קבצים' if he else 'No file edits', lang, 17 if he else 15, weight=800, fill=VERM_T,
            extra=halo(rc.PAPER, 5)),
        txt(fx(436, he), 331, 'תשובה מאושרת' if he else 'Approved answer', lang, 16 if he else 14, weight=800, fill=FOREST),
        txt(fx(436, he), 500, '2,061 תווים' if he else '2,061 characters', lang, 22 if he else 20, family='serif', weight=650),
        txt(fx(436, he), 522, 'עברו פעם אחת' if he else 'crossed once', lang, 16 if he else 14, weight=700, fill=INK2),
    ]
    return mirror(rough(''.join(art)), he) + ''.join(text)


# ---------------------------------------------------------------- pricing
# Control: the calculator. 60 minutes a week down to 20, four weeks, 40 of setup, 75 an hour, a fee of 90.

def scene_pricing(lang):
    he = lang == 'he'
    cx, cy, R = 186, 236, 150

    def pt(deg, r):
        a = math.radians(deg)
        return cx + r * math.cos(a), cy + r * math.sin(a)

    art = []
    art.append(f'<circle cx="{cx + 9}" cy="{cy + 11}" r="{R}" fill="{INK}" opacity=".18"/>')
    art.append(ghost(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="{CREAM}" stroke="{INK}" stroke-width="5"/>', 3.5, 3, .7))
    r = R - 22
    (ax, ay), (bx, by) = pt(-90, r), pt(30, r)
    art.append(f'<path d="M{cx},{cy} L{n(ax)},{n(ay)} A{r},{r} 0 0 1 {n(bx)},{n(by)} Z" fill="{INK}" fill-opacity=".1" '
               f'stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/>'
               f'<path d="M{cx},{cy} L{n(ax)},{n(ay)} A{r},{r} 0 0 1 {n(bx)},{n(by)} Z" fill="url(#hatch)" opacity=".6"/>')
    # Forty minutes, lifted out like a slice.
    (wx, wy_), (vx, vy) = pt(30, r), pt(270, r)
    wedge = (f'<path d="M{cx},{cy} L{n(wx)},{n(wy_)} A{r},{r} 0 1 1 {n(vx)},{n(vy)} Z" fill="{OCHRE_L}" stroke="{INK}" '
             f'stroke-width="2.2" stroke-linejoin="round"/>')
    art.append('<g transform="translate(-8,5)">' + ghost(wedge, 3, 2.5, .7)
               + sector_dots(cx, cy, r, 30, 270, 9, OCHRE, 3.5) + '</g>')
    ticks, major = [], []
    for m in range(60):
        (x1, y1), (x2, y2) = pt(-90 + 6 * m, R - (19 if m % 5 == 0 else 13)), pt(-90 + 6 * m, R - 7)
        (major if m % 5 == 0 else ticks).append(f'M{n(x1)},{n(y1)} L{n(x2)},{n(y2)}')
    art.append(f'<path d="{" ".join(ticks)}" stroke="{INK}" stroke-width="1.2" stroke-linecap="round"/>'
               f'<path d="{" ".join(major)}" stroke="{INK}" stroke-width="3.2" stroke-linecap="round"/>')
    (hx, hy), (gx, gy) = pt(30, 112), pt(-90, 112)
    art.append(f'<path d="M{cx},{cy} L{n(gx)},{n(gy)}" stroke="{INK}" stroke-width="3" stroke-dasharray="3 7" stroke-linecap="round"/>'
               f'<path d="M{cx},{cy} L{n(hx)},{n(hy)}" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>'
               f'<circle cx="{cx}" cy="{cy}" r="9" fill="{VERM}" stroke="{INK}" stroke-width="2"/>')
    art.append(f'<rect x="{cx - 16}" y="{cy - R - 22}" width="32" height="20" rx="5" fill="{INK}"/>'
               f'<path d="M{cx - 96},{cy - R + 22} l-18,-18 M{cx + 96},{cy - R + 22} l18,-18" stroke="{INK}" stroke-width="7" stroke-linecap="round"/>')
    # Midnight.
    mx, my = 186, 428
    art.append(f'<path d="M{mx + 4},{my - 13} A13,13 0 1 0 {mx + 13},{my + 6} A10,10 0 0 1 {mx + 4},{my - 13}Z" fill="{OCHRE}" '
               f'stroke="{INK}" stroke-width="1.6" stroke-linejoin="round"/>'
               + star4(mx - 30, my - 6, 6, INK) + star4(mx + 36, my + 2, 5, BRASS) + star4(mx - 54, my + 8, 4, VERM))
    art.append(star4(40, 60, 8, OCHRE) + star4(330, 520, 6, VERM))

    # The receipt.
    RW, RH = 186, 440
    rnd = random.Random(60)
    zig = ['M0,7']
    for i, x in enumerate(range(0, RW + 1, 12)):
        zig.append(f'L{min(x, RW)},{0 if i % 2 else 7}')
    zig.append(f'L{RW},7')
    torn = []
    x = RW
    while x > 0:
        x -= rnd.uniform(9, 15)
        torn.append(f'L{n(max(0, x))},{n(RH + rnd.uniform(-5, 4))}')
    shape = ' '.join(zig) + f' L{RW},{RH} ' + ' '.join(torn) + ' Z'
    slip = [f'<path d="{shape}" transform="translate(8,10)" fill="{INK}" opacity=".18"/>',
            ghost(f'<path d="{shape}" fill="{CREAM}" stroke="{INK}" stroke-width="2" stroke-linejoin="round"/>', 3, 2.5, .6),
            f'<path d="M16,64 H{RW - 16}" stroke="{INK}" stroke-width="1.6"/>']
    rows_y = [92, 150, 208, 266]
    for y in rows_y:
        slip.append(f'<path d="M16,{y + 38} H{RW - 16}" stroke="{INK}" stroke-width="1.1" stroke-dasharray="1.5 4" stroke-linecap="round"/>')
    slip.append(f'<path d="M16,322 H{RW - 16} M16,327 H{RW - 16}" stroke="{INK}" stroke-width="1.4"/>')
    lead, trail_ = ('right', 'left') if he else ('left', 'right')
    lxp, vxp = (RW - 16, 16) if he else (16, RW - 16)
    rows = ([('4 שבועות × 40 דק׳', '160 דק׳'), ('הקמה', 'פחות 40 דק׳'), ('שעתיים × 75', '150'), ('מחיר', 'פחות 90')]
            if he else
            [('4 weeks × 40 min', '160 min'), ('Setup', '− 40 min'), ('2 hours × 75', '150'), ('Fee', '− 90')])
    t = [txt(RW / 2, 46, 'פיילוט · 4 שבועות' if he else 'FOUR-WEEK PILOT', lang, 17 if he else 14, weight=800,
             extra='' if he else 'letter-spacing="1.4"')]
    for y, (label, value) in zip(rows_y, rows):
        t.append(txt(lxp, y, label, lang, 15 if he else 13.5, weight=700, fill=INK2, side=lead))
        t.append(txt(vxp, y + 27, value, lang, 23, family='serif', weight=600, side=trail_))
    t.append(txt(RW / 2, 352, 'נשאר' if he else 'Left over', lang, 18 if he else 16, weight=800))
    t.append(txt(RW / 2, 408, '60', 'en', 62, family='serif', weight=650, fill=BRASS))
    t.append(txt(RW / 2, 428, 'מספרים מומצאים' if he else 'Made-up numbers', lang, 15 if he else 13, weight=700, fill=INK2))
    receipt = '<g transform="translate(358,48) rotate(3)">' + rough(''.join(slip)) + ''.join(t) + '</g>'

    text = [
        txt(120, 270, '40', 'en', 78, family='serif', weight=650, extra=halo(OCHRE_L, 9)),
        txt(126, 296, 'דקות בחזרה' if he else 'minutes back', lang, 19 if he else 17, weight=800, extra=halo(OCHRE_L, 7)),
        txt(250, 196, '20', 'en', 34, family='serif', weight=650, extra=halo(CREAM, 7)),
        pill(186, 466, 'עדיין סוגר בחצות' if he else 'Still closes at midnight', lang, 17 if he else 15, weight=800),
    ]
    return rough(''.join(art)) + receipt + ''.join(text)


SCENES = {
    'solo': scene_solo, 'counting': scene_counting, 'partner': scene_partner, 'ranking': scene_ranking,
    'remote': scene_remote, 'sound': scene_sound, 'handoff': scene_handoff, 'pricing': scene_pricing,
}


# ------------------------------------------------------------------ page

EXTRA_CSS = """
.kicker b{font-weight:700}
[lang=he] .kicker b{font-family:Assistant,"DM Sans",sans-serif;font-size:18px;font-weight:800;letter-spacing:.04em}
.kicker svg{width:16px;height:16px;flex:none}
"""


def page_html(code, lang, fonts):
    cfg = PRINTS[code]
    he = lang == 'he'
    t = cfg[lang]
    art = SCENES[code](lang)
    kind = KINDS[cfg['kind']][he]
    mark = f'<svg viewBox="-10 -10 20 20" aria-hidden="true">{star4(0, 0, 9, cfg["acc"])}</svg>'
    return (
        f'<!doctype html><html lang="{lang}" dir="{"rtl" if he else "ltr"}"><head><meta charset="utf-8">'
        f'<style>{fonts}{rc.CSS}{EXTRA_CSS}</style></head>'
        f'<body style="--acc:{cfg["acc"]};--accl:{cfg["accl"]}">'
        '<div class="frame"></div>'
        f'<svg class="art" viewBox="0 0 {AW} 550" aria-hidden="true">{rc.defs(cfg["ghost"])}{art}</svg>'
        '<div class="col">'
        f'<div class="kicker"><b>{BLOG[lang]}</b><i></i><span>{kind}</span>{mark}</div>'
        f'<div class="main"><h1 class="title" data-max="{100 if he else 96}" data-h="318">{t["title"]}</h1>'
        f'<p class="teaser">{escape(t["teaser"])}</p></div>'
        f'<div class="foot">{rc.PAIR_ICON}<span class="word" dir="ltr">BizCupid</span>'
        '<span class="url" dir="ltr">bizcupid.com</span></div>'
        '</div>'
        f'{rc.overlay(cfg, he)}'
        '</body></html>'
    )


def main():
    ap = argparse.ArgumentParser(description='Render BizCupid blog prints.')
    ap.add_argument('--only', default='', help='comma separated metrics, for example ranking,remote')
    ap.add_argument('--out', default=str(OUT_DIR), help='output folder')
    args = ap.parse_args()
    codes = [c for c in args.only.split(',') if c] or list(PRINTS)
    bad = [c for c in codes if c not in PRINTS]
    if bad:
        sys.exit(f'Unknown metric {", ".join(bad)}')

    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit('Python Playwright is required. Install it with pip install playwright and playwright install chromium')
    try:
        from PIL import Image
    except ImportError:
        sys.exit('Pillow is required for the WebP files. Install it with pip install pillow')

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    fonts = rc.font_faces()
    clip = {'x': 0, 'y': 0, 'width': W, 'height': H}

    def report(target, note):
        name = target.relative_to(ROOT) if target.is_relative_to(ROOT) else target
        print(f'{name}  {note}  {target.stat().st_size // 1024} KB')

    with sync_playwright() as p:
        browser = p.chromium.launch()
        ctx = browser.new_context(viewport={'width': W, 'height': H}, device_scale_factor=1,
                                  java_script_enabled=True, offline=True)
        page = ctx.new_page()
        for code in codes:
            for lang in ('en', 'he'):
                page.set_content(page_html(code, lang, fonts), wait_until='load')
                ok = page.evaluate(rc.LOAD_FONTS_JS)
                if not all(ok):
                    sys.exit(f'Fonts failed to load for {code}-{lang}: {ok}')
                size = page.evaluate(rc.FIT_JS)
                page.wait_for_timeout(60)

                target = out / f'{code}-{lang}.png'
                page.screenshot(path=str(target), clip=clip, type='png', animations='disabled')
                img = Image.open(target).convert('RGB')
                if img.size != (W, H):
                    sys.exit(f'{target.name} is {img.size[0]}x{img.size[1]}, expected {W}x{H}')
                report(target, f'title {size}px')

                webp = out / f'{code}-{lang}.webp'
                img.save(webp, 'WEBP', quality=82, method=6)
                report(webp, f'webp {W}x{H}')
        ctx.close()
        browser.close()


if __name__ == '__main__':
    main()
