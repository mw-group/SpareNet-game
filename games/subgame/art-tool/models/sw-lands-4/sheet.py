"""CPU unlit rasterizer for the finished binary assets. Run with python3 sheet.py."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import os, struct, io, json, hashlib
from math import sin,cos,radians,ceil,sqrt,tan
from functools import lru_cache
import numpy as np
from types import SimpleNamespace
os.chdir(Path(__file__).resolve().parent)
def V(*a):return np.array(a,dtype=float)
def unit(v):return v/np.linalg.norm(v)
def sha(b):return hashlib.sha256(b).hexdigest()
@lru_cache(None)
def read(name):
    source=Path('out' if name.startswith(('sw-bracing','sw-crest')) else 'refs')/(name+'.glb')
    b=source.read_bytes()
    magic,version,n,size=struct.unpack_from('<4sIII',b,0)
    assert (magic,version,n)==(b'glTF',2,len(b))
    g=json.loads(b[20:20+size])
    body=b[28+size:]
    def view(i):
        t=g['bufferViews'][i];start=t.get('byteOffset',0)
        return body[start:start+t['byteLength']]
    def load(i):
        a=g['accessors'][i]
        k={'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']]
        return np.frombuffer(view(a['bufferView']),{5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],count=k*a['count'],offset=a.get('byteOffset',0)).reshape(-1,k)
    prim=g['meshes'][0]['primitives'][0]
    xyz=load(prim['attributes']['POSITION'])[:,[0,2,1]]*V(1,-1,1)
    tris=load(prim['indices']).reshape(-1,3).astype('int32')
    uv=load(prim['attributes']['TEXCOORD_0'])*1024-.5
    jpeg=view(g['images'][0]['bufferView'])
    if source.parent==Path('out'):
        atlas='shaft' if 'bracing' in name else 'drop'
        assert jpeg==Path('refs/'+atlas+'.jpg').read_bytes()
        assert np.min(uv)>=0 and np.max(uv)<1024
    tex=np.asarray(Image.open(io.BytesIO(jpeg)).convert('RGB'))
    return SimpleNamespace(pts=xyz,tris=tris,uvs=uv,tex=tex,sha=sha(jpeg),g=g,name=name)
INK=(52,44,40)
PAPER=(233,226,212)
class Camera:
    def __init__(self,w,h,look,eye,scale,ss=2,persp=False,fog=0,bw=False):
        self.w,self.h,self.ss=w*ss,h*ss,ss
        self.e=eye;self.persp=persp; self.fog=fog;self.bw=bw
        self.z=np.full((self.h,self.w),np.inf,dtype='f')
        self.pic=np.empty((self.h,self.w,3),'uint8')
        self.pic[:]=(255,255,255) if bw else PAPER
        b=unit(look-eye);a=unit(np.cross(b,V(0,0,1)))
        self.basis=np.array([a,np.cross(b,a),b]).T
        self.scale=scale*ss
    def project(self,p):
        c=(p-self.e)@self.basis
        c[...,:2]*=self.scale
        if self.persp:c[...,:2]/=c[...,2:]
        c[...,:2]+=V(self.w*.5,self.h*.5)
        return c
    def show(self,m,offset=(0,0,0),sc=(1,1,1)):
        if isinstance(m,str):m=read(m)
        pts=self.project(m.pts*sc+offset)
        for t in m.tris:
            p=pts[t];(x0,y0,z0),(x1,y1,z1),(x2,y2,z2)=p
            a=x1-x0;b=y1-y0;c=x2-x0;d=y2-y0;det=a*d-b*c
            if det>=-1.e-7:continue
            xmin=max(0,int(min(x0,x1,x2)));xmax=min(self.w,int(max(x0,x1,x2))+1)
            ymin=max(0,int(min(y0,y1,y2)));ymax=min(self.h,int(max(y0,y1,y2))+1)
            if xmin>=xmax or ymin>=ymax:continue
            # Scan lines, with sample positions at pixel centres.
            y=np.arange(ymin,ymax)+.5
            xlo=np.full_like(y,self.w+1);xhi=np.full_like(y,-1)
            for i in range(3):
                xA,yA,zA=p[i];xB,yB,zB=p[(i+1)%3]
                if abs(yA-yB)<1e-9:continue
                use=(y>=min(yA,yB))&(y<max(yA,yB))
                x=xA+(y-yA)*(xB-xA)/(yB-yA)
                xlo=np.where(use,np.minimum(xlo,x),xlo)
                xhi=np.where(use,np.maximum(xhi,x),xhi)
            start=np.clip(np.ceil(xlo-.5).astype(int),0,self.w)
            stop=np.clip(np.ceil(xhi-.5).astype(int),0,self.w)
            run=np.maximum(0,stop-start);end=np.cumsum(run)
            if end[-1]==0:continue
            yy=np.repeat(np.arange(ymin,ymax),run)
            xx=np.arange(end[-1])+np.repeat(start+run-end,run)
            u=((xx+.5-x0)*d-(yy+.5-y0)*c)/det
            v=((yy+.5-y0)*a-(xx+.5-x0)*b)/det
            w=1-u-v
            if self.persp:
                w/=z0;u/=z1;v/=z2;z=1/(w+u+v)
                w*=z;u*=z;v*=z
            else:z=w*z0+u*z1+v*z2
            inside=z<self.z[yy,xx]
            if not inside.any():continue
            xx=xx[inside];yy=yy[inside];z=z[inside]
            self.z[yy,xx]=z
            if self.bw:self.pic[yy,xx]=0;continue
            A,B,C=m.uvs[t]
            st=w[inside,None]*A+u[inside,None]*B+v[inside,None]*C
            ix,iy=st.astype(int).T
            fx,fy=(st-np.floor(st)).T
            fx=fx[:,None];fy=fy[:,None];im=m.tex
            rgb=(im[iy,ix]*(1-fx)+im[iy,ix+1]*fx)*(1-fy)+(im[iy+1,ix]*(1-fx)+im[iy+1,ix+1]*fx)*fy
            if self.fog:
                f=np.exp(-self.fog*z[:,None])
                rgb=rgb*f+V(235,227,215)*(1-f)
            self.pic[yy,xx]=rgb+.5
    def finish(self):
        im=Image.fromarray(self.pic)
        return im.resize((self.w//self.ss,self.h//self.ss),Image.Resampling.LANCZOS)
def ortho(name,w,h,az,el,ss=2,fit=.92):
    m=read(name);az=radians(az);el=radians(el)
    d=V(sin(az)*cos(el),-cos(az)*cos(el),sin(el))
    cam=Camera(w,h,V(0,0,0),d*24,1,ss)
    p=m.pts@cam.basis
    cam.e+=cam.basis@((p.max(0)+p.min(0))*.5)
    cam.scale=ss*min(V(w,h)/np.ptp(p[:,:2],0))*fit
    cam.show(m)
    y=cam.pic[np.isfinite(cam.z)]
    print(name,round(np.degrees(az)),round(y.mean(),1))
    return cam.finish()
def paper(cam):
    # The horizon is level with the camera. Mist only affects the scene panels.
    if cam.bw:return
    bottom=cam.h; top=0
    horizon=cam.project(cam.e+V(0,2000,0))[1]
    t=np.arange(cam.h)/bottom
    air=np.maximum(0,1-t*bottom/horizon)
    ground=np.maximum(0,(t*bottom-horizon)/(bottom-horizon))
    colour=V(244,238,225)-air[:,None]**1.25*V(14,16,15)-np.sqrt(ground[:,None])*V(22,24,27)
    cam.pic[:]=colour[:,None,:]
def shadow(cam,pos,rx,ry,alpha):
    if cam.bw:return
    x,y,z=cam.project(pos)
    r=cam.scale*rx/z;t=cam.scale*ry/z
    a,b=max(0,int(x-r*2)),min(cam.w,int(x+r*2))
    c,d=max(0,int(y-t*2)),min(cam.h,int(y+t*2))
    if a>=b or c>=d:return
    gauss=np.exp(-((np.arange(c,d)[:,None]-y)/t)**2-((np.arange(a,b)[None,:]-x)/r)**2)
    cam.pic[c:d,a:b]=(cam.pic[c:d,a:b]*(1-gauss[:,:,None]*alpha))
def man(cam,x,y):
    # Metric section profiles for the scale figure. The near arm hangs slightly forward.
    pos=V(x,y,0)
    shadow(cam,pos,.52,.07,.16)
    shadow(cam,pos,.23,.033,.34)
    arr=Image.fromarray(cam.pic); dr=ImageDraw.Draw(arr)
    fill=(0,0,0) if cam.bw else (27,23,23)
    def loft(seq):
        prev=None
        for z,s,d,w,r in seq:
            points=[]
            for phi in np.arange(12)*np.pi/6:
                p=pos+cam.basis[:,0]*(s+w*cos(phi))+V(0,d+r*sin(phi),z)
                points.append(tuple(cam.project(p)[:2]))
            if prev is not None:
                for i in range(12):
                    dr.polygon([prev[i-1],prev[i],points[i],points[i-1]],fill)
            dr.polygon(points,fill)
            prev=points
    for j in [-1,1]:
        shift=-.009
        loft([(z,shift+j*abs(s),d*j,w,r) for z,s,d,w,r in [
            (0,.18,.078,.085,.127),(.04,.18,.077,.085,.142),(.077,.162,.055,.067,.118),
            (.126,.151,.03,.048,.064),(.205,.15,.022,.057,.072),(.32,.14,.012,.077,.085),
            (.396,.13,.007,.073,.076),(.458,.13,0,.065,.068),(.503,.13,.008,.069,.069),
            (.55,.119,0,.075,.084),(.712,.104,.0,.087,.101),(.82,.096,0,.095,.116),
            (.888,.091,0,.085,.111),(.951,.093,0,.07,.087)]])
    loft([(.791,0,0,.119,.089),(.866,0,0,.178,.125),(.96,0,0,.156,.116),
          (.98,0,0,.174,.12),(1.04,0,0,.152,.113),(1.16,0,0,.172,.125),
          (1.30,0,0,.202,.134),(1.403,0,0,.209,.135),(1.464,0,0,.18,.123),
          (1.501,0,0,.1,.092),(1.54,0,0,.067,.082),(1.605,0,0,.065,.076)])
    for j in [-1,1]:
        loft([(z,s*j,d*j,w,r) for z,s,d,w,r in [
            (.783,.281,.018,.028,.025),(.809,.287,.018,.041,.038),(.864,.287,.019,.044,.052),
            (.897,.288,.025,.034,.033),(.988,.292,.037,.041,.052),(1.098,.28,.029,.056,.064),
            (1.156,.267,.024,.05,.056),(1.256,.249,.014,.062,.068),(1.328,.231,.011,.065,.081),
            (1.393,.206,.003,.073,.089),(1.44,.18,0,.068,.068),(1.469,.159,0,.027,.05)]])
    loft([(1.555,.006,.02,.052,.067),(1.609,.006,.018,.083,.10),(1.637,0,.016,.097,.106),
          (1.699,-.005,.024,.10,.117),(1.733,-.007,.02,.10,.124),(1.782,-.018,.016,.074,.083),
          (1.8,-.014,.018,.034,.031)])
    cam.pic=np.array(arr)
def wall(far):
    if far:
        eye=V(1.28,-60,1.68);look=V(1.28,0,4.55)
        cam=Camera(1600,636,look,eye,3290,ss=3,persp=True,bw=True)
    else:
        eye=V(3.58,-12,1.58);look=V(1.5,0,4.04)
        cam=Camera(1600,774,look,eye,714,ss=2,persp=True,fog=.008)
    paper(cam)
    for x in range(-10,11,4):
        shadow(cam,V(x,-.18,0),3.8,.27,.093)
        shadow(cam,V(x,-.21,0),2.38,.066,.24)
    for i,x in enumerate(range(-10,11,4)):
        for z in [0,3]:cam.show('sw-heap',(x,0,z))
        cam.show('sw-heap-top',(x,0,6))
        cam.show(('sw-crest-a' if i%2==0 else 'sw-crest-b')+'-far'*far,(x,.49,7.047))
    man(cam,12.97 if far else 5.49,-.87 if far else -4.12)
    return cam.finish()
def pillar():
    eye=V(-7.14,-19.45,1.72)
    cam=Camera(1600,1248,V(-3.19,0,5.99),eye,1580,ss=2,persp=True,fog=.0047)
    paper(cam)
    for at in (V(-5.6,0,0),V(-7.1,0,0)):shadow(cam,at,4.1,.32,.079)
    model=read('sw-bracing')
    # Foot contacts follow the floor vertices of the reloaded plinths.
    for part in components(model):
        foot=np.array([p for p in part if abs(p[2])<.001])
        if len(foot):
            pos=foot.mean(0)
            shadow(cam,pos,.86,.122,.23);shadow(cam,pos,.55,.06,.38)
    shadow(cam,V(0,0,0),.76,.091,.12)
    shadow(cam,V(0,0,0),.27,.045,.18)
    cam.show(model)
    cam.show('sw-needle-tip',(0,0,.50),(2.2,2.2,1))
    for i in range(2):cam.show('sw-needle',(0,0,8.50+i*8),(2.2,2.2,1))
    man(cam,-.17,-6.0)
    return cam.finish()
def components(m):
    pts,ids=np.unique(m.pts,axis=0,return_inverse=True)
    groups={i:set() for i in range(len(pts))}
    for a,b,c in ids[m.tris]:
        for i,j in [(a,b),(b,c),(c,a)]:
            groups[i].add(j);groups[j].add(i)
    comp=[]
    while groups:
        part=set();todo={next(iter(groups))}
        while todo:
            i=todo.pop()
            part.add(i)
            todo.update(groups.pop(i)-part)
        comp.append(pts[list(part)])
    return comp
def compose():
    height=0;blocks=[]
    def title(name,tag,left=40):
        img=Image.new('RGB',(1600,66),PAPER)
        dr=ImageDraw.Draw(img)
        dr.line((36,0,1564,0),fill=(167,156,143))
        dr.text((left,21),name,font=ImageFont.load_default(size=24),fill=INK)
        dr.text((1560,24),tag,font=ImageFont.load_default(size=17),fill=(102,90,80),anchor='rt')
        return img
    for n,h in [('sw-crest-a',456),('sw-crest-b',514),('sw-bracing',787)]:
        for j in [0,1]:
            name=n+'-far'*j
            blocks.append(title(name,str(len(read(name).tris))+' tris'))
            pair=Image.new('RGB',(1600,h),PAPER)
            views=[(-1,5),(132,10)] if 'crest-a' in name else [(-1,5),(-153,10)]
            if 'bracing' in name:views=[(-13,4),(148,10)]
            for k,(az,el) in enumerate(views):
                pic=ortho(name,780,h-12,az,el,ss=2,fit=.928)
                pair.paste(pic,(k*800+10,0))
            blocks.append(pair)
    for label,tag,pic in [('Dropfields','12 m',wall(False)),('Dropfields','60 m   /   silhouette',wall(True)),('Pillar','1.8 m figure',pillar())]:
        blocks.extend([title(label,tag),pic])
    sheet=Image.new('RGB',(1600,sum(x.height for x in blocks)),PAPER)
    for im in blocks:
        sheet.paste(im,(0,height));height+=im.height
    sheet.save('out/sheet.png',compress_level=6)
if __name__=='__main__':compose()
