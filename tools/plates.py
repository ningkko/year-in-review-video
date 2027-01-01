#!/usr/bin/env python3
"""Draws every picture in the README and the design book with the skill's own engine.  python tools/plates.py"""
import json, os, subprocess, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); K = os.path.join(R, 'year-in-review-video'); sys.path.insert(0, os.path.join(K, 'scripts')); sys.dont_write_bytecode = True
import tempfile
import yearfilm, draw, styles
from draw import PAL, W, H
from PIL import Image, ImageDraw, ImageFont
OUT = os.path.join(R, 'media', 'book'); BG, INK, SUB = (255, 255, 255), (18, 18, 20), (110, 110, 118); J = json.load(open(os.path.join(K, 'assets', 'example', 'story.json'), encoding='utf8')); T = tempfile.mkdtemp(); ORDER = ['poster', 'letters', 'night', 'candy', 'field', 'studio']
F = lambda n, z: ImageFont.truetype(os.path.join(K, 'assets', 'fonts', n), z); UI = lambda z, b=1: F(styles.I[b], z)
def film(style, **k): p = os.path.join(T, 's.json'); json.dump({**J, **k, 'style': style}, open(p, 'w')); return yearfilm.Film(p).build()
def sm(im, w): return im.resize((w, round(w*H/W)), Image.LANCZOS)
def rgb(h): return draw.hexrgb(h)
def card(style, c): styles_ = styles.use(style); PAL.clear(); PAL.update(styles_); draw._f.clear(); return draw.draw_card(dict(c), c['secs']-.02)

def hero():
    fs = []
    n = 110; w = 200; g = 8; h = round(w*H/W); d = os.path.join(T, 'hero'); os.makedirs(d); cols = []
    for s in ORDER: f = film(s); end = f.st[-1]; cols.append([sm(f.frame(min(f.D-.05, .3+i/n*(f.D*.52))), w) for i in range(n)])
    for i in range(n):
        im = Image.new('RGB', (6*w+5*g, h), BG)
        for x, c in enumerate(cols): im.paste(c[(i+x*0) % n], (x*(w+g), 0))
        im.save(f'{d}/{i:03d}.png')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-framerate', '10', '-i', f'{d}/%03d.png', '-vf', 'split[a][b];[a]palettegen=max_colors=160:stats_mode=diff[p];[b][p]paletteuse=dither=none:diff_mode=rectangle', os.path.join(R, 'media', 'hero.gif')], check=True)

def palettes():
    im = Image.new('RGB', (1600, 6*250+20), BG); d = ImageDraw.Draw(im)
    for i, s in enumerate(ORDER):
        b = styles.STYLES[s]; y = 20+i*250; p = b['palette']; x = 0
        for k, wd in (('main', 520), ('soft', 270), ('second', 270), ('ink', 270), ('paper', 270)):
            c = rgb(p[k]); d.rectangle([x, y, x+wd, y+229], fill=c); t = rgb(p['paper']) if draw.dark(c) else rgb(p['ink'])
            if k == 'main': d.text((28, y+112), s.capitalize(), font=F(b['fonts'][2], 104), fill=t, anchor='ls'); d.text((30, y+172), 'Aa 2026 1,200+', font=F(b['fonts'][1], 44), fill=t, anchor='ls')
            d.text((x+(30 if k == 'main' else 18), y+212), f'{k}  #{p[k]}', font=UI(19), fill=t, anchor='ls')
            if k == 'paper' : d.rectangle([x, y, x+wd-1, y+229], outline=(215, 215, 220))
            x += wd
    im.save(f'{OUT}/palettes.png')

def row(name, pics, labels, w=250, per=6, subs=None):
    r = -(-len(pics)//per); h = round(w*H/W); im = Image.new('RGB', (per*(w+16)-16, r*(h+62)), BG); d = ImageDraw.Draw(im)
    for i, (p, l) in enumerate(zip(pics, labels)): x, y = (i % per)*(w+16), (i//per)*(h+62); im.paste(sm(p, w), (x, y)); d.rectangle([x, y, x+w-1, y+h-1], outline=(222, 222, 226)); d.text((x, y+h+32), l, font=UI(21), fill=INK, anchor='ls')
    im.save(f'{OUT}/{name}.png')

def opening():
    f = film('poster'); L = f.open.land; t = [0, L+.25, L+.38, L+.46, L+.54, f.st[0]+.5]; row('opening', [f.frame(x) for x in t], ['First frame', 'The year grows', 'Only the year moves', '', 'It becomes the color', 'The next page is here'])
def pictures():
    A = [('dots', dict(n=640, hit=90), 'poster', '640', 'sign-ups, 90 places'), ('pages', dict(n=11), 'letters', '11', 'papers'), ('people', dict(n=24), 'candy', '24', 'students'), ('buildings', dict(n=12), 'night', '12', 'clinics'), ('checks', dict(n=2), 'field', 'Passed', 'both exams'), ('bars', dict(values=[10, 14, 30], labels=['2024', '2025', '2026']), 'studio', '3x', 'more readers'),
         ('line', dict(values=[2, 3, 3, 6, 9, 15]), 'letters', '15k', 'followers'), ('links', {}, 'night', '1,200+', 'citations'), ('book', {}, 'candy', 'Book', 'chapter out'), ('letter', {}, 'studio', 'Invited', 'to speak'), ('stage', {}, 'field', 'Founded', 'a nonprofit'), ('dots', dict(n=90), 'letters', '90', 'certified')]
    bgs = ['main', 'soft', 'main', 'ink', 'soft', 'paper', 'paper', 'main', 'second', 'second', 'main', 'second']
    row('pictures', [card({'base': s, 'layout': 'bottom', 'months': 'none'}, dict(type='number', bg=b, secs=3, big=n, unit=u, picture=dict(kind=k, **a))) for (k, a, s, n, u), b in zip(A, bgs)], [a[0] for a in A[:-1]]+['dots, all lit'])
def layouts():
    c = lambda b: dict(type='number', bg=b, secs=3, month=10, big='640', unit='sign-ups for 90 places', caption='at our first field school.', picture=dict(kind='dots', n=640, hit=90))
    row('layouts', [card({'base': 'field', 'layout': 'bottom', 'months': 'letters'}, c('main')), card({'base': 'candy', 'layout': 'top', 'months': 'dots'}, c('second')), card({'base': 'poster', 'layout': 'type', 'months': 'number'}, c('main'))], ['bottom', 'top', 'type'], w=420, per=3)
def moves():
    f = film('candy'); a = f.last(1).copy(); b = draw.draw_card(dict(f.cards[2]), 2.); row('moves', [draw.move(a, b, .55, k) for k in styles.MOVES], list(styles.MOVES), w=380, per=4)
def cards():
    f = film('field'); by = {}
    for i, c in enumerate(f.cards): by.setdefault(c['type'], i)
    p = [f.frame(f.st[by[k]]+f.cards[by[k]]['secs']-.05) for k in ('number', 'breakdown', 'groups', 'months', 'list')]; x = f.frame(f.st[by['flash']]+.4); row('cards', p[:1]+[x]+p[1:], ['number', 'flash', 'breakdown', 'groups', 'months', 'list'])
def rhythm():
    f = film('studio'); L = 1600; im = Image.new('RGB', (L, 430), BG); d = ImageDraw.Draw(im); k = (L-2)/f.D; names = ['opening']+[c['type'] if c['type'] != 'number' else str(c['big']) for c in f.cards]+['ending']; ed = [0]+f.st+[f.D]
    for i, n in enumerate(names):
        a, b = ed[i], ed[i+1]; c = f.cards[i-1] if 0 < i <= len(f.cards) else None; big = c and c.get('big_moment'); h = 250 if big else 180 if not c or b-a > 2 else 130 if b-a > 1.3 else 90; col = PAL['main'] if big else PAL['ink'] if not c or b-a > 2 else PAL['second'] if b-a > 1.3 else PAL['soft']
        parts = len(c['items']) if c and c['type'] == 'flash' else 1
        for q in range(parts): x0 = a+(b-a)*q/parts; x1 = a+(b-a)*(q+1)/parts; d.rectangle([x0*k+2, 290-h, x1*k-2, 290], fill=col if parts == 1 else PAL['soft'])
        t = Image.new('RGB', (200, 26), BG); ImageDraw.Draw(t).text((0, 20), n, font=UI(19), fill=INK, anchor='ls'); t = t.rotate(-38, expand=True, fillcolor=BG, resample=Image.BICUBIC); im.paste(t, (int(a*k)+4, 312), Image.eval(t.convert('L'), lambda v: 255 if v < 250 else 0))
    for i in range(int(f.D/.48)+1): x = i*.48*k; d.line([x, 296, x, 308 if i % 4 == 0 else 302], fill=SUB, width=2)
    im.save(f'{OUT}/rhythm.png')
def endings():
    import scenes; ph = os.path.join(T, 'p.png'); q = Image.new('RGB', (1200, 1200), rgb('bed6e2')); d = ImageDraw.Draw(q); d.ellipse([760, 150, 1000, 390], fill=rgb('ffd400')); d.polygon([(0, 820), (420, 420), (760, 760), (980, 560), (1200, 800), (1200, 1200), (0, 1200)], fill=rgb('2d6e5f')); d.rectangle([0, 900, 1200, 1200], fill=rgb('1e4f5f')); q.save(ph); P = []
    for s, e in (('candy', 'circle'), ('letters', 'square'), ('studio', 'rounded'), ('field', 'full')): PAL.clear(); PAL.update(styles.use({'base': s, 'ending': e})); draw._f.clear(); P.append(scenes.Ending({**J['ending'], 'photo': ph}, '/').frame(3, None))
    row('endings', P, ['circle', 'square', 'rounded', 'full'], w=380, per=4)
if __name__ == '__main__':
    todo = sys.argv[1:] or ['palettes', 'opening', 'pictures', 'layouts', 'moves', 'cards', 'rhythm', 'endings', 'hero']
    for t in todo: globals()[t](); print(t)
