"""Use Blender's skinned GLB mesh, restore exact original bind and sampled motion streams,
then verify the result through a fresh decode."""
import bpy,rig,os,struct,json,numpy as np
from inspectglb import read
from preserve import clips,stream,region,curves
from packing import sets
refpath='refs/m2-ebba.glb'
dest='out/m2-ebba.glb'
def sampled(o,arm):
    path='tmp/working.glb'
    rig.action(arm,None,1)
    bpy.ops.object.select_all(action='DESELECT')
    o.select_set(True);arm.select_set(True)
    bpy.context.view_layer.objects.active=arm
    arm.data.pose_position='POSE'
    bpy.ops.export_scene.gltf(filepath=os.path.abspath(path),use_selection=True,export_format='GLB',
        export_apply=False,export_yup=True,export_force_sampling=True,export_animation_mode='ACTIONS',export_animations=True,
        export_frame_step=2,export_frame_range=False,export_morph=False,export_lights=False,export_cameras=False,export_anim_single_armature=True,
        export_texcoords=True,export_normals=True,export_vertex_color='NONE',export_skins=True,export_influence_nb=4,
        export_optimize_animation_size=False,export_rest_position_armature=True,export_loglevel=-1)
    rig.action(arm,None,1)
    return read(path)
def jpeg(o,avail):
    img=next(n.image for n in o.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
    sc=bpy.context.scene
    sc.view_settings.view_transform='Standard'
    sc.render.dither_intensity=0
    sc.render.image_settings.file_format='JPEG';sc.render.image_settings.color_mode='RGB'
    for qual in range(97,70,-1):
        sc.render.image_settings.quality=qual
        img.save_render(os.path.abspath('tmp/atlas.jpg'),scene=sc)
        jpg=open('tmp/atlas.jpg','rb').read()
        if len(jpg)<=min(259999,avail):
            print('JPEG',qual,len(jpg))
            return jpg
    raise ValueError('Insufficient image space')
def export(o,arm):
    old,b=read(refpath)
    work,r=sampled(o,arm)
    print('Blender export',work['meshes'],work['skins'],clips(work))
    assert clips(work)==clips(old)
    assert list(n['name'] for n in work['nodes'])==list(n['name'] for n in old['nodes'])
    assert old['skins']==work['skins']
    assert set(curves(work))==set(curves(old))
    # Archive the exact samples beyond accessor 5, including the inverse binds.
    g=old.copy()
    g['meshes']=work['meshes'];g['meshes'][0]['name']='body'
    g['accessors']=work['accessors'][:6]+old['accessors'][6:]
    g['materials']=[dict(name='body',pbrMetallicRoughness=dict(metallicFactor=0,roughnessFactor=1,baseColorTexture={'index':0}))]
    g['textures']=[{'source':0}]
    g['images']=[dict(name='Ebba',mimeType='image/jpeg',bufferView=len(g['accessors']))]
    g['bufferViews']=[]
    raw=bytearray()
    def append(payload,view):
        raw.extend(bytes(-len(raw)%4))
        g['bufferViews'].append(dict(view,byteOffset=len(raw),byteLength=len(payload)))
        raw.extend(payload)
    for i,ac in enumerate(g['accessors']):
        f,blob=(work,r) if i<6 else (old,b)
        k=ac['bufferView']
        assert k==i
        append(blob[region(f,k)],f['bufferViews'][k])
    avail=499900-len(raw)-len(json.dumps(g,separators=(',',':')))-180
    jpg=jpeg(o,avail)
    append(jpg,{'buffer':0})
    g['buffers']=[{'byteLength':len(raw)}]
    raw.extend(bytes(-len(raw)%4))
    js=json.dumps(g,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    with open(dest,'wb') as out:
        out.write(struct.pack('<4sIII4s',b'glTF',2,len(js)+len(raw)+28,len(js),b'JSON'))
        out.write(js)
        out.write(struct.pack('<I4s',len(raw),b'BIN\x00'))
        out.write(raw)
    return verify(o)
def verify(o):
    ref,r=read(refpath);g,b=read(dest)
    assert g['nodes']==ref['nodes'] and g['skins']==ref['skins']
    assert g['animations']==ref['animations'] and clips(g)==clips(ref)
    assert len(g['accessors'])==len(ref['accessors'])
    for i in range(6,len(g['accessors'])):assert np.array_equal(stream(g,b,i),stream(ref,r,i))
    assert len(g['meshes'])==len(g['materials'])==len(g['images'])==1
    assert 'cameras' not in g and not g.get('extensionsRequired')
    assert len(g['meshes'][0]['primitives'])==1 and not g['meshes'][0].get('weights')
    assert g['images'][0]['mimeType']=='image/jpeg'
    assert g['materials'][0]['name']==g['meshes'][0]['name']=='body'
    prim=g['meshes'][0]['primitives'][0]
    assert prim['attributes']=={'POSITION':0,'NORMAL':1,'TEXCOORD_0':2,'JOINTS_0':3,'WEIGHTS_0':4}
    assert prim['indices']==5
    pos,nrm,uv,j,w,tri=(stream(g,b,i) for i in range(6))
    assert np.isfinite(pos).all() and np.allclose(np.linalg.norm(nrm,axis=1),1,atol=1e-5)
    assert w.shape[1]==4 and np.allclose(w.sum(1),1)
    assert np.abs(pos[:,1].max()-1.57)<1e-5
    assert min(pos[j[:,0]!=0,1])==0
    assert np.all(w[j[:,0]==0,0]==1)
    prop=pos[j[:,0]==0]
    oldprop=stream(ref,r,0)[stream(ref,r,3)[:,0]==0]
    for extreme in (np.min,np.max):assert np.max(abs(extreme(prop,0)-extreme(oldprop,0)))<.00001
    print('Root prop min, max',prop.min(0),prop.max(0))
    # Collapse only exporter splits for a topology test on the delivered data.
    points,ix=np.unique(pos,axis=0,return_inverse=True)
    faces=ix[tri.reshape(-1,3)]
    edges=np.vstack([faces[:,[i,(i+1)%3]] for i in range(3)])
    assert len(np.unique(edges,axis=0))==len(edges)
    assert np.all(np.unique(np.sort(edges,axis=1),axis=0,return_counts=True)[1]==2)
    neighbours=[set() for _ in points]
    for a,b in edges:neighbours[a].add(b)
    unseen=set(range(len(points)));components=[]
    while unseen:
        q=[unseen.pop()]
        for a in q:
            more=unseen.intersection(neighbours[a])
            q.extend(more);unseen-=more
        components.append(len(q))
    print('Closed components by welded position:',components)
    assert len(components)==2
    for flag in (False,True):
        a0,b0,c0=points[faces[(j[tri.reshape(-1,3)[:,0],0]==0)==flag]].transpose(1,0,2)
        assert np.sum(a0*np.cross(b0,c0))>0

    print('Original / delivered animations',clips(ref),clips(g))
    assert uv.min()>0 and uv.max()<1
    u,_,groups=sets(o)
    uvboxes=[(u[index].min(0),u[index].max(0)) for segs in groups.values() for index in segs]
    sep=min(np.linalg.norm(np.maximum(np.maximum(a-d,c-b),0)) for i,(a,b) in enumerate(uvboxes) for c,d in uvboxes[:i])
    print('charts and gap',len(uvboxes),sep)
    assert sep>=8
    n=len(tri)//3
    jpgsize=g['bufferViews'][g['images'][0]['bufferView']]['byteLength']
    sz=os.stat(dest).st_size
    print('Result',n,'triangles',len(pos),'exported vertices,',jpgsize,'JPEG bytes,',sz,'total')
    assert sz<500000 and n<=3500 and jpgsize<=260000
    return n,jpgsize,sz,len(uvboxes),sep

def roundtrip(o,arm,n):
    assert len(arm.data.bones)==18
    assert o.parent==arm and len(o.data.polygons)==n
    assert len(o.data.uv_layers)==1 and not o.data.color_attributes and not o.data.shape_keys
    assert len(o.data.materials)==1 and o.data.materials[0].name=='body'
    assert all(0<len(v.groups)<=4 for v in o.data.vertices)
    img=next(node.image for node in o.data.materials[0].node_tree.nodes if node.type=='TEX_IMAGE')
    assert tuple(img.size)==(1024,1024)
    ranges=clips(read(refpath)[0])
    assert set(ranges)=={a.name for a in bpy.data.actions}
    for a in bpy.data.actions:
        assert np.allclose(ranges[a.name],np.array(a.frame_range)/24)
    print('Reimported model, verified image and rig. Durations in seconds:',{n:round(b-a,5) for n,(a,b) in ranges.items()})
def notes(n,jpgsize,size,charts,gap):
    with open('out/notes.md','w') as f:
        f.write(f"""# Ebba

{n:,} triangles in one skinned mesh with two closed shells, Ebba and her spade. One 1024 × 1024 base colour JPEG ({jpgsize:,} bytes), {charts} UV islands, minimum gap {gap:g} pixels. The GLB is {size:,} bytes.

Ebba stands 1.57 m tall. The spade stays on `root` with its blade 21 mm below the soles, as in the reference. All 18 bones, inverse bind matrices and motion samples match the source. The loops last 4 s for idle, 2.75 s for talk and 1.25 s for wave.

The nape curls still show a few facets up close. At 512 pixels the finest sleeve stitches start to merge.

Rebuild with `node blender.mjs make.py`. The sheet shows the reimported GLB with unlit shading.
""")
