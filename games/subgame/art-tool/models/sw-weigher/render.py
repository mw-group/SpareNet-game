"""Supersampled, unlit parallel projection of the same indexed triangles and atlas as in the game."""
from preview import *
import paint
from PIL import Image
def ras(P,F,U,img,az=0,el=0,w=440,h=580,s=200,background=201,center=None,ss=2):
    R=pitch(-el)@yaw(az)
    xyz=P@R.T
    if center is None:
        x,y,z=(xyz.max(0)+xyz.min(0))*.5
    else:x,y,z=R@center
    A=(xyz[:,[0,2]]-[x,z])*(-s*ss)+[w*ss/2-.5,h*ss/2-.5]
    X,Y=A[F].transpose(2,1,0)
    a,b,c=X;d,e,f=Y
    det=(a-c)*(e-f)-(b-c)*(d-f)
    lo=np.maximum(np.ceil(A[F].min(1)).astype(int),[0,0])
    hi=np.minimum(np.floor(A[F].max(1)).astype(int)+1,[w*ss,h*ss])
    W,H=(hi-lo).T
    valid=(W>0)&(H>0)&(np.abs(det)>1e-6)
    order=np.flatnonzero(valid)
    pixels=(H*W)[order]
    if pixels.sum()==0:return Image.new('L',(w,h),background)
    cols=np.full(h*w*ss*ss,background,dtype=np.uint8)
    depth=np.full(len(cols),-1.e5)
    for ids in np.array_split(order,1+int(pixels.sum()/500000)):
        sizes=W[ids]*H[ids]
        t=np.repeat(ids,sizes)
        k=np.arange(len(t))-np.repeat(np.cumsum(sizes)-sizes,sizes)
        xx=k%W[t]+lo[t,0];yy=k//W[t]+lo[t,1]
        p=xx-c[t];q=yy-f[t]
        L=(p*(e[t]-f[t])-q*(b[t]-c[t]))/det[t]
        M=(q*(a[t]-c[t])-p*(d[t]-f[t]))/det[t]
        mask=(L>=-1.e-7)&(M>=-1.e-7)&(L+M<=1.0000001)
        t=t[mask];L=L[mask];M=M[mask]
        ssq=np.stack([L,M,1-L-M],axis=1)
        D=(xyz[F[t],1]*ssq).sum(1)
        pix=(yy[mask]*w*ss+xx[mask])
        np.maximum.at(depth,pix,D)
        use=D>=depth[pix]
        u,v=(np.einsum('ijk,ij->ik',U[t[use]],ssq[use])*1024-.5).T
        cols[pix[use]]=paint.sample(img,u,v)
    return Image.fromarray(cols.reshape(h*ss,w*ss)).resize((w,h),Image.Resampling.LANCZOS)
def prepare():
    meshes=[body(),beam()]
    atlas=paint.pack({k:v for m in meshes for k,v in m.zones.items()})
    img=paint.paint(atlas,meshes[0],[np.asarray(Image.open(k+'.png').convert('L'),float) for k in ('wool','visage','concept')])
    data=[meshdata(m) for m in meshes]
    P,F,K=merge(data)
    U=np.array([paint.uvs(atlas,k,q) for p,f,uvs,keys,w in data for k,q in zip(keys,uvs)])
    return P,F,U,img.astype(float),K,np.vstack([d[-1] for d in data])
def grid(images,n,name):
    w=max(i.width for i in images);h=max(i.height for i in images)
    a=Image.new('L',(w*n,h*ceil(len(images)/n)),200)
    for j,i in enumerate(images):a.paste(i,(j%n*w,j//n*h))
    a.save('tmp/'+name+'.png')
if __name__=='__main__':
    P,F,U,img,K,W=prepare()
    grid([ras(P,F,U,img,a,4,740,520,182,background=b) for a,b in [(0,219),(45,174),(90,224),(135,185),(180,210),(-30,28)]],2,'turn')
    grid([ras(P,F,U,img,a,3,550,570,938,center=[0,.684,2.248]) for a in (0,42,90)],3,'head')
