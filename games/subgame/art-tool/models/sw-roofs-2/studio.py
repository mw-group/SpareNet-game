"""Small unlit software viewport. Backface culling, mip selection,
projective texture coordinates, camera-space depth buffer, supersampling."""
from glbread import read
import numpy as np
from PIL import Image, ImageFont,ImageDraw
from io import BytesIO
from math import sin,cos,radians
from pathlib import Path
import sys
PAPER=(231,224,212)
INK=(45,39,36)
V=np.array
def unit(a):return a/np.linalg.norm(a)
def pyramid(im):
    return [np.array(im.resize((1024>>i,1024>>i),Image.Resampling.BOX)) for i in range(9)]
GATE=pyramid(Image.open('refs/gate.jpg'))
def meshfile(file):
    p,_,t,f,j,d=read(file)
    assert j==Path('refs/gate.jpg').read_bytes()
    return (p[f],t[f],GATE)
def fromskin(s):
    p,u,parts=zip(*s.tri)
    return V(p),V(u),GATE
def change(m,fn):
    p,t,tex=m
    return fn(p.copy()),t,tex
def front(p,at):
    w=unit(V(at,float)-p)
    u=unit(np.cross(w,[0,0,1]))
    v=np.cross(u,w)
    return V([u,-v,w]).T
def cross(a,b):
    return a[...,0]*b[...,1]-a[...,1]*b[...,0]
def view(scene,size,eye,target=(0,0,0),focus=None,margin=.9,background=PAPER,ss=2,ink=False,ortho=False,cull=True):
    ww,hh=size; W=ww*ss;H=hh*ss
    pix=np.zeros((H,W,3),'u1');pix[:]=background
    zbuf=np.zeros((H,W),'f')
    mat=front(V(eye),V(target))
    allp=[]; proj=[]
    for p,uv,texture in scene:
        q=(p-eye)@mat
        # Clip crossing faces at the camera for the close underside study.
        if not ortho and np.any(q[:,:,2]<=.05):
            within=q[:,:,2]>.05
            keep=within.all(1)
            more=[];texels=[]
            for i in np.where(~keep & within.any(1))[0]:
                poly=q[i] if uv is None else np.column_stack([q[i],uv[i]])
                clipped=[]
                for j,x in enumerate(poly):
                    w=poly[j-1]
                    if within[i,j]!=within[i,j-1]:
                        clipped.append(w+(x-w)*((.05-w[2])/(x[2]-w[2])))
                    if within[i,j]:clipped.append(x)
                for j in range(2,len(clipped)):
                    tri=V([clipped[0],clipped[j-1],clipped[j]])
                    more.append(tri[:,:3]);texels.append(tri[:,3:])
            q=np.concatenate([q[keep],V(more).reshape(-1,3,3)])
            if uv is not None:uv=np.concatenate([uv[keep],V(texels).reshape(-1,3,2)])
        z=q[:,:,2]
        xy=q[:,:,:2] if ortho else q[:,:,:2]/np.maximum(z[:,:,None],1e-4)
        mask=(z.min(1)>0.0001)
        proj.append(xy[mask].reshape(-1,2))
        if cull:mask&=cross(xy[:,1]-xy[:,0],xy[:,2]-xy[:,0])<-1e-12
        allp.append((xy[mask],z[mask],None if uv is None else uv[mask],texture))
    center=V([W/2,H/2])
    if focus is None:
        xy=np.concatenate(proj)
        scale=margin*min(V([W,H])/np.ptp(xy,axis=0))
        center-=scale*(xy.max(0)+xy.min(0))*.5
    else:scale=focus*ss
    for xy,zs,uv,tex in allp:
        pts=xy*scale+center-.5
        mn=np.maximum(np.ceil(pts.min(1)).astype(int),0)
        mx=np.minimum(np.floor(pts.max(1)).astype(int)+1,[W,H])
        for i in np.where(np.all(mx>mn,axis=1))[0]:
            x0,y0=mn[i];x1,y1=mx[i]
            a,b,c=pts[i]
            dx,dy=b-a;ex,ey=c-a;det=dx*ey-dy*ex
            if abs(det)<1.e-7:continue
            x=np.arange(x0,x1,dtype='f')-a[0]
            y=np.arange(y0,y1,dtype='f')[:,None]-a[1]
            bu=(ey*x-ex*y)/det
            bv=(dx*y-dy*x)/det
            z=zs[i];zi=-z if ortho else 1/z
            iz=zi[0]+(zi[1]-zi[0])*bu+(zi[2]-zi[0])*bv
            if ortho:iz+=1000
            depth=zbuf[y0:y1,x0:x1]
            valid=(bu>=-1.e-6)&(bv>=-1.e-6)&(bu+bv<=1.000001)&(iz>depth)
            if not valid.any(): continue
            depth[valid]=iz[valid]
            region=pix[y0:y1,x0:x1]
            if ink or uv is None:
                region[valid]=(4,4,4) if ink else tex
                continue
            co=uv[i]
            m=max(0,min(8,int(np.log2(max(1,abs(cross(co[1]-co[0],co[2]-co[0])/det)))*.5+.2)))
            uv1=bu[valid];uv2=bv[valid]
            if not ortho:
                uv1=uv1*(zi[1]/iz[valid]);uv2=uv2*(zi[2]/iz[valid])
            u,v=co[0,:,None]+(co[1]-co[0])[:,None]*uv1+(co[2]-co[0])[:,None]*uv2
            bitmap=tex[m]
            u=u/(1<<m)-.5;v=v/(1<<m)-.5
            ix=u.astype('i');iy=v.astype('i')
            fu=(u-ix)[:,None];fv=(v-iy)[:,None]
            region[valid]=((bitmap[iy,ix]*(1-fu)+bitmap[iy,ix+1]*fu)*(1-fv)+(bitmap[iy+1,ix]*(1-fu)+bitmap[iy+1,ix+1]*fu)*fv+.5)
    return Image.fromarray(pix).resize(size,Image.Resampling.LANCZOS)
def compare(items,file):
    board=Image.new('RGB',(1550,len(items)*310+230),PAPER)
    for i,mesh in enumerate(items):
        for j,eye in enumerate(((1.25,-3,5),(-2,-3,-2.5),(.3,-5,-.2),(3,.5,.35))):
            board.paste(view([mesh],(770 if j<2 else 550 if j==2 else 210,162 if j<2 else 145),eye,ss=2,ortho=True,margin=.96),(770*(j%2) if j<2 else (0 if j==2 else 550),310*i+(162 if j>=2 else 0)))
        board.paste(view([mesh],(750,145),(1,4,1),ss=2,ortho=True,margin=.94),(785,310*i+162))
    board.paste(Image.open('refs/sheet.jpg').crop((0,1340,1000,1810)).resize((490,230)),(0,len(items)*310))
    board.paste(Image.open('refs/ink-a.jpg').crop((0,0,1000,470)).resize((490,230)),(490,len(items)*310))
    board.paste(Image.open('refs/masonry.jpg').crop((200,400,1010,730)).resize((570,230)),(980,len(items)*310))
    board.save(file)
if __name__=='__main__':
    from craft import edge
    compare([fromskin(edge(b)) for b in [False,True]],'tmp/turn.png')
