"""Proof the published triangles, texture, joints and linear samplers without starting Blender."""
from inspect_asset import File,validate
from render import ras
from controls import *
from PIL import Image, ImageDraw, ImageFont
from functools import lru_cache
g=File()
validate(g)
H=3324
sheet=Image.new('L',(1600,H),212)
draw=ImageDraw.Draw(sheet)
ink=29;paper=225
@lru_cache(None)
def font(size,face):
    return ImageFont.truetype(face,size)
def label(x,y,text,size=15,c=33,track=2,align='center',face='Helvetica.ttc'):
    f=font(size,face)
    widths=[f.getlength(l) for l in text]
    length=sum(widths)+track*(len(text)-1)
    x-=length*(.5 if align=='center' else 1 if align=='right' else 0)
    for l,w in zip(text,widths):
        draw.text((round(x),y),l,fill=c,font=f,anchor='lm')
        x+=w+track
def box(x,y,w,h,c):
    draw.rectangle((x,y,x+w-1,y+h-1),fill=c)
def rule(y,a,b):
    box(0,y,1600,43,ink)
    label(30,y+22,a,16,234,2.6,'left')
    label(1570,y+22,b,14,208,1.8,'right')
def place(P,x,y,w,h,az=0,el=3,bg=210,s=100,c=None,pad=9,ss=3,foot=0):
    R=pitch(-el)@yaw(az)
    proj=P@R.T
    low=proj.min(0);high=proj.max(0)
    if c is None:
        s=min(s,(w-2*pad)/(high[0]-low[0]),(h-2*pad)/(high[2]-low[2]))
        center=(low+high)*.5
        if foot:center[2]=low[2]+(h*.5-foot)/s
        c=R.T@center
    im=ras(P,g.f,g.uv,g.img,az,el,w,h,s,bg,c,ss)
    if foot:
        # only the paper under the shoes receives this contact wash
        a=np.asarray(im).copy()
        for k in 'RL':
            m=(g.weights[:,list(bones).index('foot'+k)]>.99)
            if P[m,2].min()>.031:continue
            q=proj[m]
            u,v=np.round([w*.5,h*.5]-(q[q[:,2]<q[:,2].min()+.047].mean(0)-R@c)[[0,2]]*s).astype(int)
            j,i=np.mgrid[:h,:w]
            factor=np.exp(-((i-u)/(s*.26))**2-((j-v-1)/(s*.021))**2)
            a=np.where(a==bg,a*(1-.19*factor),a)
        im=Image.fromarray(a.astype('uint8'))
    sheet.paste(im,(x,y))
    return s
def person(x,y,s,grey):
    # adult traveller at the same scale in the projection plane
    path=[(0,1.80),(.062,1.78),(.085,1.71),(.079,1.637),(.055,1.592),(.061,1.553),
    (.175,1.513),(.219,1.464),(.242,1.307),(.264,1.2),(.298,1.07),(.321,1.01),(.307,.919),(.28,.936),(.259,.985),(.233,1.051),(.191,1.19),(.153,1.312),(.143,1.154),(.179,1.015),(.172,.876),(.135,.597),(.15,.423),(.131,.272),(.113,.096),(.16,.036),(.157,.009),(.061,.009),(.054,.062),(.058,.174),(.034,.393),(.038,.552),(.0,.862)]
    sh=Image.new('L',(int(s*3),int(s*6)),0)
    d=ImageDraw.Draw(sh)
    for side in [-1,1]:
        d.line([(round(sh.width*.5+side*a*s*3),round(sh.height-3*b*s-4)) for a,b in path],fill=255,width=5 if s>70 else 4,joint='curve')
    sh=sh.resize((sh.width//3,sh.height//3),Image.Resampling.LANCZOS)
    sheet.paste(grey,(int(x-sh.width*.5),int(y-sh.height+1),int(x-sh.width*.5)+sh.width,int(y-sh.height+1)+sh.height),sh)
box(0,0,1600,85,ink)
label(31,46,'THE MORNING WEIGHER',41,243,4,'left','Times.ttc')
label(1568,44,'BACK LANES     /     2.50 M     /     3,200 TRIANGLES',15,215,2,'right')
P=g.sample('waits',35)
def top():
    box(0,85,1600,467,paper)
    for x,w,a,name in [(0,249,0,'FRONT'),(249,608,90,'PROFILE'),(857,253,180,'BACK'),(1110,490,43,'THREE QUARTERS')]:
        s=place(P,x,85,w,422,a,3,paper,151,pad=10,ss=4,foot=12)
        print(name,s)
        label(x+w/2,523,name,14,52,2.6)
    # Character details. Frame wider than the collar and do not relight the painted head.
    Q=g.sample('waits',14)
    place(Q,0,552,474,363,-9,2,145,623,[.03,.71,2.237])
    place(Q,474,552,322,363,24,6,175,624,[.485,.587,1.232])
    place(g.sample('waits',38),796,552,354,363,62,7,112,787,[-.385,.992,1.627])
    place(Q,1150,552,450,363,151,9,168,284,[0,-.254,1.95])
    for x,w,txt in [(0,474,'THE CLERK'),(474,322,'IRON HOOK'),(796,354,'WRITING HAND'),(1150,450,'FIVE PANS')]:
        box(x,915,w,39,201)
        label(x+w/2,935,txt,13,47,2.1)
def values():
    rule(954,'VALUE STUDY','3 M    /    10 M          TRAVELLER    1.80 M')
    for i,(x,w,b) in enumerate([(0,534,0),(534,532,128),(1066,534,240)]):
        box(x,997,w,384,b)
        col=[202,230,55][i];grey=[149,209,135][i]
        for xx,ww,s,tx in [(x+7,234,123,'3 M'),(x+328,112,36.9,'10 M')]:
            h=343;az=0;el=1
            q=P@(pitch(-el)@yaw(az)).T
            ctr=(q.min(0)+q.max(0))/2;ctr[2]=q[:,2].min()+(h/2-15)/s
            place(P,xx,997,ww,h,az,el,b,s,(pitch(-el)@yaw(az)).T@ctr,ss=5,foot=15)
            label(xx+ww*.5,1356,tx,13,col,1.5)
        person(x+277,1325,123,grey);person(x+464,1325,36.9,grey)
def extremes():
    rule(1381,'RANGE OF MOTION','SHOULDER PIVOT    ±70°      /      BEAM    3.50 M')
    for y,row,bg in [
        (1424,[(0,482,'lower','75° BEND   /   DISH  2.30 M',81),(482,375,'rear','POISE  1.60 M',80),(857,385,'front70','FRONT LOW   /   70°',57),(1242,358,'rear70','REAR LOW   /   70°',58)],211),
        (1741,[(0,511,'kick','HIGH STEP',69),(511,512,'kneel','KNEEL',62),(1023,577,'prone','PRONE',78)],192)]:
        box(0,y,1600,317,bg)
        for x,w,n,txt,az in row:
            q=g.pose(n)
            place(q,x,y+4,w,272,az,4,bg,123,pad=16,foot=12)
            label(x+w*.5,y+291,txt,13,47,1.9)
    bg=224;y=2058;box(0,y,1600,222,bg)
    for j,a in enumerate([0,90,180,270,360]):
        w=[228,458,228,458,228][j];x=[0,228,686,914,1372][j]
        place(g.pose('turn',a),x,y,w,195,0,5,bg,100,foot=11)
        label(x+w/2,y+204,str(a)+'°',13,42,2)
    box(0,2280,1600,34,198)
    label(800,2297,'FULL TURN      /      BEAM LEVEL AT 1.20 M',13,38,2)
def film(name,y,title,details,az,s,b):
    rule(y,title,details)
    y+=43
    size=231
    tvals=np.arange(10)*({'waits':12,'rounds':4.5}[name])
    for i,t in enumerate(tvals):
        p=g.sample(name,t)
        x=i%5*320;top=y+(i//5)*size
        col=b if i<5 else b+6
        box(x,top,320,size,col)
        R=pitch(-3)@yaw(az)
        q=p@R.T
        ctr=np.array([.0,0.,0.]);ctr[0]=(R@v(.336,.539,1.24))[0];ctr[2]=(104-14)/s
        c=R.T@ctr
        if np.max(abs((q-ctr)[:,0]))*s>159:print('edge',name,i,np.max(abs((q-ctr)[:,0]))*s)
        place(p,x,top,320,208,az,3,col,s,c,ss=4,foot=14)
        label(x+160,top+212,'%02d'%(i+1),12,71,1.6)
top();values();extremes()
film('waits',2314,'WAITS','4.0 S      /      120 FRAMES      /      30 FPS',38,71,196)
film('rounds',2819,'ROUNDS','2.0 M/S      /      1.5 S      /      45 FRAMES      /      30 FPS',73,73.5,217)
sheet.save('out/sheet.png')
