"""From the three original paint studies to the two finished, unlit assets.
Run node blender.mjs make.py here. Then python3 proof.py sheet angles hands
and python3 verify.py, which inspect the actual glTF buffers independently.
"""
from pathlib import Path
import sys,os,json,struct
import bpy,bmesh
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
from math import sin,cos,radians
import numpy as np

base=Path(__file__).resolve().parent
sys.path.insert(0,str(base))
os.chdir(base)
from forms import patterns
from pigment import Paint,raster
from rig import GLB
for folder in ('out','tmp'):Path(folder).mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.view_settings.view_transform='Standard'
scene.view_settings.look='None'
scene.display_settings.display_device='sRGB'
scene.render.image_settings.color_mode='RGB'
scene.render.image_settings.quality=98
scene.render.image_settings.file_format='JPEG'
scene.render.resolution_percentage=100

def study(name):
    src=bpy.data.images.load(str(base/(name+'.png')))
    src.colorspace_settings.name='Non-Color'
    w,h=src.size
    data=np.empty(w*h*4,np.float32)
    src.pixels.foreach_get(data)
    g=data.reshape(h,w,4)[::-1,:,:3]@np.array([.299,.587,.114])*255
    bpy.data.images.remove(src)
    return g

def jpeg(img,name):
    src=bpy.data.images.new(name,512,512,alpha=False,float_buffer=True)
    c=img[::-1].astype(np.float32)/255
    lin=np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
    rgba=np.ones((512,512,4),np.float32)
    rgba[:,:,:3]=lin
    src.pixels.foreach_set(rgba.ravel())
    src.update()
    path=str(base/'tmp'/('baked-'+name+'.jpg'))
    src.save_render(path,scene=scene)
    bpy.data.images.remove(src)
    return path

def material(name,path):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    mat.use_backface_culling=True
    tree=mat.node_tree
    bs=tree.nodes.get('Principled BSDF')
    tex=tree.nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(path,check_existing=True)
    tex.location=(-400,320)
    bs.inputs['Metallic'].default_value=0
    bs.inputs['Roughness'].default_value=1
    tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
    tree.nodes.active=tex
    return mat

def mesh(name,points,tri,uv,mat):
    data=bpy.data.meshes.new(name)
    data.from_pydata(points,[],tri)
    data.materials.append(mat)
    layer=data.uv_layers.new(name='UVMap')
    layer.data.foreach_set('uv',np.ascontiguousarray(uv,dtype=np.float32).ravel())
    data.update()
    assert not data.validate(verbose=True)
    obj=bpy.data.objects.new(name,data)
    scene.collection.objects.link(obj)
    return obj

def build(pattern,mat):
    v=np.array(pattern.xyz,float)*.001
    pts=np.stack((v[:,0],-v[:,2],v[:,1]),1)
    faces=[f[0] for f in pattern.tri]
    uv=np.vstack([f[1] for f in pattern.tri])/512
    uv[:,1]=1-uv[:,1]
    obj=mesh(pattern.name,pts.tolist(),faces,uv,mat)
    bm=bmesh.new()
    bm.from_mesh(obj.data)
    edges=[e for e in bm.edges if not e.is_manifold]
    assert len(edges)==(9 if pattern.name=='print' else 0)
    assert min(e.calc_length() for e in bm.edges)>.012
    assert all(f.calc_area()>1.e-6 for f in bm.faces)
    if pattern.name!='print':
        assert bm.calc_volume(signed=True)>0
    # Share normals across continuous planes and the curved runs of the loops.
    # Sharp creases end the interpolation even in a lit DCC viewport.
    for face in bm.faces:face.smooth=True
    for edge in bm.edges:edge.smooth=edge.calc_face_angle(3.14)<radians(48)
    bm.to_mesh(obj.data)
    obj.data.update()
    tree=BVHTree.FromBMesh(bm)
    conflicts=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(faces[i])&set(faces[j])]
    print('3D',pattern.name,len(faces),'triangles',len(edges),'boundary edges, intersections',conflicts)
    assert not conflicts
    bm.free()
    return obj

def unlit(path):
    # Preserve the single Base Color texture and declare it unlit, like sw-lid.
    d=path.read_bytes()
    n=struct.unpack_from('<I',d,12)[0]
    g=json.loads(d[20:20+n])
    assert len(g['images'])==len(g['materials'])==1
    assert g['images'][0]['mimeType']=='image/jpeg'
    assert all('matrix' not in node and 'rotation' not in node for node in g['nodes'])
    for m in g['materials']:
        m['extensions']={'KHR_materials_unlit':{}}
        m.pop('doubleSided',None)
    g['extensionsUsed']=['KHR_materials_unlit']
    payload=json.dumps(g,separators=(',',':')).encode()
    payload+=b' '*(-len(payload)%4)
    tail=d[20+n:]
    path.write_bytes(struct.pack('<4sIII4s',b'glTF',2,20+len(payload)+len(tail),len(payload),b'JSON')+payload+tail)

def export(objects,name):
    bpy.ops.object.select_all(action='DESELECT')
    for obj in objects:obj.select_set(True)
    bpy.context.view_layer.objects.active=objects[0]
    path=base/'out'/('sw-'+name+'.glb')
    result=bpy.ops.export_scene.gltf(filepath=str(path),export_format='GLB',use_selection=True,
        export_yup=True,export_image_format='AUTO',export_materials='EXPORT',
        export_normals=True,export_texcoords=True,export_tangents=False,export_animations=False,
        export_skins=False,export_morph=False,export_cameras=False,export_lights=False,
        export_draco_mesh_compression_enable=False)
    assert 'FINISHED' in result
    unlit(path)

paint=Paint(*(study(n) for n in ('wash','concept','strips')))
sets=[]
for group in patterns():
    name=group[0].name
    png=raster(group,paint)
    mat=material(('Foundry' if name=='mold' else 'Causeway'),jpeg(png,name))
    objects=[build(m,mat) for m in group]
    export(objects,name)
    sets.append(objects)

# Native review pass. Only the two clean source groups above ever reach export.
# All angles and the posed, skinned figures share one Workbench frame.
def instance(obj,transform):
    new=obj.copy()
    scene.collection.objects.link(new)
    new.matrix_world=transform
    new.hide_render=False
    return new
def place(cx,cy,scale,azimuth=0,elevation=0,origin=(0,0,0)):
    turn=Matrix.Rotation(-radians(elevation),4,'X')@Matrix.Rotation(-radians(azimuth),4,'Z')
    return Matrix.Translation((cx,0,cy))@Matrix.Scale(scale,4)@turn@Matrix.Translation(-Vector(origin))

for j,objects in enumerate(sets):
    for ob in objects:ob.hide_render=True
    for i,angle in enumerate([0,45,90,135,180,-135,-90,-45]):
        m=place(i-3.5,1.39-j,1.48 if j==0 else 1.13,angle,10 if i%2 else 0,(0,-.066,0))
        for obj in objects[:2 if i==7 else 1]:instance(obj,m)

g=GLB('refs/sw-hero.glb')
tex=base/'tmp'/'hero-bake.jpg'
tex.write_bytes(g.texture())
hmat=material('Washi reference',str(tex))
hmat.use_backface_culling=False
axes=np.array([[1,0,0],[0,0,-1],[0,1,0]],float)
for i,(clip,t,yaw) in enumerate([('guard',.63,-15),('guard',.6,82),('ready',.15,51),('guard',.59,143)]):
    M=g.pose(clip,t).M
    foot=M['foreL'][:3,:3]
    arm=np.stack([-foot[:,1],foot[:,0],foot[:,2]],1)
    mount=Matrix((axes@arm@axes.T).tolist()).to_4x4()
    mount.translation=Vector(axes@M['gripL'][:3,3])
    heroes=[]
    for name,v,uv,tidx in g.parts():
        loops=uv[tidx].reshape(-1,2)
        loops[:,1]=1-loops[:,1]
        ob=mesh(name,(v@axes.T).tolist(),tidx.tolist(),loops,hmat)
        ob.hide_render=True
        heroes.append(ob)
    for k,objs in enumerate(sets):
        offset=place(i-3.5+4*k,-.94,.64,yaw,4,(0,0,.92))
        for ob in heroes:instance(ob,offset)
        instance(objs[0],offset@mount)
cam=bpy.data.cameras.new('Study')
cam.type='ORTHO'
cam.ortho_scale=8.1
scene.camera=bpy.data.objects.new('Study',cam)
scene.collection.objects.link(scene.camera)
scene.camera.location=(0,-15,0)
scene.camera.rotation_euler[0]=radians(90)
scene.render.resolution_x=2880
scene.render.resolution_y=1440
scene.render.image_settings.file_format='PNG'
scene.render.filepath=str(base/'tmp'/'workbench.png')
scene.render.film_transparent=False
scene.world=bpy.data.worlds.new('Neutral')
scene.world.color=(.215,.205,.197)
try:
    scene.render.engine='BLENDER_WORKBENCH'
    sh=scene.display.shading
    sh.light='FLAT'
    sh.color_type='TEXTURE'
    sh.show_shadows=sh.show_cavity=sh.show_object_outline=sh.show_specular_highlight=False
    sh.background_type='WORLD'
    bpy.ops.render.render(write_still=True)
except Exception as err:
    print('Workbench unavailable',err)
    scene.render.engine='CYCLES'
    scene.cycles.device='CPU'
    scene.cycles.samples=3
    scene.cycles.use_denoising=False
    for mat in bpy.data.materials:
        if not mat.use_nodes:continue
        tree=mat.node_tree
        image=next((n for n in tree.nodes if n.type=='TEX_IMAGE'),None)
        if not image:continue
        em=tree.nodes.new('ShaderNodeEmission')
        tree.links.new(image.outputs['Color'],em.inputs[0])
        tree.links.new(em.outputs[0],tree.nodes.get('Material Output').inputs[0])
    bpy.ops.render.render(write_still=True)
print('Export and studio review finished.')
