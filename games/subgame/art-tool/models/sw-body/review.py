"""Unlit texture renderer, orthographic with a depth buffer."""
import sys
from sample import *
from PIL import Image, ImageDraw,ImageFont
objects=load()
tex=np.array(Image.open('tmp/field.jpg'))[::-1,:,:3]
T=np.concatenate([o['U'] for o in objects])*1024
F=np.vstack([objects[0]['F'],objects[1]['F']+len(objects[0]['P'])])
paper=(242,240,233);ink=(40,47,53)
def font(n):
    return ImageFont.load_default(size=n)
def project(a,e):
    return (yaw(a)@pitch(e)@np.array([X,-Z,-Y]).T).T
def raster(P,H,W,bg):
    A,B,C=P[F].transpose(1,0,2)
    D=(B[:,0]-A[:,0])*(C[:,1]-A[:,1])-(B[:,1]-A[:,1])*(C[:,0]-A[:,0])
    mi=np.ceil(np.minimum(np.minimum(A,B),C)[:,:2]).astype(int)
    ma=np.floor(np.maximum(np.maximum(A,B),C)[:,:2]).astype(int)
    mi=mi.clip(0);ma=np.minimum(ma,[W-1,H-1])
    wh=(ma-mi+1).clip(0)
    sizes=wh.prod(1)*(np.abs(D)>.00001)
    J=np.repeat(np.arange(len(A)),sizes)
    each=np.arange(len(J))-np.repeat(sizes.cumsum()-sizes,sizes)
    dx=each%wh[J,0]+mi[J,0];dy=each//wh[J,0]+mi[J,1]
    px=dx-A[J,0];py=dy-A[J,1]
    b=((C[J,1]-A[J,1])*px-(C[J,0]-A[J,0])*py)/D[J]
    c=((B[J,0]-A[J,0])*py-(B[J,1]-A[J,1])*px)/D[J]
    good=(b>=-1e-5)&(c>=-1e-5)&(b+c<=1.00001)
    j=J[good];b=b[good];c=c[good];a=1-b-c;ix=dy[good]*W+dx[good]
    z=a*A[j,2]+b*B[j,2]+c*C[j,2]
    depth=np.full(H*W,-1e20);np.maximum.at(depth,ix,z)
    ok=z==depth[ix]
    xy=(T[j[ok],0]*a[ok,None]+T[j[ok],1]*b[ok,None]+T[j[ok],2]*c[ok,None]).astype(int).clip(0,1023)
    bg.reshape(-1,3)[ix[ok]]=tex[xy[:,1],xy[:,0]]
    return bg
def draw(frame,a,w,h,scale,up=0,center=0,margin=.09,ss=2,bg=paper):
    W=w*ss;H=h*ss;S=scale*ss
    Q=project(a,up)
    pts=np.vstack([points(o,frame) for o in objects])
    scr=pts@Q.T*S+v(W*.5-center*S,H*(1-margin),0)
    canvas=Image.new('RGB',(W,H),bg)
    pen=ImageDraw.Draw(canvas)
    if not up:pen.line((.04*W,H*(1-margin),.96*W,H*(1-margin)),fill=(207,203,192),width=ss)
    for k in ['L','R']:
        loc=(frame.pos('foot'+k) if frame else rest['foot'+k][0])+.045*Y
        if loc[2]>.15:continue
        u,vv=(Q@(loc* [1,1,0]))[:2]*S+[W*.5-center*S,H*(1-margin)]
        pen.ellipse((u-.152*S,vv-.014*S,u+.152*S,vv+.014*S),fill=(208,203,190))
    return Image.fromarray(raster(scr,H,W,np.array(canvas))).resize((w,h),Image.Resampling.LANCZOS)
def path(name,fs,a,w,h):
    im=Image.new('RGB',(w,h),paper);pen=ImageDraw.Draw(im)
    Q=project(a,0)
    scale=(h-24)/max(2.1,max(f.tip()[2] for f in fs)+.12)
    mid=np.array([w*.5,h-14])
    pen.line((8,h-14,w-8,h-14),fill=(198,198,180))
    for p,color in [(lambda f:f.tip(),(177,76,52)),(lambda f:f.pos('hips'),(20,98,138))]:
        pts=[tuple(mid+(Q@p(f))[:2]*scale) for f in fs]
        pen.line(pts,fill=color,width=2)
        for x,y in pts:pen.ellipse((x-2,y-2,x+2,y+2),fill=color)
    return im
def review(n,folder):
    w,h=218,244
    fs=[evaluate(objects,n,t) for t in np.linspace(0,lengths[n],12,endpoint=n not in ['ready','run'])]
    im=Image.new('RGB',(w*12,h*3+202),paper)
    for row,(a,e) in enumerate([(-90,0),(180,0),(-37,6)]):
        for i,f in enumerate(fs):
            p=np.concatenate([points(o,f) for o in objects])@project(a,e).T
            lo,hi=p[:,0].min(),p[:,0].max()
            scale= min(116,203/max(1.77,-p[:,1].min()),(w-8)/(hi-lo))
            center=np.clip(0,hi-(w-6)/scale*.5,lo+(w-6)/scale*.5)
            im.paste(draw(f,a,w,h,scale,e,center), (i*w,row*h))
    allf=[evaluate(objects,n,t) for t in frames(n)]
    for i,a in enumerate([-90,180,-37]):
        im.paste(path(n,allf,a,412,200),(345+i*490,h*3))
    pen=ImageDraw.Draw(im)
    pen.text((24,h*3+32),n.upper(),font=font(30),fill=ink)
    pen.text((24,h*3+85),'blade tip',font=font(18),fill=(177,76,52))
    pen.text((24,h*3+112),'pelvis',font=font(18),fill=(20,98,138))
    im.save(folder+'/'+n+'.png')
def main(folder):
    import os
    os.makedirs(folder,exist_ok=True)
    hero=Image.new('RGB',(1800,550),paper)
    for i,a in enumerate([180,-90,0,-39]):
        hero.paste(draw(None,a,450,550,251,0,0,.061),(i*450,0))
    hero.save(folder+'/body.png')
    for n in ['roll','heavy','light','run','hurt','ready']:
        review(n,folder);print(n,flush=True)
if __name__=='__main__': main(sys.argv[1])
