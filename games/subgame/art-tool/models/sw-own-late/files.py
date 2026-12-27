"""Small GLB reader and skin evaluator using the axes of refs/rig.py."""
import os,sys,struct,json
sys.path.insert(0,os.path.abspath('refs'))
from rig import *
C=np.array([[-1.,0,0],[0,0,1],[0,1,0]])
def read(path):
    with open(path,'rb') as fp:
        header=fp.read(20)
        g=json.loads(fp.read(struct.unpack_from('<I',header,12)[0]))
        return g,fp.read()[8:]
def orient(q):
    x,y,z,w=unit(np.asarray(q))
    return I+2*np.array([[-y*y-z*z,x*y-z*w,x*z+y*w],[x*y+z*w,-x*x-z*z,y*z-x*w],[x*z-y*w,y*z+x*w,-x*x-y*y]])
def slerp(a,b,q):
    d=a@b
    if d<0:b=-b;d=-d
    if d<.9995:
        at=acos(d)
        return (a*sin((1-q)*at)+b*sin(q*at))/sin(at)
    return unit(mix(a,b,q))
class File:
    def view(self,i):
        b=self.g['bufferViews'][i];j=b.get('byteOffset',0)
        return self.bin[j:j+b['byteLength']]
    def arr(self,i):
        a=self.g['accessors'][i];b=self.g['bufferViews'][a['bufferView']]
        return np.frombuffer(self.bin,offset=b.get('byteOffset',0)+a.get('byteOffset',0),dtype={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']],count=a['count']*{'SCALAR':1,'VEC3':3,'VEC4':4,'VEC2':2,'MAT4':16}[a['type']]).reshape(a['count'],-1).astype(float)
    def __init__(self,path):
        g,self.bin=read(path);self.g=g
        self.nodes=g['nodes'];self.ids={n['name']:i for i,n in enumerate(self.nodes)}
        self.tex=self.view(g['images'][0]['bufferView'])
        self.meshes=[]
        if 'skins' in g:
            skin=g['skins'][0];self.joints=skin['joints']
            self.names=[g['nodes'][j]['name'] for j in self.joints]
            self.bind=dict(zip(self.names,self.arr(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)))
            self.R={k:C@b[:3,:3].T for k,b in self.bind.items()}
        for m in g['meshes']:
            p=m['primitives'][0];a=p['attributes']
            d=dict(P=self.arr(a['POSITION']),F=self.arr(p['indices']).astype(int).reshape(-1,3),U=self.arr(a['TEXCOORD_0']))
            if 'JOINTS_0' in a:
                j=self.arr(a['JOINTS_0']).astype(int)
                w=self.arr(a['WEIGHTS_0'])
                d['P']=d['P']@C
                d['W']=np.array([(w*(j==k)).sum(1) for k in range(len(self.names))]).T.copy()
            self.meshes.append(d)
        self.clips={}
        for anim in g.get('animations',[]):
            data={}
            for ch in anim['channels']:
                s=anim['samplers'][ch['sampler']];dest=ch['target']
                ts=np.round(self.arr(s['input']).ravel(),7)
                data[self.nodes[dest['node']]['name'],dest['path']]=self.arr(s['output'])
            self.clips[anim['name']]=(ts,data)
    def local(self,n,t):
        ts,data=self.clips[n]
        j=max(0,min(len(ts)-2,ts.searchsorted(t)-1))
        q=sat((t-ts[j])/(ts[j+1]-ts[j]))
        def get(k,path,default):
            if (k,path) not in data:return np.asarray(self.nodes[self.ids[k]].get(path,default),float)
            a,b=data[k,path][j:j+2]
            return slerp(a,b,q) if path=='rotation' else mix(a,b,q)
        return {k:(get(k,'translation',[0,0,0]),get(k,'rotation',[0,0,0,1])) for k in self.names}
    def pose(self,n,t):
        l=self.local(n,t)
        f=Frame()
        def walk(i,P,R):
            node=self.nodes[i];k=node['name']
            x,q=l[k];P=P+R@x;R=R@orient(q)@np.diag(node.get('scale',[1,1,1]))
            f.d[k]=(P,R@self.R[k].T)
            for a in node.get('children',[]):walk(a,P,R)
        walk(self.ids['root'],O,C)
        return f
    def skin(self,f,i=0):
        m=self.meshes[i]
        palette=np.array([np.column_stack((f.rot(k),f.pos(k)-f.rot(k)@(-self.R[k]@self.bind[k][:3,3]))) for k in self.names])
        A=(m['W']@palette.reshape(len(palette),12)).reshape(-1,3,4)
        return np.einsum('ijk,ik->ij',A[:,:,:3],m['P'])+A[:,:,3]
body=File('refs/sw-body.glb')
maul=File('refs/sw-moves-maulwalk.glb')
ready=body.pose('ready',0)
loaded=maul.pose('maul-ready',0)
def mount(f):
    return f.rot('gripR')@body.R['gripR']
def tip(f,d):return f.pos('gripR')+mount(f)[:,1]*d
if __name__=='__main__':
    np.set_printoptions(precision=3,suppress=True)
    for ff in [ready,loaded]:
        for n in maul.names:
            if n in ff.d:print(n,ff.pos(n),' rot ',ff.rot(n).flatten() if n in ['hips','chest','footR','footL','gripR','cape1','skirtF','skirtB'] else '')
        print('mount',mount(ff),'tip',tip(ff,.95))
        print('board',np.min(File('refs/sw-pushboard.glb').meshes[0]['P']@mount(ff).T+ff.pos('gripR'),axis=0))
    import moves
    print('ready diff',max(norm(moves.ready(0).pos(n)-ready.pos(n)) for n in bones))
    print('bind',body.R['gripR'],rest['gripR'][1])
    for n in maul.names[-4:]:
        print(n,-maul.R[n]@maul.bind[n][:3,3],maul.R[n])
