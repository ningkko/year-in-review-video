#!/usr/bin/env python3
"""Turn story.json into a year-in-review film.
  yearfilm.py lint   story.json              facts, wording, privacy and timing problems
  yearfilm.py looks  story.json [-o a.png]   the same pages in every look, to choose from
  yearfilm.py stills story.json [-o a.png]   every page on one sheet: show this to the person before rendering
  yearfilm.py render story.json [-o a.mp4]   lint, music, picture, mux, verify; also writes a silent copy and the first frame
Paths inside story.json are relative to it. Errors stop a render; warnings are for you to judge."""
import argparse, json, multiprocessing as mp, os, re, shutil, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import draw, scenes, styles
from draw import W, H, PAL, CARDS, PICS, ease, font

class Film:
    def __init__(s, path):
        s.path = os.path.abspath(path); s.base = os.path.dirname(s.path); s.j = json.load(open(path, encoding='utf8')); s.cache = os.path.join(s.base, '.yearfilm'); os.makedirs(s.cache, exist_ok=True)
        PAL.clear(); PAL.update(styles.use(s.j.get('style', 'studio'), s.j.get('palette'))); draw._f.clear()
        m = s.j.get('music') or {}; s.mood = m.get('mood', styles.NOW['mood']); s.bpm = m.get('bpm', 125 if s.mood == 'techno' else 120); s.k = 120/s.bpm      # 0.25 s is half a beat at 120; a faster track shortens every page by the same factor
        s.cards = s.j['cards']; off = 0
        for c in s.cards:
            if c['type'] == 'flash': c['secs'] = c.get('each', .5)*len(c['items']); c['_natural'] = c['secs']; c['_offset'] = off; off += len(c['items']); c.setdefault('bg', 'ink')
    def build(s):
        s.open = scenes.Opening(s.j['opening'], s.j['year'], s.base, s.cache, .25*s.k); s.end = scenes.Ending(s.j['ending'], s.base)
        s.st = [s.open.secs]
        for c in s.cards:
            c.setdefault('_raw', c['secs']); c['secs'] = c['_raw']*s.k; s.st.append(s.st[-1]+c['secs'])
            if c['type'] == 'flash': c['_natural'] = c['secs']
        s.D = s.st[-1]+s.j['ending'].get('secs', 4)*s.k; s._still = {}; return s
    def last(s, k):
        if k not in s._still: s._still = {k: draw.draw_card(dict(s.cards[k]), s.cards[k]['secs']-.02, True)}
        return s._still[k]
    def hard(s, k): return k > 0 and s.cards[k]['type'] == 'flash'   # only runs of names cut; every other page glides up
    def frame(s, t):
        if t < s.st[0]: return s.open.frame(t)
        if t >= s.st[-1]: return s.end.frame(t-s.st[-1], s.last(len(s.cards)-1))
        k = max(i for i in range(len(s.cards)) if s.st[i] <= t+1e-6); u = t-s.st[k]; c = s.cards[k]
        if k == 0:
            im = draw.draw_card(c, u+.15)
            if u < .6: z = .72+.28*ease(u/.6); w, h = int(W*z), int(H*z); o = Image.new('RGB', (W, H), PAL[c['bg']]); o.paste(im.resize((w, h), Image.LANCZOS), ((W-w)//2, (H-h)//2)); return o
            return im
        if s.hard(k): return draw.draw_card(c, u+(.1 if c['type'] != 'flash' else 0))
        im = draw.draw_card(c, u)
        if u < .42: return draw.move(s.last(k-1), im, ease(u/.42))
        return im

def strings(x):
    if isinstance(x, str): yield x
    elif isinstance(x, dict):
        for k, v in x.items():
            if k not in ('type', 'bg', 'source', 'kind', 'src', 'photo', 'music', 'palette') and not k.startswith('_'): yield from strings(v)
    elif isinstance(x, list):
        for v in x: yield from strings(v)
HEDGE = r'\b(helped|humbled|lucky enough|just a|not affiliated|does not|do not|only a small|sort of|various|many things)\b'
def lint(film):
    E, Wn = [], []; j = film.j
    if 'style' not in j: E.append('no "style": run the looks command and pick one that suits this person')
    for k, c in enumerate(film.cards):
        n = f'card {k+1} ({c["type"]})'
        if c['type'] not in CARDS: E.append(f'{n}: unknown type; use one of {sorted(CARDS)}'); continue
        if not c.get('source') and c['type'] != 'statement': E.append(f'{n}: no "source". Say where the fact was read (link, file, message, or "told by the person").')
        if c.get('bg') not in PAL: E.append(f'{n}: bg must be one of {sorted(PAL)}'); continue
        if c.get('picture') and c['picture']['kind'] not in PICS: E.append(f'{n}: unknown picture; use one of {sorted(PICS)}')
        if abs(c['secs']*4-round(c['secs']*4)) > 1e-6: E.append(f'{n}: {c["secs"]} s is off the beat; use steps of 0.25')
        words = len(' '.join(strings({a: b for a, b in c.items() if a not in ('items',)})).split())
        if c['type'] != 'flash' and words/c['secs'] > (19 if c['type'] in ('months', 'groups') else 11): Wn.append(f'{n}: {words} words in {c["secs"]} s is hard to read')
        if c['type'] != 'flash' and c['secs'] > 5: Wn.append(f'{n}: {c["secs"]} s will feel slow')
        if k and film.cards[k-1].get('bg') == c['bg'] and 'flash' not in (c['type'], film.cards[k-1]['type']): Wn.append(f'{n}: same background as the page before')
        if c['type'] == 'months' and len(c['rows']) < 12: Wn.append(f'{n}: {12-len(c["rows"])} month(s) missing')
        if c['type'] == 'breakdown' and str(c['big']).isdigit() and sum(int(r[0]) for r in c['rows'] if str(r[0]).isdigit()) != int(c['big']): E.append(f'{n}: the rows add up to {sum(int(r[0]) for r in c["rows"])}, not {c["big"]}')
    if film.cards[0]['bg'] != 'main': E.append('card 1: bg must be "main", because the opening pushes into that colour')
    if film.cards[-1].get('bg') == 'paper': Wn.append('last card: a paper background hides the change to the ending page')
    for t in strings(j):
        if re.search(r'[\w.+-]+@[\w-]+\.\w', t) or re.search(r'(?<!\d)(\+?\d[\d\s().-]{8,}\d)(?!\d)', t): E.append(f'contact detail in public text: "{t}"')
        m = re.search(HEDGE, t, re.I)
        if m: Wn.append(f'hedging or filler "{m.group(0)}": "{t}"')
        for a in re.findall(r'\b[A-Z]{3,}s?\b', t):
            if a not in j.get('known_abbreviations', []): Wn.append(f'abbreviation "{a}" in "{t}": spell it out, or add it to known_abbreviations if strangers know it')
    for p in [j['opening'].get('src'), j['ending'].get('photo'), (j.get('music') or {}).get('file')]:
        if p and not os.path.exists(os.path.join(film.base, p)): E.append(f'missing file: {p}')
    draw.NOTES.clear()
    if not E:
        for c in film.cards: draw.draw_card(dict(c), c['secs']-.02)
        for t, z in draw.NOTES: Wn.append(f'text shrunk to {z:.0%} to fit: "{t}"')
        film.build(); D = film.D
        if not 30 <= D <= 70: Wn.append(f'{D:.1f} s in total; 40 to 60 holds attention best')
        print(f'length {D:.2f} s, opening {film.open.secs:.2f} s, {len(film.cards)} cards')
    for x in E: print('ERROR  ', x)
    for x in dict.fromkeys(Wn): print('warning', x)
    print('lint: %d error(s), %d warning(s)' % (len(E), len(set(Wn)))); return not E

def sheet(film, out):
    film.build(); ims = [film.frame(0), film.frame(film.open.land+.45)]; lab = ['first frame', 'push']
    for k, c in enumerate(film.cards):
        if c['type'] == 'flash': ims += [film.frame(film.st[k]+c['secs']/len(c['items'])*(i+.85)) for i in range(len(c['items']))]; lab += [f'{k+1}.{i+1}  {c["secs"]/len(c["items"]):.2f} s' for i in range(len(c['items']))]
        else: ims.append(film.frame(film.st[k]+c['secs']-.05)); lab.append(f'{k+1}  {c["secs"]:.2f} s')
    ims.append(film.frame(film.D-.1)); lab.append('ending'); n = 6; w, h = 324, 405; r = -(-len(ims)//n); s = Image.new('RGB', (n*(w+16)+16, r*(h+44)+12), (226, 226, 232)); d = ImageDraw.Draw(s)
    for i, (im, l) in enumerate(zip(ims, lab)): x, y = 16+(i % n)*(w+16), 40+(i//n)*(h+44); s.paste(im.resize((w, h), Image.LANCZOS), (x, y)); d.text((x, y-8), l, font=font(10, 'SemiBold'), fill=(9, 12, 39), anchor='ls')
    s.save(out); print(out)

def looks(film, out):
    """The same five moments in every look, one row each."""
    j = dict(film.j); rows = []; L = list(styles.STYLES); w, h = 270, 338
    for n in L:
        p = os.path.join(film.base, '.looks.json'); json.dump({**{k: v for k, v in j.items() if k != 'palette'}, 'style': n}, open(p, 'w')); f = Film(p).build(); os.remove(p)
        k = next((i for i, c in enumerate(f.cards) if c['type'] == 'number' and c.get('picture') and i), 0); m = next((i for i, c in enumerate(f.cards) if c['type'] in ('months', 'breakdown', 'list')), len(f.cards)-1)
        rows.append([f.frame(t).resize((w, h), Image.LANCZOS) for t in (0, f.st[1]-.05, f.st[k+1]-.05, f.st[k+1]+.13, f.st[m+1]-.05, f.D-.1)])
    s = Image.new('RGB', (6*(w+14)+14, len(L)*(h+52)+10), (226, 226, 232)); d = ImageDraw.Draw(s)
    for y, (n, r) in enumerate(zip(L, rows)):
        d.text((14, y*(h+52)+34), f'{y+1}  {n}:  {styles.STYLES[n]["about"]}', font=ImageFont.truetype(os.path.join(draw.HERE, '..', 'assets', 'fonts', styles.I[1]), 20), fill=(9, 12, 39), anchor='ls')
        for x, im in enumerate(r): s.paste(im, (14+x*(w+14), y*(h+52)+46))
    s.save(out); print(out)

def _part(a):
    path, fps, i0, i1, out = a; f = Film(path).build(); tmp = out.replace('.mp4', '.tmp.mp4')
    p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-vf', 'scale=out_color_matrix=bt709', '-c:v', 'libx264', '-crf', '17', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', tmp], stdin=subprocess.PIPE)
    for i in range(i0, i1): p.stdin.write(f.frame(i/fps).tobytes())
    p.stdin.close()
    if p.wait(): raise RuntimeError('ffmpeg failed')
    os.replace(tmp, out); return out

def render(film, out, fps):
    if not lint(film): sys.exit('fix the errors first')
    D = film.D; N = round(D*fps); stem = out[:-4]; n = max(1, min(os.cpu_count() or 1, 8)); cut = [round(N*i/n) for i in range(n+1)]; parts = [os.path.join(film.cache, f'part{i}.mp4') for i in range(n)]
    for p in parts:
        if os.path.exists(p): os.remove(p)
    with mp.get_context('spawn').Pool(n) as pool: pool.map(_part, [(film.path, fps, cut[i], cut[i+1], parts[i]) for i in range(n)])
    lst = os.path.join(film.cache, 'parts.txt'); open(lst, 'w').write(''.join(f"file '{p}'\n" for p in parts)); silent = stem+'-silent.mp4'; run = lambda *a: subprocess.run(['ffmpeg', '-y', '-v', 'error', *a], check=True)
    run('-f', 'concat', '-safe', '0', '-i', lst, '-c', 'copy', '-movflags', '+faststart', silent); film.frame(0).save(stem+'-cover.png'); mu = film.j.get('music') or {'mood': 'techno'}
    if mu.get('mood') == 'none': shutil.copy(silent, out)
    else:
        wav = os.path.join(film.cache, 'music.wav')
        if mu.get('file'): run('-i', os.path.join(film.base, mu['file']), '-t', str(D), '-af', f'afade=t=in:d=.05,afade=t=out:st={D-1.2}:d=1.2,loudnorm=I=-13:TP=-1.5', '-ar', '48000', wav)
        else:
            import music; cuts = []
            for k, c in enumerate(film.cards): cuts += [film.st[k]+c['secs']/len(c['items'])*i for i in range(len(c['items']))] if c['type'] == 'flash' else [film.st[k]]
            fast = [(film.st[k], film.st[k+1]) for k, c in enumerate(film.cards) if film.hard(k)]; big = [film.st[k] for k, c in enumerate(film.cards) if c.get('big_moment')]
            if film.mood == 'calm': import calm; calm.compose(wav, D, cuts, film.st[0], film.st[-1], big, mu.get('seed', 5), mu.get('key', 0))
            elif film.mood == 'techno': import techno; techno.compose(wav, D, cuts, film.st[0], film.st[-1], big, mu.get('seed', 4), mu.get('key', 0), film.bpm)
            elif film.mood == 'house': import deep; deep.compose(wav, D, cuts, film.st[0], film.st[-1], big, mu.get('seed', 7), mu.get('key', 0))
            else: music.compose(wav, D, cuts, film.st[0], film.st[-1], big, fast, film.mood, mu.get('seed', 11), mu.get('key', 0))
        gain = 0.
        for _ in range(3):         # encoding can push peaks over; turn down until there is a decibel of room
            run('-i', silent, '-i', wav, '-map', '0:v', '-map', '1:a', '-af', f'volume={gain:.2f}dB', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '320k', '-movflags', '+faststart', out)
            pk = levels(out)[0]
            if pk <= -.9: break
            gain -= pk+1.2
    verify(film, out, D, mu.get('mood') != 'none')

def levels(path):
    e = subprocess.run(['ffmpeg', '-hide_banner', '-i', path, '-af', 'ebur128=peak=true', '-f', 'null', '-'], capture_output=True, text=True).stderr
    return float(re.findall(r'Peak:\s+(-?[\d.]+)', e)[-1]), float(re.findall(r'I:\s+(-?[\d.]+)', e)[-1])

def verify(film, out, D, sound):
    r = subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,duration', '-of', 'csv=p=0', out], capture_output=True, text=True).stdout.split(); d = {a.split(',')[0]: float(a.split(',')[1]) for a in r}; ok = True
    def say(good, t): nonlocal ok; ok &= good; print('ok     ' if good else 'PROBLEM', t)
    say(abs(d['video']-D) < .05, f'picture {d["video"]:.2f} s of {D:.2f}')
    if sound:
        say(abs(d.get('audio', 0)-D) < .08, f'sound {d.get("audio", 0):.2f} s'); pk, lo = levels(out); say(pk < -.3, f'peak {pk} dBFS'); say(-18 < lo < -9, f'loudness {lo} LUFS')
        if not (film.j.get('music') or {}).get('file'):
            half = 30/film.bpm; say(all(abs(t/half-round(t/half)) < .01 for t in film.st), 'every page changes on the beat or halfway between beats')
    say(np.asarray(film.frame(0)).std() > 18, 'first frame has something on it (it is the thumbnail)'); print(out if ok else 'look at the problems above before sending')

if __name__ == '__main__':
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument('cmd', choices=['lint', 'looks', 'stills', 'render']); a.add_argument('story'); a.add_argument('-o'); a.add_argument('--fps', type=int, default=30); x = a.parse_args(); f = Film(x.story)
    if x.cmd == 'lint': sys.exit(0 if lint(f) else 1)
    if x.cmd == 'looks': looks(f, x.o or os.path.join(f.base, 'looks.png'))
    if x.cmd == 'stills': lint(f) and sheet(f, x.o or os.path.join(f.base, 'stills.png'))
    if x.cmd == 'render': render(f, os.path.abspath(x.o or os.path.join(f.base, 'year.mp4')), x.fps)
