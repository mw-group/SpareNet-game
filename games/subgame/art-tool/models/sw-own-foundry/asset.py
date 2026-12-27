import json, struct, os, sys
sys.path.insert(0,os.path.abspath('refs'))
from rig import *
C=np.array([[-1,0,0],[0,0,1],[0,1,0]])
def read(path):
    with open(path,'rb') as f:
        n=struct.unpack('<5I',f.read(20))[3]
        g=json.loads(f.read(n))
        f.read(8)
        return g,f.read()
def pack(g,buf,path):
    g['buffers'][0]['byteLength']=len(buf)
    s=json.dumps(g,separators=(',',':')).encode('utf8')
    s+=b' '*(-len(s)%4)
    buf+=b'\0'*(-len(buf)%4)
    with open(path,'wb') as fp:
        fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
def orient(q):
    x,y,z,w=unit(np.asarray(q))
    return I+2*np.array([[-y*y-z*z,x*y-z*w,x*z+y*w],[x*y+z*w,-x*x-z*z,y*z-x*w],[x*z-y*w,y*z+x*w,-x*x-y*y]])
def quat(m):
    tr=m.trace()
    if tr>0:
        q= v(m[2,1]-m[1,2],m[0,2]-m[2,0],m[1,0]-m[0,1],tr+1)
    else:
        i=m.diagonal().argmax();j=(i+1)%3;k=(i+2)%3
        q=np.empty(4)
        q[i]=1+2*m[i,i]-tr
        q[j]=m[i,j]+m[j,i];q[k]=m[i,k]+m[k,i];q[3]=m[k,j]-m[j,k]
    return unit(q)
def slerp(a,b,w):
    d=a@b
    if d<0:b=-b;d=-d
    if d>.9995:return unit(mix(a,b,w))
    ang=acos(d)
    return (a*sin(ang*(1-w))+b*sin(ang*w))/sin(ang)
def blend(a,b,w):return orient(slerp(quat(a),quat(b),w))
def transform(r,t):
    a=np.eye(4); a[:3,:3]=orient(r); a[:3,3]=t;return a
for n,p,h,t in [('cape1','chest',(0,-.13,1.42),(0,-.16,1.05)),('cape2','cape1',(0,-.16,1.05),(0,-.18,.62)),('skirtF','hips',(0,.11,.98),(0,.13,.55)),('skirtB','hips',(0,-.12,.98),(0,-.15,.55))]:
    bone(n,p,v(*h),v(*t))
class File:
    def arr(self,i):
        a=self.g['accessors'][i];b=self.g['bufferViews'][a['bufferView']]
        return np.frombuffer(self.bin,offset=b.get('byteOffset',0)+a.get('byteOffset',0),dtype={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']],count=a['count']*{'SCALAR':1,'VEC3':3,'VEC4':4,'VEC2':2,'MAT4':16}[a['type']]).reshape(a['count'],-1).astype(float)
    def img(self,i=0):
        b=self.g['bufferViews'][self.g['images'][i]['bufferView']]
        return self.bin[b['byteOffset']:b['byteOffset']+b['byteLength']]
    def __init__(self,name):
        self.g,self.bin=read(name if name.endswith('.glb') else 'refs/sw-'+name+'.glb')
        g=self.g
        self.nodes=g['nodes'];self.ids={n['name']:i for i,n in enumerate(self.nodes)}
        if 'skins' in g:
            skin=g['skins'][0];self.joints=skin['joints']
            self.bind=dict(zip(self.joints,self.arr(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)))
            self.base={self.nodes[i]['name']:np.linalg.inv(m)[:3,:3] for i,m in self.bind.items()}
        self.meshes=[]
        for m in g['meshes']:
            p=m['primitives'][0];attrs=p['attributes'];P=self.arr(attrs['POSITION'])
            weights=None
            if 'JOINTS_0' in attrs:
                P=P@C
                J=self.arr(attrs['JOINTS_0']).astype(int)
                W=self.arr(attrs['WEIGHTS_0'])
                weights=np.zeros((len(P),len(bones)))
                for k,j in enumerate(self.joints):
                    n=self.nodes[j]['name']
                    weights[:,list(bones).index(n)]=(W*(J==k)).sum(1)
            F=self.arr(p['indices']).astype(np.int32).reshape(-1,3)
            U=self.arr(attrs['TEXCOORD_0'])
            self.meshes.append(dict(P=P,W=weights,U=U,F=F))
        self.clips={}
        for a in g.get('animations',[]):
            data={}
            for ch in a['channels']:
                s=a['samplers'][ch['sampler']];dest=ch['target']
                ts=np.round(self.arr(s['input']).ravel(),7)
                data[dest['node'],dest['path']]=self.arr(s['output'])
            self.clips[a['name']]=(ts,data)
    def pose(self,n,t):
        ts,data=self.clips[n]
        j=max(0,min(len(ts)-2,ts.searchsorted(t)-1))
        q=(t-ts[j])/(ts[j+1]-ts[j])
        def get(i,path,default):
            if (i,path) not in data:return self.nodes[i].get(path,default)
            a,b=data[i,path][j:j+2]
            if path=='rotation':return slerp(a,b,q)
            return mix(a,b,q)
        f=Frame()
        def walk(i,M):
            T=M@transform(get(i,'rotation',[0,0,0,1]),get(i,'translation',[0,0,0]))
            name=self.nodes[i]['name']
            if name in bones:
                A=T@self.bind[i]
                f.d[name]=(C@T[:3,3],C@A[:3,:3]@C)
            for k in self.nodes[i].get('children',[]):walk(k,T)
        walk(self.ids['sw-human'],np.eye(4))
        for k in list(bones)[-4:]:
            if k not in f.d:f.attached(k)
        return f
def points(m,f):
    x=(m['W']@f.palette(bones).reshape(len(bones),12)).reshape(-1,3,4)
    return np.einsum('ijk,ik->ij',x[:,:,:3],m['P'])+x[:,:,3]
body=File('body')
base=File('moves-great')
def mount(f):return f.rot('gripR')@C@base.base['gripR']
def prop(m,f):return f.pos('gripR')+m['P']@mount(f).T
def euler(R):
    return np.degrees([atan2(R[0,1],R[1,1]),-np.arcsin(np.clip(R[2,1],-1,1)),atan2(-R[2,0],R[2,2])])
sources={'pole':File('moves-polewalk'),'great':base,'axe':File('moves-axe'),'':body}
initial={k:f.pose(k+'-ready' if k else 'ready',0) for k,f in sources.items()}
if __name__=='__main__':
    np.set_printoptions(suppress=True,precision=3)
    print(base.nodes[-5:],base.g['skins'],base.g['meshes'])
    print([(k,np.max(abs(body.meshes[0][k]-base.meshes[0][k]))) for k in 'PUWF'],body.img()==base.img())
    for n in ['ladle','prop','leadcutter','kindlingaxe']:
        for m in File(n).meshes:
            P=m['P'];print(n,len(P),P.min(0),P.max(0))
            for s in np.arange(-.6,1.6,.2):
                a=P[(P[:,1]>=s)&(P[:,1]<s+.2)]
                if len(a):print(a.min(0),a.max(0))
    for k,f in initial.items():
        print(k)
        for n in bones:
            print(n, f.pos(n),euler(f.rot(n)))
        print('Grip basis world',mount(f),'RH',f.rot('handR')@rest['handR'][1])
