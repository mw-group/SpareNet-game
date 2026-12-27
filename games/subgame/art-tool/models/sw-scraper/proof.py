"""Unlit software raster, in design coordinates, for GLB proof and thumbnail checks."""
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from math import sin,cos,radians
def view(angle=0,elev=4):
    a=radians(angle);b=radians(elev)
    return np.array([[cos(a),-sin(a),0],[sin(a)*sin(b),cos(a)*sin(b),-cos(b)],[sin(a)*cos(b),cos(a)*cos(b),sin(b)]])
def raster(tri,uv,texture,w,h):
    zbuf=np.full(w*h,-1.e6)
    img=np.zeros((w*h,4),dtype=np.uint8)
    tc=texture.astype('f')
    for start in range(0,len(tri),256):
        p=tri[start:start+256]
        lo=(np.maximum(np.ceil(p[:,:,:2].min(axis=1)),[0,0])).astype(int)
        hi=(np.minimum(np.floor(p[:,:,:2].max(axis=1)),[w-1,h-1])).astype(int)
        size=np.maximum(hi-lo+1,0)
        lens=size[:,0]*size[:,1]
        j=np.repeat(np.arange(len(p)),lens)
        if not len(j):continue
        r=np.arange(len(j))-(np.cumsum(lens)-lens)[j]
        x=lo[j,0]+r%size[j,0];y=lo[j,1]+r//size[j,0]
        idx=y*w+x
        a,b,c=p.transpose(1,0,2)
        ab=a-c;bc=b-c
        area=ab[:,0]*bc[:,1]-bc[:,0]*ab[:,1]
        det=np.where(np.abs(area)<1e-8,1e-8,area)
        dx=x-c[j,0];dy=y-c[j,1]
        s=(dx*bc[j,1]-dy*bc[j,0])/det[j]
        t=(dy*ab[j,0]-dx*ab[j,1])/det[j]
        D=c[j,2]+ab[j,2]*s+bc[j,2]*t
        ok=(s>=-1.e-6)&(t>=-1.e-6)&(s+t<=1.000001)&(D>zbuf[idx])
        ij=idx[ok]
        np.maximum.at(zbuf,ij,D[ok])
        good=np.flatnonzero(ok)[D[ok]>=zbuf[ij]]
        ii=idx[good]
        if texture.shape[0]==1:img[ii,:3]=0
        else:
            U=uv[start+j[good]]
            a,b,c=U.transpose(1,0,2)
            X,Y=(c+(a-c)*s[good,None]+(b-c)*t[good,None]-.5).T
            i=X.astype(int);k=Y.astype(int);q=(X-i)[:,None];r=(Y-k)[:,None]
            img[ii,:3]=((1-q)*tc[k,i]+q*tc[k,i+1])*(1-r)+((1-q)*tc[k+1,i]+q*tc[k+1,i+1])*r
        img[ii,3]=255
    return Image.fromarray(img.reshape(h,w,4))
def render(meshes,tex,angle=0,elev=4,w=500,h=600,scale=None,ss=1,center=None):
    M=view(angle,elev)
    xyz=np.concatenate([m.p[m.f] for m in meshes])@M.T
    uv=np.concatenate([m.uv for m in meshes])
    lo=xyz.min((0,1));hi=xyz.max((0,1))
    if center is None:center=(lo+hi)/2
    else:center=M@np.array(center)
    if scale is None:scale=min(w/(hi[0]-lo[0]),h/(hi[1]-lo[1]))*.943
    xyz=(xyz-center)*scale*ss+[w*ss*.5-.5,h*ss*.5-.5,0]
    pic=raster(xyz,uv,tex,w*ss,h*ss)
    if ss>1:pic=pic.resize((w,h),Image.Resampling.LANCZOS)
    return pic
def contact(objs,tex):
    a,b,c=objs
    im=Image.new("RGB",(1800,1635),(164,160,154))
    for i,angle in enumerate([0,45,90,135,180,-135,-90,-45,0,65,165,210]):
        p=render([a,b if i<10 else c],tex,angle,3 if i<8 else 14,450,545,ss=1)
        xy=(450*(i%4),545*(i//4))
        if i>=8:ImageDraw.Draw(im).rectangle((*xy,xy[0]+450,xy[1]+545),(24,23,22))
        im.paste(p,xy,p)
    im.save('tmp/turn.png')
if __name__=='__main__':
    from shape import allskins
    contact(allskins(),np.asarray(Image.open('tmp/wash.jpg')))
