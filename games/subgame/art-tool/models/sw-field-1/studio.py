"""Read the finished files through Blender's glTF importer. Render with Cycles emission."""
import bpy,os,sys,subprocess,math,numpy as np
from math import radians,cos,sin
from mathutils import Matrix,Vector
from pathlib import Path
sc=bpy.context.scene
db={}
def setup():
    sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=3;sc.cycles.max_bounces=0
    sc.cycles.use_denoising=False;sc.render.film_transparent=True
    sc.render.resolution_percentage=100
    sc.view_settings.view_transform='Standard'
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
    cam=bpy.data.objects.new('eye',bpy.data.cameras.new('eye'))
    sc.collection.objects.link(cam);sc.camera=cam
    cam.data.type='ORTHO';cam.rotation_euler[0]=math.pi/2;cam.location=(0,-35,0)
    for file in sorted(Path('out').glob('*.glb')):
        bpy.ops.object.select_all(action='DESELECT')
        bpy.ops.import_scene.gltf(filepath=str(file.resolve()),merge_vertices=False,import_pack_images=True)
        obj=bpy.context.selected_objects[0]
        img=next(n.image for n in obj.active_material.node_tree.nodes if n.type=='TEX_IMAGE')
        assert tuple(img.size)==(1024,1024)
        mat=obj.active_material
        nodes=mat.node_tree.nodes;nodes.clear();link=mat.node_tree.links.new
        tex=nodes.new('ShaderNodeTexImage');tex.image=img
        em=nodes.new('ShaderNodeEmission');out=nodes.new('ShaderNodeOutputMaterial')
        link(tex.outputs[0],em.inputs[0]);link(em.outputs[0],out.inputs[0])
        # Preserve the one-sided material when seen along the joining edges.
        tr=nodes.new('ShaderNodeBsdfTransparent')
        mix=nodes.new('ShaderNodeMixShader')
        geo=nodes.new('ShaderNodeNewGeometry')
        link(geo.outputs['Backfacing'],mix.inputs[0]);link(em.outputs[0],mix.inputs[1]);link(tr.outputs[0],mix.inputs[2])
        link(mix.outputs[0],out.inputs[0])
        db[file.stem[3:]]=obj.data
        bpy.data.objects.remove(obj,do_unlink=True)
def place(n,mat):
    ob=bpy.data.objects.new(n,db[n]);sc.collection.objects.link(ob)
    ob.matrix_world=mat
    return ob
def clear():
    for o in list(sc.objects):
        if o.type!='CAMERA':bpy.data.objects.remove(o,do_unlink=True)
def render(w,h,name,samples=3):
    sc.cycles.samples=samples
    sc.render.resolution_x=w;sc.render.resolution_y=h
    sc.render.filepath=str(Path('tmp/'+name+'.png').resolve())
    bpy.ops.render.render(write_still=True)
def contact(w,h,views,name,samples=3):
    clear();sc.camera.data.ortho_scale=max(w,h)/200
    def rot(a,ax):return Matrix.Rotation(radians(a),4,ax)
    for n,u,v,mw,mh,yaw,pitch in views:
        M=rot(pitch,'X') @ rot(yaw,'Z')
        p=np.array([M@a.co for a in db[n].vertices])
        l,b=p.min(0)[[0,2]];r,t=p.max(0)[[0,2]]
        k=min(mw/(r-l),mh/(t-b))
        offset=Vector(((u-w/2-(l+r)*k/2)/200,0,(h/2-v-b*k)/200))
        place(n,Matrix.Translation(offset) @ Matrix.Scale(k/200,4) @ M)
    render(w,h,name,samples)
def run(mode):
    setup()
    if mode in ['proof','check']:
        distance_test();names=[n for n in db if not n.endswith('-far')]
        for i in range(0,len(names),4):
            views=[]
            for j,n in enumerate(names[i:i+4]):
                for c,(yaw,pit) in enumerate([(0,0),(-31,17),(-90,0),(148,19),(-31,17),(38,-19)]):
                    if n.startswith('heap') and c==3:yaw=57;pit=36
                    views.append((n+('-far' if c==4 else ''),140+c*280,305+j*312,265,288,yaw,pit))
            contact(1680,312*min(4,len(names)-i),views,'proof'+str(i//4),3)
    else:
        import book
        book.build()

def distance_test():
    # 60 degree horizontal field of view at 1600 px, 45 metres from the line.
    clear();sc.camera.data.ortho_scale=2*45*math.tan(radians(30))
    f=1600/sc.camera.data.ortho_scale
    for i,(n,x) in enumerate([('heap',115),('heap-top',320),('chairs',525),('chair',709),('leaf',840),('wardrobe',966),('clock',1091),('bed',1300)]):
        for j,a in enumerate([0,-48,90]):
            for l in [0,1]:
                T=Matrix.Translation(((x-800)/f,0,(350-242*j-116*l)/f))
                place(n+('-far' if l else ''),T@Matrix.Rotation(radians(5),4,'X')@Matrix.Rotation(radians(a),4,'Z'))
    render(1600,940,'distance',8)
