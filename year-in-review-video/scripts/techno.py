"""Tech house: dry punchy kick, rolling bass, crisp hats, an echoing minor stab and an acid line whose filter opens through the film. Steady, no drops."""
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, sosfilt
SR = 48000

def compose(path, D, cuts, start, end, big=(), seed=4, key=0, bpm=120):
    st = 60/bpm/4; N = int(D*SR); rng = np.random.default_rng(seed); mk = lambda: np.zeros((N, 2)); drm, bas, syn, ech, wet = mk(), mk(), mk(), mk(), mk(); T = lambda L: np.arange(int(L*SR))/SR; hz = lambda m: 440*2**((m+key-69)/12)
    fl = lambda x, c, k='low', o=2: sosfilt(butter(o, c, k, fs=SR, output='sos'), x); nz = lambda L: rng.normal(size=int(L*SR))
    def add(bus, x, t, g, pan=0, send=0.):
        i = int(round(t*SR))
        if i < 0 or i >= N: return
        x = x[:N-i]; p = (pan+1)*np.pi/4
        for ch, a in ((0, np.cos(p)), (1, np.sin(p))): bus[i:i+len(x), ch] += x*g*a*1.414; wet[i:i+len(x), ch] += x*g*a*send*1.414
    u = T(.30); kick = np.tanh(2.8*np.sin(2*np.pi*(48*u+3.6*(1-np.exp(-u*48))))*np.exp(-u*9))*np.minimum(1, (.30-u)/.05)+.30*fl(nz(.30), 4000, 'high')*np.exp(-u*330)
    def hat(L, d, c=8200): v = T(L); return fl(.7*nz(L)+.2*sum(np.sign(np.sin(2*np.pi*f*v)) for f in (3270, 4410, 5630, 6990, 8350)), c, 'high')*np.exp(-v*d)*np.minimum(1, (L-v)/.008)
    oh, ch, ride = hat(.17, 15), hat(.05, 95), fl(hat(.34, 9, 6000), 12500); v = T(.22); clap = fl(nz(.22), [1100, 6500], 'band')*(sum(np.exp(-np.maximum(0, v-s)*170)*(v >= s) for s in (0, .009, .018))*.5+np.exp(-np.maximum(0, v-.026)*26)*(v >= .026))
    v = T(.07); rim = (np.sin(2*np.pi*1650*v)+.6*np.sin(2*np.pi*2480*v))*np.exp(-v*90); w_ = T(.14); tom = lambda f: np.sin(2*np.pi*(f*w_+.9*(1-np.exp(-w_*40))))*np.exp(-w_*24)
    def bass(m, L): v = T(L); F = hz(m); x = sum(np.sin(2*np.pi*F*k*v)/k*np.exp(-v*3.5*k) for k in range(1, 9)); return np.tanh(1.9*x)*np.minimum(1, v/.003)*np.minimum(1, (L-v)/.012)
    def acid(m, L, cut, acc):
        v = T(L); F = hz(m); fc = cut*(1+(1.6 if acc else .8)*np.exp(-v*16)); x = 0
        for k in range(1, int(min(40, 9000/F))): r = k*F/fc; x = x+np.sin(2*np.pi*F*k*v)/k*(1/(1+r**4)+1.9*np.exp(-((r-1)/.16)**2))
        return np.tanh(x*1.6)*np.exp(-v*5)*np.minimum(1, v/.002)*np.minimum(1, (L-v)/.01)
    def stab(ms, cut, L=.2): v = T(L); return fl(sum(np.sin(2*np.pi*hz(m)*v+2.2*np.exp(-v*14)*np.sin(2*np.pi*hz(m)*2*v))+.4*np.sign(np.sin(2*np.pi*hz(m)*1.004*v)) for m in ms)/len(ms), cut)*np.exp(-v*13)*np.minimum(1, v/.002)*np.minimum(1, (L-v)/.02)
    R = 29; LINE = [0, None, 12, 0, 3, None, 0, 10, 0, 12, None, 0, 7, None, 3, 10]; ROLL = {2: 0, 3: 0, 6: 0, 7: 0, 10: 0, 11: 3, 14: 0, 15: -2}; CH = [[53, 56, 60, 63], [53, 56, 60, 63], [51, 56, 60, 63], [53, 58, 61, 65]]
    bar = 16*st; ph = start % bar; rest = [(b-4*st, b) for b in big if b > start+bar]; In = lambda x: any(a-1e-6 <= x < b-1e-6 for a, b in rest); half = start+(end-start)*.5
    for i in range(int(round(end/st))):
        g = i*st; s = int(round((g-ph)/st)); j = s % 16; b = s//16; on = g >= start-1e-6; f = min(1, max(0, g/end)); brk = In(g); sw = .010 if j % 2 else 0
        if j % 4 == 0 and not brk: add(drm, kick, g, .50)
        if j % 4 == 2: add(drm, oh, g, .15, .1)
        add(drm, ch, g+sw, (.075, .035, .03, .055)[j % 4], -.2)
        if j in (4, 12) and g > bar/2: add(drm, clap, g, .27, 0, .10)
        if j in (5, 11, 14) and on: add(drm, rim, g+sw, .05, .45, .15)
        if j == 13 and b % 2 and on: add(drm, tom(115), g, .13, -.35)
        if j == 15 and b % 4 == 3 and on: add(drm, tom(150), g, .11, .3)
        if g >= half and j % 4 == 2: add(drm, ride, g, .07, .3)
        if j in ROLL and (on or j % 4 == 2) and not brk: add(bas, bass(R+12+(ROLL[j] if b % 2 or j < 11 else 0), st*.92), g+sw, .20 if j % 4 == 2 else .14)
        n = LINE[(s+(b % 4 == 3)*2) % 16]
        if n is not None: add(syn, acid(R+12+n, st*1.1, 260+1500*f**1.3+250*np.sin(2*np.pi*g/(8*bar)), j in (2, 7, 12)), g+sw, .12+.07*f, .22*np.sin(i*.7), .05)
        if on and j in ((3, 10) if b % 2 == 0 else (3, 6, 13)): x = stab(CH[b % 4], 1100+2400*f); add(syn, x, g, .34, -.1, .12); add(ech, x, g, .32, 0)
    for k in range(1, 6): d = int(3*st*k*SR); syn[d:] += np.stack([fl(ech[:-d, c], 3200/k**.5) for c in ((0, 1) if k % 2 else (1, 0))], 1)*.52**k*np.array([1, .55] if k % 2 else [.55, 1])
    for L, g0 in ((min(2.6, D-end), end),): v = T(L); x = stab(CH[0], 3000); add(drm, kick, g0, .66); add(drm, hat(min(1.4, L), 3.5), g0, .10); add(bas, bass(R+12, .4), g0, .3); [add(syn, fl(x, 4200/(k+1)**.6), g0+k*3*st, .34*.66**k, (-1)**k*.5, .25) for k in range(9) if g0+k*3*st < D-.3]
    duck = np.ones(N)
    for g in np.arange(ph % (4*st), end, 4*st):
        if not In(g): i = int(g*SR); v = T(.22); duck[i:i+len(v)] = np.minimum(duck[i:i+len(v)], (1-.7*np.exp(-v*16))[:max(0, N-i)])
    n = T(.9); w = np.stack([fl(fftconvolve(wet[:, i], fl(nz(.9), 6000)*np.exp(-n*7))[:N], 400, 'high') for i in (0, 1)], 1); dk = duck[:, None]; base = drm+bas*dk+syn*(.35+.65*dk); w *= .13*np.sqrt((base**2).mean())/np.sqrt((w**2).mean()); x = base+w
    x = x+1.1*np.stack([fl(x[:, i], 600, 'high', 1) for i in (0, 1)], 1); x *= .18/np.sqrt((x**2).mean()); x = np.where(abs(x) > .48, np.sign(x)*(.48+.34*np.tanh((abs(x)-.48)/.34)), x); t = np.arange(N)/SR
    wavfile.write(path, SR, (x*(np.minimum(1, t/.003)*np.minimum(1, (D-t)/.6))[:, None]*32767).astype('int16'))
