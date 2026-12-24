#!/usr/bin/env python3
"""Build the light/dark banner pair.

Every file here comes from this one source, so nothing can drift apart.
Stdlib only. Run it, commit what it writes:  python3 assets/generate-banner.py
"""

import pathlib
import xml.dom.minidom

W, H = 1200, 200
BAR = 8                          # accent rule down the left edge
PAD_L = 56                       # text starts here
PAD_R = 56                       # nothing may cross this far from the right
BOX = W - PAD_L - PAD_R          # the container every text run must fit

ACCENT = "#d92819"               # Qalakaar red, read off qalakaar.com

THEMES = {
    "light": {"ground": "#ffffff", "ink": "#141413", "muted": "#6b6663"},
    "dark":  {"ground": "#0d1117", "ink": "#f0f6fc", "muted": "#9198a1"},
}

FONT = ('ui-sans-serif,-apple-system,BlinkMacSystemFont,"Segoe UI",'
        'Helvetica,Arial,sans-serif')

# (text, baseline y, size, weight, colour key)
RUNS = [
    ("Dibakar Upadhyaya", 78, 46, 700, "ink"),
    ("Design, growth and operations", 124, 23, 400, "muted"),
    ("What I am: an artist. I build technology, and music is what led me to build it here.", 158, 23, 400, "muted"),
]


def width_of(text, size, weight):
    """Estimated rendered width in px.

    ponytail: naive per-character metric, no font file is parsed. It runs a few
    percent wide of a real sans stack, which is the safe direction for an
    overflow guard. Swap in fontTools if this ever needs tight typesetting.
    """
    per = 0.58 if weight >= 700 else 0.54
    return len(text) * size * per


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def build(theme):
    c = THEMES[theme]
    out = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
        f'viewBox="0 0 {W} {H}" role="img" '
        f'aria-label="Dibakar Upadhyaya. Design, growth and operations. What I am: an artist. I build technology, and music is what led me to build it here.">',
        f'<rect width="{W}" height="{H}" fill="{c["ground"]}"/>',
        f'<rect width="{BAR}" height="{H}" fill="{ACCENT}"/>',
    ]
    for text, y, size, weight, key in RUNS:
        out.append(
            f'<text x="{PAD_L}" y="{y}" fill="{c[key]}" font-family=\'{FONT}\' '
            f'font-size="{size}" font-weight="{weight}">{esc(text)}</text>'
        )
    out.append("</svg>")
    return "\n".join(out) + "\n"


def check():
    """The one runnable check. Fails loudly if anything here is broken."""
    # 1. Every run fits its container.
    for text, _, size, weight, _ in RUNS:
        w = width_of(text, size, weight)
        assert w <= BOX, f"{text!r} needs {w:.0f}px, container is {BOX}px"
    # 2. The pair genuinely differs. A copy would silently defeat dark mode.
    assert build("light") != build("dark"), "light and dark are identical"
    # 3. Everything parses as XML.
    for theme in THEMES:
        xml.dom.minidom.parseString(build(theme))


if __name__ == "__main__":
    check()
    here = pathlib.Path(__file__).parent
    for theme in THEMES:
        (here / f"banner-{theme}.svg").write_text(build(theme), encoding="utf-8")
        print(f"wrote banner-{theme}.svg")
    print("checks passed")
