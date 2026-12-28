# 3D scenes for the guides

The realistic pictures on the site are drawn here with Blender's Python module and its Cycles renderer. They run on a normal CPU, cost nothing, and use no image generator. Models, surfaces, and skies come from [Poly Haven](https://polyhaven.com), which releases them under CC0. They are downloaded into a cache and never committed.

Every picture is labeled "3D illustration, not a photo of a real loss" on the page. Keep it that way: on a claims site a made-up picture must never pass for evidence.

| File | What it has |
| --- | --- |
| `kit.py` | Camera, light, surfaces, walls, windows, furniture, drying equipment, tape measure, water, and `model()` for any Poly Haven model |
| `papers.py`, `forms.py` | The sample papers that lie on the desks: estimates, checks, letters, logs. Made-up names only, and each says SAMPLE |
| `desks.py`, `desks2.py`, `rooms.py`, `homes.py` | The scenes, one function each, listed in `SCENES` at the bottom. `homes.py` also has the outside of a house |
| `render.py` | Draws scenes to `out/` as PNG plus a JSON file with the description and the spots for the pins |
| `export.py` | Turns `out/` into `public/scenes/*.jpg` and updates `src/components/visuals/scenes.json` |

## Set up once (about 400 MB)

```bash
python3 -m venv /tmp/scenes && /tmp/scenes/bin/pip install -r tools/scenes/requirements.txt
```

`bpy` needs the Python version it was built for (3.13 for 5.3). It also needs access to `polyhaven.com` and `cdn.jsdelivr.net`.

## Make or change a scene

```bash
cd tools/scenes
/tmp/scenes/bin/python render.py --draft kitchen-leak      # about 20 seconds: look at it
SCENE_RES=2k /tmp/scenes/bin/python render.py kitchen-leak # 2 to 4 minutes: the final picture
/tmp/scenes/bin/python export.py                           # skips drafts
```

1. Copy the scene that is closest to what you need, give the function a new name, and add it to `SCENES`. Use lowercase words joined by dashes for the name.
2. `spot("name", (x, y, z))` marks a point that a pin can be put on. Units are metres, and z is up. The render warns when a spot is outside the picture.
3. The function returns the alt text: what the picture shows, in one or two sentences.
4. Look at the draft every time, zoomed in, before the final render. Then look at the final one.

## What makes a scene look wrong

People notice these right away:

- **Things that go through each other.** A tape measure behind a baseboard, a chair leg in a wall, a box in the floor. Put things in front of trim, not at the wall.
- **Things that float.** Everything stands on, leans on, or hangs from something. A tool that a person would hold (a meter, a light) lies on a surface, because nobody is in the picture.
- **Wrong size.** Give models a real `height` or `width`. A door is 2.03 m, a counter 0.91 m, a baseboard 0.13 m, a stud every 0.406 m.
- **Too clean or too even.** Real rooms have a few objects and uneven stains.
- **People and brands.** Don't add either. No real company names or logos on papers or boxes.
