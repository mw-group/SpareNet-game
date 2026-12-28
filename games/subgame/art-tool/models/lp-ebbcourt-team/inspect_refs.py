from source import *
from PIL import Image
import io
def preview(a,angle=0,H=512,W=260,y0=.9,scale=1.88):
    x=a.arr('POSITION').astype(float)
    tri=a.arr('idx').reshape(-1,3)
    c=np.cos(angle);s=np.sin(angle)
    xyz=x@np.array([[c,0,s],[0,-1,0],[-s,0,c]])*H/scale+[W*.5,H*(.5+y0/scale),0]
    im=np.full((H,W,3),234,np.uint8);z=np.full((H,W),-1e6)
    old='COLOR_0' in a.mesh['attributes']
    if old: uv=srgb(a.arr('COLOR_0')[:,:3])*255
    else: uv=a.arr('TEXCOORD_0')*1024;tex=np.array(Image.open(io.BytesIO(a.image())))
    q=xyz[tri];mx=np.maximum(0,np.ceil(q.min(1)[:,:2]).astype(int));mx2=np.minimum([W,H],np.ceil(q.max(1)[:,:2]).astype(int));D=q[:,1:]-q[:,:1];det=D[:,0,0]*D[:,1,1]-D[:,1,0]*D[:,0,1]
    for k in np.flatnonzero(((mx2>mx).all(1)) & (np.abs(det)>.00001)):
        (i,j),(l,m)=mx[k],mx2[k];b,d=D[k];r=q[k,0];u,v=np.ogrid[j:m,i:l];u=u-r[1];v=v-r[0];h=(v*d[1]-u*d[0])/det[k];w=(b[0]*u-b[1]*v)/det[k]
        dep=r[2]+h*b[2]+w*d[2];g=(h>=0)&(w>=0)&(h+w<=1)&(dep>z[j:m,i:l])
        if not g.any(): continue
        z[j:m,i:l][g]=dep[g];A,B,C=uv[tri[k]];f=A+(B-A)*h[g,None]+(C-A)*w[g,None]
        if old: im[j:m,i:l][g]=f.clip(0,255)
        else: im[j:m,i:l][g]=tex[tuple(f.astype(int).clip(0,1023).T[::-1])]
    return im
if __name__=='__main__':
    for fam,n in ((path_b,'old'),(path_a,'new')):
        pics=[np.hstack([preview(Glb(fam(i)),j,H=540,W=220) for j in [0,np.pi]]) for i in range(6)]
        Image.fromarray(np.vstack([np.hstack(pics[:3]),np.hstack(pics[3:])])).save('tmp/'+n+'.png')
