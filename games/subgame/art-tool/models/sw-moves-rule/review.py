from archive import *
from PIL import Image,ImageDraw,ImageFont
import io
# Orthographic z buffer, unlit original JPEGs. Scan each triangle in horizontal spans.
def raster(bg,P,F,uv,tex,z):
    A,B,D=P[F].transpose(1,0,2)
    u,v=(B-A).T[:2];r,s=(D-A).T[:2]
    det=u*s-v*r
    lo=np.maximum(0,np.ceil(np.minimum.reduce([A[:,1],B[:,1],D[:,1]]))).astype(int)
    hi=np.minimum(len(bg)-1,np.floor(np.maximum.reduce([A[:,1],B[:,1],D[:,1]]))).astype(int)
    sizes=np.maximum(0,1+hi-lo)*(abs(det)>1e-9)
    i=np.repeat(np.arange(len(F)),sizes)
    y=lo[i]+np.arange(len(i))-(sizes.cumsum()-sizes)[i]
    x0=np.full(len(i),1e9);x1=-x0
    for a,b in [(A,B),(B,D),(D,A)]:
        t=(y-a[i,1])/(b[i,1]-a[i,1]+1e-15)
        ok=(t>=-1e-7)&(t<=1.0000001)
        x=a[i,0]+t*(b[i,0]-a[i,0])
        x0[ok]=np.minimum(x0[ok],x[ok]);x1[ok]=np.maximum(x1[ok],x[ok])
    l=np.ceil(np.maximum(0,x0)).astype(int)
    sizes=np.maximum(0,1+np.minimum(bg.shape[1]-1,np.floor(x1)).astype(int)-l)
    j=np.repeat(np.arange(len(i)),sizes)
    x=l[j]+np.arange(len(j))-(sizes.cumsum()-sizes)[j]
    y,i=y[j],i[j]
    dx=x-A[i,0];dy=y-A[i,1]
    q=(dx*s[i]-dy*r[i])/det[i];w=(dy*u[i]-dx*v[i])/det[i]
    zz=(1-q-w)*A[i,2]+q*B[i,2]+w*D[i,2]
    np.maximum.at(z,(y,x),zz)
    o=zz>=z[y,x]
    i,q,w=i[o],q[o,None],w[o,None]
    a,b,c=uv[F[i]].transpose(1,0,2)
    ij=np.floor((a*(1-q-w)+b*q+c*w)*tex.shape[1::-1]).astype(int)
    bg[y[o],x[o]]=tex[ij[:,1]%len(tex),ij[:,0]%tex.shape[1]]
def basis(az,el=0):
    a=radians(az);e=radians(el)
    return np.array([[cos(a),sin(a),0],[sin(a)*sin(e),-cos(a)*sin(e),-cos(e)],[sin(a)*cos(e),-cos(a)*cos(e),sin(e)]])
class Preview:
    def __init__(self,r):
        self.r=r;self.tex=[np.asarray(Image.open(io.BytesIO(r.block(k['bufferView']))).convert('RGB')) for k in r.g['images']]
    def frame(self,f,b,width,height,scale,cx=0,floor=.94,aa=2):
        vs=self.r.skin(f)
        bg=np.full((height*aa,width*aa,3),[33,42,52],np.uint8)
        z=np.full(bg.shape[:2],-1e5)
        xy=np.array([width*.5-cx*scale,height*floor,0])*aa
        y=int(xy[1])
        if b[1,2]<-.95:bg[y:y+aa]=[78,91,98]
        for m,ps,tex in zip(self.r.meshes,vs,self.tex*2):raster(bg,(ps@b.T)*(scale*aa)+xy,m['F'],m['U'],tex,z)
        return Image.fromarray(bg).resize((width,height),Image.Resampling.LANCZOS)
def strip(file,out):
    r=Reader(file);p=Preview(r)
    sheet=Image.new('RGB',(1680,170*len(r.clips)),(24,33,41))
    d=ImageDraw.Draw(sheet)
    for i,(name,(ts,_)) in enumerate(r.clips.items()):
        for j,t in enumerate(np.linspace(0,ts[-1],12)):
            f=r.pose(name,t)
            sheet.paste(p.frame(f,basis(68,7),138,149,64,0.07,.87), (j*140,i*170+18))
        d.text((4,i*170+1),name)
    sheet.save(out)
if __name__=='__main__' and len(sys.argv)==1:
    strip('refs/sw-body.glb','tmp/accepted.png')
    strip('refs/sw-moves-pole.glb','tmp/pole.png')
def compare(r,num):
    p=Preview(r)
    for i,(name,(ts,_)) in enumerate(r.clips.items()):
        rows=[];w=352
        fs=[r.pose(name,t) for t in np.linspace(0,ts[-1],12)]
        for az,el in [(90,0),(180,0),(37,9)]:
            b=basis(az,el)
            vtx=np.concatenate([np.vstack(r.skin(f)) for f in fs])@b.T
            x0,y0,_=vtx.min(0);x1,y1,_=vtx.max(0)
            scale=min((w-18)/(x1-x0),125)
            h=round((y1-y0)*scale+22)
            strip=Image.new('RGB',(6*w,2*h))
            for j,f in enumerate(fs):
                im=p.frame(f,b,w-2,h-2,scale,(x0+x1)*.5,(-y0*scale+10)/(h-2))
                strip.paste(im,((j%6)*w,(j//6)*h))
            rows.append(strip)
        pic=Image.new('RGB',(6*w,sum(a.height for a in rows)))
        top=0
        for row in rows:
            pic.paste(row,(0,top));top+=row.height
        pic.save('tmp/'+str(num)+'-'+name+'.jpg',quality=94)
if __name__=='__main__' and len(sys.argv)>1:compare(Reader('tmp/test.glb'),sys.argv[1])
def game_sheet(path):
    from motions import info
    r=Reader(path);p=Preview(r)
    img=Image.new('RGB',(1560,6*205),(17,24,34));dr=ImageDraw.Draw(img)
    for i,(n,data) in enumerate(info.items()):
        name='rule-'+n;d,a,b,step,u,v,hit=data
        B=basis(9,9)
        for j,t in enumerate([max(a-.16,0),a,hit,b,min(d,b+.16)]):
            f=r.pose(name,t)
            bg=np.full((395,434,3),[37,47,58],np.uint8)
            z=np.full(bg.shape[:2],-1e5)
            for mesh,ps,tex in zip(r.meshes,r.skin(f),p.tex):
                qs=(ps-np.array([0,0,.88]))@B.T
                qs[:,:2]*=875/(5-qs[:,2:3]);qs[:,:2]+=[215,195]
                raster(bg,qs,mesh['F'],mesh['U'],tex,z)
            img.paste(Image.fromarray(bg).resize((217,198),Image.Resampling.LANCZOS),(219*j,i*205))
        # Tip trajectories as seen in profile, samples at the original 30 fps
        tr=[]
        for t in np.arange(0,d,1/120):
            q=point(r.pose(name,t))
            A=(1106+q[1]*97,205*i+191-44*q[2])
            if tr:dr.line([tr[-1],A],fill='#f6b879' if a<t<=b else '#8296aa',width=2)
            tr.append(A)
        for t,(x,y) in enumerate(tr[::4]):
            dr.ellipse((x-2,y-2,x+2,y+2),fill='#fffbf2')
        dr.text((1106,205*i+7),name,fill='#f6bc72')
    img.save('tmp/distance.png')
