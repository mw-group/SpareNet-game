from asset import *
import io
from PIL import Image,ImageDraw,ImageFont
def texim(file):return np.array(Image.open(io.BytesIO(file.jpg)).convert('RGB'))
tex=texim(body);rock=texim(slab)
def raster(P,F,U,T,w,h):
    A,B,D=P[F].transpose(1,0,2)
    i,j,k,l=np.ceil(P[F,:2].min(1)).astype(int).T.tolist()+np.floor(P[F,:2].max(1)).astype(int).T.tolist()
    i,j,k,l=np.array([i,j,k,l])
    dx=(k+1-i).clip(min=0);dy=(l+1-j).clip(min=0)
    count=dx*dy
    a=np.repeat(np.arange(len(A)),count)
    ix=np.arange(len(a))-(np.cumsum(count)-count)[a]
    x=i[a]+ix%dx[a];y=j[a]+ix//dx[a]
    e=(B-A);g=(D-A)
    den=(e[:,0]*g[:,1]-e[:,1]*g[:,0])[a]
    u=x-A[a,0];r=y-A[a,1]
    den[abs(den)<1e-11]=1e-11
    q=(u*g[a,1]-r*g[a,0])/den
    p=(r*e[a,0]-u*e[a,1])/den
    ok=(q>=0)&(p>=0)&(q+p<=1)&(x>=0)&(x<w)&(y>=0)&(y<h)
    a=a[ok];p=p[ok];q=q[ok];y=y[ok];x=x[ok]
    z=A[a,2]+q*e[a,2]+p*g[a,2]
    dst=np.full((h,w),-10000.)
    np.maximum.at(dst,(y,x),z)
    mask=z==dst[y,x];a=a[mask];q=q[mask];p=p[mask]
    uv=np.einsum('ijk,ij->ik',U[F[a]],np.stack([1-p-q,q,p],1))
    rgb=T[(uv[:,1]*T.shape[0]).astype(int)%T.shape[0],(uv[:,0]*T.shape[1]).astype(int)%T.shape[1]]
    out=np.zeros((h,w,3),np.uint8)
    out[y[mask],x[mask]]=rgb
    return dst,out
def camera(az,el=0):
    return (yaw(az)@pitch(-el)@np.column_stack((-X,-Z,Y)))
def render(f,az=90,el=4,w=280,h=240,sc=105,cz=0.87,cx=0,parts=[man,sword,stone],aa=1):
    w*=aa;h*=aa
    out=np.full((h,w,3),[34,46,57],np.uint8)
    depth=np.full((h,w),-10000.)
    mat=camera(az,el)
    for m in parts:
        p=points(m,f)@mat
        p[:,:2]=(p[:,:2]+[-cx,cz])*aa*sc+[w*.5,h*.5]
        z,col=raster(p,m['F'],m['U'],rock if m is stone else tex,w,h)
        use=z>depth;depth[use]=z[use];out[use]=col[use]
    return Image.fromarray(out).resize((w//aa,h//aa),Image.Resampling.LANCZOS)
def reference():
    b=File('refs/sw-body.glb')
    sheet=Image.new('RGB',(1620,7*210))
    for k,(n,(ts,d)) in enumerate(b.clips.items()):
        for j,t in enumerate(np.linspace(0,ts[-1],9)):
            f=b.pose(n,t);f.d.update({i:(O,I) for i in list(bones)[-4:]})
            sheet.paste(render(f,58,10,180,210,78,.98,0,[man,sword],2),(180*j,k*210))
    for j,az in enumerate(range(0,360,40)):sheet.paste(render(guard,az,7,180,210,91,.88,0,aa=2),(180*j,1260))
    sheet.save('tmp/refs.png')
if __name__=='__main__':reference()
