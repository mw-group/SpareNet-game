"""Read and re-key the accepted binary, without reserializing any mesh data."""
import sys, json, struct, itertools
import numpy as np
sys.path.insert(0,'refs')
import controls as C, publish as Pub, form
from pathlib import Path
source=Path('refs/sw-caller.glb')
output=Path('out/sw-moves-caller.glb')
Q=Pub.Q

class File:
    def __init__(self,path=source):
        b=Path(path).read_bytes()
        magic,v,size,n,typ=struct.unpack_from('<4sIII4s',b)
        assert magic==b'glTF' and v==2 and size==len(b)
        self.g=g=json.loads(b[20:20+n]);self.buf=b[28+n:]
        self.joints=g['skins'][0]['joints'];self.names=[g['nodes'][i]['name'] for i in self.joints]
        self.parents={i:j for j,n in enumerate(g['nodes']) for i in n.get('children',[])}
        self.bind=self.get(g['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        self.nodes=g['nodes']
    def view(self,i):
        v=self.g['bufferViews'][i];o=v.get('byteOffset',0)
        return self.buf[o:o+v['byteLength']]
    def get(self,i):
        a=self.g['accessors'][i]
        r=np.frombuffer(self.view(a['bufferView']),{5126:'<f4',5123:'<u2',5121:'u1'}[a['componentType']])
        return r if a['type']=='SCALAR' else r.reshape(a['count'],-1)
    def channels(self,idx=0):
        a=self.g['animations'][idx]
        return {(c['target']['node'],c['target']['path']):self.get(a['samplers'][c['sampler']]['output']) for c in a['channels']}
    def models(self):
        meshes=[]
        for ni,m in enumerate(self.g['meshes']):
            pr=m['primitives'][0]
            a={k:self.get(i) for k,i in pr['attributes'].items()}
            P=a['POSITION']@Q*1000;F=self.get(pr['indices']).astype(int).reshape(-1,3)
            # Match the reference rig's vertex ids, including the weld at UV seams
            model=[form.body,form.stool][ni]()
            idx={tuple(p.round(2)):i for i,p in enumerate(model.p)}
            remap=np.array([idx[tuple(p)] if tuple(p) in idx else np.linalg.norm(model.p-p,axis=1).argmin() for p in P.round(2)])
            assert np.linalg.norm(model.p[remap]-P,axis=1).max()<.001
            tags={}
            for poly,tag in zip(model.f,model.tags):
                for tr in itertools.combinations(poly,3):tags[tuple(sorted(tr))]=tag
            model.tris=remap[F]
            model.zone=np.array([tags[tuple(sorted(face))] for face in model.tris])
            model.uv=a['TEXCOORD_0'][F].astype(float)*512
            model.p[remap]=P
            model.weights=np.zeros((len(model.p),len(self.joints)))
            for i,(j,w) in enumerate(zip(a['JOINTS_0'],a['WEIGHTS_0'])):
                model.weights[remap[i],j[w>0]]=w[w>0]
            assert np.allclose(model.weights.sum(1),1)
            meshes.append(model)
        return meshes
    def frames(self,i,ch=None):
        if ch is None:ch=self.channels(i)
        N=len(ch[1,'translation'])
        glob={0:np.repeat(np.eye(4)[None],N,axis=0)}
        for j in self.joints:
            m=glob[0].copy();q=ch[j,'rotation'].astype(float)
            x,y,z,w=(q/np.linalg.norm(q,axis=1)[:,None]).T
            a=np.zeros_like(w)
            skew=np.array([[a,-z,y],[z,a,-x],[-y,x,a]]).transpose(2,0,1)
            m[:,:3,:3]=(np.eye(3)+2*skew@(skew+np.eye(3)*w[:,None,None]))*ch[j,'scale'][:,None,:]
            m[:,:3,3]=ch[j,'translation'];glob[j]=glob[self.parents[j]]@m
        T=np.stack([glob[j] for j in self.joints],axis=1)@self.bind
        T[:,:,:3,:3]=Q.T@T[:,:,:3,:3]@Q
        T[:,:,:3,3]=T[:,:,:3,3]@Q*1000
        return T[:,:,:3,:]
    def write(self,clips):
        g=self.g
        start=min(s[k] for s in g['animations'][0]['samplers'] for k in ('input','output'))
        v0=g['accessors'][start]['bufferView']
        buf=bytearray(self.buf[:g['bufferViews'][v0]['byteOffset']])
        g['accessors']=g['accessors'][:start];g['bufferViews']=g['bufferViews'][:v0]
        g['animations']=[]
        def acc(x):
            a=np.ascontiguousarray(x,dtype='<f4')
            u=dict(bufferView=len(g['bufferViews']),componentType=5126,count=len(a),type='SCALAR' if a.ndim==1 else 'VEC'+str(a.shape[1]))
            if a.ndim==1:u.update(min=[0.],max=[float(a[-1])])
            g['accessors'].append(u)
            g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes))
            buf.extend(a.tobytes());return len(g['accessors'])-1
        for name,tracks in clips.items():
            anim=dict(name=name,channels=[],samplers=[]);g['animations'].append(anim)
            t=acc(np.arange(len(tracks[1,'translation']))/30.)
            for (i,path),vals in tracks.items():
                anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=i,path=path)))
                anim['samplers'].append(dict(input=t,output=acc(vals),interpolation='LINEAR'))
        g['buffers']=[dict(byteLength=len(buf))]
        desc=json.dumps(g,separators=(',',':'),allow_nan=False).encode()
        desc+=b' '*(-len(desc)%4)
        output.write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(desc)+len(buf)+28,len(desc),b'JSON')+desc+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
def skin(m,t):
    pal=(m.weights@t.reshape(len(C.bones),12)).reshape(-1,3,4)
    return (pal[:,:,:3]@m.p[:,:,None])[:,:,0]+pal[:,:,3]
