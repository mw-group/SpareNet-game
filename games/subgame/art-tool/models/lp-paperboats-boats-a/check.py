"""Read both sets from disk. All figures here are from the exported GLBs."""
from pathlib import Path
import numpy as np
import json,struct,hashlib
from collections import Counter
ROOT=Path(__file__).resolve().parent

class File:
    def __init__(self,path):
        raw=path.read_bytes()
        magic,version,length,n,block=struct.unpack_from('<4s4I',raw)
        assert magic==b'glTF' and version==2 and length==len(raw)
        self.j=json.loads(raw[20:20+n])
        self.bin=raw[28+n:]
        j=self.j
        assert len(j['nodes'])==len(j['meshes'])==len(j['materials'])==1
        self.node=j['nodes'][0]
        self.mesh=j['meshes'][self.node['mesh']]
        self.p=self.mesh['primitives'][0]
        self.names=(self.node['name'],self.mesh['name'],j['materials'][self.p['material']]['name'])
        self.origin=self.node.get('translation',[0,0,0])
        assert self.node.get('rotation',[0,0,0,1])==[0,0,0,1] and self.node.get('scale',[1]*3)==[1]*3 and 'matrix' not in self.node
        self.pos=self.read(self.p['attributes']['POSITION']).astype(float)
        self.box=np.array([self.pos.min(0),self.pos.max(0)])
    def view(self,i):
        v=self.j['bufferViews'][i]; start=v.get('byteOffset',0)
        return self.bin[start:start+v['byteLength']]
    def read(self,i):
        a=self.j['accessors'][i]
        dtype={5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']]
        return np.frombuffer(self.view(a['bufferView']),dtype,offset=a.get('byteOffset',0)).reshape(a['count'],-1)
    def image(self):
        m=self.j['materials'][0]
        assert m['extensions']=={'KHR_materials_unlit':{}}
        t=m['pbrMetallicRoughness']
        assert t['baseColorTexture']=={'index':0} and t.get('baseColorFactor',[1]*4)==[1]*4
        assert len(self.j['textures'])==len(self.j['images'])==1
        im=self.j['images'][0]
        assert im['mimeType']=='image/jpeg'
        data=self.view(im['bufferView'])
        assert data[:2]==b'\xff\xd8'
        s=data.find(b'\xff\xc0')
        assert s>0 and struct.unpack_from('>HH',data,s+5)==(1024,1024)
        return data

def components(faces,n):
    group=np.arange(n)
    def find(a):
        while a!=group[a]:
            group[a]=group[group[a]]
            a=group[a]
        return a
    for a,b,c in faces:
        group[find(b)]=find(a)
        group[find(c)]=find(a)
    return np.array([find(a) for a in range(n)])

def dot(a,b):return np.sum(a*b,-1)
def point_segment(p,a,b):
    e=b-a
    t=np.clip(dot(p-a,e)/np.maximum(dot(e,e),1e-30),0,1)
    r=p-a-t[...,None]*e
    return dot(r,r)

def nearest(A,B):
    # Squared distance of disjoint triangles (vertex to face and edge to edge)
    D=np.full(len(A),1e5)
    for a,b in ((A,B),(B,A)):
        e=b[:,1]-b[:,0];f=b[:,2]-b[:,0]
        n=np.cross(e,f)
        for p in a.transpose(1,0,2):
            g=p-b[:,0]
            m=dot(n,n)
            u=dot(np.cross(g,f),n)
            v=dot(np.cross(e,g),n)
            D=np.minimum(D,np.where((u>=0)&(v>=0)&(u+v<=m),dot(g,n)**2/m,1e5))
            for j in range(3):D=np.minimum(D,point_segment(p,b[:,j],b[:,j-1]))
    for i in range(3):
        for j in range(3):
            e=A[:,i-1]-A[:,i]; f=B[:,j-1]-B[:,j]
            n=np.cross(e,f); m=dot(n,n)
            g=B[:,j]-A[:,i]
            u=dot(n,np.cross(g,f));v=dot(n,np.cross(g,e))
            D=np.minimum(D,np.where((m>1e-26)&(u>=0)&(u<=m)&(v>=0)&(v<=m),dot(g,n)**2/np.maximum(m,1e-26),1e5))
    return np.sqrt(D)

def clearance(pos,faces):
    t=pos[faces]
    n=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]); n/=np.linalg.norm(n,axis=-1,keepdims=True)
    lo=t.min(1);hi=t.max(1)
    mask=np.ones((len(t),len(t)),bool)
    for i in range(3):
        c=lo[:,None,i]-hi[:,i]<.015
        mask&=c&c.T
    i,j=np.where(np.triu(mask,1))
    keep=~(faces[i,:,None]==faces[j,None,:]).any(axis=(1,2))
    i,j=i[keep],j[keep]
    D=nearest(t[i],t[j])
    same=dot(n[i],n[j])>0
    print('closest disjoint',D.min(),'same hemisphere',D[same].min(),'count under 5 mm',np.sum(D<.005))
    for c in sorted(set(D[D<.005].round(6)))[:14]:
        k=np.where(D.round(6)==c)[0][0]
        print(c,'at',i[k],j[k],'similarity',dot(n[i[k]],n[j[k]]).round(2))
        print(t[i[k]].round(4),t[j[k]].round(4))

    return D.min()

def spacing(uv,ix):
    p,idx=np.unique(uv,axis=0,return_inverse=True)
    tri=idx.reshape(-1)[ix]
    groups=components(tri,len(p))
    edges=np.concatenate([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]])
    edges=np.unique(np.sort(edges,axis=1),axis=0)
    dist=1e6
    for g in np.unique(groups):
        a=edges[groups[edges[:,0]]!=g]
        q=p[groups==g]
        dd=point_segment(q[:,None],p[a[:,0]],p[a[:,1]])
        dist=min(dist,np.sqrt(dd.min()))
    return dist*1024

def inspect(f,full):
    assert f.j.get('extensionsUsed')==['KHR_materials_unlit']
    assert not {'animations','skins','cameras'}&set(f.j)
    assert set(f.p['attributes'])=={'NORMAL','TEXCOORD_0','POSITION'}
    assert len(f.mesh['primitives'])==1 and 'targets' not in f.p
    assert f.p.get('mode',4)==4
    ix=f.read(f.p['indices']).reshape(-1,3)
    norm=f.read(f.p['attributes']['NORMAL'])
    assert np.allclose(np.linalg.norm(norm,axis=-1),1,atol=1e-5)
    uv=f.read(f.p['attributes']['TEXCOORD_0']).astype(float)
    assert uv.min()>0 and uv.max()<1
    assert len(ix)<=2560
    pos,ind=np.unique(f.pos,axis=0,return_inverse=True)
    faces=ind.reshape(-1)[ix]
    groups=components(faces,len(pos))
    shells=len(np.unique(groups))
    edges=np.concatenate([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]])
    counts=Counter(map(tuple,edges))
    assert all(counts[a,b]==counts[b,a]==1 for a,b in counts)
    assert len(pos)-len(edges)//2+len(ix)==2 and shells==1
    t=pos[faces]
    assert np.sum(dot(t[:,0],np.cross(t[:,1],t[:,2])))>0
    shortest=np.linalg.norm(pos[edges[:,0]]-pos[edges[:,1]],axis=1).min()
    assert shortest>=.01
    gap=spacing(uv,ix)
    print('UV gap',gap,'minimum edge',shortest)
    assert gap>=8-1e-4
    if full:
        assert clearance(pos,faces)>=.005
    return len(ix),shells,shortest,gap

def run():
    rows=[];images=[];limits=[];uvs=[];indices=[];offset=0;positions=[]
    for i in range(6):
        name='boat%d-%d.glb'%(i//3,i%3)
        a=File(ROOT/'refs'/name);f=File(ROOT/'out'/name)
        print(name)
        assert a.names==f.names==('hard','hard','solid')
        assert a.origin==f.origin==[0,0,0]
        assert np.array_equal(a.box,f.box)
        images.append(f.image())
        count,shells,minlen,gap=inspect(f,True)
        uvs.append(f.read(f.p['attributes']['TEXCOORD_0']).astype(float))
        indices.append(f.read(f.p['indices']).reshape(-1,3)+offset)
        positions.append(f.pos)
        offset+=len(f.pos)
        if i>=3: assert np.array_equal(f.pos,positions[i-3])
        limits.append((minlen,gap))
        vec=lambda v:', '.join('%.6f'%x for x in v)
        rows.append(f'| {name} | {count} | {shells} | {vec(f.box[0])} | {vec(f.box[1])} | exact |')
    assert all(im==images[0] for im in images)
    assert images[0]==(ROOT/'tmp/pond.jpg').read_bytes()
    sha=hashlib.sha256(images[0]).hexdigest()
    minimum=min(t[0] for t in limits)
    space=spacing(np.concatenate(uvs),np.concatenate(indices))
    print('Combined atlas margin',space)
    assert space>=8
    pic=(ROOT/'out/sheet.png').read_bytes()
    assert pic[:8]==b'\x89PNG\r\n\x1a\n' and struct.unpack_from('>I',pic,16)[0]==1600
    text=f"""# Paperboats · Garden Pond

The build reads back each GLB and compares its names, bounds and origin with the corresponding reference. Coordinates below are GLB X, Y, Z in metres, with Y up. Both corners match exactly before rounding. In both sets every object and mesh is named `hard`, uses `solid`, and has an identity transform with origin (0, 0, 0). The bow points down Blender −Y, or GLB −Z.

| File | Triangles | Shells | Minimum | Maximum | Names, bounds and origin |
| --- | ---: | ---: | --- | --- | --- |
"""+"\n".join(rows)+f"""

One closed shell per boat after joining coincident UV and normal splits. Shortest mesh edge {minimum*1000:.2f} mm. No disjoint triangle pair comes within 5 mm. Each file has normals, one UV set, no vertex colours and one unlit base colour. All six embedded 1024 × 1024 JPEGs are byte-identical. Mirrored folds reuse the same print. The smallest gap between distinct atlas regions is {space:.2f} pixels.

JPEG SHA-256 `{sha}`

**Art note** — The small water beads repeat across mirrored folds. From far away the sag, dark tide line and torn silhouette carry the damage.

Rebuild from the project root with `node blender.mjs make.py`. The contact sheet uses emission renders of the reimported GLBs.
"""
    (ROOT/'out/notes.md').write_text(text)
if __name__=='__main__':run()
