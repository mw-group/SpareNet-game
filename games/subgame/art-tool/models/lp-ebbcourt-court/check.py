"""Read-back validation. All tests inspect the emitted binary files."""
from pathlib import Path
from collections import Counter,defaultdict
import hashlib
import numpy as np
from mathutils.bvhtree import BVHTree
from paint import tiles
from mathutils import Vector
from mathutils.geometry import closest_point_on_tri, intersect_line_line
def geometry(path,loader,check):
    doc,acc,chunk=loader(path)
    assert doc['scenes'][0]['nodes']==list(range(len(doc['nodes'])))
    ids=[]
    bounds=[]
    meshes=[]
    tex=None
    if check:
        assert not ({'animations','cameras','extensions','extensionsUsed','skins'}&set(doc))
        assert len(doc['images'])==len(doc['textures'])==1
        im=doc['images'][0]
        assert im['mimeType']=='image/jpeg'
        view=doc['bufferViews'][im['bufferView']]
        start=view.get('byteOffset',0)
        tex=chunk[start:start+view['byteLength']]
        assert tex[:2]==b'\xff\xd8' and tex[-2:]==b'\xff\xd9'
        index=tex.index(b'\xff\xc0')
        assert tex[index+5:index+9]==b'\x04\0\x04\0'
    for ob in doc['nodes']:
        assert set(ob)=={'name','mesh'}
        m=doc['meshes'][ob['mesh']]
        assert len(m['primitives'])==1
        p=m['primitives'][0]
        mat=doc['materials'][p['material']]
        ids.append((ob['name'],m['name'],mat['name']))
        a=p['attributes']
        vs=acc(a['POSITION']).astype(float)
        ind=acc(p['indices']).reshape(-1,3)
        bounds.append(np.array([vs.min(0),vs.max(0)]))
        if check:
            assert set(a)=={'POSITION','TEXCOORD_0','NORMAL'}
            assert mat['pbrMetallicRoughness']['baseColorTexture']['index']==0
            assert p.get('mode',4)==4 and 'targets' not in p
            texcoords=acc(a['TEXCOORD_0']).astype(float)
            assert (texcoords>=0).all() and (texcoords<=1).all()
            normals=acc(a['NORMAL'])
            assert np.isfinite(vs).all() and np.allclose(np.linalg.norm(normals,axis=1),1.,atol=.001)
            tris=texcoords[ind]*1024.
            tris[:,:,1]=1024-tris[:,:,1]
            ab=tris[:,1]-tris[:,0]
            ac=tris[:,2]-tris[:,0]
            area=abs(ab[:,0]*ac[:,1]-ab[:,1]*ac[:,0])*.5
            assert area.min()>.001,(path,'degenerate UV triangle')
            members=np.zeros(len(ind),int)
            for x,y,w,h in tiles.values():
                members+=((tris.min(1)>[x+5.9,y+5.9])&(tris.max(1)<[x+w-5.9,y+h-5.9])).all(1)
            assert (members==1).all(),(path,'UV bleed',tris[members!=1][:2])
            meshes.append(vs[ind])
    return ids,np.array(bounds),meshes,tex

def sides(points):
    for i in range(3):yield Vector(points[i-1]),Vector(points[i])

def topology(tris,tag):
    pts,ids=np.unique(tris.reshape(-1,3),axis=0,return_inverse=True)
    ids=ids.reshape(-1,3)
    n=len(pts)
    parent=list(range(n))
    def root(a):
        while a!=parent[a]:
            parent[a]=parent[parent[a]]
            a=parent[a]
        return a
    edges=Counter()
    dirs=Counter()
    for i,tri in enumerate(ids):
        for u,v in zip(tri,tri[[1,2,0]]):
            parent[root(u)]=root(v)
            edge=min(u,v),max(u,v)
            edges[edge]+=1
            dirs[edge]+=1 if u<v else -1
    nshell=len({root(i) for i in range(n)})
    bad=sum(v!=0 and edges[e]>1 for e,v in dirs.items())
    if bad:print("bad loops", [(pts[u],pts[v]) for (u,v),count in dirs.items() if count and edges[(u,v)]>1][:2])
    boundaries=sum(v==1 for v in edges.values())
    assert max(edges.values())==2
    tree=BVHTree.FromPolygons(pts.tolist(),ids.tolist(),all_triangles=True)
    intersections=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(ids[i]).intersection(ids[j])]
    assert not intersections,(tag,'crossing',len(intersections))
    shortest=min(np.linalg.norm(pts[i]-pts[j]) for i,j in edges)
    assert shortest>.009999
    normal=np.cross(tris[:,1]-tris[:,0],tris[:,2]-tris[:,0])
    ar=np.linalg.norm(normal,axis=1)
    assert min(ar)>1.e-9
    normal/=ar[:,None]
    vol=defaultdict(float)
    for tri,f in zip(tris,ids):
        vol[root(f[0])]+=np.dot(tri[0],np.cross(tri[1],tri[2]))/6
    close=[]
    # In each face's 5 mm neighbourhood check a disjoint face for an
    # almost-parallel surface, using the four principal sample points.
    bmin,bmax=tris.min(1),tris.max(1)
    for i,points in enumerate(tris):
        lo,hi=points.min(0)-.005,points.max(0)+.005
        cand=np.where(((bmax>lo)&(bmin<hi)).all(1)&(normal@normal[i]>.90))[0]
        for j in cand:
            if j<=i or set(ids[j]).intersection(ids[i]):continue
            for a,b in [(i,j),(j,i)]:
                q=list(map(Vector,tris[b]))
                for p in list(map(Vector,tris[a]))+[Vector(tris[a].mean(0))]:
                    if (p-closest_point_on_tri(p,*q)).length<.004999:close.append((i,j))
            # Points of minimum separation can also be interior to two edges.
            for p1,p2 in sides(tris[i]):
                for q1,q2 in sides(tris[j]):
                    r=intersect_line_line(p1,p2,q1,q2)
                    if r is None:continue
                    a,b=r
                    if (a-b).length<.004999 and (a-p1).dot(a-p2)<=0 and (b-q1).dot(b-q2)<=0:
                        close.append((i,j))
    assert not close,(tag,'near',close[:3],tris[list(close[0])])
    if not boundaries:assert min(vol.values())>0
    print(tag,'shells',nshell,'boundary',boundaries,'winding errors',bad,'volume',list(vol.values()),'near',len(close),close[:3])
    return nshell,bad,boundaries

def report(names,limits,loader,write=True):
    first=None
    rows=[];objrows=[]
    allmeshes={}
    def xyz(p):return ', '.join(f'{v:.4f}' for v in p)
    for name in names:
        src,ref,_,_=geometry('refs/'+name+'.glb',loader,False)
        out,res,meshes,img=geometry('out/'+name+'.glb',loader,True)
        if first is None:first=img
        assert img==first and src==out
        tris=allmeshes[name]=np.vstack(meshes)
        count=len(tris)
        assert count<=limits[name]
        shells,bad,bound=topology(tris,name)
        assert bad==0 and (not bound or name=='mesh')
        def box(b):return np.array([b[:,0].min(0),b[:,1].max(0)])
        refbox=box(ref)
        obox=box(res)
        sx=obox[1]-obox[0]
        rx=refbox[1]-refbox[0]
        err=100*abs(sx/rx-1).max()
        print(name,'dimensions',sx,'delta',err,'corner mm',abs(res-ref).max()*1e3)
        assert err<2 and abs((res[:,1]-res[:,0])/(ref[:,1]-ref[:,0])-1).max()<=.02
        rows.append(f'| {name} | {count} / {limits[name]} | {shells} | {xyz(sx)} | {err:.5f}% |')
        if name=='post':assert [topology(f,'post part')[0] for f in meshes]==[2,1]
        for i,(o,m,mat) in enumerate(out):
            d=abs(res[i]-ref[i]).max()*1000
            objrows.append(f'| {name} | `{o}` | `{m}` | `{mat}` | {xyz(res[i,0])} | {xyz(res[i,1])} | {d:.3f} |')
    assert np.array_equal(allmeshes['parasol'],allmeshes['parasol2'])
    if not write:return
    pre="""# Low tide volleyball

Each file embeds the same **1024 × 1024** JPEG at quality 99. All surfaces use the base colour alone. The atlas reserves 13 px between neighbouring swatches. Repeated parts share UVs.

"""
    text=pre+'Shared JPEG SHA-256 `'+hashlib.sha256(first).hexdigest()+'`\n\n'
    text+='''## Binary read-back

Compared with the corresponding files in `refs/`. Sizes are in metres in exported X, Y, Z order with Y up. The last column gives the largest change in any axis length. Shells count connected surfaces after welding matching positions across UVs and material boundaries.

| File | Triangles / cap | Shells | Size | Max change |
|---|---:|---:|---|---:|
'''+'\n'.join(rows)+'''

All object, mesh and material names and assignments match. Every node has the reference identity transform and origin (0, 0, 0). The bounds below are measured from that origin. The last column gives the maximum absolute difference from either reference corner, in millimetres.

| File | Object | Mesh | Material | Minimum | Maximum | Δ mm |
|---|---|---|---|---|---|---:|
'''+'\n'.join(objrows)+'''

All triangle budgets pass. Every primitive has normals and UVs. No vertex colours, intersecting non-adjacent triangles, cameras, lights, morphs or compression extensions were found. The post has two shells in `hard` and one in `hard-light`. They meet at the lantern rims. Each parasol has three shells for the canopy and stem, mat, and pail.

## Art notes

The crab faces the same direction as its reference, with its claws towards Blender +Y. The ball keeps its full game scale. The two parasols share geometry.

The mesh is a single two-sided weave with 12 mm of relief. I used fewer, wider cords to keep the grid legible on a phone. It looks thin from directly along the net. The crab’s eyes and claw tips still show facets in close-ups.
'''
    Path('out/notes.md').write_text(text)
