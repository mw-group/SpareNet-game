"""Run from the project root with node blender.mjs make.py
Rebuilds all four assets and the unlit Blender turnaround in a single session.
Then run python3 sheet.py to validate the exports, pose the supplied hero and
draw the sheet and notes. Source artwork for the ink is in concept.png.
"""
import bpy, sys, math, os, struct, json
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parent
os.chdir(root);sys.path.insert(0,str(root))
import forms, ink, checks
from math import pi

def save_glb(ob,m,jpg):
    # Export the evaluated Blender mesh's per-corner data with the exact JPEG.
    # Explicit unlit glTF material, independent of the Workbench shader graph.
    mesh=ob.data
    mesh.calc_loop_triangles()
    uv=mesh.uv_layers.active
    index={};rows=[];keys=[]
    for tri in mesh.loop_triangles:
        for loop in tri.loops:
            v=mesh.vertices[mesh.loops[loop].vertex_index]
            x,y,z=v.co
            u,w=uv.data[loop].uv
            a,b,c=mesh.corner_normals[loop].vector
            key=(x,z,-y,a,c,-b,u,1-w)
            if key not in index:
                index[key]=len(rows);rows.append(key)
            keys.append(index[key])
    vertex=np.asarray(rows,dtype='<f4')
    fs=np.asarray(keys,dtype='<u2')
    assert len(fs)==3*len(m.f)
    binary=bytearray();views=[];acc=[]
    def add(data,target=0):
        while len(binary)%4:binary.append(0)
        v={'buffer':0,'byteOffset':len(binary),'byteLength':len(data)}
        if target:v['target']=target
        views.append(v);binary.extend(data)
        return len(views)-1
    for data,t in [(vertex[:,:3],'VEC3'),(vertex[:,3:6],'VEC3'),(vertex[:,6:],'VEC2'),(fs,'SCALAR')]:
        scalar=t=='SCALAR'
        a={'bufferView':add(data.tobytes(),34963 if scalar else 34962),
           'componentType':5123 if scalar else 5126,'count':len(data),'type':t}
        if not acc:a.update(min=data.min(0).tolist(),max=data.max(0).tolist())
        acc.append(a)
    im=add(jpg)
    g={'asset':{'version':'2.0','generator':'Blender '+bpy.app.version_string+' / Washi'},
       'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'name':m.name,'mesh':0}],
       'meshes':[{'name':m.name,'primitives':[{'attributes':{'POSITION':0,'NORMAL':1,'TEXCOORD_0':2},'indices':3,'material':0}]}],
       'accessors':acc,'bufferViews':views,'buffers':[{'byteLength':len(binary)}],
       'extensionsUsed':['KHR_materials_unlit'],
       'materials':[{'name':'Washi_'+m.key,'extensions':{'KHR_materials_unlit':{}},
          'pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0,'roughnessFactor':1}}],
       'textures':[{'source':0}],'images':[{'bufferView':im,'mimeType':'image/jpeg','name':m.key}]}
    j=json.dumps(g,separators=(',',':')).encode()
    j+=b' '*(-len(j)%4);binary.extend(b'\0'*(-len(binary)%4))
    (root/'out'/('sw-'+m.key+'.glb')).write_bytes(
        struct.pack('<4sIII4s',b'glTF',2,len(j)+len(binary)+28,len(j),b'JSON')+j+
        struct.pack('<I4s',len(binary),b'BIN\0')+binary)

def paint(m):
    rgb=ink.bake(m,3)/255
    pixels=bpy.data.images.new(m.key+' wash',512,512,float_buffer=True,alpha=False)
    rgba=np.ones((512,512,4),'f')
    rgba[:,:,:3]=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
    pixels.pixels.foreach_set(rgba.ravel())
    pixels.update()
    path=str(root/'tmp'/(m.key+'.jpg'))
    settings=scene.render.image_settings
    settings.file_format='JPEG';settings.color_mode='RGB';settings.quality=98
    pixels.save_render(path,scene=scene)
    image=bpy.data.images.load(path,check_existing=False)
    mat=bpy.data.materials.new('Washi_'+m.key)
    mat.use_nodes=True
    n=mat.node_tree.nodes;n.clear()
    t=n.new('ShaderNodeTexImage');t.image=image;t.location=(-350,0)
    sh=n.new('ShaderNodeEmission');out=n.new('ShaderNodeOutputMaterial');out.location=(240,0)
    mat.node_tree.links.new(t.outputs[0],sh.inputs[0]);mat.node_tree.links.new(sh.outputs[0],out.inputs[0])
    n.active=t
    return mat,Path(path).read_bytes()

def model(m):
    assert not checks.inspect(m.v,m.f,m.uv)
    mesh=bpy.data.meshes.new(m.name)
    mesh.from_pydata([(-z/1000,-x/1000,y/1000) for x,y,z in m.v],[],m.f.tolist())
    mesh.update()
    assert not mesh.validate()
    uv=mesh.uv_layers.new(name='Paint')
    uv.data.foreach_set('uv',np.ascontiguousarray(m.uv/512,dtype='f').ravel())
    for p in mesh.polygons:p.use_smooth=True
    mesh.set_sharp_from_angle(angle=math.radians(59))
    ob=bpy.data.objects.new(m.name,mesh);scene.collection.objects.link(ob)
    mat,jpg=paint(m)
    mesh.materials.append(mat)
    bpy.context.view_layer.update()
    save_glb(ob,m,jpg)
    return ob

def contact(models):
    # Orthographic turnaround. One scene, one render, five views apiece plus
    # the common-scale row of small silhouettes on the far right.
    cam=bpy.data.cameras.new('Proof camera')
    camera=bpy.data.objects.new('Proof camera',cam)
    scene.collection.objects.link(camera);scene.camera=camera
    cam.type='ORTHO';cam.ortho_scale=5.6
    camera.location=(0,-8,0);camera.rotation_euler.x=pi/2
    def instance(src,x,z,a,s):
        ob=src.copy();scene.collection.objects.link(ob)
        ob.hide_render=False;ob.location=(x,0,z);ob.scale=(s,)*3
        ob.rotation_euler.z=math.radians(a+90)
    for i,src in enumerate(models):
        src.hide_render=True
        h=[1.86,1.76,.79,.57][i];lo=[-.36,-.34,-.16,-.07][i]
        s=1.82/h
        cx=[-2.61,-1.05,-2.34,1.05][i]
        pitch=[.322,.29,.715,.357][i]
        for j,a in enumerate([0,45,90,135,180]):
            instance(src,cx+pitch*j,(.99 if i<2 else -.99)-(lo+h*.5)*s,a,s)
        instance(src,.87+.32*i,.73-lo*.31,0,.31)
    scene.world=bpy.data.worlds.new('Slate')
    scene.world.color=(.26,.245,.227)
    scene.render.resolution_x=2520;scene.render.resolution_y=1836;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG'
    scene.render.filepath=str(root/'tmp/turn.png')
    try:
        scene.render.engine='BLENDER_WORKBENCH'
        sh=scene.display.shading
        sh.light='FLAT';sh.color_type='TEXTURE';sh.background_type='WORLD'
        sh.show_cavity=False;sh.show_shadows=False;sh.show_object_outline=False;sh.show_specular_highlight=False
        scene.display.render_aa='16'
        bpy.ops.render.render(write_still=True)
    except Exception as exc:
        print('Workbench:',exc)
        scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=3
        scene.cycles.use_denoising=False
        bpy.ops.render.render(write_still=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.view_settings.view_transform='Standard';scene.view_settings.look='None';scene.render.dither_intensity=0
(root/'tmp').mkdir(exist_ok=True);(root/'out').mkdir(exist_ok=True)
src=bpy.data.images.load(str(root/'concept.png'))
data=np.empty(1536*1024*4,'f');src.pixels.foreach_get(data)
ref=data.reshape(1024,1536,4)[::-1,:,:3]@np.array([.299,.587,.114],'f')
if ref.mean()<.47:ref=np.where(ref<.00313,ref*12.92,ref**(1/2.4)*1.055-.055)
print('Paper',ref[0,0]*255)
ink.init(ref*255)
objects=[model(m) for m in forms.build()]
contact(objects)
