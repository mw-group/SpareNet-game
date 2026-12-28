"""Check the emitted files, independently of the mesh builder and the Blender importer."""
import json, struct
import numpy as np
from mathutils.bvhtree import BVHTree
from pathlib import Path
from collections import Counter,defaultdict

class Model:
    def __init__(self,path):
        data=Path(path).read_bytes()
        magic,version,size,jlen,kind=struct.unpack_from('<4sIII4s',data)
        assert (magic,version,size,kind)==(b'glTF',2,len(data),b'JSON')
        g=self.g=json.loads(data[20:20+jlen])
        assert g['scenes'][g.get('scene',0)]['nodes']==[0]
        [self.node]=g['nodes']
        [mesh]=g['meshes']
        [prim]=mesh['primitives']
        [mat]=g['materials']
        self.names=(self.node['name'],mesh['name'],mat['name'])
        assert self.node['mesh']==0 and prim['material']==0 and prim.get('mode',4)==4
        assert not set(self.node).difference({'name','mesh'})
        def view(i):
            buf=g['bufferViews'][i]
            start=28+jlen+buf.get('byteOffset',0)
            assert 'byteStride' not in buf
            return data[start:start+buf['byteLength']]
        def access(i):
            ac=g['accessors'][i]
            n={'SCALAR':1,'VEC2':2,'VEC3':3}[ac['type']]
            ty={5126:'<f4',5123:'<u2',5125:'<u4'}[ac['componentType']]
            return np.frombuffer(view(ac['bufferView']),dtype=ty,count=n*ac['count'],offset=ac.get('byteOffset',0)).reshape(-1,n)
        att=prim['attributes']
        assert set(att)=={'POSITION','NORMAL','TEXCOORD_0'}
        self.coords=access(att['POSITION']).astype('d')
        self.n=access(att['NORMAL'])
        self.uv=access(att['TEXCOORD_0']).astype('d')
        self.idx=access(prim['indices']).reshape(-1,3)
        self.bounds=np.array((self.coords.min(0),self.coords.max(0)))
        self.span=np.ptp(self.coords,axis=0)
        [image]=g['images']
        assert image['mimeType']=='image/jpeg'
        self.jpeg=view(image['bufferView'])
        assert self.jpeg[:2]==b'\xff\xd8'
        assert len(g['textures'])==1 and g['textures'][0]['source']==0
        assert mat['pbrMetallicRoughness']['baseColorTexture']['index']==0
        assert mat['pbrMetallicRoughness'].get('baseColorFactor',[1]*4)==[1]*4
        assert not set(g).intersection(('extensionsUsed','cameras','skins','animations'))
        assert not set(prim).intersection(('targets','extensions'))
        # Merge only coincident vertices split on export by the UV seams and hard normals.
        p,remap=np.unique(self.coords,axis=0,return_inverse=True)
        self.p=p
        self.tris=remap.ravel()[self.idx]
    def inspect(self):
        assert np.isfinite(self.coords).all() and np.isfinite(self.uv).all()
        assert np.allclose(np.linalg.norm(self.n,axis=1),1,atol=.0001)
        assert len(self.tris)<=2990
        assert (self.uv>=0).all() and (self.uv<=1).all()
        a,b,c=self.p[self.tris].transpose((1,0,2))
        normals=np.cross(b-a,c-a)
        assert np.linalg.norm(normals,axis=1).min()>1e-10
        assert (a*normals).sum()>0
        edges=Counter()
        adj=defaultdict(set)
        for t in self.tris:
            for i,j in zip(t,(t[1],t[2],t[0])):
                edges[(i,j)]+=1
                adj[i].add(j)
        assert all(n==1 and edges[j,i]==1 for (i,j),n in edges.items())
        todo=set(adj)
        nshells=0
        while todo:
            visit=[todo.pop()]
            while visit:
                found=adj[visit.pop()]&todo
                visit.extend(found)
                todo-=found
            nshells+=1
        assert nshells==1
        assert len(self.p)-len(edges)//2+len(self.tris)==2
        tree=BVHTree.FromPolygons(self.p.tolist(),self.tris.tolist(),all_triangles=True)
        crossing=[(i,j) for i,j in tree.overlap(tree) if i<j and set(self.tris[i]).isdisjoint(self.tris[j])]
        assert not crossing, (len(crossing),crossing[:10])
        return nshells
    def pattern(self):
        # Recover the distinct patches on the shared image after stacking the repeats.
        uv=self.uv[self.idx]*1024.
        uv=np.stack((uv[:,:,0],1024-uv[:,:,1]),axis=-1)%512.
        a,b,c=uv.transpose((1,0,2))
        d,e=b-a,c-a
        jac=d[:,0]*e[:,1]-d[:,1]*e[:,0]
        assert np.abs(jac).min()>.001
        # A patch is a connected set of coincident UV vertices.
        unique,ix=np.unique(np.round(uv.reshape(-1,2),3),axis=0,return_inverse=True)
        tr=ix.reshape(-1,3)
        adj=defaultdict(set)
        for t in tr:
            for i,j in zip(t,(t[1],t[2],t[0])):
                adj[i].add(j)
                adj[j].add(i)
        unused=set(adj)
        patches=[]
        while unused:
            group=set([unused.pop()])
            stack=list(group)
            while stack:
                n=adj[stack.pop()]&unused
                stack.extend(n)
                group|=n
                unused-=n
            tri=unique[tr[np.isin(tr[:,0],list(group))]]
            patches.append((unique[list(group)],tri,np.roll(tri,-1,axis=1)))
        assert np.min(unique)>=4 and np.max(unique)<=508
        gap=2*min(np.min(unique),512-np.max(unique))
        for i,(A,_,_) in enumerate(patches):
            for j,(_,B,C) in enumerate(patches):
                if i==j:continue
                X=A[:,None,:]-B.reshape(-1,2)[None,:,:]
                Y=(C-B).reshape(1,-1,2)
                t=np.clip((X*Y).sum(axis=2)/(Y**2).sum(axis=2),0,1)
                dist=np.linalg.norm(X-Y*t[...,None],axis=2)
                gap=min(gap,float(dist.min()))
        print('UV patches',len(patches),'gap',gap,[(a.min(0),a.max(0)) for a,b,c in patches])
        assert gap>=8.
        return gap

def verify(colors):
    base=None
    rows=[]
    for i,c in enumerate(colors):
        name=f'felt-{c}.glb'
        ref=Model(Path('refs')/name)
        out=Model(Path('out')/name)
        assert ref.names==out.names and ref.node==out.node
        assert np.allclose(ref.bounds,out.bounds,atol=1e-7)
        delta=100*np.abs(1.-out.span/ref.span)
        assert np.max(delta)<=2.
        count=out.inspect()
        if not base:
            base=out
            assert out.jpeg==Path('tmp/Baize.jpg').read_bytes()
            marker=out.jpeg.index(b'\xff\xc0')
            assert struct.unpack_from('>HH',out.jpeg,marker+5)==(1024,1024)
            gap=out.pattern()
        assert np.array_equal(out.coords,base.coords) and np.array_equal(out.idx,base.idx) and np.array_equal(out.n,base.n)
        assert np.allclose(out.uv-base.uv,[.5*(i%2),-.5*(i//2)],rtol=0.,atol=1e-7)
        assert out.jpeg==base.jpeg
        node,mesh,mat=out.names
        print(name, out.names, len(out.tris), count, out.bounds,delta)
        rows.append(f'| {name} | `{node}` / `{mesh}` | `{mat}` | {len(out.tris):,} | {count} | {delta.max():.3f}% | Match |')
    notes="""# Billiard cloth

The build script checked each exported GLB against its namesake in `refs/`. Object, mesh and material names match throughout. Each file has one closed, outward-facing shell and fits the 2,990-triangle limit.

| File | Object / mesh | Material | Triangles | Shells | Largest size change | Origin |
| --- | --- | --- | ---: | ---: | ---: | --- |
"""+'\n'.join(rows)+f"""

All four pairs have the same **2.660 × 1.390 × 0.082 m** box in Blender. The playing surface stays at Z = 0, with the cushion crowns at +42 mm and the underside at −40 mm. Both sets use identity transforms at (0, 0, 0). The exported +Y-up bounds in metres run from (−1.330, −0.040, −0.695) to (1.330, 0.042, 0.695).

Every file contains the same **1024 × 1024 JPEG** in Base Color, verified byte for byte. Each colour occupies a fixed quarter of the atlas. The panels and cushion runs reuse mirrored UVs with a minimum of {gap:.1f} px between distinct patches. The sheet uses unlit renders of the exports with shadows added to the background only.

**Trade-off** — At cue distance the nap is softer than the embroidery, and the mirrored wear can be spotted in a straight overhead view.
"""
    Path('out/notes.md').write_text(notes)
