"""Rebuild everything with node blender.mjs make.py.

Optional stages after make.py
  inspect       diagnose the IK poses and cloth contacts
  review <tag>  inspect and render unbaked controls in tmp/
  bake          export, test the GLB and write notes
  proof <tag>   render the exported clips from three viewpoints in tmp/
  sheet         render only the final plate from the GLB
"""
import os, sys
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
sys.path[:0]=[os.getcwd(),os.path.abspath('refs')]
sys.dont_write_bytecode=True
from studio import init
from asset import File, SOURCE, OUT
from strides import pose

def main(args):
    Path('tmp').mkdir(exist_ok=True)
    Path('out').mkdir(exist_ok=True)
    init().frame_end=30
    task=args[0] if args else 'all'
    if task in ('review','inspect'):
        from proofs import proof, diagnose
        source=File(SOURCE)
        diagnose(source)
        if task=='review':
            proof(source,pose,args[1] if len(args)>1 else 'test')
        return
    if task in ('all','bake'):
        from bake import export, verify
        export()
        verify()
    if task in ('all','sheet','proof'):
        init()
        file=File(OUT)
        def sample(name,t):
            return file.sample(name,t/30)
        if task in ('all','proof'):
            from proofs import proof
            proof(file,sample,args[1] if len(args)>1 else 'glb')
        if task in ('all','sheet'):
            init()
            from proofs import sheet
            sheet(file,sample)
if __name__=='__main__':
    main(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
