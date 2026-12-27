"""Draws a cartoon portrait (SVG) for a star from the same hair style, colour and skin used for the Sim."""
import colorsys, random

HAIR = dict(K='#26222b', D='#43302c', B='#6b4630', L='#9a6a45', Y='#edca78', P='#ebe6dc', R='#b32a30', A='#8a3b26',
            O='#dd7a35', H='#ec6da2', V='#a98ad6', U='#2c4a96', T='#3bb5b3', G='#9a9ca6')
SKIN = ['#fbe0cd', '#f1c9a5', '#d9a47c', '#a86f4c', '#74482f']


def hsl(h, s, l):
    r, g, b = colorsys.hls_to_rgb(h % 360 / 360, l, s)
    return '#%02x%02x%02x' % tuple(round(c * 255) for c in (r, g, b))


def mix(a, b, t):
    pa, pb = ([int(c[i:i + 2], 16) for i in (1, 3, 5)] for c in (a, b))
    return '#%02x%02x%02x' % tuple(round(x + (y - x) * t) for x, y in zip(pa, pb))


TOP = 'M62,128 C52,44 96,26 128,26 C160,26 204,44 194,128 '
FRINGE = {   # lower edge of the front hair, drawn right to left
    'part': 'C190,96 160,84 128,56 C96,84 66,96 62,128 Z',
    'side': 'C192,98 178,82 154,60 C136,92 92,104 74,104 C68,110 64,118 62,128 Z',
    'bangs': 'C192,116 190,108 184,104 Q174,112 164,106 Q152,113 140,107 Q128,114 116,107 Q104,113 92,106 Q82,112 72,104 C66,110 64,118 62,128 Z',
    'swept': 'C192,112 188,100 180,92 Q164,112 138,104 Q112,114 84,102 Q74,104 70,110 C64,116 63,122 62,128 Z',
    'messy': 'C193,112 190,104 184,98 L176,112 L166,98 L154,115 L144,99 L130,116 L120,99 L106,114 L98,98 L84,112 L76,98 C66,106 63,118 62,128 Z',
    'high': 'C193,104 186,84 170,76 C148,68 108,68 86,76 C70,84 63,104 62,128 Z',
}
BACK = {
    'none': '',
    'nape': 'M64,110 C56,150 66,176 84,184 L172,184 C190,176 200,150 192,110 Z',
    'chin': 'M62,104 C48,150 54,184 70,190 Q90,196 100,184 L156,184 Q166,196 186,190 C202,184 208,150 194,104 Z',
    'shoulder': 'M62,104 C44,160 48,206 60,220 Q84,228 100,206 L156,206 Q172,228 196,220 C208,206 212,160 194,104 Z',
    'long': 'M62,100 C44,160 44,220 46,256 L210,256 C212,220 212,160 194,100 Z',
    'waves': 'M62,100 C36,130 58,156 42,180 C28,204 50,226 38,256 L218,256 C206,226 228,204 214,180 C198,156 220,130 194,100 Z',
    'locks': 'M62,104 C42,136 56,156 46,178 C42,198 58,208 72,212 L100,196 L156,196 L184,212 C198,208 214,198 210,178 C200,156 214,136 194,104 Z',
    'pony': 'M160,50 C226,30 244,110 226,170 C220,196 208,206 198,212 C206,170 200,110 160,70 Z',
    'pigtails': 'M66,96 C20,90 18,150 30,196 Q38,214 48,220 C58,180 62,140 78,112 Z M190,96 C236,90 238,150 226,196 Q218,214 208,220 C198,180 194,140 178,112 Z',
    'tail': 'M168,150 C210,150 208,196 190,214 C186,190 176,176 160,172 Z',
}
STYLE = dict(  # code: (back, fringe, CAS hair name)
    ls=('long', 'part', 'yfHair_LongStraight'), lb=('long', 'bangs', 'yfHair_LongStraightBangs'),
    lw=('waves', 'part', 'yfHair_LongWavy'), lc=('waves', 'side', 'yfHair_LongWavyClassic'),
    lp=('long', 'swept', 'yfHair_LongStyleBangsSwept'), ms=('shoulder', 'part', 'yfHair_MediumStraightParted'),
    mb=('locks', 'bangs', 'yfHair_MediumWavyBangs'), bo=('chin', 'side', 'yfHair_ShortBob'),
    px=('nape', 'swept', 'yfHair_ShortStraightPixie'), pt=('pony', 'bangs', 'yfHair_PonyTailBangs'),
    pg=('pigtails', 'bangs', 'yfHair_Pigtails'),
    mc=('nape', 'curly', 'ymHair_MediumCurly'), mp=('nape', 'part', 'ymHair_MediumPartedLeft'),
    ml=('chin', 'side', 'ymHair_MediumLong'), mw=('locks', 'part', 'ymHair_MediumLongWavy'),
    bm=('nape', 'messy', 'ymHair_ShortBangsMessy'), sn=('none', 'side', 'ymHair_ShortNeat'),
    ss=('none', 'high', 'ymHair_ShortSleek'), df=('nape', 'swept', 'ymHair_DreamyFlip'),
    cr=('none', 'crew', 'ymHair_ShortCrewCutSidePart'), sp=('none', 'spiky', 'ymHair_ShortSpikey'),
    py=('tail', 'high', 'ymHair_PonyTail'), bz=('none', 'buzz', 'ymHair_BuzzCut'))


def front_hair(kind, fill, line):
    path = lambda d, extra='': '<path d="%s" fill="%s" %s/>' % (d, fill, extra)
    if kind == 'curly':
        spots = [(70, 104, 17), (76, 82, 19), (90, 62, 21), (110, 48, 22), (134, 44, 22), (156, 54, 21), (174, 72, 20),
                 (184, 94, 18), (92, 88, 16), (112, 82, 17), (134, 82, 17), (156, 88, 16), (126, 62, 22)]
        out = ''.join('<circle cx="%d" cy="%d" r="%d" fill="%s"/>' % (x, y, r, fill) for x, y, r in spots)
        return out + ''.join('<path d="M%d,%d a%d,%d 0 0 1 %d,-4" fill="none" stroke="%s" stroke-width="2.5" stroke-linecap="round"/>'
                             % (x - 8, y, 9, 9, 15, line) for x, y, r in spots[1:8:2] + spots[8:12])
    if kind == 'spiky':
        return path('M64,120 C60,92 62,78 58,56 L82,56 L84,28 L108,42 L122,14 L138,40 L160,22 L166,48 L194,48 L190,78 '
                    'C194,92 194,106 192,120 C190,100 182,84 166,80 C146,74 110,74 90,80 C74,84 66,100 64,120 Z')
    if kind == 'crew':
        return path('M66,118 C58,60 92,36 128,34 C170,32 198,62 190,118 C188,98 184,86 174,80 C150,86 112,74 92,72 C76,82 70,98 66,118 Z')
    if kind == 'buzz':
        return path('M68,112 C62,62 96,46 128,46 C160,46 194,62 188,112 C186,94 178,82 164,78 C144,72 112,72 92,78 C78,82 70,94 68,112 Z', 'opacity="0.88"')
    shine = {'part': ('M118,48 C98,58 82,72 76,92', 'M140,48 C158,58 174,72 180,92'),
             'side': ('M144,54 C126,76 104,88 82,92', 'M162,52 C176,62 184,78 187,94'),
             'high': ('M100,44 C92,52 86,60 84,68', 'M128,36 L128,62', 'M156,44 C164,52 170,60 172,68')}.get(
        kind, ('M92,58 C84,70 82,82 82,94', 'M118,46 C112,62 110,80 110,96', 'M150,50 C156,64 156,80 154,96'))
    return path(TOP + FRINGE[kind]) + ''.join(
        '<path d="%s" fill="none" stroke="%s" stroke-width="3" stroke-linecap="round"/>' % (d, line) for d in shine)


def portrait(name, group, hue, gender, style, colour, skin_level):
    rng = random.Random(group + '/' + name)
    back, fringe, _ = STYLE[style]
    hair, skin = HAIR[colour], SKIN[skin_level]
    dark, line = mix(hair, '#1a1020', .28), mix(hair, '#ffffff', .30)
    shade, blush = mix(skin, '#a0503c', .28), mix(skin, '#ff5a6e', .42)
    outfit, trim = hsl(hue, .55, .42), hsl(hue + rng.choice((30, 160, 200)), .75, .72)
    iris = rng.choice(('#4a2c20', '#3a2420', '#5b3a26'))
    s = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 256 256" width="256" height="256">'
         '<defs><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="%s"/><stop offset="1" stop-color="%s"/>'
         '</linearGradient></defs><rect width="256" height="256" fill="url(#g)"/>' % (hsl(hue, .75, .86), hsl(hue + 25, .65, .68))]
    for _ in range(6):   # stage sparkles
        x, y, r = rng.choice((rng.randint(14, 48), rng.randint(208, 242))), rng.randint(14, 120), rng.randint(4, 9)
        s.append('<path d="M%d,%d Q%d,%d %d,%d Q%d,%d %d,%d Q%d,%d %d,%d Q%d,%d %d,%d Z" fill="#ffffff" opacity="0.8"/>' % (
            x, y - r, x, y, x + r, y, x, y, x, y + r, x, y, x - r, y, x, y, x, y - r))
    if BACK[back]:
        s.append('<path d="%s" fill="%s"/>' % (BACK[back], dark))
    # neck, outfit
    s.append('<path d="M108,166 L108,208 Q128,222 148,208 L148,166 Z" fill="%s"/>' % shade)
    s.append('<path d="M40,256 C44,216 78,206 106,200 Q128,220 150,200 C178,206 212,216 216,256 Z" fill="%s"/>' % outfit)
    look = rng.randrange(4)
    if look == 0:
        s.append('<path d="M106,200 L128,236 L150,200 L160,204 L128,254 L96,204 Z" fill="%s"/>' % trim)
    elif look == 1:
        s.append('<path d="M102,200 Q128,226 154,200 L158,208 Q128,238 98,208 Z" fill="%s"/>' % trim)
    elif look == 2:
        s.append('<path d="M128,214 L128,256" stroke="%s" stroke-width="5"/><circle cx="74" cy="232" r="7" fill="%s"/>' % (trim, trim))
    else:
        s.append('<path d="M62,214 L84,256 M194,214 L172,256" stroke="%s" stroke-width="9"/>' % trim)
    # ears, face
    for x in (68, 188):
        s.append('<ellipse cx="%d" cy="130" rx="10" ry="14" fill="%s"/>' % (x, mix(skin, shade, .5)))
    s.append('<path d="M68,112 C66,36 190,36 188,112 C190,150 160,184 128,186 C96,184 66,150 68,112 Z" fill="%s"/>' % skin)
    for x in (90, 166):
        s.append('<ellipse cx="%d" cy="152" rx="12" ry="7" fill="%s" opacity="0.65"/>' % (x, blush))
    # eyes, brows, nose, mouth
    wide, wink = rng.choice((9, 10, 11)), rng.random() < .10
    for side, x in ((-1, 102), (1, 154)):
        if wink and side == 1:
            s.append('<path d="M%d,134 Q%d,122 %d,134" fill="none" stroke="#2a1c22" stroke-width="4" stroke-linecap="round"/>' % (x - 12, x, x + 12))
        else:
            s.append('<ellipse cx="{0}" cy="132" rx="{1}" ry="13" fill="#ffffff"/><ellipse cx="{0}" cy="132" rx="{2}" ry="12" fill="{3}"/>'
                     '<ellipse cx="{0}" cy="134" rx="5" ry="7" fill="#17101a"/><circle cx="{4}" cy="127" r="3.6" fill="#ffffff"/>'
                     '<circle cx="{5}" cy="138" r="1.8" fill="#ffffff"/>'.format(x, wide + 2, wide - 1, iris, x - 3, x + 4))
            tip = x + side * (wide + (7 if gender == 'f' else 4))
            s.append('<path d="M%d,126 Q%d,114 %d,%d" fill="none" stroke="#2a1c22" stroke-width="%s" stroke-linecap="round"/>' % (
                x - side * (wide + 2), x, tip, 124 if gender == 'f' else 127, '4.5' if gender == 'f' else '3.5'))
        s.append('<path d="M%d,%d Q%d,%d %d,%d" fill="none" stroke="%s" stroke-width="%s" stroke-linecap="round"/>' % (
            x - 11, 110 - (side < 0), x, 104, x + 11, 110 - (side > 0), mix(hair, '#3a2a28', .55), '3' if gender == 'f' else '4.5'))
    s.append('<path d="M126,148 q3,3 5,0" fill="none" stroke="%s" stroke-width="2.5" stroke-linecap="round"/>' % shade)
    lip = mix(skin, '#c2334d', .62)
    s.append(('<path d="M115,161 Q128,173 141,161" fill="none" stroke="%s" stroke-width="4" stroke-linecap="round"/>' % lip,
              '<path d="M114,159 Q128,164 142,159 Q138,175 128,175 Q118,175 114,159 Z" fill="#8e2a3c"/><path d="M119,162 Q128,165 137,162 L136,165 Q128,167 120,165 Z" fill="#fff"/>',
              '<path d="M119,163 Q124,168 128,164 Q132,168 137,163" fill="none" stroke="%s" stroke-width="4" stroke-linecap="round"/>' % lip)[rng.randrange(3)])
    s.append(front_hair(fringe, hair, line))
    # one accessory
    extra = rng.randrange(5)
    if extra == 0:
        s.append('<path d="M186,136 Q184,168 152,172" fill="none" stroke="#2b2b33" stroke-width="3.5"/><circle cx="150" cy="172" r="5" fill="#2b2b33"/>')
    elif extra == 1:
        s.append('<circle cx="66" cy="146" r="4" fill="#f4d774"/><circle cx="190" cy="146" r="4" fill="#f4d774"/>')
    elif extra == 2 and gender == 'f':
        s.append('<path d="M168,78 l14,-8 l-2,15 l10,8 l-15,2 l-6,12 l-5,-13 l-13,-3 l10,-7 Z" fill="%s"/>' % trim)
    s.append('</svg>')
    return ''.join(s)
