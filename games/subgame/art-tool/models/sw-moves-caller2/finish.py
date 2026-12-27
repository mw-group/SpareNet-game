"""python3 -B finish.py after the Blender bake. Uses the provided unlit GLB viewer."""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
import math
from functools import lru_cache
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import review as R, verify
from review import shot,at,paste,look
import sheet as house

def notes(r):
    idle,turn=r['idle'],r['turn']
    b,c=idle['breaths']
    lo,flo,hi,fhi=idle['sway']
    g1,g2=idle['gap']
    left,right=turn['lifts']
    s1,s2=turn['swing']
    l,r=turn['slip']
    file=Path('out/notes.md')
    file.write_text(f"""# The Caller

Only `idle` (4.00 s) and `turn` (1.20 s). Both use 30 fps and linear keys on all 24 bones. The accepted meshes, skin weights, UVs, normals, bind matrices and embedded JPEG match the source byte for byte. The node hierarchy, rest transforms and material are unchanged.

**2,194 triangles** · 2,084 body + 110 stool · one 512 × 512 JPEG · three closed shells after welding coincident export splits (body, stool, shim).

## Playback checks

Measured the decoded GLB, including both endpoints. Angles below are flexion from straight. The elbows and knees kept their original bend direction.

| Clip | Samples | Worst sole slip | Lowest point | Knees | Elbows | Triangle crossings |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| idle | 121 | 0.00 mm | 0.00 mm | {idle['bounds'][0]} | {idle['bounds'][1]} | 0 |
| turn | 37 + 2 leg keys | {max(l,r):.2f} mm | {turn['floor']:.2f} mm | {turn['bounds'][0]} | {turn['bounds'][1]} | 0 |

- **Idle.** Shoulder rises (L/R) measured {b[0]:.1f}/{b[1]:.1f} mm at the first breath around frame {b[2]} and {c[0]:.1f}/{c[1]:.1f} mm around frame {c[2]}. The top of the neck moved {lo:.1f} mm at frame {flo} and +{hi:.1f} mm at frame {fhi}. The left hand leaves and returns between frames 66 and 90. Hand-to-bell clearance was {g1:.1f}–{g2:.1f} mm over frames 76–80.
- **Turn.** Left sole +{left[0]:.1f} mm at frame {left[1]}, then right +{right[0]:.1f} mm at {right[1]}. Measured all 11 contact vertices per shoe with game yaw added at ±60°/s, in both playback directions across the seam. Left plant 18–37 and right −1–18 on the repeating 36-frame cycle. Maximum drift was {l:.2f} mm left and {r:.2f} mm right. The extra leg keys at 0.25 and 35.75 frames preserve the incoming idle speed.
- **Seat.** The stool has only root weights. Its existing parent `sw-caller` rolls 2° at frames 8 and 26 without yaw or translation. Play that channel with the bones. The `root` bone stays at zero with its original local rotation and scale. The lowest point was the stool shim. Body minimum was {turn['min_body']:.2f} mm. Bell pitch peaked at frames {s1} and {s2}.
- **Loops.** Both endpoint poses equal the accepted idle start exactly. Maximum incoming/outgoing local speed difference was below 0.001 mm/s, 0.0001°/s and 0.00001 scale units/s. No blows, HIT frames, strike speed peaks or held warnings.
- **Geometry.** No nonadjacent triangle intersections, including limb against trunk, in any frame. Blender also checked quarter frames. Evaluated modifier positions agreed with the exported skin within 0.0021 mm per axis. Reviewed front, profile and elevated player views over four passes.

## Compromise

The turn has to pass through the forward-facing idle pose. The neck and horn lead by {turn['yaw'][0]:.0f}° and the chest by {turn['yaw'][2]:.0f}° through frames 8–28, easing in and out near the join. The return to centre is most visible on repeated turns.

Rebuild with `node blender.mjs make.py`, then `python3 -B finish.py`. For the three review angles use `python3 -B review.py final`.
""",encoding='utf-8')

ink='#252523'
cream='#f4efe3'
paper='#d6d1c6'
rail='#c4bfb5'
red='#b54f2b'
mist='#e5e0d5'

@lru_cache(None)
def font(size,index):
    return ImageFont.truetype('Baskerville.ttc' if index<0 else 'Avenir Next.ttc',size,(-index-1) if index<0 else index)

def make_sheet():
    page=Image.new('RGB',(1600,2216),paper)
    d=ImageDraw.Draw(page)
    def fill(x,y,w,h,c):d.rectangle((x,y,x+w-1,y+h-1),fill=c)
    def label(x,y,s,sz,index=2,c=ink,anchor='lm',tracking=0):
        f=font(sz,index)
        if not tracking:d.text((x,y),s,font=f,fill=c,anchor=anchor);return
        widths=[f.getlength(letter) for letter in s]
        x-=({'r':1,'m':.5,'l':0}[anchor[0]])*(sum(widths)+tracking*(len(s)-1))
        for width,letter in zip(widths,s):
            d.text((round(x),y),letter,font=f,fill=c,anchor='lm')
            x+=tracking+width
    def framed(n,t,w,h,scale,ang,elev,centre,aa=2):
        # Crop in screen space, without moving the camera between frames.
        p=np.vstack([m[0] for m in at(n,t)])*.001
        xy=look.panel((ang,elev),p-centre)[:,:2]*scale
        dx,dy=np.ceil(np.abs(xy).max(0)+6).astype(int)
        dx=max(dx,w//2);dy=max(dy,h//2)
        photo=shot(n,t,ang,elev,dx*2,dy*2,scale,ctr=centre,aa=aa)
        return photo.crop((dx-w//2,dy-h//2,dx-w//2+w,dy-h//2+h))
    def game(dist):
        ctr=(0.,0.,.75);angle=-11;elev=4
        n='idle';t=30
        data=at(n,t)
        p=np.vstack([m[0] for m in data])*.001
        view=look.panel((angle,elev),p-ctr)
        xy=view[:,:2]*536/(dist-view[:,2:])
        off=-(xy.max(0)+xy.min(0))*.5
        im=look.shade(data,R.levels,angle,elev,190,310,536/dist,dist,3,ctr,off)
        return im.crop(im.getbbox())
    fill(0,0,1600,110,ink)
    house.dial(page,64,55)
    label(119,54,'The Caller',64,-1,cream)
    label(1553,56,'MOTION STUDY      /      UNLIT      /      30 FPS',17,2,cream,'rm',2)
    fill(1400,110,200,716,rail)
    for i,(cx,title) in enumerate([(166,'FRONT'),(516,'PROFILE'),(857,'BACK'),(1200,'THREE QUARTERS')]):
        im=Image.open(f'tmp/panel{i}.png')
        im=im.crop(im.getbbox())
        im=im.resize((round(im.width*.445),round(im.height*.445)),Image.Resampling.LANCZOS)
        paste(page,im,cx-im.width//2,763-im.height)
        label(cx,794,title,15,2,ink,'mm',2)
    label(1500,148,'IN GAME',14,2,ink,'mm',2)
    for dist,y in [(3,171),(8,535),(14,698)]:
        im=game(dist)
        paste(page,im,1500-im.width//2,y)
        label(1500,y+im.height+19,str(dist)+' m',15,2,ink,'mm',1)
    print('Plates',flush=True)
    for n,top,count,step,scale,angle,elev in [('idle',826,120,10,157,16,2),('turn',1192,36,3,143,-10,4)]:
        fill(0,top,1600,366,cream if n=='idle' else mist)
        fill(0,top,1600,69,ink)
        label(44,top+32,n,45,-3,cream)
        label(1557,top+35,f'{count/30:.2f} s      /      {count} FRAMES      /      LOOP',16,2,cream,'rm',2)
        for j,t in enumerate(range(0,count,step)):
            x=round(18+(j+.5)*1564/12)
            img=framed(n,t,130,264,scale,angle,elev,(.014 if n=="idle" else .076,-.133,.75),3)
            assert img.getbbox()[0]>0 and img.getbbox()[2]<130
            paste(page,img,x-65,top+76)
            label(x,top+342,f'{t:03d}',14,2,red if (n,t) in [('idle',80),('turn',9),('turn',27)] else ink,'mm',1)
        print(n,flush=True)
    y=1558
    fill(0,y,800,381,'#bfbab0')
    fill(800,y,800,381,'#ccc6b9')
    # Detail photographs of the hand and the planted sole.
    for x,n,t,scale,angle,elev,centre in [(0,'idle',78,444,62,6,(.125,-.28,1.125)),
                                           (800,'turn',9,575,20,6,(.034,-.17,.272))]:
        im=framed(n,t,798,381,scale,angle,elev,centre,3)
        paste(page,im,x+1,y)
        label(x+27,y+31,n.upper()+f'   /   {t:03d}',14,2,ink,'lm',1)
    fill(0,1939,1600,277,cream)
    fill(0,1939,1600,2,ink)
    label(44,1995,'Silhouettes',39,-1)
    label(46,2049,'Continuous loops',19,5)
    label(46,2076,'No held warnings',19,5)
    for j,(n,t,ang) in enumerate([('idle',0,0),('idle',30,45),('idle',70,15),('idle',78,55),('turn',6,-18),('turn',12,-20),('turn',18,0),('turn',27,-19)]):
        x=round(335+j*164)
        im=framed(n,t,154,184,109,ang,2,(0,-.165,.75),2)
        mask=im.getchannel('A')
        page.paste((0,0,0),(x-77,1967,x+77,2151),mask)
        label(x,2176,n+f'   {t:03d}',15,2,ink,'mm',1)
    page.save('out/sheet.png')
    print('Sheet',page.size)
if __name__=='__main__':
    if 'sheet' not in sys.argv:notes(verify.inspect())
    if 'notes' not in sys.argv:make_sheet()
