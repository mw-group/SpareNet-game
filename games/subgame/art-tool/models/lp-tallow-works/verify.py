"""Contract checks on disk. Report in Blender axes so width, depth and height read in order."""
import io, json
from collections import Counter
from PIL import Image,ImageDraw
import numpy as np
from inspectset import load,names,shells
from distance import proximity
caps=dict(zip(names,[3650,1720,1780,1600,1870,2890,990]))
def combined(objects):
    v=np.vstack([a[3] for a in objects])
    base=0;tri=[]
    for *_,p,f,t in objects:
        tri.append(f.astype(int)+base)
        base+=len(p)
    return v,np.vstack(tri)
def bounds(objects):
    v,f=combined(objects)
    return np.stack([v.min(0),v.max(0)]).astype(float)
def report():
    images=[];table=[];boxes=[];minimum=1;tot=0
    charts=json.load(open('tmp/charts.json'))
    rects=np.array(list(charts.values()))
    marks=Image.new('1',(1024,1024));draw=ImageDraw.Draw(marks)
    padding=1024
    for x,y,w,h in rects:
        for a,b,c,d in rects:
            if x==a and y==b:continue
            padding=min(padding,max(a-x-w,x-a-c,b-y-h,y-b-d)-1)
    assert padding>=8
    for tag in names:
        src,_,old=load('refs/p-'+tag+'.glb')
        objects,tex,g=load('out/p-'+tag+'.glb')
        images.append(tex)
        im=Image.open(io.BytesIO(tex));assert im.format=='JPEG' and im.size==(1024,1024)
        assert len(g['images'])==len(g['textures'])==1 and g['images'][0]['mimeType']=='image/jpeg'
        assert g['textures'][0]['source']==0
        for material in g['materials']:
            assert 'KHR_materials_unlit' in material['extensions']
            assert material['pbrMetallicRoughness']['baseColorTexture']['index']==0
            assert 'baseColorFactor' not in material['pbrMetallicRoughness']
            assert not any(k in material for k in ('normalTexture','occlusionTexture','emissiveTexture'))
        assert [m[:3] for m in objects]==[m[:3] for m in src]
        assert all(set(n)=={'mesh','name'} for n in g['nodes']+old['nodes'])
        assert 'cameras' not in g and 'animations' not in g
        assert len(g['meshes'])==len(old['meshes'])
        base=bounds(src);box=bounds(objects)
        assert np.max(abs(np.diff(box,axis=0)/np.diff(base,axis=0)-1))<.02
        assert abs(box[0,2])<1e-6
        error=abs(box-base).max()
        v,f=combined(objects)
        tri=len(f);tot+=tri
        assert tri<=caps[tag]
        p=v[f].astype(float)
        count=len(shells(v,f))
        assert count==1
        # Position welding removes only UV, normal and object splits. Every edge must
        # occur twice, once in each direction, and the signed volume must be positive.
        _,vid=np.unique(v,axis=0,return_inverse=True);ids=vid.ravel()[f]
        edges=Counter(zip(ids.ravel(),np.roll(ids,1,axis=1).ravel()))
        assert all(n==1 and edges[j,i]==1 for (i,j),n in edges.items())
        normals=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
        assert np.min(np.linalg.norm(normals,axis=1))>1e-9
        assert (p[:,0]*normals).sum()>0
        edge=np.linalg.norm(p-np.roll(p,1,axis=1),axis=2).min()
        assert edge>=.01
        minimum=min(minimum,edge)
        assert not proximity(p),tag
        parts=[];counts=[]
        for (n,m,mat,points,idx,uv),mesh in zip(objects,g['meshes']):
            parts.append(f'`{n}` / `{m}` / `{mat}`')
            counts.append(str(len(shells(points,idx))))
            att=mesh['primitives'][0]['attributes']
            assert set(att)=={'POSITION','TEXCOORD_0','NORMAL'} and 'targets' not in mesh['primitives'][0]
            assert all(g['accessors'][i]['count']==len(points) for i in att.values())
            t=uv[idx].astype(float)*1024
            u0,u1=(t[:,1]-t[:,0]).T;v0,v1=(t[:,2]-t[:,0]).T
            assert np.min(abs(u0*v1-u1*v0))>1e-5
            l=t.min(1);h=t.max(1)
            inside=(l[:,None,:]+1e-3>=rects[None,:,:2])&(h[:,None,:]<=rects[None,:,:2]+rects[None,:,2:]+1e-3)
            assert inside.all(-1).any(-1).all()
            for face in t:draw.polygon(face.ravel().tolist(),fill=1)
        table.append(f'| p-{tag} | {tri:,} / {caps[tag]:,} | {count} | {" + ".join(counts)} | {"<br>".join(parts)} |')
        def pretty(v):return ', '.join(f'{0 if abs(q)<.00005 else q:.4f}' for q in v)
        def limits(b):return f'({pretty(b[0])}) → ({pretty(b[1])})'
        boxes.append(f'| p-{tag} | {limits(base)} | {limits(box)} | {error*1000:.3f} mm | match |')
        print(tag,tri,'shells',count,counts,'max corner error mm',error*1000,'min edge mm',edge*1000)
    assert all(image==images[0] for image in images)
    assert Image.open('out/sheet.png').size[0]==1600
    coverage=np.array(marks).mean()
    print('Shared JPEG',len(images[0]),'bytes, atlas area',coverage,'min padding',padding,'total',tot)
    details=f"""# Tallow · Chandler’s Works

The seven GLBs use the same embedded **1024 × 1024 JPEG** ({len(images[0]):,} bytes, byte-for-byte match). All materials use that one unlit base colour. The set covers about {coverage:.0%} of the atlas in UV space. Repeated parts share their painted regions. Separate regions have {int(padding)} px gutters.

## Geometry and names

All {tot:,} triangles are counted from the exported indices. Every object, mesh and material name below matches its reference assignment. Shells are connected components after welding coincident positions across UV and normal splits. The first count joins the whole prop. The next counts keep the named objects separate in the order shown.

| File | Triangles / limit | Shells | By object | Object / mesh / material |
|---|---:|---:|---|---|
{chr(10).join(table)}

Every joined surface has two oppositely wound faces at each edge. The shortest edge is {minimum*1000:.2f} mm. The 5 mm proximity test found no disjoint, similarly oriented triangles with a normal dot product above 0.85.

## Placement

Bounds run from minimum to maximum in Blender X, Y, Z metres. The largest absolute change to any bound is shown in millimetres. All reference and output nodes have identity transforms at (0, 0, 0). The front faces −Y in Blender, exported as +Z with +Y up.

| File | Reference box | Exported box | Max change | Origin |
|---|---|---|---:|---|
{chr(10).join(boxes)}

## Finish

I’d like more variation in the book covers and smoother tips on the longest wax drops. The repeated tooling and faceted wax are most visible at arm’s length.
"""
    open('out/notes.md','w').write(details)
if __name__=='__main__':report()
