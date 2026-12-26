"""Unlit review and release plates. Run with python3 -B plates.py after the Blender bake."""
from actions import *
from reader import GLB
from proof import draw,view
from PIL import Image,ImageDraw
from PIL import ImageFont
from functools import lru_cache
from pathlib import Path
target=Path('out/sw-moves-trimmer.glb')
proofs='study' in sys.argv
render=GLB(target)
@lru_cache(1024)
def sample(n,t):
    return render.pose(n,t)
def rows12(n):
    return [sample(n,float(i)) for i in np.linspace(0,acts[n].N,12)]
ink='#222324'; black='#121415';accent='#944526';light='#F6F3E9'
def box(img,r,c):ImageDraw.Draw(img).rectangle(r,fill=c)
@lru_cache(None)
def font(f,s):return ImageFont.truetype(f,s)
def label(pg,pos,txt,sz=17,c=ink,f='Avenir.ttc',anchor='lm',sp=.7):
    ft=font(f,sz*3);bb=[ft.getlength(a) for a in txt]
    w=int(sum(bb)+3*sp*len(txt)+24)
    mask=Image.new('L',(w,sz*6));d=ImageDraw.Draw(mask)
    u=8
    for ch,l in zip(txt,bb):
        d.text((u,sz*3),ch,font=ft,anchor='lm',fill=255);u+=l+3*sp
    mask=mask.crop(mask.getbbox())
    mask=mask.resize((round(mask.width/3),round(mask.height/3)),Image.Resampling.LANCZOS)
    x,y=pos
    x=round(x-{'lm':0,'mm':.5,'rm':1}[anchor]*mask.width)
    y=round(y-mask.height/2)
    pg.paste(c,(x,y,x+mask.width,y+mask.height),mask)
def camera(p,ang):
    if ang!='hero':return view(p,*ang)
    # Above a 1.8 m player at y=2.5 m. Camera back one pace over the right shoulder.
    eye=v(.44,3.54,2.28);look=v(0,.16,.66);n=unit(eye-look)
    h=unit(np.cross(Z,n));up=np.cross(h,n)
    xyz=(p-eye)@np.stack([h,up,n]).T
    xyz[:,:2]*=norm(eye-look)/(-xyz[:,2,None])
    return xyz
def model(pg,r,q,aa=2,sc=None,base=None,dark=False):
    x,y,w,h=r
    lo=q.min(0);hi=q.max(0)
    if sc is None:sc=min(w/(hi[0]-lo[0]),h/(hi[1]-lo[1]))*.94
    u=(lo[0]+hi[0])*.5
    ctr=(hi[1]+lo[1])*.5 if base is None else hi[1]-(base-h/2)/sc
    im=draw(q@view(np.eye(3),0,0).T,render.F,render.UV,render.atlas,(w,h),(0,0),sc,(-u,0,-ctr),aa)
    if dark:
        mask=im.getchannel('A');im=Image.new('RGBA',im.size,'#000000');im.putalpha(mask)
    pg.paste(im,(x,y),im)
warn=[('notice',0,'SNIPS'),('clip',8,'CLIP'),('clip2',7,'CLIP2'),('snip',9,'SNIP')]
def study():
    Path('tmp/proof').mkdir(exist_ok=True)
    nms=list(acts)
    for j in range(0,len(nms),2):
        page=Image.new('RGB',(2280,1120),'#c8c4bb')
        for i,n in enumerate(nms[j:j+2]):
            l=rows12(n)
            for m,ang in enumerate([(0,0),(90,0),'hero']):
                y=560*i+m*180+19
                if m==0:
                    box(page,(0,y-19,2280,y),ink);label(page,(8,y-9),n,14,light)
                if m==1:box(page,(0,y,2280,y+179),'#dfdbd1')
                for u,p in enumerate(l):
                    q=camera(p,ang)
                    model(page,(u*190,y+2,190,176),q,aa=1)
        page.save('tmp/proof/%s.png'%(j//2))
        print(nms[j:j+2],flush=True)
    page=Image.new('RGB',(1600,780),'#eae8e1')
    for i,(n,t,txt) in enumerate(warn):
        for j,ang in enumerate([(0,0),'hero']):
            q=camera(sample(n,t),ang);model(page,(400*i,390*j,400,382),q,aa=2,sc=168,base=365,dark=True)
    page.save('tmp/proof/5.png')
if proofs:study()
def sheet():
    assert render
    sheet=Image.new('RGB',(1600,3480),'#D7D4C8')
    def band(a,b,c,x=0,w=1600):box(sheet,(x,a,x+w-1,b-1),c)
    def mark(x,y,txt,size=14,c=ink,align='lm',spacing=1.6,f='Avenir.ttc'):
        label(sheet,(x,y),txt,size,c,f,align,spacing)
    def rule(x,y,x2,y2,c):ImageDraw.Draw(sheet).line((x,y,x2,y2),c)
    # Cabinet plate. The figure's neutral presentation is unchanged in this file.
    serif='Georgia.ttf'
    band(0,87,ink)
    mark(34,43,'The Trimmer',49,light,'lm',1,serif)
    mark(1564,43,'MOTION STUDIES     /     10 ACTIONS     /     30 FPS',16,light,'rm',2.4)
    band(87,608,'#CFCCC0')
    neutral=render.pose()
    for x,w,az,txt in [(0,375,0,'FRONT'),(375,230,90,'PROFILE'),(605,370,180,'BACK'),(975,352,-42,'THREE QUARTERS')]:
        model(sheet,(x,99,w,462),camera(neutral,(az,0)),aa=3,sc=330,base=451)
        mark(x+w/2,580,txt,14,ink,'mm',2.5)
    # Face at native ink density, and screen size in a phone viewport.
    band(87,608,'#414240',1327,273)
    detail=draw(sample('notice',0),render.F,render.UV,render.atlas,(273,277),(-12,1),1170,(0,.274,1.185),3)
    sheet.paste(detail,(1327,87),detail)
    band(364,608,'#A4A398',1327,273)
    for i,(x,d,n,t) in enumerate([(1330,6,'notice',0),(1453,9,'clip',8)]):
        model(sheet,(x,377,121 if not i else 145,185),camera(sample(n,t),(0,8)),aa=4,sc=644/(2*tan(radians(30))*d),base=172)
        mark(x+[60,73][i],580,str(d)+' m',15,black,'mm',1.1)
    # Equal scale reading of the preparations. Include the guard for comparison.
    band(608,652,ink)
    mark(30,630,'HELD SILHOUETTES',16,light,'lm',2.2)
    mark(1570,630,'FRONT    /    SAME SCALE',14,light,'rm',2)
    band(652,1010,'#F1EFE6')
    for j,(n,t,txt) in enumerate(warn):
        x=[0,298,765,1175][j];w=[298,467,410,425][j]
        q=camera(sample(n,t),(0,0))
        model(sheet,(x,663,w,305),q,aa=3,base=298,sc=142,dark=True)
        mark(x+w/2,984,['SNIPS    /    GUARD','CLIP    /    0.27 s','CLIP2    /    0.23 s','SNIP    /    0.30 s'][j],14,ink,'mm',1.7)
    # Side proof of actual impact frames
    band(1010,1051,ink)
    mark(30,1030,'CONTACT',16,light,'lm',2.2)
    mark(1570,1030,'STRIKE FRAME    /    LOCAL SPACE',14,light,'rm',2)
    band(1051,1330,'#BABAB0')
    for j,(n,t,ang,desc) in enumerate([('clip',21,(78,1),'CLIP    /    0.70 s'),('clip2',16.3,(-5,24),'CLIP2    /    0.54 s'),('snip',22.55,(-75,1),'SNIP    /    0.75 s')]):
        x=j*533
        if j:rule(x,1070,x,1314,'#94958D')
        q=camera(sample(n,t),ang)
        model(sheet,(x,1055,533,235),q,aa=3,sc=min(210/np.ptp(q[:,1]),488/np.ptp(q[:,0])),base=228)
        mark(x+266,1306,desc,14,ink,'mm',1.7)
    # Twelve evenly spaced instants. Keep a common baseline and reserve more frame
    # width for the very wide poses by scaling them into their frame.
    viewangles=[(0,0),(38,5),(0,6),(-22,7),(147,8),(-29,3),(9,10),(-32,9),(23,6),(-66,15)]
    timing={1:'STEP   1.80 m       /       HIT   0.62 – 0.72 s',2:'STEP   0.70 m       /       HIT   0.45 – 0.55 s',
            3:'STEP   2.00 m       /       HIT   0.66 – 0.76 s'}
    for j,(n,act) in enumerate(acts.items()):
        y=1330+j*215
        band(y,y+215,['#D9D7CE','#CECCC1'][j%2]);band(y,y+38,ink)
        mark(26,y+19,'%02d'%(j+1),14,'#D9B08B','lm',1.4)
        mark(77,y+18,n,23,light,'lm',1.15,serif)
        if j in timing:mark(800,y+19,timing[j],14,'#E3C7A8','mm',1.6)
        mark(1573,y+19,'%.2f s'%(act.N/30),16,light,'rm',1.3)
        ps=rows12(n)
        for i,p in enumerate(ps):
            x=8+i*132;w=132;h=169
            q=camera(p,viewangles[j])
            sc=min(120,125/np.ptp(q[:,0]),159/np.ptp(q[:,1]))
            # Very broad poses are centred vertically to keep the gaze trace legible.
            base=int(min(164,93+np.ptp(q[:,1])*sc*.54)) if j in [1,2,3] else 164
            if j in [6,7,8,9]:base=int(min(164,110+np.ptp(q[:,1])*sc*.42))
            model(sheet,(x,y+42,w,h),q,aa=3,sc=sc,base=base)
            assert np.ptp(q[:,1])*sc<=base+.01 and np.ptp(q[:,0])*sc<=w
            rule(x+66,y+38,x+66,y+41,'#9A9B91')
    sheet.save('out/sheet.png')
    sheet.resize((800,1740),Image.Resampling.LANCZOS).save('tmp/page.png')
if __name__=='__main__' and not proofs:sheet()
