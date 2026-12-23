from collections import Counter
import bpy,numpy as np,os
from mathutils.bvhtree import BVHTree
import rig
from sculpt import charts
def motion(body,arm):
    rig.action(arm,None,1)
    dep=bpy.context.evaluated_depsgraph_get()
    me=body.data
    labels=[list(charts)[i.value] for i in me.attributes['cloth'].data]
    faces=[list(p.vertices) for p in me.polygons]
    v0=np.array([v.co[:] for v in me.vertices])
    edge=np.array([e.vertices[:] for e in me.edges])
    a,b=edge.T;ln=np.linalg.norm(v0[a]-v0[b],axis=1)
    base=[i for i,label in enumerate(labels) if not label.startswith(('letter','stamp'))]
    anchors={}
    for group in ('stamp','letter0','letter1'):
        anchors[group]=[i for i,label in enumerate(labels) if label.startswith(group)]
    for action in [None]+list(bpy.data.actions):
        name=action.name if action else None
        ct=Counter();worst={};stretch=[]
        for frame in range(1,round(action.frame_range[1])+1 if name else 2,1):
            rig.action(arm,name,frame)
            me=body.evaluated_get(dep).data
            pts=np.array([v.co[:] for v in me.vertices])
            tree=BVHTree.FromPolygons(pts,faces,all_triangles=True)
            if frame==1:
                surface=BVHTree.FromPolygons(pts,[faces[i] for i in base],all_triangles=True)
                for group,ids in anchors.items():
                    bird=BVHTree.FromPolygons(pts,[faces[i] for i in ids],all_triangles=True)
                    closest=min((surface.find_nearest(pts[l])[-1]*1000,l) for i in ids for l in faces[i])
                    inv=min((bird.find_nearest(pts[l])[-1]*1000,l) for l in set(j for i in base for j in faces[i]))
                    print('nearest',name,group,closest,inv)
            for i,j in tree.overlap(tree):
                if i>=j or set(faces[i])&set(faces[j]):continue
                pair=tuple(sorted([labels[i],labels[j]]))
                ct[pair]+=1
                worst[pair]=(frame,i,j,(v0[faces[i]].mean(0)*1000).astype(int).tolist())
            ratio=np.linalg.norm(pts[a]-pts[b],axis=1)/ln
            for l in [ratio.argmin(),ratio.argmax()]:
                stretch.append((float(ratio[l]),frame,edge[l].tolist(),(v0[edge[l]].mean(0)*1000).astype(int).tolist()))
        print(name,'most compressed/extended',min(stretch),max(stretch))
        for k,n in ct.items():print(name,k,n,worst[k])
        assert not ct,'Surface collision in '+str(name)
    rig.action(arm,None,1)
def export(body,arm):
    from inspectglb import read
    from preserve import clips,curves,region,stream
    import json,struct
    rig.action(arm,None,1)
    bpy.ops.object.select_all(action='DESELECT')
    arm.select_set(True);body.select_set(True)
    bpy.context.view_layer.objects.active=arm
    arm.data.pose_position='POSE'
    path=os.path.abspath('tmp/sampled.glb')
    bpy.ops.export_scene.gltf(filepath=path,use_selection=True,export_format='GLB',export_apply=False,
        export_yup=True,export_force_sampling=True,export_animation_mode='ACTIONS',export_animations=True,
        export_frame_step=2,export_frame_range=False,export_morph=False,export_lights=False,export_cameras=False,export_anim_single_armature=True,
        export_texcoords=True,export_normals=True,export_vertex_color='NONE',export_skins=True,export_influence_nb=4,export_image_format='AUTO',
        export_optimize_animation_size=False,export_rest_position_armature=True,export_loglevel=-1)
    rig.action(arm,None,1)
    g,d=read(path);ref,r=read('refs/pim.glb')
    print('export',len(d),g['meshes'],g['images'],g['skins'],g['materials'],clips(g))
    print('source',ref['skins'],clips(ref))
    print('node order',[(n.get('name'),b.get('name')) for n,b in zip(g['nodes'],ref['nodes'])])
    assert clips(ref)==clips(g)
    assert g['skins']==ref['skins']
    assert curves(ref).keys()==curves(g).keys()
    assert all(n['name']==b['name'] for n,b in zip(g['nodes'],ref['nodes']))
    # Preserve every authored sample, including the reference's two-key
    # constant channels. Keep the original inverse binds without roundoff.
    assert g['accessors'][6]['count']==ref['accessors'][6]['count']==18
    assert np.allclose(stream(g,d,6),stream(ref,r,6),atol=1e-5)
    assert g['meshes'][0]['primitives'][0]['attributes']==dict(POSITION=0,NORMAL=1,TEXCOORD_0=2,JOINTS_0=3,WEIGHTS_0=4)
    assert g['meshes'][0]['primitives'][0]['indices']==5
    g['nodes']=ref['nodes'];g['animations']=ref['animations']
    g['meshes'][0]['name']='body'
    out=bytearray();views=[]
    def add(chunk,source={}):
        view=dict(source,buffer=0,byteOffset=len(out),byteLength=len(chunk))
        views.append(view)
        out.extend(chunk);out.extend(b'\0'*(-len(out)%4))
        return len(views)-1
    A=g['accessors'][:6]+ref['accessors'][6:]
    for j,acc in enumerate(A):
        base,data=(g,d) if j<6 else (ref,r)
        k=acc['bufferView']
        acc['bufferView']=add(data[region(base,k)],base['bufferViews'][k])
    jpg=open('tmp/paint.jpg','rb').read()
    g['images']=[dict(bufferView=add(jpg),mimeType='image/jpeg',name='Pim')]
    g['accessors']=A;g['bufferViews']=views;g['buffers']=[dict(byteLength=len(out))]
    js=json.dumps(g,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    dest='out/pim.glb'
    with open(dest,'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(out),len(js),b'JSON'))
        f.write(js)
        f.write(struct.pack('<I4s',len(out),b'BIN\x00'))
        f.write(out)
    ref,r=read('refs/pim.glb')
    check,c=read(dest)
    print('final',os.path.getsize(dest),'bytes')
    for k in clips(ref):print(k,'seconds ref / final',*[round(t[k][1]-t[k][0],6) for t in [clips(ref),clips(check)]])
    assert clips(check)==clips(ref)
    assert check['nodes']==ref['nodes'] and check['skins']==ref['skins']
    assert check['animations']==ref['animations']
    for i in range(6,len(A)):assert np.array_equal(stream(ref,r,i),stream(check,c,i))
    assert len(jpg)<=260000 and len(check['images'])==1 and len(check['materials'])==1 and len(check['meshes'])==1
    assert check['materials'][0]['name']=='body' and check['meshes'][0]['name']=='body'
    p=check['meshes'][0]['primitives'][0]
    assert set(p['attributes'])=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
    assert 'cameras' not in check and 'extensionsRequired' not in check
    assert np.max(abs(stream(check,c,p['attributes']['WEIGHTS_0']).sum(1)-1))<1e-5
    xyz=stream(check,c,p['attributes']['POSITION'])
    assert np.allclose([xyz[:,1].min(),xyz[:,1].max()],[0,1.28])
    n=len(stream(check,c,p['indices']))//3
    assert n<=3500
    assert os.path.getsize(dest)<500000
    print(n,'triangles,',len(jpg),'JPEG bytes, exact rig and animation streams matched')
    return n,len(jpg),os.path.getsize(dest)
def reload():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=24
    bpy.ops.import_scene.gltf(filepath=os.path.abspath('out/pim.glb'))
    obj=bpy.data.objects['body'];arm=bpy.data.objects['pim']
    assert len(arm.data.bones)==18 and len(obj.data.color_attributes)==0
    assert len(obj.data.uv_layers)==1 and not obj.data.shape_keys
    assert obj.parent==arm and len(obj.data.materials)==1
    im=next(n.image for n in obj.data.materials[0].node_tree.nodes if n.type=='TEX_IMAGE')
    assert tuple(im.size)==(1024,1024)
    assert max(len(v.groups) for v in obj.data.vertices)<=4
    assert all(abs(sum(g.weight for g in v.groups)-1)<.00002 for v in obj.data.vertices)
    print('Reimported',len(obj.data.polygons),'triangles.',len(arm.data.bones),'bones.')
    return obj,arm

def finish(triangles,jpg,glb):
    import struct
    from inspectglb import read
    from preserve import clips,stream
    with open('out/sheet.png','rb') as f:
        assert struct.unpack_from('>II',f.read(24),16)==(1600,1290)
    ref,original=read('refs/pim.glb')
    model,final=read('out/pim.glb')
    assert clips(ref)==clips(model)
    print('Clip             source   exported')
    for name,(start,end) in clips(ref).items():
        s,e=clips(model)[name]
        print(f'{name:<16} {end-start:.3f}s   {e-s:.3f}s')
    assert ref['nodes']==model['nodes'] and ref['animations']==model['animations']
    for i in range(6,len(ref['accessors'])):
        assert np.array_equal(stream(ref,original,i),stream(model,final,i))
    with open('out/notes.md','w') as f:
        f.write(f"""# Pim

{triangles:,} triangles at 1.28 m. One mesh and one material, both named `body`. Four closed shells before UV splits. The figure is continuous from shoes to hair, with one bird in the hair and two in the pocket.

The GLB is {glb:,} bytes. Its single 1024 × 1024 base colour JPEG is {jpg:,} bytes. UV islands have 10 pixels of clearance. Lighting and wear are baked in.

All 18 bones and original animation samples match `refs/pim.glb`. Idle runs 4.00 s, talk 2.75 s and wave 1.25 s.

The grin stays fixed during talk. The fingers and the backs of the curls still look angular up close, and the pocket birds read best from behind.

Rebuild with `node blender.mjs make.py`. The built-in image tool made `pim-concept.png` from `concept-prompt.txt`. The bake uses its face and paper bird.
""")
