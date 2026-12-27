"""Read and pose the actual published GLB, without launching Blender."""
import json,struct,io
from proof import *
def trs(x,q):
    a,b,c,w=q
    M=np.eye(4)
    M[:3,:3]=[[1-2*(b*b+c*c),2*(a*b-c*w),2*(a*c+b*w)],[2*(a*b+c*w),1-2*(a*a+c*c),2*(b*c-a*w)],[2*(a*c-b*w),2*(b*c+a*w),1-2*(a*a+b*b)]]
    M[:3,3]=x
    return M
def blend(a,b,t):
    if len(a)==3:return mix(a,b,t)
    d=np.dot(a,b)
    if d<0:b=-b;d=-d
    if d>.9999:return unit(mix(a,b,t))
    A=np.arccos(d)
    return (np.sin((1-t)*A)*a+np.sin(t*A)*b)/np.sin(A)
class Actor:
    def __init__(self):
        data=open('out/sw-inverted.glb','rb').read()
        n=struct.unpack_from('<I',data,12)[0]
        g=json.loads(data[20:20+n]);buf=data[28+n:]
        self.g=g
        def block(i):
            a=g['bufferViews'][i];k=a.get('byteOffset',0)
            return buf[k:k+a['byteLength']]
        def read(i):
            a=g['accessors'][i]
            return np.frombuffer(block(a['bufferView']),{5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
        img=Image.open(io.BytesIO(block(g['images'][0]['bufferView'])))
        assert np.ptp(np.array(img.convert('RGB')),axis=2).max()==0
        self.tex=np.ascontiguousarray(img.convert('L'))
        m=g['meshes'][0]['primitives'][0]
        a={k:read(i) for k,i in m['attributes'].items()}
        self.ps=np.column_stack((a['POSITION'],np.ones(len(a['POSITION']))))
        self.f=read(m['indices']).reshape(-1,3).astype(np.int32)
        self.uv=np.ascontiguousarray(a['TEXCOORD_0'][self.f],float)
        skin=g['skins'][0]
        self.b=read(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        self.js=skin['joints'];self.names=[g['nodes'][i]['name'] for i in self.js]
        self.j=a['JOINTS_0'];self.w=a['WEIGHTS_0']
        self.channels={}
        for act in g['animations']:
            ds={}
            for c in act['channels']:
                sam=act['samplers'][c['sampler']]
                assert sam['interpolation']=='LINEAR'
                ds[c['target']['node'],c['target']['path']]=read(sam['input']).ravel().astype(float)*30,read(sam['output']).astype(float)
            self.channels[act['name']]=ds
        src=np.load('tmp/unwrap.npz')
        vals={tuple((p*1e5).round().astype(int)):i for i,p in enumerate(src['P'])}
        self.ids=np.array([vals[tuple((p*1e5).round().astype(int))] for p in self.ps[:,[0,2,1]]*V(1,-1,1)])
        self.group=src['G']
        self.uni=np.unique(self.ids,return_index=True)[1]
        self.weld=np.ascontiguousarray(self.ids[self.f],np.int32)
    def skin(self,act=None,time=0):
        g=self.g
        def get(i,k,d):
            if (i,k) not in self.channels.get(act,{}):return g['nodes'][i].get(k,d)
            ts,a=self.channels[act][i,k]
            j=np.clip(ts.searchsorted(time),1,len(ts)-1)
            return blend(a[j-1],a[j],sat2((time-ts[j-1])/(ts[j]-ts[j-1])))
        nodes={}
        def visit(i,M):
            m=M@trs(get(i,'translation',O),get(i,'rotation',[0,0,0,1]))
            nodes[i]=m
            for c in g['nodes'][i].get('children',[]):visit(c,m)
        for i in g['scenes'][0]['nodes']:visit(i,np.eye(4))
        mat=np.array([nodes[j] for j in self.js])@self.b
        pal=(mat[self.j]*self.w[:,:,None,None]).sum(1)
        r=np.einsum('nij,nj->ni',pal,self.ps)[:,[0,2,1]]
        return np.ascontiguousarray(r*V(1,-1,1))
def sat2(x):return min(1,max(0,x))
def inspect():
    a=Actor()
    print(a.names,a.g['materials'],a.tex.shape,len(a.f),a.w.sum(1).min(),a.w.sum(1).max())
    m=model()
    for n,length in lengths.items():
        ds=a.channels[n]
        print(n,len(ds),max(abs(t[-1]-length) for t,v in ds.values()),max(norm(v[0]-v[-1]) for t,v in ds.values()))
        count=Counter()
        slip=0;err=0;maxz=-5;minz=10;post=0;who=None
        for t in np.arange(0,length+.001,.25 if n=='crawls' else 1):
            p=a.skin(n,t)[a.uni]
            maxz=max(p[:,2].max(),maxz);minz=min(p[:,2].min(),minz)
            if n=='clasps':
                v=np.abs(p[:,:2]).max(axis=1)
                if v.min()<.15-post:post=.15-v.min();who=m.region[v.argmin()]
            count.update(crosses(p,a.weld,a.group))
            if int(t)==t:err=max(err,np.linalg.norm(m.deformed(pose(n,t))-p,axis=1).max())
            if n=='crawls':
                for k,s in sides.items():
                    for arm in [True,False]:
                        u=(t-(0 if s>0 else 7.5)-(8.4 if not arm else 0))%15
                        if u>(8 if arm else 8.5):continue
                        ids=m.region==('hand' if arm else 'foot')+k
                        p0=a.skin(n,(t-u)%30)[a.uni]
                        slip=max(slip,np.linalg.norm(p[ids]-p0[ids]-Y*2.2*u/30,axis=1).max())
        print('z',minz,maxz,'crosses',count,'slide error',slip,'skin error',err,'pole',post,who)
if __name__=='__main__':inspect()
