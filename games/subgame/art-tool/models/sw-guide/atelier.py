"""Sculpt tools. XYZ in mm, Y into the page. Atlas coordinates from upper left."""
import numpy as np, math, os
from math import sin,cos,pi,sqrt,radians,atan2
def v(*a):return np.array(a,float)
X,Y,Z=np.eye(3)
O=v(0,0,0)
I=np.eye(3)
sides=dict(L=1,R=-1)
def unit(x):return x/max(1e-10,np.linalg.norm(x))
def mix(a,b,t):return a+(b-a)*t
def sat(x):return np.clip(x,0,1)
def smooth(x):
    t=sat(x)
    return t*t*(3-2*t)
def rot(u,a):
    x,y,z=unit(u)
    m=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    return I+sin(radians(a))*m+(1-cos(radians(a)))*m@m
def basis(d,up):
    t=unit(d);b=unit(np.cross(t,up))
    return np.column_stack((t,np.cross(b,t),b))
def pair(a,b,t):return {a:1-t,b:t}
def weights(w):
    if isinstance(w,str):return {w:1.}
    top=sorted(((k,f) for k,f in w.items() if f>1e-6),key=lambda t:-t[1])[:4]
    return {k:f/sum(x[1] for x in top) for k,f in top}
def lerpw(a,b,t):
    a,b=weights(a),weights(b)
    return weights({k:mix(a.get(k,0),b.get(k,0),t) for k in a.keys()|b.keys()})
class Mesh:
    def __init__(self,name):
        self.name=name
        self.p=[]; self.w=[]; self.f=[]; self.uv=[];self.tex=[];self.tags=[];self.tag=name
    def add(self,p,w,uv=(0,0)):
        self.p.append(np.array(p,float)); self.w.append(weights(w))
        return (len(self.p)-1,*uv)
    def face(self,*loop):
        if len(loop)==4:
            a,b,c,d=loop
            if np.linalg.norm(self.p[a[0]]-self.p[c[0]])>np.linalg.norm(self.p[b[0]]-self.p[d[0]]):
                loop=b,c,d,a
        for j in range(1,len(loop)-1):
            F=[loop[0],loop[j],loop[j+1]]
            if len(set(p[0] for p in F))<3:continue
            self.f.append([p[0] for p in F])
            self.uv.append([p[1:] for p in F])
            self.tex.append(1 if self.tag=='cut' else 0)
            self.tags.append(self.tag)
    def band(self,a,b,loop=False,skip=()):
        if loop:a=a+[a[0]]; b=b+[b[0]]
        i=j=0
        while i<len(a)-1 or j<len(b)-1:
            t=(i+1)*(len(b)-1)-(j+1)*(len(a)-1)
            l=i+(t<=0); r=j+(t>=0)
            if i not in skip:self.face(a[i],a[l],b[r],b[j])
            i,j=l,r
    def fan(self,a,ctr):
        for p,q in zip(a,a[1:]+a[:1]):self.face(p,q,ctr)
    def pos(self,a):return self.p[a[0]]
    def snapshot(self,label=''):
        print(self.name,label,len(self.f),len(self.p))
def uv(a,x,y):return a[0],x,y
def disc(row,cx,cy,r):
    return [uv(a,cx+r*cos(2*pi*j/len(row)),cy+r*sin(2*pi*j/len(row))) for j,a in enumerate(row)]
def remap(row,x,y,w,loop=True):
    if loop:row=row+[row[0]]
    return [uv(a,x+w*j/(len(row)-1),y) for j,a in enumerate(row)]
def xyz_img(path):
    try:import bpy
    except ImportError:
        from PIL import Image
        return np.array(Image.open(path).convert("RGB"),float)
    im=bpy.data.images.load(os.path.abspath(path))
    d=np.empty(im.size[1]*im.size[0]*4,np.float32);im.pixels.foreach_get(d)
    return d.reshape(im.size[1],im.size[0],4)[::-1,:,:3]*255.
def saveimg(path,d):
    try:import bpy
    except ImportError:
        from PIL import Image
        Image.fromarray(np.clip(d,0,255).astype('uint8')).save(path,quality=95,subsampling=0)
        return
    h,w,c=d.shape
    im=bpy.data.images.new(os.path.basename(path),width=w,height=h,alpha=c==4)
    if c==3:d=np.dstack([d,np.full((h,w),255)])
    else:im.alpha_mode='STRAIGHT'
    im.pixels.foreach_set(np.clip(d[::-1]/255,0,1).astype('f').ravel())
    im.filepath_raw=os.path.abspath(path);im.file_format='JPEG' if path.endswith('.jpg') else 'PNG'
    im.save(quality=95)
def sample(im,x,y):
    x=np.clip(x,0,im.shape[1]-1.001);y=np.clip(y,0,im.shape[0]-1.001)
    a=x.astype(int);b=y.astype(int)
    return mix(mix(im[b,a],im[b,a+1],(x-a)[...,None]),mix(im[b+1,a],im[b+1,a+1],(x-a)[...,None]),(y-b)[...,None])
def pixels(x,y,w,h):
    j,i=np.mgrid[y:y+h,x:x+w]
    return (i+.5-x)/w,(j+.5-y)/h
def blend(a,b,t):return mix(a,b,np.asarray(t)[...,None])
def gauss(x):return np.exp(-x*x)
def bake_faces(mesh,tag,fn,img):
    # back-project positions and UVs for the specified patch
    xy=[];pos=[]
    for f,uvs,m in zip(mesh.f,mesh.uv,mesh.tags):
        if m!=tag:continue
        a,b,c=np.array(uvs)-.5
        T=np.array([a-c,b-c]).T
        if abs(np.linalg.det(T))<1e-7:continue
        x,y=np.ceil(np.min([a,b,c],0)).astype(int)
        r,e=np.floor(np.max([a,b,c],0)).astype(int)
        j,i=np.mgrid[y:e+1,x:r+1].reshape(2,-1)
        ab=np.linalg.inv(T)@(np.stack([i,j])-c[:,None])
        w=np.array([*ab,1-ab.sum(0)])
        good=(w>=-1e-5).all(0)
        xy.append(np.array([i[good],j[good]]).T)
        pos.append(w[:,good].T@np.array([mesh.p[k] for k in f]))
    i,j=np.vstack(xy).T
    img[j,i]=fn(*np.vstack(pos).T,i,j)
def pad(img,n=6):
    mask=img[...,0]>=0
    for it in range(n):
        m=mask.copy()
        for a in [0,1]:
            for d in [1,-1]:
                b=~mask & np.roll(m,d,a)
                img[b]=np.roll(img,d,a)[b];mask[b]=True
    img[~mask]=[147,133,123]


def spline(keys,t,loop=False):
    """Interpolating cubic. t in key indices, with optional periodic continuation."""
    a=np.array(keys,float)
    i=math.floor(t); f=t-i
    if loop:p,q,r,s=a[np.arange(i-1,i+3)%len(a)]
    else:p,q,r,s=a[np.clip(np.arange(i-1,i+3),0,len(a)-1)]
    return q+.5*f*(r-p+f*((2*p-5*q+4*r-s)+f*(3*(q-r)+s-p)))
