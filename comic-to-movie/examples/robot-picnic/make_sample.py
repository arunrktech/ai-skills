#!/usr/bin/env python3
# Copyright (c) 2026 Arun (arunrktech). MIT License, see LICENSE.
'''Draws a made up comic page on graph paper, so the example runs without anyone's real drawing.
  python3 make_sample.py photo.jpg'''
import sys
import cv2, numpy as np
r = np.random.RandomState(4)
H, W = 1200, 1600
im = np.full((H, W, 3), (214, 226, 232), np.float32)
for v in range(20, 1600, 36):
    cv2.line(im, (v, 0), (v + 14, H), (196, 186, 182), 2, cv2.LINE_AA); cv2.line(im, (0, v), (W, v - 12), (196, 186, 182), 2, cv2.LINE_AA)

def stroke(pts, w=5, close=False):
    p = [np.array(q, float) for q in (pts + pts[:1] if close else pts)]; line = []
    for a, b in zip(p, p[1:]):
        n = max(2, int(np.hypot(*(b - a)) / 14)); line += [a + (b - a) * i / n + r.randn(2) * 1.1 for i in range(n)]
    line.append(p[-1]); cv2.polylines(im, [np.int32(line)], False, (62, 56, 54), w, cv2.LINE_AA)
def oval(x, y, a, b, w=5): stroke([(x + a * np.cos(t), y + b * np.sin(t)) for t in np.linspace(0, 6.4, 26)], w)

# Bolt the robot: a boxy head whose top lifts when he talks
stroke([(200, 330), (200, 200), (430, 190), (440, 330)], close=True); stroke([(200, 330), (440, 330), (436, 400), (212, 404)], close=True)
for x in range(225, 430, 34): stroke([(x, 331), (x + 14, 356), (x + 28, 331)], 4)
oval(270, 255, 27, 30); oval(365, 250, 27, 30); oval(276, 260, 7, 9, 7); oval(371, 255, 7, 9, 7)
stroke([(315, 194), (318, 130)]); oval(318, 112, 17, 17)
stroke([(240, 404), (226, 640), (424, 640), (408, 402)]); oval(325, 520, 48, 48); stroke([(303, 520), (322, 541), (352, 500)])
stroke([(232, 470), (150, 560), (170, 590)]); stroke([(414, 470), (520, 430), (548, 452)])
# Gloop the blob
stroke([(820, 640), (800, 500), (850, 380), (960, 330), (1080, 372), (1130, 490), (1120, 640), (1080, 610), (1040, 648), (990, 612), (940, 650), (890, 612)], close=True)
oval(905, 470, 34, 38); oval(1020, 465, 34, 38); oval(897, 476, 9, 12, 7); oval(1010, 471, 9, 12, 7); stroke([(900, 555), (940, 572), (985, 573), (1030, 552)])
# A sandwich
stroke([(1240, 480), (1400, 360), (1520, 500)], close=True); stroke([(1236, 500), (1270, 520), (1310, 502), (1350, 522), (1395, 503), (1440, 524), (1480, 504), (1520, 520)]); stroke([(1236, 530), (1524, 532), (1518, 566), (1244, 562)], close=True)
# Words
def letters(x, y, s, word):
    G = dict(Z=[[(0, 0), (1, 0), (0, 1.5), (1, 1.5)]], A=[[(0, 1.5), (.5, 0), (1, 1.5)], [(.2, .95), (.8, .95)]], P=[[(0, 1.5), (0, 0), (.8, .1), (.8, .7), (0, .8)]], Y=[[(0, 0), (.5, .7), (1, 0)], [(.5, .7), (.5, 1.5)]],
             U=[[(0, 0), (.05, 1.3), (.5, 1.5), (.9, 1.3), (1, 0)]], M=[[(0, 1.5), (.1, 0), (.5, .8), (.9, 0), (1, 1.5)]], N=[[(0, 1.5), (0, 0), (.9, 1.5), (.9, 0)]], O=[[(.5, 0), (0, .5), (.1, 1.3), (.6, 1.5), (1, 1), (.9, .3), (.5, 0)]], I=[[(.4, 0), (.4, 1.5)]], E=[[(.9, 0), (0, 0), (0, 1.5), (.9, 1.5)], [(0, .75), (.7, .75)]])
    G['!'] = [[(.3, 0), (.3, 1.0)], [(.3, 1.35), (.32, 1.5)]]
    for k, ch in enumerate(word):
        for st in G.get(ch, []): stroke([(x + (a + k * 1.35) * s, y + b * s) for a, b in st], 7)
letters(180, 800, 80, 'MINE!'); letters(760, 800, 90, 'ZAP!'); letters(1200, 800, 80, 'YUM!')
yy, xx = np.mgrid[0:H, 0:W]; im *= (1.02 - .22 * xx / W - .10 * yy / H)[..., None]; im += r.randn(H, W, 1) * 3
cv2.imwrite(sys.argv[1] if len(sys.argv) > 1 else 'photo.jpg', im.clip(0, 255).astype('uint8'), [cv2.IMWRITE_JPEG_QUALITY, 92])
