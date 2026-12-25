"""Unlit orthographic review camera. Barycentric UV interpolation and a depth buffer."""
from stage import *
from PIL import Image,ImageDraw,ImageFont
def camera(deg,tilt=0):
    return np.stack([yaw(deg)@X,yaw(deg)@pitch(tilt)@Z,yaw(deg)@pitch(tilt)@-Y],axis=1)
class Viewer:
    def __init__(self,gl):
        self.gl=gl
        self.tex=np.array(Image.open(io.BytesIO(gl.image)).convert('RGB'))
        self.F=np.vstack([gl.meshes[0]['F'],gl.meshes[1]['F']+len(gl.meshes[0]['P'])])
        self.U=np.vstack([a['U'] for a in gl.meshes])[self.F]*self.tex.shape[0]-.5
    def skin(self,f):
        return np.vstack([points(a,f) for a in self.gl.meshes])
    def draw(self,ps,w,h,scale,bg=(32,41,51),ss=2,base=12,cx=0):
        scale*=ss;w*=ss;h*=ss
        p=ps*[scale,-scale,1]+[w/2-cx*scale,h-base*ss,0]
        tri=p[self.F]; a,b,c=tri.transpose(1,0,2)
        e=a-c;d=b-c
        det=e[:,0]*d[:,1]-e[:,1]*d[:,0]
        lo=np.maximum(np.ceil(tri[:,:,:2].min(1)).astype(int),0)
        hi=np.minimum(np.floor(tri[:,:,:2].max(1)).astype(int),[w-1,h-1])
        nx,ny=np.maximum(0,hi-lo+1).T
        counts=nx*ny*(abs(det)>1e-6)
        t=np.repeat(np.arange(len(counts)),counts)
        j=np.arange(len(t))-(np.cumsum(counts)-counts)[t]
        x=lo[t,0]+j%nx[t];y=lo[t,1]+j//nx[t]
        dx=x-c[t,0];dy=y-c[t,1]
        u=(dx*d[t,1]-dy*d[t,0])/det[t];q=(dy*e[t,0]-dx*e[t,1])/det[t]
        ok=(u>=0)&(q>=0)&(u+q<=1)
        t,u,q,xy=t[ok],u[ok],q[ok],(y*w+x)[ok]
        depth=u*e[t,2]+q*d[t,2]+c[t,2]
        buf=np.full(w*h,-1e6)
        np.maximum.at(buf,xy,depth)
        ok=buf[xy]==depth
        t,u,q,xy=t[ok],u[ok,None],q[ok,None],xy[ok]
        uv=self.U[t,0]*u+self.U[t,1]*q+self.U[t,2]*(1-u-q)
        ij=np.floor(uv).astype(int)
        r,s=(uv-ij).T[:,:,None];i,j=ij.T
        col=mix(mix(self.tex[j,i],self.tex[j,i+1],r),mix(self.tex[j+1,i],self.tex[j+1,i+1],r),s)
        out=np.zeros((h*w,3),np.uint8);out[:]=bg;out[xy]=np.clip(col,0,255)
        return Image.fromarray(out.reshape(h,w,3)).resize((w//ss,h//ss),Image.Resampling.LANCZOS)
def strip(V,fs,deg,w=154,h=206,ss=2,tilt=0,paths=None):
    imgs=[V.skin(f)@camera(deg,tilt) for f in fs]
    span=max(np.ptp(p[:,0]) for p in imgs)
    scale=min((w-8)/span,(h-19)/max(p[:,1].max() for p in imgs))
    row=Image.new('RGB',(w*len(fs),h))
    for i,p in enumerate(imgs):
        x=np.clip(0.,p[:,0].max()-(w*.5-3)/scale,p[:,0].min()+(w*.5-3)/scale)
        row.paste(V.draw(p,w,h,scale,ss=ss,cx=x,bg=(32+i%2*3,41+i%2*3,51+i%2*3)),(i*w,0))
        if paths:
            path=paths[i]@camera(deg,tilt)
            track=[((.5+i)*w+(q[0]-x)*scale,h-12-q[1]*scale) for q in path]
            d=ImageDraw.Draw(row)
            for j,((px,py),(qx,qy)) in enumerate(zip(track,track[1:])):
                if i*w<px<(i+1)*w and i*w<qx<(i+1)*w:
                    d.line((px,py,qx,qy),fill=tuple(np.round(mix(v(64,72,83),v(238,157,105),(j+1)/len(track))).astype(int)))
            px,py=track[-1];d.ellipse((px-1,py-1,px+1,py+1),(255,190,116))
    return row
def stack(rows):
    img=Image.new('RGB',(rows[0].width,sum(row.height for row in rows)))
    y=0
    for row in rows:
        img.paste(row,(0,y));y+=row.height
    return img
if __name__=='__main__':
    if 'accepted' in sys.argv:
        gl=loadfile();V=Viewer(gl)
        stack([strip(V,[gl.pose(n,t) for t in np.linspace(0,ts[-1],12)],-69 if n!='heavy' else -93,140,187) for n,(ts,ch) in gl.clips.items()]).save('tmp/accepted.png')
def review(label,file=None):
    from motion import pose,lengths
    gl=loadfile(file) if file else loadfile()
    V=Viewer(gl)
    for i,(n,m) in enumerate(lengths.items()):
        fs=[gl.pose(n,t) if file else pose(n,t) for t in np.linspace(0,m,12)]
        for f in fs:
            for j in bones:
                if j not in f.d:f.attached(j)
        paths=[np.array([gl.pose(n,u).tip() for u in np.linspace(max(0,t-2.5),t,13)]) for t in np.linspace(0,m,12)] if file else None
        stack([strip(V,fs,a,163,211,2,t,paths) for a,t in [(-90,0),(180,0),(-38,4)]]).save('tmp/%s%02d.png'%(label,i))
if __name__=='__main__' and 'accepted' not in sys.argv:review(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else None)
