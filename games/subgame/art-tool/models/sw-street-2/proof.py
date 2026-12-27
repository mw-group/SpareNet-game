"""Finish the contact print and report after node blender.mjs make.py stage catalog."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
import layout,forms,checks
from read import read_model

def letter(im,far):
    draw=ImageDraw.Draw(im)
    font=ImageFont.load_default(size=17 if far else 19)
    for name,x,y,w,h,_ in layout.boxes(far):
        cx=x+w//2
        cy=y+h-21
        label='sw-'+name
        pad=round(font.getlength(label)/2)+16
        draw.line((x+20,cy,cx-pad,cy),fill='#999286')
        draw.line((cx+pad,cy,x+w-20,cy),fill='#999286')
        draw.text((cx,cy-1),label,anchor='mm',font=font,fill='#302c29')
def sheet():
    layers=[]
    for name in ['court','market','shop','near','far']:
        im=Image.open('tmp/'+name+'.png').convert('RGB')
        assert im.width==1600
        if name in ['near','far']:letter(im,name=='far')
        layers.append(im)
    out=Image.new('RGB',(1600,sum(im.height for im in layers)+4*(len(layers)-1)),'#3b3734')
    y=0
    for im in layers:
        out.paste(im,(0,y))
        y+=im.height+4
    out.save('out/sheet.png',compress_level=5)
    print('Contact sheet',out.size)
def edge_shells(name):
    # Ignore UV splits and separate components meeting at just one peg tip.
    p,u,t,j=read_model(name)
    q,inv=np.unique(p,axis=0,return_inverse=True)
    groups=[]
    for a,b,c in inv[t]:
        s={tuple(sorted(e)) for e in ((a,b),(b,c),(c,a))}
        for g in list(groups):
            if g&s:s.update(g);groups.remove(g)
        groups.append(s)
    return len(groups)
def notes():
    info=['# Morning Scale Street','',
      'All 24 models embed the original 1024 × 1024 `refs/lane.jpg` (429,589 bytes). One unlit material `set`, mesh `hard`. Counts treat surfaces sharing an edge as connected, even across UV seams.','',
      '| Model | Near tris | Far tris | Near shells | Far shells | Lowest overlap |',
      '|---|---:|---:|---:|---:|---:|']
    for name,(_,limit,far_limit) in forms.models.items():
        rows=[]
        for k,cap in [(name,limit),(name+'-far',far_limit)]:
            n,_,boundary,crosses=checks.check(k)
            assert not crosses and n<=cap
            rows.append((n,edge_shells(k)))
        scores=checks.compare(name)
        a,b=rows
        info.append(f'| sw-{name} | {a[0]} | {b[0]} | {a[1]} | {b[1]} | {min(scores)}% |')
    info+=['','Overlap is the lowest silhouette intersection over union in five orthographic samples (front, side, two obliques, overhead). The test uses the same bounds for each pair.','',
       '## Remaining compromises','',
       '- The switch at 45 m is visible on some props. The scale keeps two diagonal stays at distance. The shelf loses the pairs, the washing line closes the gaps and the gate loses its crossbar. The thin sheets differ most from above.',
       '- The six-triangle far chute uses a two-sided skin. Like sections tile, but its end profile differs from the thick near chute. Several far models use separate closed pieces.',
       '- The long linen and broad metal surfaces stretch their trim patches below the density target. The fixed atlas limits padding. The distant horn, board and chute read lighter in the surface samples. Fingers, cloth edges and contact points are finer than the general geometry limits.',
       '','Rebuild with `node blender.mjs make.py stage catalog` then `python3 -B proof.py`. The three scenes and both catalogues use the exported GLB triangles, UVs and embedded image.']
    Path('out/notes.md').write_text('\n'.join(info)+'\n')
if __name__=='__main__':
    notes()
    sheet()
