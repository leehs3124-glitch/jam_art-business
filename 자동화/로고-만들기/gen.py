import math, os, sys
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen

F = '/tmp/fonts/'
_fonts = {}
def font(name):
    if name not in _fonts:
        f = TTFont(F + name)
        _fonts[name] = (f, f.getGlyphSet(), f.getBestCmap(), f['head'].unitsPerEm)
    return _fonts[name]

def measure(name, text, size, track=0):
    f, gs, cmap, upm = font(name)
    s = size / upm
    w = 0
    for i, ch in enumerate(text):
        w += gs[cmap[ord(ch)]].width * s
        if i < len(text) - 1:
            w += track
    return w

def text(name, txt, x, y, size, fill, track=0, anchor='middle'):
    """Text converted to outline paths (no font needed to view)."""
    f, gs, cmap, upm = font(name)
    s = size / upm
    w = measure(name, txt, size, track)
    if anchor == 'middle': x -= w / 2
    elif anchor == 'end': x -= w
    pen = SVGPathPen(gs)
    cx = x
    for ch in txt:
        g = gs[cmap[ord(ch)]]
        tp = TransformPen(pen, (s, 0, 0, -s, cx, y))
        g.draw(tp)
        cx += g.width * s + track
    return f'<path fill="{fill}" d="{pen.getCommands()}"/>'

def arc_text(name, txt, cx, cy, r, size, fill, track=0, top=True):
    """Glyphs placed along a circle (top: reads clockwise over the top; bottom: reads left-to-right under)."""
    f, gs, cmap, upm = font(name)
    s = size / upm
    total = measure(name, txt, size, track)
    ang_total = total / r
    out = []
    pos = 0
    for ch in txt:
        g = gs[cmap[ord(ch)]]
        gw = g.width * s
        mid = pos + gw / 2
        if top:
            a = -math.pi / 2 - ang_total / 2 + mid / r
            px, py = cx + r * math.cos(a), cy + r * math.sin(a)
            rot = math.degrees(a) + 90
        else:
            a = math.pi / 2 + ang_total / 2 - mid / r
            px, py = cx + r * math.cos(a), cy + r * math.sin(a)
            rot = math.degrees(a) - 90
        pen = SVGPathPen(gs)
        g.draw(TransformPen(pen, (s, 0, 0, -s, -gw / 2, 0)))
        if top:
            out.append(f'<path transform="translate({px:.2f} {py:.2f}) rotate({rot:.2f})" d="{pen.getCommands()}"/>')
        else:
            # baseline sits outside → shift glyph so cap-height hangs toward centre
            out.append(f'<path transform="translate({px:.2f} {py:.2f}) rotate({rot:.2f}) translate(0 {size*0.68:.2f})" d="{pen.getCommands()}"/>')
        pos += gw + track
    return f'<g fill="{fill}">' + ''.join(out) + '</g>'

def svg(w, h, body, bg=None):
    b = f'<rect width="{w}" height="{h}" fill="{bg}"/>' if bg else ''
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{b}{body}</svg>'

KO_B = 'GowunBatang-Bold.ttf'
KO_R = 'GowunBatang-Regular.ttf'
KO_D = 'GowunDodum-Regular.ttf'
MJ = 'NanumMyeongjo-Bold.ttf'
CG = 'Cormorant-SemiBold.ttf'
JL = 'Jost-Light.ttf'
JR = 'Jost-Regular.ttf'
JM = 'Jost-Medium.ttf'

# ---------------------------------------------------------------- 1. 잼 한 방울
def logo1(p):
    # drop: point on top, round bottom. Left half lighter = folded paper.
    cx, top, r, cy = 200, 52, 72, 172
    # tangent construction for a smooth teardrop
    d = (f'M{cx} {top} C{cx+22} {top+40} {cx+r} {cy-58} {cx+r} {cy} '
         f'A{r} {r} 0 0 1 {cx-r} {cy} C{cx-r} {cy-58} {cx-22} {top+40} {cx} {top} Z')
    right = f'<path d="{d}" fill="{p["main"]}"/>'
    clip = f'<clipPath id="l1c"><rect x="0" y="0" width="{cx}" height="400"/></clipPath>'
    left = f'<path d="{d}" fill="{p["sub"]}" clip-path="url(#l1c)"/>'
    shine = f'<circle cx="{cx+34}" cy="{cy+6}" r="9" fill="{p["bg_hint"]}" opacity=".9"/>'
    t1 = text(KO_B, '잼아트공방', 200, 316, 46, p['ink'], track=4)
    t2 = text(CG, 'JAM ART ATELIER', 200, 352, 17, p['sub_text'], track=6.5)
    return svg(400, 400, f'<defs>{clip}</defs>{right}{left}{t1}{t2}')

P1 = dict(light=dict(main='#8C2F45', sub='#C66B78', bg_hint='#F7EEE8', ink='#2E2326', sub_text='#8C2F45'),
          dark=dict(main='#C66B78', sub='#E7A9B0', bg_hint='#2E2326', ink='#F7EEE8', sub_text='#E7A9B0'))

# ---------------------------------------------------------------- 2. 접힌 종이
def logo2(p):
    # square sheet, top-right corner folded inward
    x, y, s, f = 40, 60, 120, 46
    sheet = f'<path d="M{x} {y} H{x+s-f} L{x+s} {y+f} V{y+s} H{x} Z" fill="{p["main"]}"/>'
    flap = f'<path d="M{x+s-f} {y} L{x+s-f} {y+f} L{x+s} {y+f} Z" fill="{p["sub"]}"/>'
    # a small "j" cut-out dot+stroke made of negative space? keep simple: a thin crease line
    crease = f'<path d="M{x} {y+s} L{x+s-f} {y+f}" stroke="{p["crease"]}" stroke-width="2.5" opacity=".55"/>'
    t1 = text(KO_B, '잼아트공방', 190, 128, 50, p['ink'], track=3, anchor='start')
    t2 = text(JM, 'JAM ART STUDIO', 192, 166, 15.5, p['sub_text'], track=5.2, anchor='start')
    return svg(480, 240, f'{sheet}{flap}{crease}{t1}{t2}')

P2 = dict(light=dict(main='#C0643F', sub='#E9B48F', crease='#7A3A20', ink='#2F2A26', sub_text='#8A7F72'),
          dark=dict(main='#D98260', sub='#F1CDB2', crease='#7A3A20', ink='#F4EDE4', sub_text='#C9BBA9'))

# ---------------------------------------------------------------- 3. 바느질 엠블럼
def logo3(p):
    c, R = 200, 168
    ring = f'<circle cx="{c}" cy="{c}" r="{R}" fill="none" stroke="{p["main"]}" stroke-width="5"/>'
    stitch = f'<circle cx="{c}" cy="{c}" r="{R-62}" fill="none" stroke="{p["accent"]}" stroke-width="3" stroke-dasharray="9 7" stroke-linecap="round"/>'
    inner = f'<circle cx="{c}" cy="{c}" r="{R-50}" fill="none" stroke="{p["main"]}" stroke-width="1.6"/>'
    top = arc_text(CG, 'JAM ART ATELIER', c, c, R - 34, 25, p['main'], track=5, top=True)
    bot = arc_text(CG, 'HANDMADE CRAFT KIT', c, c, R - 34, 17, p['main'], track=4.2, top=False)
    dots = ''.join(f'<circle cx="{c + (R-28)*math.cos(math.radians(a)):.2f}" cy="{c + (R-28)*math.sin(math.radians(a)):.2f}" r="3.2" fill="{p["accent"]}"/>' for a in (180, 0))
    big = text(KO_B, '잼', c, c + 28, 92, p['main'])
    small = text(KO_B, '아트공방', c, c + 62, 19, p['main'], track=3)
    return svg(400, 400, f'{ring}{inner}{stitch}{top}{bot}{dots}{big}{small}')

P3 = dict(light=dict(main='#24364F', accent='#C9973B'),
          dark=dict(main='#EDE6D6', accent='#D9AE5A'))

# ---------------------------------------------------------------- 4. 도장
def logo4(p):
    # seal with slightly irregular edge (hand-carved feel)
    seal = ('M34 58 Q33 40 52 38 L138 36 Q156 36 157 54 L159 142 Q159 160 141 161 '
            'L55 163 Q36 163 35 145 Z')
    s = f'<path d="{seal}" fill="{p["seal"]}"/>'
    g = text(MJ, '잼', 96, 136, 96, p['seal_ink'])
    t1 = text(MJ, '잼아트공방', 186, 108, 48, p['ink'], track=2, anchor='start')
    rule = f'<rect x="188" y="124" width="232" height="1.5" fill="{p["ink"]}" opacity=".35"/>'
    t2 = text(CG, 'JAM ART ATELIER', 188, 156, 18, p['ink'], track=6.4, anchor='start')
    return svg(460, 200, f'{s}{g}{t1}{rule}{t2}')

P4 = dict(light=dict(seal='#B23A2E', seal_ink='#FBF6EF', ink='#1F1D1B'),
          dark=dict(seal='#C9483A', seal_ink='#FBF6EF', ink='#F3ECE2'))

# ---------------------------------------------------------------- 5. 잼 병 라인
def logo5(p):
    sw = 4
    lid = f'<rect x="164" y="54" width="72" height="20" rx="4" fill="none" stroke="{p["line"]}" stroke-width="{sw}"/>'
    body = (f'<path d="M172 74 V86 Q150 92 150 116 V182 Q150 202 170 202 H230 Q250 202 250 182 V116 Q250 92 228 86 V74" '
            f'fill="none" stroke="{p["line"]}" stroke-width="{sw}" stroke-linejoin="round"/>')
    jam = (f'<clipPath id="l5c"><path d="M152 116 V182 Q152 200 170 200 H230 Q248 200 248 182 V116 Z"/></clipPath>'
           f'<path clip-path="url(#l5c)" d="M140 150 Q165 138 190 150 T240 150 T290 150 V220 H140 Z" fill="{p["fill"]}"/>')
    # paintbrush leaning out of the jar
    brush = (f'<g transform="rotate(18 214 70)">'
             f'<rect x="210" y="22" width="8" height="112" rx="4" fill="{p["line"]}"/>'
             f'<path d="M207 134 H221 L219 152 Q214 166 209 152 Z" fill="{p["fill"]}"/></g>')
    t1 = text(JL, 'jam art', 200, 278, 52, p['ink'], track=6)
    t2 = text(KO_D, '잼아트공방', 200, 318, 21, p['sub_text'], track=7)
    return svg(400, 360, f'<defs></defs>{jam}{body}{lid}{brush}{t1}{t2}')

P5 = dict(light=dict(line='#4E5B43', fill='#E0955A', ink='#2B2E27', sub_text='#6D7763'),
          dark=dict(line='#C7D1B8', fill='#EBA36B', ink='#F1F0E8', sub_text='#B5BFA7'))

LOGOS = [
    ('1-잼한방울', logo1, P1),
    ('2-접힌종이', logo2, P2),
    ('3-바느질엠블럼', logo3, P3),
    ('4-도장', logo4, P4),
    ('5-잼병과붓', logo5, P5),
]

if __name__ == '__main__':
    out = sys.argv[1]
    os.makedirs(out, exist_ok=True)
    for name, fn, pal in LOGOS:
        for mode in ('light', 'dark'):
            suffix = '' if mode == 'light' else '_어두운배경용'
            with open(f'{out}/{name}{suffix}.svg', 'w') as fh:
                fh.write(fn(pal[mode]))
    print('done')
