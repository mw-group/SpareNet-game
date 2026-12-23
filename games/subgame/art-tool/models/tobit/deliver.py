"""Reapply exact authored transform and motion streams after Blender sampling.
See the courier preserve script for the reference channel convention."""
import os,struct,json
import numpy as np,bpy,bmesh
import rig,checks
from inspectglb import read
from preserve import region,clips,curves,stream
def export(o,arm):
    rig.action(arm,None,1)
    bpy.ops.object.select_all(action='DESELECT')
    for ob in (o,arm):ob.select_set(True)
    bpy.context.view_layer.objects.active=arm
    arm.data.pose_position='POSE'
    bpy.ops.export_scene.gltf(filepath=os.path.abspath('tmp/sampled.glb'),use_selection=True,export_format='GLB',
        export_apply=False,export_yup=True,export_animation_mode='ACTIONS',export_force_sampling=True,
        export_animations=True,export_frame_step=1,export_frame_range=False,export_morph=False,
        export_lights=False,export_cameras=False,export_anim_single_armature=True,
        export_texcoords=True,export_normals=True,export_vertex_color='NONE',export_skins=True,export_influence_nb=4,
        export_optimize_animation_size=False,export_rest_position_armature=True,export_loglevel=-1)
    rig.action(arm,None,1)
    src,b=read('refs/tobit.glb')
    draft,raw=read('tmp/sampled.glb')
    print('Blender action ranges',clips(draft),'original',clips(src))
    assert clips(src)==clips(draft)
    assert set(curves(src))==set(curves(draft))
    def joints(g):return [g['nodes'][i]['name'] for i in g['skins'][0]['joints']]
    assert joints(src)==joints(draft)
    assert np.allclose(stream(src,b,6),stream(draft,raw,draft['skins'][0]['inverseBindMatrices']),atol=.00001)
    # Preserve every sample, including constant channels that Blender can
    # merge, without keeping any byte ranges from the old mesh.
    g={k:v for k,v in src.items() if k in ('asset','nodes','scenes','scene','skins','animations')}
    g.update(meshes=draft['meshes'],bufferViews=[],accessors=[])
    g['meshes'][0]['name']='body'
    primitive=g['meshes'][0]['primitives'][0]
    assert primitive['indices']==5 and set(primitive['attributes'].values())==set(range(5))
    out=bytearray()
    def append(chunk,meta=None):
        v=dict(meta or {},byteOffset=len(out),buffer=0,byteLength=len(chunk))
        out.extend(chunk);out.extend(bytes(-len(out)%4))
        g['bufferViews'].append(v)
        return len(g['bufferViews'])-1
    for i in range(len(src['accessors'])):
        file,buf=(draft,raw) if i<6 else (src,b)
        a=file['accessors'][i]
        view=a['bufferView']
        k=append(buf[region(file,view)],file['bufferViews'][view])
        g['accessors'].append(dict(a,bufferView=k))
    jpg=open('tmp/base.jpg','rb').read()
    g['images']=[dict(name='Tobit',mimeType='image/jpeg',bufferView=append(jpg))]
    g['textures']=[dict(source=0,sampler=0)]
    g['samplers']=[dict(magFilter=9729,minFilter=9987)]
    g['materials']=[dict(name='body',pbrMetallicRoughness=dict(baseColorTexture=dict(index=0),metallicFactor=0))]
    g['buffers']=[dict(byteLength=len(out))]
    js=json.dumps(g,ensure_ascii=False,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    with open('out/tobit.glb','wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(out),len(js),b'JSON'))
        f.write(js)
        f.write(struct.pack('<I4s',len(out),b'BIN\0'))
        f.write(out)
def inspect(path='out/tobit.glb'):
    r,b=read('refs/tobit.glb')
    g,data=read(path)
    assert g['nodes']==r['nodes'] and g['skins']==r['skins']
    assert not any(g.get(k) for k in ('cameras','extensionsRequired','extensionsUsed'))
    assert len(g['skins'][0]['joints'])==18
    assert g['animations']==r['animations']
    for i in range(6,len(r['accessors'])):assert np.array_equal(stream(r,b,i),stream(g,data,i))
    assert len(g['meshes'])==len(g['materials'])==len(g['images'])==len(g['textures'])==1
    assert g['meshes'][0]['name']==g['materials'][0]['name']=='body'
    p=g['meshes'][0]['primitives'][0]
    at=p['attributes']
    assert set(at)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
    pos=stream(g,data,at['POSITION'])
    assert abs(pos[:,1].max()-1.79)<1e-6 and abs(pos[:,1].min())<1e-6
    assert np.max(abs(np.linalg.norm(stream(g,data,at['NORMAL']),axis=1)-1))<1e-4
    w=stream(g,data,at['WEIGHTS_0'])
    assert np.allclose(w.sum(1),1) and w.shape[1]==4
    img=data[region(g,g['images'][0]['bufferView'])]
    # UV splits duplicate positions in glTF. Weld exactly equal positions
    # to check closure on the final exported primitive, including seams.
    idx=stream(g,data,p['indices']).reshape(-1,3)
    n=len(idx)
    xyz,inverse=np.unique(pos,axis=0,return_inverse=True)
    topology=inverse.ravel()[idx]
    edges=np.stack((topology,np.roll(topology,-1,axis=1)),axis=2).reshape(-1,2)
    pairs,counts=np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)
    assert np.all(counts==2) and len(xyz)-len(pairs)+n==2
    assert len(np.unique(edges,axis=0))==len(edges)
    uv=stream(g,data,at['TEXCOORD_0'])[idx]
    areas=np.abs(np.linalg.det(uv[:,1:]-uv[:,0:1]))*.5
    print('UV coverage',float(areas.sum()))
    assert np.all(areas>0) and areas.sum()>.75
    print('final GLB',os.path.getsize(path),'bytes',len(img),'bytes JPEG',n,'triangles',len(pos),'split vertices')
    assert os.path.getsize(path)<500000 and n<=3500 and len(img)<=260000 and img[:2]==b'\xff\xd8'
    assert clips(r)==clips(g)
    print('Matched original nodes, skin, inverse binds, key times and transforms')
    for name in clips(r):
        print(name,'reference and new seconds',*[round(clips(f)[name][1]-clips(f)[name][0],6) for f in (r,g)])
    return n,len(img),os.path.getsize(path)

def audit(o):
    import packing
    uv,extra,groups=packing.sets(o)
    rect=[(uv[ix].min(0),uv[ix].max(0)) for sets in groups.values() for ix in sets]
    print('UV islands',len(rect))
    dist=min(np.linalg.norm(np.maximum(np.maximum(a-d,c-b),0)) for j,(a,b) in enumerate(rect) for c,d in rect[:j])
    print('Smallest gap between UV bounds',dist)
    assert dist>=8 and not extra
    m=o.data
    edges=np.array([tuple(e.vertices) for e in m.edges])
    vs=np.array([v.co[:] for v in m.vertices])
    print('shortest edge',np.linalg.norm(vs[edges[:,0]]-vs[edges[:,1]],axis=1).min())
    assert np.linalg.norm(vs[edges[:,0]]-vs[edges[:,1]],axis=1).min()>=.01
    bm=bmesh.new();bm.from_mesh(m)
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    assert all(v.is_manifold for v in bm.verts)
    component=[next(iter(bm.verts))]
    seen=set(component)
    for v in component:
        for e in v.link_edges:
            q=e.other_vert(v)
            if q not in seen:
                seen.add(q)
                component.append(q)
    assert len(seen)==len(bm.verts)
    print('closed, consistently oriented',len(bm.verts),len(bm.edges),len(bm.faces))
    bm.free()
