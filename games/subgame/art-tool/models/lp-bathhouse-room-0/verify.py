"""Validate the shipped bytes, including UV splits and actual embedded image data."""
import io,json,struct
import numpy as np
from pathlib import Path
from collections import Counter
from PIL import Image
from inspectglb import data,components
src='refs/room0.glb'
dst='out/room0.glb'
def inspect(path):
    j,get=data(path)
    assert not (set(j)&{'cameras','skins','animations'})
    assert not j.get('extensionsUsed')
    result={}
    for node in j['nodes']:
        assert 'children' not in node and 'matrix' not in node
        transform=(node.get('translation',[0,0,0]),node.get('rotation',[0,0,0,1]),node.get('scale',[1,1,1]))
        assert transform==([0,0,0],[0,0,0,1],[1,1,1])
        mesh=j['meshes'][node['mesh']]
        pr,=mesh['primitives']
        assert pr.get('mode',4)==4 and not pr.get('targets')
        mat=j['materials'][pr['material']]
        attrs=pr['attributes']
        name=(node['name'],mesh['name'],mat['name'])
        V=get(attrs['POSITION']).astype('d')
        T=get(pr['indices']).reshape(-1,3).astype('i')
        box=np.stack([V.min(0),V.max(0)])
        assert np.isfinite(V).all() and T.max()<len(V)
        if path==dst:
            assert set(attrs)=={'NORMAL','TEXCOORD_0','POSITION'}
            assert 'baseColorTexture' in mat['pbrMetallicRoughness']
            N=get(attrs['NORMAL'])
            assert np.allclose(np.linalg.norm(N,axis=1),1,atol=1e-5)
            uv=get(attrs['TEXCOORD_0']).astype('d')
            assert (uv>0).all() and (uv<1).all()
            x,y,z=uv[T].transpose(1,0,2)
            s,t=y-x,z-x
            assert (abs(s[:,0]*t[:,1]-s[:,1]*t[:,0])>1.e-12).all()
        result[name]=(box,transform,V,T,len(components(V,T)))
    assert len(result)==len(j['meshes'])==len(j['materials'])==2
    return result
def images():
    b=Path(dst).read_bytes()
    start=28+struct.unpack_from('<I',b,12)[0]
    j=json.loads(b[20:start-8])
    sizes=[]
    for im in j['images']:
        view=j['bufferViews'][im['bufferView']]
        pos=start+view.get('byteOffset',0)
        image=Image.open(io.BytesIO(b[pos:pos+view['byteLength']]))
        assert image.format=='JPEG' and max(image.size)<=2048 and im['mimeType']=='image/jpeg'
        sizes.append('%d × %d'%image.size)
        image.verify()
    assert len(j['textures'])==len(sizes)==2
    return sizes
def parallel_overlaps(P):
    # Interval sweep followed by a 2D separating axis test in the surface plane.
    # Ignore edge contact and allow for float32 rounding at touching seams.
    U=np.roll(P,-1,axis=1)-P
    N=np.cross(U[:,0],U[:,1])
    a=np.linalg.norm(N,axis=1)
    assert a.min()>1.e-9
    N/=a[:,None]
    L=P.min(1);H=P.max(1)
    order=L[:,2].argsort()
    active=set(); pairs=[]
    for i in order:
        active={j for j in active if H[j,2]>L[i,2]-.005}
        if active:
            v=np.fromiter(active,dtype=int)
            sel=(H[v,0]>=L[i,0]-.005)&(H[v,1]>=L[i,1]-.005)&(L[v,0]<=H[i,0]+.005)&(L[v,1]<=H[i,1]+.005)
            for j in v[sel]:
                if N[i]@N[j]>.999999 and abs(N[i]@(P[j,0]-P[i,0]))<.004999:pairs.append((i,j))
        active.add(i)
    if not pairs:return 0
    ii,jj=np.asarray(pairs).T
    D=np.cross(N[:,None],U)
    D/=np.linalg.norm(D,axis=2,keepdims=True)
    axes=np.concatenate((D[ii],D[jj]),axis=1).transpose(0,2,1)
    A=P[ii]@axes;B=P[jj]@axes
    both=np.minimum(A.max(1),B.max(1))-np.maximum(A.min(1),B.min(1))
    close=both.min(1)>1e-5
    if close.any():print('near surfaces',P[ii[close][:2]],P[jj[close][:2]])
    return int(close.sum())
reference=inspect(src)
actual=inspect(dst)
assert reference.keys()==actual.keys()
lines=[];points=[];triangles=[];offset=0
def point(v):return '('+', '.join('%.3f'%f for f in v)+')'
for name,(bounds,xform,V,T,shell) in actual.items():
    old,tr,_,ot,_=reference[name]
    assert xform==tr and np.array_equal(bounds,old)
    lines.append('| '+' | '.join(['`'+x+'`' for x in name]+[str(len(ot)),str(len(T)),str(shell),point(bounds[0])+' to '+point(bounds[1])])+' |')
    points.append(V);triangles.append(T+offset);offset+=len(V)
V=np.vstack(points);T=np.vstack(triangles)
shells=len(components(V,T))
count=len(T)
assert count<=13610
uniq,idx=np.unique(V,axis=0,return_inverse=True)
F=idx[T]
assert len(np.unique(np.sort(F,axis=1),axis=0))==count
edges=np.concatenate([F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]])
assert len(np.unique(edges,axis=0))==len(edges)
all_edges,mults=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
open_edges=all_edges[mults==1]
assert (mults<=2).all() and np.allclose(uniq[open_edges][:,:,1],-.1)
length=np.linalg.norm(uniq[all_edges[:,0]]-uniq[all_edges[:,1]],axis=1)
assert length.min()>.009999
render=json.load(open('tmp/render.json'))
assert render['hits']==0
overlap=parallel_overlaps(V[T])
print('parallel overlaps',overlap)
assert overlap==0
sizes=images()
width,height=Image.open('out/sheet.png').size
assert width==1600
ext=V.max(0)-V.min(0)
trim=sum(a[-1] for a in actual.values())
def at(X,Z):
    # cast a vertical ray in glTF coordinates
    p=V[T];u=p[:,0];a=p[:,1]-u;b=p[:,2]-u
    def det(d,e):return d[:,0]*e[:,2]-d[:,2]*e[:,0]
    cross=det(a,b)
    denom=np.where(abs(cross)>1.e-9,cross,np.nan)
    c=np.array([X,0,Z])-u
    f=det(c,b)/denom;g=det(a,c)/denom
    ok=(f>=-1e-5)&(g>=-1e-5)&(f+g<=1.00001)
    return np.max((u[:,1]+a[:,1]*f+b[:,1]*g)[ok])
for x,z,h in [(0,0,.020),(1.49,3.49,.020),(1.51,3.49,0),(0,3.51,0),(2.54,.1,0),(3.42,.15,.27),(-3.42,-.15,.27),(-1.97,-6.12,.435),(1.81,-6.12,.9)]:
    assert abs(at(x,z)-h)<1.e-6,(x,z,at(x,z),h)
notes=f"""# room0 · Bathhouse hall

**{count:,} / 13,610 triangles** · {sizes[0]} solid and {sizes[1]} lantern paper · 2 embedded RGB JPEGs. Charts have 12 px gutters with edge extension. Repeated parts share UVs.

## File comparison

`verify.py` read both GLBs. Object, mesh and material names match, as do both bounding boxes, with zero change on every axis. The origin is (0, 0, 0) on the floor in both files. Both use identity node transforms and +Y up. Blender −Y faces glTF +Z. Overall width × height × depth is {ext[0]:.3f} × {ext[1]:.3f} × {ext[2]:.3f} m.

| Object | Mesh | Material | Ref tris | New tris | Shells | Both files, glTF XYZ bounds in metres |
|---|---|---|---:|---:|---:|---|
{chr(10).join(lines)}

After rejoining UV and normal splits by position, there are {trim} loose shells counted within the two objects. The glowing object contains 32 paper panes and two lantern globes. Across material boundaries the assembled room forms **{shells} connected surface**. Only the underside of the floor is open.

The exported mesh passed checks for normals, UVs, edge orientation, duplicate triangles, nonadjacent intersections and parallel faces overlapping within 5 mm. Minimum edge length is {1000*length.min():.2f} mm. No vertex colours, cameras, lights, morphs or compression extensions. The {width} × {height} sheet uses unlit renders of the reimported file.

## Fit and limitations

Height probes passed at the floor (0 m), rug (0.020 m), tatami (0.270 m), bench (0.435 m) and counter (0.900 m). The open ends and central lane are clear. The reference contains no playing table. I supported the two overhanging lamps within their footprints, spaced bottles clear of towels and fitted curved hangers above the beams.

From above, the timber grain repeats. The painted drawer pulls lose relief at grazing angles. Narrow board gaps and decorative trim are painted.
"""
Path('out/notes.md').write_text(notes)
print(notes)
