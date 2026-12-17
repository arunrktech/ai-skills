#!/usr/bin/env python3
# Copyright (c) 2026 Arun (arunrktech). MIT License, see LICENSE.
'''Cut characters and words out of the cleaned pages.

  python3 cut_puppets.py cutouts.json work/

cutouts.json is a list. Coordinates are pixels on the cleaned page (see the _map_ images):
  {"name": "robo", "page": 1, "kind": "paper", "color": "#fcf6e8",
   "poly": [[x, y], ...],
   "top": {"poly": [[x, y], ...], "hinge": [x, y], "snout": [x, y]}}
kind   paper  a character or prop, cut out with its paper
       word   lettering, made darker, on a coloured scrap
       ink    the strokes only, no paper (bolts, motion lines)
top    optional. The part that swings when the mouth opens: draw it along the mouth line.
       hinge is the jaw corner, snout is the far end of the mouth line.
erase  optional list of polygons to wipe stray lines, for example a panel border through a word.

Writes work/puppets.pkl, work/puppets_sheet.png (look at it) and work/words_check.png, which shows each
word on the original photo with its cut line in red so clipped letters are easy to spot.
'''
import json, os, pickle, sys
import cv2, numpy as np

UP = 3  # puppets are stored at three times page size so close ups stay sharp


def rgb(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (4, 2, 0)], float)  # BGR


def mask(poly, x0, y0, w, h, soft=7.5):
    m = np.zeros((h * UP, w * UP), np.uint8)
    cv2.fillPoly(m, [((np.array(poly, float) - [x0, y0]) * UP).astype(int)], 255)
    return np.clip((cv2.GaussianBlur(m, (0, 0), soft).astype('float32') - 127) / 24 + .5, 0, 1)


def cut(item, work, poly, minus=None):
    kind, page = item.get('kind', 'paper'), item.get('page', 1)
    src = cv2.imread(os.path.join(work, f"page{page}_{dict(paper='soft', word='word', ink='ink')[kind]}.png"), 0)
    if src is None:
        raise SystemExit(f"{item['name']}: page {page} has not been cleaned yet")
    H, W = src.shape
    a = np.array(poly)
    x0, y0 = np.maximum(a.min(0) - 16, 0).astype(int)
    x1, y1 = np.minimum(a.max(0) + 16, [W, H]).astype(int)
    w, h = int(x1 - x0), int(y1 - y0)
    k = cv2.resize(src[y0:y1, x0:x1], (w * UP, h * UP), interpolation=cv2.INTER_CUBIC).astype('float32') / 255
    k = cv2.GaussianBlur(k, (0, 0), 1.2)
    al = mask(poly, x0, y0, w, h)
    if kind == 'word':
        hi, lo = np.percentile(k[al > .5], 96.5), np.percentile(k[al > .5], 72)
        t0 = max(.10, lo + item.get('clean', .25) * (hi - lo))
        k = ((k - t0) / max(.05, (hi - t0) * .62)).clip(0, 1)
    elif kind == 'paper':
        k = np.where(k > .45, ((k - .45) * 1.7 + .45).clip(0, 1), k * .8)
    for e in item.get('erase', []):
        k = k * (1 - mask(e, x0, y0, w, h))
    if minus:
        c = cv2.erode(mask(minus, x0, y0, w, h), np.ones((15, 15)))
        al = al * (1 - c)
        keep = cv2.morphologyEx(al, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (27, 27)))
        al = al * cv2.dilate(keep, np.ones((5, 5)))
    if kind == 'ink':
        al = ((k - .16) * 2.2).clip(0, 1) * al
        col = np.zeros(al.shape + (3,), 'float32')
    else:
        paper = rgb(item.get('color', '#fcf6e8' if kind == 'paper' else '#ffd25a'))
        col = (paper * (1 - k[..., None]) + np.array([52, 40, 38.]) * k[..., None]) * al[..., None]
    return dict(at=(int(x0), int(y0)), kind=kind, im=np.dstack([col, al * 255]).clip(0, 255).astype('uint8'))


def sheet(items, path, cols=6, cell=(300, 270)):
    tiles = []
    for name, im in items:
        f = min((cell[0] - 14) / im.shape[1], (cell[1] - 34) / im.shape[0])
        im = cv2.resize(im, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
        c = np.full((cell[1], cell[0], 3), (150, 110, 70), np.uint8)
        if im.shape[2] == 4:
            al = im[..., 3:].astype('float32') / 255
            im = (im[..., :3] + np.array([150, 110, 70.]) * (1 - al)).clip(0, 255).astype('uint8')
        c[26:26 + im.shape[0], 6:6 + im.shape[1]] = im
        cv2.putText(c, name, (6, 18), 0, .5, (255, 255, 255), 1, cv2.LINE_AA)
        tiles.append(c)
    while len(tiles) % cols:
        tiles.append(np.full((cell[1], cell[0], 3), (150, 110, 70), np.uint8))
    if tiles:
        cv2.imwrite(path, np.vstack([np.hstack(tiles[i:i + cols]) for i in range(0, len(tiles), cols)]))


def main():
    if len(sys.argv) != 3:
        raise SystemExit(__doc__)
    items, work = json.load(open(sys.argv[1])), sys.argv[2]
    out, words = {}, []
    for it in items:
        n, top = it['name'], it.get('top')
        out[n] = cut(it, work, it['poly'], top and top['poly'])
        if top:
            out[n + '.top'] = cut(it, work, top['poly'])
            out[n].update(hinge=tuple(top['hinge']), snout=tuple(top['snout']))
        if it.get('kind') == 'word':
            photo = cv2.imread(os.path.join(work, f"page{it.get('page', 1)}.png"))
            p = np.array(it['poly'])
            x0, y0 = np.maximum(p.min(0) - 40, 0); x1, y1 = p.max(0) + 40
            v = photo[y0:y1, x0:x1].copy()
            cv2.polylines(v, [p - [x0, y0]], True, (0, 0, 255), 1)
            words.append((n, v))
    pickle.dump(out, open(os.path.join(work, 'puppets.pkl'), 'wb'))
    sheet([(n, s['im']) for n, s in out.items()], os.path.join(work, 'puppets_sheet.png'))
    sheet(words, os.path.join(work, 'words_check.png'), 4, (480, 340))
    print(f'{len(out)} puppets cut. Look at puppets_sheet.png and words_check.png before animating.')


if __name__ == '__main__':
    main()
