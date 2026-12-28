"""Inspect the actual GLB streams. Seam-split glTF vertices are welded by position
for the connectivity tests. All distances in metres or full resolution pixels."""
import numpy as np
import struct,hashlib,json
from pathlib import Path
from collections import defaultdict
from mathutils import Vector, geometry
from mathutils.bvhtree import BVHTree
import bpy

class Asset:
    def __init__(self,path):
        raw=Path(path).read_bytes()
        assert raw[:4]==b'glTF'
        n=struct.unpack_from('<I',raw,12)[0]
        s=self.scene=json.loads(raw[20:20+n])
        self.buf=raw[28+n:]
        self.p=s['meshes'][0]['primitives'][0]
        self.points=self.attr('POSITION')
        self.box=np.array([self.points.min(0), self.points.max(0)])
        self.names=tuple(tuple(o['name'] for o in s[group]) for group in ['nodes','meshes','materials'])
        self.origins=[o.get('translation',[0,0,0]) for o in s['nodes']]
        assert all(not ({'rotation','scale','matrix'}&o.keys()) for o in s['nodes'])
    def view(self,i):
        view=self.scene['bufferViews'][i]
        start=view.get('byteOffset',0)
        return self.buf[start:start+view['byteLength']]
    def acc(self,i):
        a=self.scene['accessors'][i]
        ar=np.frombuffer(self.view(a['bufferView']),{5126:'<f4',5123:'<u2',5125:'<u4'}[a['componentType']],offset=a.get('byteOffset',0))
        return ar.reshape(a['count'],-1)
    def attr(self,name):
        return self.acc(self.p['attributes'][name])
    def test(self,reference):
        s=self.scene;p=self.p
        assert self.names==reference.names and self.origins==reference.origins
        assert np.array_equal(self.box,reference.box)
        assert s['scenes'][0]['nodes']==[0] and s['nodes'][0]['mesh']==0
        assert not ({'skins','cameras','extensions','animations'}&s.keys())
        assert len(s['meshes'][0]['primitives'])==1 and p['material']==0
        assert set(p['attributes'])=={'POSITION','NORMAL','TEXCOORD_0'}
        assert np.allclose(np.linalg.norm(self.attr('NORMAL'),axis=1),1.,atol=.001)
        assert 'targets' not in p and 'extensions' not in p
        mat=s['materials'][0]
        assert mat['pbrMetallicRoughness']['baseColorTexture']['index']==0
        assert s['textures'][0]['source']==0
        assert len(s['images'])==1 and s['images'][0]['mimeType']=='image/jpeg'
        tex=self.view(s['images'][0]['bufferView'])
        assert tex==Path('tmp/paper.jpg').read_bytes()
        self.sha=hashlib.sha256(tex).hexdigest()
        self.indices=self.acc(self.p['indices']).reshape(-1,3)
        assert len(self.indices)<=2560
        vertices,inv=np.unique(self.points,axis=0,return_inverse=True)
        faces=inv.ravel()[self.indices]
        self.stats=topology(vertices,faces)
        return self.attr('TEXCOORD_0')[self.indices].astype('d')*1024

def topology(points,faces):
    links=defaultdict(set)
    directed=set()
    for a,b,c in faces:
        for u,v in ((a,b),(b,c),(c,a)):
            assert u!=v and (u,v) not in directed
            links[u].add(v)
            directed.add((u,v))
    assert all((v,u) in directed for u,v in directed)
    remain=set(links);shells=0
    while remain:
        active=[remain.pop()]
        while active:
            n=active.pop()
            active.extend(links[n]&remain)
            remain-=links[n]
        shells+=1
    assert shells==1 and len(points)-len(directed)//2+len(faces)==2
    T=points[faces].astype('d')
    area=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])
    vol=(area*T[:,0]).sum()/6
    assert vol>0
    assert np.linalg.norm(area,axis=1).min()>1.e-6
    shortest=np.linalg.norm(T-np.roll(T,1,axis=1),axis=2).min()
    assert shortest>.010
    xyz=[Vector(p) for p in points]
    geom=[[xyz[v] for v in face] for face in faces]
    mesh=BVHTree.FromPolygons(xyz,faces,all_triangles=True)
    collisions=[(a,b) for a,b in mesh.overlap(mesh) if a<b and not set(faces[a]).intersection(faces[b])]
    assert not collisions,collisions
    # Distance between disjoint faces where boxes are close
    near=BVHTree.FromPolygons(xyz,faces,all_triangles=True,epsilon=.0052)
    close=[]
    for a,b in near.overlap(near):
        if a>=b or set(faces[a]).intersection(faces[b]):continue
        if np.dot(area[a],area[b])<=0: continue
        A=geom[a];B=geom[b]
        gap=min((geometry.closest_point_on_tri(p,*Y)-p).length for X,Y in ((A,B),(B,A)) for p in X)
        for i in range(3):
            for j in range(3):
                e=A[i],A[i-1]; f=B[j],B[j-1]
                pts=geometry.intersect_line_line(*e,*f)
                if pts and (pts[0]-pts[1]).length<gap:
                    if all((r-x).dot(r-y)<0 for r,(x,y) in zip(pts,(e,f))):
                        gap=(pts[0]-pts[1]).length
        if gap<.005:
            close.append((a,b,round(gap,6),np.round(T[a].mean(0),3).tolist(),np.round(T[b].mean(0),3).tolist()))
    print('near contacts',len(close),sorted(close,key=lambda x:x[2])[:5])
    return (shells,shortest,len(close))

def charts(alluv):
    # Treat coincident mirror copies as one island. For each chart find its
    # boundary segments, then test distances against all other chart edges.
    pieces=[]
    for tile in alluv:
        u,v=np.mean(tile,axis=1).T
        u%=512;v=(v-2)%340
        # local coordinates inside an ink / damage cell
        masks=[v<185,(v>=185)&(u<78)&(v<239),(v>=185)&(u>=78)&(u<107)&(v<215),
               (v>=185)&(u>331)&(v<288),(v>=288)&(u>331)]
        masks.append(~np.logical_or.reduce(masks))
        for k,m in enumerate(masks):
            tri=tile[m]
            s=tri[:,1]-tri[:,0];t=tri[:,2]-tri[:,0]
            area=s[:,0]*t[:,1]-s[:,1]*t[:,0]
            assert min(abs(area))>.00001
            edges=defaultdict(set)
            for i,tr in enumerate(tri):
                for f in range(3):
                    a,b=tuple(tr[f]),tuple(tr[f-1])
                    edges[tuple(sorted((a,b)))].add((1 if a<b else -1)*(1 if area[i]>0 else -1))
            outline=np.array([e for e,w in edges.items() if len(w)==1])
            pieces.append((k,outline))
    gap=100
    # Compute actual occupancy by merging scanline intervals for paired UVs.
    coverage=np.zeros((1024,1024),'?')
    for tile in alluv:
        for tr in tile:
            (l,t),(r,b)=np.floor([tr.min(0),tr.max(0)]).astype(int)
            y,x=np.mgrid[t:b+1,l:r+1]+.5
            e=np.array([(x-p[0])*(q[1]-p[1])-(y-p[1])*(q[0]-p[0]) for p,q in zip(tr,np.roll(tr,1,axis=0))])
            coverage[t:b+1,l:r+1]|=np.all(e>=0,axis=0)|np.all(e<=0,axis=0)
    total=coverage.mean()*100
    for i,(k,outline) in enumerate(pieces):
        p=np.unique(outline.reshape(-1,2),axis=0)[:,None,:]
        for j,(h,other) in enumerate(pieces):
            if i==j:continue
            low=other.min((0,1));high=other.max((0,1))
            if np.any(p.min((0,1))>high+gap) or np.any(p.max((0,1))<low-gap):continue
            b=other[None,:,0];d=other[None,:,1]-b
            t=np.clip(np.sum((p-b)*d,axis=-1)/np.sum(d*d,axis=-1),0,1)
            q=b+t[:,:,None]*d
            gap=min(gap,np.linalg.norm(q-p,axis=-1).min())
    print('UV minimum gap',gap,'occupancy',total)
    return gap,total

def inspect(names,strict=True):
    rows=[];cells=[];hashes=set();shortest=100;near=0
    for name in names:
        old=Asset('refs/'+name+'.glb')
        new=Asset('out/'+name+'.glb')
        cells.append(new.test(old))
        hashes.add(new.sha)
        shells,short,close=new.stats
        shortest=min(shortest,short)
        near+=close
        b=new.box
        x,z,y=b[1]-b[0]
        obj,mesh,mat=(n[0] for n in new.names)
        rows.append(f'| {name} | {len(new.indices):,} | {shells} | {obj} / {mesh} / {mat} | {x:.5f} × {y:.5f} × {z:.5f} | {b[0,1]:.5f} | 0 | 0 |')
    gap,percent=charts(cells)
    assert len(hashes)==1
    size=tuple(bpy.data.images.load(str(Path('tmp/paper.jpg').resolve())).size)
    assert size==(1024,1024)
    if strict:
        assert gap>=8 and near==0
    report=f"""# Paperboats · Pond racers

Each exported GLB was read back and compared with its namesake in `refs/`. Mesh object, mesh data and material names match on all six. The table gives width, length and height in metres, the base elevation, then the largest difference between corresponding box limits and the origin offset, both in millimetres.

| File | Triangles | Shells | Object / mesh / material | W × L × H (m) | Base (m) | Box Δ (mm) | Origin Δ (mm) |
|---|---:|---:|---|---|---:|---:|---:|
{chr(10).join(rows)}

All have identity transforms at (0, 0, 0). The bows face Blender −Y and the pennants stream aft. GLB uses +Y up. Each mesh is one closed, consistently wound shell after welding UV and normal splits by position. No self-intersections were found. The shortest edge measures {shortest*1000:.2f} mm.

## Shared artwork

One embedded 1024 × 1024 JPEG at quality 98, identical byte for byte in every file. The two inks occupy adjacent columns. Rows carry the three stages of water damage. Mirrored panels reuse their artwork. Atlas coverage measures {percent:.1f}% with at least {gap:.1f} px between distinct islands. All shading is in Base Color.

SHA-256 `{new.sha}`

## Art review

The smallest droplets and paper fibres disappear at the far end of the race camera. The torn silhouettes and cool waterlines carry the damage cue there. The two hull sides share the same flower print, so their speckling repeats.

Rebuild from the project root with `node blender.mjs make.py`. The unlit sheet uses the reimported GLBs.
"""
    if strict:Path('out/notes.md').write_text(report)
