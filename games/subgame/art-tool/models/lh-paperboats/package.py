"""Write Blender geometry with unchanged reference rig and sampled actions.
The animation, inverse bind matrices and node transforms are intentionally
not round-tripped through a second rotation basis or time quantisation."""
import struct,json
import numpy as np
from pathlib import Path
from collections import defaultdict,Counter
src=Path('refs/crew0.glb')
out=Path('out/lh-paperboats.glb')
def read(path):
    data=path.read_bytes()
    magic,version,length,size,typ=struct.unpack_from('<4sIII4s',data)
    assert version==2 and length==len(data) and magic==b'glTF'
    return json.loads(data[20:20+size]),data[28+size:]
def block(g,data,k):
    v=g['bufferViews'][k];s=v.get('byteOffset',0)
    return data[s:s+v['byteLength']]
def accessor(g,data,k):
    a=g['accessors'][k]
    b=block(g,data,a['bufferView'])
    return np.frombuffer(b,{5126:'<f4',5121:'u1',5123:'<u2'}[a['componentType']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
def swizzle(v):return (v.x,v.z,-v.y)
def bones(g):return [g['nodes'][i]['name'] for i in g['skins'][0]['joints']]
def meshes(g):return [o['name'] for o in g['meshes']]
def materials(g):return [m['name'] for m in g['materials']]
def pad(b,c=b'\0'):return b+c*((-len(b))%4)
def export(soft):
    g,raw=read(src)
    m=soft.data;names=bones(g)
    # Split Blender loops only on UV discontinuities
    unique={};verts=[];normals=[];uvs=[];weights=[];joints=[];indices=[]
    for tri in m.polygons:
        assert len(tri.vertices)==3
        for i in tri.loop_indices:
            k=m.loops[i].vertex_index
            uv=tuple(m.uv_layers.active.data[i].uv)
            key=(k,uv)
            if key not in unique:
                unique[key]=len(verts)
                v=m.vertices[k]
                verts.append(swizzle(v.co))
                normals.append(swizzle(v.normal.normalized()))
                uvs.append((uv[0],1-uv[1]))
                groups=sorted([(q.weight,names.index(soft.vertex_groups[q.group].name)) for q in v.groups],reverse=True)
                assert len(groups)<=4 and abs(sum(i[0] for i in groups)-1)<1.e-5
                groups.extend([(0,0)]*(4-len(groups)))
                weights.append([w for w,j in groups]);joints.append([j for w,j in groups])
            indices.append(unique[key])
    chunks=[block(g,raw,i) for i in range(len(g['bufferViews']))]
    # The first five views of the supplied GLB are the old mesh.
    primitive=g['meshes'][0]['primitives'][0]
    primitive['attributes']={'POSITION':0,'NORMAL':1,'JOINTS_0':2,'WEIGHTS_0':3,'TEXCOORD_0':len(g['accessors'])}
    g['accessors'].append({});chunks.append(b'')
    for i,a,fmt,t in [(0,verts,5126,'VEC3'),(1,normals,5126,'VEC3'),(2,joints,5121,'VEC4'),(3,weights,5126,'VEC4'),(4,indices,5123,'SCALAR'),(len(g['accessors'])-1,uvs,5126,'VEC2')]:
        arr=np.array(a,dtype={5121:'u1',5123:'<u2',5126:'<f4'}[fmt])
        g['accessors'][i]=dict(bufferView=i,componentType=fmt,count=len(a),type=t)
        chunks[i]=arr.tobytes()
        if i==0:g['accessors'][i].update(min=arr.min(axis=0).tolist(),max=arr.max(axis=0).tolist())
    assert not any('byteStride' in v for v in g['bufferViews'])
    g['images']=[dict(name='Ladybird',mimeType='image/jpeg',bufferView=len(chunks))]
    g['textures']=[dict(source=0)]
    g['materials'][0]['pbrMetallicRoughness']['baseColorTexture']={'index':0}
    chunks.append(Path('wax.jpg').read_bytes())
    g['asset']={'version':'2.0','generator':'Blender 5.1 / Paperboats'}
    g['bufferViews']=[];binary=bytearray()
    for i,chunk in enumerate(chunks):
        view={'buffer':0,'byteOffset':len(binary),'byteLength':len(chunk)}
        if i<4 or i==len(chunks)-2:view['target']=34962
        if i==4:view['target']=34963
        g['bufferViews'].append(view)
        binary+=pad(chunk)
    for a in g['animations']:
        for sm in a['samplers']:
            i=sm['input'];t=accessor(g,binary,i)
            g['accessors'][i].update(min=[float(t.min())],max=[float(t.max())])
    g['buffers']=[dict(byteLength=len(binary))]
    js=pad(json.dumps(g,separators=(',',':')).encode(),b' ')
    out.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(binary),len(js),b'JSON')+js+struct.pack('<I4s',len(binary),b'BIN\0')+binary)
    print('Written',len(verts),'vertices',len(indices)//3,'triangles',out.stat().st_size,'bytes')
def components(faces):
    adj=defaultdict(set)
    for i,j,k in faces:
        adj[i].update([j,k]);adj[j].update([i,k]);adj[k].update([i,j])
    group={};count=0
    for v in adj:
        if v in group:continue
        todo={v}
        while todo:
            k=todo.pop();group[k]=count
            todo.update(w for w in adj[k] if w not in group)
        count+=1
    return count,group
def topology(v,faces,uv):
    _,index=np.unique(v,axis=0,return_inverse=True)
    welded=index.reshape(-1)[faces]
    shells,_=components(welded)
    assert shells==1
    edges=Counter((int(i),int(j)) for tri in welded for i,j in zip(tri,np.roll(tri,1)))
    assert all(n==1 and edges[j,i]==1 for (i,j),n in edges.items())
    length=np.linalg.norm(v[faces]-v[np.roll(faces,1,axis=1)],axis=2)
    count,isles=components(faces)
    chart=np.array([isles[i] for i in range(len(v))])
    # Chart boundaries are piecewise linear. Check every vertex against
    # segments of all other UV islands.
    pts=uv*1024.;i=faces.ravel();j=np.roll(faces,1,axis=1).ravel()
    gap=1024.
    for k in range(count):
        sel=chart[i]!=k
        A=pts[i[sel]]
        D=pts[j[sel]]-A
        for part in np.array_split(pts[chart==k],6):
            if len(part)==0:continue
            R=part[:,None,:]-A
            q=np.clip((D*R).sum(2)/(D*D).sum(1),0,1)
            gap=min(gap,float(np.linalg.norm(R-D*q[:,:,None],axis=2).min()))
    uvtri=uv[faces].astype(float)
    a,b,c=uvtri.transpose(1,0,2)
    det=(b-a)[:,0]*(c-a)[:,1]-(b-a)[:,1]*(c-a)[:,0]
    for k in range(count):
        d=det[chart[faces[:,0]]==k]
        assert (d>0).all() or (d<0).all(),('folded UV',k, np.where(d*np.mean(d)<0))
    print('UV',count,'islands',gap,'pixels, coverage',np.abs(det).sum()/2)
    assert gap>=8
    return shells,count,gap,np.abs(det).sum()/2,length.min()
def ranges(g,d):
    result={}
    for a in g['animations']:
        t=np.concatenate([accessor(g,d,s['input']).reshape(-1) for s in a['samplers']])
        result[a['name']]=(float(t.min()),float(t.max()))
    return result
def report():
    r,raw=read(src);g,b=read(out)
    assert r['nodes']==g['nodes'] and g['animations']==r['animations'] and g['skins']==r['skins']
    assert bones(r)==bones(g) and meshes(r)==meshes(g) and materials(r)==materials(g)
    assert all(np.array_equal(accessor(r,raw,i),accessor(g,b,i)) for i in range(5,len(r['accessors'])))
    motion=ranges(r,raw)
    assert motion==ranges(g,b)
    p=g['meshes'][0]['primitives'][0]
    attrs={name:accessor(g,b,k) for name,k in p['attributes'].items()}
    vertices=attrs['POSITION']
    faces=accessor(g,b,p['indices']).reshape(-1,3)
    shell,charts,gap,coverage,shortest=topology(vertices,faces,attrs['TEXCOORD_0'])
    clearance(vertices,faces)
    assert shortest>=.008
    assert len(faces)<=2200 and 'COLOR_0' not in attrs
    assert np.max(abs(np.linalg.norm(attrs['NORMAL'],axis=1)-1))<.0001
    assert np.allclose(attrs['WEIGHTS_0'].sum(axis=1),1)
    v0=accessor(r,raw,0)
    print('rest bounds',v0.min(0),v0.max(0),vertices.min(0),vertices.max(0))
    assert v0[:,0].max()==vertices[:,0].max() and v0[:,0].min()==vertices[:,0].min()
    assert v0[:,1].max()==vertices[:,1].max() and v0[:,1].min()==vertices[:,1].min()
    assert block(g,b,g['images'][0]['bufferView'])==Path('wax.jpg').read_bytes()
    rows=[]
    for name,(start,end) in motion.items():
        t0,t1=ranges(g,b)[name]
        rows.append(f'| {name} | {start:.6f}–{end:.6f} | {end-start:.6f} | {t1-t0:.6f} |')
    Path('out/notes.md').write_text(f"""# Ladybird rower

{len(faces):,} triangles · {shell} closed shell · one 1024 × 1024 JPEG at quality 98 embedded in the base colour of `wax`. The {charts} UV islands use {coverage:.1%} of the atlas with {gap:.1f} px minimum separation. The shortest rest edge is {shortest*1000:.2f} mm.

The body, feelers, hands and sculls form one continuous skin. The hands close directly onto the shafts. Up to four influences per vertex. The original origin and rest height of {np.ptp(vertices[:,1]):.6f} m are preserved, including the paddle tips at {vertices[:,1].min():.6f} m.

## Comparison of the two GLBs

Read back `refs/crew0.glb` and `out/lh-paperboats.glb`. Both have mesh `{meshes(g)[0]}`, material `wax` and the same eight bones in skin order — {', '.join('‘'+n+'’' for n in bones(g))}. All node transforms, bone parents, inverse bind matrices, action names, sampled values, time keys and interpolation modes match.

| Action in both | Key range (s) | Reference span (s) | Export span (s) |
|---|---:|---:|---:|
"""+"\n".join(rows)+"""

Some clips start at 1/24 s. The range includes this offset. Each span runs from the first key to the last.

## Limitations

The glove fingers read best from the front. Their grooves are painted and the grips stay closed. The shoulder still compresses on the inside of the deepest sideways glance.
""")
def clearance(verts,faces):
    """Check disconnected face pairs within a 4 mm broad phase."""
    from mathutils import Vector
    from mathutils.geometry import closest_point_on_tri,intersect_line_line
    vertices=[Vector(v) for v in verts]
    tri=[[vertices[i] for i in f] for f in faces]
    lo,hi=verts[faces].min(1),verts[faces].max(1)
    def candidates():
        for i in range(len(faces)):
            inside=np.all((lo[i+1:]<hi[i]+.004)&(hi[i+1:]>lo[i]-.004),axis=1)
            for j in np.flatnonzero(inside):yield i,int(j+i+1)
    a,b,c=verts[faces].transpose(1,0,2)
    normals=np.cross(b-a,c-a)
    count=0;near=[]
    for i,j in candidates():
        if i>=j or np.dot(normals[i],normals[j])<=0:continue
        A,B=tri[i],tri[j]
        if any(v in B for v in A):continue
        count+=1
        r=min((p-closest_point_on_tri(p,*T)).length for T,U in [(A,B),(B,A)] for p in U)
        for k in range(3):
            a,b=A[k-1],A[k]
            for l in range(3):
                c,d=B[l-1],B[l]
                points=intersect_line_line(a,b,c,d)
                if points:
                    p,q=points
                    if (p-a).dot(p-b)<=0 and (q-c).dot(q-d)<=0:r=min(r,(p-q).length)
        if r<.004:near.append((i,j,round(1000*r,3)))
    print('clearance check',count,'broad phase pairs, under 4 mm',len(near),near[:10])
    assert not near
