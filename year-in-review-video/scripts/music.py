"""Original music written to the cuts: every change on screen gets a hit, big pages get a stop before them. Moods: noir, club."""
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, sawtooth, sosfilt
SR = 48000; X = .125

def compose(path, D, cuts, start, end, big, fast, mood='noir', seed=11, key=0):
    """cuts: times of every change. start/end: first card, ending page. big: cuts that deserve weight. fast: [(a,b)] quick runs."""
    N = int(D*SR); rng = np.random.default_rng(seed); house = mood == 'club'; mk = lambda: np.zeros((N, 2)); dry, wet, dr, pl = mk(), mk(), mk(), mk(); cuts = sorted(set(round(c, 3) for c in cuts if c < end)); big = [round(b, 3) for b in big]
    T = lambda L: np.arange(int(L*SR))/SR; nz = lambda L: rng.normal(size=int(L*SR)); hz = lambda m: 440*2**((np.asarray(m)-69)/12)
    fl = lambda x, c, k='low': sosfilt(butter(2, c, k, fs=SR, output='sos'), x)
    def add(x, t, g, pan=0, send=.3, bus=None):
        i = int(round(t*SR))
        if i < 0 or i >= N: return
        x = x[:N-i]; p = (pan+1)*np.pi/4
        for ch, a in ((0, np.cos(p)), (1, np.sin(p))): (dry if bus is None else bus)[i:i+len(x), ch] += x*g*a*1.3; wet[i:i+len(x), ch] += x*g*send*a*1.3
    def kick(L=.45, p=46): t = T(L); return np.tanh(2.6*np.sin(2*np.pi*(p*t+2.6*(1-np.exp(-t*38))))*np.exp(-t*7))
    def snare(): t = T(.3); return np.tanh(2*(.5*np.sin(2*np.pi*176*t)*np.exp(-t*24)+.9*fl(fl(nz(.3), 1100, 'high'), 7000)*np.exp(-t*17)))
    def rim(): t = T(.06); return np.sin(2*np.pi*1720*t)*np.exp(-t*95)+.5*np.sin(2*np.pi*890*t)*np.exp(-t*70)
    def hat(d): return fl(nz(.16), 7000, 'high')*np.exp(-T(.16)*d)
    def pluck(m, b=1., L=1.1): t = T(L); F = hz(m); return sum(a*np.sin(2*np.pi*F*k*(1+.0006*k*k)*d*t)*np.exp(-t*(3+1.7*k)) for d in (1, 1.006) for k, a in ((1, 1), (2, .55*b), (3, .45*b), (5, .25*b), (7, .14*b)))*.5*np.minimum(1, t/.0015)
    def bell(m, L=2.2): t = T(L); F = hz(m); return np.sin(2*np.pi*F*t+3.2*np.exp(-t*4)*np.sin(2*np.pi*F*2.76*t))*np.exp(-t*2.6)
    def stab(m, L=.5): t = T(L); return fl(sum(sawtooth(2*np.pi*hz(m)*d*t) for d in (1, 1.006, .994))/3, 2600)*np.exp(-t*7)*np.minimum(1, t/.004)
    def bass(m, L, a=1.):
        t = T(L); F = hz(m); x = sum(sawtooth(2*np.pi*F*d*t+p) for d, p in ((1, 0), (1.008, 2)))*.5; w = (.5-.5*np.cos(2*np.pi*t/.5))**2
        return np.tanh(1.5*np.sin(2*np.pi*F*t)+1.1*fl(x, 210)+(0 if house else a*.9*fl(x, 1000)*w))*np.minimum(1, t/.008)*np.minimum(1, (L-t)/.05)
    def voice(ms, st):
        L = st*len(ms)+.1; t = T(L); tg = np.array([ms[min(len(ms)-1, int(x/st))] for x in t], float); a = np.exp(-1/(SR*.055)); tg = sosfilt([[1-a, 0, 0, 1, -a, 0]], tg-ms[0])+ms[0]
        ph = 2*np.pi*np.cumsum(hz(tg)*(1+.006*np.sin(2*np.pi*5.3*t)*np.minimum(1, t/.5)))/SR; s = sum(np.sin(k*ph)/k for k in range(1, 14))+.05*rng.normal(size=len(t))
        return sum(g*sosfilt(butter(1, [c*.91, c*1.09], 'band', fs=SR, output='sos'), s) for c, g in ((640, 1), (1080, .7), (2650, .22)))*np.minimum(1, t/.14)*np.minimum(1, (L-t)/.25)
    rise = lambda L: fl(nz(L), 3500)*(T(L)/L)**3
    RT = [41, 37, 44, 39] if house else [38, 39, 38, 37]
    SC = [[65,68,72,75,79],[65,68,73,75,80],[67,72,75,79,80],[67,70,75,77,82]] if house else [[62,65,69,74,76],[63,67,70,74,77],[62,65,69,73,77],[61,64,67,70,76]]
    RT = [r+key for r in RT]; SC = [[n+key for n in c] for c in SC]
    hb = lambda t: int(max(0, t-start)//2) % 4; In = lambda x, w: any(a-1e-6 <= x < b-1e-6 for a, b in w); near = lambda x: any(abs(x-c) < 1e-3 for c in cuts)
    stop = [(b-.5, b) for b in big if b > start+1]+[(end-.5, end)]; slow = [(b, min([c for c in cuts if c > b+.01]+[end])) for b in big if b > start]
    # melody: five notes turning over four beats
    t = .5
    while t < end-1e-6:
        st = int(round(t/X)); c = SC[hb(t)]
        if (st % 5 in (0, 1, 3) if t < start else st % 5 != 2 or In(t, fast)) and not In(t, stop): add(pluck(c[(0, 2, 4, 1, 3)[st % 5]]+(12 if st % 15 == 0 else 0), .4+.6*min(1, t/start)), t+(.012 if st % 2 else 0), (.03+.05*min(1, t/start))*(1.25 if st % 5 == 0 else .8)*(.8 if house else 1), .55*np.sin(st*1.3), .4, pl)
        t += X
    for h in range(int((end-start)//2)+1):
        t0 = start+2*h; r = RT[h % 4]; r = r if r >= 36 else r+12
        for o, L, n in ([(.25+.5*j, .22, 12 if j == 3 else 0) for j in range(4)] if house else [(0,.55,0),(.75,.2,12),(1.,.4,0),(1.5,.22,7),(1.75,.2,1)]):
            g = t0+o
            if g < end and not In(g, stop) and not (In(g, slow) and o not in (0, 1., .25, 1.25)): add(bass(r-12+n if house else r-12+n+(12 if r-12 < 28 else 0), L*(1.7 if In(g, slow) and not house else 1)), g, .25, 0, .04)
        if house:
            for o in (0, .375, .75, 1.25, 1.625):
                if t0+o < end and not In(t0+o, stop): [add(stab(n), t0+o, .05, (j-2)*.3, .5) for j, n in enumerate(SC[h % 4][:4])]
    for st in range(int(start/X), int(end/X)):
        g = st*X; j = (st-int(start/X)) % 16; h = near(g)
        if In(g, stop): continue
        f, sl = In(g, fast), In(g, slow); sw = .014 if st % 2 and not house else 0
        if house:
            if j % 4 == 0 and not h: add(kick(), g, .55, 0, .03, dr)
            if j in (4, 12) and not h: add(snare(), g, .30, 0, .35, dr)
            if j % 4 == 2: add(hat(22), g, .11, .2, .1, dr)
            if f or j % 2: add(hat(110), g, .04, -.3, .1, dr)
        else:
            if not h:
                if sl:
                    if j == 8: add(snare(), g, .36, 0, .5, dr)
                else:
                    if j in ((0, 5, 11) if (st//16) % 2 else (0, 3, 10)): add(kick(), g+sw, .5, 0, .03, dr)
                    if j in (4, 12): add(snare(), g, .36, .05, .25, dr)
                    if j in (7, 9, 14): add(snare(), g+sw, .07, -.2, .3, dr)
            if j in (2, 5, 8, 13) or f: add(rim(), g+sw, .15, .5 if st % 4 < 2 else -.5, .5, dr)
            if st % 2 == 0 and not sl: add(hat(40 if j == 14 else 85), g, .085, .3, .1, dr)
            if f: add(hat(110), g, .055, -.35, .1, dr)
    for b in [start]+[b for b in big if b > start]:
        c = SC[hb(b)]; add(voice([c[3], c[4], c[3], c[2], c[1]], .5), b, .11, -.1, .9)
    for n, c in enumerate(cuts):
        B = c in big or c == round(start, 3); s = SC[hb(c)]; add(kick(.9 if B else .45), c, .85 if B else .62, 0, .06, dr); add(snare(), c, .34 if B else .2, 0, .4, dr); add(bell(s[n % 5]+12, 2.6 if B else 1.), c, .10 if B else .075, .5*(-1)**n, .8)
        if B: add(bell(s[0]-12, 3), c, .13, 0, .8); add(fl(nz(2.4), 4500, 'high')*np.exp(-T(2.4)*2.4), c, .08, .1, .6)
    for c in [start, end]+big: add(rise(1.1), c-1.12, .13, 0, .25)
    add(kick(), .01, .5, 0, .4)
    for z in np.arange(1.5, start-.6, 1.): add(kick(.3, 40), z, .24, 0, .1, dr); add(kick(.3, 40), z+.25, .15, 0, .1, dr)
    add(kick(1.2, 40), end, .95, 0, .1, dr); add(snare(), end, .25, 0, .6, dr)
    for j, m in enumerate([RT[0]-12+12, *SC[0], SC[0][0]+24]): add(bell(m, 3.), end+j*.008, .085, (j-3)*.2, .9); add(pluck(m+12, 1, 1.9), end+j*.02, .06, (3-j)*.2, .8)
    dr = np.tanh(dr*1.3)*.82; n = T(2.8); w = np.stack([fftconvolve(wet[:, i], fl(nz(2.8), 3800)*np.exp(-n*2.1))[:N] for i in (0, 1)], 1); e = mk(); d = int(.375*SR)
    for k, g in ((1, .38), (2, .2), (3, .1)): e[d*k:] += pl[:-d*k][:, ::(-1)**k]*g
    base = dry+dr+pl+e; w *= .34*np.sqrt((base**2).mean())/np.sqrt((w**2).mean()); x = base+w; x = np.tanh(x/np.percentile(abs(x), 99.6))*.72; t = np.arange(N)/SR
    wavfile.write(path, SR, (x*(np.minimum(1, t/.03)*np.minimum(1, (D-t)/.9))[:, None]*32767).astype('int16'))
