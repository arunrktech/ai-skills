# Comic to movie

Turn a kid's pencil comic into an animated movie, using the real drawings.

![Made up example: a robot and a blob fight over a sandwich](docs/preview.png)

Take a photo of the page, give it to Claude with this skill, and answer a few questions about the story. You get back a movie with sound, a vertical Short and a thumbnail. The drawings, handwriting and spelling stay exactly as they were drawn.

## Use it with Claude

1. Download this folder as a zip and add it as a skill in Claude.
2. Attach photos of your comic and say: **Turn this comic into a movie.**
3. Answer the questions. Who wins? What is the artist's nickname?
4. Watch it together and ask for changes.

**For a good photo:** bright light, page lying flat, whole page in the picture.

## Run the example yourself

Needs Python 3.9 or newer, ffmpeg and the cairo library.

```
pip install cairocffi opencv-python-headless numpy scipy
cd comic-to-movie
python3 examples/robot-picnic/make_sample.py photo.jpg
python3 scripts/clean_page.py photo.jpg work/
python3 scripts/cut_puppets.py examples/robot-picnic/cutouts.json work/
python3 scripts/render.py movie examples/robot-picnic/scenes.py work/ robot.mp4
python3 scripts/render.py movie examples/robot-picnic/scenes.py work/ robot_short.mp4 --tall
```

## How it works

| Step | Script | What happens |
|---|---|---|
| Clean | `clean_page.py` | Removes shadows and printed grid lines, keeps the pencil |
| Cut | `cut_puppets.py` | Cuts each character and word out, with a hinge for the mouth |
| Move | `stage.py` | Puppets, beams, explosions, shakes and confetti |
| Sound | `sounds.py` | Roars, booms, boings and tunes made from maths, no samples |
| Render | `render.py` | Previews, checks that no word leaves the screen, makes the video |

## For parents

Use a nickname instead of a real name. Keep faces, hands and school names out of the photos. Upload as Unlisted first. If the comic stars a famous character, the studio may claim a public video, so invented monsters are the safer choice for sharing widely.

## License

Code: [MIT](../LICENSE). The Bangers font in `assets` is under the SIL Open Font License, see `assets/OFL.txt`. Your drawings stay yours.
