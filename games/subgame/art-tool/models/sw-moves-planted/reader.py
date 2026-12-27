"""Read the actual shipped glTF with the supplied bind transform convention."""
from motion import *
import pack
def data(g,b,i):
    acc=g['accessors'][i];view=g['bufferViews'][acc['bufferView']]
    assert 'byteStride' not in view
    return np.frombuffer(b,dtype={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[acc['componentType']],count=acc['count']*dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)[acc['type']],offset=view.get('byteOffset',0)+acc.get('byteOffset',0)).reshape(acc['count'],-1)
def imagebytes(g,b):
    q=g['bufferViews'][g['images'][0]['bufferView']];i=q['byteOffset']
    return bytes(b[i:i+q['byteLength']])
def tracks(g,b,clip):
    out={}
    for ch in clip['channels']:
        j=ch['target']['node'];p=ch['target']['path'];s=clip['samplers'][ch['sampler']]
        assert s['interpolation']=='LINEAR'
        val=data(g,b,s['output']).astype(float)
        tt=data(g,b,s['input'])[:,0].astype(float)*30
        assert np.all(np.diff(tt)>0)
        if out:assert np.array_equal(ts,tt)
        ts=tt
        out[j,p]=val
    return ts,out
def basefile():
    return pack.read('refs/sw-planted.glb')
def unique_ids(m,g,b):
    src=data(g,b,g['meshes'][0]['primitives'][0]['attributes']['POSITION'])[:,[0,2,1]]*[1,-1,1]
    lookup={tuple(p):i for i,p in enumerate(np.array(m.p,dtype=np.float32))}
    inds=np.array([lookup[tuple(p)] for p in src])
    return inds
class Playback:
    def __init__(self,path='out/sw-moves-planted.glb'):
        from verify import trs
        from PIL import Image
        from io import BytesIO
        self.g,b=pack.read(path);g=self.g
        self.js=g['skins'][0]['joints']
        self.index={g['nodes'][i]['name']:i for i in self.js}
        self.nodes=g['nodes'];self.trs=trs
        self.inv=data(g,b,g['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        part=g['meshes'][0]['primitives'][0]
        def get(k):return data(g,b,part['attributes'][k])
        self.p=get('POSITION').astype(float);self.w=get('WEIGHTS_0');self.j=get('JOINTS_0')
        self.f=data(g,b,part['indices']).reshape(-1,3)
        self.uv=get('TEXCOORD_0')[self.f].astype(float)
        self.tex=np.array(Image.open(BytesIO(imagebytes(g,b))))
        self.clips={c['name']:tracks(g,b,c) for c in g['animations']}
    def read(self,n,t):
        ts,channels=self.clips[n]
        i=np.searchsorted(ts,t+.00006,side='right')-1
        u=0 if i==len(ts)-1 else clamp((t-ts[i])/(ts[i+1]-ts[i]))
        if u<.0001:u=0
        if u>.9999:i+=1;u=0
        nodes=[dict(v) for v in self.nodes]
        for (j,p),v in channels.items():
            r=v[i]
            if u:
                if p=='rotation':
                    st=acos(np.clip(r@v[i+1],-1,1))
                    if st<.001:r=unit(mix(r,v[i+1],u))
                    else:r=(sin((1-u)*st)*r+sin(u*st)*v[i+1])/sin(st)
                else:r=mix(r,v[i+1],u)
            nodes[j][p]=r
        w={}
        def rec(j,parent):
            w[j]=parent@self.trs(nodes[j])
            for child in nodes[j].get('children',[]):rec(child,w[j])
        for j in self.g['scenes'][0]['nodes']:rec(j,np.eye(4))
        skin=(np.array([w[j] for j in self.js])@self.inv)
        P=(skin[self.j]*self.w[:,:,None,None]).sum(1)
        xyz=(P[:,:3,:3]@self.p[:,:,None])[:,:,0]+P[:,:3,3]
        return xyz[:,[0,2,1]]*[1,-1,1],{k:w[i][[0,2,1],3]*[1,-1,1] for k,i in self.index.items()},skin
    def mesh(self,n,t):return (self.read(n,t)[0],self.f,self.uv,self.tex)
