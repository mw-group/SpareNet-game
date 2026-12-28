"""Rebuild the island set from the supplied reference bounds.
    node blender.mjs make.py
Or request one or several stages in order, e.g.
    node blender.mjs make.py refs
    node blender.mjs make.py build proof turn
    node blender.mjs make.py mesh game sheet verify
'mesh' reuses a previously painted atlas.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from assets import names,root

def main(args):
    from review import reference,proof,turn
    from gallery import contact,distance
    from package import build
    from validate import validate
    (root/'tmp').mkdir(exist_ok=True)
    (root/'out').mkdir(exist_ok=True)
    def turns():
        turn(names[:5],'1')
        turn(['tuft1','tuft2','tuft3','edge0','edge2'],'2')
        turn(['edge1','edge3','bed0','bed1','reed'],'3')
    jobs={'refs':reference,'build':build,'mesh':lambda:build(False),
          'proof':proof,'turn':turns,'game':distance,'sheet':contact,'verify':validate}
    for word in (args or ['refs','build','turn','game','sheet','verify']):
        jobs[word]()

if __name__=='__main__':
    main(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
