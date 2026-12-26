import os, sys, json, struct
sys.path.insert(0,os.path.abspath('refs'))
from moves import *
C=np.array([[-1,0,0],[0,0,1],[0,1,0]])
def read(path):
    b=open(path,'rb').read()
    l=struct.unpack_from('<I',b,12)[0]
    return json.loads(b[20:20+l]),b[l+28:]
def orient(q):
    x,y,z,w=unit(np.asarray(q))
    return I+2*np.array([[-y*y-z*z,x*y-z*w,x*z+y*w],[x*y+z*w,-x*x-z*z,y*z-x*w],[x*z-y*w,y*z+x*w,-x*x-y*y]])
def tr(R,t):
    m=np.eye(4);m[:3,:3]=R;m[:3,3]=t;return m
class Asset:
    def arr(self,i):
        a=self.g['accessors'][i]; b=self.g['bufferViews'][a['bufferView']]
        return np.frombuffer(self.bin,offset=b.get('byteOffset',0)+a.get('byteOffset',0),dtype={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']],count=a['count']*{'SCALAR':1,'VEC3':3,'VEC4':4,'VEC2':2,'MAT4':16}[a['type']]).reshape(a['count'],-1).copy()
    def __init__(self,path):
        g,self.bin=read(path);self.g=g
        self.nodes=g['nodes'];self.ids={n['name']:i for i,n in enumerate(self.nodes)}
        self.clips={}
        for a in g.get('animations',[]):
            data={}
            for ch in a['channels']:
                s=a['samplers'][ch['sampler']];dest=ch['target']
                ts=np.round(self.arr(s['input']).ravel().astype(float),6)
                data[dest['node'],dest['path']]=self.arr(s['output']).astype(float)
            self.clips[a['name']]=(ts,data)
        self.mesh=[]
        for m in g['meshes']:
            p=m['primitives'][0];a={k:self.arr(i) for k,i in p['attributes'].items()}
            a['F']=self.arr(p['indices']).reshape(-1,3).astype('i')
            self.mesh.append(a)
        b=g['bufferViews'][g['images'][0]['bufferView']];j=b.get('byteOffset',0)
        self.jpg=self.bin[j:j+b['byteLength']]
        if 'skins' in g:
            s=g['skins'][0];self.names=[self.nodes[i]['name'] for i in s['joints']]
            self.bind=dict(zip(self.names,self.arr(s['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float)))
            self.R={k:np.linalg.inv(b)[:3,:3] for k,b in self.bind.items()}
            for a in self.mesh:
                w=np.zeros((len(a['POSITION']),len(self.names)))
                for i in range(4):
                    w[np.arange(len(w)),a['JOINTS_0'][:,i]]+=a['WEIGHTS_0'][:,i]
                a['W']=w
    def local(self,clip,t):
        ts,data=self.clips[clip]
        j=max(0,min(len(ts)-2,ts.searchsorted(t)-1))
        q=sat((t-ts[j])/(ts[j+1]-ts[j]))
        def interp(k,ab):
            a,b=ab[j:j+2]
            if k[1]=='rotation':
                d=a@b
                if d<0:b=-b;d=-d
                if d<.9995:
                    x=acos(d)
                    return (a*sin((1-q)*x)+b*sin(q*x))/sin(x)
            return mix(a,b,q)
        return {k:interp(k,ab) for k,ab in data.items()}
    def pose(self,clip,t):
        loc=self.local(clip,t)
        f=Frame()
        def walk(i,M):
            nd=self.nodes[i];n=nd['name']
            def get(k,default):return loc.get((i,k),nd.get(k,default))
            T=M@tr(orient(get('rotation',[0,0,0,1]))@np.diag(nd.get('scale',[1,1,1])),get('translation',O))
            if n in self.bind:
                f.d[n]=(C@T[:3,3],C@(T@self.bind[n])[:3,:3]@C)
            for child in nd.get('children',[]):walk(child,T)
        walk(self.ids['sw-human'],np.eye(4))
        return f
    def points(self,f,i):
        a=self.mesh[i]
        M=np.array([tr(f.rot(n)@C,f.pos(n)-f.rot(n)@C@np.linalg.inv(self.bind[n])[:3,3])[:3] for n in self.names])
        return np.einsum('nij,nj->ni',(a['W']@M.reshape(len(M),12)).reshape(-1,3,4),np.c_[a['POSITION'],np.ones(len(a['W']))])
if __name__=='__main__':
    a=Asset('refs/sw-moves-maulwalk.glb')
    np.set_printoptions(precision=4,suppress=True)
    f=a.pose('maul-ready',0)
    for n in a.names:
        print(n,f.pos(n),end=' ')
        if n in ['hips','chest','head','shoulderR','shoulderL','gripR','armR','foreR','handR','cape1','cape2','skirtF','skirtB']:print('\n',f.rot(n))
        else:print()
    print('grip x y z',f.rot('gripR')@C@a.R['gripR'],rest['gripR'][1])
    for i in ['R','L']:
        print('pole',i, f.pos('fore'+i)-mix(f.pos('arm'+i),f.pos('hand'+i),.54))
    print(a.g['nodes'][30])
