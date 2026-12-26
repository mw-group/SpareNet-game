"""Typeset the plate from the completed Blender renders."""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
from io import BytesIO
import numpy as np,json
from verify import parse,common
tmp=Path('tmp')
out=Path('out')
index=Image.open(tmp/'index.png').convert('RGBA')
assert index.width==1600
layout=json.loads((tmp/'labels.json').read_text())
split=layout[12][2]
paper=Image.new('RGB',index.size,'#e4dfd3')
paper.paste('#d8d2c6',(0,split,1600,index.height))
paper.paste(index,(0,0),index)
draw=ImageDraw.Draw(paper)
draw.line([(0,split),(1599,split)],'#554e43',2)
for name,x,y,w,h in layout:
    far=name.endswith('-far')
    text='sw-'+name
    font=ImageFont.truetype('Menlo.ttc',17 if far else 20)
    while font.getlength(text)>w-28:font=font.font_variant(size=font.size-1)
    W=font.getlength(text)
    cx=x+w*.5;cy=y+h-23
    draw.text((cx,cy),text,font=font,anchor='mm',fill='#362e28')
    if w-W>81:
        draw.line([(x+21,cy+1),(cx-W*.5-14,cy+1)],'#ada495')
        draw.line([(cx+W*.5+14,cy+1),(x+w-21,cy+1)],'#ada495')
sheet=Image.new('RGB',(1600,3206+paper.height),'#373329')
for i in [1,2]:
    scene=Image.open('tmp/view%d.png'%i)
    assert scene.size==(1600,1600)
    sheet.paste(scene,(0,1603*(i-1)))
sheet.paste(paper,(0,3206))
sheet.save(out/'sheet.png',compress_level=5)
paper.save(tmp/'catalog.png')
stats=json.loads((tmp/'stats.json').read_text())
def report(file):
    p,u,t=parse(file)
    p=p.round(6)
    # Edges, rather than isolated touching points, define loose shells.
    shells=[]
    for verts in p:
        a,b,c=[tuple(x) for x in verts]
        edges={frozenset(pair) for pair in ((a,b),(b,c),(c,a))}
        for part in list(shells):
            if edges & part:edges|=part;shells.remove(part)
        shells.append(edges)
    assert len(t)==stats[file.stem][0]
    return len(t),len(shells)
line=[]
assert len(list(out.glob('*.glb')))==len(stats)==24
for name in stats:
    if name.endswith('-far'):continue
    a,b=report(out/(name+'.glb'))
    c,d=report(out/(name+'-far.glb'))
    line.append('| '+name+' | %d | %d | %d | %d |'%(a,c,b,d))
im=Image.open(BytesIO(common[0]))
assert im.size==(1024,1024) and im.format=='JPEG'
summary="""# Pillar

Each GLB contains the same 1024 × 1024 JPEG and one unlit material, `set`. The counts below use edges shared at matching positions, ignoring UV splits. Pieces that touch at one point count separately.

| Part | Triangles | Far | Shells | Far |
| --- | ---: | ---: | ---: | ---: |
"""+'\n'.join(line)+"""

The table surface sits at 0.82 m. The bowls rise to 1.042 m. The open book is blank. The 4° lean and the figures appear only in the two staged views.

## Reservations

The 85% silhouette target still fails in some directions. The distant table has solid end supports and painted place settings. The plumb bob changes shape, the recess loses its square return, and the dust heap loses the raised chisel. Looking straight through the open needle shows the change of section. I would check those transitions in the engine. The wall wash also repeats under very even light.
"""
(out/'notes.md').write_text(summary)
print(sheet.size,len(common[0]),'bytes per atlas')
