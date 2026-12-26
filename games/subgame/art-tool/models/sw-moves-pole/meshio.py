import struct,os,sys,json,copy
sys.path.insert(0,os.path.abspath('refs'))
from rig import *
C=np.array([[-1,0,0],[0,0,1],[0,1,0]])
def read(path):
    raw=open(path,'rb').read()
    n=struct.unpack_from('<I',raw,12)[0]
    return json.loads(raw[20:20+n]), raw[28+n:]
def orient(q):
    x,y,z,w=unit(np.asarray(q))
    return I+2*np.array([[-y*y-z*z,x*y-z*w,x*z+y*w],[x*y+z*w,-x*x-z*z,y*z-x*w],[x*z-y*w,y*z+x*w,-x*x-y*y]])
def transform(r,t):
    a=np.eye(4); a[:3,:3]=orient(r); a[:3,3]=t;return a
def xyz(m,p):
    return p@m[:3,:3].T+m[:3,3]
def cloth_bones():
    for n,p,a,b in [('cape1','chest',(0,-.13,1.42),(0,-.16,1.05)),('cape2','cape1',(0,-.16,1.05),(0,-.18,.62)),('skirtF','hips',(0,.11,.98),(0,.13,.55)),('skirtB','hips',(0,-.12,.98),(0,-.15,.55))]:
        bone(n,p,v(*a),v(*b))
class GL:
    def arr(self,i):
        a=self.g['accessors'][i];b=self.g['bufferViews'][a['bufferView']]
        return np.frombuffer(self.bin,offset=b.get('byteOffset',0)+a.get('byteOffset',0),dtype={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']],count=a['count']*{'SCALAR':1,'VEC3':3,'VEC4':4,'VEC2':2,'MAT4':16}[a['type']]).reshape(a['count'],-1)
    def img(self,i):
        b=self.g['bufferViews'][self.g['images'][i]['bufferView']]
        return self.bin[b['byteOffset']:b['byteOffset']+b['byteLength']]
    def __init__(self,path):
        self.g,self.bin=read(path)
        g=self.g
        self.nodes=g['nodes'];self.ids={n['name']:i for i,n in enumerate(self.nodes)}
        if 'skins' not in g:return
        skin=g['skins'][0];self.joints=skin['joints']
        self.bind=dict(zip(self.joints,self.arr(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1).astype(float)))
        self.meshes=[]
        for m in g['meshes']:
            p=m['primitives'][0];attrs=p['attributes']
            P=self.arr(attrs['POSITION'])@C
            J=self.arr(attrs['JOINTS_0']).astype(int)
            W=self.arr(attrs['WEIGHTS_0'])
            assert np.allclose(W.sum(1),1,atol=2e-6)
            weights=np.zeros((len(P),len(bones)))
            for k,j in enumerate(self.joints):
                n=self.nodes[j]['name']
                weights[:,list(bones).index(n)]=(W*(J==k)).sum(1)
            F=self.arr(p['indices']).astype('i').reshape(-1,3)
            U=self.arr(attrs['TEXCOORD_0'])
            self.meshes.append(dict(P=P,W=weights,U=U,F=F,img=p['material']))
        self.clips={}
        for a in g.get('animations',[]):
            data={}
            for ch in a['channels']:
                s=a['samplers'][ch['sampler']];dest=ch['target']
                ts=np.round(self.arr(s['input']).ravel().astype(float),6)
                data[dest['node'],dest['path']]=self.arr(s['output']).astype(float)
            self.clips[a['name']]=(ts,data)
    def pose(self,n=None,t=0):
        if n:
            ts,data=self.clips[n]
            j=max(0,min(len(ts)-2,ts.searchsorted(t)-1))
            q=sat((t-ts[j])/(ts[j+1]-ts[j]))
        else:data={}
        def get(i,path,default):
            if (i,path) not in data:return self.nodes[i].get(path,default)
            a,b=data[i,path][j:j+2]
            if path=='rotation':
                d=a@b
                if d<0:b=-b;d=-d
                if d<.9995:
                    ang=acos(d)
                    return (a*sin((1-q)*ang)+b*sin(q*ang))/sin(ang)
            return mix(a,b,q)
        f=Frame()
        def walk(i,M):
            x=transform(get(i,'rotation',[0,0,0,1]),get(i,'translation',[0,0,0]))
            if 'scale' in self.nodes[i]:x[:3,:3]*=self.nodes[i]['scale']
            T=M@x
            name=self.nodes[i]['name']
            if name in bones:
                A=T@self.bind[i]
                f.d[name]=(C@T[:3,3],C@A[:3,:3]@C)
            for k in self.nodes[i].get('children',[]):walk(k,T)
        walk(self.ids['sw-human'],np.eye(4))
        return f
def points(o,f):
    mats=f.palette(list(f.d))
    if 'indices' not in o or o['order']!=list(f.d):
        o['order']=list(f.d)
        w=o['W'][:,[list(bones).index(k) for k in f.d]]
        i,j=w.nonzero();o['indices']=i,j,w[i,j,None]*np.column_stack((o['P'][i],np.ones(len(i))))
    i,j,p=o['indices']
    out=np.zeros_like(o['P'])
    np.add.at(out,i,np.einsum('ijk,ik->ij',mats[j],p))
    return out
def direction(f):
    return f.rot('gripR')@rest['gripR'][1][:,0]
def tip(f):
    return f.pos('gripR')+1.7*direction(f)
def stock():
    cloth_bones()
    gl=GL('refs/sw-moves-sword.glb')
    po=GL('refs/sw-pole.glb')
    gl.textures=[gl.img(0),po.img(0)]
    m=po.g['meshes'][0]['primitives'][0]
    P=xyz(np.linalg.inv(gl.bind[gl.ids['gripR']]),po.arr(0)@lean(-90).T)@C
    W=np.zeros((len(P),len(bones)));W[:,list(bones).index('gripR')]=1
    gl.meshes[1]=dict(P=P,W=W,F=po.arr(3).reshape(-1,3).astype('i'),U=po.arr(2),img=1)
    return gl
