"""Retain reference action and bone bytes while substituting Blender's new bound surface."""
import bpy,os,json,struct,copy
import numpy as np,rig
from inspectglb import read
from preserve import clips,curves,stream,region
def export(obj,arm,ref,dest):
    tmp='tmp/sampled.glb'
    rig.action(arm,None,1)
    bpy.ops.object.select_all(action='DESELECT')
    for o in [obj,arm]:o.select_set(True)
    bpy.context.view_layer.objects.active=arm
    arm.data.pose_position='POSE'
    bpy.ops.export_scene.gltf(filepath=os.path.abspath(tmp),use_selection=True,export_format='GLB',
        export_apply=False,export_yup=True,export_force_sampling=True,export_animation_mode='ACTIONS',export_animations=True,
        export_frame_step=2,export_frame_range=False,export_morph=False,export_lights=False,export_cameras=False,export_anim_single_armature=True,
        export_texcoords=True,export_normals=True,export_vertex_color='NONE',export_skins=True,export_influence_nb=4,
        export_optimize_animation_size=False,export_rest_position_armature=True,export_loglevel=-1)
    rig.action(arm,None,1)
    g,bb=read(tmp)
    rg,rb=read(ref)
    print('sampled',clips(g),'orig',clips(rg))
    assert clips(g)==clips(rg)
    assert set(curves(g))==set(curves(rg))
    assert g['skins']==rg['skins']
    assert [n['name'] for n in g['nodes']]==[n['name'] for n in rg['nodes']]
    assert len(g['meshes'])==len(g['materials'])==1
    # all exports use one tightly packed view per accessor here
    doc=copy.deepcopy(rg)
    for k in ['meshes','materials','images','textures','samplers']:
        if k in g:doc[k]=g[k]
    doc['materials'][0]['name']='body'
    doc['meshes'][0]['name']='body'
    doc['materials'][0]['pbrMetallicRoughness']['metallicFactor']=0
    doc['asset']['generator']='Blender 5.1 | Berthe'
    data=bytearray()
    def insert(spec,chunk):
        spec=dict(spec,byteOffset=len(data),byteLength=len(chunk))
        data.extend(chunk)
        data.extend(b'\x00'*(-len(data)%4))
        return spec
    assert g['meshes'][0]['primitives'][0]['attributes']=={'POSITION':0,'NORMAL':1,'TEXCOORD_0':2,'JOINTS_0':3,'WEIGHTS_0':4}
    for i in range(6):
        assert rg['accessors'][i]['bufferView']==i
        a=g['accessors'][i];b=a['bufferView']
        doc['accessors'][i]=dict(a,bufferView=i)
        doc['bufferViews'][i]=insert(g['bufferViews'][b],bb[region(g,b)])
    for i in range(6,len(rg['bufferViews'])):
        doc['bufferViews'][i]=insert(rg['bufferViews'][i],rb[region(rg,i)])
    jpeg=open('tmp/berthe.jpg','rb').read()
    doc['images']=[{'name':'Berthe','mimeType':'image/jpeg','bufferView':len(doc['bufferViews'])}]
    doc['bufferViews'].append(insert({'buffer':0},jpeg))
    doc['buffers'][0]['byteLength']=len(data)
    js=json.dumps(doc,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    with open(dest,'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(data),len(js),b'JSON'))
        f.write(js)
        f.write(struct.pack('<I4s',len(data),b'BIN\x00'))
        f.write(data)
    return verify(ref,dest)
def verify(ref,dest):
    a,b=read(ref)
    g,r=read(dest)
    assert g['nodes']==a['nodes'] and g['skins']==a['skins'] and g['animations']==a['animations']
    assert g['accessors'][6:]==a['accessors'][6:]
    for j in range(6,len(a['bufferViews'])):
        assert r[region(g,j)]==b[region(a,j)]
    print('checked',len(g['skins'][0]['joints']),'bones and',len(curves(g)),'channels')
    for name,(s,t) in clips(a).items():
        x,y=clips(g)[name]
        print('seconds',name,t-s,y-x)
        assert (x,y)==(s,t)
    assert g['materials'][0]['name']==g['meshes'][0]['name']=='body'
    assert not any(k in g for k in ('cameras','extensionsRequired'))
    assert len(g['images'])==len(g['meshes'])==len(g['materials'])==1
    assert len(g['meshes'][0]['primitives'])==1
    assert np.max(abs(stream(g,r,4).sum(1)-1))<.00001
    assert g['accessors'][3]['type']==g['accessors'][4]['type']=='VEC4'
    assert np.max(stream(g,r,3))<18
    assert np.allclose(np.linalg.norm(stream(g,r,1),axis=1),1,atol=.001)
    im=r[region(g,g['images'][0]['bufferView'])]
    assert im.startswith(b'\xff\xd8') and len(im)<=260000
    pos=stream(g,r,0)
    assert pos[:,1].min()>=-.0001 and abs(pos[:,1].max()-1.7)<.005
    triangles=len(stream(g,r,5))//3
    size=os.stat(dest).st_size
    print('triangles',triangles,'vertices',len(pos),'height',pos[:,1].max(),'jpeg',len(im),'bytes',size)
    assert size<500000 and triangles<=3500
    return triangles,len(im),size

def notes(numbers,margin):
    triangles,jpeg,size=numbers
    with open('out/notes.md','w') as file:
        file.write(f"""# Berthe · Slate mine foreman

- {triangles:,} triangles in one skinned mesh with one material, both named `body`.
- Two closed shells before UV splits. One continuous figure from soles to lamp, plus the rolled plan and its leather holder.
- One 1024 × 1024 base colour JPEG, {jpeg:,} bytes. Minimum UV island gap is {margin:.0f} pixels. The GLB is {size:,} bytes.
- The original 18 bones, inverse binds and sampled tracks match the reference. Idle runs 4.00 s, talk 2.75 s and wave 1.25 s.

The curled fingers share a silhouette, so their painted separations soften in the wave. The bob still has a slightly angular edge behind the ears.

Rebuild with `node blender.mjs make.py`. The four main views use the first idle frame. The portrait and motion studies come from the reimported GLB.
""")
