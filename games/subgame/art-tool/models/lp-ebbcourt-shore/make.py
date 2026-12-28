import bpy, os, sys, math, json
import numpy as np
from mathutils import Vector,Matrix
from math import *
here=os.path.dirname(os.path.abspath(__file__))
os.chdir(here)
sys.path.insert(0,here)
for d in ('tmp','out'):os.makedirs(d,exist_ok=True)
args=[v for v in sys.argv[sys.argv.index('--')+1:] if v!='--'] if '--' in sys.argv else []
print("ARGS",args)
names='hut palm palm2 canoe canoe2 pier wreck arch'.split()
def clear():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def stage(w,h):
    sc=bpy.context.scene
    sc.render.engine='CYCLES'
    sc.cycles.samples=3
    sc.cycles.use_denoising=False
    sc.cycles.max_bounces=0
    sc.view_settings.view_transform='Standard'
    sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.resolution_percentage=100
    sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG'
    bpy.ops.object.camera_add(location=(0,0,50))
    cam=bpy.context.object;cam.data.type='ORTHO';cam.data.ortho_scale=max(w,h)/100;sc.camera=cam
def snap(path):
    bpy.context.scene.render.filepath=os.path.join(here,path)
    bpy.ops.render.render(write_still=True)
def show(folder,plans,out,w,h):
    clear();stage(w,h)
    shadows={}
    for name,shots in plans.items():
        bpy.ops.import_scene.gltf(filepath=os.path.join(here,folder,name+'.glb'))
        ob=bpy.context.selected_objects[0]
        mat=ob.data.materials[0];tree=mat.node_tree
        em=tree.nodes.new('ShaderNodeEmission')
        if ob.data.color_attributes:
            src=tree.nodes.new('ShaderNodeVertexColor');src.layer_name=ob.data.color_attributes[0].name
        else:src=next(n for n in tree.nodes if n.type=='TEX_IMAGE')
        tree.links.new(src.outputs[0],em.inputs[0])
        tree.links.new(em.outputs[0],next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL').inputs[0])
        verts=np.array([v.co[:] for v in ob.data.vertices])
        print(name, verts.min(0),verts.max(0))
        shadows[name]=[]
        for shot in shots:
            x,y,width,height,az,el=shot if len(shot)==6 else (*shot[:2],0,0,*shot[3:])
            oo=ob.copy();bpy.context.collection.objects.link(oo)
            rot=Matrix.Rotation(radians(el-90),3,'X')@Matrix.Rotation(radians(-az),3,'Z')
            v=verts@np.array(rot).T
            mn=v.min(0);mx=v.max(0)
            s=min(width/(mx[0]-mn[0]),height/(mx[1]-mn[1]))/100
            if len(shot)==5:s=shot[2]/100
            if 'exhibit' in out:
                flat=verts.copy()
                dz=flat[:,2]-flat[:,2].min()
                flat[:,2]-=dz;flat[:,0]+=.066*dz;flat[:,1]+=.044*dz
                projected=(flat@np.array(rot).T-(mx+mn)/2)[:,:2]*[s*100,-s*100]+[x,y]
                # Keep the blurred backdrop shadow inside its own view.
                if name.startswith('canoe'):
                    projected[:,1]=y+(projected[:,1]-y)*.63
                if name.startswith('palm'):
                    projected[:,1]=y+(projected[:,1]-y)*.945
                shadows[name].append((projected[[p.vertices[:] for p in ob.data.polygons]]/2).round(1).tolist())
            oo.rotation_mode="XYZ";oo.rotation_euler=rot.to_euler();oo.scale=(s,)*3
            oo.location=Vector(((x-w/2)/100,(h/2-y)/100,0))-float(s)*Vector((mx+mn)*.5)
        bpy.data.objects.remove(ob,do_unlink=True)
    if 'exhibit' in out:json.dump(shadows,open('tmp/projection.json','w'))
    snap(out)
if 'ref' in args:
    show('refs',{name:[(j*460+230,i*222+111,438,204,a,e) for j,(a,e) in enumerate([(0,6),(39,23),(172,26),(88,28)])] for i,name in enumerate(names)},'tmp/ref.png',1840,1776)
import shapes as art, bmesh
from survey import read,components
import subprocess
limit=dict(zip(names,(1600,1890,1890,880,880,1510,1940,1090)))
def target(name):return read('refs/'+name+'.glb')[1]
def build(name):
    clear()
    art.begin()
    if name.startswith('palm'):art.palm(name.endswith('2'))
    elif name.startswith('canoe'):art.canoe(name.endswith('2'))
    else:getattr(art,name)()
    source=target(name);v=np.asarray(art.P)
    print(name,"native",v.min(0).round(3),v.max(0).round(3))
    v=(v-v.min(0))/np.ptp(v,0)*np.ptp(source,0)+source.min(0)
    me=bpy.data.meshes.new('hard')
    me.from_pydata(v.tolist(),[],art.F)
    uv=me.uv_layers.new(name='UVMap')
    uv.data.foreach_set("uv",np.asarray(art.UV,dtype='f').ravel())
    assert not me.validate()
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS')
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
    from prune import prune
    prune(bm)
    print(name,len(bm.faces),'of',limit[name], 'min area',min(f.calc_area() for f in bm.faces),'min edge', min(e.calc_length() for e in bm.edges))
    bm.to_mesh(me);bm.free()
    ob=bpy.data.objects.new('hard',me)
    bpy.context.collection.objects.link(ob)
    mat=bpy.data.materials.new('solid')
    tree=mat.node_tree
    src=tree.nodes.new('ShaderNodeTexImage')
    src.image=bpy.data.images.load(os.path.abspath('tmp/shore.jpg'))
    src.location=(-440,220)
    tree.links.new(src.outputs[0],tree.nodes.get('Principled BSDF').inputs['Base Color'])
    ob.data.materials.append(mat)
    bpy.ops.export_scene.gltf(filepath=os.path.abspath('out/'+name+'.glb'),export_format='GLB',export_yup=True,export_image_format='AUTO',export_texcoords=True,export_normals=True,export_vertex_color='NONE',export_animations=False)
def inspect(ls):
    W,H=512,332
    show('out',{name:[(j*W+W/2,i*H+H/2,W-24,H-22,a,e) for j,(a,e) in enumerate([(0,5),(43,22),(169,18),(86,36)])] for i,name in enumerate(ls)},'tmp/check.png',W*4,H*len(ls))
if 'ref' not in args:
    ls=[a for a in args if a in names] or names
    if 'paint' in args or not args:subprocess.run(['python3','paint.py'],check=True)
    if 'render' not in args:
        for name in ls:build(name)
    if args and not any(v in args for v in ['sheet','far','reverse','large']):inspect(ls)
if 'large' in args:
    show('out',{n:[(540+i*1080,425+j*850,1010,804,az,el) for i,(az,el) in enumerate([(157,9),(-65,10)])] for j,n in enumerate(ls)},'tmp/big.png',2160,len(ls)*850)
if 'geo' in args:
    import geo_check
    for name in ls:geo_check.check(name)

if 'sheet' in args or not args:
    import gallery
    p={n:[(2*x,2*y,2*w,2*h,a,e) for x,y,w,h,a,e in q] for n,q in gallery.pictures().items()}
    show('out',p,'tmp/exhibit.png',2*gallery.width,2*gallery.height)
    subprocess.run(['python3','gallery.py'],check=True)
if 'far' in args or not args:
    import gallery
    show('out',gallery.far(),'tmp/far.png',1440,1300)
if 'ends' in args:
    import ends
    for name in ls:ends.check(name)
if not args or 'verify' in args:
    import geo_check,verify
    for name in names:geo_check.check(name)
    verify.audit(limit)
if 'reverse' in args:
    show('out',{name:[(237+j*474,147+i*294,452,275,a,e) for j,(a,e) in enumerate([(-90,3),(90,4),(-156,-14),(5,43)])] for i,name in enumerate(ls)},'tmp/ends.png',1896,294*len(ls))
