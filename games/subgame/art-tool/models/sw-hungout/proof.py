"""Flat emission proof. Linear texture filtering, supersampled triangle coverage."""
import numpy as np
from washes import luma,pixels,bake
from math import sin,cos,radians
def plot(pos,f,t,atlas,size,zoom=1.,at=None,az=0.,el=0.,ss=2,pan=(0,0),basis=None):
    width,height=np.array(size)*ss
    x,z=radians(az),radians(el)
    B=np.array([[cos(x),sin(x),0],[sin(x)*sin(z),-cos(x)*sin(z),-cos(z)],[-sin(x)*cos(z),cos(x)*cos(z),-sin(z)]]) if basis is None else basis
    P=pos@B.T
    if at is None:
        a=(P.min(0)+P.max(0))*.5
        if not zoom:zoom=min(*((np.array(size)-22)/(P.max(0)-P.min(0))[:2]))
    else:a=np.array(at)@B.T
    q=(P-a)*ss*zoom+[width/2+ss*pan[0],height/2+ss*pan[1],0]
    depth=np.full((height,width),1e8)
    uv=np.zeros((height,width,2))
    for tri,tc in zip(q[f],t):
        u,v=tri[1,:2]-tri[0,:2];r,s=tri[2,:2]-tri[0,:2]
        if abs(u*s-v*r)<1e-7:continue
        if tri[:,0].min()>=width or tri[:,0].max()<0 or tri[:,1].min()>=height or tri[:,1].max()<0:continue
        x,y,w=pixels(tri[:,:2],max(width,height))
        ok=(x<width)&(y<height)
        x=x[ok];y=y[ok];w=w[ok]
        d=w@tri[:,2]
        keep=d<depth[y,x]
        x=x[keep];y=y[keep]
        depth[y,x]=d[keep];uv[y,x]=w[keep]@tc
    from PIL import Image
    mask=depth<1e7
    a=np.zeros((height,width),np.uint8)
    a[mask]=luma(atlas,*((uv[mask]-.5).T)).round().astype('uint8')
    i=Image.fromarray(a);i.putalpha(Image.fromarray(mask.astype('uint8')*255))
    return i.resize(size,Image.Resampling.LANCZOS)
def paste(bg,p,at):
    bg.paste(p.getchannel(0),at,p.getchannel(1))
if __name__=='__main__':
    from PIL import Image
    import cloth
    m=cloth.make()
    tex=bake(m,np.array(Image.open('concept-v2.png').convert('L')),np.array(Image.open('fold.png').convert('L')),4)
    Image.fromarray(tex).save('tmp/ink.jpg',quality=99)
    atlas=np.array(Image.open('tmp/ink.jpg'),float)
    f=np.array([t[0] for t in m.faces])
    t=np.array([t[1] for t in m.faces])
    pic=Image.new('L',(1440,1150),148)
    x=0
    for a,w in [(0,400),(45,300),(90,100),(135,260),(180,380)]:
        im=plot(m.P,f,t,atlas,(w,1150),455,az=a,ss=2)
        paste(pic,im,(x,0));x+=w
    pic.save('tmp/test.png')
