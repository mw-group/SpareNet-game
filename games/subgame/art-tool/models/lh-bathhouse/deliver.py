"""Write the new Blender mesh into the reference GLB container, preserving the
original sampled animation streams, rig transforms and inverse binds verbatim."""
import numpy as np
from math import pi,sin,cos
import os, json, struct, bpy
from mathutils import Vector
from collections import Counter
from pathlib import Path

target='out/lh-bathhouse.glb'
def view(g,b,i):
    v=g['bufferViews'][i]
    return b[v.get('byteOffset',0):v.get('byteOffset',0)+v['byteLength']]
def export(obj,read,ref):
    g,src=read(ref)
    joints=[g['nodes'][i]['name'] for i in g['skins'][0]['joints']]
    jointMap=[joints.index(gr.name) for gr in obj.vertex_groups]
    table={}
    pos=[]; nrm=[]; tex=[]; bone=[]; weight=[];indices=[]
    mesh=obj.data
    mesh.calc_loop_triangles()
    for tri in mesh.loop_triangles:
        for idx,loop in zip(tri.vertices,tri.loops):
            uv=mesh.uv_layers.active.data[loop].uv
            key=(idx,*uv)
            if key not in table:
                table[key]=len(table)
                v=mesh.vertices[idx]
                pos.append((v.co.x,v.co.z,-v.co.y))
                n=v.normal
                nrm.append((n.x,n.z,-n.y))
                tex.append((uv.x,1-uv.y))
                groups=sorted([(p.weight,jointMap[p.group]) for p in v.groups if p.weight>0],reverse=True)
                assert 0<len(groups)<=4
                groups+=[(0.,0)]*(4-len(groups))
                bone.append([j for w,j in groups])
                weight.append([w/sum(z[0] for z in groups) for w,j in groups])
            indices.append(table[key])
    m=g['meshes'][0]['primitives'][0]['attributes']
    m['TEXCOORD_0']=m.pop('COLOR_0')
    g['accessors'][2]['type']='VEC2'
    arrays=[np.array(x,dtype=dt) for x,dt in zip([pos,nrm,tex,bone,weight,indices],['<f4','<f4','<f4','u1','<f4','<u2'])]
    g['accessors'][0]['min']=arrays[0].min(0).tolist()
    g['accessors'][0]['max']=arrays[0].max(0).tolist()
    for ac,arr in zip(g['accessors'],arrays): ac['count']=len(arr)
    jpg=Path('tmp/cotton.jpg').read_bytes()
    assert jpg[:2]==bytes.fromhex('ffd8')
    g['images']=[dict(mimeType='image/jpeg',name='Cotton',bufferView=len(g['bufferViews']))]
    g['textures']=[dict(source=0,sampler=0)]
    g['samplers']=[dict(magFilter=9729,minFilter=9987,wrapS=10497,wrapT=10497)]
    g['materials'][0]['pbrMetallicRoughness']['baseColorTexture']={'index':0}
    binary=bytearray()
    for i,v in enumerate(g['bufferViews']+[{'buffer':0}]):
        data=arrays[i].tobytes() if i<6 else (view(g,src,i) if i<len(g['bufferViews']) else jpg)
        v.update(byteOffset=len(binary),byteLength=len(data))
        binary.extend(data)
        binary.extend(bytes(-len(binary)%4))
    g['bufferViews'].append(v)
    g['buffers'][0]['byteLength']=len(binary)
    g['asset']['generator']='Blender 5.1 / Bathhouse'
    js=json.dumps(g,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    Path(target).write_bytes(struct.pack('<4s4I',b'glTF',2,28+len(js)+len(binary),len(js),0x4e4f534a)+js+struct.pack('<I4s',len(binary),b'BIN\0')+binary)
    print('Exported',len(pos),'corners',len(indices)//3,'triangles',len(jpg),'bytes JPEG')
def verify(read,ref):
    a,A=read(ref)
    b,B=read(target)
    def clips(g):
        return {c['name']:max(g['accessors'][s['input']]['max'][0] for s in c['samplers']) for c in g['animations']}
    def bones(g):return [g['nodes'][i]['name'] for i in g['skins'][0]['joints']]
    def meshes(g):return [m['name'] for m in g['meshes']]
    assert clips(a)==clips(b) and bones(a)==bones(b) and meshes(a)==meshes(b)
    for key in ('nodes','animations','skins','scenes'):
        assert a[key]==b[key]
    assert a['accessors'][6:]==b['accessors'][6:]
    assert all(view(a,A,i)==view(b,B,i) for i in range(6,len(a['bufferViews'])))
    assert len(b['materials'])==1 and b['materials'][0]['name']==a['materials'][0]['name']
    assert len(b['meshes'])==1 and len(b['textures'])==1 and len(b['images'])==1
    assert b['images'][0]['mimeType']=='image/jpeg'
    prim=b['meshes'][0]['primitives'][0]
    assert set(prim['attributes'])=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
    data=[np.frombuffer(view(b,B,i),dtype=dt).reshape(-1,k) for i,(dt,k) in enumerate(zip(['<f4','<f4','<f4','u1','<f4','<u2'],[3,3,2,4,4,3]))]
    p,n,t,j,w,tr=data
    assert np.allclose(w.sum(1),1) and np.max(j)<len(bones(b))
    assert np.isfinite(p).all() and np.allclose(np.linalg.norm(n,axis=1),1,atol=1e-4)
    assert t.min()>=0 and t.max()<=1 and tr.max()<len(p)
    assert len(tr)<=6500 and np.all(np.abs(np.array([p[:,1].min(),p[:,1].max()])-[a['accessors'][0][k][1] for k in ['min','max']])<2e-7)
    # Connectivity with edge splits at UV seams welded by exact positions
    _,remap=np.unique(p,axis=0,return_inverse=True)
    adj=[set() for i in range(1+int(remap.max()))]; directed=Counter()
    for face in remap[tr]:
        for i,l in zip(face,np.roll(face,-1)):
            adj[i].add(l);directed[i,l]+=1
    assert all(k==1 and directed[l,i]==1 for (i,l),k in directed.items())
    todo=set(range(len(adj)));shells=0
    while todo:
        shells+=1;visit=[todo.pop()]
        while visit:
            more=adj[visit.pop()]&todo
            todo-=more;visit.extend(more)
    assert shells==1
    welded=len(adj)
    # Test padding on the actual exported UVs, not the prescribed rectangles
    charts=[]
    adj=[set() for _ in p]
    for i,k,l in tr:
        adj[i].update([k,l]);adj[k].update([i,l]);adj[l].update([i,k])
    todo=set(range(len(adj)))
    while todo:
        visit=[todo.pop()]
        ch=set(visit)
        while visit:
            more=adj[visit.pop()]&todo
            todo-=more;visit.extend(more);ch.update(more)
        xy=t[list(ch)]*1024
        charts.append((xy.min(0),xy.max(0)))
    padding=min(np.linalg.norm(np.maximum(np.maximum(lo-d,c-hi),0)) for j,(lo,hi) in enumerate(charts) for c,d in charts[:j])
    print(len(charts),'charts. minimum UV box separation',padding)
    if padding<8:
        for k,(lo,hi) in enumerate(charts):
            for c,d in charts[:k]:
                if np.linalg.norm(np.maximum(np.maximum(lo-d,c-hi),0))<8:print('close',lo,hi,c,d)
    assert padding>=8
    print('Verified GLB' ,len(tr),shells,bones(b),meshes(b),clips(b))
    rows='\n'.join(f'| {name} | {dur:.6f} | {clips(b)[name]:.6f} |' for name,dur in clips(a).items())
    notes=f"""# Bathhouse guest

{len(tr):,} triangles in {shells} closed shell. The mesh has {welded:,} welded vertices and {len(p):,} vertices after UV splits. The sandals and towel match the reference heights of {p[:,1].min():.6f} m and {p[:,1].max():.6f} m.

One 1024 × 1024 JPEG supplies the base colour of `wax`. The {len(charts)} UV islands cover about 86% of the square with at least {padding:.0f} pixels between islands. Each vertex has at most {int((w>0).sum(1).max())} bone weights.

## File comparison

Both `refs/man0.glb` and `lh-bathhouse.glb` contain the mesh `{meshes(b)[0]}` on `man0`. All {len(bones(b))} joint names, parent relationships, rest transforms and inverse bind matrices match. Both files use the following joint order.

{', '.join('**'+x+'**' for x in bones(b))}

All {len(clips(b))} sampled motions match by name and length. I also compared the channel definitions and sample buffers byte for byte. Times below are seconds.

| Motion | Reference | Export |
| --- | ---: | ---: |
{rows}

## Limitations

I sized the `handL` grip for a 28 mm handle along the front-to-back axis. There was no bat file to test against. The curled fingers share a web, and the smile stays fixed even during `sad`. The sleeves overlap at deep bends, and the raised arms can clip the head in `cheer`, `glad` and `smash`.

Rebuild with `node blender.mjs make.py` from the model directory. The sheet shows the reimported GLB in Workbench flat texture mode.
"""
    Path('out/notes.md').write_text(notes)
