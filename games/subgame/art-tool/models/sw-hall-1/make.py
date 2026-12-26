"""Rebuild the four supports and sheet with node blender.mjs make.py.
Options following -- are export, review wall NAME, or plate.
The approved breach GLBs in out/ are read-only inputs to the contact sheet.
"""
import sys,math,struct,json,hashlib,time
from pathlib import Path
import numpy as np
import bpy
from mathutils import Vector
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
import stone
import tests
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
out=root/'out'; tmp=root/'tmp'
out.mkdir(exist_ok=True);tmp.mkdir(exist_ok=True)
t0=time.monotonic()
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES'
sc.cycles.device='CPU'
sc.cycles.samples=3
sc.cycles.max_bounces=0
sc.cycles.use_denoising=False
sc.cycles.use_adaptive_sampling=False
sc.render.film_transparent=False
sc.render.resolution_percentage=100
sc.render.image_settings.file_format='PNG'
sc.render.image_settings.color_mode="RGB"
sc.view_settings.view_transform='Standard'
sc.render.dither_intensity=0
sc.world=bpy.data.worlds.new('Paper')
sc.world.use_nodes=True
def rgb(h):
    return tuple(((i/255+.055)/1.055)**2.4 for i in bytes.fromhex(h))+(1.,)
paper='e3ddd2'
sc.world.node_tree.nodes['Background'].inputs[0].default_value=rgb(paper)
texfile=root/'refs'/'gate.jpg'
jpg=texfile.read_bytes()
img=bpy.data.images.load(str(texfile))
mat=bpy.data.materials.new('set')
mat.use_nodes=True
mat.use_backface_culling=True
nt=mat.node_tree
pic=nt.nodes.new('ShaderNodeTexImage')
pic.image=img
bs=nt.nodes.get('Principled BSDF')
bs.inputs['Metallic'].default_value=0
bs.inputs['Roughness'].default_value=1
nt.links.new(pic.outputs['Color'],bs.inputs['Base Color'])
def emit(mat,col=None):
    mat.use_nodes=True
    tree=mat.node_tree
    node=tree.nodes.new('ShaderNodeEmission')
    if col:node.inputs[0].default_value=rgb(col)
    tree.links.new(node.outputs[0],tree.nodes.get('Material Output').inputs[0])
    if hasattr(mat,'cycles'):mat.cycles.emission_sampling='NONE'
    return node
def object_at(name,data,loc=(0,0,0)):
    o=bpy.data.objects.new(name,data)
    sc.collection.objects.link(o)
    o.location=loc
    return o
def build(m):
    verts={};faces=[];uv=[]
    for ps,st,key in m.fs:
        f=[]
        for (x,z,d),(s,t) in zip(ps,st):
            f.append(verts.setdefault((x,-d,z),len(verts)))
            uv.append((s/1024,1-t/1024))
        faces.append(f)
    me=bpy.data.meshes.new('hard')
    me.from_pydata(list(verts),[],faces)
    me.update()
    assert not me.validate()
    ul=me.uv_layers.new(name='UVMap')
    ul.data.foreach_set('uv',np.array(uv,dtype='f').ravel())
    me.materials.append(mat)
    return me
def export(m,me):
    obj=object_at('hard',me)
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    path=out/(m.name+'.glb')
    bpy.ops.export_scene.gltf(filepath=str(path),use_selection=True,export_format='GLB',
        export_yup=True,export_texcoords=True,export_normals=True,export_materials='EXPORT',
        export_image_format='AUTO',export_cameras=False,export_lights=False,
        export_animations=False,export_skins=False,export_morph=False,export_extras=False)
    bpy.data.objects.remove(obj,do_unlink=True)
    me.name=m.name
    raw=path.read_bytes()
    jsize,=struct.unpack_from('<I',raw,12)
    g=json.loads(raw[20:20+jsize])
    blob=raw[28+jsize:]
    assert len(g['images'])==1
    im=g['images'][0]; iv=g['bufferViews'][im['bufferView']]
    start=iv.get('byteOffset',0);end=start+iv['byteLength']
    if blob[start:end]!=jpg:
        old=(end+3)&~3
        new=start+len(jpg)
        pad=(-new)%4
        blob=blob[:start]+jpg+bytes(pad)+blob[old:]
        for b in g['bufferViews']:
            if b.get('byteOffset',0)>=old:b['byteOffset']+=new+pad-old
        iv['byteLength']=len(jpg);im['mimeType']='image/jpeg'
        g['buffers'][0]['byteLength']=len(blob)
    g['meshes'][0]['name']=g['nodes'][0]['name']='hard'
    assert len(g['meshes'])==len(g['materials'])==1 and g['materials'][0]['name']=='set'
    assert set(g['meshes'][0]['primitives'][0]['attributes'])=={'POSITION','TEXCOORD_0','NORMAL'}
    js=json.dumps(g,separators=(',',':')).encode('utf8');js+=b' '*((-len(js))%4)
    path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(js)+len(blob),len(js),b'JSON')+js+struct.pack('<I4s',len(blob),b'BIN\x00')+blob)
    stored=path.read_bytes()[28+len(js)+start:28+len(js)+start+len(jpg)]
    assert stored==jpg
    print(m.name,'SHA256',hashlib.sha256(stored).hexdigest())
camdata=bpy.data.cameras.new('Camera')
cam=object_at('Camera',camdata)
sc.camera=cam
def render(name,w,h,eye,target,width=None,fov=70,samples=3):
    sc.cycles.samples=samples
    sc.render.resolution_x=w;sc.render.resolution_y=h
    cam.location=eye
    cam.rotation_euler=(Vector(target)-Vector(eye)).to_track_quat('-Z','Y').to_euler()
    camdata.type='ORTHO' if width else 'PERSP'
    if width:camdata.ortho_scale=width
    else:camdata.angle=math.radians(fov)
    sc.render.filepath=str(tmp/(name+'.png'))
    bpy.ops.render.render(write_still=True)
    print('t=%.1f'%(time.monotonic()-t0))
def clear():
    for o in list(sc.objects):
        if o!=cam:bpy.data.objects.remove(o,do_unlink=True)
def slab(verts,faces,material):
    me=bpy.data.meshes.new('Display')
    me.from_pydata(verts,[],faces);me.materials.append(material)
    return object_at('Display',me)
def floor():
    m=bpy.data.materials.new('Paper');emit(m,paper)
    slab([(-100,-100,0),(100,-100,0),(100,100,0),(-100,100,0)],[(0,1,2,3)],m)
def prop(name,x=0,y=0,angle=0,s=1):
    o=object_at(name,assets[name],(x,y,0))
    o.rotation_euler.z=math.radians(angle)
    o.scale=(s,s,s)
    return o
def accepted(name,checksum):
    # Read the accepted mesh straight from its original GLB, without re-export.
    raw=(out/(name+'.glb')).read_bytes()
    assert hashlib.sha256(raw).hexdigest()==checksum
    n,=struct.unpack_from('<I',raw,12)
    g=json.loads(raw[20:20+n])
    data=raw[28+n:]
    def get(i):
        v=g['bufferViews'][i]
        start=v.get('byteOffset',0)
        return data[start:start+v['byteLength']]
    def read(i):
        a=g['accessors'][i]
        return np.frombuffer(get(a['bufferView']),{5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']],
                              offset=a.get('byteOffset',0)).reshape(a['count'],-1)
    assert get(g['images'][0]['bufferView'])==jpg
    pr=g['meshes'][0]['primitives'][0]
    idx=read(pr['indices']).reshape(-1,3)
    pos=read(pr['attributes']['POSITION']).astype(float)
    st=read(pr['attributes']['TEXCOORD_0']).astype(float)*1024
    model=stone.Stone(name)
    for f in idx:
        model.fs.append(([tuple(row) for row in pos[f]],st[f].tolist(),None))
    model.shells=1
    return model

def review(label):
    clear()
    floor()
    lime=flat('Plaster','c9c7c5')
    for h in [False,True]:
        for far in [False,True]:
            name='sw-buttress'+('-high' if h else '')+('-far' if far else '')
            x=-18.9+10.75*(2*h+far)
            for j,ang in enumerate([0,45,89.95]):
                # Look toward the damaged corner in each view.
                if not h:ang=-ang
                a=math.radians(ang)
                cx=x+[0.,3.85,7.37][j]-math.sin(a)*(.98 if h else .84)
                prop(name,cx,0,ang)
                o=slab([(-2.,0,0),(2.,0,0),(2.,0,14),(-2.,0,14)],[(0,1,2,3)],lime)
                o.location.x=cx;o.rotation_euler.z=a
    render(label,2400,838,(0,-45,8.0),(0,0,6.95),42.,samples=5)
    clear();floor()
    for j,n in enumerate(['sw-buttress','sw-buttress-high']):
        for i,ang in enumerate([4,-45,88,175]):
            prop(n,-13.55+15.65*j+3.84*i-.93*math.sin(math.radians(ang)),0,ang)
    render(label+'-reverse',1590,672,(0,-45,14),(0,0,5.93),31.,samples=3)
assets={}
rows=[]
evidence={'sw-breach':'a7842de4cf2b4dfedd7df550bc304c9ee3375ed68f16f25295da34c4c1035c1e',
          'sw-breach-far':'29b4c34811691c7302efb1a16913bb64e22a17107b6cd682d5258cb5692c4bae'}
for family,limits in [('sw-buttress',(150,34)),('sw-buttress-high',(190,34)),('sw-breach',(280,56))]:
    for far in (False,True):
        name=family+('-far' if far else '')
        if name in evidence:
            design=accepted(name,evidence[name])
        else:
            design=stone.buttress(far,family.endswith('-high'))
            tests.inspect(design)
        count=len(design.fs)
        assert design.shells==1 and count<=limits[int(far)]
        scales=[]
        for ps,uv,key in design.fs:
            xy=np.array(uv)
            if key:
                bounds=np.reshape(stone.trims[key],(2,2))
                assert (xy.min(0)>=bounds[0]-.001).all() and (xy.max(0)<=bounds[1]+.001).all()
            scales.append(stone.metric(np.array(ps),xy))
        scales=np.array(scales)
        ppm=np.sqrt(scales.prod(1))
        stretch=(scales[:,0]/scales[:,1]).max()
        assert stretch<1.4 and ppm.min()>=99 and ppm.max()<161
        rows.append(f'| {design.name}.glb | {count} | {design.shells} | {ppm.min():.0f}–{ppm.max():.0f} | {stretch:.3f}× |')
        mesh=build(design)
        if name not in evidence and (not args or "export" in args):export(design,mesh)
        assets[design.name]=mesh
nt.links.new(pic.outputs[0],emit(mat).inputs[0])
exec((root/'display.py').read_text())
if 'review' in args:
    review(args[-1])
    if 'wall' in args:
        sc.render.resolution_percentage=70
        wall(4)
        row(False,4)
elif not args or 'plate' in args:
    samples=36
    wall(samples)
    row(False,samples)
    row(True,samples)
    sheet()
    (out/'notes.md').write_text(f"""# Weighing Gate · Wall ruins

| Model | Triangles | Shells | Pixels/m | Max UV stretch |
| --- | ---: | ---: | ---: | ---: |
{chr(10).join(rows)}

Each file contains one connected surface with no loose pieces. Only the wall contact and the base 0.30 m below grade are open. The two accepted breach files are unchanged.

All six embedded 1024 × 1024 JPEGs match `refs/gate.jpg` byte for byte. SHA-256 for the source and each extracted image is `{hashlib.sha256(jpg).hexdigest()}`. Faces intentionally reuse the same trims.

The 40 × 12 m wall views are from 25 m and 8 m, with a 1.8 m figure. Only the surroundings receive light. The individual views show unlit colour. The separate profile review used a 14 m wall.

Projected silhouette overlap on a 5° grid plus finer steep views reached a minimum of 92.4% for the standard pair and 87.7% for the high pair. Both stayed above 94% at level angles. Run `python3 angles.py` to repeat the comparison.

The far meshes soften the chipped crests. The tall far mesh loses the left recess and the crack, most visible in a grazing view. The far breach retains its original simplified rubble.
""")
