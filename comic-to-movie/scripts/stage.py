# Copyright (c) 2026 Arun (arunrktech). MIT License, see LICENSE.
'''The paper stage: backgrounds, puppets, words, beams and bursts, drawn with cairo.

A scene is a function scene(st, t, d): t is seconds since the scene began, d is its length.
st.pick(wide, tall) returns the first value for 16:9 and the second for 9:16, so one scene can serve both.
'''
import math, os, pickle, random
import cairocffi as C
import cv2, numpy as np

UP = 3
HERE = os.path.dirname(os.path.abspath(__file__))


def hexc(h):
    if not isinstance(h, str):
        return tuple(h)
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


RAINBOW = [hexc(x) for x in ('ff5d5d', 'ffa63d', 'ffe14d', '7fdc6a', '55cdf0', '8f8bff', 'ff86cf')]


def clamp(x, a=0., b=1.): return max(a, min(b, x))
def ease(x): x = clamp(x); return x * x * (3 - 2 * x)          # slow in, slow out
def out(x): return 1 - (1 - clamp(x)) ** 3                     # fast start, soft stop
def pop(x): x = clamp(x); return 1 + 3.2 * (x - 1) ** 3 + 2.2 * (x - 1) ** 2  # overshoot, for things that appear
def rnd(*k): return random.Random(repr(k)).uniform(-1, 1)      # same inputs, same wobble
def talk(t, a, b, size=.2):                                     # mouth opening while someone speaks from a to b
    return size * abs(math.sin((t - a) * 11)) * ease((t - a) / .12) * ease((b - t) / .12) if a < t < b else 0


class Stage:
    def __init__(s, W, H, puppets):
        s.W, s.H, s.tall = W, H, H > W
        s.keep, s.P, s.S, s.info, s.bgs, s.off = [], {}, {}, {}, {}, set()
        for n, p in (pickle.load(open(puppets, 'rb')) if puppets else {}).items():
            s.P[n], s.info[n] = s._surf(p['im']), p
            if p['kind'] != 'ink':
                a = cv2.resize(p['im'][..., 3], None, fx=.25, fy=.25, interpolation=cv2.INTER_AREA)
                a = cv2.GaussianBlur(cv2.copyMakeBorder(a, 12, 12, 12, 12, cv2.BORDER_CONSTANT), (0, 0), 3)
                z = np.zeros(a.shape + (4,), np.uint8); z[..., 3] = (a * .42).astype('uint8'); s.S[n] = s._surf(z)
        r = np.random.RandomState(3)
        s.grain = cv2.GaussianBlur(r.randn(H, W).astype('float32'), (0, 0), 1.1); s.grain /= s.grain.std()
        s.surface = C.ImageSurface(C.FORMAT_ARGB32, W, H)
        s.c = C.Context(s.surface)

    def pick(s, wide, tall): return tall if s.tall else wide

    def _surf(s, im):
        b = bytearray(np.ascontiguousarray(im).tobytes()); s.keep.append(b)
        return C.ImageSurface.create_for_data(b, C.FORMAT_ARGB32, im.shape[1], im.shape[0], im.shape[1] * 4)

    # ---- shapes
    def poly(s, pts, col, a=1):
        c = s.c; c.new_path(); c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]; c.close_path()
        c.set_source_rgba(*hexc(col), a); c.fill()

    def paper(s, pts, col):
        'A cut paper shape with a soft shadow.'
        for i in range(6):
            s.c.save(); s.c.translate(3 + i * 1.6, -2 - i * 1.6); s.poly(pts, (0, 0, 0), .05); s.c.restore()
        s.poly(pts, col)

    def mountain(s, x, y, half, col, base=None):
        base = base or s.H; k, h = .26, (base - y) * .26
        s.paper([(x, y), (x - half, base), (x + half, base)], col)
        pts = [(x, y), (x - half * k, y + h)] + [(x - half * k + 2 * half * k * i / 6, y + h + (34 if i % 2 else -10)) for i in range(1, 6)]
        s.poly(pts + [(x + half * k, y + h)], 'f4f1e6')

    def ridge(s, y, col, seed=0, amp=24, step=120):
        s.paper([(-40, s.H + 20)] + [(x, y + amp * rnd(seed, x)) for x in range(-40, s.W + step, step)] + [(s.W + 80, s.H + 20)], col)

    # ---- backgrounds, drawn once and reused
    def bg(s, kind, *cols, zoom=1.05, spin=0):
        '''kind: rays (centre colour, ray colour), hills (sky top, sky bottom, hill), night (top, bottom, hill),
        cave (top, bottom, rock)'''
        key = (kind,) + cols
        if key not in s.bgs:
            s.bgs[key] = s._draw_bg(kind, cols)
        c = s.c; c.save(); c.translate(s.W / 2, s.H / 2); c.rotate(spin); z = zoom * (2.2 if spin else 1); c.scale(z, z)
        c.translate(-s.W / 2, -s.H / 2); c.set_source_surface(s.bgs[key]); c.paint(); c.restore()

    def _draw_bg(s, kind, cols):
        W, H, old = s.W, s.H, s.c
        im = C.ImageSurface(C.FORMAT_ARGB32, W, H); s.c = c = C.Context(im)
        g = C.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, *hexc(cols[0])); g.add_color_stop_rgb(1, *hexc(cols[0] if kind == 'rays' else cols[1])); c.set_source(g); c.paint()
        r = random.Random(repr(cols))
        if kind == 'rays':
            for i in range(20):
                a = i * math.pi / 10
                s.poly([(W / 2, H / 2), (W / 2 + 2600 * math.cos(a), H / 2 + 2600 * math.sin(a)), (W / 2 + 2600 * math.cos(a + .157), H / 2 + 2600 * math.sin(a + .157))], cols[1])
        if kind == 'night':
            for _ in range(110):
                c.arc(r.uniform(0, W), r.uniform(0, H * .75), r.uniform(1.5, 5), 0, 7); c.set_source_rgba(1, .96, .75, r.uniform(.5, 1)); c.fill()
            c.arc(W * .82, H * .17, 85, 0, 7); c.set_source_rgb(*hexc('f7e7a6')); c.fill()
        if kind in ('hills', 'night'):
            far = tuple(.55 * a + .45 * b for a, b in zip(hexc(cols[1]), hexc(cols[2])))
            s.mountain(W * .16, H * .55, s.pick(420, 330), far); s.mountain(W * .86, H * .5, s.pick(460, 360), far); s.ridge(H * .9, cols[2], 1, 34, 160)
        if kind == 'cave':
            x = -60
            while x < W + 80:
                w = r.uniform(90, 190); s.paper([(x, -20), (x + w, -20), (x + w / 2, r.uniform(.08, .28) * H)], cols[2]); x += w * .8
        s.c = old; im.flush()
        a = np.frombuffer(im.get_data(), np.uint8).reshape(H, W, 4).astype('float32')
        a[..., :3] *= (1 + .024 * s.grain)[..., None]; a[..., 3] = 255
        return s._surf(a.clip(0, 255).astype('uint8'))

    def ground(s, y, col, seed=7):
        'A strip of ground in front, which hides where half drawn bodies end.'
        key = ('ground', y, col, seed)
        if key not in s.bgs:
            old, im = s.c, C.ImageSurface(C.FORMAT_ARGB32, s.W, s.H); s.c = C.Context(im); s.ridge(y, col, seed); s.c = old; s.bgs[key] = im
        c = s.c; c.save(); c.translate(s.W / 2, s.H / 2); c.scale(1.05, 1.05); c.translate(-s.W / 2, -s.H / 2); c.set_source_surface(s.bgs[key]); c.paint(); c.restore()

    # ---- puppets
    def size(s, n): im, p = s.P[n], s.info[n]; return im.get_width() / UP, im.get_height() / UP
    def centre(s, n): (w, h), (x, y) = s.size(n), s.info[n]['at']; return x + w / 2, y + h / 2

    def _part(s, n, tint=None, shadow=True, ink=(.15, .15, .2)):
        c, (ox, oy) = s.c, s.info[n]['at']
        if shadow and n in s.S:
            c.save(); c.translate(ox + 3.5, oy + 5); c.scale(4 / UP, 4 / UP); c.set_source_surface(s.S[n], -12, -12); c.paint(); c.restore()
        c.save(); c.translate(ox, oy); c.scale(1 / UP, 1 / UP)
        if s.info[n]['kind'] == 'ink':
            c.set_source_rgb(*hexc(tint or ink)); c.mask_surface(s.P[n], 0, 0)
        else:
            c.set_source_surface(s.P[n], 0, 0); c.get_source().set_filter(C.FILTER_BILINEAR); c.paint()
            if tint:
                c.set_operator(C.OPERATOR_MULTIPLY); c.set_source_rgba(*hexc(tint[0]), tint[1]); c.mask_surface(s.P[n], 0, 0)
        c.restore()

    def puppet(s, n, x, y, scale=1, rot=0, mouth=0, flip=False, squash=1, tint=None, anchor=None, shadow=True):
        '''Draw a puppet with its anchor (page coordinates, default its centre) at x, y.
        mouth opens the jaw, in radians, when the cutout has a top part. tint is (colour, strength).'''
        if abs(scale) < .01: return
        c, (ax, ay) = s.c, anchor or s.centre(n)
        c.save(); c.translate(x, y); c.rotate(rot); c.scale(-scale if flip else scale, scale * max(squash, .05)); c.translate(-ax, -ay)
        top = n + '.top'
        if top in s.P:
            (hx, hy), (sx, sy) = s.info[n]['hinge'], s.info[n]['snout']
            sgn = -1 if sx > hx else 1; m = sgn * mouth
            rx, ry = hx + (sx - hx) * math.cos(m) - (sy - hy) * math.sin(m), hy + (sx - hx) * math.sin(m) + (sy - hy) * math.cos(m)
            s.poly([(hx, hy + 12), (sx + sgn * 8, sy + 22), (sx, sy), (rx, ry), (hx, hy)], (.62, .10, .14))
            s._part(n, tint, shadow)
            c.translate(hx, hy); c.rotate(m); c.translate(-hx, -hy); s._part(top, tint, False)
        else:
            s._part(n, tint, shadow)
        c.restore()

    def at(s, n, x, y, scale, page_point, rot=0, flip=False, anchor=None):
        'Where a point on the page lands on screen, for example a mouth that fires a beam.'
        ax, ay = anchor or s.centre(n); dx, dy = (page_point[0] - ax) * scale * (-1 if flip else 1), (page_point[1] - ay) * scale
        return x + dx * math.cos(rot) - dy * math.sin(rot), y + dx * math.sin(rot) + dy * math.cos(rot)

    def word(s, n, x, y, scale, t, stay=1e9, tilt=0):
        'Pop a hand drawn word in at t=0. Words that leave the frame are recorded and reported by render.py check.'
        if t <= 0 or t >= stay: return
        w, h = s.size(n); w, h = w * scale / 2 - 14 * scale, h * scale / 2 - 14 * scale
        if t > .35 and (x - w < 6 or x + w > s.W - 6 or y - h < 6 or y + h > s.H - 6): s.off.add(n)
        k = pop(t / .28) * (clamp((stay - t) / .15) if stay < 1e8 else 1); q = int(t * 8)
        s.puppet(n, x, y, scale * max(k, .02), tilt + .02 * rnd(q, n))

    # ---- lettering
    def text(s, txt, x, y, size, col, t=9, outline=(.1, .09, .2)):
        c, gap = s.c, size * .03; c.select_font_face('Bangers'); c.set_font_size(size)
        col = RAINBOW if col == 'rainbow' else hexc(col)
        wide = c.text_extents(txt)[4] + gap * (len(txt) - 1); px = x - wide / 2
        if t > .35 + .07 * len(txt) and (px < 6 or px + wide > s.W - 6): s.off.add(txt)
        for i, ch in enumerate(txt):
            adv = c.text_extents(ch)[4]; k = t - i * .07
            if k > 0 and ch != ' ':
                z = max(pop(k / .25), .01); q = int(t * 8)
                c.save(); c.translate(px + adv / 2 + 1.5 * rnd(q, i, txt), y - size * .36 + 1.5 * rnd(q, i, 2)); c.rotate(.03 * math.sin(i * 2.1)); c.scale(z, z)
                c.new_path(); c.move_to(-adv / 2, size * .36); c.text_path(ch); c.set_line_join(C.LINE_JOIN_ROUND); c.set_source_rgb(*outline); c.set_line_width(size * .13); c.stroke_preserve()
                c.set_source_rgb(*(col[i % len(col)] if isinstance(col, list) else col)); c.fill(); c.restore()
            px += adv + gap

    # ---- effects
    def shake(s, amount, t): s.c.translate(amount * rnd(int(t * 30), 1), amount * rnd(int(t * 30), 2))
    def flash(s, a, col=(1, 1, 1)):
        if a > 0: s.c.set_source_rgba(*hexc(col), clamp(a)); s.c.paint()

    def burst(s, x, y, r, col, t, points=11, a=1, inner=.5):
        q = int(t * 12)
        s.poly([(x + (r * (1 + .18 * rnd(q, i)) if i % 2 == 0 else r * inner) * math.cos(math.pi * i / points + q * .4),
                 y + (r * (1 + .18 * rnd(q, i)) if i % 2 == 0 else r * inner) * math.sin(math.pi * i / points + q * .4)) for i in range(2 * points)], col, a)

    def boom(s, x, y, r, t):
        s.burst(x, y, r, 'f2592a', t); s.burst(x, y, r * .75, 'ffb326', t + .3); s.burst(x, y, r * .45, 'fff7bf', t + .6)

    def beam(s, a, b, width, col, t, grow=1., seed=0):
        'A crackling beam from a to b. grow runs 0 to 1 as it shoots out.'
        c = s.c; b = (a[0] + (b[0] - a[0]) * grow, a[1] + (b[1] - a[1]) * grow); L = math.hypot(b[0] - a[0], b[1] - a[1])
        if L < 2: return
        ux, uy, q, n = (b[0] - a[0]) / L, (b[1] - a[1]) / L, int(t * 15), max(3, int(L / 55)); col = hexc(col)
        def line(amp, k):
            c.new_path(); c.move_to(*a)
            for i in range(1, n):
                o = amp * rnd(q, i, k, seed); c.line_to(a[0] + ux * L * i / n - uy * o, a[1] + uy * L * i / n + ux * o)
            c.line_to(*b)
        c.save(); c.set_line_join(C.LINE_JOIN_ROUND); c.set_line_cap(C.LINE_CAP_ROUND); c.set_operator(C.OPERATOR_ADD)
        for m, al in ((2.6, .1), (1.9, .14), (1.4, .2)): line(0, 0); c.set_source_rgba(*col, al); c.set_line_width(width * m); c.stroke()
        c.set_operator(C.OPERATOR_OVER)
        line(width * .22, 1); c.set_source_rgb(*col); c.set_line_width(width); c.stroke()
        line(width * .15, 2); c.set_source_rgb(1, 1, 1); c.set_line_width(width * .45); c.stroke()
        for k in (3, 4): line(width * 1.1, k); c.set_source_rgba(.13, .12, .2, .75); c.set_line_width(max(2.2, width * .06)); c.stroke()
        c.restore()

    def dizzy(s, x, y, rx, t, n=5, r=26):
        'Stars circling a bumped head.'
        for i in range(n):
            a = t * 4 + i * 2 * math.pi / n; X, Y, z = x + rx * math.cos(a), y + rx * .28 * math.sin(a), r * (1 + .25 * math.sin(a))
            s.poly([(X + (z if j % 2 == 0 else z * .45) * math.cos(j * math.pi / 5 + t * 3), Y + (z if j % 2 == 0 else z * .45) * math.sin(j * math.pi / 5 + t * 3)) for j in range(10)], 'ffd926')

    def confetti(s, t, n=120):
        for i in range(n):
            y = -60 - 1500 * abs(rnd(i, 1)) + t * (420 + 170 * rnd(i, 2)) * 1.4
            if -20 < y < s.H + 20:
                c = s.c; c.save(); c.translate(s.W * (.5 + .5 * rnd(i, 3)) + 30 * math.sin(t * 3 + i), y); c.rotate(t * 6 * rnd(i, 4)); c.scale(1, .3 + .7 * abs(math.sin(t * 6 + i)))
                c.rectangle(-13, -8, 26, 16); c.set_source_rgb(*RAINBOW[i % 7]); c.fill(); c.restore()
