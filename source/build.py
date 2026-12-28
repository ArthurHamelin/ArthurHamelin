"""Draws the pictures of the profile README from the shapes of the brand kit of the Portfolio repository.

Usage: python3 source/build.py <Portfolio folder> <chewy.woff2> <figtree-500.woff2>
Needs fonttools, brotli, pyyaml, segno and pillow. Texts are outlines, so the SVG files need no font installed.
"""
import re
import sys
import tempfile
from pathlib import Path

from PIL import Image

PORTFOLIO = Path(sys.argv[1]).resolve()
IMAGES = Path(__file__).resolve().parents[1] / 'images'

# The kit is a script: it reads its arguments, and draws itself in a folder that is thrown away.
kit = {'__file__': str(PORTFOLIO / 'assets/brand/build.py'), '__name__': 'kit'}
with tempfile.TemporaryDirectory() as folder:
    sys.argv = ['build.py', sys.argv[2], sys.argv[3], folder]
    exec(Path(kit['__file__']).read_text(encoding='utf-8'), kit)

DAY, NIGHT, ROWS, text = kit['DAY'], kit['NIGHT'], kit['ROWS'], kit['text']
THEMES = {'light': DAY, 'dark': NIGHT}

BANNER = {
    'fr': ('Arthur Hamelin', 'Chef de projet IT à Nantes'),
    'en': ('Arthur Hamelin', 'IT project manager in Nantes'),
}
BUTTONS = {
    'fr': {'site': 'Voir mon site', 'linkedin': 'LinkedIn', 'mail': 'M’écrire'},
    'en': {'site': 'Visit my site', 'linkedin': 'LinkedIn', 'mail': 'Email me'},
}
# One line of flags each: the key in the drawing of the marks, then the name under the flag.
TOOLS = (
    (('typescript', 'TypeScript'), ('nuxt', 'Nuxt'), ('vue', 'Vue.js'), ('adonisjs', 'AdonisJS'), ('symfony', 'Symfony'), ('python', 'Python')),
    (('postgresql', 'PostgreSQL'), ('docker', 'Docker'), ('gitlab-ci', 'GitLab CI'), ('aws', 'AWS'), ('rust', 'Rust'), ('raspberry-pi', 'Raspberry Pi')),
)
# Screenshots of the site, at the width of half a README on a sharp screen.
SHOTS = {'ecran-cnc': 'ecran-cnc/machining.webp', 'cashba': 'cashba/desktop-home.webp', 'setai': 'setai/music-analysis.webp'}


def animations():
    """The movements of the banner. A visitor who asked for less motion gets the still picture."""
    rows = ''.join(
        # Two waves make one period, as every other crest wears foam; the front of the sea goes faster than the back.
        f'@keyframes row{index}{{to{{transform:translateX({-4 * row[2]}px)}}}}.row{index}{{animation:row{index} {52 - index * 7}s linear infinite}}'
        for index, row in enumerate(ROWS))
    return ('<style>' + rows
            + '@keyframes sail{0%,100%{transform:translateY(-1.5px) rotate(-2.2deg)}50%{transform:translateY(2px) rotate(1.4deg)}}'
            + '@keyframes float{0%,100%{transform:translateY(1.5px) rotate(3deg)}50%{transform:translateY(-1.5px) rotate(-3deg)}}'
            + '@keyframes drift{0%,100%{transform:translateX(0)}50%{transform:translateX(16px)}}'
            + '@keyframes glow{0%,100%{opacity:1}50%{opacity:.35}}'
            + '.sail,.float{transform-box:fill-box;transform-origin:50% 90%}'
            + '.sail{animation:sail 6s ease-in-out infinite}.float{animation:float 4.5s ease-in-out infinite}'
            + '.drift{animation:drift 40s ease-in-out infinite}.glow{animation:glow 5s ease-in-out infinite}'
            + '@media (prefers-reduced-motion:reduce){*{animation:none!important}}</style>')


def moving(name, drawing):
    """Wraps a drawing in the group that carries a movement."""
    return f'<g class="{name}">{drawing}</g>'


def banner(theme, name, role):
    """1280 x 440: his name in the sky, the boat, the buoy and the lighthouse of the site's scene."""
    width, height, horizon, scale = 800, 275, 158, 1.6
    light = kit['lighthouse'](theme, 726, 144, .92)
    # Only the light moves: the beam by night, the rays by day.
    beam = r'(<path d="M0 -84[^>]*/>)' if theme is NIGHT else r'(<path d="M8\.7 -86\.4[^>]*/>)'
    light = re.sub(beam, lambda found: moving('glow', found[1]), light, count=1)
    afloat = {2: moving('sail', kit['boat'](theme, 580, 204, 1.12)), 3: moving('float', kit['buoy'](theme, 330, 236, .8))}
    sky = (kit['star'](theme, 474, 42, 15) + moving('drift', kit['cloud'](theme, 62, 32, .6) + kit['cloud'](theme, 655, 40, .7))
           + kit['isle'](theme, 350, 157, 170, 17, 'isle1') + kit['isle'](theme, 610, 157, 230, 24, 'isle2', True) + light
           + kit['birds'](theme, (452, 92), (474, 104))
           + text(name, 60, 102, 58, theme['ink']) + text(role, 61, 134, 25, theme['soft']))
    # The rows move left by one period, so they are drawn that much longer.
    sea = ''.join(moving(f'row{row}', kit['wave'](theme, row, width + 4 * ROWS[row][2], height, horizon)) + afloat.get(row, '') for row in range(5))
    empty = kit['scene'](theme, width * scale, height * scale, horizon, scale, '@', quiet=(40, 55, 480, 158))
    # The kit draws a still sea after the sky: the moving one takes its place.
    head = empty.split('@')[0].replace('width="1280.0" height="440.0"', 'width="1280" height="440"')
    title = f'{name}, {role}'
    return head.replace('<linearGradient', f'<title>{title}</title>{animations()}<clipPath id="frame"><rect width="{width}" height="{height}" rx="10"/></clipPath><g clip-path="url(#frame)"><linearGradient', 1) + sky + sea + '</g></svg>'


def marks():
    """The marks of the tools drawn for the site, by key; they stand one under the other, every 32 units."""
    keys = re.findall(r"'([\w-]+)'", (PORTFOLIO / 'app/utils/drawings/skillMarks.ts').read_text(encoding='utf-8'))
    drawing = (PORTFOLIO / 'app/assets/drawings/skill-marks.svg').read_text(encoding='utf-8')
    groups = re.split(r'<g transform="translate\(0 \d+\)">', drawing)[1:]
    return {key: group.replace('</svg>', '').strip().removesuffix('</g>') for key, group in zip(keys, groups)}


def flags(theme):
    """The tools as the flags a boat wears on a feast day: two ropes, six flags each."""
    width, line_height, drawings = 1200, 214, marks()
    colours = (theme['sail'], '#ffc233', '#ffffff' if theme is NIGHT else '#cfe8fb')
    parts = []
    for line, tools in enumerate(TOOLS):
        top = 14 + line * line_height
        parts.append(f'<path d="M0 {top}Q{width / 2} {top + 64} {width} {top}" fill="none" stroke="{theme["near"]}" stroke-width="4" stroke-linecap="round"/>')
        for index, (key, label) in enumerate(tools):
            centre = 100 + index * 200
            along = centre / width
            rope = top + 2 * along * (1 - along) * 64
            tilt = (1 - 2 * along) * 6
            colour = colours[(index + line) % 3]
            parts.append(f'<g transform="translate({centre} {rope:.1f}) rotate({tilt:.1f})"><path d="M-54 0H54V84L0 112L-54 84Z" fill="{colour}"/>'
                         f'<g transform="translate(-27 18) scale(2.25)" color="#0f172b">{drawings[key]}</g></g>')
            parts.append(text(label, centre - tilt * .8, rope + 146, 32, theme['ink'], 'middle'))
    names = ', '.join(label for tools in TOOLS for _, label in tools)
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{line_height * 2 + 4}" viewBox="0 0 {width} {line_height * 2 + 4}"><title>{names}</title>{"".join(parts)}</svg>'


def button(label, main):
    """A button of the site; the main one is filled. It reads on a light page and on a dark one."""
    glyphs, characters, metrics = kit['CHEWY'].getGlyphSet(), kit['CHEWY'].getBestCmap(), kit['CHEWY']['hmtx']
    width = round(sum(metrics[characters[ord(letter)]][0] for letter in label) / kit['CHEWY']['head'].unitsPerEm * 22) + 48
    fill, ink = ('#00a6f4', '#0f172b') if main else ('#0f172b', '#ffffff')
    edge = '' if main else ' stroke="#62748e" stroke-width="1.5"'
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="46" viewBox="0 0 {width} 46"><title>{label}</title>'
            f'<rect x="1" y="1" width="{width - 2}" height="44" rx="12" fill="{fill}"{edge}/>{text(label, width / 2, 31, 22, ink, "middle")}</svg>')


def main():
    """Writes every picture of the README."""
    IMAGES.mkdir(exist_ok=True)
    for theme_name, theme in THEMES.items():
        for lang, (name, role) in BANNER.items():
            (IMAGES / f'banner-{lang}-{theme_name}.svg').write_text(banner(theme, name, role), encoding='utf-8')
        (IMAGES / f'tools-{theme_name}.svg').write_text(flags(theme), encoding='utf-8')
    for lang, labels in BUTTONS.items():
        for key, label in labels.items():
            (IMAGES / f'button-{key}-{lang}.svg').write_text(button(label, key == 'site'), encoding='utf-8')
    for name, path in SHOTS.items():
        with Image.open(PORTFOLIO / 'public/projects' / path) as shot:
            shot.resize((960, 600), Image.LANCZOS).save(IMAGES / f'project-{name}.webp', quality=84)


main()
