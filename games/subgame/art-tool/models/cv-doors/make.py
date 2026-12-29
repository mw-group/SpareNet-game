"""Run with node blender.mjs make.py. Append -- proof for the intermediate angle and range studies."""
import sys, os
from pathlib import Path
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,os.getcwd())
from enamel import paint
from works import *
from gallery import proofs, distant, sheet, load_exports
import audit

def notes():
    lines=['# Canyon station hardware','',
           'All 13 files embed the same 1024 × 1024 RGBA PNG. The wire and grating use alpha cutouts. The light sources use Foundry_shine. The other materials carry the painted light in base colour.','',
           '| Model | Triangles | Limit | Loose shells |','|---|---:|---:|---:|']
    for name,limit in limits.items():
        tris,shells=report[name]
        lines.append(f'| {name} | {tris} | {limit} | {shells} |')
    lines.extend(['','Shells count connected pieces before splitting vertices at UV and normal seams.',
        'The stairs rise 3 m over 5 m. The handrails reach 4.01 m above the lower floor. The safe cage has an open front, as in the turbine hall reference. The shutter has 1.50 m of clearance.',
        '','## Limitations','',
        'The green panels show mirrored wear up close. The stair handrails and portholes show some facets. The cutout wire can shimmer or fade in distant mip levels. I checked unlit renders in Blender and have not tested the target engine.',''])
    Path('out/notes.md').write_text('\n'.join(lines),encoding='utf8')

def build():
    Path('tmp').mkdir(exist_ok=True);Path('out').mkdir(exist_ok=True)
    paint();setup()
    vault();safe();doors();shutter();stairs();rail();ladder();window();tube_light();caged();camera();siren()
    for name,limit in limits.items():
        f=Path('out/'+name+'.glb')
        count,names=audit.examine(f)
        assert count==report[name][0] and count<=limit
        assert not audit.close_faces(audit.read(f)[0]),name
        if name in ('vault-door','safe-cage'):audit.swing(f)
    load_exports()
    if 'proof' in sys.argv:
        names=list(assets)
        for i in range(0,len(names),4):proofs(names[i:i+4],'tmp/proof%d.png'%i,390)
        distant()
    sheet(samples=4 if 'test' in sys.argv else 20)
    notes()
if __name__=='__main__':build()
