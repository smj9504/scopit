"""python render.py [--draft] [--out DIR] scene [scene...]   (see README.md)"""
import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import kit  # noqa: E402
import desks  # noqa: E402
import rooms  # noqa: E402
import desks2  # noqa: E402
import homes  # noqa: E402

SCENES = {**desks.SCENES, **desks2.SCENES, **rooms.SCENES, **homes.SCENES}

p = argparse.ArgumentParser()
p.add_argument("scenes", nargs="+", choices=SCENES)
p.add_argument("--draft", action="store_true")
p.add_argument("--spots", action="store_true", help="only write the JSON file, for moved pins")
p.add_argument("--out", type=Path, default=Path("out"))
a = p.parse_args()
for name in a.scenes:
    t = time.time()
    alt = SCENES[name]()
    kit.render(a.out, name, alt, *((24, 45) if a.draft else (96, 100)), picture=not a.spots)
    print(f"{name}: {time.time() - t:.0f}s")
