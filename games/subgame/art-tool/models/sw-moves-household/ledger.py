"""Binary glTF data and playback. Matrix evaluation is independent of the authoring rig."""
import struct,json,numpy as np
src='refs/sw-household.glb'
dst='out/sw-moves-household.glb'
duration=dict(notice=60,lurch=93,kick=54,kick2=66,grab=84)
duration.update({'grab-hold':36,'sit':111,'catch':60,'hurt':18,'open':78,'killed':48,'rise':42,
                 'limp1':60,'limp2':60,'limp1-idle':120,'limp2-idle':120,'collapse':114})
hits=dict(lurch=(37.5,48),kick=(27,31.5),kick2=(24,28.5),grab=(39,43.8),sit=(45,49.2))
warn=dict(lurch=(16.5,30),kick=(12,24.6),kick2=(9,22.2),grab=(18,36),sit=(24,42))
feetlist=['leg'+k+j for k in 'FMB' for j in '12']
def cuts(name):
    if name.startswith('limp2'):return ('F1','F2')
    if name.startswith('limp1') or name in ('open','killed','rise','collapse'):return ('F1',)
    return ()
def visible(ob,name):
    if ob.startswith('stub'):return ob[4:] in cuts(name)
    return ob[3:] not in cuts(name)
def travel(name,t):
    if name=='lurch':return 5*np.clip((t-31.5)/16.5,0,1)
    if name in ('limp1','limp2'):return t*1.9/30
    return 0.
def load(path):
    f=open(path,'rb').read()
    n=struct.unpack_from('<I',f,12)[0]
    return json.loads(f[20:20+n]),f[28+n:]
def blob(g,b,i):
    v=g['bufferViews'][i];off=v.get('byteOffset',0)
    return b[off:off+v['byteLength']]
def read(g,b,i):
    a=g['accessors'][i];d=blob(g,b,a['bufferView'])
    return np.frombuffer(d,dtype={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
def tracks(g,b,act):
    values={}
    for c in act['channels']:
        s=act['samplers'][c['sampler']]
        assert s['interpolation']=='LINEAR'
        k=c['target'];assert k['node'] in g['skins'][0]['joints']
        values[g['nodes'][k['node']]['name'],k['path']]=read(g,b,s['output']).astype(float)
    return np.round(read(g,b,s['input']).ravel().astype(float)*30,4),values
C=np.array([[1.,0,0,0],[0,0,-1.,0],[0,1.,0,0],[0,0,0,1]])
def matrices(t,q,s):
    x,y,z,w=np.moveaxis(q/np.linalg.norm(q,axis=-1,keepdims=True),-1,0)
    m=np.zeros((*q.shape,4))
    m[...,0,0]=1-2*(y*y+z*z);m[...,0,1]=2*(x*y-w*z);m[...,0,2]=2*(x*z+w*y)
    m[...,1,0]=2*(x*y+w*z);m[...,1,1]=1-2*(x*x+z*z);m[...,1,2]=2*(y*z-w*x)
    m[...,2,0]=2*(x*z-w*y);m[...,2,1]=2*(y*z+w*x);m[...,2,2]=1-2*(x*x+y*y)
    m[...,:3,:3]*=s[...,None,:]
    m[...,:3,3]=t;m[...,3,3]=1
    return m
class Player:
    def __init__(self,path=dst):
        g,b=load(path)
        self.g,self.b=g,b
        skin=g['skins'][0];j=skin['joints']
        self.ib=read(g,b,skin['inverseBindMatrices']).astype(float).reshape(-1,4,4).transpose(0,2,1)
        self.names=[g['nodes'][i]['name'] for i in j]
        self.id={n:i for i,n in enumerate(self.names)}
        self.edges=[(k,j.index(c)) for k,idx in enumerate(j) for c in g['nodes'][idx].get('children',[])]
        self.act={a['name']:tracks(g,b,a) for a in g['animations']}
        self.ob={}
        for o in g['meshes']:
            ps=[];faces=[];uvs=[];wg=[];js=[];count=0
            for p in o['primitives']:
                a={k:read(g,b,v) for k,v in p['attributes'].items()}
                faces.append(read(g,b,p['indices']).astype(int).reshape(-1,3)+count)
                ps.append(a['POSITION']@C[:3,:3].T);uvs.append(a['TEXCOORD_0'])
                wg.append(a['WEIGHTS_0']);js.append(a['JOINTS_0'].astype(int));count+=len(ps[-1])
            p=np.vstack(ps);w=np.vstack(wg);j0=np.vstack(js)
            self.ob[o['name']]=(p,np.vstack(faces),np.vstack(uvs),w,j0)
    def evaluate(self,act,times=None):
        ts,v=self.act[act]
        k=[]
        for path in ['translation','rotation','scale']:
            a=np.stack([v[n,path] for n in self.names],axis=1)
            if times is not None:
                i=np.clip(np.searchsorted(ts,times,side='right')-1,0,len(ts)-2)
                d=((times-ts[i])/(ts[i+1]-ts[i]))[:,None,None]
                l=a[i];r=a[i+1]
                if path=='rotation':
                    dot=np.sum(l*r,axis=-1,keepdims=True)
                    r=np.where(dot<0,-r,r)
                    phi=np.arccos(np.minimum(.999999999,np.abs(dot)))
                    a=(l*np.sin(phi*(1-d))+r*np.sin(phi*d))/np.sin(phi)
                else:a=l+(r-l)*d
            k.append(a)
        m=matrices(*k)
        for p,c in self.edges:m[:,c]=m[:,p]@m[:,c]
        return C@m@self.ib@C.T,C@m
    def skin(self,ms,obj):
        p,_,_,w,j=self.ob[obj]
        out=np.zeros((len(ms),len(p),3))
        for i in np.unique(j):
            wt=np.where(j==i,w,0).sum(1);ix=np.where(wt>0)[0]
            if not len(ix):continue
            out[:,ix]+=(p[ix]@ms[:,i,:3,:3].transpose(0,2,1)+ms[:,i,None,:3,3])*wt[ix,None]
        return out
