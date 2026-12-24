# /// script
# dependencies = ["pillow"]
# ///
"""Builds the profile cards. Edit ROWS, then: uv run build_card.py avatar.png"""
import sys
from colorsys import hls_to_rgb, rgb_to_hls
from html import escape
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance

ROWS = [
    ("", "minh@hue"),
    ("Role", "Software Engineer"),
    ("Location", "Hue, Vietnam"),
    ("Building since", "2021"),
    ("", "Stack"),
    ("Languages", "Python, TypeScript, JavaScript, PHP"),
    ("Web", "Next.js, Node.js"),
    ("AI", "LLMs, MCP, agents, LangChain, guardrails"),
    ("ML", "NLP, neural nets, recommender systems"),
    ("Platforms", "Docker, Salesforce"),
    ("Accessibility", "WCAG 2.1 AA, screen reader testing"),
    ("", "Credentials"),
    ("Degree", "Bachelor's, Software Engineering"),
    ("Certified", "Salesforce Administrator"),
    ("", "Off the clock"),
    ("Hobby", "Yu-Gi-Oh! TCG"),
]
THEMES = {
    "dark": dict(bg="#161b22", key="#f0a35e", text="#e6edf3", dim="#6e7681", head="#f78da7", fur=(0.16, 0.95)),
    "light": dict(bg="#f6f8fa", key="#954a0b", text="#1f2328", dim="#afb8c1", head="#b02a55", fur=(0.10, 0.70)),
}
COLS, LINES, CW, LH = 64, 47, 3.9, 6.76
FONT = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, 'Liberation Mono', monospace"


def art(path):
    """Avatar -> rows of (glyph, rgb); the plain background becomes spaces."""
    im = Image.open(path).convert("RGB").resize((460, 460))
    for xy in ((5, 5), (100, 5), (440, 5), (5, 300)):
        ImageDraw.floodfill(im, xy, (0, 255, 0), thresh=24)
    im = im.crop((165, 5, 420, 330))
    mask = Image.new("L", im.size, 255)
    for y in range(im.height):
        for x in range(im.width):
            if im.getpixel((x, y)) == (0, 255, 0):
                mask.putpixel((x, y), 0)
                im.putpixel((x, y), (255, 255, 255))
    m = mask.resize((COLS, LINES), Image.BOX)
    small = ImageEnhance.Color(im.resize((COLS, LINES), Image.LANCZOS)).enhance(1.35)
    small = ImageEnhance.Contrast(small).enhance(1.15)
    small = small.quantize(32, method=Image.Quantize.MAXCOVERAGE, kmeans=4).convert("RGB")
    ramp = "@%#W8&MXo"
    return [[(ramp[sum(small.getpixel((x, y))) * 9 // 766], small.getpixel((x, y)))
             if m.getpixel((x, y)) >= 110 else (" ", None)
             for x in range(COLS)] for y in range(LINES)]


def tint(rgb, fur):
    """Squeeze lightness into the theme's range so fur shows on either background."""
    h, l, s = rgb_to_hls(*(c / 255 for c in rgb))
    lo, hi = fur
    return "#" + "".join(f"{round(c * 255):02x}" for c in hls_to_rgb(h, lo + l * (hi - lo), s))


def art_svg(grid, x0, y0, t):
    out = []
    for i, row in enumerate(grid):
        x = 0
        while x < COLS:
            rgb, start = row[x][1], x
            while x < COLS and row[x][1] == rgb:
                x += 1
            if rgb:  # textLength keeps the drawing aligned in any monospace font
                s = escape("".join(g for g, _ in row[start:x]))
                out.append(f'<text x="{x0 + start * CW:.1f}" y="{y0 + i * LH:.1f}" fill="{tint(rgb, t["fur"])}" '
                           f'textLength="{(x - start) * CW:.1f}" lengthAdjust="spacingAndGlyphs">{s}</text>')
    return f'<g font-size="7.1" font-weight="700">{"".join(out)}</g>'


def card(grid, t):
    W, pad, ch = 840, 28, 7.8  # ch: approximate character width at 12.75px
    x0, x1 = 318, W - pad
    out, y = [], 38
    for n, (k, v) in enumerate(ROWS):
        if not k:
            y += 10 if n else 0
            w = len(v) * 8.2 + 12
            out.append(f'<text x="{x0}" y="{y}" fill="{t["head"]}" font-weight="700">{escape(v)}</text>'
                       f'<path d="M{x0 + w:.0f} {y - 4}H{x1}" stroke="{t["dim"]}"/>')
            if not n:
                out.append(f'<rect class="c" x="{x0 + w - 10:.0f}" y="{y - 11}" width="7" height="14" fill="{t["head"]}"/>')
        else:
            a, b = x0 + len(k) * ch + 10, x1 - len(v) * ch - 10
            out.append(f'<text x="{x0}" y="{y}" fill="{t["key"]}">{k}</text>'
                       f'<path d="M{a:.0f} {y - 4}H{b:.0f}" stroke="{t["dim"]}" stroke-width="1.5" stroke-dasharray="1.5 7"/>'
                       f'<text x="{x1}" y="{y}" fill="{t["text"]}" text-anchor="end">{escape(v)}</text>')
        y += 21
    H = y - 21 + 26
    # The cursor blinks for under 5 seconds and respects reduced motion (WCAG 2.2.2).
    css = ("@media (prefers-reduced-motion:no-preference){.c{animation:b 1.1s steps(1) 4}}"
           "@keyframes b{50%{opacity:0}}")
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="{FONT}" font-size="12.75">'
            f'<style>{css}</style><rect width="{W}" height="{H}" rx="12" fill="{t["bg"]}"/>'
            f'{art_svg(grid, pad, (H - LINES * LH) / 2 + 6, t)}{"".join(out)}</svg>\n')


if __name__ == "__main__":
    grid = art(sys.argv[1])
    out = Path(__file__).parent / "assets"
    out.mkdir(exist_ok=True)
    for name, t in THEMES.items():
        (out / f"card-{name}.svg").write_text(card(grid, t))
