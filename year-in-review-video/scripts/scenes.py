"""Opening (clip, photo or plain title, always ending in a push into the year) and the ending page."""
import json, math, os, shutil, subprocess
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps
import draw
from styles import NOW
from draw import W, H, S, PAL, ease, smooth, font, fit, wrap, mix

def cover(im, crop=None):
    """Crop only. Colours, faces and speed of the person's own pictures stay as they are."""
    im = ImageOps.exif_transpose(im).convert('RGB')
    if crop: x, y, w, h = crop; im = im.crop((round(x*im.width), round(y*im.height), round((x+w)*im.width), round((y+h)*im.height)))
    return im
def fill(im, w, h, fx=.5, fy=.5): return ImageOps.fit(im, (w, h), Image.LANCZOS, centering=(fx, fy))

def probe(src):
    j = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=color_transfer,r_frame_rate:format=duration', '-of', 'json', src], capture_output=True, text=True, check=True).stdout)
    a, b = j['streams'][0]['r_frame_rate'].split('/'); return float(j['format']['duration']), float(a)/float(b), j['streams'][0].get('color_transfer', '')

def numerals(text, w, cy, gap=8, k=2):
    """The year in the lettering of the current look, set tight; some looks thicken it and round every corner."""
    name, fat, soft = NOW['year']
    f = ImageFont.truetype(os.path.join(draw.HERE, '..', 'assets', 'fonts', name), 800); E = lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2*n+1, 2*n+1)); G = []
    for c in text: b = f.getbbox(c); g = Image.new('L', (b[2]-b[0], b[3]-b[1]), 0); ImageDraw.Draw(g).text((-b[0], -b[1]), c, font=f, fill=255); G.append(g)
    z = (w-gap*(len(G)-1))*k/sum(g.width for g in G); z = min(z, 700*k/max(g.height for g in G)); w = sum(g.width for g in G)*z/k+gap*(len(G)-1); h = round(max(g.height for g in G)*z); x = (W-w)/2*k; M = np.zeros((H*k, W*k), np.uint8)
    for g in G:
        a = np.asarray(g.resize((round(g.width*z), h), Image.LANCZOS)); t = np.zeros_like(M); X, Y = round(x), round(cy*k-h/2); t[Y:Y+h, X:X+a.shape[1]] = a[:, :W*k-X]; M = np.maximum(M, cv2.morphologyEx(cv2.dilate(t, E(fat*k)), cv2.MORPH_OPEN, E(soft*k))); x += g.width*z+gap*k
    return cv2.resize(M, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32)/255

class Opening:
    """type: video {src,start,end,hold} | photo {src,hold} | title {hold}. Seconds: hold, then the clip at its own speed, then a .65 s push."""
    PUSH = .65
    def __init__(s, o, year, base, cache, step=.25):
        s.o, s.year = o, str(year); kind = o['type']; s.fps = 30; s.hold = o.get('hold', 0 if kind == 'video' else 1.2); d = os.path.join(cache, 'opening')
        src = os.path.join(base, o['src']) if kind != 'title' else None; stamp = json.dumps([o, src and os.path.getmtime(src)]); mark = os.path.join(d, 'frames')
        if kind == 'title': s.n = 1
        elif not (os.path.exists(mark) and open(mark).read() == stamp):
            shutil.rmtree(d, ignore_errors=True); os.makedirs(d); fx, fy = o.get('focus', [.5, .5])
            if kind == 'video':
                dur, _, trc = probe(src); a = o.get('start', 0); b = min(o.get('end', dur), dur)
                hdr = 'zscale=t=linear:npl=203,format=gbrpf32le,tonemap=mobius:param=0.75:peak=5,zscale=p=bt709:t=bt709:m=bt709:r=tv,format=yuv420p,' if trc in ('arib-std-b67', 'smpte2084') else ''
                vf = f"{hdr}fps=30,scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}:(iw-{W})*{fx}:(ih-{H})*{fy}"
                subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', str(a), '-t', str(b-a), '-i', src, '-vf', vf, os.path.join(d, '%04d.png')], check=True)
            else: fill(cover(Image.open(src), o.get('crop')), W, H, fx, fy).save(os.path.join(d, '0001.png'))
            open(mark, 'w').write(stamp)
        if kind != 'title' and o.get('person_in_front', True): s._masks(d)
        s.d = d
        if kind != 'title': s.n = len([f for f in os.listdir(d) if f.endswith('.png') and f[0].isdigit()])
        s.land = s.hold+(s.n-1)/s.fps if kind == 'video' else s.hold; s.secs = math.ceil((s.land+s.PUSH)/step-1e-6)*step; s.push = s.secs-s.land
        s.M = numerals(s.year, 1000 if kind != 'title' else 960, o.get('year_y', .47)*H); e = cv2.distanceTransform((s.M > .5).astype(np.uint8), cv2.DIST_L2, 5); ys, xs = np.where(e > .9*e.max()); k = np.argmin(abs(xs-W/2)); s.anchor = float(xs[k]), float(ys[k])
        s.main = np.float32(PAL['main'][::-1]); s.paper = np.float32(PAL[NOW['ground']][::-1])
    def _masks(s, d):
        """Cut the person out so the year can stand behind them. Needs rembg; without it the year simply sits on the picture."""
        todo = [f for f in sorted(os.listdir(d)) if f[0].isdigit() and f.endswith('.png') and not os.path.exists(os.path.join(d, 'm'+f))]      # stops and resumes safely
        if not todo or os.path.exists(os.path.join(d, 'nocut')): return
        try:
            from rembg import new_session, remove; ss = new_session('isnet-general-use')
        except Exception as e: print('no cut-out (%s): the year will sit on top of the picture' % type(e).__name__); open(os.path.join(d, 'nocut'), 'w').close(); return
        print(f'cutting the person out of {len(todo)} frame(s), about 2 s each; safe to interrupt and run again', flush=True)
        for f in todo: remove(Image.open(os.path.join(d, f)), session=ss, only_mask=True).save(os.path.join(d, 'x'+f)); os.replace(os.path.join(d, 'x'+f), os.path.join(d, 'm'+f))
    def pic(s, i):
        if s.o['type'] == 'title': return np.zeros((H, W, 3), np.float32)+s.paper, np.zeros((H, W), np.float32)
        im = cv2.imread(f'{s.d}/{i:04d}.png').astype(np.float32); p = f'{s.d}/m{i:04d}.png'
        return im, cv2.imread(p, 0).astype(np.float32)/255 if os.path.exists(p) else np.zeros((H, W), np.float32)
    def zoom(s, a, z, pull=1):
        ax, ay = s.anchor; k = min(1, (z-1)/5)*pull; M = np.float32([[z, 0, ax*(1-z)+(W/2-ax)*k], [0, z, ay*(1-z)+(H/2-ay)*k]])
        return cv2.warpAffine(a, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE if a.ndim == 3 else cv2.BORDER_CONSTANT)
    def frame(s, t):
        i = 1 if s.o['type'] != 'video' else int(max(1, min(s.n, 1+(t-s.hold)*s.fps+1e-6))); im, m = s.pic(i); q = max(0, min(1, (t-s.land)/s.push))
        if q <= 0: y = s.M[..., None]; x = im*(1-y)+s.main*y; a = m[..., None]; x = x*(1-a)+im*a
        else:                        # push: only the numerals grow, until their colour is the next page; the person and the scene stay still
            e = q**2.1; y = s.zoom(s.M, math.exp(4.5*e))[..., None]; x = im*(1-y)+s.main*y; x += (s.main-x)*smooth((q-.84)/.16)
            a = m[..., None]*(1-smooth((q-.74)/.2)); x = x*(1-a)+im*a
        return Image.fromarray(np.clip(x, 0, 255).astype(np.uint8)[..., ::-1])

class Ending:
    """Photo in a rounded window, then name, one line, links."""
    def __init__(s, o, base):
        s.o = o; s.ph = None
        if o.get('photo'):
            im = cover(Image.open(os.path.join(base, o['photo'])), o.get('crop')); s.ph = np.asarray(fill(im, 1100, 1100, *o.get('focus', [.5, .5])))
            w = Image.new('L', (3744, 3744), 0); ImageDraw.Draw(w).rounded_rectangle([0, 0, 3743, 3743], radius={'rounded': 600, 'square': 0, 'circle': 1872, 'full': 0}[NOW['ending']], fill=255); s.mask = w.resize((936, 936), Image.LANCZOS)
    def frame(s, u, before):
        o = s.o; g = PAL[NOW['ground']]; p = draw.Pen(g, u); y = (1128 if NOW['ending'] != 'full' else 1150) if s.ph is not None else 700; a = PAL['soft'] if draw.dark(g) else PAL['main']
        p.text(76, y, o['name'], 100, style='Bold', q=ease((u-.35)/.4), maxw=930); p.text(76, y+76, o.get('line', ''), 40, mix(p.fg, g, .35), 'Medium', q=ease((u-.55)/.4), maxw=930)
        L = o.get('links', []); x = 76
        for j, t in enumerate(L[:2]): p.text(x, y+168, t, 48, a, q=ease((u-.8-.15*j)/.4), maxw=930/len(L[:2])-20); x = max(560, 76+draw.width(t, 48)+50) if len(L) > 1 else x
        im = p.im.resize((W, H), Image.LANCZOS)
        if s.ph is not None:
            k = 936/1100*(1+.035*min(1, u/o.get('secs', 4))); v = cv2.warpAffine(s.ph, np.float32([[k, 0, 468-550*k], [0, k, 468-550*k]]), (936, 936), flags=cv2.INTER_CUBIC); im.paste(Image.fromarray(v) if NOW['ending'] != 'full' else Image.fromarray(v).resize((W, W), Image.LANCZOS).crop((0, 0, W, 1030)), (72, 72) if NOW['ending'] != 'full' else (0, 0), s.mask if NOW['ending'] != 'full' else None)
        if u < .42: return draw.move(before, im, ease(u/.42))
        return im
