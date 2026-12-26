"""Offline unlit renderer for the serialized files. No source mesh is accessed."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from math import *
import io,struct,json,hashlib,os,sys
import numpy as np
from functools import lru_cache
os.chdir(Path(__file__).resolve().parent)
out=Path('out')
mips=[]
jpeg=Path('refs/drop.jpg').read_bytes()
hashval=hashlib.sha256(jpeg).hexdigest()
@lru_cache(None)
def read(name):
    b=(out/('sw-'+name+'.glb')).read_bytes()
    n=struct.unpack_from('<I',b,12)[0]
    d=json.loads(b[20:20+n])
    def data(i):
        v=d['bufferViews'][i]
        p=n+28+v['byteOffset']
        return b[p:p+v['byteLength']]
    j=data(d['images'][0]['bufferView'])
    assert hashlib.sha256(j).hexdigest()==hashval and j==jpeg
    if not mips:
        im=Image.open(io.BytesIO(j)).convert('RGB')
        for k in range(7):
            mips.append(np.asarray(im))
            im=im.resize((im.width//2,im.height//2),Image.Resampling.BOX)
    def get(i,k):
        a=d['accessors'][i]
        return np.frombuffer(data(a['bufferView']),'<f4' if a['componentType']==5126 else '<u2').reshape(-1,k)
    d0=d['meshes'][0]['primitives'][0]
    t=get(d0['indices'],3)
    p=get(d0['attributes']['POSITION'],3).astype(float)
    u=get(d0['attributes']['TEXCOORD_0'],2)
    return p[t][:,:,[0,2,1]]*[1,-1,1],u[t].astype(float)*1024
def sample(uv,k):
    a=mips[k]
    p=np.maximum(0,np.minimum(uv/(2**k)-.5,len(a)-1.001))
    x,y=p.astype(np.int32).T
    fx,fy=np.split(p-np.stack((x,y),axis=1),2,axis=1)
    return ((1-fx)*a[y,x]+fx*a[y,x+1])*(1-fy)+((1-fx)*a[y+1,x]+fx*a[y+1,x+1])*fy
def matrix(az,el):
    a,b=map(radians,(az,el))
    x=np.array((cos(a),sin(a),0));z=np.array((sin(a)*cos(b),-cos(a)*cos(b),sin(b)))
    return np.stack((x,np.cross(x,z),z),axis=1)

class Film:
    def __init__(self,w,h,ss=2,bg=(231,226,212)):
        self.w,self.h,self.ss=w,h,ss
        self.c=np.empty((h*ss,w*ss,3),dtype=np.uint8)
        self.c[:]=bg
        self.z=np.full(self.c.shape[:2],-1.e10,np.float32)
    def image(self):
        return Image.fromarray(self.c).resize((self.w,self.h),Image.Resampling.LANCZOS)
    def draw(self,pos,tex,tint=None,mist=0,persp=False):
        # screen x right, y down, larger z towards lens
        for i,p in enumerate(pos*self.ss):
            r=p[1]-p[0];s=p[2]-p[0]
            det=r[0]*s[1]-r[1]*s[0]
            if det>=-1.e-5:continue
            x,y=np.maximum(np.ceil(p[:,:2].min(0)-.5).astype(int),0)
            X,Y=np.minimum(np.floor(p[:,:2].max(0)+.5).astype(int),(self.w*self.ss,self.h*self.ss))
            if X<=x or Y<=y:continue
            a=np.arange(x,X)+(.5-p[0,0])
            b=np.arange(y,Y)[:,None]+(.5-p[0,1])
            A=(a*s[1]-b*s[0])/det
            B=(b*r[0]-a*r[1])/det
            if persp:
                den=(1.-A-B)/p[0,2]+A/p[1,2]+B/p[2,2]
                dep=1./den
                A*=dep/p[1,2];B*=dep/p[2,2]
            else:dep=p[0,2]+r[2]*A+s[2]*B
            z=self.z[y:Y,x:X]
            valid=(A>=-1.e-7)&(B>=-1.e-7)&(A+B<=1.0000001)&(dep>z)
            if not valid.any():continue
            z[valid]=dep[valid]
            if tint is None:
                t=tex[i]
                u=t[1]-t[0];v=t[2]-t[0]
                uv=t[0]+A[valid,None]*u+B[valid,None]*v
                k=int(max(0,min(5,log2(max(.1,sqrt(abs((u[0]*v[1]-u[1]*v[0])/det))))+.33)))
                col=sample(uv,k)
            else:col=np.array(tint)
            self.c[y:Y,x:X][valid]=col if mist==0 else col*(1-mist)+mist*np.array([230,225,212])
    def stamp(self,name,rect,az,el,scale=None):
        x,y,w,h=rect
        p,u=read(name)
        q=p@matrix(az,el)
        a=q.min((0,1));b=q.max((0,1))
        ratio=min(w/(b[0]-a[0]),h/(b[1]-a[1])) if scale==None else scale
        q=(q-(a+b)/2)*ratio+(x+w/2,y+h/2,0)
        self.draw(q,u)
        return ratio
def proof(names,stem='proof'):
    rows=[]
    for name in names:
        if not (out/('sw-'+name+'.glb')).exists():continue
        f=Film(1600,370,2)
        el=64 if name in ['deck','mat','line'] else 12 if name in ['table','mattress','plot','crate-open','knot'] else 2
        for j,(a,e) in enumerate([(0,el),(177,el),(42,max(el,25)),(-90,el)]):
            f.stamp(name,(j*345+8,9,326,348),a,e)
        for j in (0,1):
            f.stamp(name+'-far',(1390,9+j*177,195,168),[0,41][j],[el,max(el,24)][j])
        rows.append(f.image())
        pix=f.c[f.z>-1.e9]
        print(name,'overall',round(pix.mean(),1))
    if not rows:return
    img=Image.new('RGB',(1600,len(rows)*370))
    for i,row in enumerate(rows):img.paste(row,(0,i*370))
    img.save('tmp/'+stem+'.png')

if __name__=='__main__' and sys.argv[1:]:
    proof(sys.argv[1:])

# Only the scale figure and the ground are presentation geometry.
def rot(z):
    c,s=cos(radians(z)),sin(radians(z))
    return np.array([[c,s,0],[-s,c,0],[0,0,1.]])
def incline(t):
    c,s=cos(radians(t)),sin(radians(t))
    return np.array([[1.,0,0],[0,c,s],[0,-s,c]])

def walker(walking=False):
    groups={}
    def tube(rows,col,n=12,rag=0):
        triangles=groups.setdefault(col,[])
        for k,(x,y,z,w,d) in enumerate(rows):
            ring=[]
            for j in range(n):
                t=2*pi*j/n
                r=1+rag*sin(j*14.11)
                ring.append((x+r*w*cos(t),y+r*d*sin(t),z+rag*.03*cos(32*j)))
            if k:
                for j in range(n):
                    triangles.extend([[old[j-1],old[j],ring[j]],[old[j-1],ring[j],ring[j-1]]])
            if k in [0,len(rows)-1]:
                for j in range(n):
                    cap=[ring[j-1],ring[j],(x,y,z)]
                    triangles.append(cap if k else cap[::-1])
            old=ring
    # Facing local +Y. Raked back and bent knee on the climb.
    lean=.125 if walking else .009
    rise=.054 if walking else 0
    fabric=(34,31,29);fold=(29,27,25);coal=(25,23,22);skin=(43,39,34)
    for s in (-1,1):
        X=s*(.117 if walking else .141)
        Y=s*.216 if walking else -.046*s
        Z=rise+(.4663*Y if walking else 0)
        tube([(X,Y+.046,Z,.056,.142),(X,Y+.052,Z+.056,.063,.156),(X,Y+.04,Z+.091,.062,.117),(X,Y,Z+.136,.056,.063)],coal)
        knee=.124 if walking else .006
        tube([(X,Y,Z+.084,.058,.064),(X,Y,Z+.169,.069,.072),(X,Y-.014,Z+.204,.062,.069),
              (X*.984,Y*.97,Z+.277,.077,.087),(X*.94,Y*.84+.021,Z+.374,.073,.076),
              (X*.933,Y*.61+knee,Z*.62+.46,.081,.083),(X*.941,Y*.53+knee,Z*.52+.495,.074,.089),
              (X*.917,Y*.49+knee,.54+Z*.51,.088,.094),(s*.102,.061 if walking else 0,.726+rise,.101,.106),
              (s*.095,0,.925+rise,.10,.123),(s*.08,0,.994+rise,.087,.122)],fold if s==1 else coal,11,.046)
    def torso(rows,c,grain=.018):
        tube([(0,y+lean*(h-.9),h+rise,w,d) for h,w,d,y in rows],c,14,grain)
    torso([(.842,.168,.133,0),(.906,.203,.146,0),(1.04,.176,.135,0),(1.105,.148,.125,0),
           (1.184,.174,.128,0),(1.324,.199,.14,0),(1.418,.221,.135,0),(1.467,.197,.12,0),(1.519,.106,.091,0)],fabric)
    torso([(1.346,.205,.146,-.011),(1.445,.226,.141,-.006),(1.498,.171,.114,-.006),(1.536,.106,.092,.002)],(41,37,34))
    torso([(1.509,.072,.072,0),(1.646,.068,.08,.008)],fold)
    for s in (-1,1):
        delta=s*.221 if walking else .028*s
        shoulder=lean*.57
        tube([(s*.286,delta+.028,.838+rise,.043,.046),
              (s*.285,delta+.01,.916+rise,.044,.056),(s*.278,delta*.87,.962+rise,.035,.048),
              (s*.27,delta*.73,1.041+rise,.051,.057),(s*.265,delta*.51,1.118+rise,.065,.069),
              (s*.249,delta*.35-.036,1.18+rise,.054,.069),(s*.244,shoulder*.21,1.253+rise,.066,.076),
              (s*.223,shoulder,1.391+rise,.072,.09),(s*.192,shoulder,1.444+rise,.076,.084),
              (s*.174,shoulder,1.466+rise,.035,.055)],fold if s<0 else fabric,10,.035)
        tube([(s*.29,delta+.066,.757+rise,.018,.026),(s*.292,delta+.047,.797+rise,.035,.055),
              (s*.288,delta+.023,.849+rise,.032,.06),(s*.283,delta+.023,.883+rise,.03,.04)],coal,9)
    torso([(1.566,.036,.042,.057),(1.601,.083,.082,.038),(1.668,.093,.097,.019),(1.693,.087,.103,.008),
           (1.735,.082,.097,.009)],skin)
    torso([(1.649,.085,.083,-.024),(1.694,.104,.117,-.013),(1.745,.101,.114,-.007),
           (1.784,.071,.081,-.01),(1.8,.017,.036,-.01)],coal,.076)
    for i in range(12):
        t=i*pi/6
        x=.088*cos(t);y=.098*sin(t)+.78*lean
        tube([(x,y,1.693+rise,.016,.028),(x*1.06,y,1.735+rise,.024,.02),
               (x*1.21,y-.028,1.759+rise+.026*sin(13*i),.003,.003)],coal,5)
    return [(np.asarray(tris)-[0,0,rise],c) for c,tris in groups.items()]

def backdrop(w,h,horizon):
    # Atmospheric plane. Only the texture's own paper weave and dry marks.
    im=Image.fromarray(mips[0])
    sky=im.crop((16,477,208,646)).resize((w,h),Image.Resampling.BILINEAR)
    c=np.array(sky).astype(float)
    t=np.arange(h)[:,None,None]-horizon
    b=np.exp(-np.abs(t)/(h*.29))
    g=np.clip(t/(h-horizon),0,1)
    paper=np.array([235,231,219])
    a=paper+(c-c.mean((0,1)))*.083+(b-.6)*6.-g*5
    for k in (1,2):
        ink=im.crop((240,691,374,819)).resize((w*2,h*k//3),Image.Resampling.BICUBIC)
        ink=ink.transform((w,h),Image.Transform.AFFINE,(1,.04,0,.06,-.47,(h*k//3)-6),Image.Resampling.BILINEAR,fillcolor=(140,135,128))
        a+=(np.array(ink)-np.array(ink).mean((0,1)))*g*(.11*k)
    return Image.fromarray(a.clip(0,255).astype('uint8'))

def ground_shadow(bg,p,proj,shadow=.19,blur=4,contact=False,slope=0,az=0,origin=(0,0,0)):
    # Project surfaces along a soft overcast sun onto the ground.
    v=(p-origin)@rot(-az)
    height=v[:,:,2]-v[:,:,1]*slope
    if contact:
        mask=height.min(1)<.09
        v=v[mask];height=height[mask]
        if not len(height):return
        v[:,:,0]+=.08*height
        v[:,:,1]+=.012*height
    else:
        v[:,:,0]+=.34*height
        v[:,:,1]+=.135*height
    v[:,:,2]=v[:,:,1]*slope
    xy=proj(v@rot(az)+origin)[:,:,:2]
    alpha=Image.new('L',bg.size)
    pen=ImageDraw.Draw(alpha)
    for tri in xy:pen.polygon([tuple(pt) for pt in tri],int(shadow*255))
    alpha=alpha.filter(ImageFilter.GaussianBlur(blur))
    bg.paste((62,54,47),(0,0,*bg.size),alpha)
def norm_scene(scene,ss=2):
    w=1600;h=848 if scene==1 else 918
    bg=backdrop(w,h,429 if scene==1 else 574)
    items=[]
    if scene==1:
        def proj(p):
            return p@matrix(-8,17.6)*65+(361,716,0)
        q,u=read('gable')
        ground_shadow(bg,q,proj,.1,10)
        ground_shadow(bg,q,proj,.24,3,True)
        items.append((q,u,None,.025))
        yaw=-60
        origin=np.array([11.55,5.6,.18126])
        goal=np.array([1117,565])
        abc=proj((q@incline(-65)@rot(yaw)+origin))[:,:,:2]
        offset=goal-(abc.min((0,1))+abc.max((0,1)))*.5
        origin[:2]+=np.linalg.solve((matrix(-8,17.6)[:2,:2]*65).T,offset)
        def ramp(p):return p@incline(-65)@rot(yaw)+origin
        q=ramp(q)
        # Low slope on the plain, rising under the prone gable.
        base=np.array([[-4.2,.2,0],[4.2,.2,0],[4.2,.2,7.4],[.25,.2,9.4],[-4.2,.2,7.4]])
        top=ramp(base)
        skirt=top.copy();skirt[:,2]=0
        skirt[2:4,:2]+=np.array([1.,1.28])
        skirt[4,:2]+=[-.6,1.25]
        bank=[]
        for k in range(1,5):
            g=np.array([[top[k],skirt[k],skirt[(k+1)%5]],[top[k],skirt[(k+1)%5],top[(k+1)%5]]])
            bank.extend(g)
        bank=np.array(bank)
        ground_shadow(bg,bank,proj,.085,13)
        items.extend([(bank,np.tile([[14,471],[210,602],[65,651]],(len(bank),1,1)),None,.15),(q,u,None,.008)])
        for p,t in walker(True):
            o=ramp(np.array([1.31,-.2,4.03]))
            p[:,:,2]+=p[:,:,1]*tan(radians(25))*np.clip((.148-p[:,:,2])/.148,0,1)*.18
            f=p@rot(yaw)+o
            ground_shadow(bg,f,proj,.21,2,False,tan(radians(25)),yaw,o)
            shade=p.copy()
            alt=shade[:,:,2]-shade[:,:,1]*tan(radians(25))
            shade[:,:,0]+=alt*.64;shade[:,:,1]+=alt*.12
            shade[:,:,2]=shade[:,:,1]*tan(radians(25))+.003
            items.append((shade@rot(yaw)+o,None,(149,143,132),.18))
            items.append((f,None,t,0))
    else:
        def proj(p):
            v=(p-[0,0,3.63])@matrix(0,-5.74)
            v[:,:,:2]*=-1000/v[:,:,2,None]
            return v+[800,459,0]
        def add(name,origin,a,mist,cast=True):
            p,u=read(name);p=p@rot(a)+origin
            if cast:
                ground_shadow(bg,p,proj,.153,8)
                ground_shadow(bg,p,proj,.28,3,True)
            items.append((p,u,None,mist))
        add('knot',(-6.46,41.3,0),15,.121)
        for k in range(2):add('rope',(-6.46,41.3,5+10*k),15,.121+.028*k,False)
        add('mattress',(-9.37,18.21,0),-14,.059)
        add('mattress',(-9.40,18.27,.892),-12,.059,False)
        add('table',(6.34,14.66,0),-56,.012)
        for p,t in walker():
            f=p@rot(19)+(1.02,11.92,0)
            ground_shadow(bg,f,proj,.22,4)
            ground_shadow(bg,f,proj,.32,2,True)
            items.append((f,None,t,0))
    f=Film(w,h,ss)
    f.c[:]=np.asarray(bg.resize((w*ss,h*ss),Image.Resampling.BICUBIC))
    for p,u,t,haze in items:f.draw(proj(p),u,t,haze,scene==2)
    return f.image()
def scenes():
    read('gable')
    for i in (1,2):
        im=norm_scene(i)
        im.save('tmp/scene%d.png'%i)

# Facing pairs. Both representations are presented using the same angles and scale.
views={
 'gable': [(10,6),(197,8)],
 'mirror': [(23,8),(206,10)],
 'mattress':[(-28,17),(143,20)],
 'table':[(58,19),(214,34)],
 'crate-open':[(-68,29),(124,18)],
 'plot':[(-27,27),(221,34)],
 'marks':[(12,6),(211,11)],
 'mat':[(26,49),(161,32)],
 'deck':[(-21,65),(211,41)],
 'rope':[(18,3),(202,8)],
 'knot':[(9,14),(152,19)],
 'line':[(32,31),(209,46)]}
def pair(name,w,h,far=False):
    poses=views[name]
    n=name+('-far' if far else '')
    factor=2 if not far else 3
    base=(229,223,209) if not far else (217,211,198)
    bg=Image.new('RGB',(w,h),base)
    pen=ImageDraw.Draw(bg)
    txt='sw-'+n
    font=ImageFont.load_default(size=19 if not far else 17)
    width=pen.textlength(txt,font)
    y=h-25
    pen.text((w//2,y-1),txt,fill=(71,65,57),font=font,anchor='mm')
    for i,j in [(20,(w-width)/2-15),((w+width)/2+15,w-20)]:
        pen.line((i,y,j,y),(170,162,148))
    p,u=read(n)
    refs=read(name)[0]
    film=Film(w,h,factor)
    calls=[]
    for i,(az,el) in enumerate(poses):
        mat=matrix(az,el)
        q=refs@mat
        a=q.min((0,1));b=q.max((0,1))
        zoom=min((w*.5-40)/(b[0]-a[0]),(h-75)/(b[1]-a[1]))
        if name=='mirror':dx=(.32 if i==0 else .68)*w
        elif name=='rope':dx=(.29 if i==0 else .71)*w
        else:dx=(.25+i*.5)*w
        def project(p):return (p@mat-(a+b)*.5)*zoom+(dx,h*.5-15,0)
        if name not in ('deck','rope','knot','line','mat','gable'):
            ground_shadow(bg,p,project,.105,4,True)
        if name in ('mat','line','knot','gable'):ground_shadow(bg,p,project,.12,3,True)
        calls.append((project(p),u))
    film.c[:]=np.array(bg.resize((factor*w,factor*h)))
    for pts,u in calls:film.draw(pts,u)
    return film.image()

def deliver():
    read('gable')
    scenes()
    rows=[Image.open('tmp/scene1.png'),Image.open('tmp/scene2.png')]
    rows.append(Image.new('RGB',(1600,6),(229,223,209)))
    for h,parts in [(552,[('gable',959),('mirror',641)]),(344,[('table',800),('mattress',800)]),
                     (392,[('crate-open',800),('plot',800)]),(449,[('rope',594),('knot',1006)]),
                     (411,[('marks',704),('deck',896)]),(279,[('mat',650),('line',950)])]:
        img=Image.new('RGB',(1600,h));x=0
        for n,w in parts:img.paste(pair(n,w,h),(x,0));x+=w
        rows.append(img)
    far_start=len(rows)
    for names,h in [(['gable','marks','mirror'],340),(['table','mattress','crate-open'],243),
                    (['rope','knot','plot'],304),(['mat','deck','line'],253)]:
        img=Image.new('RGB',(1600,h))
        for i,n in enumerate(names):img.paste(pair(n,[533,534,533][i],h,True),([0,533,1067][i],0))
        rows.append(img)
    sheet=Image.new('RGB',(1600,sum(im.height for im in rows)+6))
    y=0
    for i,im in enumerate(rows):
        if i in (1,2,far_start):
            sheet.paste((95,89,81),(0,y,1600,y+2));y+=2
        sheet.paste(im,(0,y));y+=im.height
    sheet.save('out/sheet.png')
    print('Serialized model sheet',sheet.size)
if __name__=='__main__' and len(sys.argv)==1:deliver()
