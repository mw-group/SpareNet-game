"""CPU flat sampler, for checking the actual skin matrices and baked sRGB atlas."""
import numpy as np
from motion import *
def rigged(mesh,rects):
    xyz=np.column_stack([mesh.xyz,np.ones(len(mesh.xyz))])
    W=np.zeros((len(mesh.xyz),len(bind)))
    for i,w in enumerate(mesh.weights):
        for n,a in w.items():W[i,list(bind).index(n)]=a
    uv=[];idx=[]
    for n,f,coords in mesh.faces:
        x,y,w,h=rects[n]
        uv.append(np.array(coords)*[w,h]+[x,y])
        idx.append(f)
    return xyz,W,np.array(idx),np.array(uv)
def skin(data,pose):
    x,w,f,uv=data
    tr=w@deform(pose).reshape(len(bind),12)
    return np.einsum('ijk,ik->ij',tr.reshape(-1,3,4),x)
def eyes(deg,elev):return np.array([X,Z,-Y])@rx(elev)@rz(-deg)
def flat(points,fs,uv,tex,sz,deg=0,elev=0,center=None,ppm=None,bg=145,aa=2,return_mask=False):
    # A direct unlit render, with bilinear taps in the delivered colour map.
    W,H=sz;W*=aa;H*=aa
    Q=eyes(deg,elev)
    p=points@Q.T
    if center is None:
        ctr=(p.min(0)+p.max(0))*.5
    else:ctr=Q@center
    if ppm is None:ppm=.9*min(np.array(sz)/np.ptp(p[:,:2],axis=0))
    p=(p-ctr)*[ppm*aa,-ppm*aa,ppm*aa]+[W/2,H/2,0]
    tri=p[fs]
    a,b,c=tri.transpose(1,0,2)
    l=np.maximum(0,np.ceil(tri[:,:,:2].min(1)).astype(int))
    h=np.minimum([W,H],np.floor(tri[:,:,:2].max(1)).astype(int)+1)
    dx,dy=np.maximum(h-l,0).T
    tx,ty,tz=(b-a).T;sx,sy,ss=(c-a).T
    det=tx*sy-ty*sx
    count=dx*dy*(det<-.00001)
    ii=np.repeat(np.arange(len(count)),count)
    local=np.arange(len(ii))-(np.cumsum(count)-count)[ii]
    x=local%dx[ii]+l[ii,0];y=local//dx[ii]+l[ii,1]
    u=x-a[ii,0];v=y-a[ii,1]
    b1=(u*sy[ii]-v*sx[ii])/det[ii];b2=(v*tx[ii]-u*ty[ii])/det[ii]
    mask=(b1>=-1e-7)&(b2>=-1e-7)&(b1+b2<=1.0000001)
    cell=y[mask]*W+x[mask];i=ii[mask];b1=b1[mask];b2=b2[mask]
    depth=a[i,2]+b1*tz[i]+b2*ss[i]
    buff=np.full(W*H,-np.inf)
    np.maximum.at(buff,cell,depth)
    hit=depth==buff[cell]
    pix=cell[hit];i=i[hit];b1=b1[hit];b2=b2[hit]
    rgb=np.full((H*W,),bg,dtype=np.uint8)
    if tex is None:
        normals=np.cross(b-a,c-a);normals[:,1]*=-1
        normals/=np.maximum(1e-9,np.linalg.norm(normals,axis=1)[:,None])
        rgb[pix]=np.clip(85+normals[i]@[55,98,-75],10,230)
    else:
        q=uv[i,0]*(1-b1-b2)[:,None]+uv[i,1]*b1[:,None]+uv[i,2]*b2[:,None]-.5
        u,v=q.T;j=u.astype(int);k=v.astype(int)
        d=u-j;e=v-k
        rgb[pix]=(tex[k,j]*(1-d)+tex[k,j+1]*d)*(1-e)+(tex[k+1,j]*(1-d)+tex[k+1,j+1]*d)*e
    rgb=rgb.reshape(H,W)
    def down(a):return a.reshape(H//aa,aa,W//aa,aa).mean((1,3)).round().astype(np.uint8)
    if return_mask:return down(rgb),down(np.isfinite(buff.reshape(H,W))*255)
    return down(rgb)
def join(items):
    return (np.vstack([i[0] for i in items]),np.vstack([i[1] for i in items]),np.vstack([i[2]+sum(len(j[0]) for j in items[:k]) for k,i in enumerate(items)]),np.vstack([i[3] for i in items]))
def layout(meshes):
    from paint import pack
    rects=pack(meshes)
    return join([rigged(m,rects) for m in meshes]),rects
def gallery(d,tex,name='tmp/look.png'):
    from PIL import Image
    w,h=470,580
    both=[]
    for n,angles in [('towers',[0,46,91,147,180]),('spreads',[0,32,90,145,180]),('crouches',[0,42,90,135,180])]:
        P=skin(d,pose(n))
        print(n,np.round([P.min(0),P.max(0)],3))
        both.append(np.hstack([flat(P,d[2],d[3],tex,(w,h if n=='towers' else 320),a,5 if n!='crouches' else 17,bg=[110,24,138,170,87][j]) for j,a in enumerate(angles)]))
    Image.fromarray(np.vstack(both)).save(name)
if __name__=='__main__':
    import casting,sys
    meshes=casting.model()
    data,rects=layout(meshes)
    atlas=None
    if 'clay' not in sys.argv:
        from paint import paint
        atlas=paint(meshes,rects)
        from PIL import Image
        Image.fromarray(atlas).save('tmp/wash.png')
    gallery(data,atlas)
