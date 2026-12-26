"""Unlit, two-times supersampled, perspective-correct GLB proof renderer.
Draws the actual triangle lists and embedded sRGB texture with backface culling.
"""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from math import radians,sin,cos,tan
import struct,hashlib,io,json
from functools import lru_cache
from roofs import limits
out=Path('out')
paper=(228,222,212)
ink=(52,48,44)
digest=hashlib.sha256(Path('refs/gate.jpg').read_bytes()).hexdigest()
atlas={}
def decoded(image):
    return np.asarray(image.convert('RGB'),np.uint8)
@lru_cache(None)
def read(key):
    raw=(out/('sw-roof-'+key+'.glb')).read_bytes()
    magic,ver,total,jl,jid=struct.unpack_from('<4s4I',raw)
    assert magic==b'glTF' and total==len(raw) and ver==2 and jid==0x4e4f534a
    gl=json.loads(raw[20:20+jl])
    assert gl['nodes']==[dict(name="hard",mesh=0)] and gl['materials'][0]['name']=='set'
    assert len(gl['meshes'])==len(gl['materials'])==len(gl['images'])==len(gl['textures'])==1
    assert gl['meshes'][0]['name']=='hard'
    def data(i):
        v=gl['bufferViews'][i]; start=28+jl+v.get('byteOffset',0)
        return raw[start:start+v['byteLength']]
    def arr(i):
        ac=gl['accessors'][i]
        return np.frombuffer(data(ac['bufferView']),dtype='<f4' if ac['componentType']==5126 else '<u2').reshape(ac['count'],-1)
    jpg=data(gl['images'][0]['bufferView'])
    assert hashlib.sha256(jpg).hexdigest()==digest and jpg==Path('refs/gate.jpg').read_bytes()
    if 'set' not in atlas:atlas['set']=decoded(Image.open(io.BytesIO(jpg)))
    p=gl['meshes'][0]['primitives'][0]; t=p['attributes']
    assert set(t)=={'POSITION','TEXCOORD_0','NORMAL'}
    ix=arr(p['indices']).reshape(-1,3)
    x=arr(t['POSITION'])[ix].astype(float)
    uv=arr(t['TEXCOORD_0'])[ix].astype(float)*1024
    n=arr(t['NORMAL'])[ix]
    assert np.allclose(np.linalg.norm(n,axis=2),1,atol=1e-4)
    assert np.all(np.sum(np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0])*n[:,0],axis=-1)>0)
    assert len(x)<=limits[key.removesuffix('-far')][key.endswith('-far')]
    return x[:,:,[0,2,1]]*[1,-1,1],uv

def parts(key,pos=(0,0,0),rot=None,edit=None):
    p,u=read(key)
    if edit:p=edit(p.copy())
    if rot is not None:
        p=p@np.asarray(rot).T
        if np.linalg.det(rot)<0:p=p[:,::-1];u=u[:,::-1]
    return [(a,b,'set') for a,b in zip(p+pos,u)]

def norm(a):return a/np.linalg.norm(a)
def basis(eye,aim,up):
    z=norm(np.subtract(eye,aim));x=norm(np.cross(up,z));y=np.cross(z,x)
    return np.array([x,-y,z])
def localview(az,el):
    a,b=radians(az),radians(el)
    return [sin(a)*cos(b),-cos(a)*cos(b),sin(b)]
def sample(tex,u,v):
    h,w=tex.shape[:2]
    u=u-.5;v=v-.5
    x=np.floor(u).astype(int);y=np.floor(v).astype(int)
    a=(u-x).reshape(-1,1);b=(v-y).reshape(-1,1)
    l=x%w; r=(x+1)%w; t=y%h; g=(y+1)%h
    return (tex[t,l]*(1-a)+tex[t,r]*a)*(1-b)+(tex[g,l]*(1-a)+tex[g,r]*a)*b
def clip(tri,uv,near=.04):
    if np.max(tri[:,2])< -near:yield tri,uv;return
    path=[]
    for i,a in enumerate(tri):
        b=tri[i-1]
        if (a[2]<=-near)!=(b[2]<=-near):
            f=(-near-a[2])/(b[2]-a[2])
            path.append((a+(b-a)*f,uv[i]+(uv[i-1]-uv[i])*f))
        if a[2]<=-near:path.append((a,uv[i]))
    for i in range(1,len(path)-1):
        yield map(np.array,zip(path[0],path[i],path[i+1]))
def render(scene,size,eye,aim=(0,0,0),up=(0,0,1),fov=None,ss=2,bg=paper,fit=.93,mask=False,allfaces=False):
    w,h=[v*ss for v in size]
    frame=np.empty((h,w,3),np.uint8); frame[:]=bg
    dep=np.full((h,w),-np.inf)
    basis3=basis(eye,aim,up)
    pts=(np.array([t[0] for t in scene])-eye)@basis3.T
    offset=np.array([w*.5,h*.5])
    if fov:
        scale=w/(2*tan(radians(fov*.5)))
    else:
        lo=pts[:,:,:2].min((0,1));hi=pts[:,:,:2].max((0,1))
        scale=min([w,h]/np.maximum(hi-lo,.00001))*fit
        offset-=scale*(lo+hi)/2
    for tri,(_,uv,key) in zip(pts,scene):
        for a,tc in (clip(tri,uv) if fov else [(tri,uv)]):
            z=-1/a[:,2] if fov else np.ones(3)
            p=a[:,:2]*scale*z[:,None]+offset-.5
            l,r=max(0,int(np.ceil(p[:,0].min()))),min(w-1,int(np.floor(p[:,0].max())))
            t,b=max(0,int(np.ceil(p[:,1].min()))),min(h-1,int(np.floor(p[:,1].max())))
            if l>r or t>b:continue
            (dx,dy),(ex,ey)=p[1:]-p[0]
            det=dx*ey-dy*ex
            if abs(det)<1e-9 or (not allfaces and det>=0):continue
            X=np.arange(l,r+1)-p[0,0]
            for t1 in range(t,b+1,160):
                b1=min(b+1,t1+160)
                Y=np.arange(t1,b1)[:,None]-p[0,1]
                s=(X*ey-Y*ex)/det
                q=(Y*dx-X*dy)/det
                g=1-s-q
                d=z if fov else a[:,2]
                depth=d[0]*g+d[1]*s+d[2]*q
                depview=dep[t1:b1,l:r+1]
                ok=(g>=-1e-7)&(s>=-1e-7)&(q>=-1e-7)&(depth>depview)
                if not np.any(ok):continue
                depview[ok]=depth[ok]
                target=frame[t1:b1,l:r+1]
                if isinstance(key,tuple):target[ok]=key;continue
                k=np.stack((g[ok],s[ok],q[ok]),axis=1)@(tc*z[:,None])
                if fov:k/=depth[ok,None]
                target[ok]=sample(atlas[key],*k.T).clip(0,255)+.5
    if mask:return frame,np.isfinite(dep)
    im=Image.fromarray(frame)
    return im.resize(size,Image.Resampling.LANCZOS) if ss>1 else im

def font(px):return ImageFont.load_default(size=px)
def compare(im,name):
    # Reference images are displayed as-is alongside studio proof renders.
    im=im.copy(); im.thumbnail((1300,1470))
    refs=Image.new('RGB',(im.width+414,max(1460,im.height)),paper)
    refs.paste(im)
    y=0
    for file,sz in [('ink-a',410),('masonry',280),('gate',338),('sheet',344)]:
        a=Image.open('refs/'+file+'.jpg')
        a.thumbnail((sz,650)); refs.paste(a,(im.width+3,y));y+=a.height+2
    refs.save('tmp/'+name+'.png')
def study():
    im=Image.new('RGB',(1440,1520),paper)
    for i,n in enumerate(limits):
        a=parts(n)
        views=[(-17,48),(28,14),(146,38)] if i<3 else [(-23,34),(24,9),(147,-23 if i in (4,5,7) else 47)]
        if n=='verge':views=[(44,34),(96,-24),(-143,23)]
        for j,ang in enumerate(views):
            im.paste(render(a,(470,178),localview(*ang)),(480*j,190*i))
    compare(im,'study')
if __name__=='__main__':study()
