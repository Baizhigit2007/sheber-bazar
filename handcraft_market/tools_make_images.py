"""Бұйымдардың SVG-суреттерін жасайтын көмекші скрипт (демо-деректерге арналған)."""
import os

OUT = "app/static/img"
ORN = ('<path d="M0 0 C0 -14 10 -22 20 -20 C30 -18 32 -6 25 -1 C19 3 12 -2 16 -8" fill="none" stroke="{c}" stroke-width="3" stroke-linecap="round"/>'
       '<path d="M0 0 C0 -14 -10 -22 -20 -20 C-30 -18 -32 -6 -25 -1 C-19 3 -12 -2 -16 -8" fill="none" stroke="{c}" stroke-width="3" stroke-linecap="round"/>')


def orn(x, y, c, s=1.0):
    return f'<g transform="translate({x} {y}) scale({s})">{ORN.format(c=c)}</g>'


def frame(bg, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 400 300" width="400" height="300">'
            f'<rect width="400" height="300" fill="{bg}"/>'
            f'<ellipse cx="200" cy="262" rx="140" ry="14" fill="#000" opacity=".08"/>{body}</svg>')


def carpet(c1, c2, c3):
    b = f'<rect x="80" y="60" width="240" height="190" rx="8" fill="{c1}"/><rect x="96" y="76" width="208" height="158" rx="4" fill="{c2}"/>'
    b += "".join(orn(150 + 100 * i, 130 + 50 * j, c3, 1.3) for i in range(2) for j in range(2))
    b += "".join(f'<rect x="{84+k*16}" y="250" width="4" height="14" fill="{c1}"/>' for k in range(15))
    return b


def bowl(c1, c2):
    return (f'<path d="M110 140 Q200 270 290 140 Z" fill="{c1}"/><ellipse cx="200" cy="140" rx="90" ry="20" fill="{c2}"/>'
            f'<ellipse cx="200" cy="140" rx="78" ry="14" fill="#F7EBDD"/>' + orn(170, 190, "#FFF6EA", 1) + orn(230, 190, "#FFF6EA", 1)
            + f'<rect x="170" y="225" width="60" height="16" rx="6" fill="{c2}"/>')


def jug(c1, c2):
    return (f'<path d="M160 90 h80 l-6 30 q60 40 30 110 q-8 20 -64 20 q-56 0 -64 -20 q-30 -70 30 -110 z" fill="{c1}"/>'
            f'<path d="M262 140 q50 10 30 60 q-10 16 -26 18" fill="none" stroke="{c1}" stroke-width="14"/>'
            f'<rect x="150" y="80" width="100" height="16" rx="8" fill="{c2}"/>' + orn(200, 190, "#FFF6EA", 1.6))


def dombra(c1, c2):
    return (f'<g transform="rotate(-35 200 160)"><ellipse cx="200" cy="215" rx="58" ry="70" fill="{c1}"/>'
            f'<rect x="190" y="30" width="20" height="150" rx="6" fill="{c2}"/><rect x="186" y="22" width="28" height="30" rx="6" fill="{c1}"/>'
            f'<circle cx="200" cy="215" r="12" fill="{c2}"/><path d="M196 52 V260 M204 52 V260" stroke="#F3E3C8" stroke-width="1.5"/></g>')


def box(c1, c2):
    return (f'<rect x="110" y="130" width="180" height="110" rx="10" fill="{c1}"/><path d="M100 120 h200 v26 h-200 z" fill="{c2}"/>'
            + orn(200, 205, "#F3E3C8", 1.8) + f'<rect x="190" y="140" width="20" height="16" rx="4" fill="#E9C46A"/>')


def bracelet(c1, c2):
    return (f'<ellipse cx="200" cy="170" rx="100" ry="60" fill="none" stroke="{c1}" stroke-width="24"/>'
            f'<ellipse cx="200" cy="170" rx="100" ry="60" fill="none" stroke="{c2}" stroke-width="4" stroke-dasharray="8 10"/>'
            + "".join(f'<circle cx="{200+95*x}" cy="{170+55*y}" r="12" fill="#3FA7A0"/>' for x, y in ((0, 1), (-0.7, 0.7), (0.7, 0.7))))


def earrings(c1, c2):
    out = ""
    for x in (150, 250):
        out += (f'<path d="M{x} 70 v30" stroke="{c1}" stroke-width="4"/><circle cx="{x}" cy="112" r="16" fill="{c1}"/>'
                f'<path d="M{x-34} 140 Q{x} 230 {x+34} 140 Z" fill="{c2}"/><circle cx="{x}" cy="170" r="10" fill="#C0392B"/>')
    return out


def wallet(c1, c2):
    return (f'<rect x="100" y="100" width="200" height="140" rx="16" fill="{c1}"/><path d="M100 120 h200 v40 q-100 30 -200 0z" fill="{c2}"/>'
            f'<circle cx="200" cy="168" r="10" fill="#E9C46A"/><rect x="110" y="110" width="180" height="120" rx="12" fill="none" stroke="#F3E3C8" stroke-width="2" stroke-dasharray="6 6"/>'
            + orn(200, 215, "#F3E3C8", 1.2))


def belt(c1, c2):
    return (f'<path d="M60 170 Q200 120 340 170" fill="none" stroke="{c1}" stroke-width="40"/>'
            f'<rect x="170" y="128" width="60" height="50" rx="8" fill="none" stroke="#C9A227" stroke-width="8"/>'
            + "".join(f'<circle cx="{90+k*44}" cy="{166-18*(1-abs(k-5)/5)}" r="6" fill="{c2}"/>' for k in range(11) if k not in (4, 5, 6)))


def pillow(c1, c2, c3):
    return (f'<path d="M90 80 Q200 60 310 80 Q330 160 310 240 Q200 260 90 240 Q70 160 90 80Z" fill="{c1}"/>'
            f'<rect x="130" y="110" width="140" height="100" rx="8" fill="{c2}"/>' + orn(200, 170, c3, 2.2))


def slippers(c1, c2):
    out = ""
    for x in (140, 260):
        out += (f'<path d="M{x-40} 230 Q{x-50} 110 {x} 90 Q{x+50} 110 {x+40} 230 Z" fill="{c1}"/>'
                f'<path d="M{x-36} 150 Q{x} 120 {x+36} 150" fill="none" stroke="{c2}" stroke-width="6"/>' + orn(x, 205, c2, 0.9))
    return out


def toy(c1, c2):
    return (f'<ellipse cx="200" cy="190" rx="80" ry="60" fill="{c1}"/><circle cx="270" cy="140" r="40" fill="{c1}"/>'
            f'<path d="M285 110 C300 80 330 90 318 112 C312 122 300 116 304 106" fill="none" stroke="{c2}" stroke-width="8" stroke-linecap="round"/>'
            f'<circle cx="282" cy="138" r="5" fill="#2E2721"/>' + "".join(f'<rect x="{x}" y="230" width="18" height="30" rx="6" fill="{c2}"/>' for x in (150, 180, 220, 250)))


ITEMS = {
    "syrmak.svg": frame("#F3E3D3", carpet("#8E3F22", "#C96F45", "#F6E3C8")),
    "tekemet.svg": frame("#E6EFEA", carpet("#1F5C5A", "#3E8C88", "#F6E3C8")),
    "slippers.svg": frame("#F6EBDD", slippers("#9AA5A0", "#B5532F")),
    "toy.svg": frame("#EEF3F7", toy("#E9DCC6", "#B5532F")),
    "kese.svg": frame("#EAF1F5", bowl("#2D6E8E", "#1F4F68")),
    "kumys_jug.svg": frame("#F7EDE2", jug("#B5532F", "#8E3F22")),
    "tostagan.svg": frame("#F2E8D8", bowl("#8B5A2B", "#6B4220")),
    "dombra.svg": frame("#F5ECDF", dombra("#A0612E", "#5E3A1C")),
    "sandyk.svg": frame("#EFE6D8", box("#7A4A23", "#5E3A1C")),
    "bracelet.svg": frame("#EEF0F2", bracelet("#B8BEC6", "#8D949C")),
    "syrga.svg": frame("#F6EEF0", earrings("#B8BEC6", "#A7AEB6")),
    "wallet.svg": frame("#F5EBDE", wallet("#7B3F21", "#5C2E17")),
    "belt.svg": frame("#EFE7DC", belt("#6B3A1E", "#C9A227")),
    "pillow.svg": frame("#F7EFE6", pillow("#C0392B", "#F3E3C8", "#1F5C5A")),
    "default.svg": frame("#F1E6D6", orn(200, 160, "#B5532F", 3)),
}

os.makedirs(OUT, exist_ok=True)
for name, svg in ITEMS.items():
    with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
        f.write(svg)
print(len(ITEMS), "сурет жасалды")
