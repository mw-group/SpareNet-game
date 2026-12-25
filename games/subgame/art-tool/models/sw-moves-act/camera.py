"""Unlit offline orthographic game preview of the actual glTF skin. No scene lights."""
from asset import *
from PIL import Image,ImageDraw,ImageFont
views={'side':(90,0),'front':(0,0),'rear':(147,10),'back':(180,0),'other':(-90,0)}
def project(az,el):
    dx=-yaw(az)@X
    dz=yaw(az)@pitch(-el)@Z
    d=yaw(az)@pitch(-el)@Y
    return np.stack([dx,-dz,d],1)
class Camera:
    def __init__(self,a):
        self.a=a
        self.tex=np.asarray(Image.open(io.BytesIO(a.jpeg)))
        self.F=np.r_[a.meshes[0]['F'],len(a.meshes[0]['P'])+a.meshes[1]['F']]
        self.uv=np.vstack([o['U'] for o in a.meshes])*self.tex.shape[0]-.5
    def world(self,f):return np.vstack([points(o,f) for o in self.a.meshes])
    def draw(self,img,pos,M,center,scale,tip=None):
        W,H=img.size
        vs=np.einsum("ij,jk->ik",pos,M)
        assert np.isfinite(vs).all() and np.abs(vs).max()<4
        vs[:,:2]*=scale;vs[:,:2]+=center
        F=self.F
        a,b,c=vs[F].transpose(1,0,2)
        x,y=np.ceil(np.minimum(np.minimum(a,b),c)[:,:2]).astype('i').T
        w,h=(np.floor(np.maximum(np.maximum(a,b),c)[:,:2]).astype('i').T-[x,y]+1)
        ns=w*h
        ids=np.repeat(np.arange(len(F),dtype='i'),ns)
        k=np.arange(len(ids))-(ns.cumsum()-ns)[ids]
        u=k%w[ids]+x[ids];v=k//w[ids]+y[ids]
        B=b-a;D=c-a
        det=B[:,0]*D[:,1]-B[:,1]*D[:,0]
        det[abs(det)<1.e-10]=1.e-10
        dx=u-a[ids,0];dy=v-a[ids,1]
        q=(dx*D[ids,1]-dy*D[ids,0])/det[ids]
        r=(dy*B[ids,0]-dx*B[ids,1])/det[ids]
        ok=(q>=-1e-7)&(r>=-1e-7)&(q+r<=1.0000001)&(u>=0)&(u<W)&(v>=0)&(v<H)
        u,v,q,r,ids=[i[ok] for i in (u,v,q,r,ids)]
        z=a[ids,2]+B[ids,2]*q+D[ids,2]*r
        x0,y0=u.min(),v.min(); w1=u.max()-x0+1; h1=v.max()-y0+1
        buf=np.full((h1,w1),-1.e3)
        np.maximum.at(buf,(v-y0,u-x0),z)
        hit=z>=buf[v-y0,u-x0]
        u,v,q,r,ids=[i[hit] for i in (u,v,q,r,ids)]
        uv=np.einsum('ij,ijk->ik',np.stack([1-q-r,q,r],1),self.uv[F[ids]])
        i,j=uv.astype('i').T; A,B=(uv-uv.astype('i')).T
        T=self.tex
        colors=mix(mix(T[j,i],T[j,i+1],A[:,None]),mix(T[j+1,i],T[j+1,i+1],A[:,None]),B[:,None])
        mat=np.zeros((h1,w1,4),'u1')
        mat[v-y0,u-x0,:3]=np.round(colors)
        mat[v-y0,u-x0,3]=255
        patch=Image.fromarray(mat)
        img.paste(patch,(x0,y0),patch)
def film(cam,poses,view,sz=162,ss=2,trace=True,trails=None):
    M=project(*views[view])
    n=len(poses)
    row=Image.new('RGB',(n*sz*ss,round(sz*1.03)*ss),(32,43,55))
    W,H=row.size;d=ImageDraw.Draw(row)
    pts=[cam.world(f) for f in poses]
    a=np.vstack(pts)@M
    mi,ma=a.min(0),a.max(0)
    sc=min(H*.92/(ma[1]-mi[1]),sz*ss*.97/max(np.ptp((p@M)[:,0]) for p in pts))
    floor=H*.94-sc*max(0,ma[1])
    d.line((0,floor,W,floor),(90,104,115),ss)
    for i,(p,f) in enumerate(zip(pts,poses)):
        xs=(p@M)[:,0]
        cen=(i+.5)*W/n-sc*np.clip(0,xs.max()-W*.49/n/sc,xs.min()+W*.49/n/sc)
        if trace:
            trail=[((tip@M)[:2]*sc+[cen,floor]).tolist() for tip in trails[i]] if trails else [((t.tip()@M)[:2]*sc+[cen,floor]).tolist() for t in poses[max(0,i-2):i+1]]
            if len(trail)>1:d.line([tuple(u) for u in trail],(145,98,65),ss)
            x,y=trail[-1];d.ellipse((x-1.9*ss,y-1.9*ss,x+1.9*ss,y+1.9*ss),fill=(255,191,84))
        cam.draw(row,p,M,(cen,floor),sc)
    return row.resize((W//ss,H//ss),Image.Resampling.LANCZOS)
def review(a,folder,src=None,names=None,sz=170):
    os.makedirs('tmp/'+folder,exist_ok=True)
    cam=Camera(a);src=src or a.pose
    for n in names or a.clips:
        end=a.clips[n][0][-1] if n in a.clips else lengths[n]
        fs=[src(n,t) for t in np.linspace(0,end,12)]
        trails=[[src(n,z).tip() for z in np.linspace(max(0,t-end/11),t,11)] for t in np.linspace(0,end,12)] if n in a.clips else None
        rows=[film(cam,fs,v,sz,trails=trails) for v in ('side','front','rear')]
        w,h=rows[0].size
        grid=Image.new('RGB',(w,h*3))
        for i,j in enumerate(rows):grid.paste(j,(0,h*i))
        grid.save('tmp/'+folder+'/'+n+'.png',compress_level=2)
        print(n,flush=True)
if __name__=='__main__':
    review(Asset(),'reference',sz=146)
