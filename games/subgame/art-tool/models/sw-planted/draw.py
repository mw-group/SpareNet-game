"""Orthographic, unlit CPU proof renderer with depth buffer and multisampling."""
import numpy as np
from math import radians,sin,cos
from PIL import Image
from audit import normals
from form import build
def coverage(q,W,H):
    # rasterize similarly sized primitives together
    lo=np.maximum(np.ceil(q.min(axis=1)).astype(int),0)
    hi=np.minimum(np.floor(q.max(axis=1)).astype(int),[W-1,H-1])
    size=np.maximum(0,hi-lo+1)
    area=np.prod(size,axis=1)
    bucket=np.ceil(np.log2(np.maximum(1,area))).astype(int)
    for r in np.unique(bucket):
        f=np.where((bucket==r)&(area>0))[0]
        step=max(1,500000>>int(r))
        for j in range(0,len(f),step):
            t=f[j:j+step];b=np.arange(1<<int(r))
            y,x=np.divmod(b[None],size[t,0,None])
            x+=lo[t,0,None];y+=lo[t,1,None]
            u,v,w=q[t].transpose(1,2,0)[:, :, :,None]
            p=x-u[0];o=y-u[1];a,b=v-u;c,d=w-u
            det=a*d-b*c;inv=1./np.where(abs(det)<1e-9,1,det)
            l=(p*d-o*c)*inv;m=(o*a-p*b)*inv
            i,k=np.where((l>=-1e-6)&(m>=-1e-6)&(l+m<=1.000001)&(abs(det)>1e-9)&(y<=hi[t,1,None]))
            yield y[i,k]*W+x[i,k],t[i],np.stack([1-l[i,k]-m[i,k],l[i,k],m[i,k]],axis=1)
def raster(p,f,W,H):
    z=np.full(W*H,-1e4);face=np.full(W*H,-1);b=np.zeros((W*H,3))
    for idx,i,w in coverage(p[f,:2],W,H):
        val=np.sum(p[f[i],2]*w,axis=1)
        np.maximum.at(z,idx,val)
        a=z[idx]==val;face[idx[a]]=i[a];b[idx[a]]=w[a]
    v=np.nonzero(face>=0)[0]
    return v,face[v],b[v],z
def sample(tex,uv):
    h,w=tex.shape[:2]
    x=np.clip(uv[:,0]*w-.5,0,w-1.001);y=np.clip(uv[:,1]*h-.5,0,h-1.001)
    i=x.astype(int);j=y.astype(int);f=x-i;g=y-j
    if tex.ndim==3:f=f[:,None];g=g[:,None]
    return ((1-f)*tex[j,i]+f*tex[j,i+1])*(1-g)+((1-f)*tex[j+1,i]+f*tex[j+1,i+1])*g
def view(ang=0,el=10):
    a=radians(ang);b=radians(el)
    return np.array([[cos(a),sin(a),0],[sin(a)*sin(b),-cos(a)*sin(b),-cos(b)],[sin(a)*cos(b),-cos(a)*cos(b),sin(b)]]).T
def render(mesh,w,h,angle=0,elev=10,scale=None,at=None,ss=2,back=(134,132,126),sil=None,clip=False):
    p,f,uv,tex=mesh
    M=view(angle,elev);q=p@M
    bound=(q.min(0)+q.max(0))*.5 if at is None else np.array(at)@M
    if scale is None:scale=.92*min(w/np.ptp(q[:,0]),h/np.ptp(q[:,1]))
    q=(q-bound)*scale*ss+np.array([w*ss*.5-.5,h*ss*.5-.5,0])
    idx,t,b,z=raster(q,f,w*ss,h*ss)
    if clip:
        valid=(p[f[t],2]*b).sum(1)>=0
        idx=idx[valid];t=t[valid];b=b[valid]
    im=np.empty((w*h*ss*ss,3),np.uint8);im[:]=back
    if sil is not None:im[idx]=sil
    elif uv is not None:
        u=(uv[t]*b[:,:,None]).sum(1);im[idx]=sample(tex,u).clip(0,255)
    else:
        n,fn=normals(p,f)
        n=(n[f[t]]*b[:,:,None]).sum(1)*.68+fn[t]*.32
        c=(80+110*np.maximum(0,n@np.array([-.44,-.43,.77])))[:,None]*tex[t]
        im[idx]=c.clip(0,255)
    image=Image.fromarray(im.reshape(h*ss,w*ss,3))
    return image.resize((w,h),Image.Resampling.LANCZOS) if ss>1 else image
def sculpt(m):
    palette={'band':(1.26,1.19,1.08),'ston':(.67,.66,.66),'hair':(.99,1.11,.915),'tuft':(.88,.99,.79),'digi':(.33,.3,.28)}
    return np.array(m.p),np.array(m.f),None,np.array([palette.get(k[:4],(.88,.792,.72)) for k in m.tags])
def board(mesh,file):
    im=Image.new('RGB',(1500,1550),(132,129,124))
    for j,ang in enumerate([0,180,45,-135]):
        im.paste(render(mesh,1500,320,ang,(8,8,16,14)[j],ss=2),(0,j*320))
    for i,ang in enumerate([-90,90,0,180]):
        im.paste(render(mesh,375,270,ang,9,scale=196 if i>1 else None,at=[0,0,.59] if i>1 else None),(i*375,1280))
    im.save(file)
if __name__=='__main__':
    m=build();board(sculpt(m),'tmp/clay.jpg')
