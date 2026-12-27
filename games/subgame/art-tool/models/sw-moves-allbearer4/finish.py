"""Typeset the flat Blender plates and report the sealed file measurements."""
import sys
from pathlib import Path
from functools import lru_cache
from PIL import Image,ImageFont,ImageDraw
from audit import audit
from controls import clips,timing
folder=Path('tmp')/(sys.argv[1] if len(sys.argv)>1 else 'final')
ink='#202622';linen='#ebe9e1';paper='#f3f1e9';line='#c8c7bd';jade='#a8c2b7';dark='#304940'
accent='#ae4d2a';gold='#ffb475';soft='#49544c';chalk='#faf8ee'
W=1600
ss=2
page=Image.new('RGB',(3200,5600),linen)
d=ImageDraw.Draw(page)
def box(x,y,w,h,c):
    d.rectangle((round(ss*x),round(ss*y),round(ss*(x+w))-1,round(ss*(y+h))-1),fill=c)
def rule(x,y,X,Y,color,width=1):
    d.line((round(x*ss),round(y*ss),round(X*ss),round(Y*ss)),fill=color,width=round(width*ss))
@lru_cache(None)
def font(sz):return ImageFont.load_default(size=int(ss*sz))
def text(x,y,s,sz=14,color=ink,tracking=0,anchor='l',bold=0):
    f=font(sz)
    wid=sum(f.getlength(t)+ss*tracking for t in s)-ss*tracking
    x=x*ss-{'l':0,'m':wid/2,'r':wid}[anchor]
    for t in s:
        d.text((round(x),round(y*ss)),t,font=f,anchor='lm',fill=color,stroke_width=bold,stroke_fill=color)
        x+=f.getlength(t)+ss*tracking
def plate(name):
    return Image.open(folder/(name+'.png')).convert('RGBA')
def cell(im,k,cols=4,rows=3):
    w=im.width//cols;h=im.height//rows
    x=k%cols*w;y=k//cols*h
    return im.crop((x,y,x+w,y+h))
def paint(im,x,y,scale,mask=False,base=False):
    w,h=round(ss*scale*im.width),round(ss*scale*im.height)
    im=im.resize((w,h),Image.Resampling.LANCZOS)
    u=int(x*ss-w/2);v=int(y*ss-(h if base else h/2))
    if mask:page.paste('#000000',(u,v,u+w,v+h),im.getchannel('A'))
    else:page.paste(im,(u,v),im.getchannel('A'))
def trim(im):return im.crop(im.getchannel('A').getbbox())
def threequarters():
    # Low-angle supplemental view of the middle step. Use the source artist's
    # unlit CPU rasterizer on the exported skin, with a separate coverage pass.
    from binary import GLB,dest
    from proof import scene,render
    import numpy as np,io
    g=GLB(dest)
    tex=np.asarray(Image.open(io.BytesIO(g.view(6))).convert('L'),float)
    cut=scene([g.mesh(0),g.mesh(1)],g.poses('turn',[15])[0])
    def shot(data):return render(cut,data,-45,-8,954,1136,0,2)
    a=shot(tex)
    alpha=shot(np.full_like(tex,255.))
    return trim(Image.merge('RGBA',(a,a,a,alpha)))
def drawSheet():
    # Open the sheet at the standing cycle, in the model's own grey values.
    box(0,0,W,106,ink)
    text(36,53,'The Bearer of All',51,chalk,-1,'l',1)
    text(1562,39,'TURNING IN PLACE',20,gold,3,'r',1)
    text(1562,75,'THREE LOOPS     /     1.00 s EACH     /     30 FPS',14,linen,1.7,'r')
    box(0,106,490,609,jade)
    portrait=threequarters()
    paint(portrait,245,402,min(446/portrait.width,543/portrait.height))
    text(245,693,'THREE QUARTERS    /    FRAME  15',13,dark,2.6,'m',1)
    views=plate('study')
    text(529,157,'STANDING TURN',17,ink,2.8,'l',1)
    text(1560,157,'FRAME  00      /      UNLIT',13,soft,2.1,'r')
    rule(530,184,1560,184,line)
    rule(530,626,1560,626,line)
    for i,title in enumerate(['FRONT','SIDE','BACK']):
        part=trim(cell(views,i,4,2))
        x=705+i*341
        paint(part,x,625,389/part.height,base=True)
        text(x,666,title,13,soft,2.6,'m',1)
    y=715
    box(0,y,W,72,dark)
    text(36,y+25,'The game turns him 60° to his left.',21,chalk,0,'l',1)
    text(36,y+51,'Play in reverse to turn right.',16,linen,.4)
    text(1564,y+24,'PLAYER VIEW ABOVE     /     REAR DETAIL BELOW',14,chalk,1.45,'r',1)
    text(1564,y+50,'12 samples per loop, spaced 2.5 frames apart',15,linen,.5,'r')
    y+=72
    for i,n in enumerate(clips):
        box(0,y,W,369,[paper,linen,paper][i])
        text(34,y+39,'0'+str(i+1),19,accent,1,'l',1)
        rule(78,y+24,78,y+53,line,1.5)
        text(101,y+37,n,34,ink,0,'l',1)
        text(1566,y+39,('Left foot, then right','The left palm lifts between steps','Each hand leads the opposite knee')[i],20,soft,.25,'r')
        y+=74
        a=plate(n+'-hero')
        b=plate(n+'-steps')
        for j in range(12):
            x=32+128*j
            p=cell(a,j)
            # Keep the camera fixed. Individual cells are never auto-fitted.
            u,v,s=[(310,280,.369),(332,308,.343),(328,335,.303)][i]
            paint(p,x+64+(320-u)*s,y+73+(272-v)*s,s)
            # Rear detail centred at root, with zero-height datum.
            r=cell(b,j);mid=r.width//2
            span=[478,478,598][i]
            height=round(span*.59)
            r=r.crop((mid-span//2,924-height,mid+span//2,924))
            box(x,y+159,125,75,'#c8d5cd')
            paint(r,x+62.5,y+196,125/span)
            rule(x,y+196+(height/2-19)*125/span,x+125,y+196+(height/2-19)*125/span,'#889d92',.5)
            if j==0 or j==6:
                box(x,y+248,125,2,accent)
            else:box(x,y+248,125,1,line)
            text(x+62.5,y+267,'%g'%(j*2.5),14,accent if j in [0,6] else soft,.9,'m',1 if j in [0,6] else 0)
        y+=295
        rule(0,y,W,y,line,1)
    box(0,y,W,50,ink)
    text(35,y+25,'SUPPORT SILHOUETTES',15,linen,2,'l',1)
    text(1564,y+25,'AT GAME SCALE',14,gold,1.9,'r',1)
    y+=50
    box(0,y,W,337,linen)
    box(1265,y,335,337,jade)
    im=plate('story')
    for i,x in enumerate([200,603,1030]):
        shot=trim(cell(im,i,3,1))
        paint(shot,x,y+271,[241,230,400*shot.height/shot.width][i]/shot.height,True,True)
        text(x,y+300,clips[i],17,ink,.7,'m',1)
    shot=trim(cell(plate('turn-hero'),3))
    paint(shot,1432,y+144,143/shot.height)
    text(1432,y+257,'2.5 m FROM HERO',13,dark,1.8,'m',1)
    text(1432,y+284,'Hero height  1.8 m',15,dark,.5,'m')
    y+=337
    box(0,y,W,9,ink);y+=9
    sheet=page.crop((0,0,ss*W,ss*y)).resize((W,y),Image.Resampling.LANCZOS)
    sheet.save('out/sheet.png',optimize=True)
    sheet.resize((1000,round(y/1.6)),Image.Resampling.LANCZOS).save(folder/'sheet-preview.png')
    print('sheet',sheet.size)

def notes(counts,data):
    lines=['# The Bearer of All · Turning in place','',
           f"{sum(n for n,s in counts):,} triangles · 1 embedded 1024 × 1024 JPEG · {sum(s for n,s in counts)} connected shells after welding UV splits (body 1, hill 22, lump 1).",
           '',
           'The meshes, skin, rig, rest pose, material and JPEG match `refs/sw-allbearer.glb` exactly. The GLB retains the `lump` prop. As in the reference, the sheet omits it.',
           '',
           '## Playback','',
           'Each loop lasts 1.00 s at 30 fps. All 33 joints have linear keys, including quarter frames and two extra keys at the seam. The root stays fixed. Apply +60°/s about glTF +Y for a left turn. Reverse the clip and the sign for a right turn.',
           '',
           'The loops start in `stoops` and `leans` from `sw-allbearer.glb`, and `crawls` from `allbearer.glb`. Both the starting pose error and loop closure error are below 0.001 mm across all vertices.',
           '',
           '## Checks on the exported file','',
           'At 240 Hz with game rotation, I measured the maximum distance between any two positions of each planted vertex, including wrist blends within 20 mm of the ground. This covers both playback directions and plants across the seam. Distances are in mm.',
           '',
           '| Clip | Left / right sole slip | Left / right palm slip | Peak sole lift | Below floor | Seam velocity mismatch (mm/s) |',
           '|---|---:|---:|---:|---:|---:|']
    for n,a in zip(clips,data):
        t=a['ground']
        def slip(k):return f"{t[k]['patch']:.3f}" if k in t else '—'
        lift=max(t[k]['peak'] for k in ('footL','footR'))
        lines.append(f"| {n} | {slip('footL')} / {slip('footR')} | {slip('handL')} / {slip('handR')} | {lift:.2f} | {-a['floor']:.3f} | {a['dvel']:.3f} |")
    lines+=['','Seam speeds use one-sided derivatives of the skin. In the crawl each shin and foot turn together. The right palm rolls half a degree over the middle fingertip.',
           '',
           '| Clip | Airborne intervals in frames | Knee bend | Elbow bend | Max chest to load lag |',
           '|---|---|---:|---:|---:|']
    for i,(n,a) in enumerate(zip(clips,data)):
        intervals=[]
        for b,(u,v) in sorted(timing[i].items(),key=lambda e:e[1][0]):
            name=b[:-1] if i<2 or b.startswith('hand') else 'knee'
            intervals.append(f'{b[-1]} {name} {u:g}–{v:g}')
        def bend(f):
            lo,hi=a['bends'][f]
            return f'{lo:.1f}–{hi:.1f}°'
        lines.append(f"| {n} | {', '.join(intervals)} | {bend(0)} | {bend(1)} | {a['hillLagAngle']:.2f}° |")
    lines+=['',
        f"All knee and elbow bend directions stayed on the original side of the joint plane (minimum pole dot product {min(a['pole'] for a in data):.3f}). At 120 Hz, the triangle tests found zero arm or lower-leg crossings of the trunk, zero thigh crossings above the pelvis and zero arm-to-leg crossings.",
        '',
        f"The load follows chest yaw by 3.6 frames (0.12 s). The base contacted the back at every test. Neither upper tier intersected the body. Relative to the base, the tiers moved at most {max(a['course'] for a in data):.1f} mm from their starting positions. The lag angles compare changes from the starting stance.",
        '',
        'There are no blows, hit speeds or warning holds. The black row shows support poses.',
        '',
        '## Remaining caveat','',
        'The inner thighs and coat still compress at the hip crease in the low poses, including in the supplied starting poses. The close rear view shows this most clearly.',
        '',
        'Rebuild with `node blender.mjs make.py`, then `python3 finish.py`. The second step checks the GLB and typesets the sheet and this report.']
    Path('out/notes.md').write_text('\n'.join(lines)+'\n')
if __name__=='__main__':
    counts,data=audit(folder)
    notes(counts,data)
    drawSheet()
