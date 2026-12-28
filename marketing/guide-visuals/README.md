# Guide visuals

The labelled 3D pictures in the guides (`frontend/public/images/guides/*.jpg`) are
rendered here with Blender from CC0 assets, then labelled with the site's own font.
Files named `scopit-*.jpg`, `pack-out-*-lines.jpg` and similar are app screenshots,
not renders.

## Make or change a picture

Needs Blender 4+ and the frontend's `node_modules` (`npm ci` in `frontend/`).

```bash
# 1. Download the textures, HDRI and models once (about 1 GB, not committed)
python3 -I fetch_assets.py ~/guide-assets

# 2. Render: all scenes, or only the ones you name. --draft is small and quick.
blender -b --factory-startup --disable-autoexec -P scenes.py -- ~/guide-assets ~/guide-renders kitchen_water_damage --draft

# 3. Add the labels and write the JPEGs into frontend/public/images/guides
node compose.mjs ~/guide-renders
```

A full-size render takes one to three minutes on four CPU cores.

`cut_line_reply` shows `flood_cut.png` as a printed photo, so render `flood_cut` into the same folder first.

| File | What it does |
| --- | --- |
| `kit.py` | Shared parts: materials, cabinets, fixtures, framing, cartons, lights, camera. Units are inches |
| `scenes.py` | One function per picture. Each also saves the points that labels attach to |
| `labels.json` | Label text and position for each published picture |
| `compose.mjs` | Draws the labels and saves the JPEG |

To change only a label, edit `labels.json` and run step 3. To move the point that a
label's line ends on, change it in `scenes.py` and run step 2 with `--anchors`, which
updates the points without rendering again.

## Rules for the scenes

- In a tub alcove, the shower head, valve and spout go in one vertical line on the
  **short end wall**, above the drain. Never on the long wall.
- The size of things in the picture has to match the example in the guide, such as
  the 5 ft × 2.5 ft × 6 ft alcove.
- No people, brand names or logos, and no picture that could pass for a photo of a
  real customer's damage.

## Where the assets come from

[Poly Haven](https://polyhaven.com/license) and [ambientCG](https://docs.ambientcg.com/license/).
Both publish under CC0, so no credit is required. `fetch_assets.py` lists every asset used.
Everything else is modelled in `kit.py`.
