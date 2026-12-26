"""Mount Blender's unlit passes at 3:1 on paper. Run by make.py."""
from functools import lru_cache
from pathlib import Path
import json
import math
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont
import numpy as np

os.chdir(Path(__file__).resolve().parent)
stats = json.loads(Path('tmp/results.json').read_text())
ink = (39,36,32)
coal = (35,33,31)
paper = (238,234,224)
warm = (206,199,185)
faces = {'body':('Avenir Next.ttc',5), 'label':('Avenir Next.ttc',2),
         'title':('Baskerville.ttc',0), 'italic':('Baskerville.ttc',2)}


@lru_cache(None)
def font(face, size):
    file,index = faces[face]
    try:
        return ImageFont.truetype(file,size,index=index)
    except OSError:
        return ImageFont.load_default(size)


def write(canvas, x, y, value, size=16, face='label', tracking=2.5, color=ink, anchor='m'):
    # Set type at double size to get subpixel tracking even on small labels.
    f = font(face, size*2)
    advances = [f.getlength(c)+tracking*2 for c in value]
    w = round(sum(advances)-2*tracking)
    mask = Image.new('L', (w+24, size*4))
    draw = ImageDraw.Draw(mask)
    if not tracking:
        draw.text((12, size*2),value,255,font=f,anchor='lm')
    else:
        dx = 12
        for ch,step in zip(value,advances):
            draw.text((dx,size*2),ch,255,font=f,anchor='lm')
            dx += step
    mask = mask.resize((mask.width//2,mask.height//2), Image.Resampling.LANCZOS)
    x = round(x-6-w*{'l':0,'m':.25,'r':.5}[anchor])
    y = round(y-mask.height*.5)
    canvas.paste(color, (x,y,x+mask.width,y+mask.height), mask)


def mount(height, stops):
    # Subtle variation on the background only. No grades on the renders.
    ys, colors = zip(*stops)
    ramp = np.array([np.interp(np.arange(height),ys,c) for c in zip(*colors)]).T
    grain = np.random.default_rng(27).normal(0,1.55,(height,1600,1))
    return Image.fromarray(np.clip(ramp[:,None,:]+grain+.5,0,255).astype('uint8'))


def heading(canvas,title,small,sub):
    ImageDraw.Draw(canvas).rectangle((0,0,1599,105),fill=coal)
    write(canvas,62,55,title,60,'title',0,paper,'l')
    write(canvas,1538,40,small,18,'label',3,paper,'r')
    write(canvas,1538,72,sub,14,'body',1.7,warm,'r')


def lay(canvas,im,x,y):
    canvas.paste(im,(round(x-im.width/2),round(y-im.height/2)),im)


def plate(name):
    im = Image.open('tmp/'+name+'.png').convert('RGBA')
    return im.resize((im.width//3,im.height//3),Image.Resampling.LANCZOS)


def contact(canvas,x,y,scale,angle=0,elev=0,offset=None):
    # Ground contact follows the actual footprint, also for the perspective row.
    ca,sa = math.cos(math.radians(angle)),math.sin(math.radians(angle))
    se,ce = math.sin(math.radians(elev)),math.cos(math.radians(elev))
    footprint = []
    for u,v in [(-.526,-.282),(.526,-.282),(.526,.269),(-.526,.269)]:
        if offset is None:
            xx = x+scale*(ca*u+sa*v)
            yy = y+scale*(1.05*ce-se*(-sa*u+ca*v))
        else:
            xx = x+scale*(offset+u)*8/(8+v)
            yy = y+scale*1.05*8/(8+v)
        footprint.append((xx,yy))
    # At zero elevation the four projected corners are collinear.
    if offset is None and elev==0:
        l,r = min(pt[0] for pt in footprint),max(pt[0] for pt in footprint)
        ground = footprint[0][1]
        footprint = [(l,ground),(r,ground),(r,ground),(l,ground)]
    for alpha,blur,stretch in [(63,9,6),(128,3.4,2)]:
        mask = Image.new('L',(550,160))
        dx = int(sum(t[0] for t in footprint)/4)-275
        dy = int(sum(t[1] for t in footprint)/4)-80
        hull = [(xx-dx, yy-dy+(stretch if i<2 else -stretch)) for i,(xx,yy) in enumerate(footprint)]
        ImageDraw.Draw(mask).polygon(hull,fill=alpha)
        mask = mask.filter(ImageFilter.GaussianBlur(blur))
        canvas.paste((31,26,22),(dx,dy,dx+550,dy+160),mask)


def sheet():
    canvas = mount(1550, [(0,(191,186,176)),(106,(201,196,186)),
                           (545,(212,207,197)),(900,(198,193,182)),
                           (962,(218,214,202)),(1280,(232,227,213)),
                           (1550,(207,199,183))])
    heading(canvas,'The Wardrobe','THE DROPFIELDS    /    27','WALNUT     /     1.10  ×  0.60  ×  2.10 M')
    plots = [('front',237,496,'FRONT'), ('right',569,496,'SIDE'),
             ('back',902,496,'BACK'), ('angle',1334,496,'THREE QUARTERS')]
    for n,x,y,caption in plots:
        contact(canvas,x,y,302,{'angle':33,'right':90,'back':180}.get(n,0),9 if n=='angle' else 0)
        lay(canvas,plate(n),x,y)
        write(canvas,x,862,caption)
    ImageDraw.Draw(canvas).rectangle((0,906,1599,961),fill=coal)
    write(canvas,64,934,'FRONT    /    8 M',16,'label',2.8,paper,'l')
    write(canvas,1536,934,'THE SHUT-IN AT CENTRE    /    WAIT, FRAME 0',16,'label',2.4,paper,'r')
    for i in range(-2,3):
        contact(canvas,800,1252,216,offset=1.36*i)
    lay(canvas,plate('row'),800,1252)
    canvas.save('out/sheet.png')


def overlay(canvas,n,x,y):
    # Both images have the same projection, origin, resolution and scale.
    # Average their common coverage. Colour only unmatched silhouette pixels.
    a,b = [np.asarray(plate(prefix+n),dtype=np.float32) for prefix in ('','ref_')]
    mix = .5*(a+b)
    mix[:,:,3] = np.maximum(a[:,:,3],b[:,:,3])
    d = (a[:,:,3]-b[:,:,3])/255
    tint = np.where(d[:,:,None]>0,(40,144,149),(216,98,49))
    strength = np.abs(d[:,:,None])
    mix[:,:,:3] = mix[:,:,:3]*(1-strength)+tint*strength
    lay(canvas, Image.fromarray(mix.round().astype('uint8')), x, y)


def proof():
    canvas = mount(930,[(105,(222,218,207)),(930,(205,199,187))])
    heading(canvas,'Case registration','THE DROPFIELDS    /    27','WARDROBE    +    SHUT-IN      /      WAIT, FRAME 0')
    draw = ImageDraw.Draw(canvas)
    for n,x,caption in [('front',237,'FRONT'),('right',602,'SIDE')]:
        overlay(canvas,n,x,483)
        write(canvas,x,846,caption)
    draw.line((788,158,788,862),fill=(146,139,125),width=1)
    overlay(canvas,'plan',1206,341)
    write(canvas,1206,581,'OVERHEAD')
    write(canvas,881,658,'Outer dimensions',37,'title',0,ink,'l')
    def mm(key):
        return '  ×  '.join(f'{v:.0f}' for v in stats[key])+' mm'
    for dy,caption,value in [(714,'FIXED CASE',mm('fixed_mm')),(753,'WARDROBE',mm('outer_mm')),
                             (792,'LARGEST DIFFERENCE',f"{stats['max_bound_error_mm']:.5f} mm"),
                             (831,'AJAR DOOR BEYOND CORNICE',f"{stats['open_extra_mm']:.1f} mm")]:
        draw.line((882,dy-20,1529,dy-20),fill=(154,147,134))
        write(canvas,881,dy,caption,14,'label',1.6,ink,'l')
        write(canvas,1531,dy,value,18,'body',.65,ink,'r')
    for x,c,t in [(66,(60,56,52),'BOTH SILHOUETTES'),(534,(216,98,49),'WAIT ONLY'),(878,(40,144,149),'WARDROBE ONLY')]:
        draw.rectangle((x,887,x+16,903),fill=c)
        write(canvas,x+30,895,t,14,'label',1.5,ink,'l')
    canvas.save('overlay.jpg')


def notes():
    Path('out/notes.md').write_text(f"""# Wardrobe

- {stats['triangles']} triangles in one watertight shell. No loose parts.
- One 1024 × 1024 JPEG, `ink`, identical byte for byte to the original. Material `Linen & walnut`. Minimum UV gutter {stats['margin']:.1f} px.
- [Overlay](../overlay.jpg) against `wait` at frame 0. Fixed case and prop both measure 1100 × 600 × 2100 mm. All six bounds agree within 0.001 mm. The ajar leaf alone adds {stats['open_extra_mm']:.1f} mm of depth.
- Each centre edge moved 7 mm to meet. The upper door edges sit 2.8 mm lower and the back board 0.25 mm inboard to keep the narrow joins above 12 mm.

The shared paint leaves a bright streak along the closed seam. At a distance I find it a little too prominent.
""")


if __name__ == '__main__':
    sheet()
    proof()
    notes()
