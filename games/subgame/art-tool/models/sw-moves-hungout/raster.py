"""Unlit two-sided z-buffer proof with supersampled coverage and bilinear filtering."""
import io
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from player import File,rig
def texture(pl):
    if not hasattr(pl,'L'):pl.L=np.asarray(Image.open(io.BytesIO(pl.jpg)).convert('L'),float)
    return pl.L
def project(V,az,el,focus=(0,0,1.25),distance=0):
    P=(V-focus)@(rig.rx(el)@rig.rz(-az)).T
    P=P[..., [0,2,1]]*[1,-1,1]
    if distance:
        P[...,:2]*=distance/(distance+P[...,2:])
    return P
def render(pl,V,w,h,zoom=0,az=0,el=0,focus=(0,0,1.25),distance=0,ss=2,black=False,shift=(0,0)):
    p=project(V,az,el,focus,distance)
    if not zoom:
        p-=(p.max(0)+p.min(0))*.5
        zoom=min((w-8)/np.ptp(p[:,0]),(h-8)/np.ptp(p[:,1]))
    p[:,:2]=(p[:,:2]*zoom+[w/2+shift[0],h/2+shift[1]])*ss-.5
    w*=ss;h*=ss
    tri=p[pl.F]
    o,a,b=tri.transpose(1,0,2)
    a=a-o;b=b-o
    # Counterclockwise as viewed in a y-up image
    d=a[:,0]*b[:,1]-b[:,0]*a[:,1]
    lo=np.maximum(0,np.ceil(tri[:,:,:2].min(1)).astype(int))
    hi=np.minimum([w,h],np.floor(tri[:,:,:2].max(1)).astype(int)+1)
    dx,dy=np.maximum(hi-lo,0).T
    count=dx*dy*(d<0)
    idx=np.repeat(np.arange(len(d)),count)
    q=np.arange(len(idx))-np.repeat(np.cumsum(count)-count,count)
    x,y=lo[idx].T
    x+=q%dx[idx];y+=q//dx[idx]
    u=x-o[idx,0];v=y-o[idx,1]
    l=(u*b[idx,1]-v*b[idx,0])/d[idx]
    m=(v*a[idx,0]-u*a[idx,1])/d[idx]
    good=(l>=-1.e-7)&(m>=-1.e-7)&(l+m<=1.0000001)
    idx=idx[good];l=l[good];m=m[good]
    z=o[idx,2]+a[idx,2]*l+b[idx,2]*m
    xy=y[good]*w+x[good]
    depth=np.full(w*h,np.inf)
    np.minimum.at(depth,xy,z)
    keep=z==depth[xy]
    pix=np.zeros(w*h,'uint8')
    if not black:
        l=l[keep];m=m[keep];T=pl.uv[idx[keep]]
        u,v=(np.einsum('ij,ijk->ik',np.stack([1-l-m,l,m],1),T)-.5).T
        i=u.astype(int);j=v.astype(int);u-=i;v-=j
        A=texture(pl)
        pix[xy[keep]]=np.round((1-v)*((1-u)*A[j,i]+u*A[j,i+1])+v*((1-u)*A[j+1,i]+u*A[j+1,i+1]))
    im=Image.fromarray(pix.reshape(h,w));im.putalpha(Image.fromarray(np.isfinite(depth).reshape(h,w).astype('uint8')*255))
    if ss>1:im=im.resize((w//ss,h//ss),Image.Resampling.LANCZOS)
    return im
def paste(pic,p,x,y,color=None):
    pic.paste(p.getchannel(0).convert(pic.mode) if color is None else color,(int(x),int(y)),p.getchannel(1))
if __name__=='__main__':
    pl=File()
    pic=Image.new('L',(1500,920),123)
    for i,(x,w,a) in enumerate([(0,260,0),(260,110,90),(370,260,180),(630,220,-42)]):
        paste(pic,render(pl,pl.P,w,910,355,a),x,0)
    for i,(pose,a,e) in enumerate(zip(rig.testposes().values(),(60,169,15,0,-55),(12,18,0,0,40))):
        paste(pic,render(pl,pl.solved([pose])[0],310,410,0,a,e),860+i%2*315,i//2*420 if i<4 else 0) if i<4 else None
    pic.save('tmp/bind.png')
