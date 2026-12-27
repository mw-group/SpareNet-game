"""Read the exported glTF independently of the solver, including skinning,
animation scales and LINEAR sampler interpolation (SLERP for rotations)."""
from diagnose import *
import io,struct,json
from PIL import Image, ImageDraw, ImageFont
from filecheck import File,T
from proof import draw,bounds
class Player(File):
    def __init__(self):
        with open('out/sw-moves-copyist.glb','rb') as f:
            magic,version,total,n,typ=struct.unpack('<4sIII4s',f.read(20));self.g=g=json.loads(f.read(n))
            f.read(8);self.data=f.read();self.nodes=g['nodes']
            assert total==f.tell()
        source=File('refs/sw-copyist.glb')
        for field in set(g)|set(source.g):
            if field in ['animations','accessors','bufferViews','buffers']:continue
            assert g[field]==source.g[field],field
        assert self.data[:515912]==source.data[:515912]
        assert g['accessors'][:13]==source.g['accessors'][:13] and g['bufferViews'][:14]==source.g['bufferViews'][:14]
        self.tex=source.tex;self.img=source.img
        self.skin=source.skin;self.joints=source.joints;self.names=source.names;self.inv=source.inv;self.meshes=source.meshes
        self.source=source
        self.tracks={};self.times={};self.ts={}
        for a in g['animations']:
            c={};n=a['name'];ts=None
            for q in a['channels']:
                tar=q['target'];sm=a['samplers'][q['sampler']]
                assert sm['interpolation']=='LINEAR'
                values=self.acc(sm['output']).astype(float)
                c[tar['node'],tar['path']]=values
                if ts is None:ts=self.acc(sm['input']).flatten().astype(float)
                assert np.array_equal(self.acc(sm['input']).flatten(),ts) and len(values)==len(ts)
                assert np.isfinite(values).all()
                if tar['path']=='rotation':
                    assert np.max(abs(np.linalg.norm(values,axis=1)-1))<1.e-5
                    assert np.min(np.sum(values[:-1]*values[1:],axis=1))>=-1e-6
                if self.nodes[tar['node']]['name']=='root':
                    assert np.allclose(values,values[0],atol=1e-7)
            assert set(j for j,k in c if k=='rotation')==set(self.joints)
            assert abs(ts[-1]-dur[n])<1.e-6 and ts[0]==0 and np.min(np.diff(ts))>0 and np.max(np.diff(ts))<.033334
            self.ts[n]=np.round(ts,7)
            self.times[n]=self.ts[n]*30
            self.tracks[n]=c
        assert list(self.tracks)==list(dur)
    def palette(self,n,t):
        m=self.matrices(n,t*30)[[self.names.index(b) for b in bones]]
        return np.concatenate((T@m[:,:3,:3]@T,T@m[:,:3,3:4]),axis=2)
    def screen(self,n,t):
        if n=='stands':return self.source.model('stands')
        mat=self.matrices(n,t*30)[:,:3,:]
        sheet=np.linalg.norm(mat[self.names.index('sheet'),:,:3])>.0001
        vs=[];fs=[];uv=[];offset=0
        for k in ['body']+(['sheet'] if sheet else []):
            V,F,U,J,W=self.meshes[k]
            vs.append(np.einsum('nhij,nh,nj->ni',mat[J],W,np.c_[V,np.ones(len(V))])@T)
            fs.append(F+offset);uv.append(U);offset+=len(V)
        return np.concatenate(vs),np.concatenate(fs),np.concatenate(uv),self.img
def vertices(m,P):
    return np.einsum('ijk,ik->ij',(m.W@P.reshape(len(bones),12)).reshape(-1,3,4),np.c_[m.verts,np.ones(len(m.verts))])
def world(P,n,v0=None):
    return P[list(bones).index(n)]@np.r_[head(n) if v0 is None else v0,1.]
def nib(P,k):
    return world(P,'tip'+k,head('tip'+k)+nibs[k])
def camera(p,size,a,el,bg=217,aa=2,sil=False,k=None,dist=None,cen=None,pad=8):
    mid,span=bounds(p,a,el)
    if cen is None:cen=mid
    if dist:
        proj=(p[0]-cen)@yaw(a)@pitch(-el)
        pts=proj[:,[0,2]]/(1-proj[:,1:2]/dist)
        span=2*np.abs(pts).max(0)
    return draw(p,size,a,el,bg,min((size[0]-pad)/span[0],(size[1]-pad)/span[1],k or 1e4),aa,cen,sil,dist)
warnings=[('stands',0),('line',.65),('stroke',.487),('stroke2',.403)]
def black(file,number):
    out=Image.new('L',(1600,488),231)
    for j,(n,t) in enumerate(warnings):
        p=file.screen(n,t)
        cen=v(0,.065,1.45)
        out.paste(camera(p,(400,488),0,14,231,3,True,134,6,cen),(400*j,0))
    out.save('tmp/ink'+number+'.png')
def hero(p,size,aa=2):
    # Exact perspective from the shoulder camera behind a 1.8 m hero at
    # y = 2.50. Re-centre on the image plane, not in world space.
    eye=v(-.63,5.66,2.79)
    view=(p[0]-eye)@yaw(-6.352)@pitch(-18.6)
    xy=view[:,[0,2]]/(-view[:,1:2])
    view[:,[0,2]]=xy-(xy.min(0)+xy.max(0))/2
    projected=(view,*p[1:])
    return camera(projected,size,0,0,207,aa,k=607,pad=14)
def frames(file,n,w=232,h=255):
    out=Image.new('L',(w*12,h*3),207)
    ps=[file.screen(n,t) for t in np.linspace(0,dur[n],12)]
    for l,(a,e) in enumerate([(0,1),(90,2),(-9,21)]):
        for j,p in enumerate(ps):
            dist=5.45 if l==2 else None
            img=hero(p,(w,h)) if l==2 else camera(p,(w,h),a,e,207,2,k=128,dist=dist,pad=13)
            out.paste(img,(w*j,h*l))
            ImageDraw.Draw(out).text((w*j+4,h*l+3),'%.2f'%(j*dur[n]/11),55,font=ImageFont.load_default(size=13))
    return out
if __name__=='__main__':
    file=Player()
    black(file,sys.argv[1])
    for n in sys.argv[2:] or dur:
        frames(file,n).save('tmp/'+sys.argv[1]+'-'+n+'.png')
        print(n,flush=True)
