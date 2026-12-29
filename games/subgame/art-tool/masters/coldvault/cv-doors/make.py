"""Rebuild with node blender.mjs make.py
Optional flags after -- are proof (angles and range), close (close studies),
fast (reuse maps), export (GLB check without sheet), check (full audit).
"""
import sys,os
from pathlib import Path
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,os.getcwd())
from enamel import paint
from casting import master
from works import *
from gallery import proofs,distant,sheet,load_exports,closeups
import audit

def build():
    for func in [vault,safe,doors,shutter,window,rail,ladder,stairs,tube_light,caged,camera,siren]:
        func()

def high_master():
    forge.high=True
    setup(False);build()
    cast=master(assets)
    forge.high=False
    return cast

def notes():
    text=['# Canyon station hardware','',
      'All 13 GLBs embed the same three 4096 × 4096 images. Base colour uses PNG for the wire and grating cutouts. The tangent normal (+Y) and occlusion, roughness and metallic (RGB) maps use JPEG quality 95.',
      '',
      '| Asset | Triangles | Limit | Loose shells |','|---|---:|---:|---:|']
    for name,limit in limits.items():
        tris,shells=report[name]
        text.append(f'| {name} | {tris:,} | {limit:,} | {shells} |')
    text.extend(['',
      'Shells count connected mesh pieces before UV and normal splits. Hinge pivots and node names follow the previous exports. The stairs rise 3 m over 5 m. The shutter clears 1.50 m.',
      '',
      '## Tradeoffs','',
      'The shared atlas bakes surface relief on reusable trims, with additional ray projection from the vault master. Repeated wear is visible on paired doors. Wire and tread cutouts can shimmer at distance. I checked the exports in Blender only.',''])
    Path('out/notes.md').write_text('\n'.join(text),encoding='utf8')

def main():
    Path('tmp').mkdir(exist_ok=True);Path('out').mkdir(exist_ok=True)
    args=set(sys.argv[sys.argv.index('--')+1:]) if '--' in sys.argv else set()
    if 'fast' not in args:
        cast=high_master()
        paint(cast)
    setup();build()
    for name,obs in assets.items():
        assert report[name][0]<=limits[name],name
        export_glb(name,obs)
    notes()
    if 'check' in args:
        for name in limits:
            f=Path('out')/(name+'.glb')
            n,_=audit.examine(f)
            assert n==report[name][0]
            assert not audit.close_faces(audit.read(f)[0]),name
            if name in ('vault-door','safe-cage'):audit.swing(f)
    if 'export' in args:return
    load_exports()
    closeups(lock_only='close' not in args)
    if 'proof' in args:
        for obs in assets.values():
            for o in obs:
                for i,material in enumerate(o.data.materials):
                    o.data.materials[i]=next(flat[key] for key,mat in mats.items() if material==mat)
        names=list(assets)
        distant()
        for i in range(0,len(names),3):proofs(names[i:i+3],'tmp/study%d.png'%i,462)
        for obs in assets.values():
            for o in obs:
                for i,material in enumerate(o.data.materials):
                    o.data.materials[i]=next(mats[key] for key,mat in flat.items() if material==mat)
    sheet(samples=16)

if __name__=='__main__':main()
