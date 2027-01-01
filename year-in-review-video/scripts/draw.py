"""Drawing kit: palette, text that always fits, one function per card type, one function per small picture."""
import math, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from styles import NOW

W, H, S = 1080, 1350, 2
HERE = os.path.dirname(os.path.abspath(__file__))
PAL = dict(paper=(246,245,251), ink=(9,12,39), main=(0,68,255), soft=(205,199,255), second=(102,88,232))
NOTES = []                       # things the layout had to shrink; lint prints them
MONTHS = 'January February March April May June July August September October November December'.split()

def hexrgb(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))
def ease(x): x = min(1, max(0, x)); return 1-(1-x)**4
def smooth(x): x = min(1, max(0, x)); return x*x*(3-2*x)
def mix(a, b, q): q = min(1, max(0, q)); return tuple(int(u+(v-u)*q) for u, v in zip(a, b))
def dark(c): return .299*c[0]+.587*c[1]+.114*c[2] < 150

_f = {}
def _fallback(text):
    """A font that has the glyphs, when Inter does not (Chinese, Japanese, Korean, Arabic, ...)."""
    bad = [ch for ch in text if ord(ch) > 0x24F and not 0x2000 <= ord(ch) <= 0x22FF]
    if not bad: return None
    r = subprocess.run(['fc-match', '-f', '%{file}|%{index}', f':charset={ord(bad[0]):x}:style=Bold'], capture_output=True, text=True).stdout
    return r.split('|') if '|' in r else None
def font(size, style='SemiBold', text=''):
    fb = _fallback(text); name = NOW['fonts'][['Medium', 'SemiBold', 'Bold'].index(style)]
    if not fb and name[:5] != 'Inter' and any(0xFF < ord(ch) < 0x2000 or ch in '→←′″' for ch in text): name = f'InterDisplay-{style}.otf'      # the smaller font files hold Western European letters only
    key = (round(size), name, tuple(fb) if fb else None)
    if key not in _f:
        _f[key] = ImageFont.truetype(fb[0], round(size*S), index=int(fb[1]) & 0xffff) if fb else \
                  ImageFont.truetype(os.path.join(HERE, '..', 'assets', 'fonts', name), round(size*S))
    return _f[key]
def width(t, size, style='SemiBold'): return font(size, style, t).getlength(t)/S
def fit(t, size, maxw, style='SemiBold', floor=.7):
    z = size
    while width(t, z, style) > maxw and z > 12: z -= max(1, z*.02)
    if z < size*floor and t not in [n[0] for n in NOTES]: NOTES.append((t, z/size))
    return z

class Pen:
    """u = seconds since the card appeared."""
    def __init__(s, bg, u):
        s.im = Image.new('RGB', (W*S, H*S), bg); s.d = ImageDraw.Draw(s.im); s.bg, s.u = bg, u
        s.fg = PAL['paper'] if dark(bg) else PAL['ink']
        s.ac = PAL['soft'] if dark(bg) else PAL['main'] if bg != PAL['main'] else PAL['ink']
    def step(s, i=0, n=1, start=.1, spread=.9, each=.35): return ease((s.u-start-spread*i/max(1, n))/each)
    def text(s, x, y, t, size, color=None, style='SemiBold', anchor='ls', q=1, rise=24, maxw=None):
        if q <= 0 or not t: return
        if maxw: size = fit(t, size, maxw, style)
        s.d.text((x*S, (y+rise*(1-q))*S), t, font=font(size, style, t), fill=mix(s.bg, color or s.fg, q), anchor=anchor)
    def rect(s, x0, y0, x1, y1, c=None, r=0):
        if x1-x0 > .5 and y1-y0 > .5: s.d.rounded_rectangle([v*S for v in (x0, y0, x1, y1)], radius=min(r, (x1-x0)/2, (y1-y0)/2)*S, fill=c or s.fg)
    def dot(s, x, y, r, c=None):
        if r > .3: s.d.ellipse([v*S for v in (x-r, y-r, x+r, y+r)], fill=c or s.fg)
    def line(s, pts, w=7, c=None):
        if len(pts) < 2: return
        s.d.line([(x*S, y*S) for x, y in pts], fill=c or s.fg, width=int(w*S), joint='curve')
        for x, y in (pts[0], pts[-1]): s.dot(x, y, w/2, c)
    def poly(s, pts, c=None): s.d.polygon([(x*S, y*S) for x, y in pts], fill=c or s.fg)
    def rule(s, y, q=1): s.rect(72, y, 72+936*q, y+3, mix(s.bg, s.fg, .38))
    def page(s, x, y, w, c=None, n=3):
        if w < 2: return
        h = w*1.3; s.rect(x, y, x+w, y+h, c, w*.08)
        for j in range(n): yy = y+h*(.26+.2*j); s.rect(x+w*.18, yy, x+w*(.82 if j < n-1 else .55), yy+max(1.2, h*.055), s.bg)
    def person(s, x, y, h, c=None):
        if h < 2: return
        s.dot(x, y-h*.8, h*.19, c); w = h*.3; s.d.pieslice([v*S for v in (x-w, y-h*.55, x+w, y+h*.55)], 180, 360, fill=c or s.fg)

# ---- pictures: each one counts or shows the thing on the card. Area: x 76-1004, y 165-760 ------------------
def _grid(n, w=928, h=590, ratio=1.0):
    cols = max(1, min(n, math.ceil(math.sqrt(n*w/h*ratio)))); rows = math.ceil(n/cols)
    return cols, rows, min(w/cols, h/rows/(1/ratio if ratio < 1 else 1))
def pic_dots(p, a):
    """n dots, the first `hit` of them highlighted: sign-ups against seats, applicants against places."""
    n, hit = int(a['n']), int(a.get('hit', 0)); k = min(n, 1400); hit = round(hit*k/n); c, r, s = _grid(k); q = ease((p.u-1.1)/.5) if hit else 0
    for i in range(k):
        y, x = divmod(i, c); g = 1 if p.u > 1 else p.step(i, k, .05, .75, .2); on = i < hit
        p.dot(76+(x+.5)*s, 170+(y+.5)*s, s*.34*g, mix(p.fg, p.ac, q) if on else mix(p.fg, mix(p.bg, p.fg, .42), q))
def _each(p, n, fn, ratio=1.0, maxs=190):
    c, r, s = _grid(n, ratio=ratio); s = min(s, maxs); ox = 76; oy = 170
    for i in range(n): y, x = divmod(i, c); fn(ox+x*s, oy+y*s/ratio, s, p.step(i, n, .1, .9))
def pic_pages(p, a): _each(p, int(a['n']), lambda x, y, s, q: p.page(x, y, s*.72*q), .77, 200)
def pic_people(p, a): _each(p, int(a['n']), lambda x, y, s, q: p.person(x+s*.45, y+s*.95, s*.95*q), 1, 210)
def pic_buildings(p, a):
    rg = np.random.default_rng(3)
    def f(x, y, s, q):
        h = s*(.55+.35*rg.random())*q; w = s*.7; p.rect(x, y+s*.92-h, x+w, y+s*.92, None, 3)
        if q > .9:
            for i in range(int(h/(s*.2))):
                for j in range(3): p.rect(x+w*(.16+.26*j), y+s*.92-h+s*(.08+.19*i), x+w*(.30+.26*j), y+s*.92-h+s*(.17+.19*i), p.bg)
    _each(p, int(a['n']), f, 1, 230)
def pic_checks(p, a):
    def f(x, y, s, q):
        r = s*.42*q; cx, cy = x+s*.5, y+s*.5; p.dot(cx, cy, r, p.ac)
        if q > .9: p.line([(cx-r*.42, cy+r*.03), (cx-r*.1, cy+r*.35), (cx+r*.48, cy-r*.32)], max(3, r*.13), p.bg)
    _each(p, int(a['n']), f, 1, 420)
def pic_bars(p, a):
    v = a['values']; m = max(v); w = 928/len(v); lab = a.get('labels') or ['']*len(v)
    for i, x in enumerate(v):
        q = p.step(i, len(v), .1, .8); h = 500*x/m*q; p.rect(76+i*w, 700-h, 76+(i+.8)*w, 700, p.ac if i == len(v)-1 else p.fg, 6); p.text(76+(i+.4)*w, 748, lab[i], 30, style='Medium', anchor='ms', maxw=w*.95)
def pic_line(p, a):
    v = np.array(a['values'], float); x = np.linspace(90, 980, 90); y = 690-470*(np.interp(np.linspace(0, len(v)-1, 90), range(len(v)), v)-min(0, v.min()))/(v.max()-min(0, v.min()) or 1); n = max(2, int(90*smooth((p.u-.2)/1.1)))
    p.line([(80, 712), (1000, 712)], 3, mix(p.bg, p.fg, .4)); p.line(list(zip(x, y))[:n], 12, p.ac); p.dot(x[n-1], y[n-1], 17)
def pic_links(p, a):
    """many things pointing at one: citations, users, press."""
    for i in range(150):
        t = i*2.39996; R = 150+13.5*i**.72; x, y = 540+R*math.cos(t)*1.22, 455+R*math.sin(t)*.8; q = p.step(i, 150, .25, 1.)
        if 70 < x < 1010 and 165 < y < 745 and q > 0: p.line([(x, y), (x+(540-x)*q, y+(455-y)*q)], 1.6, mix(p.bg, p.fg, .38)); p.rect(x-9*q, y-12*q, x+9*q, y+12*q, None, 2)
    p.page(480, 378, 120*p.step(start=.05), p.ac)
def pic_book(p, a):
    k = smooth((p.u-.05)/.7); w = 5+395*k; c = p.ac; ink = PAL['ink'] if not dark(c) else PAL['paper']
    for s_ in (-1, 1):
        X = np.linspace(0, 1, 30); top = [(540+s_*w*x, 235-46*math.sin(x*2.83)) for x in X]; bot = [(540+s_*w*x, 655-46*math.sin(x*2.83)) for x in X]
        p.poly(top+bot[::-1], c); p.line([(x, y+24) for x, y in bot], 8)
        for j in range(7):
            q = smooth((p.u-.7-j*.05)/.2); xs = np.linspace(.12, .12+(.72 if j < 6 else .4)*q, 16)
            if q > 0 and k > .95: p.line([(540+s_*w*(x if s_ > 0 else .96-x), 300+j*46-46*math.sin((x if s_ > 0 else .96-x)*2.83)) for x in xs], 7, mix(c, ink, .7))
    p.line([(540, 240), (540, 678)], 7)
def pic_letter(p, a):
    k = p.step(start=.05); o = ease((p.u-.4)/.6); m = mix(p.bg, p.fg, .3); p.poly([(230, 430), (540, 215), (850, 430)], m); p.rect(275, 440-190*o, 805, 700, p.ac, 12); ink = PAL['ink'] if not dark(p.ac) else PAL['paper']
    if o > .5: p.text(540, 345, a.get('text', 'You’re invited'), 62, ink, anchor='ms', maxw=470); p.rect(375, 385, 705, 395, ink, 5); p.rect(415, 417, 665, 427, ink, 5)
    p.poly([(230, 430), (540, 620), (850, 430), (850, 720), (230, 720)]); p.line([(230, 720), (480, 585)], 5, p.bg); p.line([(850, 720), (600, 585)], 5, p.bg)
def pic_stage(p, a):
    k = p.step(start=.05); p.rect(540-340*k, 185, 540+340*k, 520, p.ac, 14); ink = PAL['ink'] if not dark(p.ac) else PAL['paper']
    if k > .95:
        for j, w in enumerate((420, 300, 360)): p.rect(260, 250+j*70, 260+w*p.step(j, 3, .4, .4), 272+j*70, ink, 9)
    for i in range(9): p.person(140+i*100, 750, 120*p.step(i, 9, .3, .6), p.fg)
PICS = {k[4:]: v for k, v in globals().items() if k.startswith('pic_')}

# ---- cards -------------------------------------------------------------------------------------------------
def card_number(p, c):
    """One big thing. `picture` above it, or `names` (rows of names) above it."""
    lay = c.get('layout', NOW['layout'])
    if c.get('names'):
        R = c['names']; h = 600/len(R); z = min(76, h*.62, *(fit(r, 76, 944) for r in R))
        for i, r in enumerate(R): q = p.step(i, len(R), .05, .7); p.text(78-26*(1-q), 165+h*(i+.5)+z*.36, r, z, p.fg if i % 2 == 0 else p.ac, q=q, rise=0)
    elif c.get('picture') and lay != 'type': PICS[c['picture']['kind']](p, c['picture'])
    if lay == 'top':         # same picture, moved under the words
        t = p.im.crop((0, 150*S, W*S, 775*S)); p.d.rectangle([0, 0, W*S, H*S], fill=p.bg); p.im.paste(t, (0, 668*S))
    dy = {'bottom': 0, 'top': -652, 'type': -30 if c.get('names') else -215}[lay]; tall = lay == 'type' and not c.get('names')
    lab = c.get('label') or (MONTHS[month_of(c)[0]-1] if c.get('month') else '')
    p.text(78, 842+dy-(250 if tall else 0), lab, 46, style='Medium', q=p.step(start=0)); big = str(c['big']); raw = big.replace(',', '').rstrip('+')
    shown = big
    if raw.isdigit() and int(raw) > 4 and not c.get('no_count'):
        v = int(round(int(raw)*ease(p.u/.9))); shown = big if v >= int(raw) else f'{v:,}'
    z = fit(big, 560 if tall else 236, 944, floor=.2); p.text(68, 1032+dy, shown, z, q=p.step(start=0), rise=60)
    p.text(73, 1160+dy+(20 if tall else 0), c.get('unit', ''), 96 if tall else 74, q=p.step(start=.05), maxw=944)
    for j, r in enumerate(wrap(c.get('caption', ''), 54 if tall else 46, 930)[:2]): p.text(78, 1228+dy+(34 if tall else 0)+j*(66 if tall else 56), r, 54 if tall else 46, style='Medium', q=p.step(start=.1+.06*j))
def card_flash(p, c):
    """One name per beat: who used it, who covered it. Whole background changes with each name."""
    it = c['items']; n = len(it); st = c['_natural']/n; i = min(n-1, int((p.u+1e-6)/st)); v = p.u-i*st; cyc = ['soft', 'paper', 'second', 'ink', 'main']
    n_ = cyc[(i+c.get('_offset', 0)) % 5]; q = Pen(PAL[NOW['bg'].get(n_, n_)], v); p.im, p.d, p.bg, p.fg, p.ac = q.im, q.d, q.bg, q.fg, q.ac
    rows = wrap(it[i], 230, 944, 3); z = min(230, *(fit(r, 230, 944, floor=.3) for r in rows)); y = 700-z*1.02*(len(rows)-1)/2+z*.36; k = ease(v/.2)
    for j, r in enumerate(rows): p.text(66, y+j*z*1.02, r, z, q=.25+.75*k, rise=34)
    p.text(72, 118, c['title'], 48, style='Medium', maxw=940)
    for j in range(n): p.rect(72+j*46, 1240, 106+j*46, 1248, p.fg if j <= i else mix(p.bg, p.fg, .3), 4)
def _title(p, t):
    rows = wrap(t, 92, 944, 2, 'Bold')
    for j, r in enumerate(rows): p.text(66, 150+j*94, r, 92, style='Bold', q=p.step(start=.05*j), maxw=944)
    return 150+94*(len(rows)-1)
def card_list(p, c):
    """Up to 5 rows: when, what, detail."""
    y0 = _title(p, c['title'])+84; R = c['rows']; gap = min(290, (1225-y0)/len(R))
    for i, (a, b, d) in enumerate(R):
        q = p.step(i, len(R), .25, .8); y = y0+i*gap
        if q > 0: p.rule(y, q); p.text(72, y+gap*.42, a, 42, p.ac, 'Medium', q=q, maxw=160); p.text(250, y+gap*.44, b, 70, q=q, maxw=750); p.text(252, y+gap*.75, d, 42, style='Medium', q=q, maxw=750)
    p.text(72, 1300, c.get('foot', ''), 42, q=p.step(start=1.1), maxw=930)
def card_breakdown(p, c):
    """A total and what it is made of: [[6, 'on mapping reefs'], ...]"""
    q = p.step(start=0); z = fit(str(c['big']), 340, 420, 'Bold', floor=.3); p.text(56, 330, str(c['big']), z, style='Bold', q=q); x = 56+width(str(c['big']), z, 'Bold')+40
    for j, r in enumerate(wrap(c['unit'], 80, 1008-x, 2)): p.text(x, 250+j*78, r, 80, q=q, maxw=1008-x)
    R = c['rows']; gap = 890/len(R)
    for i, (n, t) in enumerate(R):
        q = p.step(i, len(R), .25, .8); y = 420+i*gap
        if q > 0:
            p.rule(y, q); p.text(68, y+gap*.56, str(n), min(120, gap*.55), p.ac, 'Bold', q=q); p.text(210, y+gap*.42, t, 56, q=q, maxw=790)
            for j in range(min(int(n), 18) if str(n).isdigit() else 0): p.page(212+j*min(62, 780/int(n)), y+gap*.56, min(46, 600/int(n))*ease((q-.3)/.7), None)
def card_groups(p, c):
    """Names in labelled groups: team from, advisors from, ..."""
    y = _title(p, c['title'])+50; G = c['groups']; two = [all(width(t, 46) <= 450 for t in g['items']) for g in G]      # long names get a full line
    rows = [math.ceil(len(g['items'])/2) if d else len(g['items']) for g, d in zip(G, two)]; n = sum(len(g['items']) for g in G); i = 0
    unit = min(104, (1310-y-len(G)*100)/sum(rows)); pad = max(0, min(120, (1310-y-len(G)*100-unit*sum(rows))/len(G)))
    z = min(unit*.8, *(fit(t, unit*.8, 450 if d else 936, floor=.5) for g, d in zip(G, two) for t in g['items']))
    for g, r, d in zip(G, rows, two):
        q = p.step(i, n, .15, 1.2); p.rule(y, q); p.text(72, y+54, g['label'], 40, p.ac, 'Medium', q=q, maxw=930); y += 62
        for j, t in enumerate(g['items']): p.text(72 if not d or j % 2 == 0 else 556, y+((j//2 if d else j)+.5)*unit+z*.36+unit*.06, t, z, q=p.step(i, n, .2, 1.2)); i += 1
        y += r*unit+38+pad
def card_months(p, c):
    """The whole year on one page."""
    _title(p, c['title']); R = c['rows']; gap = min(94, 1090/len(R))
    for i, (m, t) in enumerate(R):
        q = p.step(i, len(R), .1, 1.9); y = 236+i*gap
        if q > 0: p.rule(y+gap*.32, q); p.text(72, y, m, 42, p.ac, 'Medium', q=q, maxw=110); p.text(192, y, t, 45, q=q, maxw=816)
def card_statement(p, c):
    rows = wrap(c['text'], 150, 944, 4, 'Bold'); z = min(150, *(fit(r, 150, 944, 'Bold', .5) for r in rows)); y = 640-z*(len(rows)-1)/2
    for j, r in enumerate(rows): p.text(66, y+j*z*1.03, r, z, style='Bold', q=p.step(j, len(rows), 0, .3))
    for j, r in enumerate(wrap(c.get('sub', ''), 52, 930)): p.text(72, y+len(rows)*z*1.03+20+j*64, r, 52, style='Medium', q=p.step(start=.35+.06*j))
CARDS = {k[5:]: v for k, v in globals().items() if k.startswith('card_')}
NATURAL = dict(number=2.3, flash=None, list=2.2, breakdown=2.0, groups=2.4, months=2.8, statement=1.3)   # seconds until everything has appeared

def wrap(t, size, maxw, lines=3, style='Medium'):
    if not t: return []
    if '\n' in t: return t.split('\n')
    out = ['']
    for w in t.split(' '):
        x = (out[-1]+' '+w).strip()
        if width(x, size, style) <= maxw or not out[-1]: out[-1] = x
        else: out.append(w)
    if len(out) > lines: return wrap(t, size*.92, maxw, lines, style) if size > 20 else out[:lines]
    return out
def month_of(c): m = c.get('month'); return (m if isinstance(m, list) else [m, m]) if m else None
def month_strip(im, a, b, q, bg):
    """J F M ... with a bar that grows to the month the card is about."""
    fg = PAL['paper'] if dark(bg) else PAL['ink']; d = ImageDraw.Draw(im); kind = NOW['months']
    if kind == 'none': return
    if kind == 'number': d.text((72, 76), f'{b[1]:02d}/12', font=font(20, 'SemiBold'), fill=fg, anchor='lm'); d.rectangle([250, 73, 1008, 78], fill=mix(bg, fg, .25)); d.rectangle([250, 73, 250+758*b[1]/12, 78], fill=fg); return
    if kind == 'dots':
        for j in range(12): x = 86+j*40; on = b[0] <= j+1 <= b[1]; r = 11 if on else 6; d.ellipse([x-r, 76-r, x+r, 76+r], fill=fg if j < b[1] else mix(bg, fg, .3))
        return
    lo, hi = a[0]+(b[0]-a[0])*q-1, a[1]+(b[1]-a[1])*q-1; f = font(16, 'Medium')
    for j, m in enumerate('JFMAMJJASOND'): on = max(0, min(1, 1-max(lo-j, j-hi, 0))); d.text((114+j*928/12, 68), m, font=f, fill=mix(bg, fg, .38+.62*on), anchor='mm')
    d.rounded_rectangle([101, 94, 127+hi*928/12, 101], radius=3, fill=fg)
def draw_card(c, u, strip=True):
    bg = PAL[NOW['bg'].get(c['bg'], c['bg'])]; nat = c.get('_natural') or NATURAL[c['type']]; c['_natural'] = nat
    p = Pen(bg, u*max(1, nat/max(.3, c['secs']-.35*(c['type'] != 'flash'))) if c['type'] != 'flash' else u*nat/c['secs']); CARDS[c['type']](p, c)
    im = p.im.resize((W, H), Image.LANCZOS)
    if strip and c.get('month'): month_strip(im, month_of(c), month_of(c), 1, bg)
    return im
def move(a, b, q, kind=None):
    """From page a to page b, q from 0 to 1."""
    kind = kind or NOW['move']; o = a.copy()
    if kind == 'left': x = int(W*(1-q)); o.paste(b.crop((0, 0, W-x, H)), (x, 0))
    elif kind == 'wipe': o.paste(b.crop((0, 0, W, int(H*q))), (0, 0)) if q > 0 else None
    elif kind == 'fade': return Image.blend(a, b, q)
    else: y = int(H*(1-q)); o.paste(b.crop((0, 0, W, H-y)), (0, y))
    return o
