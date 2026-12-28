"""Render scenes with Blender.
    blender -b --python-exit-code 1 -P figures/render.py -- scenes NAME...     → figures/.work/NAME.png + NAME.json (label positions)
    blender -b --python-exit-code 1 -P figures/render.py -- objects NAME...    → figures/.work/objects/NAME.png
Add --draft for a fast, small preview. Then run finish.cjs."""
import importlib, os, sys, traceback
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import kit

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
args = [a for a in argv if a != '--draft']
draft = '--draft' in argv
module, names = args[0], args[1:]
if module not in ('scenes', 'objects') or not names:
    sys.exit(__doc__)
objects = module == 'objects'
out = os.path.join(HERE, '.work', 'objects') if objects else os.path.join(HERE, '.work')
os.makedirs(out, exist_ok=True)
scenes = importlib.import_module(module).S
failed = 0
for name in names:
    kit.reset()
    kit.LAB.clear()
    kit.W, kit.H = (600, 450) if objects else (1200, 900)
    try:
        scenes[name]()
        kit.render(name, out, samples=12 if draft else 24, scale=0.5 if draft else 1)
        print('rendered', name, flush=True)
    except Exception:
        failed = 1
        traceback.print_exc()
sys.exit(failed)
