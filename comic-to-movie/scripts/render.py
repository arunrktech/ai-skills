#!/usr/bin/env python3
# Copyright (c) 2026 Arun (arunrktech). MIT License, see LICENSE.
'''Preview, check and render a movie described by a scenes.py file.

  python3 render.py stills scenes.py work/ 0:1.5 2:3 [--tall]    contact sheet of moments (scene:second)
  python3 render.py check  scenes.py work/ [--tall]              lists words or titles that leave the frame
  python3 render.py movie  scenes.py work/ out.mp4 [--tall] [--jobs 2] [--only 3,4]
  python3 render.py thumb  scenes.py work/ out.png 2:3           1280x720 thumbnail from one moment

scenes.py defines
  SCENES = [(function, seconds), ...]                  the wide movie
  SHORT  = [(function, start, seconds), ...]           optional vertical cut, taken from inside the same scenes
  CUES   = {'function_name': [(second, 'sound', {options}, gain, pan), ...]}
  TUNES  = {'function_name': 'happy' | 'sneaky' | 'battle' | 'quiet'}
Finished scenes are kept in work/clips, so after a change render only the scenes you touched with --only.
'''
import argparse, importlib.util, os, shutil, subprocess, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
FPS = 30


def font():
    d = os.path.expanduser('~/.fonts'); f = os.path.join(d, 'Bangers.ttf')
    if not os.path.exists(f):
        os.makedirs(d, exist_ok=True); shutil.copy(os.path.join(HERE, '..', 'assets', 'Bangers.ttf'), f)
        subprocess.run(['fc-cache', '-f'], check=False)


def load(path):
    sys.path.insert(0, os.path.dirname(os.path.abspath(path)))
    spec = importlib.util.spec_from_file_location('scenes', path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m


def timeline(m, tall):
    return [tuple(x) for x in m.SHORT] if tall and hasattr(m, 'SHORT') else [(f, 0, d) for f, d in m.SCENES]


def frame(st, f, t, d):
    c = st.c; c.save(); c.set_source_rgb(0, 0, 0); c.paint(); f(st, t, d); c.restore(); st.surface.flush()
    import numpy as np
    return np.frombuffer(st.surface.get_data(), np.uint8).reshape(st.H, st.W, 4)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('what', choices=('stills', 'check', 'movie', 'thumb')); ap.add_argument('scenes'); ap.add_argument('work'); ap.add_argument('rest', nargs='*')
    ap.add_argument('--tall', action='store_true'); ap.add_argument('--jobs', type=int, default=min(2, os.cpu_count() or 1)); ap.add_argument('--only')
    ap.add_argument('--one', help=argparse.SUPPRESS)
    a = ap.parse_args(); font()
    import cv2, numpy as np
    from stage import Stage
    m = load(a.scenes); TL = timeline(m, a.tall); full = {f: d for f, d in m.SCENES}
    size = (1080, 1920) if a.tall else (1920, 1080); clips = os.path.join(a.work, 'clips'); os.makedirs(clips, exist_ok=True)
    name = lambda i: os.path.join(clips, f"{'tall' if a.tall else 'wide'}{i:02d}.mp4")
    new = lambda: Stage(*size, os.path.join(a.work, 'puppets.pkl'))

    if a.one is not None:
        st, i = new(), int(a.one); f, start, d = TL[i]; tmp = name(i).replace('.mp4', '_part.mp4')
        p = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{size[0]}x{size[1]}', '-r', str(FPS), '-i', '-', '-threads', '1',
                              '-vf', 'format=yuv420p', '-c:v', 'libx264', '-crf', '18', '-preset', 'veryfast', tmp], stdin=subprocess.PIPE)
        for k in range(round(d * FPS)): p.stdin.write(frame(st, f, start + k / FPS, full.get(f, d)).tobytes())
        p.stdin.close()
        if p.wait(): raise SystemExit(f'ffmpeg failed on scene {i}')
        os.replace(tmp, name(i)); return

    if a.what in ('stills', 'thumb'):
        st = new(); spots = a.rest if a.what == 'stills' else a.rest[1:]; ims = []
        for s in spots:
            i, t = s.split(':'); f, start, d = TL[int(i)]; ims.append(frame(st, f, start + float(t), full.get(f, d))[..., :3].copy())
        if a.what == 'thumb': cv2.imwrite(a.rest[0], cv2.resize(ims[0], (1280, 720), interpolation=cv2.INTER_AREA)); print(a.rest[0]); return
        w = 400 if a.tall else 860; ims = [cv2.resize(x, (w, round(w * size[1] / size[0])), interpolation=cv2.INTER_AREA) for x in ims]; n = 5 if a.tall else 2
        while len(ims) % n: ims.append(ims[0] * 0)
        p = os.path.join(a.work, 'stills.png'); cv2.imwrite(p, np.vstack([np.hstack(ims[j:j + n]) for j in range(0, len(ims), n)])); print(p); return

    if a.what == 'check':
        st = new()
        for f, start, d in TL:
            for q in (.25, .5, .75, .95): frame(st, f, start + d * q, full.get(f, d))
        print('Off screen: ' + ', '.join(sorted(st.off)) if st.off else 'Every word stays on screen.'); raise SystemExit(1 if st.off else 0)

    todo = [int(x) for x in a.only.split(',')] if a.only else list(range(len(TL))); run = []
    base = [sys.executable, os.path.abspath(__file__), 'movie', a.scenes, a.work, 'x'] + (['--tall'] if a.tall else [])
    while todo or run:
        while todo and len(run) < a.jobs: i = todo.pop(0); run.append((i, subprocess.Popen(base + ['--one', str(i)])))
        i, p = run.pop(0)
        if p.wait(): raise SystemExit(f'Scene {i} failed')
        print(f'scene {i} done', flush=True)
    from scipy.io import wavfile
    import sounds as S
    mix, at = S.Mix(sum(d for _, _, d in TL)), 0.
    for f, start, d in TL:
        for cue in getattr(m, 'CUES', {}).get(f.__name__, []):
            sec, snd, opt, gain, pan = (list(cue) + [{}, .5, 0.][len(cue) - 2:])[:5]
            if start - .05 <= sec < start + d:
                x = S.SOUNDS[snd](**opt); n = int((start + d - sec + .4) * S.R); x = x[:n].copy(); k = min(len(x), int(.15 * S.R)); x[-k:] *= np.linspace(1, 0, k); mix.add(mix.fx, x, at + sec - start, gain, pan)
        mix.tune(getattr(m, 'TUNES', {}).get(f.__name__, 'happy'), at, at + d); at += d
    wav, lst = os.path.join(a.work, 'sound.wav'), os.path.join(clips, 'list.txt')
    wavfile.write(wav, S.R, (mix.finish() * 32767).astype('int16'))
    open(lst, 'w').write(''.join(f"file '{os.path.abspath(name(i))}'\n" for i in range(len(TL))))
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-i', wav, '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', a.rest[0]], check=True)
    print(f'{a.rest[0]}: {at:.1f} seconds')


if __name__ == '__main__':
    main()
