#!/usr/bin/env python3
"""Generates the animated SVG assets for the profile README (SMIL animation, no scripts)."""
import os, random
from xml.sax.saxutils import escape

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
os.makedirs(OUT, exist_ok=True)

NAVY = "#0A0E14"; OCEAN = "#006994"; TEAL = "#0088A9"; SLATE = "#2F4F6F"
CYAN = "#7EC8E3"; WHITE = "#E8F4F8"; DEEP = "#0A2E4F"; FOX = "#F29A4A"
SERIF = "Georgia, 'Times New Roman', serif"
MONO = "'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace"


# ---------------------------------------------------------------- helpers
def svg(w, h, title, desc, body, defs=""):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-labelledby="t d">\n<title id="t">{escape(title)}</title>'
            f'<desc id="d">{escape(desc)}</desc>\n<defs>{defs}</defs>\n{body}\n</svg>\n')


def save(name, s):
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(s)


def anim(attr, values, dur, begin=0, keytimes=None, calc=None, splines=None, once=False):
    v = ";".join(str(x) for x in values)
    s = f'<animate attributeName="{attr}" values="{v}" dur="{dur}s" begin="{begin}s"'
    s += ' fill="freeze"' if once else ' repeatCount="indefinite"'
    if keytimes:
        s += ' keyTimes="' + ";".join(f"{k:.4f}" for k in keytimes) + '"'
    if calc:
        s += f' calcMode="{calc}"'
    if splines:
        s += f' keySplines="{splines}"'
    return s + "/>"


def tr(kind, values, dur, begin=0, keytimes=None, splines=None, additive=False):
    v = ";".join(values)
    s = f'<animateTransform attributeName="transform" type="{kind}" values="{v}" dur="{dur}s" begin="{begin}s" repeatCount="indefinite"'
    if keytimes:
        s += ' keyTimes="' + ";".join(f"{k:.4f}" for k in keytimes) + '"'
    if splines:
        s += f' calcMode="spline" keySplines="{splines}"'
    if additive:
        s += ' additive="sum"'
    return s + "/>"


EASE = ".45 0 .55 1;.45 0 .55 1"


def bob(inner, dy=8, dur=5, begin=0):
    return f'<g>{inner}{tr("translate", ["0 0", f"0 -{dy}", "0 0"], dur, begin, [0, .5, 1], EASE)}</g>'


def twinkle_stars(rng, n, w, y0, y1, big=0):
    out = []
    for _ in range(n):
        x, y = rng.uniform(8, w - 8), rng.uniform(y0, y1)
        r = rng.choice([0.8, 1.0, 1.4, 1.9])
        c = rng.choice([WHITE, CYAN, WHITE, TEAL])
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{c}" opacity=".3">'
                   f'{anim("opacity", [0.15, 0.95, 0.15], round(rng.uniform(2.2, 5), 2), round(-rng.uniform(0, 5), 2))}</circle>')
    for _ in range(big):
        x, y = rng.uniform(30, w - 30), rng.uniform(y0, y1)
        s = rng.uniform(0.6, 1.1)
        out.append(f'<g transform="translate({x:.1f} {y:.1f}) scale({s:.2f})"><path d="M0,-7 L1.6,-1.6 L7,0 L1.6,1.6 L0,7 L-1.6,1.6 L-7,0 L-1.6,-1.6Z" fill="{WHITE}" opacity=".2">'
                   f'{anim("opacity", [0.1, 0.9, 0.1], round(rng.uniform(3, 6), 2), round(-rng.uniform(0, 6), 2))}</path></g>')
    return "".join(out)


def wave(y, amp, period, width, h, fill, opacity, dur, reverse=False):
    half = period / 2
    d = f"M0,{y} Q{period/4:g},{y-amp} {half:g},{y}"
    x = half
    for _ in range(int(width / half) - 1):
        x += half
        d += f" T{x:g},{y}"
    d += f" L{x:g},{h} L0,{h} Z"
    vals = [f"-{period} 0", "0 0"] if reverse else ["0 0", f"-{period} 0"]
    return f'<path d="{d}" fill="{fill}" opacity="{opacity}">{tr("translate", vals, dur)}</path>'


# --------------------------------------------------------- timed text engine
def events_to_anim(attr, events, T):
    """events: sorted [(t, value)] with first t == 0; discrete steps over cycle T."""
    vals = [e[1] for e in events]
    kts = [e[0] / T for e in events]
    return anim(attr, vals, T, 0, kts, "discrete")


def timed_text(idx, x, y, text, s, e, T, size, cw, fill, typed=True, dt=0.05, h=None,
               cursor_fill=TEAL, weight="normal", cursor=True):
    """Text revealed (typed or instant) at time s, erased at time e, within cycle T."""
    L = len(text)
    full = round(L * cw, 2)
    h = h or size * 1.5
    ev = [(0, 0)]
    if typed:
        for k in range(1, L + 1):
            ev.append((round(s + k * dt, 3), round(k * cw, 2)))
        end_type = s + L * dt
    else:
        ev.append((round(s, 3), full))
        end_type = s
    ev.append((round(e, 3), 0))
    cl = (f'<clipPath id="c{idx}"><rect x="{x}" y="{y - size}" height="{h:.1f}" width="0">'
          f'{events_to_anim("width", ev, T)}</rect></clipPath>')
    t = (f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="{size}" font-weight="{weight}" fill="{fill}" '
         f'textLength="{full}" lengthAdjust="spacing" clip-path="url(#c{idx})" xml:space="preserve">{escape(text)}</text>')
    cur = ""
    if typed and cursor:
        cx_ev = [(0, x)] + [(a, round(x + b, 2)) for a, b in ev[1:]]
        vis = [(0, 0), (round(s, 3), 1), (round(end_type + 0.7, 3), 0)]
        cur = (f'<g opacity="0">{events_to_anim("opacity", vis, T)}'
               f'<rect x="0" y="{y - size * 0.95:.1f}" width="{cw * 0.6:.1f}" height="{size * 1.15:.1f}" fill="{cursor_fill}">'
               f'{events_to_anim("x", cx_ev, T)}'
               f'{anim("opacity", [1, 1, 0, 0], 0.9, 0, [0, .5, .5, 1], "discrete")}</rect></g>')
    return cl, t + cur


# ------------------------------------------------------------------- HERO
def hero():
    W, H = 1000, 300
    rng = random.Random(7)
    defs = (f'<linearGradient id="bg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{DEEP}"/><stop offset="1" stop-color="{NAVY}"/></linearGradient>'
            f'<radialGradient id="glow" cx=".5" cy=".42" r=".55"><stop offset="0" stop-color="{TEAL}" stop-opacity=".38"/><stop offset="1" stop-color="{TEAL}" stop-opacity="0"/></radialGradient>'
            f'<linearGradient id="tg" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{WHITE}"/><stop offset=".5" stop-color="{CYAN}"/><stop offset="1" stop-color="{WHITE}"/></linearGradient>'
            f'<linearGradient id="sg" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{WHITE}"/><stop offset="1" stop-color="{WHITE}" stop-opacity="0"/></linearGradient>'
            f'<radialGradient id="dot"><stop offset="0" stop-color="{CYAN}"/><stop offset="1" stop-color="{CYAN}" stop-opacity="0"/></radialGradient>'
            '<filter id="blur" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="9"/></filter>')
    b = [f'<rect width="{W}" height="{H}" fill="url(#bg)"/><rect width="{W}" height="{H}" fill="url(#glow)"/>']
    b.append(twinkle_stars(rng, 55, W, 8, 235, big=7))
    # glowing dots
    for cx, cy, d in [(210, 60, 4), (360, 230, 5), (640, 40, 3.5), (790, 228, 4.5), (940, 120, 4), (95, 130, 3.5)]:
        b.append(f'<circle cx="{cx}" cy="{cy}" r="5" fill="url(#dot)" opacity=".5">{anim("r", [3, 9, 3], d, -d / 2)}{anim("opacity", [.2, .7, .2], d, -d / 2)}</circle>')
    # shooting star
    b.append(f'<g opacity="0"><line x1="0" y1="0" x2="86" y2="-30" stroke="url(#sg)" stroke-width="2" stroke-linecap="round"/>'
             f'<circle r="2.4" fill="{WHITE}"/>'
             f'{tr("translate", ["780 30", "640 78", "640 78"], 11, 2, [0, .1, 1])}'
             f'{anim("opacity", [0, 1, 0, 0], 11, 2, [0, .02, .1, 1])}</g>')
    # rising code symbols (emerge from behind the waves)
    for i, (sym, x) in enumerate([("{ }", 300), ("</>", 395), (";", 500), ("()", 595), ("[ ]", 700)]):
        d = round(6 + i * 0.7, 1)
        b.append(f'<g opacity="0"><text x="{x}" y="268" text-anchor="middle" font-family="{MONO}" font-size="28" fill="{CYAN}">{escape(sym)}</text>'
                 f'{tr("translate", ["0 0", "0 -62"], d, round(-i * 1.4, 1))}'
                 f'{anim("opacity", [0, .5, 0], d, round(-i * 1.4, 1))}</g>')
    # waves
    b.append(wave(246, 14, 500, 1500, H, OCEAN, .55, 16))
    b.append(wave(257, 12, 400, 1400, H, TEAL, .35, 11, True))
    b.append(wave(268, 10, 500, 1500, H, SLATE, .75, 20))
    b.append(wave(282, 8, 400, 1400, H, NAVY, 1, 13, True))
    # masthead rules + text
    b.append(f'<line x1="150" y1="56" x2="850" y2="56" stroke="{SLATE}" stroke-width="1"/><line x1="150" y1="60" x2="850" y2="60" stroke="{SLATE}" stroke-width="1"/>')
    b.append(f'<text x="500" y="40" text-anchor="middle" font-family="{MONO}" font-size="14" letter-spacing="2" fill="{CYAN}" opacity=".75">VOL. I · NO. 002 · PHNOM PENH, CAMBODIA · INFORMATION TECHNOLOGY</text>')
    # title + glow
    title = "PENGLY Y."
    b.append(f'<g opacity="0"><text x="500" y="146" text-anchor="middle" font-family="{SERIF}" font-size="80" font-weight="700" letter-spacing="8" fill="{TEAL}" filter="url(#blur)" opacity=".7">{title}</text>'
             f'<text x="500" y="146" text-anchor="middle" font-family="{SERIF}" font-size="80" font-weight="700" letter-spacing="8" fill="url(#tg)">{title}</text>'
             f'{anim("opacity", [0, 1], 1.4, 0.2, once=True)}</g>')
    b.append(f'<line x1="330" y1="168" x2="670" y2="168" stroke="{TEAL}" stroke-width="1.5" stroke-dasharray="340" stroke-dashoffset="340">'
             f'<animate attributeName="stroke-dashoffset" values="340;0" dur="1.2s" begin="0.8s" fill="freeze"/></line>')
    b.append(f'<g opacity="0"><text x="500" y="208" text-anchor="middle" font-family="{MONO}" font-size="23" letter-spacing="3" fill="{CYAN}">SOFTWARE DEVELOPER · BUILT ON CURIOSITY</text>'
             f'{anim("opacity", [0, 1], 1.2, 1.2, once=True)}</g>')
    # floating tech chips
    chips = [("C#", 46, 84, CYAN, 5.2, 0), ("PHP", 124, 150, TEAL, 6.1, -1.5), ("Git", 52, 202, WHITE, 5.6, -3),
             ("TS", 886, 78, CYAN, 5.8, -2), ("JS", 806, 144, TEAL, 5.0, -0.8), ("React", 836, 200, WHITE, 6.3, -3.4)]
    for lab, x, y, col, d, bg in chips:
        w = 30 + len(lab) * 11
        inner = (f'<rect x="{x}" y="{y}" width="{w}" height="34" rx="9" fill="{NAVY}" fill-opacity=".72" stroke="{col}" stroke-opacity=".8" stroke-width="1.4"/>'
                 f'<text x="{x + w / 2}" y="{y + 23}" text-anchor="middle" font-family="{MONO}" font-size="17" font-weight="700" fill="{WHITE}">{escape(lab)}</text>')
        b.append(bob(inner, 10, d, bg))
    save("hero.svg", svg(W, H, "Pengly Y. — Software Developer",
                         "Animated header with waves, twinkling stars, floating technology chips and the title PENGLY Y.", "\n".join(b), defs))


# ----------------------------------------------------------------- TYPING
def typing():
    W, H = 900, 64
    lines = ["Turning ideas into working software.", "Building with C#, PHP, React, and TypeScript.",
             "Exploring new technologies and creative ideas.", "Always chasing the next curious problem.",
             "Creating tools that solve real problems."]
    size, cw, dt, hold = 22, 13.2, 0.045, 1.5
    t = 0.4; plan = []
    for ln in lines:
        s = t; e = s + len(ln) * dt + hold
        plan.append((ln, s, e)); t = e + 0.25
    T = round(t + 0.2, 2)
    cl, tx = [], []
    for i, (ln, s, e) in enumerate(plan):
        x0 = round((W - len(ln) * cw) / 2, 1)
        c, tt = timed_text(i, x0, 41, ln, s, e, T, size, cw, CYAN, dt=dt)
        cl.append(c); tx.append(tt)
    body = (f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12" fill="{NAVY}" stroke="{SLATE}" stroke-width="1.5"/>'
            f'<circle cx="26" cy="32" r="4" fill="{TEAL}"/><circle cx="{W - 26}" cy="32" r="4" fill="{TEAL}" opacity=".5"/>' + "".join(tx))
    save("typing.svg", svg(W, H, "Typing intro", " | ".join(lines), body, "".join(cl)))


# --------------------------------------------------------------- TERMINAL
def terminal():
    W, H = 900, 270
    size, cw, dt = 20, 12, 0.05
    page1 = [("$ whoami", True, CYAN), ("pengly — software developer, Phnom Penh", False, WHITE),
             ('$ git commit -m "turn curiosity into code"', True, CYAN), ("[main] side quests logged, ideas shipped", False, WHITE),
             ("$ ./run --mode=curious", True, CYAN), ("> building tools that solve real problems...", False, TEAL)]
    page2 = [("$ cat curiosity.txt", True, CYAN), ("always chasing the next curious problem", False, WHITE),
             ("$ npm run dream-big", True, CYAN), ("> compiling ideas into software... done", False, TEAL),
             ("$ git push origin ideas", True, CYAN), ("everything up-to-date, keep exploring", False, WHITE)]
    t = 0.3; plan = []
    for page in (page1, page2):
        page_start = t; items = []
        for txt, typed, col in page:
            s = t
            items.append([txt, typed, col, s])
            t = s + (len(txt) * dt + 0.35 if typed else 0.35)
        page_end = t + 1.6
        for it in items:
            plan.append((it[0], it[1], it[2], it[3], page_end))
        t = page_end + 0.4
    T = round(t, 2)
    cl, tx = [], []
    y0, lh, idx = 100, 30, 0
    row = 0; prev_end = None
    for i, (txt, typed, col, s, e) in enumerate(plan):
        if prev_end is not None and e != prev_end:
            row = 0
        prev_end = e
        c, tt = timed_text(i, 44, y0 + row * lh, txt, s, e, T, size, cw, col, typed=typed, dt=dt, cursor_fill=CYAN)
        cl.append(c); tx.append(tt); row += 1
    body = (f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="{NAVY}" stroke="{SLATE}" stroke-width="1.5"/>'
            f'<path d="M1,15 a14,14 0 0 1 14,-14 H{W - 15} a14,14 0 0 1 14,14 V46 H1Z" fill="{DEEP}"/>'
            f'<circle cx="28" cy="24" r="6" fill="{TEAL}"/><circle cx="50" cy="24" r="6" fill="{OCEAN}"/><circle cx="72" cy="24" r="6" fill="{SLATE}"/>'
            f'<text x="{W / 2}" y="29" text-anchor="middle" font-family="{MONO}" font-size="14" fill="{CYAN}" opacity=".8">pengly@phnom-penh: ~/curiosity</text>'
            + "".join(tx))
    save("terminal.svg", svg(W, H, "Mini terminal", "A small terminal window typing developer-style messages such as git commit and npm run dream-big.", body, "".join(cl)))


# ------------------------------------------------------------- ASTRONAUT
def astronaut(wave_arm=False):
    if wave_arm:
        arm_r = (f'<g transform="translate(14 -2)"><g><rect x="0" y="-5.5" width="30" height="11" rx="5.5" fill="{WHITE}"/>'
                 f'<circle cx="30" cy="0" r="6" fill="{CYAN}"/>'
                 f'{tr("rotate", ["-85", "-35", "-85"], 0.9, 0, [0, .5, 1], EASE)}</g></g>')
    else:
        arm_r = f'<rect x="14" y="-6" width="10" height="26" rx="5" fill="{WHITE}" transform="rotate(-25 14 -6)"/>'
    return (f'<rect x="-27" y="-6" width="12" height="30" rx="5" fill="{SLATE}"/>'
            f'<rect x="-8" y="26" width="9" height="22" rx="4.5" fill="{WHITE}"/><rect x="2" y="26" width="9" height="22" rx="4.5" fill="{WHITE}"/>'
            f'<rect x="-9" y="43" width="11" height="8" rx="3" fill="{SLATE}"/><rect x="2" y="43" width="11" height="8" rx="3" fill="{SLATE}"/>'
            f'<rect x="-18" y="-10" width="36" height="42" rx="12" fill="{WHITE}"/>'
            f'<rect x="-8" y="2" width="16" height="10" rx="3" fill="{TEAL}" opacity=".7"/>'
            f'<rect x="-26" y="2" width="9" height="9" rx="4" fill="{WHITE}" transform="rotate(25 -22 2)"/>'
            f'{arm_r}'
            f'<circle cx="0" cy="-30" r="22" fill="{WHITE}"/>'
            f'<rect x="-15" y="-41" width="30" height="21" rx="10" fill="{DEEP}" stroke="{CYAN}" stroke-width="1.6"/>'
            f'<path d="M-10,-36 q6,-4 12,-1" stroke="{WHITE}" stroke-width="2" fill="none" stroke-linecap="round" opacity=".7"/>')


def rocket(flame=True):
    f = (f'<ellipse cx="0" cy="30" rx="6" ry="12" fill="{FOX}">{anim("ry", [9, 16, 9], 0.35)}{anim("cy", [27, 33, 27], 0.35)}</ellipse>'
         f'<ellipse cx="0" cy="27" rx="3" ry="7" fill="{WHITE}"/>') if flame else ""
    return (f + f'<path d="M-12,8 L-24,26 L-10,20Z M12,8 L24,26 L10,20Z" fill="{SLATE}"/>'
            f'<path d="M0,-40 C16,-24 15,4 11,22 L-11,22 C-15,4 -16,-24 0,-40Z" fill="{WHITE}"/>'
            f'<path d="M0,-40 C9,-33 12,-26 13,-20 L-13,-20 C-12,-26 -9,-33 0,-40Z" fill="{TEAL}"/>'
            f'<circle cx="0" cy="-6" r="7" fill="{DEEP}" stroke="{CYAN}" stroke-width="2"/>'
            f'<rect x="-11" y="16" width="22" height="6" fill="{SLATE}"/>')


def planet(cx, cy, scale=1):
    return (f'<g transform="translate({cx} {cy}) scale({scale}) rotate(-20)">'
            f'<ellipse rx="82" ry="19" fill="none" stroke="{CYAN}" stroke-width="5" opacity=".55"/>'
            f'<circle r="46" fill="url(#pl)"/>'
            f'<g clip-path="url(#pc)"><ellipse cx="0" cy="-14" rx="50" ry="6" fill="{WHITE}" opacity=".12"/><ellipse cx="0" cy="12" rx="50" ry="8" fill="{NAVY}" opacity=".18"/></g>'
            f'<path d="M-82,0 A82,19 0 0 0 82,0" fill="none" stroke="{CYAN}" stroke-width="5"/></g>')


SPACE_DEFS = (f'<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{NAVY}"/><stop offset="1" stop-color="{DEEP}"/></linearGradient>'
              f'<radialGradient id="pl" cx=".35" cy=".3" r=".9"><stop offset="0" stop-color="{CYAN}"/><stop offset=".55" stop-color="{TEAL}"/><stop offset="1" stop-color="{DEEP}"/></radialGradient>'
              '<clipPath id="pc"><circle r="46"/></clipPath>'
              f'<linearGradient id="sg" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{WHITE}"/><stop offset="1" stop-color="{WHITE}" stop-opacity="0"/></linearGradient>')


def space():
    W, H = 900, 260
    rng = random.Random(21)
    b = [f'<rect width="{W}" height="{H}" rx="16" fill="url(#sky)"/>', twinkle_stars(rng, 70, W, 8, H - 8, big=9)]
    b.append(f'<g>{planet(180, 140)}{tr("translate", ["0 0", "0 -7", "0 0"], 7, 0, [0, .5, 1], EASE)}</g>')
    b.append(f'<g><circle cx="745" cy="64" r="18" fill="{WHITE}" opacity=".85"/><circle cx="738" cy="58" r="4" fill="{SLATE}" opacity=".5"/><circle cx="752" cy="70" r="5" fill="{SLATE}" opacity=".45"/>'
             f'{tr("translate", ["0 0", "6 -5", "0 0"], 9, 0, [0, .5, 1], EASE)}</g>')
    # shooting star
    b.append(f'<g opacity="0"><line x1="0" y1="0" x2="90" y2="-32" stroke="url(#sg)" stroke-width="2.2" stroke-linecap="round"/><circle r="2.6" fill="{WHITE}"/>'
             f'{tr("translate", ["600 30", "430 92", "430 92"], 8, 1, [0, .12, 1])}{anim("opacity", [0, 1, 0, 0], 8, 1, [0, .02, .12, 1])}</g>')
    # rocket flying upward
    b.append(f'<g opacity="0"><g transform="rotate(8)">{rocket()}</g>'
             f'{tr("translate", ["470 330", "560 -90"], 8, 0)}{anim("opacity", [0, 1, 1, 0], 8, 0, [0, .06, .9, 1])}</g>')
    # astronaut floating
    b.append(f'<g>{tr("translate", ["0 0", "-10 -14", "6 -4", "0 0"], 10, 0, [0, .33, .66, 1], ".45 0 .55 1;.45 0 .55 1;.45 0 .55 1")}'
             f'<g transform="translate(700 150)"><g>{astronaut()}'
             f'{tr("rotate", ["-7", "7", "-7"], 8, 0, [0, .5, 1], EASE)}</g></g></g>')
    save("space.svg", svg(W, H, "Space explorer", "A ringed planet, a floating astronaut, a small moon, twinkling stars and a rocket flying upward.", "\n".join(b), SPACE_DEFS))


# ----------------------------------------------------------------- FOOTER
def footer():
    W, H = 900, 270
    rng = random.Random(33)
    lines = ["Thanks for visiting my little corner of the internet.", "Let's build something together."]
    size, cw, dt, hold = 21, 12.6, 0.045, 1.9
    t = 0.5; plan = []
    for ln in lines:
        s = t; e = s + len(ln) * dt + hold; plan.append((ln, s, e)); t = e + 0.3
    T = round(t + 0.3, 2)
    cl, tx = [], []
    for i, (ln, s, e) in enumerate(plan):
        x0 = round((W - len(ln) * cw) / 2, 1)
        c, tt = timed_text(i, x0, 132, ln, s, e, T, size, cw, CYAN, dt=dt)
        cl.append(c); tx.append(tt)
    b = [f'<rect width="{W}" height="{H}" rx="16" fill="url(#sky)"/>', twinkle_stars(rng, 55, W, 8, 190, big=6)]
    # ground + launch pad
    b.append(f'<path d="M0,226 Q225,206 450,226 T900,226 V{H} H0Z" fill="{SLATE}" opacity=".55"/><rect x="0" y="238" width="{W}" height="{H - 238}" fill="{NAVY}"/>')
    b.append(f'<rect x="756" y="214" width="70" height="10" rx="3" fill="{SLATE}"/><rect x="772" y="224" width="38" height="14" fill="{SLATE}" opacity=".8"/>')
    # smoke puffs at launch
    for i, dx in enumerate([-26, 22, -12, 34]):
        b.append(f'<circle cx="{791 + dx}" cy="214" r="8" fill="{WHITE}" opacity="0">'
                 f'{anim("opacity", [0, .55, 0, 0], 8, 0, [0, .09 + i * .01, .3, 1])}{anim("r", [6, 22, 22, 22], 8, 0, [0, .3, .3, 1])}</circle>')
    # launching rocket (ease-in acceleration, then rests below ground until the loop restarts)
    b.append(f'<g><g>{rocket()}</g>'
             f'{tr("translate", ["791 176", "791 176", "800 -130", "800 -130"], 8, 0, [0, .08, .5, 1], "0 0 1 1;.6 0 1 .6;0 0 1 1")}</g>')
    # waving astronaut (left)
    b.append(f'<g transform="translate(120 170) scale(.95)"><g>{astronaut(wave_arm=True)}{tr("rotate", ["-3", "3", "-3"], 5, 0, [0, .5, 1], EASE)}</g></g>')
    b.append(f'<text x="120" y="256" text-anchor="middle" font-family="{MONO}" font-size="13" fill="{CYAN}" opacity=".0">bye</text>')
    b.append(f'<rect x="150" y="96" width="600" height="56" rx="10" fill="{NAVY}" fill-opacity=".55" stroke="{SLATE}"/>')
    b.append("".join(tx))
    save("footer.svg", svg(W, H, "Goodbye", "An astronaut waves goodbye while a rocket launches. The message types out: Thanks for visiting my little corner of the internet. Let's build something together.", "\n".join(b), SPACE_DEFS + "".join(cl)))


# ---------------------------------------------------------------- DIVIDER
def divider():
    W, H = 900, 32
    b = (f'<defs><linearGradient id="ln" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="{SLATE}" stop-opacity="0"/><stop offset=".5" stop-color="{TEAL}"/><stop offset="1" stop-color="{SLATE}" stop-opacity="0"/></linearGradient></defs>'
         f'<line x1="40" y1="16" x2="860" y2="16" stroke="url(#ln)" stroke-width="1.5"/>')
    for x, d, bg in [(380, 3.1, 0), (520, 3.7, -1.2), (300, 4.3, -2), (600, 2.9, -0.5)]:
        b += f'<circle cx="{x}" cy="16" r="2" fill="{CYAN}">{anim("opacity", [.2, 1, .2], d, bg)}</circle>'
    b += (f'<g transform="translate(450 16)"><path d="M0,-11 L2.8,-2.8 L11,0 L2.8,2.8 L0,11 L-2.8,2.8 L-11,0 L-2.8,-2.8Z" fill="{TEAL}">'
          f'{anim("opacity", [.55, 1, .55], 2.6)}</path>{tr("rotate", ["0", "90"], 8)}</g>')
    save("divider.svg", f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}" role="img" aria-label="Section divider with twinkling stars">{b}</svg>\n')


# --------------------------------------------------------------- PROGRESS
def progress():
    W, H = 900, 92
    labels = ["FRONT PAGE", "STORIES", "CLASSIFIEDS", "ARCHIVE", "CORRESPONDENCE"]
    xs = [90 + i * (W - 180) / 4 for i in range(5)]
    T = 12
    b = [f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12" fill="{NAVY}" stroke="{SLATE}" stroke-width="1.5"/>',
         f'<line x1="{xs[0]}" y1="36" x2="{xs[-1]}" y2="36" stroke="{SLATE}" stroke-width="4" stroke-linecap="round"/>']
    b.append(f'<line x1="{xs[0]}" y1="36" x2="{xs[0]}" y2="36" stroke="{TEAL}" stroke-width="4" stroke-linecap="round">'
             f'{anim("x2", [xs[0], xs[-1], xs[-1], xs[0]], T, 0, [0, .8, .95, 1], "linear")}</line>')
    for i, (x, lab) in enumerate(zip(xs, labels)):
        reach = i / 4 * 0.8
        b.append(f'<circle cx="{x}" cy="36" r="9" fill="{NAVY}" stroke="{SLATE}" stroke-width="3"/>'
                 f'<circle cx="{x}" cy="36" r="9" fill="{CYAN}" opacity="0">{anim("opacity", [0, 0, 1, 1, 0], T, 0, [0, max(reach - .01, 0), reach, .95, 1], "discrete") if i else anim("opacity", [1, 1, 0], T, 0, [0, .95, 1], "discrete")}</circle>'
                 f'<text x="{x}" y="72" text-anchor="middle" font-family="{MONO}" font-size="14" letter-spacing="1" fill="{CYAN}">{lab}</text>')
    b.append(f'<g>{tr("translate", [f"{xs[0]} 0", f"{xs[-1]} 0", f"{xs[-1]} 0", f"{xs[0]} 0"], T, 0, [0, .8, .95, 1])}'
             f'<g transform="translate(0 36) scale(.5) rotate(90)">{rocket()}</g></g>')
    save("progress.svg", svg(W, H, "Reader's journey", "A decorative progress bar moving through the sections: Front Page, Stories, Classifieds, Archive, Correspondence.", "\n".join(b)))


# -------------------------------------------------------------- EXPLORING
def exploring():
    W, H = 900, 190
    T = 16; n = 4; slot = T / n
    themes = [("DESIGN PATTERNS IN C#", "Strategy · Command · Observer · State", "nodes"),
              ("REACT + TYPESCRIPT", "Typed components, small and sharp", "orbit"),
              ("TAILWIND & MOTION UI", "Interfaces that feel alive", "bars"),
              ("TOOLS THAT SOLVE REAL PROBLEMS", "Small, useful, shippable", "gear")]

    def motif(kind):
        if kind == "nodes":
            pts = [(0, -34), (-38, 20), (38, 20)]
            s = "".join(f'<line x1="{a[0]}" y1="{a[1]}" x2="{c[0]}" y2="{c[1]}" stroke="{SLATE}" stroke-width="2"/>' for a, c in [(pts[0], pts[1]), (pts[0], pts[2]), (pts[1], pts[2])])
            for i, (x, y) in enumerate(pts):
                s += f'<circle cx="{x}" cy="{y}" r="11" fill="{NAVY}" stroke="{CYAN}" stroke-width="3">{anim("r", [10, 14, 10], 2.4, -i * .8)}</circle>'
            return s
        if kind == "orbit":
            s = f'<circle r="7" fill="{CYAN}"/>'
            for a in (0, 60, 120):
                s += f'<ellipse rx="44" ry="16" fill="none" stroke="{TEAL}" stroke-width="2.5" transform="rotate({a})"/>'
            s += f'<g>{tr("rotate", ["0", "360"], 6)}<circle cx="44" cy="0" r="4.5" fill="{WHITE}"/></g>'
            return s
        if kind == "bars":
            return "".join(f'<rect x="{-40 + i * 17}" y="-30" width="11" height="60" rx="4" fill="{[TEAL, CYAN, OCEAN, CYAN, TEAL][i]}">'
                           f'{anim("height", [18, 60, 30, 18], 2.8, -i * .5)}{anim("y", [12, -30, 0, 12], 2.8, -i * .5)}</rect>' for i in range(5))
        s = ""
        for i in range(8):
            s += f'<rect x="-5" y="-44" width="10" height="14" rx="2" fill="{TEAL}" transform="rotate({i * 45})"/>'
        s = f'<g>{s}<circle r="32" fill="{TEAL}"/><circle r="12" fill="{NAVY}"/>{tr("rotate", ["0", "360"], 10)}</g>'
        return s

    b = [f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="14" fill="{NAVY}" stroke="{SLATE}" stroke-width="1.5"/>',
         f'<text x="36" y="40" font-family="{MONO}" font-size="14" letter-spacing="3" fill="{TEAL}">CURRENTLY EXPLORING</text>']
    for i, (head, sub, kind) in enumerate(themes):
        a, c = i / n, (i + 1) / n
        kt = [0, max(a - .02, 0), a + .02, c - .02, c + .02, 1] if 0 < i < n - 1 else None
        if i == 0:
            kt, vals = [0, c - .02, c + .02, 1], [1, 1, 0, 0]
        elif i == n - 1:
            kt, vals = [0, a - .02, a + .02, 1], [0, 0, 1, 1]
        else:
            vals = [0, 0, 1, 1, 0, 0]
        b.append(f'<g opacity="0">{anim("opacity", vals, T, 0, kt)}'
                 f'<g transform="translate(150 106)">{motif(kind)}</g>'
                 f'<text x="270" y="102" font-family="{SERIF}" font-size="34" font-weight="700" fill="{WHITE}">{escape(head)}</text>'
                 f'<text x="270" y="140" font-family="{MONO}" font-size="19" fill="{CYAN}">{escape(sub)}</text></g>')
    for i in range(n):
        a, c = i / n, (i + 1) / n
        on = f'<circle cx="{W - 120 + i * 24}" cy="40" r="5" fill="{CYAN}" opacity="0">{anim("opacity", [1, 0], T, 0, [0, 1], "discrete") if False else ""}'
        ev = [(0, 1 if i == 0 else 0)] if i == 0 else [(0, 0)]
        if i == 0:
            vv, kk = [1, 0, 0], [0, c, 1]
        elif i == n - 1:
            vv, kk = [0, 1], [0, a]
        else:
            vv, kk = [0, 1, 0, 0], [0, a, c, 1]
        b.append(f'<circle cx="{W - 120 + i * 24}" cy="40" r="5" fill="{SLATE}"/><circle cx="{W - 120 + i * 24}" cy="40" r="5" fill="{CYAN}" opacity="0">{anim("opacity", vv, T, 0, kk, "discrete")}</circle>')
    save("exploring.svg", svg(W, H, "Currently exploring", "Rotating themes: design patterns in C#, React and TypeScript, Tailwind and motion UI, and tools that solve real problems.", "\n".join(b)))


# ------------------------------------------------------- PROJECT BANNERS
def banner(name, num, motif, c1, c2, desc, defs=""):
    W, H = 480, 150
    d = (f'<linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="{c1}"/><stop offset="1" stop-color="{c2}"/></linearGradient>' + defs)
    b = (f'<rect x="1" y="1" width="{W - 2}" height="{H - 2}" rx="12" fill="url(#g)" stroke="{SLATE}" stroke-width="1.5"/>'
         f'<text x="18" y="28" font-family="{MONO}" font-size="12" letter-spacing="3" fill="{CYAN}" opacity=".85">STORY · {num}</text>'
         f'<line x1="18" y1="36" x2="86" y2="36" stroke="{CYAN}" stroke-opacity=".5"/>'
         f'<g transform="translate(300 80)">{motif}</g>')
    save(name, svg(W, H, desc, desc, b, d))


def banners():
    # 01 cafe: steaming cup
    steam = "".join(f'<path d="M{x},-22 q-8,-10 0,-20 t0,-20" fill="none" stroke="{WHITE}" stroke-width="3" stroke-linecap="round" opacity="0">'
                    f'{anim("opacity", [0, .7, 0], 2.6, -i * .85)}{tr("translate", ["0 8", "0 -8"], 2.6, -i * .85)}</path>' for i, x in enumerate([-16, 0, 16]))
    cup = (f'<ellipse cy="38" rx="52" ry="9" fill="{SLATE}"/><path d="M-34,-14 H34 V12 a34,30 0 0 1 -68,0Z" fill="{WHITE}"/>'
           f'<path d="M34,-4 h12 a12,12 0 0 1 0,24 h-14" fill="none" stroke="{WHITE}" stroke-width="7"/><rect x="-34" y="-14" width="68" height="9" fill="{TEAL}"/>{steam}')
    banner("project-cafe.svg", "01", cup, DEEP, NAVY, "Animated steaming coffee cup for the Café System project")
    # 02 hotel: desk bell
    bell = (f'<rect x="-46" y="26" width="92" height="12" rx="6" fill="{SLATE}"/><path d="M-34,26 a34,34 0 0 1 68,0Z" fill="{WHITE}"/>'
            f'<g>{tr("translate", ["0 0", "0 4", "0 0"], 1.6, 0, [0, .15, .5])}<rect x="-4" y="-18" width="8" height="10" fill="{SLATE}"/><circle cy="-20" r="8" fill="{CYAN}"/></g>'
            + "".join(f'<path d="M{sx*44},{-6+i*8} l{sx*14},{-6+i*10}" stroke="{CYAN}" stroke-width="3" stroke-linecap="round" opacity="0">{anim("opacity", [0, 1, 0, 0], 1.6, 0, [0, .12, .5, 1])}</path>'
                      for sx in (-1, 1) for i in range(2)))
    banner("project-hotel.svg", "02", bell, NAVY, SLATE, "Animated reception desk bell for the Hotel Website project")
    # 03 foundations: braces + sorting bars
    heights = [48, 30, 62, 20, 40]
    bars = "".join(f'<rect x="{-40 + i * 20}" y="{36 - h}" width="13" height="{h}" rx="3" fill="{[TEAL, CYAN][i % 2]}">'
                   f'{anim("height", [h, heights[(i + 2) % 5], heights[(i + 3) % 5], h], 5, -i * .3, calc="spline", keytimes=[0, .4, .7, 1], splines=EASE + ";" + ".45 0 .55 1")}'
                   f'{anim("y", [36 - h, 36 - heights[(i + 2) % 5], 36 - heights[(i + 3) % 5], 36 - h], 5, -i * .3, calc="spline", keytimes=[0, .4, .7, 1], splines=EASE + ";" + ".45 0 .55 1")}</rect>' for i, h in enumerate(heights))
    braces = (f'<text x="-84" y="22" font-family="{MONO}" font-size="76" fill="{CYAN}" opacity=".9">{{</text>'
              f'<text x="64" y="22" font-family="{MONO}" font-size="76" fill="{CYAN}" opacity=".9">}}</text>'
              f'<rect x="-40" y="42" width="14" height="4" fill="{WHITE}">{anim("opacity", [1, 0, 1], 1.1, 0, [0, .5, 1], "discrete")}</rect>')
    banner("project-foundations.svg", "03", braces + bars, DEEP, NAVY, "Animated curly braces and sorting bars for Foundations in Code")
    # 04 dice
    pips = {1: [(0, 0)], 2: [(-14, -14), (14, 14)], 3: [(-14, -14), (0, 0), (14, 14)], 4: [(-14, -14), (14, -14), (-14, 14), (14, 14)],
            5: [(-14, -14), (14, -14), (0, 0), (-14, 14), (14, 14)], 6: [(-14, -14), (14, -14), (-14, 0), (14, 0), (-14, 14), (14, 14)]}
    faces = ""
    for f, ps in pips.items():
        a, c = (f - 1) / 6, f / 6
        kt = [0, a, c, 1] if f not in (1, 6) else None
        vals = [0, 1, 0, 0] if kt else None
        if f == 1: kt, vals = [0, c, 1], [1, 0, 0]
        if f == 6: kt, vals = [0, a, 1], [0, 1, 1]
        if f not in (1, 6): kt, vals = [0, a, c, 1], [0, 1, 0, 0]
        faces += f'<g opacity="0">{anim("opacity", vals, 3.6, 0, kt, "discrete")}' + "".join(f'<circle cx="{x}" cy="{y}" r="5" fill="{NAVY}"/>' for x, y in ps) + '</g>'
    die = (f'<g>{tr("translate", ["0 0", "0 -16", "0 0"], 0.9, 0, [0, .5, 1], EASE)}<g>'
           f'<rect x="-34" y="-34" width="68" height="68" rx="14" fill="{WHITE}"/>{faces}{tr("rotate", ["-12", "12", "-12"], 1.8, 0, [0, .5, 1], EASE)}</g></g>'
           f'<ellipse cy="52" rx="34" ry="5" fill="{NAVY}" opacity=".5"/>')
    banner("project-tasks.svg", "04", die, NAVY, DEEP, "Animated rolling die for the Random Mini Tasks Generator")
    # 05 QR
    rr = random.Random(5); cells = ""
    N, s = 9, 9
    def finder(ox, oy):
        return (f'<rect x="{ox}" y="{oy}" width="{3*s+1}" height="{3*s+1}" fill="none" stroke="{WHITE}" stroke-width="3"/>'
                f'<rect x="{ox+s-1}" y="{oy+s-1}" width="{s+2}" height="{s+2}" fill="{WHITE}"/>')
    g0 = -N * s / 2 - 4
    for i in range(N):
        for j in range(N):
            if (i < 3 and j < 3) or (i < 3 and j > N - 4) or (i > N - 4 and j < 3):
                continue
            if rr.random() < .55:
                cells += f'<rect x="{g0 + j*s + 4}" y="{g0 + i*s + 4}" width="{s-2}" height="{s-2}" fill="{CYAN}" opacity=".9">{anim("opacity", [.9, .15, .9], round(rr.uniform(2, 4.5), 1), round(-rr.uniform(0, 3), 1))}</rect>'
    qr = (finder(g0 + 2, g0 + 2) + finder(g0 + 2 + (N - 3) * s, g0 + 2) + finder(g0 + 2, g0 + 2 + (N - 3) * s) + cells +
          f'<rect x="{g0 - 4}" y="{g0}" width="{N*s + 12}" height="3" fill="{TEAL}">{anim("y", [g0, -g0 + 4, g0], 2.8, 0, [0, .5, 1], "linear")}</rect>')
    banner("project-qr.svg", "05", f'<g transform="scale(1.15)">{qr}</g>', DEEP, NAVY, "Animated QR code with a scanning line for the QR Code Converter")
    # 06 signature
    sig = (f'<path d="M-80,10 C-60,-40 -52,-34 -44,0 C-38,26 -30,-30 -14,-18 C0,-8 -8,22 8,6 C20,-6 26,-24 34,-6 C40,6 52,10 82,-10" '
           f'fill="none" stroke="{WHITE}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round" pathLength="1" stroke-dasharray="1" stroke-dashoffset="1">'
           f'{anim("stroke-dashoffset", [1, 0, 0, 1], 5, 0, [0, .55, .92, 1], "linear")}</path>'
           f'<line x1="-90" y1="30" x2="90" y2="30" stroke="{SLATE}" stroke-width="2" stroke-dasharray="4 6"/>'
           f'<text x="-90" y="52" font-family="{MONO}" font-size="12" fill="{CYAN}" opacity=".7">x</text>')
    banner("project-signature.svg", "06", sig, NAVY, SLATE, "Animated handwritten signature line for the Digital Signature Creator")
    # 07 exam archive
    lines_ = "".join(f'<rect x="-34" y="{-34 + i*16}" width="{[60, 46, 56, 38][i]}" height="5" rx="2.5" fill="{SLATE}"/>' for i in range(4))
    ticks = "".join(f'<path d="M34,{-35 + i*16} l4,5 l8,-10" fill="none" stroke="{TEAL}" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round" opacity="0">'
                    f'{anim("opacity", [0, 0, 1, 1, 0], 6, 0, [0, .1 + i*.18, .1 + i*.18 + .04, .92, 1], "discrete")}</path>' for i in range(4))
    paper = (f'<rect x="-46" y="-52" width="92" height="108" rx="8" fill="{SLATE}" transform="rotate(-8)"/><rect x="-46" y="-52" width="92" height="108" rx="8" fill="{CYAN}" opacity=".6" transform="rotate(5)"/>'
             f'<rect x="-46" y="-52" width="92" height="108" rx="8" fill="{WHITE}"/><g transform="translate(0 -4)">{lines_}{ticks}</g>')
    banner("project-archive.svg", "07", f'<g transform="scale(.85)">{paper}</g>', DEEP, NAVY, "Animated stack of exam papers with check marks for the Bac-II English Exam Archive")
    # 08 wedding rings + hearts
    heart = "M0,6 C-14,-6 -10,-16 0,-8 C10,-16 14,-6 0,6Z"
    hearts = "".join(f'<path d="{heart}" fill="{CYAN}" opacity="0" transform="translate({x} 0)"><animateTransform attributeName="transform" type="translate" values="{x} 20;{x + dx} -60" dur="3.6s" begin="{-i*1.2}s" repeatCount="indefinite"/>{anim("opacity", [0, .9, 0], 3.6, round(-i*1.2, 1))}</path>'
                     for i, (x, dx) in enumerate([(-20, -10), (10, 12), (34, -6)]))
    rings = (f'<g>{tr("rotate", ["-6", "6", "-6"], 6, 0, [0, .5, 1], EASE)}<circle cx="-18" cy="14" r="30" fill="none" stroke="{WHITE}" stroke-width="7"/>'
             f'<circle cx="18" cy="14" r="30" fill="none" stroke="{CYAN}" stroke-width="7"/>'
             f'<path d="M0,-12 L3,-4 L11,-2 L3,2 L0,10 L-3,2 L-11,-2 L-3,-4Z" fill="{WHITE}" transform="translate(0 -26) scale(.8)">{anim("opacity", [.3, 1, .3], 2, 0)}</path></g>')
    banner("project-wedding.svg", "08", hearts + rings, NAVY, DEEP, "Animated interlocking rings with floating hearts for the Wedding Guest and Gift Manager")


if __name__ == "__main__":
    hero(); typing(); terminal(); space(); footer(); divider(); progress(); exploring(); banners()
    print("\n".join(sorted(os.listdir(OUT))))
