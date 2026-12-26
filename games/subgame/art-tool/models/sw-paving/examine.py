import numpy as np
from form import *
def collision(m,n=None,va=None,vb=None,report=False):
    if va is None:va=m.v
    if vb is None:vb=n.v if n else va
    if n is None:n=m
    edges=np.unique(np.sort(np.vstack([m.f[:,[0,1]],m.f[:,[1,2]],m.f[:,[2,0]]]),1),axis=0)
    E=va[edges];F=vb[n.f]
    a,b=E.min(1),E.max(1); c,d=F.min(1),F.max(1)
    hits=[]
    for h in range(0,len(E),250):
        mask=True
        for col in range(3):
            mask=mask&(a[h:h+250,None,col]<=d[:,col])&(b[h:h+250,None,col]>=c[:,col])
        i,j=np.nonzero(mask);i+=h
        if n is m:
            use=~(edges[i,:,None]==n.f[j,None,:]).any(axis=(1,2))
            i,j=i[use],j[use]
        x,y,z=F[j].transpose(1,0,2);p,q=E[i].transpose(1,0,2)
        det=np.stack((x-y,x-z,q-p),axis=2)
        use=abs(np.linalg.det(det))>1e-7
        u,v,t=np.linalg.solve(det[use],(x-p)[use,:,None])[:,:,0].T
        k=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1.000001)&(t>=-1e-6)&(t<=1.000001)
        for l,r in zip(i[use][k],j[use][k]):hits.append((edges[l],n.f[r],n.zone[r]))
    if report:
        print(len(hits),'hits')
        for i,j,zone in hits[:30]:print(zone,i,j,va[i].mean(0).round().astype(int),vb[j].mean(0).round().astype(int))
    return hits

def sample(img,x,y):
    x=np.clip(x,0,img.shape[1]-1.01);y=np.clip(y,0,img.shape[0]-1.01)
    a,b=x.astype(int),y.astype(int)
    return mix(mix(img[b,a],img[b,a+1],x-a),mix(img[b+1,a],img[b+1,a+1],x-a),y-b)
def raster(T,w,h,at):
    ids=[];coord=[]
    for i,tri in enumerate(T):
        x,y=np.maximum(0,np.ceil(tri.min(0)).astype(int))
        X,Y=np.minimum([w,h],np.floor(tri.max(0)).astype(int)+1)
        if X<=x or Y<=y:continue
        (a,b),(c,d),(e,f)=tri
        m=c-a;n=d-b;p=e-a;q=f-b;det=m*q-n*p
        if abs(det)<1e-9:continue
        u=np.arange(x,X)-a;v=np.arange(y,Y)[:,None]-b
        j=(u*q-v*p)/det;k=(v*m-u*n)/det
        r,l=np.nonzero((j>=-1e-6)&(k>=-1e-6)&(j+k<=1.000001))
        B=j[r,l,None];C=k[r,l,None]
        ids.append((r+y)*w+l+x);coord.append(at[i,0]*(1-B-C)+at[i,1]*B+at[i,2]*C)
    return np.concatenate(ids),np.concatenate(coord)
def view(ms,angle=0,elev=0,wh=(500,565),zoom=None,bg=144,tex=None,aa=1,center=None,grey=False,ground=False):
    from PIL import Image
    w,h=wh[0]*aa,wh[1]*aa
    mat=pitch(elev)@yaw(-angle)
    T=np.vstack([p[m.f] for m,p in ms])@mat.T
    U=np.vstack([m.uv for m,p in ms])
    pos=T[:,:,[0,2]]*[1,-1]
    diff=pos.max((0,1))-pos.min((0,1))
    scale=aa*zoom if zoom else .9*min(w/diff[0],h/diff[1])
    origin=(pos.min((0,1))+diff*.5) if center is None else (mat@center)[[0,2]]*[1,-1]
    S=(pos-origin)*scale+[(w-1)*.5,(h-1)*.5]
    n=np.cross(T[:,2]-T[:,0],T[:,1]-T[:,0])
    n=n/np.linalg.norm(n,axis=1)[:,None]
    visible=n[:,1]>0
    attr=np.concatenate([T[:,:,1:2],U,np.tile(n[:,None,:],(1,3,1))],2)
    ids,A=raster(S[visible],w,h,attr[visible])
    buf=np.full(w*h,-1e6)
    np.maximum.at(buf,ids,A[:,0]);keep=A[:,0]>=buf[ids]
    ids=ids[keep];A=A[keep]
    if ground:
        sel=A[:,0]>=0;ids=ids[sel];A=A[sel]
    pixels=np.full(w*h,bg,float)
    if grey:pixels[ids]=10
    elif tex is None:pixels[ids]=np.clip(96+A[:,3:]@V(-53,49,97),32,245)
    else:pixels[ids]=sample(tex,A[:,1]-.5,A[:,2]-.5)
    return Image.fromarray(pixels.reshape(h,w).clip(0,255).astype('uint8')).resize(wh,Image.Resampling.LANCZOS)
def preview(tex=None):
    from PIL import Image
    b,s=body(),stone()
    im=Image.new('L',(1600,1000))
    for i,a in enumerate([0,45,90,135,180,225,270,325]):
        ms=[(b,b.v)]+([] if i==5 else [(s,s.v)])
        im.paste(view(ms,a,6 if i!=5 else 40,(400,500),bg=110 if i<4 else 190,tex=tex,aa=2),((i%4)*400,(i//4)*500))
    im.save('tmp/turn.png')
if __name__=='__main__':
    b,s=body(),stone()
    for m,n in [(b,None),(b,s),(s,b)]:collision(m,n,report=True)
    preview()
