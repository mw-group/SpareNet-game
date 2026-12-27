from pathlib import Path
import numpy as np,struct,json,sys,os,math
from math import sin,cos,pi,sqrt
from collections import Counter,defaultdict
def shells(f):
    g=np.arange(f.max()+1)
    for a,b,c in f:
        if g[a]!=g[b]:g[g==g[b]]=g[a]
        if g[a]!=g[c]:g[g==g[c]]=g[a]
    return sorted([np.nonzero(g[f[:,0]]==v)[0] for v in np.unique(g[f[:,0]])],key=len,reverse=True)
def weld(m):
    _,i,inv=np.unique(m['POSITION'],axis=0,return_index=True,return_inverse=True)
    return i[np.argsort(i)],np.argsort(np.argsort(i))[inv.ravel()][m['f']]
class File:
    def __init__(self,path):
        d=Path(path).read_bytes();n=struct.unpack_from('<I',d,12)[0]
        self.g=g=json.loads(d[20:20+n]);self.bin=d[28+n:]
        self.nodes=g['nodes'];self.models=[]
        self.jpg=self.block(g['images'][0]['bufferView'])
        if 'skins' in g:
            self.skin=g['skins'][0];self.joints=[self.nodes[i]['name'] for i in self.skin['joints']]
            self.ibm=self.fetch(self.skin['inverseBindMatrices']).astype(float).reshape(-1,4,4).transpose(0,2,1)
        for m in g['meshes']:
            prim=m['primitives'][0]
            part={k:self.fetch(i) for k,i in prim['attributes'].items()}
            part['f']=self.fetch(prim['indices']).reshape(-1,3).astype(int)
            part['name']=m['name']
            self.models.append(part)
    def block(self,i):
        view=self.g['bufferViews'][i];start=view.get('byteOffset',0)
        return self.bin[start:start+view['byteLength']]
    def fetch(self,i):
        a=self.g['accessors'][i]
        dtype={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']]
        w=dict(VEC2=2,VEC3=3,VEC4=4,MAT4=16,SCALAR=1)[a['type']]
        assert 'byteStride' not in self.g['bufferViews'][a['bufferView']]
        return np.frombuffer(self.block(a['bufferView']),dtype,count=a['count']*w,offset=a.get('byteOffset',0)).reshape(-1,w)
def rx(a):
    return np.array([[1,0,0],[0,cos(a),-sin(a)],[0,sin(a),cos(a)]])
hero=File('refs/sw-hero.glb')
rig=hero.joints
bind=np.linalg.inv(hero.ibm)
home=dict(zip(rig,bind[:,:3,3]*1000))
def flask(k):
    m=File('refs/flask.glb').models[k]
    B=bind[rig.index('skirtB')]
    p=(m['POSITION']*1000@rx(math.radians(176)).T+[125,78.9,52.6])@B[:3,:3].T+home['skirtB']
    return p,m['f']
def old(k):
    m=hero.models[k]
    i,f=weld(m)
    return m['POSITION'][i].astype(float)*1000, [{rig[b]:float(w) for b,w in zip(bs,ws) if w>0} for bs,ws in zip(m['JOINTS_0'][i],m['WEIGHTS_0'][i])], f, m['TEXCOORD_0'][m['f']]*1024

def clamp(x):
    return max(0,min(1,x))
def smooth(x):
    t=clamp(x)
    return t*t*(3-2*t)
def vec(*v):return np.array(v,dtype=float)
def unit(p):return p/np.linalg.norm(p)
def blend(a,b,t):return a+(b-a)*t
def weights(w):
    w=sorted([(b,t) for b,t in w.items() if t>.00001],key=lambda e:-e[1])[:4]
    return {b:t/sum(c for _,c in w) for b,t in w}
sides=[(-1,'R'),(1,'L')]
charts={}
def chart(k,x,y,width,height):
    assert x>=4 and y>=4 and x+width<=764 and y+height<=764
    for n,(a,b,c,d) in charts.items():
        assert max(a-x-width,b-y-height,x-a-c,y-b-d)>=8,(k,n)
    charts[k]=x,y,width,height
    return k
class Part:
    def __init__(self,k):
        self.name='bearer-'+k
        self.p=[];self.w=[];self.f=[];self.uv=[];self.tag=[];self.labels=[]
    def pt(self,p,w,tag=''):
        self.p.append(np.array(p,float));self.w.append(weights(w));self.labels.append(tag)
        return len(self.p)-1
    def face(self,f,uv,k,rev=False):
        if len(f)==4:
            a,b,c,d=[self.p[i] for i in f]
            if np.linalg.norm(a-c)>np.linalg.norm(d-b):
                f=list(f[1:])+[f[0]];uv=list(uv[1:])+[uv[0]]
            self.face([f[0],f[1],f[2]],uv[:3],k,rev)
            self.face([f[2],f[3],f[0]],[uv[2],uv[3],uv[0]],k,rev)
            return
        self.f.append(list(f[::-1] if rev else f))
        self.uv.append(np.array(uv[::-1] if rev else uv))
        self.tag.append(k)
    def strip(self,a,b,k,ya,yb,rev=False,x0=0,x1=1,closed=True):
        if closed:a=list(a)+[a[0]];b=list(b)+[b[0]]
        m=len(a)-1;n=len(b)-1
        i=j=0
        while i<m or j<n:
            u=(i+.5)/m if i<m else 2;v=(j+.5)/n if j<n else 2
            f=[a[i]];t=[(blend(x0,x1,i/m),ya)]
            if u-v<=.01:i+=1;f.append(a[i]);t.append((blend(x0,x1,i/m),ya))
            if v-u<=.01:f.append(b[j+1]);t.append((blend(x0,x1,(j+1)/n),yb))
            f.append(b[j]);t.append((blend(x0,x1,j/n),yb))
            if v-u<=.01:j+=1
            self.face(f,t,k,rev)
    def finish(self):
        idx,ind=np.unique(self.f,return_inverse=True)
        self.p=np.array(self.p)[idx];self.w=[self.w[i] for i in idx];self.labels=np.array(self.labels)[idx]
        self.f=ind.reshape(-1,3).astype(np.int32);self.uv=np.array(self.uv);self.tag=np.array(self.tag)
        self.F=self.f.tolist()
        self.W=np.array([[w.get(b,0) for b in rig] for w in self.w])
        self.pix=np.empty_like(self.uv)
        for k in np.unique(self.tag):
            x,y,w,h=charts[k];q=self.tag==k
            self.pix[q]=[x,y]+self.uv[q]*[w,h]
            assert self.uv[q].min()>-.001 and self.uv[q].max()<1.001,(k,self.uv[q].min(),self.uv[q].max())
            area=np.linalg.det(self.pix[q,1:]-self.pix[q,:1])
            if np.min(abs(area))<1e-5 or np.any(area*area[0]<0):print('uv warning',k,area.min(),area.max())
        self.edges=np.unique(np.sort(np.vstack([np.roll(self.f,k,1)[:,:2] for k in range(3)]),axis=1),axis=0)
        self.len=np.linalg.norm(self.p[self.edges[:,0]]-self.p[self.edges[:,1]],axis=1)
        print(self.name,len(self.f),'triangles',len(shells(self.f)),'connected',len(self.p),'vertices')
        return self
    def pose(self,D):
        q=np.c_[self.p,np.ones(len(self.p))]
        return np.einsum('...bik,vbk->...vi',D,self.W[:,:,None]*q[:,None,:],optimize=True)
