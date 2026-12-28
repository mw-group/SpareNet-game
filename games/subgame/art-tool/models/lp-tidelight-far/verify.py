"""Post-export validation on indexed GLB triangles, including cross-material joins."""
from auditgeo import geo
from describe import load
from pathlib import Path
from tiles import boxes
from mathutils import Vector, geometry
from mathutils.bvhtree import BVHTree
import numpy as np,struct

def clearance(V,F,N):
    # Wide-phase candidate pairs include close, disjoint surfaces
    b=BVHTree.FromPolygons(V.tolist(),F.tolist(),all_triangles=True,epsilon=.00501)
    q=BVHTree.FromPolygons(V.tolist(),F.tolist(),all_triangles=True)
    x=[(i,j) for i,j in q.overlap(q) if i<j and not set(F[i])&set(F[j])]
    assert not x,('crossings',x[:10])
    def dist(p,u,v):
        d=v-u
        return (p-u).dot(d)/d.length_squared
    def separation(P,Q):
        ds=[]
        for i in range(3):
            a,c=P[i-1],P[i]
            ds.append((a-geometry.closest_point_on_tri(a,*Q)).length)
            ds.append((Q[i]-geometry.closest_point_on_tri(Q[i],*P)).length)
            for j in range(3):
                h,k=Q[j-1],Q[j]
                hit=geometry.intersect_line_line(a,c,h,k)
                if hit and 0<=dist(hit[0],a,c)<=1 and 0<=dist(hit[1],h,k)<=1:
                    ds.append((hit[0]-hit[1]).length)
        return min(ds)
    near=[]
    points=[Vector(v) for v in V]
    for i,j in b.overlap(b):
        if i>=j or np.dot(N[i],N[j])<.5 or set(F[i])&set(F[j]):continue
        d=separation([points[k] for k in F[i]],[points[k] for k in F[j]])
        if d<.005:near.append((i,j,d))
    assert not near,('near faces',near[:10])

def audit():
    limits={'hut':2180,'isle':1170,'lighthouse':6040,'tide':3380}
    atlas=Path('tmp/harbour.jpg').read_bytes()
    assert atlas[:2]==b'\xff\xd8' and struct.unpack_from('>HH',atlas,atlas.index(b'\xff\xc0')+5)==(1024,1024)
    def info(file,export):
        g,a,b=load(file)
        chain=[];pts=[]
        if export:
            assert len(g['images'])==len(g['textures'])==1 and g['images'][0]['mimeType']=='image/jpeg'
            view=g['bufferViews'][g['images'][0]['bufferView']]
            start=view.get('byteOffset',0)
            assert atlas==b[start:start+view['byteLength']]
            assert not any(k in g for k in ['cameras','animations','skins','extensionsUsed'])
        for node in g['nodes']:
            assert not any(k in node for k in ['rotation','matrix','translation','scale','children'])
            me=g['meshes'][node['mesh']]
            for p in me['primitives']:
                mat=g['materials'][p['material']]
                chain.append((node['name'],me['name'],mat['name']))
                P=a(p['attributes']['POSITION'])[:,[0,2,1]]*[1,-1,1]
                pts.append(P)
                if not export:continue
                assert set(p['attributes'])=={'POSITION','NORMAL','TEXCOORD_0'} and not p.get('targets')
                assert mat['pbrMetallicRoughness']['baseColorTexture']['index']==0
                assert p.get('mode',4)==4 and not p.get('extensions')
                assert np.allclose(np.linalg.norm(a(p['attributes']['NORMAL']),axis=1),1,atol=.0001)
                uv=a(p['attributes']['TEXCOORD_0'])*1024.
                uv[:,1]=1024-uv[:,1]
                tr=uv[a(p['indices']).reshape(-1,3)]
                assert np.min(abs(np.linalg.det(tr[:,1:]-tr[:,0:1])))>.00001
                # all the corners of each face must lie in one inset rectangle
                x,y=tr.min(1).T;X,Y=tr.max(1).T
                ok=np.zeros(len(tr),dtype=bool)
                for l,j,w,h in boxes.values():ok|=(x>=l+4.999)&(y>=j+4.999)&(X<=l+w-4.999)&(Y<=j+h-4.999)
                assert ok.all(),('margin',me['name'],tr[~ok][:4])
                if node['name']=='hard-light':
                    lo,hi=P[:,2].min(),P[:,2].max()
                    if 'lighthouse' in file:assert lo<4 and hi>=13.94
                    else:assert lo<2.4 and hi>2.9
        P=np.concatenate(pts)
        return sorted(chain),np.array([P.min(0),P.max(0)])
    lines=['# Tidelight · coastal scenery','', 'Each GLB embeds the same 1024 × 1024 base-color JPEG. The export check matched all '+f'{len(atlas):,}'+' bytes. Repeated surfaces share painted trims. A 5 px bleed around each trim gives a 10 px gutter between neighboring paints.','',
           '| File | Triangles / limit | Shells | Smallest edge | Largest size change |','|---|---:|---:|---:|---:|']
    bounds=[];names=[]
    vec=lambda row:', '.join(f'{v:.4f}' for v in row)
    for name,limit in limits.items():
        file=name+'.glb'
        src,reference=info('refs/'+file,False)
        out,actual=info('out/'+file,True)
        assert src==out
        V,F,E,N,Q,vol,bad,L,fold=geo(name)
        clearance(V,F,N)
        change=abs(np.diff(actual,axis=0)/np.diff(reference,axis=0)-1).max()
        assert change<.02 and len(F)<=limit and not bad and min(vol)>0 and min(L)>=.01
        print('Verified',file,len(F),'triangles',len(vol),'shells',change)
        lines.append(f'| {file} | {len(F):,} / {limit:,} | {len(vol)} | {min(L)*1000:.1f} mm | {change:.3%} |')
        bounds.append(f'| {name} | {vec(reference[0])} | {vec(actual[0])} | {vec(reference[1])} | {vec(actual[1])} |')
        names.append(f'| {name} | '+ ' · '.join(' / '.join(row) for row in out)+' | match | (0, 0, 0) |')
    lines+=['','Shells count edge-connected surfaces after welding coincident UV and material seams, including seams across objects. Tide has one continuous breaker and 15 airborne drops. All shells are closed and outward oriented. No intersections or same-facing pairs closer than 5 mm were found between triangles without shared vertices.','',
      '## Reference comparison','','The checker read the original and exported GLBs directly. Coordinates are Blender XYZ in metres. The origin and identity transforms match on every node. The reference doors face the +Y side of the buildings. I kept that orientation and the submerged extents.','',
      '| Asset | Object / mesh / material | Names | Origin in both |','|---|---|---|---|']+names+['',
      '| Asset | Reference min | Export min | Reference max | Export max |','|---|---|---|---|---|']+bounds+['',
      'All files use glTF +Y up, normals and UVs. No vertex colors, cameras, lights, shape keys or Draco. The glowing panes and beacon glass use hard-light / lit_shine. The sheet uses unlit renders at independent scales, with shadows on the background only.','',
      '## Remaining compromises','',
      'The smaller tree forks look angular up close. The foam curls repeat along the breaker, and the two ends are simpler than its face.','',
      'Rebuild from the project folder with `node blender.mjs make.py`. The script uses Blender 5.1 and the installed Python 3 with NumPy and Pillow.']
    assert struct.unpack_from('>II',Path('out/sheet.png').read_bytes(),16)==(1600,1820)
    Path('out/notes.md').write_text('\n'.join(lines)+'\n')
