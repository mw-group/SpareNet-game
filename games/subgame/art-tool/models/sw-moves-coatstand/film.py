"""Orthographic unlit depth-buffer film camera. Read straight from the final skin and its embedded sRGB textures."""
from data import *
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
@lru_cache(None)
def tex(gl,i):
    return np.asarray(Image.open(io.BytesIO(gl.image(i))).convert('RGB'))
def render(gl,parts,M,w,h,offset,scale,bg):
    zbuf=np.full((h,w),-1e6)
    rgb=np.empty((h,w,3),np.uint8);rgb[:]=bg
    for pts,m in zip(parts,gl.meshes):
        p=pts@M.T*scale
        p[:,:2]+=offset
        f=m['F'];tri=p[f]
        lo=np.maximum(np.ceil(tri[:,:,:2].min(1)),0).astype(int)
        hi=np.minimum(np.floor(tri[:,:,:2].max(1)),[w-1,h-1]).astype(int)
        dx,dy=np.maximum(hi-lo+1,0).T
        size=dx*dy;j=np.repeat(np.arange(len(f)),size)
        k=np.arange(len(j))-np.repeat(size.cumsum()-size,size)
        x=lo[j,0]+k%dx[j];y=lo[j,1]+k//dx[j]
        a,b,c=tri.transpose(1,2,0);u=a-c;v=b-c
        d=u[0]*v[1]-u[1]*v[0];d[abs(d)<1e-10]=1e-12
        X=x-c[0,j];Y=y-c[1,j]
        A=(v[1,j]*X-v[0,j]*Y)/d[j];B=(u[0,j]*Y-u[1,j]*X)/d[j]
        ok=(A>=0)&(B>=0)&(A+B<=1)
        j=j[ok];x=x[ok];y=y[ok];A=A[ok];B=B[ok]
        z=c[2,j]+A*u[2,j]+B*v[2,j]
        np.maximum.at(zbuf,(y,x),z)
        sel=zbuf[y,x]==z
        j=j[sel];x=x[sel];y=y[sel];A=A[sel,None];B=B[sel,None]
        uv=np.einsum('nki,nk->ni',m['U'][f[j]],np.hstack([A,B,1-A-B]))
        pix=tex(gl,m['tex']);hh,ww=pix.shape[:2]
        rgb[y,x]=pix[(uv[:,1]*hh).astype(int)%hh,(uv[:,0]*ww).astype(int)%ww]
    return Image.fromarray(rgb)
def camera(a,e=0):
    return np.stack([X,-Z,-Y])@pitch(-e)@yaw(-a)
def panel(gl,sequence,w,h,a=90,e=3,bg=(34,44,55),ss=1.5):
    M=camera(a,e)
    w1,h1=int(w*ss),int(h*ss)
    boxes=[]
    for parts in sequence:
        pts=np.concatenate(parts)@M.T
        boxes.append([pts.min(0)[:2],pts.max(0)[:2]])
    lo,hi=np.array(boxes).transpose(1,0,2)
    dx=max(hi[:,0]-lo[:,0])
    top=min(lo[:,1]);bot=max(hi[:,1])
    scale=.93*min(w1/dx,h1/(bot-top))
    x=np.clip(0*np.ones(len(lo)),hi[:,0]-.48*w1/scale,lo[:,0]+.48*w1/scale)
    out=Image.new('RGB',(len(sequence)*w,h),bg)
    for i,pts in enumerate(sequence):
        sub=render(gl,pts,M,w1,h1,(w1*.5-x[i]*scale,h1*.5-.5*(bot+top)*scale),scale,bg)
        out.paste(sub.resize((w,h),Image.Resampling.LANCZOS),(w*i,0))
    return out
def check(gl,path,w=202,h=173,views=[(-90,1),(180,2),(-28,13)],keys=None):
    names=keys or list(gl.clips)
    out=Image.new('RGB',(12*w,len(names)*(h*len(views)+22)),(16,26,35))
    d=ImageDraw.Draw(out)
    for i,n in enumerate(names):
        seq=[gl.sample(n,t) for t in np.linspace(0,gl.clips[n][0][-1],12)]
        y=i*(len(views)*h+22)
        d.text((12,y+1),n,fill='#FCBE76',font=ImageFont.load_default(16))
        for j,(a,e) in enumerate(views):
            out.paste(panel(gl,seq,w,h,a,e,bg=(32+5*j,44+5*j,56+5*j)),(0,y+22+j*h))
        out.crop((0,y,12*w,y+22+len(views)*h)).save(path+str(i)+'.png')
    out.save(path+'.png')
if __name__=='__main__':
    if 'refs' in sys.argv:
        check(Source('refs/sw-body.glb'),'tmp/orig',148,145,[(110,4),(-27,11)])
        check(Source('refs/sw-moves-pole.glb'),'tmp/pole',140,126,[(90,3),(-30,15)])
    else:
        check(Source('out/sw-moves-coatstand.glb'),sys.argv[1])
