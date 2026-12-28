"""Oil and enamel. Atlas rectangles are in image pixels, measured down from the top left."""
import numpy as np, math, random
from math import sin,cos,pi
tiles={}
colors=['blue','red','green','sand','silver','gold']
# roof, sun, colour, reflected sky, deep shade, occlusion
inks=[
('a2e7ff','5cbfff','2982de','3251a4','163277','0e214e'),
('ffb485','ff7251','e44a39','af2839','772237','471a31'),
('b6ffd4','74e4ad','32b289','18867c','185566','163649'),
('fff2b7','ffdc8b','e6b164','b87841','824342','552939'),
('f5ffff','d3e6f0','95acc9','667dab','3f5179','213052'),
('fff49a','ffdb4a','ffb526','e47418','a04629','64312c')]
def tile(name,x,y,w,h):
    tiles[name]=(x+5,y+5,w-10,h-10)
for i,c in enumerate(colors):
    tile(c,0,100*i,388,100)
    tile(c+'D',388,100*i,100,100)
    tile(c+'T',488,100*i,200,100)
tile('main',688,0,168,320)
tile('jib',856,0,168,320)
tile('boat',688,320,336,81)
tile('teak',688,401,336,79)
tile('boom',688,480,336,66)
tile('yellow',688,546,336,54)
tile('hull',0,600,1024,146)
tile('ivory',0,746,226,198)
tile('tower',226,746,212,198)
tile('stack',438,746,130,114)
tile('transom',438,860,130,84)
tile('cab',568,746,170,108)
tile('caution',568,854,170,90)
tile('leg',738,746,286,80)
tile('track',738,826,286,62)
tile('deck',738,888,286,56)
for i,c in enumerate(['night','metal','sandstone','roof','wire','bamboo','signal','amber']):
    tile(c,128*i,944,128,80)
white='fff9e6'; navy='111e40'; ink='0a1834'; sun='ffb829'
def rgb(a):
    if isinstance(a,str):return np.array(list(bytes.fromhex(a)),dtype=np.float32)
    return np.asarray(a,dtype=np.float32)
def clip(x):return np.clip(x,0.,1.)
def mix(a,b,t):return rgb(a)+(rgb(b)-rgb(a))*np.asarray(t)[...,None]
def ramp(t,*fields):
    vs,cs=zip(*fields)
    return np.stack([np.interp(t,vs,k) for k in np.array([rgb(c) for c in cs]).T],axis=-1).astype('f')
def glow(v,r):return np.exp(-(v/r)**2)
def pts(values):
    return np.array(values).reshape(-1,2)
def curve(path,n=28):
    ps=pts(path)
    k=np.linspace(0,1,n)[:,None]
    return np.concatenate([(1-k)**3*a+3*(1-k)**2*k*b+3*(1-k)*k*k*c+k**3*d for a,b,c,d in zip(ps[0::3],ps[1::3],ps[2::3],ps[3::3])])
S=3
class Panel:
    def __init__(self,id):
        self.id=id
        self.ox,self.oy,self.w,self.h=tiles[id]
        y,x=np.mgrid[:self.h*S,:self.w*S].astype('f')
        self.x=(x+.5)/S
        self.y=(y+.5)/S
        self.u=self.x/self.w
        self.v=self.y/self.h
        self.im=np.zeros((*x.shape,3),'f')
    def gradient(self,stops,coord=None):
        self.im[:]=ramp(self.v if coord is None else coord,*stops)
    def overlay(self,c,a=1):
        self.im+= (rgb(c)-self.im)*clip(a)[...,None]
    def _box(self,x1,y1,x2,y2):
        return np.s_[max(0,int(S*y1)):max(0,int(S*y2+1)),max(0,int(S*x1)):max(0,int(S*x2+1))]
    def put(self,b,c,amt):
        if isinstance(c,np.ndarray) and c.ndim==3:c=c[b]
        self.im[b]+=(rgb(c)-self.im[b])*np.asarray(amt,dtype='f')[...,None]
    def r(self,x,y,w,h,c,a=1,d=0):
        b=self._box(x,y,x+w,y+h)
        X=abs(self.x[b]-x-w*.5)-w*.5+d
        Y=abs(self.y[b]-y-h*.5)-h*.5+d
        self.put(b,c,a*((np.maximum(X,0)**2+np.maximum(Y,0)**2<=d*d)&(X<=d)&(Y<=d)))
    def dot(self,x,y,r,c,a=1):
        b=self._box(x-r,y-r,x+r,y+r)
        self.put(b,c,a*((self.x[b]-x)**2+(self.y[b]-y)**2<r*r))
    def poly(self,ps,c,a=1):
        p=pts(ps)
        b=self._box(*p.min(axis=0),*p.max(axis=0))
        x,y=self.x[b],self.y[b]
        inside=np.zeros(x.shape,bool)
        for (u,v),(s,t) in zip(p,np.roll(p,-1,axis=0)):
            if abs(t-v)>1e-6:
                inside^=((y<v)!=(y<t))&(x<((s-u)*(y-v)/(t-v)+u))
        self.put(b,c,a*inside)
    def line(self,ps,r,c,a=1):
        p=pts(ps)
        for (u,v),(s,t) in zip(p,p[1:]):
            b=self._box(min(u,s)-r,min(t,v)-r,max(u,s)+r,max(v,t)+r)
            x,y=self.x[b]-u,self.y[b]-v
            dx,dy=s-u,t-v
            k=clip((x*dx+y*dy)/max(.00001,dx*dx+dy*dy))
            self.put(b,c,a*((x-dx*k)**2+(y-dy*k)**2<(r/2)**2))
    def wear(self,n,x0=0,y0=0,x1=None,y1=None,scale=1):
        for j in range(n):
            x=random.uniform(x0,x1 or self.w)
            y=random.uniform(y0,y1 or self.h)
            w=(random.random()**3*6+.75)*scale
            h=(random.random()*.8+.24)*scale
            slope=random.uniform(-.35,.08)*w
            shape=np.array([[x-w*.4,y+h],[x,y],[x+.6*w,y+slope],[x+w,y+slope+h*.54],[x+.22*w,y+h*1.1]])
            a=random.uniform(.18,.54)
            self.poly(shape+[0,h*.65],white,a)
            self.poly(shape,random.choice([navy,'9c4223','66303c',white]),a)
    def finish(self,atlas):
        ar=self.im.reshape(self.h,S,self.w,S,3).mean((1,3))
        y,x=np.mgrid[:self.h,:self.w]
        grain=np.random.randn(self.h,self.w)*1.75+.82*np.random.randn(self.h,1)+np.sin(x*.1+y*.3)*1.1
        ar+=grain[:,:,None]
        atlas[self.oy-5:self.oy+self.h+5,self.ox-5:self.ox+self.w+5]=np.pad(ar,((5,5),(5,5),(0,0)),mode='edge')
def tern(p,x,y,w,h,eye=True,shade=True):
    # Angular wedge tail, upturned wing and dipping bill
    def q(path,c,a=1,dx=0,dy=0):
        p.poly(pts(path)*[w/100,h/60]+[x+dx,y+dy],c,a)
    shape=[0,55,26,45,40,36,33,33,29,25,20,22,16,16,1,7,30,10,48,15,57,24,62,27,73,21,81,13,86,11,92,13,100,16,89,17,81,21,65,35,55,40,32,46,13,60,20,51]
    wing=[53,30,65,13,91,0,79,10,77,16,68,19,65,29]
    if shade:
        q(wing,ink,.42,0,h*.037)
        q(shape,ink,.52,0,h*.04)
    q(wing,'dadff2')
    q([53,31,65,22,80,9,77,16,68,20,63,31],'849cce')
    q(shape,white)
    q([11,10,30,13,47,19,56,29,44,26,40,23,27,22,39,22],'ffdea5')
    q([19,53,46,39,61,35,75,26,64,36,54,41,32,46],'f3c782')
    q([53,31,49,26,32,24,42,31,31,27,26,21,41,23],'dbc7b3')
    q([89,13,100,16,89,17],'ff6a24')
    if eye:p.dot(x+w*.858,y+h*.248,max(w*.011,.62),ink)
def bolt(p,x,y,s=1):
    p.dot(x,y+.55*s,1.27*s,white,.63)
    p.dot(x,y,1.35*s,navy,.75)
    p.dot(x-.1*s,y-.27*s,.8*s,'c6d5de')
    p.dot(x-.3*s,y-.46*s,.44*s,white)
def plaque(p,x,y,w,h,light=True):
    a,b=(white,navy) if light else (navy,white)
    p.r(x,y+.8,w,h,ink,.65,d=.8)
    p.r(x,y,w,h,a,.96,d=.65)
    for i in range(int(w*.4)):
        p.r(x+1.4+i*1.8,y+h*.21,random.choice([.5,.7,1.1]),h*.42,b)
    p.r(x+1.5,y+h*.75,w*.57,.6,b)
    p.r(x+w*.72,y+h*.71,w*.18,.9,b)
def hazard(p,x,y,w,h,black=navy):
    p.r(x,y,w,h,'ffc337')
    step=w/4
    for i in range(4):
        t=x+i*step
        p.poly([t,y+h,t+.53*step,y,t+step,y,t+.47*step,y+h],black)
def casting(p,x,y,size):
    s=size
    p.r(x-1,y+.15,s+2,s+1.2,ink,.92,1.4)
    p.r(x,y,s,s,'b45823',1,1)
    p.r(x,y,s,s*.82,'ffbc21',1,1)
    p.r(x+.2,y+.1,s-.8,1.35,'fffaa3')
    p.r(x+.4,y+.6,1.2,s-1.4,'ffe25d')
    p.r(x+s*.26,y+s*.25,s*.49,s*.57,'ffe56c',1,1.75)
    p.r(x+s*.26,y+s*.19,s*.49,s*.52,ink,1,1.75)
    p.r(x+s*.31,y+s*.41,s*.38,s*.23,'734242',1,.92)
def box(p,i,kind):
    a,b,c,d,e,f=inks[i]
    x,y,u,v=p.x,p.y,p.u,p.v
    w,h=p.w,p.h
    roof=kind=='T'
    door=kind=='D'
    edge=np.minimum(x,w-x)
    rail=np.minimum(y,h-y)
    p.gradient([(0,a),(.03,b),(.082,e),(.125,d),(.25,c),(.55,c),(.89,d),(.93,e),(.965,d),(1,f)])
    if roof:p.gradient([(0,b),(.04,a),(.08,b),(.7,b),(.92,c),(.98,b),(1,a)])
    p.overlay(a,.24*glow(u-.23,.28)*glow(v-.35,.38))
    p.overlay(f,.3*glow(edge,12))
    p.overlay(f,.37*glow(u-.8,.28)*v)
    if not door:
        # Pressed channels, including sunlit return and reflected lower bevel
        cells=10 if not roof else 16
        l=11 if not roof else 7
        t=((x-l)*cells/(w-2*l))%1.
        fy=6+np.maximum(np.abs(t-.5)-.22,0)*10
        dist=np.minimum(rail-fy,edge-l)
        m=clip(dist*1.5)
        factor=np.interp(t,[0,.11,.14,.18,.27,.29,.45,.62,.68,.73,.86,.91,1],[0,0,-.08,-.61,-.27,-.13,-.095,-.16,-.29,-.32,.43,.06,0])
        factor+=np.where(y<45,-.48,.42)*glow(dist-.85,1.4)
        strength=.57 if roof else .93
        p.overlay(f,clip(-factor)*m*strength)
        p.overlay(a,clip(factor)*m*strength)
        p.overlay(white,.65*glow(t-.849,.014)*m*strength)
        p.overlay(white,.13*glow(v-.27+.16*u,.058)*m)
        p.overlay(f,glow(np.minimum(edge,rail)-4.6,1.25)*.65)
        if not roof:
            # flare stripe cut around the tern
            for j in range(2):
                xx=81-j*26
                p.poly([xx,68,xx+37,62,xx+30,65,xx+6,69],white,.7)
            p.poly([54,76,150,60,133,66,80,76],sun)
            p.poly([105,66,143,60,138,62,121,65],white)
            tern(p,110,9,145,69)
            p.overlay(f,m*clip(-factor)*.56)
            p.overlay(a,m*clip(factor)*.25)
            plaque(p,322,62,33,12)
            p.r(319,64,1,10,white)
            for k in range(5):p.r(22,14+2*k,16-k*1.8,.97,white,.86)
            p.poly([335,42,344,51,335,60,326,51],white)
            p.poly([335,43.5,342.5,51,335,58.5,327.5,51],sun if i!=5 else 'ff7330')
            p.line([335,47.5,335,52],1.8,ink)
            p.dot(335,54.5,.93,ink)
            for j in [32,w-32]:
                p.r(j-4,77,8,2.5,ink,.6,1)
                for k in range(3):p.r(j-3+2*k,77,1,2,b)
    else:
        for j in [5,46]:
            p.r(j,6,39,78,f,.88,1.7)
            for k in range(4):
                yy=7+19*k
                p.r(j+1,yy,37,18,c,1,1.6)
                p.r(j+1,yy,37,1.3,b,.83)
                p.r(j+3,yy+2,33,14,e,.71,2)
                p.r(j+4,yy+4,31,11.8,c,.94,1.5)
                p.r(j+4,yy+14,31,1.7,b,.98,1)
            for hy in [13,40,72]:
                xx=j-3 if j==5 else j+33
                p.r(xx,hy,9,5,ink,.64,1)
                p.r(xx,hy,9,3,'98baca',1,.6)
                p.r(xx,hy,9,.95,white)
                bolt(p,xx+4,hy+1)
        for q in [15,36,54,75]:
            p.r(q-1,5,5,81,f,.68,1)
            p.r(q-2,5,4,80,'495677',1,.9)
            p.r(q-1.7,5,2,80,'ccdfeb')
            p.r(q-1.3,5,.82,80,white)
            for yy in [6,27,60,80]:
                p.r(q-3,yy,6,3,ink,1,.5)
                p.r(q-3,yy,6,1.8,'adb7cb')
                p.r(q-3,yy,6,.76,white)
            p.r(q-1,52,8,3,ink,.65,.6)
            p.r(q-1,51,8,2,'d3d7db')
            p.r(q+3,50,1.8,3,sun)
        plaque(p,58,12,13,9)
        hazard(p,18,71,15,5)
        p.r(18,12,14,11,navy,.63,1)
        tern(p,19,13,12,8,False,False)
    p.overlay(a,.75*glow(rail-2.,.66))
    p.overlay(f,.65*glow(rail-4.3,.62))
    p.overlay(a,.7*glow(edge-1.9,.66))
    if not roof:
        p.overlay(f,.65*glow(edge-5.,.96))
        for xp in [0,w-10]:
            for yp in [0,80]:casting(p,xp,yp,10)
        for xx in np.linspace(14,w-14,6 if door else 16):
            for yy in (3,87):bolt(p,xx,yy,.72)
        if not door:
            for xx in (w*.35,w*.65):
                p.r(xx-10,84,20,6,ink,.55,.7)
                p.r(xx-9,85,18,3,ink)
                p.r(xx-9,88,18,1,b)
            for xx in [13,w-37]:hazard(p,xx,.4,24,3.2)
    p.wear(round(.13*w),y0=78,scale=1.1)
    p.wear(round(.085*w),y1=13)
    p.wear(round(.095*w),scale=.74)
def opening(p,x,y,w,h,r=3,lit=False):
    p.r(x-1.3,y-1,w+2.6,h+3.1,'faffff',.72,r+1)
    p.r(x-1.6,y-2,w+3.2,h+3.6,'49617b',1,r+1.5)
    p.r(x-1,y-1.2,w+2,h+2,ink,1,r+1)
    p.r(x,y,w,h,ramp((p.y-y)/h,*([(0,'df7f36'),(.16,'ffbd50'),(.44,'ffea9e'),(.78,'fff9cf'),(1,'ffcc5a')] if lit else [(0,'121733'),(.27,'155079'),(.69,'26a6c3'),(1,'83e5eb')])),1,r)
    p.poly([x+w*.46,y+.2,x+w*.76,y+.2,x+w*.45,y+h-.3,x+w*.15,y+h-.3],white,.15)
    p.r(x+2,y+h-1,w-4,.8,white,.57)
def life(p,x,y,r):
    p.dot(x,y+r*.13,r*1.12,navy,.63)
    r0=np.hypot(p.x-x,p.y-y)
    theta=np.arctan2(p.y-y,p.x-x)
    band=clip((r-r0)*3)*clip((r0-.48*r)*3)
    p.overlay('e64324',band)
    p.overlay(white,band*(np.cos(4*theta)>.56))
    p.overlay(navy,band*.68*clip(.4+np.sin(theta)*.55)*clip(abs((r0/r-.71)*4)))
    p.overlay(white,band*.65*glow(r0-r*.79,r*.078)*clip(.5-np.sin(theta)*.6))
def plating(p,nx,ny):
    for i in range(1,nx):
        x=p.w*i/nx
        p.r(x,0,.86,p.h,navy,.26)
        p.r(x+1,0,.64,p.h,white,.18)
    for j in range(1,ny):
        y=j*p.h/ny
        p.r(0,y,p.w,.86,navy,.25)
        p.r(0,y+1,p.w,.65,white,.18)
def hull(p):
    x,y,u,v=p.x,p.y,p.u,p.v
    st=p.id=='transom'
    p.gradient([(0,'5273a2'),(.021,'95cce6'),(.025,'3d5e9e'),(.10,'284883'),(.15,'16264e'),(.19,'213568'),(.49,'214988'),(.66,'163868'),(.73,'111f49'),(.74,'451e3c'),(.755,'ad3034'),(.79,'ed5035'),(.91,'bd2434'),(1,'571832')])
    p.overlay('70d3f5',.42*glow(v-.68,.031))
    p.overlay('6498ff',.28*glow(u-.22,.15))
    p.overlay(ink,.52*(glow(u-.005,.026)+glow(u-.926,.045)))
    p.overlay('63a0ff',.42*glow(u-.88,.035))
    plating(p,4 if st else 23,5)
    if st:
        p.r(0,1,120,2.4,sun)
        for x1 in [14,78]:
            p.r(x1,7,28,6,'709ec1',1,3)
            p.r(x1,6,28,6,ink,1,3)
        for j in [-1,1]:
            p.poly([60+60*j,44,60+60*j,36,60+21*j,54,60+32*j,54],sun)
        tern(p,33,17,54,31)
        p.wear(35)
        return
    # Hull boot stripe and two broad S-shaped pinstripes
    p.r(0,98.7,1014,1.6,'fff5d7',.93)
    p.r(0,100.3,1014,1.8,ink)
    p.r(0,102.4,1014,1.3,'ff9770',.66)
    def sweep(a,b,c):
        path=np.vstack([curve(a,60),curve(b,60)[::-1]])
        p.poly(path+[0,2],ink,.78)
        p.poly(path,c)
    sweep([0,99,200,-30,423,164,700,36],[0,101,200,-9,407,174,700,36],ramp(u,(0,'ffa729'),(.2,'fff5ce'),(.5,sun),(.67,'fff59c')))
    sweep([70,99,157,50,185,43,350,62],[126,99,197,55,220,52,350,62],white)
    sweep([508,99,611,59,638,33,770,18],[543,99,619,65,655,35,770,18],white)
    p.line(curve([0,98,200,-30,423,164,700,36],60),1.4,white,.9)
    p.r(0,.6,1014,4,'ffaf2d')
    p.r(0,0,1014,1.6,'fff9be')
    p.r(0,6,1014,1.4,white,.67)
    for j in range(9):
        xx=34+j*73
        for dx in [0,29]:
            p.r(xx+dx-1,9,25,10,'7299be',1,4.5)
            p.r(xx+dx-1,8,25,10,ink,1,4.5)
            p.r(xx+dx+2,14,18,2,'314571',1,1)
        bolt(p,xx+25.8,13,.84)
    tern(p,706,13,186,85)
    # Hawse pipe and bronze stockless anchor
    p.poly([923,23,976,18,966,76,912,82], '7295c6')
    p.poly([924,21,977,16,966,73,913,79], '101d3f')
    p.poly([928,25,973,20,962,68,918,74], '09172d')
    p.poly([931,26,971,21,964,29,920,61], '192a4d')
    p.dot(948,34,7,'6f4935')
    p.dot(948,33,6,'f1d9ae')
    p.dot(948,33,3,ink)
    p.poly([944,35,951,36,947,58,956,52,951,49,965,41,964,56,960,54,944,68,931,60,925,61,927,46,938,55,934,56,941,59],'a57650')
    p.poly([944,35,947,34,944,61,941,59],'fff6d1')
    p.poly([945,60,965,41,960,54,944,68],'d7a975')
    p.line([927,46,938,55,934,56,941,59],1.5,white)
    for xx in [51,356,904,985]:
        for a in range(7):
            p.r(xx,79+a*4,6 if a%2==0 else 3,1.5,white,.85)
    for xx in [168,861]:
        p.dot(xx,88,6,white)
        p.dot(xx,88,4.4,'18345a')
        p.line([xx-7,88,xx+7,88],1.4,white)
    for i in range(52):
        xx=random.uniform(0,1014)
        p.poly([xx,20,xx+2.3,20,xx+1,random.uniform(26,71)],'c96342',.32)
    p.wear(190,y0=90,scale=1.6)
    p.wear(125,scale=1.1)
def house(p):
    x,y,u,v=p.x,p.y,p.u,p.v
    w=p.w
    front=p.id=='tower'
    cab=p.id=='cab'
    p.gradient([(0,'fffaea'),(.06,'f6dfcf'),(.08,'4b5476'),(.27,'9eb0c2'),(.30,'faf9e7'),(.35,'f1e6d9'),(.39,'b1b6c8'),(.5,'ffffee'),(.89,'decdbb'),(1,'7b7d98')])
    p.overlay(navy,glow(np.minimum(u,1-u),.11)*.22)
    plating(p,6,4)
    if cab:
        for xx in [9,54,112]:opening(p,xx,12,49 if xx==54 else 39,44)
        p.r(0,60,w,2.1,navy)
        p.r(0,63,w,6.4,sun)
        p.r(0,68,w,.9,white)
        p.r(0,90,w,8,'33476b')
        for j in range(5):
            p.r(106,74+2.6*j,32,1.6,ink,.84,.5)
        tern(p,17,71,37,17)
        for xx in [4,51,107,156]:
            for yy in (10,57,79):bolt(p,xx,yy)
        p.wear(25)
        return
    for yy in [62,94,126,158]:
        p.r(0,yy-10,w,32,ramp(y-yy,(-10,'efe4d3'),(-5,'fffff0'),(-4,'a5bbcc'),(-2,'839ab1'),(0,'555070'),(5,'a5a9ba'),(21,'f3ebde')),.92)
        p.r(0,yy-8,w,1.8,'f3a42a')
        p.r(0,yy-6,w,1,white)
    p.r(0,2,w,4,white)
    p.r(0,6,w,2,sun)
    p.r(0,9,w,41,navy)
    for j in range(6):
        span=(w-9)/6
        xx=6+span*j
        opening(p,xx,12,span-3.3,34)
        p.poly([xx,39,xx+span-4,25,xx+span-4,39,xx,43], '8ef4ff',.22)
    p.r(0,48,w,1.4,sun)
    for k in range(4):
        y0=64+32*k
        if front:
            for j in range(8):opening(p,6+j*24,y0,20,12,2,True)
        else:
            for j in [0,1,3,4,5,7]:
                opening(p,10+j*25,y0+1,16,11,1.6)
            for j in [2,6]:
                if (j==2 and k==1) or (j==6 and k==3):
                    life(p,18+j*25,y0+6,9.3)
                else:
                    for l in range(5):
                        p.r(10+j*25,y0+1+l*2.4,16,1.3,navy,.92)
    p.wear(28,scale=.62)
def stack(p):
    p.gradient([(0,'09142d'),(.06,'7083a0'),(.09,'233a5b'),(.22,'111d35'),(.23,'ff8664'),(.28,'f44625'),(.64,'dd2729'),(.94,'802443'),(1,'481837')])
    p.overlay(white,.27*glow(p.u-.3,.087))
    p.overlay(navy,.46*glow(p.u-.8,.15))
    k=p.y+18*np.sin((p.u-.21)*np.pi*1.54)
    p.overlay(ink,.67*clip(12-abs(k-61)))
    p.overlay(sun,clip(11-abs(k-60)))
    p.overlay('fff6b1',clip(3-abs(k-52)))
    p.wear(26)
def sail(p):
    # The clew is at bottom left on both pieces
    x,y,u,v=p.x,p.y,p.u,p.v
    red=p.id=='jib'
    stops=['941f34','df463c','ff9260','ff6847','b82735'] if red else ['b08f8e','ead5b7','fffcec','fff1c8','ceaaa0']
    d=1-(1-u)/np.maximum(.005,v)
    p.gradient(list(zip([-.06,.02,.26,.76,1.06],stops)),d)
    p.overlay('ffeeb7',.28*glow(v-.37,.25))
    p.overlay('7d3c64',.22*glow(v-1,.12))
    p.overlay(white,.32*glow(d-.41,.31))
    for j in range(1,7):
        yy=y-44*j+11*(1-u)
        p.overlay('743148' if red else '835e68',.41*glow(yy,1.2))
        p.overlay(white,.75*glow(yy-1.7,.95))
        p.overlay(navy,.22*glow(yy+2,.49)*((x%3)<1.7))
    if red:
        p.poly([0,270,158,205,158,239,0,298],white)
        p.poly([0,301,158,247,158,255,0,309],sun)
        p.poly([32,225,130,175,130,182,46,222],sun)
    else:
        p.dot(109,201,37,'f48733')
        p.dot(108,199,35,'ffbc22')
        p.dot(110,197,32,'ffcd3e')
        p.poly([45,209,123,206,60,216],white)
        p.poly([68,224,142,213,135,224],white)
        tern(p,66,171,81,57)
        p.poly([0,292,158,261,158,279,0,307],'1a5592')
        p.poly([0,290,158,256,158,265,0,294],sun)
    e=np.minimum(158-x,(x+y*(158/310)-158)*.89)
    e=np.minimum(e,310-y)
    p.overlay('7e2643' if red else '91624e',.7*clip(7-e))
    p.overlay('fd9d62' if red else 'f3deae',clip(5.8-e))
    p.overlay(white,.82*glow(e-4.7,.8))
    p.overlay(navy,.45*glow(e-2,.58)*(((x+y)%5)<2.5))
    for j in range(10):bolt(p,154,24+j*31,1.45)
    for v0 in [0,1]:
        for j in range(9):
            a=random.uniform(0,30)
            x1=156 if v0 else 4
            p.poly([x1,308,x1+(-1 if v0 else 1)*a,307-random.uniform(0,40),x1,304],navy,.13)
def yacht(p):
    x,y,u,v=p.x,p.y,p.u,p.v
    p.gradient([(0,'fff0bb'),(.034,'ca8140'),(.06,'702f20'),(.094,'ffc459'),(.12,'fffbe5'),(.36,'e9edf1'),(.44,'a0c8e5'),(.8,'3687bf'),(.93,'133771'),(1,'142546')])
    p.overlay(navy,.36*glow(u,.09))
    p.overlay(white,.72*glow(u-.77,.17)*glow(v-.33,.31))
    plating(p,10,1)
    t=y-6*np.sin(u*4.5)-8*(1-u)
    p.overlay(navy,clip(8-abs(t-31)))
    p.overlay('277fbb',clip(2-abs(t-35)))
    p.overlay(sun,clip(2-abs(t-20)))
    p.overlay(white,clip(1-abs(t-22)))
    p.overlay('ffeac2',clip(1.55-abs(y-54)))
    for xx in [35,71,107]:
        p.dot(xx,25,6.5,'bb7742')
        p.dot(xx,24,5.9,'ffcc63')
        p.dot(xx,24,4.6,ink)
        p.dot(xx,25,3,'3479a3')
        p.dot(xx-1,22,1.3,white)
    tern(p,207,18,79,37)
    for j in range(17):bolt(p,11+19*j,6,.8)
    p.wear(48,y0=44)
def teak(p):
    x,y,u,v=p.x,p.y,p.u,p.v
    p.gradient([(0,'783938'),(.15,'c17443'),(.55,'fea65a'),(.89,'ac563c'),(1,'63313a')])
    p.overlay('ffedac',.27*(.5+.45*np.sin(4*y+np.sin(x/20+y)*2)))
    for j in range(1,9):
        yy=j*p.h/9
        p.r(0,yy,p.w,1.35,'492439')
        p.r(0,yy+1.35,p.w,1,'ffe393')
        for k in range(3):
            xx=112*k+36*(j%3)
            p.r(xx,yy+1,1,6,navy,.82)
            bolt(p,xx+2.5,yy+4.5,.83)
    p.r(52,10,131,49,'ffcd85',1,12)
    p.r(53,10,129,47,'632537',1,11)
    p.r(56,12,123,43,'25233a',1,10)
    for j in range(5):p.r(61,19+6*j,112,5.3,'995044',.85,2)
    for j in [76,115,156]:
        p.r(j-2,11,15,47,ink,.6,1)
        p.r(j,10,13,48,'a85e3d',1,1)
        p.r(j,10,11,48,'eda463',1,1)
        p.r(j,10,2,48,'ffdc87')
    p.wear(45)
def mach(p):
    w,h=p.w,p.h
    x,y,u,v=p.x,p.y,p.u,p.v
    if p.id=='deck':
        p.gradient([(0,'152c52'),(.13,'536589'),(.22,'7989a4'),(.67,'53688d'),(.94,'2b436b'),(1,navy)])
        plating(p,11,3)
        for yy in [5,39]:
            p.r(0,yy,w,1.5,sun)
            for j in range(18):p.r(j*16,yy+2,9,.8,white)
        p.wear(43)
        return
    if p.id=='track':
        p.gradient([(0,'091432'),(.14,'385178'),(.19,'839cb2'),(.23,'303b59'),(.76,'182745'),(.96,'457397'),(1,ink)])
        for xx in [5,w-52]:
            hazard(p,xx,7,47,15)
            for a in [xx+11,xx+35]:
                p.dot(a,37,11,ink)
                p.dot(a,37,8,'526478')
                p.dot(a,37,5.5,'202c46')
                bolt(p,a,37,2)
        for j in range(5):
            xx=58+j*33
            p.r(xx,16,29,23,'536083',1,3)
            p.r(xx,15,29,22,ink,1,3)
            p.r(xx+2,18,25,18,'354468',1,2)
            bolt(p,xx+5,23)
            bolt(p,xx+24,31)
        p.wear(45)
        return
    p.gradient([(0,'ffeb8e'),(.06,'ffb51f'),(.14,'ef7627'),(.16,'883639'),(.19,'c55826'),(.36,'fd9829'),(.69,'ffb233'),(.79,'e87520'),(.82,'8f3923'),(.86,'ffb22b'),(.95,'e56425'),(1,'71313b')])
    p.overlay('ffec76',.48*glow(u-.37,.15))
    p.overlay('913339',.48*glow(u-.04,.115))
    if p.id=='yellow':
        p.gradient([(0,'ffcc50'),(.05,'ffec96'),(.13,'ffa622'),(.79,'ffbc36'),(.91,'f28228'),(.98,'ffe38b')])
        plating(p,9,1)
    if p.id=='leg':
        p.overlay(ink,.54*glow(u-.95,.085))
        p.r(0,0,43,h,'253658')
        p.r(0,2,6,h-4,ink)
        p.r(37,2,6,h-4,ink)
        for q in [0,1,2]:
            xx=6+q*10
            p.poly([xx,0,xx+8,0,xx-9,h,xx-17,h],sun)
        for xx in [49,210,260]:
            p.r(xx-1,0,6,h,'954126')
            p.r(xx,0,3,h,'ffcf62')
            for yy in [6,20,51,64]:bolt(p,xx+1.5,yy,1.5)
        for j in [0,1,2]:
            xx=62+18*j
            p.poly([xx,16,xx+11,16,xx+20,35,xx+11,54,xx,54,xx+10,35],white)
        plaque(p,183,22,20,28)
    if p.id=='boom':
        for j in range(9):
            xx=5+36*j
            p.poly([xx,11,xx+33,11,xx+25,38,xx+1,38],navy,.36)
            p.poly([xx+1,14,xx+31,14,xx+26,38,xx+1,38],'ff992b')
            bolt(p,xx+3,5,1.2)
            bolt(p,xx+3,51,1.2)
        p.r(136,9,54,35,'253352',1,4)
        tern(p,147,11,31,29)
        for xx in (118,193):
            for j in range(3):
                t=xx+j*5
                p.poly([t,12,t+3,12,t+7,42,t+4,42],white)
        for xx in [0,w-34]:hazard(p,xx,5,34,43)
    if p.id=='caution':
        hazard(p,0,7,w,h-14)
        p.r(0,6,w,3,white,.7)
        p.r(0,h-15,w,9,ink,.36)
        for xx in range(7,160,15):
            for yy in [5,h-5]:bolt(p,xx,yy,1.45)
    p.r(0,1,w,1.8,white,.77)
    p.wear(65,y0=h*.64)
    p.wear(35,scale=.86)
def extra(p):
    stops={
    'night':['1f3053','30415e','111d37','1a2642','0c1128'],
    'metal':['414763','a4b0c5','e6e9ea','798299','35425d'],
    'sandstone':['6e6880','a5a6ac','f4eadd','ded3c7','818599'],
    'roof':['c3b5a5','fff4d8','fffeed','fff5e5','c9cad4'],
    'wire':['09172c','253557','546886','24273c','0b0e26'],
    'bamboo':['5b2d2f','9c5028','ffcb7b','bb6a36','532233'],
    'signal':['f74231','ffad43','fff2b7','ff5a2a','d21d32'],
    'amber':['6e2932','b54a22','e77e2c','bf4e1e','983c30']}
    p.gradient(list(zip([0,.21,.44,.7,1],stops[p.id])))
    if p.id=='bamboo':
        p.overlay(white,.18*np.sin(p.y*2+np.cos(p.x*.05+p.y*.09)))
        for xx in [6,29,88,112]:
            p.r(xx,0,3,p.h,navy)
            p.r(xx+1,0,.7,p.h,sun)
    if p.id=='signal':p.overlay(white,.7*glow(p.u-.3,.16)*glow(p.v-.3,.36))
    if p.id=='wire':p.overlay(navy,.28*(np.sin(p.x+p.y*.4)+.8))
    if p.id in ('roof','sandstone','amber','night'):
        plating(p,3,2)
        p.wear(15)
def paint(bpy,path):
    random.seed(124)
    np.random.seed(432)
    pixels=np.zeros((1024,1024,3),'f')
    for id in tiles:
        p=Panel(id)
        if id.rstrip('TD') in colors:
            c=id.rstrip('TD')
            box(p,colors.index(c),id[len(c):])
        else:
            {'hull':hull,'transom':hull,'main':sail,'jib':sail,'teak':teak,'boat':yacht,'cab':house,'ivory':house,'tower':house,'stack':stack,'deck':mach,'leg':mach,'boom':mach,'track':mach,'yellow':mach,'caution':mach}.get(id,extra)(p)
        p.finish(pixels)
    im=bpy.data.images.new('Tern',1024,1024,alpha=False)
    px=np.ones((1024,1024,4),'f')
    px[:,:,:3]=clip(pixels[::-1]/255.)
    im.pixels.foreach_set(px.ravel())
    im.update()
    sce=bpy.context.scene
    sce.render.image_settings.file_format='JPEG'
    sce.render.image_settings.quality=98
    im.save_render(str(path),scene=sce)
    sce.render.image_settings.file_format='PNG'
    bpy.data.images.remove(im)
