"""The other colours of the red button, the dull star and the small magnetic poles: python3 make-colours.py
Run it again after btn-red.png or star.png was drawn anew. The work is done by the script of the train yard."""
import importlib.util
import os

here = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location('colours', os.path.join(here, '..', 'train-yard', 'make-colours.py'))
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)
c.assets = os.path.join(here, 'assets')
for name, to in (('green', c.GREEN), ('blue', c.BLUE), ('plum', c.PURPLE), ('yellow', c.YELLOW)):
    c.colour('btn-red', 'btn-' + name, to)
c.dull('star', 'nostar', (214, 224, 238))
c.stripes('poles', 36, 50, [(12, '#e5383b'), (1, '#dfe5ee'), (12, '#2f6fe0')], True)
for name, to in (('green', c.GREEN), ('blue', c.BLUE), ('yellow', c.YELLOW)):
    c.colour('peg-red', 'peg-' + name, to)
