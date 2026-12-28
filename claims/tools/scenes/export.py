"""
python export.py [--out DIR]: turns rendered PNGs into the site's pictures.
Writes public/scenes/<name>.jpg (1600 wide) and <name>-800.jpg, and adds each
scene's description and label positions to src/components/visuals/scenes.json.
"""
import argparse
import json
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
p = argparse.ArgumentParser()
p.add_argument("--out", type=Path, default=Path("out"))
a = p.parse_args()
pub, index = ROOT / "public/scenes", ROOT / "src/components/visuals/scenes.json"
pub.mkdir(parents=True, exist_ok=True)
data = json.loads(index.read_text()) if index.exists() else {}
for png in sorted(a.out.glob("*.png")):
    meta = png.with_suffix(".json")
    if not meta.exists():
        continue
    im = Image.open(png).convert("RGB")
    if im.size != (1600, 900):
        print(f"skipped {png.name}: a draft, {im.size[0]} wide")
        continue
    im.save(pub / f"{png.stem}.jpg", quality=80, optimize=True, progressive=True)
    im.resize((800, 450), Image.LANCZOS).save(pub / f"{png.stem}-800.jpg", quality=80, optimize=True, progressive=True)
    data[png.stem] = json.loads(meta.read_text())
    print(png.stem)
index.write_text(json.dumps(dict(sorted(data.items())), indent=2) + "\n")
