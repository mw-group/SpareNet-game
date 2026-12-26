"""Small unlit glTF viewer. Screen coordinates are in pixels, positions in metres."""
from math import radians, sin, cos
from types import SimpleNamespace
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import numpy as np
import audit, controls, publish

def panel(camera, points):
    a,b=map(radians,camera)
    basis=np.array([[cos(a),sin(a),0],
                    [sin(a)*sin(b),-cos(a)*sin(b),-cos(b)],
                    [sin(a)*cos(b),-cos(a)*cos(b),sin(b)]])
    return points@basis.T

def mipmaps(tex):
    rgb=np.asarray(tex,dtype=np.float32)/255.
    rgb=np.where(rgb<.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
    levels=[rgb]
    while len(rgb)>1:
        n=len(rgb)//2
        rgb=rgb.reshape(n,2,n,2,3).mean((1,3))
        levels.append(rgb)
    return levels

def sample(tex,uv):
    ab=np.clip(uv*(len(tex)/512)-.5,0,len(tex)-1)
    i,j=ab.astype(np.int32).T
    s,t=(ab-np.stack((i,j),1)).T[:,:,None]
    k,l=np.minimum(len(tex)-1,i+1),np.minimum(len(tex)-1,j+1)
    return ((1.-s)*tex[j,i]+s*tex[j,k])*(1-t)+((1.-s)*tex[l,i]+s*tex[l,k])*t

def pixels(levels,uv,mip):
    # Sample the mip chain in linear light and encode exactly once.
    rgb=np.zeros((len(uv),3),dtype=np.float32)
    for i,a in enumerate(levels):
        k=1.-abs(mip-i)
        sel=k>0
        if sel.any():
            rgb[sel]+=sample(a,uv[sel])*k[sel,None]
    return np.clip(255*np.where(rgb<=.0031308,12.92*rgb,1.055*rgb**(1/2.4)-.055)+.5,0,255).astype(np.uint8)

def shade(data,levels,angle=0,elev=0,w=410,h=760,ppm=455,dist=None,aa=2,ctr=None,offset=(0,0)):
    # z increases towards the camera. Clip backfaces before bounding-box work.
    w*=aa;h*=aa
    scale=ppm*aa
    buf=np.full((h,w),-np.inf)
    maps=np.zeros((h,w,3),np.float32)
    points=np.vstack([q[0] for q in data])*.001
    if ctr is None:
        ctr=(0,-.12,.75) if not dist else (0,0,.75)
    projected=panel((angle,elev),points-ctr)
    if dist:projected[:,:2]*=dist/(dist-projected[:,2:])
    projected[:,:2]*=scale
    if not dist:
        projected[:,:2]-=(projected[:,:2].min(0)+projected[:,:2].max(0))*.5
    projected[:,:2]+=[w*.5+aa*offset[0]-.5,h*.5+aa*offset[1]-.5]
    assert (projected[:,:2].min(0)>=-1).all() and (projected[:,:2].max(0)<[w,h]).all(), (angle,projected.min(0),projected.max(0),w,h)
    start=0
    for P,_,F,UV,_ in data:
        T=projected[F+start];start+=len(P)
        q=T[:,:,:2]
        edge1=q[:,0]-q[:,2];edge2=q[:,1]-q[:,2]
        det=edge1[:,0]*edge2[:,1]-edge1[:,1]*edge2[:,0]
        lo=np.maximum(0,np.ceil(q.min(1)).astype(int))
        hi=np.minimum([w-1,h-1],np.floor(q.max(1)).astype(int))
        ids=np.flatnonzero((det< -1e-7)&(hi>=lo).all(1))
        inv=np.stack([edge2[ids,1],-edge2[ids,0],-edge1[ids,1],edge1[ids,0]],1)
        inv=inv.reshape(-1,2,2)/det[ids,None,None]
        deriv=(UV[ids,:2]-UV[ids,2:3]).transpose(0,2,1)@inv
        lod=np.clip(np.log2(np.maximum(np.linalg.norm(deriv,axis=1).max(1)*aa,1)),0,len(levels)-1)
        for i,A,mip in zip(ids,inv,lod):
            x,y=lo[i];X,Y=hi[i]
            dx=np.arange(x,X+1)-q[i,2,0]
            dy=np.arange(y,Y+1)[:,None]-q[i,2,1]
            r=dx*A[0,0]+dy*A[0,1];s=dx*A[1,0]+dy*A[1,1]
            t=1-r-s
            j,k=np.nonzero((r>=-1e-8)&(s>=-1e-8)&(t>=-1e-8))
            if not j.size:continue
            bary=np.column_stack([r[j,k],s[j,k],t[j,k]])
            depth=T[i,:,2]
            if dist:
                bary/=dist-depth
                bary/=bary.sum(1,keepdims=True)
            z=bary@depth
            j+=y;k+=x
            sel=z>buf[j,k]
            if not sel.any():continue
            j=j[sel];k=k[sel]
            maps[j,k,:2]=bary[sel]@UV[i]
            maps[j,k,2]=mip
            buf[j,k]=z[sel]
    mask=np.isfinite(buf)
    image=np.zeros((h,w,4),np.uint8)
    image[mask,:3]=pixels(levels,maps[mask,:2],maps[mask,2])
    image[mask,3]=255
    result=Image.fromarray(image)
    if aa!=1:result=result.resize((w//aa,h//aa),Image.Resampling.LANCZOS)
    return result

class Viewer:
    def __init__(self,path):
        self.asset=audit.GLB(path)
        self.texture=mipmaps(self.asset.texture)
        # The fall control uses actual weighted GLB vertices to align to the floor.
        p,_,j,w,_,_=self.asset.meshes[0]
        weights=np.zeros((len(p),len(self.asset.joints)))
        np.add.at(weights,(np.arange(len(p))[:,None],j),w)
        self.rest=SimpleNamespace(p=p@publish.Q*1000,weights=weights)

    def pose(self,frame=None):
        if isinstance(frame,str):
            f=controls.test_pose(frame,self.rest)
            return self.asset.data(pose=f)
        return self.asset.data(frame)

    def photo(self,angle=0,elev=0,frame=None,**kwargs):
        return shade(self.pose(frame),self.texture,angle,elev,**kwargs)

def paste(page,p,x,y):
    page.paste(p,(int(x),int(y)),p.getchannel('A'))

def study(src,stem='try'):
    view=Viewer(src)
    dst=Image.new('RGB',(4*420,690*2))
    for i,a in enumerate([0,45,90,135,180,-135,-90,-45]):
        x=i%4*420;y=i//4*690
        dst.paste((173,168,162) if i<4 else (14,13,13),(x,y,x+420,y+690))
        im=view.photo(a,0 if i<5 else 6,w=420,h=690,ppm=421)
        paste(dst,im,x,y)
    dst.save('tmp/'+stem+'.png')
    page=Image.new('RGB',(3*535,845),(154,149,143))
    for i,angle in enumerate([0,90,180]):
        im=view.photo(angle,0,w=716,h=1400,ppm=870)
        paste(page,im.crop((91,555,626,1400)) if i!=1 else im.crop((0,555,716,1400)),[0,442,1070][i],0)
    page.save('tmp/'+stem+'-cloth.png')

if __name__=='__main__':
    import sys
    study(*sys.argv[1:])
