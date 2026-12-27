from glb import *
import ctypes as ct, io, subprocess
from PIL import Image,ImageDraw,ImageFont
from collections import Counter,defaultdict
if not os.path.exists('tmp/render.dylib') or os.stat('raster.c').st_mtime>os.stat('tmp/render.dylib').st_mtime:
    os.environ['TMPDIR']=os.path.abspath('tmp')
    subprocess.run(['clang','-O3','-shared','raster.c','-o','tmp/render.dylib'],check=True)
lib=ct.CDLL(os.path.abspath('tmp/render.dylib'))
def ptr(x):return ct.c_void_p(x.ctypes.data)
class Actor:
    def __init__(self,path=out):
        g,b=read(path)
        self.g=g
        def block(i):
            a=g['bufferViews'][i];s=a.get('byteOffset',0)
            return b[s:s+a['byteLength']]
        def data(i):
            a=g['accessors'][i]
            return np.frombuffer(block(a['bufferView']),{5126:'<f4',5123:'<u2',5121:'u1'}[a['componentType']]).reshape(a['count'],-1)
        self.tex=np.ascontiguousarray(Image.open(io.BytesIO(block(6))).convert('L'))
        self.p=np.column_stack((data(0),np.ones(len(data(0)))))
        self.uv=data(2).astype(float)
        self.f=data(5).reshape(-1,3).astype('i')
        self.weld=np.unique(self.p,axis=0,return_inverse=True)[1].astype('i')
        skin=g['skins'][0]
        self.ids=skin['joints']
        self.names=[g['nodes'][i]['name'] for i in self.ids]
        self.inv=data(6).reshape(-1,4,4).transpose(0,2,1)
        self.j=data(3);self.w=data(4)
        self.idx={n:i for i,n in enumerate(self.names)}
        self.region=np.array(self.names)[self.j[np.arange(len(self.j)),self.w.argmax(1)]]
        self.tri=np.array([Counter(self.region[face]).most_common(1)[0][0] for face in self.f])
        self.tracks={}
        self.times={}
        for a in g['animations']:
            d={}
            for c in a['channels']:
                s=a['samplers'][c['sampler']]
                assert s['interpolation']=='LINEAR'
                d[g['nodes'][c['target']['node']]['name'],c['target']['path']]=data(s['output']).astype(float)
                self.times[a['name']]=data(s['input']).astype(float).ravel()*30
            self.tracks[a['name']]=d
        self.base={}
        for n,i in zip(self.names,self.ids):
            self.base[n,'translation']=V(*g['nodes'][i].get('translation',[0,0,0]))
            self.base[n,'rotation']=V(*g['nodes'][i].get('rotation',[0,0,0,1]))
            self.base[n,'scale']=V(*g['nodes'][i].get('scale',[1,1,1]))
    def skin(self,n=None,t=0,nodes=False):
        if n:
            T=self.times[n]
            j=min(max(1,T.searchsorted(t)),len(T)-1)
            x=max(0,min(1,(t-T[j-1])/(T[j]-T[j-1])))
        def sample(k,path):
            v=self.tracks.get(n,{}).get((k,path))
            if v is None:return self.base[k,path]
            a,b=v[j-1:j+1]
            if len(a)==4:
                q=a@b
                if q<0:b=-b;q=-q
                if q<.9995:
                    r=acos(q)
                    return (sin((1-x)*r)*a+sin(x*r)*b)/sin(r)
            return mix(a,b,x)
        ms={}
        for k,p in parents.items():
            m=np.eye(4);q=sample(k,'rotation')
            m[:3,:3]=matrix(q[[3,0,1,2]])*self.base[k,'scale']
            m[:3,3]=sample(k,'translation')
            ms[k]=ms[p]@m if p else m
        pal=np.array([ms[k] for k in self.names])@self.inv
        pts=np.einsum('nf,nfij,nj->ni',self.w,pal[self.j,:3,:],self.p)@D
        if nodes:return pts,{k:D.T@m[:3,3] for k,m in ms.items()}
        return pts
    def hits(self,p):
        out=np.empty((20000,2),'i');p=np.ascontiguousarray(p,float)
        n=lib.hits(len(self.f),ptr(p),ptr(self.f),ptr(self.weld),ptr(out))
        return out[:n]
    def draw(self,p,w,h,dir=-Y,up=Z,bg=160,ss=2,scale=None,center=None,black=False,persp=0):
        u=unit(dir)
        x=unit(np.cross(up,u));y=np.cross(x,u)
        q=p@np.array([x,y,u]).T
        if center is None:center=(q.min(0)+q.max(0))*.5
        q-=center
        if persp:
            q[:,:2]*=(persp/(persp-q[:,2:]))
            q[:,:2]-=(q[:,:2].min(0)+q[:,:2].max(0))*.5
        if not scale:scale=.92*min(V(w,h)/np.ptp(q[:,:2],axis=0))
        q[:,:2]=(q[:,:2]*scale+V(w,h)*.5)*ss
        pos=np.ascontiguousarray(q,float)
        dst=np.full((h*ss,w*ss),bg,'u1');z=np.full_like(dst,-1e3,dtype='d')
        tex=self.tex if not black else np.zeros_like(self.tex)
        lib.draw(w*ss,h*ss,len(self.f),ptr(pos),ptr(self.f),ptr(self.uv),ptr(tex),len(tex),ptr(dst),ptr(z))
        return Image.fromarray(dst).resize((w,h),Image.Resampling.LANCZOS)
def probe(a,n,e,step=1):
    bad=defaultdict(list);reach=[];through=defaultdict(list)
    for t in np.arange(0,e+.01,step):
        p=a.skin(n,t)
        z=p[:,2]*(-1 if n in ceiling_clips else 1)
        reach.append((float(z.min()),float(t),a.region[z.argmin()],float(z.max())))
        for r in set(a.region[z<-.0149]):through[str(r)].append(round(float(t),2))
        for k in set(tuple(sorted((str(a.tri[i]),str(a.tri[j])))) for i,j in a.hits(p)):bad['/'.join(k)].append(float(t))
    print(n,'min',round(min(reach)[0],4),min(reach)[1:3],'max',round(max(x[3] for x in reach),4),'ground',dict(through))
    def span(v):return ','.join('%g'%i if i==j else '%g-%g'%(i,j) for i,j in zip([v[0]]+[j for i,j in zip(v,v[1:]) if j-i>step+.01],[i for i,j in zip(v,v[1:]) if j-i>step+.01]+[v[-1]]))
    print(' '.join(k+':'+span(v) for k,v in sorted(bad.items())))
    val=[]
    for (k,path),q in a.tracks[n].items():
        if path=='rotation':
            angle=np.degrees(2*np.arccos(np.clip((q[1:]*q[:-1]).sum(1),-1,1)))
            val.append((round(float(max(angle)),1),k,round(float(a.times[n][angle.argmax()]),2)))
    print('max changes',sorted(val,reverse=True)[:4])
def strip(a,n,times=None,w=300,h=390,output='tmp/'):
    if times is None:times=np.linspace(0,lengths[n],12)
    im=Image.new('L',(w*len(times),h*3),184)
    d=ImageDraw.Draw(im)
    for i,t in enumerate(times):
        p=a.skin(n,t)
        # The hero stands 2.5 m in front. Look over the right shoulder
        # from 0.95 m behind him, 0.58 m above the top of his head.
        z=3.5 if n in ceiling_clips else 1.3*np.clip((30-t)/11.4,0,1) if n=='leap' else 0
        center=(p.min(0)+p.max(0))*.5
        eye=V(.46,-3.45,2.38-z)-center
        for j,v in enumerate([-Y,X,eye]):
            tile=a.draw(p,w,h,v,bg=[176,197,147][j],persp=0 if j<2 else norm(v))
            im.paste(tile,(w*i,h*j))
            d.text((w*i+6,h*j+5),'%g'%round(t,2),40,font=ImageFont.load_default(15))
    im.save(output+n+'.png')
if __name__=='__main__':
    a=Actor('tmp/trial.glb' if 'trial' in sys.argv else out)
    for n,e in lengths.items():
        if not (set(sys.argv)&set(lengths)) or n in sys.argv:
            if 'draw' in sys.argv:strip(a,n)
            if 'skip' not in sys.argv:probe(a,n,e)
