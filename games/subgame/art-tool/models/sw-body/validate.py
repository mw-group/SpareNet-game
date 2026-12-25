from metrics import *
from refs.inspectglb import read
import io
C=np.array([[-1,0,0],[0,0,1],[0,1,0]])
def orient(q):
    x,y,z,w=unit(np.asarray(q))
    return I+2*np.array([[-y*y-z*z,x*y-z*w,x*z+y*w],[x*y+z*w,-x*x-z*z,y*z-x*w],[x*z-y*w,y*z+x*w,-x*x-y*y]])
def transform(r,t):
    a=np.eye(4); a[:3,:3]=orient(r); a[:3,3]=t;return a
class File:
    def arr(self,i):
        a=self.g['accessors'][i];b=self.g['bufferViews'][a['bufferView']]
        return np.frombuffer(self.bin,offset=b.get('byteOffset',0)+a.get('byteOffset',0),dtype={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']],count=a['count']*{'SCALAR':1,'VEC3':3,'VEC4':4,'VEC2':2,'MAT4':16}[a['type']]).reshape(a['count'],-1).astype(float)
    def __init__(self):
        self.g,self.bin=read('out/sw-body.glb')
        g=self.g
        assert 'cameras' not in g and 'extensionsRequired' not in g and len(g['skins'])==1
        skin=g['skins'][0];self.joints=skin['joints']
        self.nodes=g['nodes'];self.ids={n['name']:i for i,n in enumerate(self.nodes)}
        assert set(bones)=={self.nodes[j]['name'] for j in self.joints}
        self.bind=dict(zip(self.joints,self.arr(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)))
        self.meshes=[]
        for m in g['meshes']:
            p=m['primitives'][0];attrs=p['attributes'];assert set(attrs)=={'POSITION','NORMAL','TEXCOORD_0','WEIGHTS_0','JOINTS_0'}
            P=self.arr(attrs['POSITION'])@C
            J=self.arr(attrs['JOINTS_0']).astype(int)
            W=self.arr(attrs['WEIGHTS_0'])
            assert np.allclose(W.sum(1),1,atol=2e-6)
            weights=np.zeros((len(P),len(bones)))
            for k,j in enumerate(self.joints):
                n=self.nodes[j]['name']
                weights[:,list(bones).index(n)]=(W*(J==k)).sum(1)
            if m['name']=='sword': assert np.allclose(weights[:,list(bones).index('gripR')],1)
            F=self.arr(p['indices']).astype(int).reshape(-1,3)
            U=self.arr(attrs['TEXCOORD_0'])[F];U[:,:,1]=1-U[:,:,1]
            self.meshes.append(dict(P=P,W=weights,U=U,F=F))
        assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
        v=g['bufferViews'][g['images'][0]['bufferView']]
        im=self.bin[v['byteOffset']:v['byteOffset']+v['byteLength']]
        assert im==open('tmp/field.jpg','rb').read()
        self.clips={}
        for a in g['animations']:
            data={}
            for ch in a['channels']:
                s=a['samplers'][ch['sampler']];dest=ch['target']
                ts=np.round(self.arr(s['input']).ravel()*30,4)
                data[dest['node'],dest['path']]=self.arr(s['output'])
            assert np.all(np.diff(ts)>0) and abs(ts[-1]-lengths[a['name']])<1e-5
            self.clips[a['name']]=(ts,data)
    def pose(self,n,t):
        ts,data=self.clips[n]
        j=max(0,min(len(ts)-2,ts.searchsorted(t)-1))
        q=(t-ts[j])/(ts[j+1]-ts[j])
        def get(i,path,default):
            if (i,path) not in data:return self.nodes[i].get(path,default)
            a,b=data[i,path][j:j+2]
            if path=='rotation':
                d=a@b
                if d<0:b=-b;d=-d
                if d<.9995:
                    angle=acos(d)
                    return (a*sin((1-q)*angle)+b*sin(q*angle))/sin(angle)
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
        return f
def bend(f,joint,distal):
    a=f.rot(joint)@rest[joint][1]
    b=f.rot(distal)@rest[distal][1][:,0]
    return degrees(atan2(-a[:,1]@b,a[:,0]@b))
def maxturn(f,g):
    return max((angle((f.rot(p).T@f.rot(n)).T@g.rot(p).T@g.rot(n)),n) for n,(p,*_) in bones.items() if p)
def positionerr(f,g):
    return max(norm(g.pos(k)-f.pos(k)) for k in bones)
def reportfile(gl):
    o=gl.meshes
    ref=gl.pose('ready',0)
    rows=[];details=[];allturn=[];supported=0;edge=1000
    for n,(ts,channels) in gl.clips.items():
        fs=[gl.pose(n,t) for t in ts]
        err=max(positionerr(f,evaluate(o,n,t)) for f,t in zip(fs,ts))
        print(n,'pose err',err)
        for f in fs:
            assert norm(f.pos('root'))<1e-5 and angle(f.rot('root'))<.1
        ks=np.searchsorted(ts,frames(n))
        full=[fs[i] for i in ks]
        slip,low,count,margin=metrics(n,fs,ts,o)
        s2,l2,ct,m2=metrics(n,full,ts[ks],o)
        supported+=count
        if count:edge=min(edge,-margin)
        bends=[[bend(f,a+k,b+k) for f in fs for k in sides] for a,b in [('leg','shin'),('arm','fore')]]
        turns=[(*maxturn(a,b),i+1) for i,(a,b) in enumerate(zip(full,full[1:]))]
        limits=[item for item in turns if not (n=='roll' or n=='light' and 10<item[2]<=14 or n=='heavy' and 21<item[2]<=26)]
        allturn.extend(limits)
        rows.append(f'| {n} | {ts[-1]/30:.2f} | {len(ts)} | {max(slip,s2):.1f} | {max(0.,-low):.1f} | {min(bends[0]):.1f}–{max(bends[0]):.1f} | {min(bends[1]):.1f}–{max(bends[1]):.1f} | {max(turns)[0]:.1f} |')
        print(rows[-1],max(turns),max(limits,default=None))
        if n in ('ready','run'):
            e=positionerr(fs[0],fs[-1])
            # One-sided derivatives of the exported TRS interpolation at the seam
            h=.00005
            d1=d2=h/30
            start=gl.pose(n,h);end=gl.pose(n,ts[-1]-h)
            vel=max(norm((start.pos(k)-fs[0].pos(k))/d1-(fs[-1].pos(k)-end.pos(k))/d2) for k in bones)
            details.append(f'{n} loop closure is {1000*e:.3f} mm with {vel:.4f} m/s maximum joint velocity difference across the seam.')
            print(details[-1])
        else:
            assert max(positionerr(f,ref) for f in [fs[0],fs[-1]])<.00001
            assert max(maxturn(f,ref)[0] for f in [fs[0],fs[-1]])<.25
        if n=='heavy':
            tips=min(f.tip()[2] for f in fs)
            grip=max(norm(f.pos('gripL')-mix(f.pos('gripR'),f.tip(),-.097/.922)) for f,t in zip(fs,ts) if 6<=t<=32)
            print('heavy tip',tips,'grip error',grip)
        if n=='roll':
            print('roll floor',max(points(o[0],f)[:,2].min() for f in fs))
    print('peak turn',max(allturn),'support',supported,edge)
    return rows,details,max(allturn)[0],supported,edge,tips,grip
if __name__=='__main__':reportfile(File())
