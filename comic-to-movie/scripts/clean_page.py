#!/usr/bin/env python3
# Copyright (c) 2026 Arun (arunrktech). MIT License, see LICENSE.
'''Turn a photo of a notebook comic into clean ink that can be cut into puppets.

  python3 clean_page.py photo.jpg work/ --page 1 [--paper grid|plain] [--rotate 0|90|180|270]

Writes to the work folder:
  page1.png        the photo, upright
  page1_ink.png    strong pencil strokes only (paper, shadows and printed lines removed), white on black
  page1_soft.png   strong strokes plus faint ones, used for characters
  page1_word.png   boldest version, used for lettering
  page1_map_*.png  zoomed tiles with pixel coordinates, for choosing cut lines
'''
import argparse, os
import cv2, numpy as np


def flatten(im, win=45):
    'Darkness of each pixel against the local paper colour, 0 to 1.'
    im = cv2.bilateralFilter(im, 5, 14, 3).astype('float32')
    out = []
    for c in range(3):
        paper = cv2.morphologyEx(im[..., c], cv2.MORPH_CLOSE, np.ones((win, win)))
        paper = cv2.GaussianBlur(paper, (0, 0), win / 3)
        out.append(1 - (im[..., c] / np.maximum(paper, 1)).clip(0, 1))
    return np.dstack(out).mean(2)


def line_kernel(deg, n):
    k, c, t = np.zeros((n, n), np.uint8), n // 2, np.deg2rad(deg)
    dx, dy = c * np.cos(t), c * np.sin(t)
    cv2.line(k, (round(c - dx), round(c - dy)), (round(c + dx), round(c + dy)), 1, 1)
    return k


def printed_lines(dark, n=81):
    '''Strength of printed grid or ruled lines. They are long, straight and run in two directions
    that drift slowly over a curved page, which hand drawn strokes do not do.'''
    g = cv2.GaussianBlur(cv2.dilate(dark, np.ones((2, 2))), (0, 0), .8)
    g = (g * 255).clip(0, 255).astype('uint8')
    h, w = g.shape
    runs = np.stack([cv2.morphologyEx(g, cv2.MORPH_OPEN, line_kernel(a, n)) for a in range(0, 180, 2)])
    votes = np.stack([cv2.GaussianBlur(cv2.resize((r > 28).astype('float32'), (w // 4, h // 4),
                      interpolation=cv2.INTER_AREA), (0, 0), 17) for r in runs])
    votes = (np.roll(votes, 1, 0) + 2 * votes + np.roll(votes, -1, 0)) / 4
    total = votes.sum((1, 2))
    base = int(np.argmax((total + np.roll(total, 45))[:45]))
    out = np.zeros((h, w), np.uint8)
    for b in (base, base + 45):
        idx = [(b + o) % 90 for o in range(-11, 12)]
        local = cv2.resize(votes[idx].argmax(0).astype('uint8'), (w, h), interpolation=cv2.INTER_NEAREST).astype(int)
        for j, a in enumerate(idx):
            near = abs(local - j) <= 2
            out[near] = np.maximum(out[near], runs[a][near])
    return np.minimum(cv2.dilate(out, np.ones((3, 3))).astype('float32') / 255, .34)


def coordinate_maps(soft, stem, tile=700, zoom=1.5):
    h, w = soft.shape
    for n, (y0, x0) in enumerate((y, x) for y in range(0, h, tile - 60) for x in range(0, w, tile - 60)):
        part = 255 - soft[y0:y0 + tile, x0:x0 + tile]
        if min(part.shape) < 120 or (part < 120).mean() < .002:
            continue
        m = cv2.cvtColor(cv2.resize(part, None, fx=zoom, fy=zoom, interpolation=cv2.INTER_CUBIC), cv2.COLOR_GRAY2BGR)
        for axis, start, size in ((0, x0, part.shape[1]), (1, y0, part.shape[0])):
            for v in range((start // 50 + 1) * 50, start + size, 50):
                p, col = int((v - start) * zoom), ((90, 90, 255) if v % 100 == 0 else (255, 200, 140))
                cv2.line(m, (p, 0) if axis == 0 else (0, p), (p, 9999) if axis == 0 else (9999, p), col, 1)
                if v % 100 == 0:
                    cv2.putText(m, str(v), (p + 2, 12) if axis == 0 else (2, p - 2), 0, .45, (0, 0, 220), 1)
        cv2.imwrite(f'{stem}_map_{n:02d}.png', m)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('photo'); ap.add_argument('work')
    ap.add_argument('--page', type=int, default=1)
    ap.add_argument('--paper', choices=('grid', 'plain'), default='grid')
    ap.add_argument('--rotate', type=int, choices=(0, 90, 180, 270), default=0)
    ap.add_argument('--max-side', type=int, default=2016)
    a = ap.parse_args()
    im = cv2.imread(a.photo)
    if im is None:
        raise SystemExit(f'Cannot read {a.photo}. Convert HEIC photos to JPG first.')
    if a.rotate:
        im = cv2.rotate(im, {90: cv2.ROTATE_90_CLOCKWISE, 180: cv2.ROTATE_180, 270: cv2.ROTATE_90_COUNTERCLOCKWISE}[a.rotate])
    if max(im.shape[:2]) > a.max_side:
        f = a.max_side / max(im.shape[:2])
        im = cv2.resize(im, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
    os.makedirs(a.work, exist_ok=True)
    stem = os.path.join(a.work, f'page{a.page}')
    dark = flatten(im)
    lines = printed_lines(dark) if a.paper == 'grid' else 0
    ink = ((dark - .07 - lines * 1.08) * 3.2).clip(0, 1)
    soft = np.maximum(ink, ((dark - .13) * 2.6).clip(0, 1) * .42)
    cv2.imwrite(stem + '.png', im)
    cv2.imwrite(stem + '_ink.png', (ink * 255).astype('uint8'))
    cv2.imwrite(stem + '_soft.png', (soft * 255).astype('uint8'))
    cv2.imwrite(stem + '_word.png', (dark * 255).clip(0, 255).astype('uint8'))
    coordinate_maps((soft * 255).astype('uint8'), stem)
    print(f'{stem}: {im.shape[1]}x{im.shape[0]} cleaned. Look at the _map_ images to choose cut lines.')


if __name__ == '__main__':
    main()
