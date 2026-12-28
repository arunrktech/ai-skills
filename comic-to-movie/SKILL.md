---
name: comic-to-movie
description: Turn photos of a hand drawn comic into an animated movie with sound, plus a vertical Short and a thumbnail. Use when someone shares a kid's drawing, notebook comic, storyboard or doodles and asks to animate it, make it a movie or cartoon, or bring the drawings to life.
---

# Comic to movie

The artist's own pencil drawings become paper puppets: cleaned, cut out, hinged at the mouth, and moved over coloured paper backgrounds with made from scratch sound. Keep the drawings, handwriting and spelling exactly as drawn. That is the charm.

## Before you start

1. Look at every page and say the story back in two or three sentences: who is who, what happens, in what order. Notebook pages are often photographed sideways or out of order.
2. Ask everything in one go, then work without stopping. Useful questions: how does it end, who are the characters, what is any unclear panel or word, what name goes on the title card, how long, and is a vertical Short wanted too.
3. Check the photos: bright, flat, whole page visible, JPG or PNG. Ask for a retake only if words cannot be read.

## Rules

1. Privacy. No real names, schools, faces or hands in the video. Use a nickname. Crop photos if the page itself is shown.
2. Famous characters. Animating the artist's own drawing is fine. Do not redraw a studio's character in a new style, and mention that public uploads of famous characters can draw a copyright claim. Suggest invented monsters for anything shared widely or paid for.
3. Sound. Use `sounds.py` or recordings the family made. Do not add commercial music.
4. You cannot hear the result. Say so, and ask them to play it once before posting.

## Steps

Setup: `pip install cairocffi opencv-python-headless numpy scipy` and ffmpeg. Run from a folder outside the skill.

1. **Clean** each page. Use `--rotate` so the page is upright and `--paper plain` for unlined paper.
   `python3 scripts/clean_page.py photo1.jpg work/ --page 1`
2. **Plan the cuts.** Open the `work/page1_map_*.png` tiles. They show pixel coordinates. Write `cutouts.json` (format at the top of `cut_puppets.py`): one entry per character, prop and word, with the cut line 8 to 12 pixels outside the pencil.
   - Give every talking character a `top` part: follow the mouth line, teeth included.
   - Give each side its own paper `color` so characters read at a glance.
   - Words: go well outside every letter, tails and exclamation marks included. Use `erase` for panel borders that cross a word.
3. **Cut.** `python3 scripts/cut_puppets.py cutouts.json work/`
   Then look at `puppets_sheet.png` and `words_check.png`. A sliced letter is the most common mistake and the first thing a parent notices. Fix it now.
4. **Write `scenes.py`.** Copy `examples/robot-picnic/scenes.py` and change it. One function per panel, 4 to 8 seconds each. Use `st.pick(wide, tall)` for positions so the Short comes from the same code.
5. **Preview.** `python3 scripts/render.py stills scenes.py work/ 0:2 1:3` and again with `--tall`. Look at the busiest moment of every scene. Check that no word covers a face and that feet and cut off bodies are hidden by `st.ground`.
6. **Check.** `python3 scripts/render.py check scenes.py work/` and with `--tall`. Fix every word it lists.
7. **Render.** `python3 scripts/render.py movie scenes.py work/ movie.mp4`, then `--tall` for the Short, and `thumb` for the thumbnail. Allow roughly 1 to 2 seconds per second of video on two cores.
8. **Watch it back.** Pull a frame every 2 or 3 seconds into one sheet and look at it. Compare the words on screen with the words on the page, one by one.
9. **Deliver** the movie, the Short and the thumbnail. Offer a title, description with chapter times, and tags. Suggest uploading as Unlisted first.

After a change, render only the scenes you touched: `--only 3,4`.

## Make it fun for kids

- Open with a title card that uses the artist's nickname, and end with it too.
- Something should happen every 2 seconds: a word pops, a jaw drops, the ground shakes.
- Alternate loud and quiet. After a big fight, a slow joke lands.
- Put a small character in the background doing something silly.
- Let the loser be dizzy, never hurt. `st.dizzy` and `wahwah` do the work.
- End on a tiny teaser if there will be another one.

## Stage quick reference

| Call | What it does |
|---|---|
| `st.bg(kind, colours...)` | `rays`, `hills`, `night` or `cave` background. `spin=` turns rays |
| `st.puppet(name, x, y, scale, rot, mouth=, flip=, squash=, tint=)` | draws a puppet. `mouth` opens the jaw, `squash` makes it flap or bounce |
| `st.at(name, x, y, scale, page_point)` | finds where a mouth is on screen, for beams |
| `st.word(name, x, y, scale, t - 1.2)` | pops a hand drawn word in at 1.2 seconds |
| `st.text(string, x, y, size, colour, t)` | bouncy lettering. Colour can be `'rainbow'` |
| `st.beam`, `st.burst`, `st.boom`, `st.shake`, `st.flash` | fights and explosions |
| `st.dizzy`, `st.confetti`, `st.ground` | jokes, parties and the strip of ground in front |

Sounds for `CUES`: roar, boom, beam, zap, pop, boing, slide, whoosh, splash, bell, voice, giggle, uhoh, wahwah, chomp. Tunes: happy, sneaky, battle, quiet.

For anything not covered, draw with `st.c`, the cairo context, or `st.poly` and `st.paper`.
