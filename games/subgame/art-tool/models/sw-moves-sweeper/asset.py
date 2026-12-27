"""Read-only source skin, exact glTF animation append, and independent game-space player."""
import sys,os,json,struct
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.abspath('refs'))
from motion import *
SOURCE='refs/sw-sweeper.glb'
DEST='out/sw-moves-sweeper.glb'
durations=dict(bow=51,sweep=105,nudge=45,hurt=18,clang=21,open=66,killed=48,rise=33,die=90)
order=list(bones)
F=np.eye(4);F[:3,:3]=turn(90)
def mat(p,r):
    M=np.eye(4);M[:3,:3]=r;M[:3,3]=p
    return M
def rotations(q):
    x,y,z,w=(q/np.linalg.norm(q,axis=-1,keepdims=True)).T
    a=np.array([[-y*y-z*z,x*y-z*w,x*z+y*w],[x*y+z*w,-x*x-z*z,y*z-x*w],[x*z-y*w,y*z+x*w,-x*x-y*y]])
    return I+2*np.moveaxis(a,-1,0)
def sample_times(n):
    # Quarter frames for fast interactions and tangent discontinuities
    extra={'bow':(2,13,27,35,37,50),'nudge':(3,12,19,28,39,44),
           'sweep':(3,21,31,70,93,104),'hurt':(2,10),'killed':(17,23,32,40),
           'clang':(1,7),'open':(3,23),'rise':(12,31),'die':(38,57,63,79)}
    b=np.arange(durations[n]+1,dtype=float)
    for a,z in zip(extra.get(n,())[::2],extra.get(n,())[1::2]):
        b=np.union1d(b,np.arange(a,z,.25))
    if n=='nudge':b=np.union1d(b,np.r_[12.6,19.8,24.6,39.5:45:.5])
    if n=='sweep':b=np.union1d(b,[18.6,25.5,31.2])
    if n in ('killed','bow'):b=np.union1d(b,[31.5])
    return b
class File:
    def __init__(self,path):
        raw=open(path,'rb').read()
        assert raw[:4]==b'glTF' and len(raw)==struct.unpack_from('<I',raw,8)[0]
        end=20+struct.unpack_from('<I',raw,12)[0]
        self.g=g=json.loads(raw[20:end]);self.buf=raw[end+8:]
        skin=g['skins'][0];nodes=g['nodes']
        self.ids=ids=[next(i for i in skin['joints'] if nodes[i]['name']==n) for n in order]
        self.inv=self.read(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)[[skin['joints'].index(i) for i in ids]].astype(float)
        self.rest=np.linalg.inv(self.inv)
        self.parents=[order.index(bones[n][0]) if bones[n][0] else -1 for n in bones]
        self.anim={}
        for a in g['animations']:
            data={}
            for c in a['channels']:
                s=a['samplers'][c['sampler']];target=c['target']
                assert s['interpolation']=='LINEAR'
                data[target['node'],target['path']]=self.read(s['output']).astype(float)
                t=self.read(s['input']).ravel().astype(float)*30
            tracks=[]
            for path,default in zip(['translation','rotation','scale'],[[0,0,0],[0,0,0,1],[1,1,1]]):
                tracks.append(np.stack([data.get((i,path),np.tile(nodes[i].get(path,default),(len(t),1))) for i in ids],axis=1))
            self.anim[a['name']]=[t,*tracks]
        verts=[];weights=[];tris=[];uv=[];base=0
        for m in sorted(g['meshes'],key=lambda m:m['name']):
            p=m['primitives'][0];a=p['attributes']
            pos=self.read(a['POSITION']).astype(float)
            faces=self.read(p['indices']).reshape(-1,3).astype(int)
            tris.append(base+faces);base+=len(pos)
            uv.append(self.read(a['TEXCOORD_0'])[faces]*1024.)
            W=np.zeros((len(pos),len(order)))
            np.add.at(W,(np.arange(len(pos))[:,None],self.read(a['JOINTS_0'])),self.read(a['WEIGHTS_0']))
            weights.append(W[:,[skin['joints'].index(i) for i in ids]])
            verts.append(pos@F[:3,:3].T)
        self.P=np.vstack(verts);self.W=np.vstack(weights)
        self.T=np.vstack(tris);self.U=np.vstack(uv)
        im=g['bufferViews'][g['images'][0]['bufferView']];x=im['byteOffset']
        self.jpg=self.buf[x:x+im['byteLength']]
        self.skinmap=(self.W[:,:,None]*np.column_stack((self.P,np.ones(len(self.P))))[:,None,:]).reshape(len(self.P),-1)
    def read(self,i):
        a=self.g['accessors'][i];b=self.g['bufferViews'][a['bufferView']]
        return np.frombuffer(self.buf,dtype={5121:'u1',5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],
            offset=b.get('byteOffset',0)+a.get('byteOffset',0),count=a['count']*{'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}[a['type']]).reshape(a['count'],-1)
    def skin(self,d):
        return self.skinmap@palette(d).transpose(0,2,1).reshape(-1,3)
    def local(self,name,t):
        times,p,q,s=self.anim[name]
        k=min(len(times)-2,max(0,np.searchsorted(times,t)-1))
        u=max(0,min(1,(t-times[k])/(times[k+1]-times[k])))
        # Quaternion slerp per glTF
        a=q[k];b=q[k+1]
        dot=(a*b).sum(1,keepdims=True)
        b=b*np.where(dot<0,-1,1)
        theta=np.arccos(np.clip(abs(dot),0.,1.-1.e-11))
        return mix(p[k],p[k+1],u),(a*np.sin((1-u)*theta)+b*np.sin(u*theta))/np.sin(theta),mix(s[k],s[k+1],u)
    def player(self,name,t):
        p,q,s=self.local(name,t)
        m=np.tile(np.eye(4),(len(order),1,1));m[:,:3,3]=p;m[:,:3,:3]=rotations(q)*s[:,None,:]
        for i,j in enumerate(self.parents):
            if j>=0:m[i]=m[j]@m[i]
        world=F@m@self.inv@F.T
        return {n:(a[:3,3]+a[:3,:3]@bones[n][1],a[:3,:3]) for a,n in zip(world,order)}
    def save(self,tracks):
        g=self.g.copy()
        # Trim all animation-only buffers and views. Everything else is retained verbatim.
        i=min(s['input'] for a in g['animations'] for s in a['samplers'])
        j=g['accessors'][i]['bufferView']
        buf=bytearray(self.buf[:g['bufferViews'][j]['byteOffset']])
        g['accessors']=g['accessors'][:i];g['bufferViews']=g['bufferViews'][:j]
        g['animations']=[]
        def add(values,kind):
            raw=np.asarray(values,dtype='<f4')
            g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=raw.nbytes))
            buf.extend(raw.tobytes())
            a=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(raw),componentType=5126)
            if kind=='SCALAR':a.update(min=[float(raw.min())],max=[float(raw.max())])
            g['accessors'].append(a)
            return len(g['accessors'])-1
        for name,(times,*trs) in tracks.items():
            t=add(times/30,'SCALAR')
            a=dict(name=name,channels=[],samplers=[]);g['animations'].append(a)
            for i,joint in enumerate(self.ids):
                for path,values in zip(['translation','rotation','scale'],trs):
                    raw=values[:,i]
                    a['channels'].append(dict(sampler=len(a['samplers']),target=dict(node=joint,path=path)))
                    a['samplers'].append(dict(input=t,output=add(raw,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        g['buffers']=[dict(byteLength=len(buf))]
        s=json.dumps(g,separators=(',',':')).encode()
        s+=b' '*(-len(s)%4)
        with open(DEST,'wb') as fp:
            fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
