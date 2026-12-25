"""Blender's sampled action export, with roundoff removed from the shipped rig."""
import struct,os,json
import numpy as np,bpy
from preserve import read,region,stream,clips,curves
import rig
from pathlib import Path
SOURCE='refs/m4-tove.glb'
DEST='out/m4-tove.glb'
def export(body,arm):
    rig.action(arm,None,1)
    bpy.ops.object.select_all(action='DESELECT')
    body.name=body.data.name='body'
    for o in [body,arm]:o.select_set(True)
    bpy.context.view_layer.objects.active=arm
    arm.data.pose_position='POSE'
    bpy.ops.export_scene.gltf(filepath=os.path.abspath('tmp/action.glb'),use_selection=True,export_format='GLB',
        export_apply=False,export_yup=True,export_force_sampling=True,export_animation_mode='ACTIONS',export_animations=True,
        export_frame_step=1,export_frame_range=False,export_morph=False,export_lights=False,export_cameras=False,export_anim_single_armature=True,
        export_texcoords=True,export_normals=True,export_vertex_color='NONE',export_skins=True,export_influence_nb=4,
        export_optimize_animation_size=False,export_rest_position_armature=True,export_loglevel=-1)
    rig.action(arm,None,1)
    finalize()

def finalize():
    ref,r=read(SOURCE)
    g,data=read('tmp/action.glb')
    print('Exported',clips(g))
    assert g['skins']==ref['skins'] and clips(g)==clips(ref)
    assert [n['name'] for n in g['nodes']]==[n['name'] for n in ref['nodes']]
    assert curves(ref).keys()==curves(g).keys()
    assert g['meshes'][0]['primitives'][0]['indices']==5
    # The Blender importer converts joint bases and timing to floating point.
    # Retain its new geometry and replace the re-sampled key streams by the
    # original sampled streams, including the two-key constant channels.
    out=ref
    out['meshes']=g['meshes']
    out['meshes'][0]['name']='body'
    for key in ('materials','textures','samplers'):
        if key in g:out[key]=g[key]
    assert len(out['materials'])==1
    out['materials'][0]['name']='body'
    img=Path('tmp/tove.jpg').read_bytes()
    out['images']=[{'name':'Tove','mimeType':'image/jpeg','bufferView':len(out['bufferViews'])}]
    assert all(a['bufferView']==i for i,a in enumerate(out['accessors']))
    for i in range(6):
        out['accessors'][i]=dict(g['accessors'][i],bufferView=i)
    buf=bytearray()
    for i in range(len(out['bufferViews'])):
        if i<6:
            view=g['accessors'][i]['bufferView']
            part=data[region(g,view)]
            info=g['bufferViews'][view]
        else:
            part=r[region(ref,i)]
            info=ref['bufferViews'][i]
        out['bufferViews'][i]=dict(info,byteOffset=len(buf),byteLength=len(part))
        buf+=part;buf+=b'\0'*(-len(buf)%4)
    out['bufferViews'].append({'buffer':0,'byteOffset':len(buf),'byteLength':len(img)})
    buf+=img
    out['buffers'][0]['byteLength']=len(buf)
    buf+=b'\0'*(-len(buf)%4)
    raw=json.dumps(out,separators=(',',':')).encode()
    raw+=b' '*(-len(raw)%4)
    with open(DEST,'wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(raw)+len(buf),len(raw),b'JSON'))
        f.write(raw)
        f.write(struct.pack('<I4s',len(buf),b'BIN\0'))
        f.write(buf)
    validate()

def validate():
    ref,r=read(SOURCE)
    g,b=read(DEST)
    assert g['nodes']==ref['nodes'] and g['skins']==ref['skins']
    assert g['animations']==ref['animations']
    for i in range(6,len(ref['accessors'])):
        assert np.array_equal(stream(g,b,i),stream(ref,r,i))
    assert len(g['images'])==len(g['materials'])==len(g['meshes'])==1
    assert g['materials'][0]['name']==g['meshes'][0]['name']=='body'
    p=g['meshes'][0]['primitives'][0]
    attrs=p['attributes']
    assert set(attrs)=={'POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0'}
    assert not ('cameras' in g or 'extensionsRequired' in g or 'targets' in p)
    assert len(g['skins'][0]['joints'])==18
    assert np.max(abs(stream(g,b,attrs['WEIGHTS_0']).sum(1)-1))<1e-5
    assert np.max(stream(g,b,attrs['JOINTS_0']))<18
    pos=stream(g,b,attrs['POSITION'])
    assert abs(pos[:,1].max()-1.34)<.00001 and abs(pos[:,1].min())<.00001
    assert np.max(abs(np.linalg.norm(stream(g,b,attrs['NORMAL']),axis=1)-1))<.0001
    print('extent',pos.min(0),pos.max(0))
    tris=len(stream(g,b,p['indices']))//3
    jpeg=b[region(g,g['images'][0]['bufferView'])]
    assert jpeg[:2]==b'\xff\xd8' and jpeg==Path('tmp/tove.jpg').read_bytes()
    bytecount=os.stat(DEST).st_size
    print('GLB bytes',bytecount,'JPEG bytes',len(jpeg),'triangles',tris,'exported vertices',len(pos))
    assert len(jpeg)<260000 and bytecount<500000 and tris<=3500
    def duration(glb):return {key:t1-t0 for key,(t0,t1) in clips(glb).items()}
    print('Reference',duration(ref),'Result',duration(g))
    assert duration(g)==duration(ref)
    print('Identical skeleton, bind transforms, and',len(curves(g)),'sampled channels')
    return tris,len(jpeg),bytecount

def notes():
    from layout import layout
    tris,tex,size=validate()
    Path('out/notes.md').write_text(f"""# Tove

The 1.34 m figure has **{tris:,} triangles** in one closed shell with zero loose parts. The GLB is {size:,} bytes. The single `body` material uses a 1024 × 1024 base colour JPEG of {tex:,} bytes. The {len(layout)} UV islands have at least 10 pixels between them.

All 18 bones, bind transforms and sampled keys match the reference. The loops run for 4.00 s (idle), 2.75 s (talk) and 1.25 s (wave). The four main views use the first idle frame.

**What I’d improve**  
The pom-pom still looks a little faceted in close profile. The raised sleeve narrows at the shoulder during the wave. Her painted grin stays fixed through talk.

Rebuild from the project folder with `node blender.mjs make.py`.
""",encoding="utf-8")
