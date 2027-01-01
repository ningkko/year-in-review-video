"""House at 120 BPM: kick on every beat, open hat between beats, clap on two and four, round bass, long chords that breathe with the kick.
The groove never stops for the pictures. Pages are timed in quarter seconds, so they already fall on it."""
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, sosfilt
SR = 48000

def compose(path, D, cuts, start, end, big=(), seed=7, key=0):
    N = int(D*SR); rng = np.random.default_rng(seed); mk = lambda: np.zeros((N, 2)); drm, bas, mus, wet = mk(), mk(), mk(), mk(); T = lambda L: np.arange(int(L*SR))/SR; hz = lambda m: 440*2**((m+key-69)/12)
    fl = lambda x, c, k='low', o=2: sosfilt(butter(o, c, k, fs=SR, output='sos'), x); nz = lambda L: rng.normal(size=int(L*SR))
    def add(bus, x, t, g, pan=0, send=0.):
        i = int(round(t*SR))
        if i < 0 or i >= N: return
        x = x[:N-i]; p = (pan+1)*np.pi/4
        for ch, a in ((0, np.cos(p)), (1, np.sin(p))): bus[i:i+len(x), ch] += x*g*a*1.414; wet[i:i+len(x), ch] += x*g*a*send*1.414
    t = T(.36); kick = np.tanh(2.1*np.sin(2*np.pi*(50*t+3.1*(1-np.exp(-t*36))))*np.exp(-t*8))*np.minimum(1, (.36-t)/.06)+.22*fl(nz(.36), 3500, 'high')*np.exp(-t*260)
    def tone_hat(L, d): u = T(L); return fl(.6*nz(L)+.25*sum(np.sign(np.sin(2*np.pi*f*u)) for f in (3170, 4210, 5430, 6790, 8050, 9310))/2, 7200, 'high')*np.exp(-u*d)*np.minimum(1, (L-u)/.01)
    oh, ch = tone_hat(.24, 9), tone_hat(.07, 75); u = T(.3); clap = fl(nz(.3), [850, 5200], 'band')*(sum(np.exp(-np.maximum(0, u-s)*130)*(u >= s) for s in (0, .011, .022))*.5+np.exp(-np.maximum(0, u-.03)*19)*(u >= .03))
    sh = fl(nz(.08), 6000, 'high')*np.sin(np.pi*T(.08)/.08)**2; u = T(.09); conga = lambda f: np.sin(2*np.pi*(f*u+.4*(1-np.exp(-u*60))))*np.exp(-u*42)
    def organ_bass(m, L=.27): u = T(L); F = hz(m); return np.tanh(1.5*(np.sin(2*np.pi*F*u)+.35*np.sin(4*np.pi*F*u)*np.exp(-u*9)+.12*np.sin(6*np.pi*F*u)*np.exp(-u*18)))*np.exp(-u*2.5)*np.minimum(1, u/.010)*np.minimum(1, (L-u)/.05)
    def rhodes(ms, L):         # long, soft, overlapping
        u = T(L); x = 0
        for j, m in enumerate(ms): F = hz(m); x = x+(np.sin(2*np.pi*F*u+.9*np.exp(-u*2.5)*np.sin(2*np.pi*F*u))+.22*np.sin(4*np.pi*F*u)*np.exp(-u*2))*np.exp(-u*.55)*(1+.12*np.sin(2*np.pi*3.2*u+j))
        return x/len(ms)*np.minimum(1, u/.012)*np.minimum(1, (L-u)/.35)
    def strings(ms, L):
        u = T(L); x = sum(sum(np.sin(2*np.pi*hz(m)*d*k*u+j*k)/k for k in (1, 2, 3, 4)) for j, m in enumerate(ms) for d in (.996, 1, 1.004))/len(ms)/3
        return fl(x, 1900)*np.minimum(1, u/.5)*np.minimum(1, (L-u)/.5)
    CH = [(33, [57, 60, 64, 67, 72]), (40, [55, 59, 62, 64, 71]), (41, [57, 60, 64, 65, 72]), (43, [55, 59, 62, 64, 74])]            # Am7, Em7, Fmaj7, G6, one bar each
    HOOK = [(0, 76), (6, 74), (10, 72), (16, 71), (22, 74), (26, 71), (32, 72), (38, 76), (42, 79), (48, 74), (54, 71), (58, 67)]; phase = start % 2
    for i in range(int(round(end/.125))):
        g = i*.125; s = int(round((g-phase)/.125)); j = s % 16; bar = (s//16) % 4; b, c = CH[bar]; sw = .012 if j % 2 else 0; build = g >= start-1e-6; second = g >= start+(end-start)*.45
        if j % 4 == 0: add(drm, kick, g, .50); 
        if j % 4 == 2: add(drm, oh, g, .105, .12)
        if g >= 1: add(drm, ch, g+sw, .060 if j % 4 == 3 else .035, -.25)
        if j in (4, 12) and g >= 1: add(drm, clap, g, .19, 0, .35)
        if build and j % 2: add(drm, sh, g+sw, .035, .35)
        if build and j in (3, 11, 14): add(drm, conga([320, 240, 400][(3, 11, 14).index(j)]), g+sw, .045, .4, .3)
        if j in (2, 6, 10, 14): add(bas, organ_bass(b+12), g, .34)
        if build and j in (7, 15): add(bas, organ_bass(b+(24 if j == 7 else 19), .13), g+sw, .24)
        if j == 0 or i == 0: add(mus, strings(c, 2.5), g, .16, -.15, .3)
        if j in (0, 6): add(mus, rhodes(c, 2.3 if j else 1.4), g, .30 if j == 0 else .22, .15, .3)
        for h, m in HOOK:
            if s % 64 == h and build: add(mus, rhodes([m], 1.5), g, .13 if not second else .17, .25, .6)
    for k in cuts:
        if k < end and abs((k-phase)/.5-round((k-phase)/.5)) > 1e-3: add(drm, clap, k, .08, 0, .3)
    L = min(2.6, D-end); u = T(L); add(drm, kick, end, .62); add(drm, tone_hat(min(1.6, L), 3), end, .12); add(bas, organ_bass(45, .5), end, .34); add(mus, sum(a*np.sin(2*np.pi*hz(m)*k*u)*np.exp(-u*(1.2+k)) for m in (57, 60, 64, 67, 71, 76) for k, a in ((1, 1), (2, .5), (3, .3)))/6*np.minimum(1, (L-u)/.3), end, .5, 0, .6)
    duck = np.ones(N)
    for g in np.arange(phase % .5, end, .5): i = int(g*SR); u = T(.3); duck[i:i+len(u)] = np.minimum(duck[i:i+len(u)], (1-.6*np.exp(-u*13))[:max(0, N-i)])
    n = T(1.5); w = np.stack([fl(fftconvolve(wet[:, i], fl(nz(1.5), 5000)*np.exp(-n*4.2))[:N], 300, 'high') for i in (0, 1)], 1); dk = duck[:, None]; base = drm+bas*(.45+.55*dk)+mus*dk; w *= .2*np.sqrt((base**2).mean())/np.sqrt((w**2).mean()); x = base+w*dk
    x = x+.7*np.stack([fl(x[:, i], 500, 'high', 1) for i in (0, 1)], 1); x *= .17/np.sqrt((x**2).mean()); x = np.where(abs(x) > .5, np.sign(x)*(.5+.32*np.tanh((abs(x)-.5)/.32)), x); t = np.arange(N)/SR
    wavfile.write(path, SR, (x*(np.minimum(1, t/.004)*np.minimum(1, (D-t)/.8))[:, None]*32767).astype('int16'))
