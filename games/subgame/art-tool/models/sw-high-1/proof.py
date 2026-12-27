"""Unlit software proof reader. Samples triangles and JPEG bytes in the GLBs, with
perspective-correct interpolation, mipmapping and subpixel filtering."""
import numpy as np,struct,json,io,sys,math,os
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
from functools import lru_cache
from math import cos,sin,pi
names=['winch','basket','high-door','high-leaf','ring','broom','rimrail','rimgap']
models={};maps={};jpg=None
def mip(k,im):
    maps[k]=[]
    while min(im.size)>=2:
        maps[k].append(np.asarray(im).astype('f'))
        im=im.resize((im.width//2,im.height//2),Image.Resampling.BOX)
def load(n):
    global jpg
    buf=Path('out/sw-'+n+'.glb').read_bytes()
    u=lambda i:struct.unpack_from('<I',buf,i)[0]
    assert u(8)==len(buf)
    meta=json.loads(buf[20:20+u(12)])
    def view(i):
        a=meta['bufferViews'][i]
        start=a.get('byteOffset',0)+28+u(12)
        return buf[start:start+a['byteLength']]
    pic=view(meta['images'][0]['bufferView'])
    if jpg is None:
        jpg=pic
        im=Image.open(io.BytesIO(pic))
        assert im.size==(1024,1024) and im.format=='JPEG'
        mip('set',im.convert('RGB'))
    assert jpg==pic
    def get(i):
        ac=meta['accessors'][i]
        return np.frombuffer(view(ac['bufferView']),np.uint16 if ac['componentType']==5123 else np.float32).reshape((ac['count'],-1))
    prim=meta['meshes'][0]['primitives'][0]
    pos,nor,uv=[get(prim['attributes'][k]) for k in ('POSITION','NORMAL','TEXCOORD_0')]
    assert abs(np.linalg.norm(nor,axis=1)-1).max()<.001
    idx=get(prim['indices']).reshape(-1,3)
    models[n]=(pos[:,[0,2,1]]*[1,-1,1],uv,idx,'set')
def read():
    for n in names:
        if Path('out/sw-'+n+'.glb').exists():
            load(n);load(n+'-far')
def unit(a):return a/np.linalg.norm(a)
class Render:
    def __init__(self,w,h,ss=2,bg=(235,230,222)):
        self.w=w*ss;self.h=h*ss;self.ss=ss
        self.col=np.full((self.h,self.w,3),bg,np.uint8)
        self.z=np.full((self.h,self.w),np.inf,'f')
        self.org=np.zeros(3)
        self.eye=None
    def camera(self,cam,aim,fov=57):
        self.eye=np.array(cam)
        self.org=self.eye
        self.basis(aim-self.org)
        self.scale=.5*self.w/math.tan(fov*pi/360)
        self.center=np.array([self.w*.5,self.h*.5])
    def basis(self,d):
        z=unit(np.array(d));x=unit(np.cross(z,[0,0,1]))
        self.R=np.stack([x,np.cross(z,x),z]).T
    def auto(self,n,az,el,pad=.90):
        a=az*pi/180;b=el*pi/180
        self.basis([-sin(a)*cos(b),cos(a)*cos(b),-sin(b)])
        pos=models[n][0]@self.R
        self.scale=pad*min(np.array([self.w,self.h])/np.ptp(pos[:,:2],axis=0))
        self.center=np.array([self.w*.5,self.h*.5])-self.scale*(pos[:,:2].min(0)+pos[:,:2].max(0))*.5
    def draw(self,n,t=(0,0,0),rot=0,scale=1):
        pos,uv,tri,key=models[n] if isinstance(n,str) else n
        pos=np.array(pos)*scale
        if rot:
            c=cos(rot);s=sin(rot)
            pos=pos@np.array([[c,s,0],[-s,c,0],[0,0,1]])
        cam=(pos+t-self.org)@self.R
        xy=cam[:,:2]*self.scale
        if self.eye is not None:xy=xy/np.maximum(cam[:,2:],.01)
        xy+=self.center
        for ids in tri:
            if self.eye is not None and cam[ids,2].min()<.015:continue
            p=xy[ids]
            x0,y0=np.maximum(p.min(0),0).astype(int)
            x1,y1=np.minimum(p.max(0)+1,[self.w,self.h]).astype(int)
            if x1<=x0 or y1<=y0:continue
            (x,y),(a,b),(c,d)=p
            a-=x;b-=y;c-=x;d-=y
            area=a*d-b*c
            if abs(area)<1e-7:continue
            i,j=np.ogrid[y0:y1,x0:x1]
            rx=(j+.5-x).astype('f');ry=(i+.5-y).astype('f')
            r=(d*rx-c*ry)/area;s=(-b*rx+a*ry)/area
            mask=(r>=-1.e-6)&(s>=-1.e-6)&(r+s<=1.000001)
            ii,jj=np.nonzero(mask)
            if not len(ii):continue
            r=r[ii,jj];s=s[ii,jj];ii+=y0;jj+=x0
            q=1-r-s
            a1,b1,c1=cam[ids,2]
            if self.eye is not None:
                q/=a1;r/=b1;s/=c1
                z=1/(q+r+s);q*=z;r*=z;s*=z
            else:z=q*a1+r*b1+s*c1
            passed=z<self.z[ii,jj]
            if not passed.any():continue
            ii,jj=ii[passed],jj[passed]
            self.z[ii,jj]=z[passed]
            if isinstance(key,tuple):
                self.col[ii,jj]=key
                continue
            q=q[passed];r=r[passed];s=s[passed]
            (ua,va),(ub,vb),(uc,vc)=uv[ids]
            u=(q*ua+r*ub+s*uc);v=(q*va+r*vb+s*vc)
            level=maps[key]
            ratio=abs(((ub-ua)*(vc-va)-(uc-ua)*(vb-va))/area)
            lod=max(0,min(len(level)-1,int(math.log2(max(1,level[0].shape[0]*math.sqrt(ratio)))+.36)))
            tex=level[lod];h,w,_=tex.shape
            u=u*w-.5;v=v*h-.5
            ax=np.floor(u).astype(int);ay=np.floor(v).astype(int)
            fx=(u-ax)[:,None];fy=(v-ay)[:,None]
            bx=(ax+1)%w;by=(ay+1)%h;ax%=w;ay%=h
            self.col[ii,jj]=((1-fx)*tex[ay,ax]+fx*tex[ay,bx])*(1-fy)+((1-fx)*tex[by,ax]+fx*tex[by,bx])*fy
    def image(self):
        im=Image.fromarray(self.col)
        if self.ss>1:im=im.resize((self.w//self.ss,self.h//self.ss),Image.Resampling.LANCZOS)
        return im
def single(n,az=24,el=16,w=380,h=310,ss=2,bg=(235,230,222),pad=.89):
    r=Render(w,h,ss,bg)
    r.auto(n,az,el,pad)
    r.draw(n)
    return r.image()
def reference(w=1600,h=250):
    doc=Image.new('RGB',(w,h),(235,230,222))
    for i,n in enumerate(('highpan','ink-a','style-ink','highpan-2')):
        ref=Image.open('refs/'+n+'.jpg')
        if i==2:ref=ref.crop((0,0,ref.width,750))
        ref.thumbnail((w//4,h))
        doc.paste(ref,(i*w//4,0))
    return doc
def proofs(items):
    w,h=1575,230
    doc=Image.new('RGB',(w,h*len(items)+240),(235,230,222))
    doc.paste(reference(w,238),(0,0))
    for k,n in enumerate(items):
        for j,(az,el) in enumerate(((0,0),(-90,0),(90,0),(180,0),(33,18),(210,28),(33,18))):
            doc.paste(single(n+('-far' if j==6 else ''),az,el,225,h), (j*225,240+k*h))
    doc.save('tmp/compare.png')
if __name__=='__main__':
    read()
    proofs(sys.argv[1:] or [n for n in names if n in models])
