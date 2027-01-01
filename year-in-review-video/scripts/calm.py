"""Quiet original music: each change on screen is one felt-piano note, so the cuts play the tune. No drops, risers or big drums."""
import numpy as np
from scipy.io import wavfile
from scipy.signal import butter, fftconvolve, sosfilt
SR = 48000

def compose(path, D, cuts, start, end, big=(), seed=5, key=0):
    N = int(D*SR); rng = np.random.default_rng(seed); dry, wet = np.zeros((N, 2)), np.zeros((N, 2)); T = lambda L: np.arange(int(L*SR))/SR; hz = lambda m: 440*2**((m-69)/12)
    fl = lambda x, c, k='low': sosfilt(butter(2, c, k, fs=SR, output='sos'), x)
    def add(x, t, g, pan=0, send=.35):
        i = int(round(t*SR))
        if i < 0 or i >= N: return
        x = x[:N-i]; p = (pan+1)*np.pi/4
        for ch, a in ((0, np.cos(p)), (1, np.sin(p))): dry[i:i+len(x), ch] += x*g*a*1.4; wet[i:i+len(x), ch] += x*g*a*send*1.4
    def felt(m, L=3.2):
        t = T(L); F = hz(m); x = sum(a*np.sin(2*np.pi*F*k*(1+.0004*k*k)*d*t)*np.exp(-t*(.9+.55*k+F/900)) for d in (1, 1.0012) for k, a in ((1, 1), (2, .42), (3, .2), (4, .09), (5, .04)))*.5
        return (x+fl(rng.normal(size=len(t)), 500)*.5*np.exp(-t*60))*np.minimum(1, t/.007)*np.minimum(1, (L-t)/.3)
    def pad(m, L):
        t = T(L); F = hz(m); return sum(np.sin(2*np.pi*F*d*t+p) for d, p in ((1, 0), (1.003, 1), (.997, 2), (2.001, 3)))/4*np.minimum(1, t/1.2)*np.minimum(1, (L-t)/1.2)
    def bass(m, L): t = T(L); F = hz(m); return (np.sin(2*np.pi*F*t)+.25*np.sin(4*np.pi*F*t)*np.exp(-t*4))*np.minimum(1, t/.02)*np.minimum(1, (L-t)/.25)*np.exp(-t*.5)
    def pulse(): t = T(.3); return np.sin(2*np.pi*(52*t+.5*(1-np.exp(-t*30))))*np.exp(-t*13)*np.minimum(1, t/.004)
    def brush(): t = T(.16); return fl(fl(rng.normal(size=len(t)), 3500, 'high'), 9000)*np.sin(np.pi*t/.16)**2
    CH = [(45, [60, 64, 67, 71]), (41, [60, 64, 69, 71]), (38, [60, 65, 69, 76]), (40, [59, 62, 67, 74])]; CH = [(b+key, [n+key for n in c]) for b, c in CH]      # Am9, Fmaj7#11, Dm9, Em7
    TUNE = [76, 74, 71, 72, 67, 69, 71, 64, 67, 72, 74, 71, 69, 76, 79, 78, 74, 71]; at = lambda t: CH[int(max(0, t-start)//4) % 4] if t >= start else CH[0]
    t0 = start-4*np.ceil(start/4)
    for b in range(int((end-t0)//4)+1):
        t = t0+4*b; lo, c = at(max(t, 0)+.01); L = min(4.8, D-max(t, 0))
        for j, n in enumerate(c): add(pad(n, L), max(t, 0), .030, (j-1.5)*.45, .6)
        for o, g in ((0, .15), (2.5, .09)):
            if t+o >= start-.01 and t+o < end: add(bass(lo, 1.9), t+o, g, 0, .05)
    for i, t in enumerate(np.arange(start, end-.1, .5)):
        if i % 2 == 0: add(pulse(), t, .17, 0, .05)
        if i % 2: add(brush(), t, .035, .3, .2)
        if i % 8 == 5: add(brush(), t+.25, .022, -.3, .2)
    for i, t in enumerate((0., 1.5, 2.5)):
        if t < start-.6: add(felt([69, 76, 71][i]+key), t, .13, [-.2, .25, 0][i])
    k = 0
    for c in sorted(set(round(c, 3) for c in cuts if c < end-.01)):
        scale = {(n+j*12) % 12 for n in at(c)[1] for j in (0,)}; m = TUNE[k % len(TUNE)]+key; m = min((n for n in range(m-4, m+5) if n % 12 in scale), key=lambda n: abs(n-m)); k += 1
        add(felt(m), c, .17, .35*np.sin(k*1.7))
        if any(abs(c-b) < .01 for b in big): add(felt(m-12, 4), c, .13, -.2); add(felt(at(c)[0], 4), c, .13, 0)
    for j, n in enumerate((45, 57, 64, 67, 71, 76)): add(felt(n+key, min(4.5, D-end)), end+j*.07, .12, (j-2.5)*.2, .6)
    n = T(3.); w = np.stack([fftconvolve(wet[:, i], fl(rng.normal(size=len(n)), 3000)*np.exp(-n*1.9))[:N] for i in (0, 1)], 1); w *= .45*np.sqrt((dry**2).mean())/np.sqrt((w**2).mean()); x = dry+w; x *= .125/np.sqrt((x**2).mean()); x = np.where(abs(x) > .5, np.sign(x)*(.5+.32*np.tanh((abs(x)-.5)/.32)), x); t = np.arange(N)/SR
    wavfile.write(path, SR, (x*(np.minimum(1, t/.02)*np.minimum(1, (D-t)/1.2))[:, None]*32767).astype('int16'))
