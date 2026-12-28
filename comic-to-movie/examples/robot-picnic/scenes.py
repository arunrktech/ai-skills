# Copyright (c) 2026 Arun (arunrktech). MIT License, see LICENSE.
'''Robot Picnic: a 22 second example. Bolt has a sandwich. Gloop wants it. They share.'''
import math
from stage import clamp, ease, out, pop, rnd, talk


def title(st, t, d):
    st.bg('night', '1b1f4a', '37357a', '1c2350')
    st.text('ROBOT PICNIC', st.W / 2, st.pick(480, 760), st.pick(260, 170), 'rainbow', t - .2)
    st.text('A PENCIL DRAWN MOVIE', st.W / 2, st.pick(650, 900), st.pick(100, 90), 'fff7dc', (t - 1.2) * 2)


def lunch(st, t, d):
    st.bg('hills', '8fd0ee', 'd4eff5', '5b9c5a')
    hop = -22 * abs(math.sin(t * 4))
    st.puppet('bolt', st.pick(560, 340), st.pick(620, 1230) + hop, st.pick(1.5, 1.6), .03 * math.sin(t * 4), mouth=.04 + talk(t, .6, 2, .25))
    st.puppet('sandwich', st.pick(1130, 760), st.pick(560, 900) + hop, st.pick(1.2, 1.2), .06 * math.sin(t * 3))
    if t > 2.2:  # Gloop slides in
        st.puppet('gloop', st.pick(1600, 820) + 900 * (1 - out((t - 2.2) / .6)), st.pick(700, 1440), st.pick(1.3, 1.2), .05 * math.sin(t * 5), squash=1 + .05 * math.sin(t * 9))
    st.word('yum', st.pick(1100, 540), st.pick(240, 420), 1.3, t - .7, 1.7)
    st.word('mine', st.pick(1380, 540), st.pick(260, 420), st.pick(1.2, 1.4), t - 3.0)
    st.ground(st.pick(1000, 1640), '467f4b')


def battle(st, t, d):
    on = t > .9; st.shake(8 if on else 0, t); st.bg('night', '2a2060', 'a04a6e', '2b1b45')
    bx, by, bs = st.pick(400, 330), st.pick(660, 1300), 1.5; gx, gy, gs = st.pick(1500, 760), st.pick(660, 620), 1.4
    st.puppet('bolt', bx, by, bs, mouth=.05 + .3 * ease((t - .7) / .2)); st.puppet('gloop', gx, gy, gs, .04 * math.sin(t * 6))
    if on:
        a, b = st.at('bolt', bx, by, bs, (440, 350)), st.at('gloop', gx, gy, gs, (830, 520)); k = .5 + .15 * math.sin(t * 2.5); p = (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k); g = ease((t - .9) / .2)
        st.beam(a, p, 42, '40ccff', t, g); st.beam(b, p, 36, '7dff5c', t, g, 5)
        if g >= 1: st.boom(p[0], p[1], 130 + 20 * math.sin(t * 30) + 120 * ease((t - 3) / 1.5), t)
    st.word('zap', st.pick(960, 560), st.pick(210, 260), 1.5, t - 1.3)
    st.ground(st.pick(1000, 1700), '2b1b45'); st.flash((t - d + .25) / .25)


def share(st, t, d):
    st.bg('rays', 'ffc56e', 'ffd98a'); hop = abs(math.sin(t * 5)); st.flash(1 - t / .3)
    st.puppet('bolt', st.pick(430, 320), st.pick(690, 1250) - 30 * hop, st.pick(1.4, 1.35), .05 * math.sin(t * 5), mouth=.2 * hop)
    st.puppet('gloop', st.pick(1480, 790), st.pick(720, 1360) - 30 * (1 - hop), 1.2, -.05 * math.sin(t * 5))
    for s in (-1, 1):  # two halves of one sandwich
        c = st.c; x = st.W / 2 + s * (4 + st.pick(90, 40) * ease((t - .8) / .4)); c.save(); c.rectangle(0 if s < 0 else x, 0, x if s < 0 else st.W, st.H); c.clip()
        st.puppet('sandwich', x, st.pick(600, 680), 1.2 * pop(t / .3)); c.restore()
    st.word('yum', st.W / 2, st.pick(860, 1690), 1.3, t - 1.6)
    st.confetti(t - .6); st.text('FRIENDS SHARE!', st.W / 2, st.pick(240, 420), st.pick(210, 170), 'rainbow', t - 1.2)


SCENES = [(title, 4), (lunch, 5.5), (battle, 5.5), (share, 6)]
SHORT = [(lunch, .4, 4.6), (battle, .5, 5), (share, 0, 5)]
CUES = {
    'title': [(.2 + .07 * k, 'pop', {'f': 380 + 45 * k}, .4, -.5 + .09 * k) for k in range(11)] + [(1.2, 'bell', {}, .2)],
    'lunch': [(.6, 'voice', {'d': .9, 'f': 170}, .5, -.4), (.7, 'pop', {}, .4), (2.2, 'slide', {'a': 900, 'b': 250}, .3, .5), (2.7, 'boing', {}, .5, .5), (3.0, 'voice', {'d': .8, 'f': 120}, .6, .4), (4.1, 'uhoh', {}, .45, -.4)],
    'battle': [(.6, 'roar', {'d': 1.2, 'f': 120}, .6, -.5), (.9, 'beam', {'d': 4.5}, .35, -.3), (.9, 'beam', {'d': 4.5, 'f': 220}, .2, .4), (1.2, 'zap', {}, .6), (1.3, 'boom', {}, .8), (3.2, 'boom', {'f': 90}, .6, .4)],
    'share': [(0, 'boom', {'d': 2.2}, 1.), (.8, 'chomp', {}, .8), (1.2, 'giggle', {}, .4, -.4), (1.6, 'pop', {'f': 700}, .4), (2.4, 'giggle', {'f': 420}, .35, .4)],
}
TUNES = {'title': 'happy', 'lunch': 'sneaky', 'battle': 'battle', 'share': 'happy'}
