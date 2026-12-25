"""Read back the GLBs and check welded edges, winding, UVs and dimensions."""
import json,struct
from pathlib import Path
import numpy as np
from collections import Counter
import pigment

def unpack(name):
    glb=Path('out/'+name+'.glb').read_bytes()
    tag,version,size,n,chunk=struct.unpack_from('<4sIII4s',glb)
    assert (tag,version,size,chunk)==(b'glTF',2,len(glb),b'JSON')
    j=json.loads(glb[20:20+n])
    assert j['meshes'][0]['name']=='hard' and j['materials'][0]['name']=='set'
    buf=memoryview(glb)[28+n:]
    def view(i):
        v=j['bufferViews'][i];start=v['byteOffset']
        return buf[start:start+v['byteLength']]
    def array(i):
        a=j['accessors'][i]
        return np.frombuffer(view(a['bufferView']),'<f4' if a['componentType']==5126 else '<u2').reshape(a['count'],-1)
    assert view(j['images'][0]['bufferView'])==Path('tmp/ink.jpg').read_bytes()
    p=j['meshes'][0]['primitives'][0]
    verts,norm,uv=[array(p['attributes'][k]) for k in ('POSITION','NORMAL','TEXCOORD_0')]
    idx=array(p['indices']).reshape(-1,3)
    assert np.allclose(np.linalg.norm(norm,axis=1),1)
    assert np.min(uv)>=5/1024 and np.max(uv)<=1019/1024
    return verts[:,[0,2,1]]*[1,-1,1],uv,idx

def welded(pts,idx):
    vs,mapidx=np.unique(pts,axis=0,return_inverse=True)
    return vs,mapidx.ravel()[idx]

def validate(parts,partial=False):
    path=Path('tmp/mesh.json')
    rows=json.loads(path.read_text()) if partial and path.exists() else {}
    for name,model in parts.items():
        pts,uv,idx=unpack(name)
        assert len(idx)<=model.limit
        v,t=welded(pts,idx)
        edges=Counter((i,j) for poly in t for i,j in zip(poly,np.roll(poly,-1)))
        assert max(edges.values())==1,('winding',name)
        from mathutils.bvhtree import BVHTree
        tree=BVHTree.FromPolygons(v.tolist(),t.tolist(),all_triangles=True)
        hits=[(a,b) for a,b in tree.overlap(tree) if a<b and not set(t[a])&set(t[b])]
        assert not hits,(name,'crossings',hits)
        sets=[{i} for i in range(len(v))]
        for a,b in edges:
            if sets[a] is sets[b]: continue
            group=sets[a]|sets[b]
            for k in group: sets[k]=group
        ns=len({min(s) for s in sets})
        openings=[(i,j) for i,j in edges if (j,i) not in edges]
        if name.startswith('sw-door'):assert not openings
        q=v[t[:,1:]]-v[t[:,0:1]]
        area=np.linalg.norm(np.cross(q[:,0],q[:,1]),axis=-1)
        tex=(uv[idx[:,1:]]-uv[idx[:,0:1]])*1024
        density=np.sqrt(abs(np.linalg.det(tex))/area)
        assert area.min()>1.e-7 and density.min()>0
        print(name,len(idx),'shells',ns,'open edges',len(openings),'pixel density',int(min(density)),int(np.median(density)),'bounds',v.min(0).round(3),v.max(0).round(3))
        if not name.endswith('-far'):assert density.min()>=100,(name,density.min())
        assert ns==(2 if name.startswith('sw-wall-mid') else 1)
        rows[name]=(len(idx),ns)
    Path('tmp/mesh.json').write_text(json.dumps(rows,indent=1))

def tone(v,t,uv,image):
    tri=v[t]
    area=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=-1)
    gen=np.random.default_rng(67)
    f=gen.choice(len(t),100000,p=area/area.sum())
    r=gen.random((len(f),2))
    r[r.sum(1)>1]=1-r[r.sum(1)>1]
    weights=np.column_stack([1-r.sum(1),r])
    px=np.einsum('nj,njk->nk',weights,uv[t[f]])*1024-.5
    col=pigment.sample(image,*px.T)
    return [round(float(k),2) for k in [col.mean(),100*np.mean((col>=110)&(col<=180)),col.min(),col.max()]]

def mask(v,t,angle):
    a=np.deg2rad(angle)
    pts=v@np.array([[np.cos(a),0],[np.sin(a),0],[0,1]])
    pts=pts*94+[300,42]
    buf=np.zeros((440,600),bool)
    for tri in pts[t]:
        u,w=tri[1:]-tri[0]
        det=u[0]*w[1]-u[1]*w[0]
        if abs(det)<1.e-6:continue
        x,y=np.floor(tri.min(0)).astype(int)
        a,b=np.ceil(tri.max(0)).astype(int)
        s,r=np.ogrid[y:b,x:a]
        r=r+.5-tri[0,0]
        s=s+.5-tri[0,1]
        l=(r*w[1]-s*w[0])/det
        h=(s*u[0]-r*u[1])/det
        buf[y:b,x:a]|=(l>=0)&(h>=0)&(l+h<=1)
    return buf

def join_outline(v,t):
    # The outer silhouette at a modular joint includes the cross-section.
    # Measure that outline independently of how much of the hollow interior
    # can be seen through an unjoined end. No end polygons enter the GLB.
    faces=[]
    for x in (-2,2):
        rim=[]
        for y,z in [(-.3,0),(.3,0),(.3,3.95),(-.3,3.95)]:
            ids=np.flatnonzero(np.all(np.isclose(v,(x,y,z)),axis=1))
            assert len(ids)
            rim.append(ids[0])
        faces.extend([rim[:3],rim[2:]+rim[:1]])
    return np.vstack([t,faces])

def report(parts,partial=False):
    im=pigment.read_image('tmp/ink.jpg',True)[:,:,:3]@np.array([.2126,.7152,.0722])*255.
    assert im.shape==(1024,1024)
    print('JPEG',im.min(),im.mean(),im.max(),np.mean((im>=110)&(im<=180)))
    path=Path('tmp/stats.json')
    stats=json.loads(path.read_text()) if partial and path.exists() else {}
    for name in parts:
        if name.endswith('-far'): continue
        p,u,t=unpack(name)
        v,w,i=unpack(name+'-far')
        near=tone(p,t,u,im)
        far=tone(v,i,w,im)
        if name=='sw-wall-top':
            assert np.allclose(np.max(v[:,2]),3.95)
            assert np.allclose(v[v[:,2]>3.7,2],3.95)
            t,i=join_outline(p,t),join_outline(v,i)
        overlap=[]
        for angle in [0,15,30,45,60,75,80,82,84,85,86,87,88,89,90,91,92,93,94,95,96,98,100,105,120,135,150,165]:
            a=mask(p,t,angle)
            b=mask(v,i,angle)
            overlap.append(round(100*int((a&b).sum())/max(1,int((a|b).sum())),1))
        print(name,near,far,'minimum silhouette IoU',min(overlap))
        assert min(overlap)>=90
        for mean,band,lo,hi in [near,far]:
            assert 135<=mean<=155 and band>=90 and lo>=60 and hi<=205
        assert abs(near[0]-far[0])<2.5
        stats[name]=[near,far,overlap]
    Path('tmp/stats.json').write_text(json.dumps(stats,indent=1))
    if len(stats)==13:notes(stats)

def notes(stats):
    counts=json.loads(Path('tmp/mesh.json').read_text())
    lines=['# Weighing Gate · III','',
           'All 26 GLBs embed the same 1024 × 1024 JPEG. The bottom right holds the distance trims. The single material is `set`, with unlit base colour. Each mesh is `hard`.','',
           'The two counts in each column are near / far. Shells count connected surfaces after welding coincident positions. Brightness is area-weighted sRGB luma.','',
           '| Module | Triangles | Shells | Brightness |','|---|---:|---:|---:|']
    for name,(near,far,overlap) in stats.items():
        a,b=counts[name],counts[name+'-far']
        lines.append(f'| {name} | {a[0]} / {b[0]} | {a[1]} / {b[1]} | {near[0]:.1f} / {far[0]:.1f} |')
    mn=min(min(t[2]) for t in stats.values())
    bp=min(min(t[0][1],t[1][1]) for t in stats.values())
    lines+=['',f'Across 100,000 samples per GLB, at least {bp:.1f}% fell between 110 and 180 on each. The lowest silhouette overlap was {mn:.1f}% across 28 horizontal views. Near triangles meet 100 texels/m by area.','',
           '## Tradeoffs','',
           'The joins stay open on both versions. Wall-top silhouette measurements include the end profile at each join. Looking straight through an isolated open end, the flat far cap is edge-on. The middle walls have two skins. The swinging door is closed, with the ring in shallow relief. Only the low wall and frame have a 30 cm buried skirt.','',
           'I can still pick out the roots in a long run. Against clear sky, the 20 cm dip in the coping disappears at the switch to the level far mesh.','',
           'Run `node blender.mjs make.py` to rebuild everything. Use `node blender.mjs make.py revise` for the pillar, corner and wall top only, then `node blender.mjs make.py sheet` for the sheet. The mist, painted horizon, floor and scale figures are presentation elements only.']
    Path('out/notes.md').write_text('\n'.join(lines)+'\n')
