# Figures: the pictures inside the guides

Realistic 3D pictures of house parts, built from code with Blender and labeled with the site's font. We place every pipe and label ourselves. The materials (wood, brick, snow, soil), the furniture and plants, and the light come from [Poly Haven](https://polyhaven.com) and [ambientCG](https://ambientcg.com): photo-scanned and CC0 (public domain), so commercial use is free and no credit is needed. The pictures are not AI-generated.

| File | What it is |
| --- | --- |
| `library.json` | Every finished figure: name, description (`alt`), caption. Look here first. |
| `scenes.py` | One function per labeled scene (cutaways, appliances). |
| `objects.py`, `objects/*.webp` | Small 3D objects for step cards (valve, phone, camera, clock, …). |
| `cards.cjs` | Step cards (four numbered tiles) and comparison rows made from the objects. |
| `kit.py`, `props.py` | Shapes, materials, camera, labels; walls, roofs, windows, doors, valves, tubs. |
| `assets.py` | Downloads Poly Haven and ambientCG assets by name into `.assets/` (not committed) and loads them. |
| `render.py`, `finish.cjs` | Render with Blender, then add labels and write `public/figures/NAME.webp`. |

## Reuse one

Copy the `alt` and `caption` from `library.json` into the guide, on its own line with a blank line before and after:

```markdown
![Alt text from library.json](/figures/how-an-ice-dam-forms.webp "Caption from library.json")
```

## Make a step card (no Blender needed)

Add an entry to `cards.cjs`: `T([object, text], …)` for four numbered steps, or `R([[object, heading, text, color], …])` for rows. Objects are the file names in `objects/`. Then:

```bash
node figures/finish.cjs name-of-the-card
```

## Make a new scene

Use the full Blender (5.3 or newer, about 400 MB). Install it outside the repository:

```bash
mkdir -p /tmp/blender && curl -sL https://download.blender.org/release/Blender5.3/blender-5.3.1-linux-x64.tar.xz | tar -xJ -C /tmp/blender --strip-components=1
```

Copy the closest function in `scenes.py`, change it, add it to `S`, then preview, look at the picture, and render the final:

```bash
/tmp/blender/blender -b --python-exit-code 1 -P figures/render.py -- scenes name-of-the-scene --draft && node figures/finish.cjs name-of-the-scene
```

```bash
/tmp/blender/blender -b --python-exit-code 1 -P figures/render.py -- scenes name-of-the-scene && node figures/finish.cjs name-of-the-scene
```

A draft takes about 10 seconds, a final one to two minutes; the first run also downloads the assets. For a new small object, use `objects` in place of `scenes` in the render command, then run `finish.cjs` with its name. Then add the figure to `library.json`.

### Use real materials and models

Prefer a scanned asset over a plain shape or color whenever one exists. All names and previews are at https://polyhaven.com/all; https://api.polyhaven.com/assets?t=models lists every model (`textures` and `hdris` work the same way).

- **Ready-made materials:** the names in `P` in `kit.py`, such as `wood`, `brick`, `shingle`, `drywall`, `insul`, `concrete`, `soil`, `grass`, `snow`, `ftile`, `floorw`, and `pane` (a window with a real garden behind it).
- **A new material:** `tex('name', 'poly_haven_or_ambientCG_name', size_in_meters)`. Add `flat='#rrggbb'` to keep only the surface detail and choose the color, for painted things.
- **A model:** `prop('potted_plant_02', x, y, z, h=0.4)` stands it on a point at that height; `w=` sets the width, `rot=` turns it, and `drop_mat='glass'` removes dark glass.
- **Soft or natural shapes:** `batt()` insulation, `bed()`, `clothes()`, `lawn()` grass, `picture()`, `rough()` for snow and anything uneven, and `ball(…, 'stain', …)` or `'moldp'` for a flat stain or mold patch.
- There are no free models of toilets, sinks, valves, water heaters, washers, or breakers in these libraries. Those are built in `props.py`, `scenes.py`, and `objects.py`; reuse them.
- Only CC0 assets. Skip a model that shows a brand name or weapon, and don't let furniture hide what the picture explains.

Coordinates: X right, Z up, Y away from the viewer. The cut face of the house is at `y=0`. `view(center, width, az, el)` sets the camera. `label(point, (x, y), 'Text')` draws a line from the text to a 3D point; `(x, y)` is the text's place on the 1200 × 900 picture. `num(point, 1)` puts a numbered dot; `note((x, y), 'Text')` is text alone.

## Rules

- One idea per picture. At most five labels, in the guide's own words.
- Strong color only for what matters: red for the problem or the part to touch, blue for water.
- Nothing the guide or its sources don't say. No brand names, no faces.
- `finish.cjs` reports labels that are cut off or overlap. Fix them all, then **open the finished picture and look at it**: is the drawing correct, does every line end on the right part, can you read it at phone size (about 340 px wide)?
