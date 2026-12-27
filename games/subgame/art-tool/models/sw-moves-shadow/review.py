from asset import *
import io
from PIL import Image,ImageDraw,ImageFont
atlas=np.asarray(Image.open(io.BytesIO(src.jpeg)).convert('RGB'))
def render(model,f,sz=(220,340),az=0,el=3,ppm=166,c=(0,.04,.91),black=False):
    w,h=sz
    eye=yaw(az)@pitch(-el)
    pts=[];tri=[];uv=[];off=0
    for i,(_,_,_,F,U) in enumerate(model.meshes):
        pts.append(np.einsum('ij,jk->ik',model.deform(f,i)-c,eye))
        tri.append(F+off);off+=len(U);uv.append(U)
    P=np.concatenate(pts)
    V=np.stack([w*.5-ppm*P[:,0],h*.5-ppm*P[:,2],P[:,1]],1)
    T=np.concatenate(tri); U=np.concatenate(uv)
    pts=V[T,:2]
    lo=pts.min(1).clip((0,0),(w,h)).astype(int)
    hi=pts.max(1).clip((0,0),(w,h)).astype(int)
    dx,dy=(hi-lo+1).T
    N=dx*dy
    ids=np.repeat(np.arange(len(T)),N)
    idx=np.arange(len(ids))-np.repeat(N.cumsum()-N,N)
    x=lo[ids,0]+idx%dx[ids]; y=lo[ids,1]+idx//dx[ids]
    a,b,c=pts.transpose(1,0,2)
    r,s=(a-c).T; t,u=(b-c).T
    det=r*u-s*t
    X=x+.5-c[ids,0];Y=y+.5-c[ids,1]
    inv=1/np.where(abs(det)<1e-11,1e-11,det)[ids]
    A=(X*u[ids]-Y*t[ids])*inv; B=(Y*r[ids]-X*s[ids])*inv
    good=(A>=0)&(B>=0)&(A+B<=1)&(x<w)&(y<h)
    pix=(y[good]*w+x[good])
    out=np.full((h*w,3),255,np.uint8)
    if black:out[pix]=0
    else:
        M=T[ids[good]]; weights=np.stack([A[good],B[good],1-A[good]-B[good]],1)
        z=(V[M,2]*weights).sum(1)
        zb=np.full(h*w,-100.)
        np.maximum.at(zb,pix,z)
        use=z==zb[pix]
        uv=np.einsum('ij,ijk->ik',weights[use],U[M[use]])
        tx,ty=np.clip(uv*1024,0,1023).astype(int).T
        out[pix[use]]=atlas[ty,tx]
    return Image.fromarray(out.reshape(h,w,3))
def strips(model,actions,fn,az=0,W=200,H=310,S=148,el=3,black=False):
    sheet=Image.new('RGB',(12*W,H*len(actions)),'white')
    for j,n in enumerate(actions):
        T=model.clips[n][0][-1]
        for i,t in enumerate(np.linspace(0,T,12)):
            f=model.pose(n,t)
            centre=(0,.28 if n.startswith('asks') else .13,.91)
            a=render(model,f,(W,H),az,el,S,centre,black=black)
            sheet.paste(a,(W*i,H*j))
    sheet.save(fn)
    sheet.thumbnail((2000,1800));sheet.save(fn[:-4]+'-sm.png')
if __name__=='__main__':
    if sys.argv[1]=='ref':
        strips(src,src.clips,'tmp/ref.png',-56,190,234,94,6)
    else:
        clothbones();model=Model(out)
        for az,el,label in [(90,2,'side'),(0,2,'front'),(147,12,'rear')]:
            strips(model,model.clips,'tmp/'+sys.argv[1]+label+'.png',az,310,344,166,el)
