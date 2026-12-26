"""Orthographic flat texture proofs (same base colour as the exported primitive)."""
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from math import cos,sin,radians
def view(p,az,el=0,bank=0):
    a,b,c=map(radians,(az,el,bank))
    n=np.array([sin(a)*cos(b),cos(a)*cos(b),sin(b)])
    h=np.array([-cos(a),sin(a),0])
    v=np.cross(n,h)
    return p@np.array([h*cos(c)+v*sin(c),h*sin(c)-v*cos(c),n]).T
def raster(p,f,size):
    # gather all triangle bounding boxes and resolve depth from the camera, including subpixel UVs
    pts=p[f,:2]-.5
    lo=np.maximum(np.ceil(pts.min(1)).astype(int),0)
    hi=np.minimum(np.floor(pts.max(1)).astype(int),np.array(size)-1)
    w,h=np.maximum(hi-lo+1,0).T
    counts=w*h
    j=np.repeat(np.arange(len(f)),counts)
    off=np.arange(len(j))-(np.cumsum(counts)-counts)[j]
    x=off%w[j]+lo[j,0];y=off//w[j]+lo[j,1]
    mat=pts[:,:2]-pts[:,2,None]
    good=abs(np.linalg.det(mat))>1e-9
    mat[~good]=np.eye(2)
    it=np.linalg.inv(mat)
    a,b=np.einsum('ni,nij->nj',np.column_stack((x,y))-pts[j,2],it[j]).T
    sel=good[j]&(a>=-1e-6)&(b>=-1e-6)&(a+b<=1+1e-6)
    x,y,j,a,b=[t[sel] for t in [x,y,j,a,b]]
    weight=np.column_stack((a,b,1-a-b))
    d=np.einsum('ni,ni->n',weight,p[f[j],2])
    depth=np.full(size[::-1],-1e6);np.maximum.at(depth,(y,x),d)
    keep=d==depth[y,x]
    return x[keep],y[keep],j[keep],weight[keep]
def draw(p,f,uv,atlas,size,angle=(0,0),scale=None,center=None,antialias=2,ground=None):
    w,h=size
    q=view(p,*angle)
    if scale is None: scale=min(np.array(size)/np.ptp(q[:,:2],axis=0))*.91
    if center is None: center=(q.max(0)+q.min(0))[:2]*.5
    else:center=view(np.array(center),*angle)[:2]
    q[:,:2]=(scale*(q[:,:2]-center)+np.array([w/2,h/2]))*antialias
    x,y,j,b=raster(q,f,(w*antialias,h*antialias))
    out=np.zeros((h*antialias,w*antialias,4),'uint8')
    if ground is not None:out[:]=[ground]*3+[255]
    if atlas is None:
        a,c,d=q[f].transpose(1,0,2);n=np.cross(c-a,d-a)
        n[:,:2]*=scale*antialias
        n/=np.maximum(np.linalg.norm(n,axis=1)[:,None],.001)
        val=(110+100*(n@np.array([.5,.55,-.66])))[j]
    else:
        xy=np.einsum('ni,nij->nj',b,uv[j])-.5
        u,v=np.floor(xy).astype(int).T
        a,c=(xy%1).T
        val=(atlas[v,u]*(1-a)+atlas[v,u+1]*a)*(1-c)+(atlas[v+1,u]*(1-a)+atlas[v+1,u+1]*a)*c
    out[y,x,:3]=np.clip(val[:,None],0,255)
    out[y,x,3]=255
    return Image.fromarray(out).resize(size,Image.Resampling.LANCZOS)
def inspect(p,f,uv,atlas,path,extra=[]):
    page=Image.new('RGB',(1800,1240))
    for i,a in enumerate([(0,0),(45,0),(90,0),(135,0),(180,0),(-38,4),(-92,0),(0,18)]):
        p1=p if i<5 or len(extra)<i-4 else extra[i-5]
        page.paste(draw(p1,f,uv,atlas,(450,620),a,ground=[178,125,173,130,186,15,180,7][i]),(450*(i%4),620*(i//4)))
    page.save(path)
if __name__=='__main__':
    from form import *
    P,W,F,UV,A,K=finish(design())
    inspect(skin(P,W,stand()),F,UV,None,'tmp/volume.png',[P,P,P])
