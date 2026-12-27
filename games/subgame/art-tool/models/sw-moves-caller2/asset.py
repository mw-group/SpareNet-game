"""Replace only the glTF animation block. Playback reads the actual float32 accessors."""
import struct,json
from pathlib import Path
import numpy as np
import motion as M
from publish import Q
SOURCE=Path('refs/sw-caller.glb')
OUT=Path('out/sw-moves-caller2.glb')

def mat(q):
    x,y,z,w=M.unit(q)
    u=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    return np.eye(3)+2*u@(u+np.eye(3)*w)

class File:
    def __init__(self,path=OUT):
        b=Path(path).read_bytes()
        magic,version,size,n,t=struct.unpack_from('<4sIII4s',b)
        assert (magic,version,size,t)==(b'glTF',2,len(b),b'JSON')
        self.g=g=json.loads(b[20:20+n])
        self.buf=b[28+n:]
        assert len(self.buf)==g['buffers'][0]['byteLength']
        self.names=[n['name'] for n in g['nodes']]
        self.ids={n:i for i,n in enumerate(self.names)}
        self.parents={i:j for j,n in enumerate(g['nodes']) for i in n.get('children',[])}
        self.data={};self.keys={};self.times={}
        for a in g['animations']:
            channels={}
            for c in a['channels']:
                sampler=a['samplers'][c['sampler']]
                assert sampler['interpolation']=='LINEAR'
                time=self.get(sampler['input']).ravel()
                frames=(time.astype(float)*30).round(4)
                assert (np.diff(frames)>0).all()
                integer=frames==np.floor(frames)
                assert np.array_equal(frames[integer],np.arange(M.clips[a['name']]+1))
                target=c['target']
                key=(self.names[target['node']],target['path'])
                self.times[a['name'],key]=frames
                self.keys[a['name'],key]=keys=self.get(sampler['output'])
                channels[key]=keys[integer]
            self.data[a['name']]=channels
        skin=g['skins'][0]
        self.joints=skin['joints']
        self.inv=self.get(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        self.meshes=[]
        self.compact=[]
        for m in g['meshes']:
            pr=m['primitives'][0];attr=pr['attributes']
            p,n,u,j,w=[self.get(attr[s]) for s in ('POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0')]
            faces=self.get(pr['indices']).reshape(-1,3)
            self.meshes.append((p,n,u,j,w,faces))
            xyz,sel,idx=np.unique(p,axis=0,return_index=True,return_inverse=True)
            idx=idx.reshape(-1)
            assert np.allclose(w[sel][idx],w) and np.array_equal(j[sel][idx],j)
            wt=np.zeros((len(xyz),len(self.joints)))
            np.add.at(wt,(np.arange(len(xyz))[:,None],j[sel]),w[sel])
            fs=idx[faces]
            names=np.array(list(M.bones))
            self.compact.append((np.c_[xyz,np.ones(len(xyz))],wt,n[sel]@Q,fs,u[faces]*512,names[np.argmax(wt[fs].sum(1),axis=1)]))
    def view(self,i):
        v=self.g['bufferViews'][i];o=v.get('byteOffset',0)
        return self.buf[o:o+v['byteLength']]
    def get(self,i):
        a=self.g['accessors'][i]
        v=self.view(a['bufferView'])
        return np.frombuffer(v,{5126:'<f4',5123:'<u2',5121:'u1'}[a['componentType']]).reshape(a['count'],-1)
    def play(self,clip,t):
        tracks=self.data[clip]
        world=[]
        for i in [0]+self.joints:
            n=self.names[i]
            def key(path,default):
                if (n,path) not in tracks:return default
                if int(t)==t:return tracks[n,path][int(t)]
                key=clip,(n,path)
                frames=self.times[key]
                k=frames.searchsorted(t)
                x,y=self.keys[key][k-1:k+1].astype(float)
                frac=(t-frames[k-1])/(frames[k]-frames[k-1])
                if path=='rotation':
                    angle=np.arccos(np.clip(M.unit(x)@M.unit(y),-1,1))
                    if angle>1.e-6:
                        return M.unit(x*np.sin((1-frac)*angle)+y*np.sin(frac*angle))
                return x+(y-x)*frac
            m=np.eye(4)
            m[:3,:3]=mat(np.array(key('rotation',[0,0,0,1]),float))*key('scale',1.)
            m[:3,3]=key('translation',0.)
            world.append(world[self.parents[i]]@m if i else m)
        skin=(np.array(world[1:])@self.inv)[:,:3,:]
        pieces=[]
        for xyz,w,n,fs,u,tags in self.compact:
            pal=(w@skin.reshape(len(skin),12)).reshape(-1,3,4)
            points=(pal@xyz[:,:,None])[:,:,0]@Q*1000
            pieces.append((points,n,fs,u,tags))
        return np.array(world),pieces

def build():
    src=File(SOURCE)
    g=src.g
    first=src.data['idle']
    start=min([s['input'] for s in g['animations'][0]['samplers']])
    del g['bufferViews'][g['accessors'][start]['bufferView']:]
    del g['accessors'][start:]
    g['animations']=[]
    v=g['bufferViews'][-1]
    buf=bytearray(src.buf[:v['byteOffset']+v['byteLength']])
    def channel(values):
        a=np.ascontiguousarray(values,dtype='<f4')
        buf.extend(b'\0'*(-len(buf)%4))
        params=dict(bufferView=len(g['bufferViews']),componentType=5126,count=len(a),
                    type='SCALAR' if a.ndim==1 else 'VEC'+str(a.shape[1]))
        if a.ndim==1:params.update(min=[float(a.min())],max=[float(a.max())])
        g['accessors'].append(params)
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes))
        buf.extend(a.tobytes())
        return len(g['accessors'])-1
    for name,T in M.clips.items():
        a=dict(name=name,samplers=[],channels=[])
        g['animations'].append(a)
        ts=channel(np.arange(T+1)/30.)
        if name=='turn':extra=channel(np.r_[0.,.25,1:T,T-.25,float(T)]/30)
        for (node,path),values in M.tracks(name).items():
            timing=ts
            if (node,path) in first:
                e=first[node,path]
                if np.dot(values[0],e[0])<0 and path=='rotation':values*=-1
                # Let the original tangent flow into both takes. In particular
                # the accepted right fingers are mid-way through a gentle curl.
                tangent=(e[1].astype(float)-e[-2])*.5
                for i in range(2,15):
                    for sign in (1,-1):
                        key=i if sign==1 else T-i
                        weight=(i-1)/13
                        d=sign*i*(1-weight*weight)**3
                        values[key]+=d*tangent
                        if path=='rotation':values[key]=M.unit(values[key])
                if name=='turn' and node.startswith(('leg','shin','foot')):
                    # A quarter frame on each side of the splice lets the shoes
                    # pick up inverse game yaw without a whole frame of drag.
                    assert np.array_equal(e[1],e[0]) and np.array_equal(e[-2],e[0])
                    values=np.vstack((e[:2],values[1:-1],e[-2:]))
                    timing=extra
                else:values[[0,1,-2,-1]]=e[[0,1,-2,-1]]
                if node=='root':values[:]=e[0]
            assert np.max(abs(values[0]-values[-1]))<1e-6
            a['channels'].append(dict(sampler=len(a['samplers']),target=dict(node=src.ids[node],path=path)))
            a['samplers'].append(dict(input=timing,output=channel(values),interpolation='LINEAR'))
    g['buffers'][0]['byteLength']=len(buf)
    desc=json.dumps(g,separators=(',',':'),allow_nan=False).encode('utf8')
    desc+=b' '*(-len(desc)%4)
    OUT.write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(desc)+len(buf)+28,len(desc),b'JSON')+desc+struct.pack('<I4s',len(buf),b'BIN\x00')+buf)
    print('Baked',OUT,OUT.stat().st_size)
