"""Supersampled unlit software proof camera for checking the game data."""
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from paint import at
def view(P,F,UV,tex,w,h,az=0,elev=0,scale=None,bg=(179,175,170),ss=2,focus=None,dist=None):
    az,elev=np.radians([az,elev]);c,s=np.cos(az),np.sin(az);u,v=np.cos(elev),np.sin(elev)
    mat=np.array([[c,s,0],[s*v,-c*v,-u],[s*u,-c*u,v]])
    p=(P-(np.array(focus) if focus is not None else np.zeros(3)))@mat.T
    if dist is not None:
        p[:,2]=1/(dist-p[:,2]);p[:,:2]*=p[:,2:]*dist
    lo,hi=p[:,:2].min(0),p[:,:2].max(0)
    if not scale:scale=.925*min(w/(hi[0]-lo[0]),h/(hi[1]-lo[1]))
    center=(lo+hi)*.5 if focus is None else np.zeros(2)
    p[:,:2]=((p[:,:2]-center)*scale+[w*.5,h*.5])*ss-.5
    q=p[F];a,b,c=q.transpose(1,0,2)
    flat=(a[:,0]-c[:,0])*(b[:,1]-c[:,1])-(a[:,1]-c[:,1])*(b[:,0]-c[:,0])
    dep=np.full((h*ss,w*ss),-1e9);uv=np.zeros((h*ss,w*ss,2))
    aa=np.maximum(0,np.ceil(q[:,:,:2].min(1))).astype(int)
    bb=np.minimum([w*ss-1,h*ss-1],np.floor(q[:,:,:2].max(1))).astype(int)
    ixs=np.where(((bb>=aa).all(1))&(flat<-.0000001))[0]
    for i in ixs:
        x0,y0=aa[i];x1,y1=bb[i]
        X,Y,Z=q[i].T
        dx=np.arange(x0,x1+1)[None]-X[2];dy=np.arange(y0,y1+1)[:,None]-Y[2]
        r=(dx*(Y[1]-Y[2])-dy*(X[1]-X[2]))/flat[i]
        t=(dy*(X[0]-X[2])-dx*(Y[0]-Y[2]))/flat[i]
        zz=(Z[0]-Z[2])*r+(Z[1]-Z[2])*t+Z[2]
        yy,xx=np.nonzero((r>=-1e-7)&(t>=-1e-7)&(r+t<=1.0000001)&(zz>dep[y0:y1+1,x0:x1+1]))
        if not len(yy):continue
        a1=r[yy,xx];a2=t[yy,xx];wt=np.stack([a1,a2,1-a1-a2],axis=1)
        if dist is not None:wt=wt*Z/zz[yy,xx,None]
        dep[yy+y0,xx+x0]=zz[yy,xx]
        uv[yy+y0,xx+x0]=wt@UV[i]
    ok=dep>-1e6
    tx,ty=(uv[ok]*1024-.5).T
    rgb=np.full((h*ss,w*ss,3),bg,'uint8')
    for i in range(3):rgb[:,:,i][ok]=at(tex[:,:,i].astype(float),tx,ty)
    return Image.fromarray(rgb).resize((w,h),Image.Resampling.LANCZOS)
def proof(m,tex,P=None):
    if P is None:P=m['P']
    t=np.array(Image.open(tex).convert('RGB'))[::-1]
    img=Image.new('RGB',(2000,830))
    for i,alpha in enumerate([0,-90,180,-37]):
        img.paste(view(P,m['F'],m['UV'],t,500,830,alpha,3,bg=(150,148,145) if i<3 else (24,23,21)),(500*i,0))
    img.save('tmp/front.jpg',quality=97)
if __name__=='__main__':proof(np.load('tmp/body.npz'),'tmp/test.jpg')
