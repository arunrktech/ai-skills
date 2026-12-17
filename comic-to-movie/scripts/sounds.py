# Copyright (c) 2026 Arun (arunrktech). MIT License, see LICENSE.
'''Cartoon sounds and simple tunes made from maths, so there are no samples to license.

Every function returns a mono array at 44100 Hz. render.py mixes the CUES listed in scenes.py.'''
import numpy as np
from scipy.signal import butter, fftconvolve, sosfilt

R = 44100
_r = np.random.RandomState(1)
def T(d): return np.arange(int(d * R)) / R
def noise(n): return _r.randn(n)
def filt(x, kind, f, o=2): return sosfilt(butter(o, f, kind, fs=R, output='sos'), x)
def norm(x): return x / (np.abs(x).max() + 1e-9)
def env(n, a, r):
    e = np.ones(n); a, r = min(int(a * R), n), min(int(r * R), n); e[:a] = np.linspace(0, 1, a); e[n - r:] *= np.linspace(1, 0, r) ** 1.5; return e
def saw(f): return 2 * ((np.cumsum(f) / R) % 1) - 1
def hz(m): return 440 * 2 ** ((m - 69) / 12)

def roar(d=1.6, f=95):
    t = T(d); u = t / d; w = np.interp(t, np.linspace(0, d, int(d * 28) + 2), noise(int(d * 28) + 2))
    f0 = f * (1 + .75 * np.sin(np.pi * u ** .6)) * (1 + .05 * w); x = saw(f0) + .7 * saw(f0 * 1.51) + .5 * saw(f0 * .5)
    x = x * (1 + .5 * np.sign(np.sin(2 * np.pi * 31 * t))) + .9 * filt(noise(len(t)), 'band', [300, 2500])
    return norm(np.tanh(3 * norm(filt(x, 'band', [180, 700]) * 1.2 + filt(x, 'band', [900, 1700]) * .8 + filt(x, 'band', [2300, 3300]) * .35))) * env(len(t), .06, d * .45)
def boom(d=1.6, f=70):
    t = T(d); x = 1.3 * np.sin(2 * np.pi * (f * .45 * t + f * .6 / 7 * (1 - np.exp(-7 * t)))) * np.exp(-3.2 * t) + 1.6 * filt(noise(len(t)), 'low', 900) * np.exp(-5 * t) + .5 * filt(noise(len(t)), 'band', [1500, 6000]) * np.exp(-22 * t)
    return norm(np.tanh(1.6 * x)) * env(len(t), .002, .3)
def beam(d=2., f=110):
    t = T(d); x = saw(f + 6 * np.sin(2 * np.pi * 7 * t)) + .7 * saw(np.full(len(t), f * 2.02)) + .4 * saw(np.full(len(t), f * 3.01))
    return norm(np.tanh(filt(x, 'band', [200, 3800]) * (1 + .5 * np.sin(2 * np.pi * 23 * t)) + .3 * filt(noise(len(t)), 'band', [2500, 8000]))) * env(len(t), .05, .2)
def zap(d=.6): t = T(d); return norm(filt(noise(len(t)) * (_r.rand(len(t)) > .6), 'high', 1500) * (.4 + .6 * (np.sin(2 * np.pi * 38 * t) > 0)) + .5 * saw(np.full(len(t), 120.))) * env(len(t), .002, .2)
def popp(f=500): t = T(.13); return np.sin(2 * np.pi * np.cumsum(f + f * 1.6 * t / .13) / R) * np.exp(-22 * t) * env(len(t), .003, .03)
def boing(f=170, d=.55): t = T(d); p = 2 * np.pi * np.cumsum(f * (1 + 1.1 * np.exp(-5 * t) * np.abs(np.sin(2 * np.pi * (9 - 6 * t) * t)))) / R; return np.sin(p + 2.5 * np.sin(p)) * np.exp(-5 * t) * env(len(t), .004, .1)
def slide(a=400, b=1600, d=.6): t = T(d); p = 2 * np.pi * np.cumsum(a * (b / a) ** (t / d) * (1 + .01 * np.sin(2 * np.pi * 9 * t))) / R; return (np.sin(p) + .2 * np.sin(3 * p)) * env(len(t), .02, .08)
def whoosh(d=.6, lo=400, hi=3000): t = T(d); return norm(filt(noise(len(t)), 'band', [lo, hi]) * np.sin(np.pi * t / d) ** 2)
def splash(d=1.): return norm(whoosh(d, 400, 6000)[:int(d * R)] + .8 * filt(boom(d, 90), 'low', 1500))
def bell(f=1568, d=.9): t = T(d); return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-5 * t)) * np.exp(-3.2 * t)
def voice(d=.4, f=300, vowel=(700, 1150, 2500)): t = T(d); x = saw(f * (1 - .15 * t / d)); return norm(sum(filt(x, 'band', [v * .85, v * 1.15]) for v in vowel)) * env(len(t), .02, d * .5)
def giggle(f=520, n=6):
    y = np.zeros(int((n * .15 + .3) * R))
    for k in range(n): v = voice(.12, f * (1.15 - .05 * k), (900, 1400, 2800)); i = int(k * .15 * R); y[i:i + len(v)] += v
    return norm(y)
def uhoh(): return np.concatenate([voice(.22, 300, (600, 1000, 2500)), np.zeros(int(.07 * R)), voice(.4, 215, (450, 850, 2400))])
def wahwah():
    y = np.zeros(int(2.2 * R))
    for k, (f, d) in enumerate(((233, .36), (220, .36), (208, .36), (196, 1.))):
        t = T(d); x = saw(f * (1 + .012 * np.sin(2 * np.pi * 6 * t))); w = .5 - .5 * np.cos(2 * np.pi * t / d); v = norm(filt(x, 'band', [300, 700]) * (1 - .5 * w) + filt(x, 'band', [900, 1700]) * w) * env(len(t), .03, .12); i = int(.4 * k * R); y[i:i + len(v)] += v
    return y
def chomp(): return norm(np.concatenate([filt(noise(int(.07 * R)), 'band', [500, 3500]) * env(int(.07 * R), .004, .05), np.zeros(int(.03 * R)), filt(noise(int(.09 * R)), 'band', [300, 2200]) * env(int(.09 * R), .003, .07)]))

SOUNDS = dict(roar=roar, boom=boom, beam=beam, zap=zap, pop=popp, boing=boing, slide=slide, whoosh=whoosh, splash=splash, bell=bell, voice=voice, giggle=giggle, uhoh=uhoh, wahwah=wahwah, chomp=chomp)

# ---- band
def pluck(m, d=.35): t = T(d); f = hz(m); return (np.sin(2 * np.pi * f * t) + .35 * np.sin(8 * np.pi * f * t) * np.exp(-25 * t)) * np.exp(-8 * t) * env(len(t), .003, .05)
def bass(m, d=.3): t = T(d); return filt(saw(np.full(len(t), hz(m))) + np.sin(2 * np.pi * hz(m) * t), 'low', 600) * env(len(t), .006, .08)
def brass(ms, d=.3): t = T(d); return filt(sum(saw(np.full(len(t), hz(m) * k)) for m in ms for k in (.997, 1.003)), 'low', 2200) / len(ms) * env(len(t), .03, .12)
def kick(): t = T(.3); return np.sin(2 * np.pi * (48 * t + 5 * (1 - np.exp(-28 * t)))) * np.exp(-11 * t)
def snare(): t = T(.2); return (.7 * filt(noise(len(t)), 'high', 1200) + .5 * np.sin(2 * np.pi * 190 * t)) * np.exp(-19 * t)
def hat(): t = T(.05); return filt(noise(len(t)), 'high', 7000) * np.exp(-70 * t)

class Mix:
    def __init__(s, seconds): s.n = int(seconds * R); s.fx, s.mu = np.zeros((s.n + 3 * R, 2)), np.zeros((s.n + 3 * R, 2))
    def add(s, bus, x, t, gain=1., pan=0.):
        i = max(0, int(t * R)); x = x[:max(0, len(bus) - i)]
        bus[i:i + len(x), 0] += x * gain * np.sqrt((1 - pan) / 2) * 1.2; bus[i:i + len(x), 1] += x * gain * np.sqrt((1 + pan) / 2) * 1.2
    def tune(s, style, a, b):
        'style: happy, sneaky, battle or quiet, from second a to second b'
        z = lambda x, t, g, p=0: s.add(s.mu, x, t, g, p); i, t = 0, a
        if style == 'quiet': return
        step = dict(happy=.215, sneaky=.26, battle=.19)[style]
        song = {0: 67, 1: 67, 2: 69, 3: 72, 5: 69, 6: 67, 8: 64, 9: 64, 10: 67, 11: 69, 13: 67, 16: 65, 17: 65, 18: 67, 19: 69, 21: 67, 22: 65, 24: 64, 25: 62, 26: 60, 27: 62, 28: 64, 30: 67}
        creep = [0, None, 7, None, 8, None, 7, 3, 0, None, 6, None, 7, None, 3, None]
        while t < b - .06:
            if style == 'happy':
                r = (48, 48, 45, 45, 41, 41, 43, 43)[(i // 4) % 8]
                if i % 32 in song: z(pluck(song[i % 32]), t, .34, -.15)
                z(bass(r - (5 if i % 4 == 2 else 0)), t, .32) if i % 2 == 0 else z(brass([r + 12, r + 16, r + 19], step * .5), t, .11, .2)
                if i % 4 == 0: z(kick(), t, .5)
                if i % 4 == 2: z(snare(), t, .22)
            elif style == 'sneaky':
                if creep[i % 16] is not None: z(pluck(57 + creep[i % 16]), t, .3, -.2)
                if i % 4 == 0: z(bass(45 - (5 if i % 16 >= 8 else 0), .25), t, .22)
            else:
                r = 40 + (0, 0, -4, -2)[(i // 8) % 4]; z(bass(r + (12 if i % 8 in (3, 6) else 0), step * .9), t, .3)
                if i % 8 in (0, 3, 4): z(kick(), t, .6)
                if i % 8 in (2, 6): z(snare(), t, .28)
                if i % 8 in (0, 3): z(brass([r + 24, r + 27, r + 31], .25), t, .2)
            z(hat(), t, .12, .3); t += step; i += 1
    def finish(s):
        room = noise(int(.6 * R)) * np.exp(-8 * T(.6)); room /= np.sqrt((room ** 2).sum())
        for c in (0, 1): s.fx[:, c] += .14 * fftconvolve(s.fx[:, c], room)[:len(s.fx)]
        loud = filt(np.convolve(np.abs(s.fx).max(1), np.ones(2205) / 2205, 'same'), 'low', 4, 1)
        m = (s.fx * .75 + s.mu * .95 * (1 - .4 * np.clip(2 * loud, 0, 1))[:, None])[:s.n]
        k = min(int(.4 * R), len(m)); m[-k:] *= np.linspace(1, 0, k)[:, None]
        level = np.sqrt(np.convolve((m ** 2).mean(1), np.ones(int(1.5 * R)) / int(1.5 * R), 'same')) + 1e-4
        m = m * np.clip((.2 / level) ** .45, .6, 1.8)[:len(m), None]
        m = np.tanh(m / (np.percentile(np.abs(m), 99.7) + 1e-9) * .85); return m * .89 / np.abs(m).max()
