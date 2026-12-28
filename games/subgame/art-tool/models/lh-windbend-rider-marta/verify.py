"""Read the shipped files again, compare to original, and write production notes."""
import io,os,struct,json
from collections import defaultdict
import numpy as np
from PIL import Image
class Model:
    def __init__(self,path):
        with open(path,'rb') as stream:
            magic,version,total,n,typ=struct.unpack('<4sIIII',stream.read(20))
            assert version==2 and magic==b'glTF' and total==os.path.getsize(path)
            self.j=j=json.loads(stream.read(n))
            size,btype=struct.unpack('<II',stream.read(8))
            self.b=stream.read(size)
        self.skin=j['skins'][0]
        self.bones=[j['nodes'][i]['name'] for i in self.skin['joints']]
        self.meshes=[m['name'] for m in j['meshes']]
        self.times={}
        self.samples={}
        for a in j['animations']:
            name=a['name']
            self.samples[name]=data=[]
            for c in a['channels']:
                s=a['samplers'][c['sampler']]
                times,values=[self.acc(s[k]) for k in ('input','output')]
                assert (np.diff(times[:,0])>0).all()
                data.append((c['target'],s.get('interpolation','LINEAR'),times.tobytes(),values.tobytes()))
            t=np.concatenate([self.acc(s['input'])[:,0] for s in a['samplers']])
            self.times[name]=float(t.min()),float(t.max())
        self.pos=np.vstack([self.acc(q['attributes']['POSITION']) for m in j['meshes'] for q in m['primitives']])
    def view(self,i):
        v=self.j['bufferViews'][i]
        off=v.get('byteOffset',0)
        return self.b[off:off+v['byteLength']]
    def acc(self,i):
        a=self.j['accessors'][i];v=self.view(a['bufferView'])
        n=dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)[a['type']]
        return np.frombuffer(v,{5126:'<f4',5123:'<u2',5121:'u1'}[a['componentType']],count=n*a['count'],offset=a.get('byteOffset',0)).reshape(-1,n)
def components(tri):
    adjacency=defaultdict(set)
    for i,face in enumerate(tri):
        for p in face:adjacency[tuple(p)].add(i)
    seen=set()
    for i in range(len(tri)):
        if i in seen:continue
        shell=[i];seen.add(i)
        for k in shell:
            for p in tri[k]:
                for b in adjacency[tuple(p)]-seen:
                    seen.add(b);shell.append(b)
        yield shell
src=Model('refs/rider-marta.glb');dst=Model('out/lh-windbend-rider-marta.glb')
j=dst.j
assert src.samples==dst.samples and src.times==dst.times
assert src.j['nodes']==j['nodes'] and src.meshes==dst.meshes and src.bones==dst.bones
assert np.array_equal(src.acc(src.skin['inverseBindMatrices']),dst.acc(dst.skin['inverseBindMatrices']))
assert np.allclose([src.pos[:,1].min(),src.pos[:,1].max()],[dst.pos[:,1].min(),dst.pos[:,1].max()],rtol=0,atol=1e-6)
assert not any(k in j for k in ('extensionsUsed','cameras','lights'))
assert len(j['images'])==len(j['textures'])==1
im=Image.open(io.BytesIO(dst.view(j['images'][0]['bufferView'])))
assert im.format=='JPEG' and im.size==(1024,1024)
im.load()
ps=[];ts=[];ws={};nw=0
for m in j['meshes']:
    for pr in m['primitives']:
        attrs=pr['attributes']
        assert set(attrs)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'} and 'targets' not in pr
        P,N,U,J,W=[dst.acc(attrs[k]) for k in ('POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0')]
        assert np.allclose(np.linalg.norm(N,axis=1),1,atol=1e-5)
        assert W.min()>=0 and np.allclose(W.sum(1),1) and J.max()<len(dst.bones)
        nw=max(nw,int((W>0).sum(1).max()))
        for p,b,w in zip(P,J,W):
            key=tuple(p)
            val=tuple(zip(b,w))
            if key in ws:assert val==ws[key],('skin discontinuity',key)
            ws[key]=val
        I=dst.acc(pr['indices']).reshape(-1,3)
        ps.append(P[I]);ts.append(U[I]*1024)
        mat=j['materials'][pr['material']]
        assert mat['name']==('lit_shine' if m['name']=='frame-light' else 'solid')
        assert mat['pbrMetallicRoughness']['baseColorTexture']['index']==0
P=np.concatenate(ps);U=np.concatenate(ts)
assert len(P)<=4000 and U.min()>=0 and U.max()<=1024
edge=np.linalg.norm(np.roll(P,1,axis=1)-P,axis=-1)
assert edge.min()>=.008
shellcount=[len(list(components(p))) for p in ps]
uvboxes=[]
for island in components(U):
    pts=U[island].reshape(-1,2)
    uvboxes.append((pts.min(0),pts.max(0)))
gap=min(np.linalg.norm(np.maximum(np.maximum(a-d,c-b),0)) for i,(a,b) in enumerate(uvboxes) for c,d in uvboxes[i+1:])
assert gap>=8
area=abs(np.linalg.det(U[:,1:]-U[:,:1]))*.5
assert area.min()>.1
print('triangles',len(P),'min edge',edge.min(),'islands',len(uvboxes),'UV bbox margin',gap,'area',sum(area)/1024**2)
assert Image.open('out/sheet.png').size==(1600,1216)
notes=f"""# Marta · Windbend

{len(P):,} triangles across `frame` ({len(ps[0]):,}) and `frame-light` ({len(ps[1])}). One embedded 1024 × 1024 JPEG supplies both `solid` and `lit_shine`. The {len(uvboxes)} UV islands use {area.sum()/1024**2:.1%} of the map with at least {gap:.1f} px between bounding boxes.

{sum(shellcount)} loose shells after welding UV splits per object. The rider is one continuous shell. The motorcycle has {shellcount[0]-1} solid parts and {shellcount[1]} lamps. The two lamps share their rims with the bodywork, giving {len(list(components(P)))} connected surfaces if the two objects are welded together. Wheels are external.

## GLB comparison

Read both GLBs from disk. Both span {dst.pos[:,1].min():.6f}–{dst.pos[:,1].max():.6f} m vertically in the rest pose. Mesh names match ({', '.join(src.meshes)}). All {len(src.bones)} bone names, parent links, rest transforms and inverse bind matrices match. Maximum influences per vertex is {nw}.

{', '.join(src.bones)}

All six names, channels, key times and sampled values match byte for byte. Durations below use the last key minus the first.

| Clip | Source range (s) | Source length (s) | Export length (s) |
| --- | ---: | ---: | ---: |
"""
for name,(lo,hi) in src.times.items():
    start,end=dst.times[name]
    notes+=f'| {name} | {lo:.6f}–{hi:.6f} | {hi-lo:.6f} | {end-start:.6f} |\n'
notes+="""
## Remaining compromises

The source hands leave the grips in parts of wait, cheer and stunt. I kept that timing and placement. There is still some cloth pinching at the hips and behind the knees in stunt, and limb overlap in the tight fall tuck. The plate softens first at distance.

Rebuild with `node blender.mjs make.py`. The script imports the original rig, builds and paints the replacement, carries over the sampled tracks, then reimports the GLB for the flat-textured sheet. Add `-- inspect` for extra motion, visibility and chase-camera checks.
"""
open('out/notes.md','w').write(notes)
