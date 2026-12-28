"""Rebuild the player, compare the files, check poses and render the sheet.
Run with node blender.mjs make.py. Optional stages after -- are ref, clay full,
preview, check, audit sub, or final. The turnaround in concept.png is the
source painting. The three orthographic views are registered in paint.py.
"""
import bpy, os, sys, math, struct, json
from math import *
from mathutils import Vector, Matrix
import numpy as np
P=os.path.dirname(os.path.abspath(__file__))
os.chdir(P)
os.makedirs('tmp',exist_ok=True);os.makedirs('out',exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
if not args:args=['final']
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.fps=24
bpy.ops.import_scene.gltf(filepath=P+'/refs/fish3.glb',bone_heuristic='BLENDER')
body=bpy.data.objects['body']
rig=next(o for o in s.objects if o.type=='ARMATURE')
rig.data.pose_position='REST'
bpy.context.view_layer.update()
def camera(w,h,scale,center):
    c=bpy.data.cameras.new('View')
    co=bpy.data.objects.new('View',c)
    s.collection.objects.link(co)
    co.location=(0,-10,center)
    co.rotation_euler=(pi/2,0,0)
    c.type='ORTHO';c.ortho_scale=scale
    s.camera=co
    s.render.engine='BLENDER_WORKBENCH'
    sh=s.display.shading
    sh.light='FLAT'
    sh.color_type='VERTEX'
    s.render.resolution_x=w;s.render.resolution_y=h;s.render.resolution_percentage=100
    s.view_settings.view_transform='Standard'
    s.render.image_settings.file_format='PNG'
    s.render.film_transparent=True
def render(path):
    s.render.filepath=P+'/'+path+'.png';bpy.ops.render.render(write_still=True)
if 'ref' in args:
    camera(1800,640,4.74,.78)
    for i,ang in enumerate((0,-90,180,90,-37)):
        o=bpy.data.objects.new(str(i),body.data)
        s.collection.objects.link(o)
        o.rotation_euler.z=radians(ang);o.location.x=(i-2)*.94
    body.hide_render=True
    render('original')
    sys.exit()
src=bpy.data.images.load(P+'/concept.png')
def array(im):
    a=np.empty(im.size[1]*im.size[0]*4,np.float32)
    im.pixels.foreach_get(a)
    return a.reshape(im.size[1],im.size[0],4)[::-1].copy()
def put(im,a):
    im.pixels.foreach_set(np.ascontiguousarray(a[::-1]).ravel());im.update()
def save(a,file):
    im=bpy.data.images.new(file,width=a.shape[1],height=a.shape[0],alpha=False)
    b=np.ones((*a.shape[:2],4),np.float32);b[:,:,:3]=a[:,:,:3]
    put(im,b)
    im.filepath_raw=P+'/'+file;im.file_format='PNG';im.save()
sys.path.insert(0,P)
import sculpt as sc
def build():
    import bmesh
    from collections import Counter
    used=sorted(set(i for f in sc.F for i in f))
    vs=[sc.V[i] for i in used]
    vi={v:i for i,v in enumerate(used)}
    mesh=bpy.data.meshes.new('Player')
    mesh.from_pydata([(x*.001833,y*.001833,1.527906537-(v-18)*(1.531973083/836)) for x,y,v in vs],[],[[vi[i] for i in f] for f in sc.F])
    mesh.update()
    uv=mesh.uv_layers.new(name='Color')
    for f,coords,name in zip(mesh.polygons,sc.UV,sc.REG):
        x,y,w,h=sc.BOX[name]
        for i,(u,v) in zip(f.loop_indices,coords):uv.data[i].uv=((x+w*u)/1024,1-(y+h*v)/1024)
        f.use_smooth=True
    bm=bmesh.new();bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    print('edges',Counter(len(e.link_faces) for e in bm.edges),'volume',bm.calc_volume(signed=True),'minlength',min(e.calc_length() for e in bm.edges))
    print('sharp',Counter(sc.REG[e.link_faces[0].index] for e in bm.edges if e.is_manifold and e.calc_face_angle()>2.1))
    from mathutils.bvhtree import BVHTree
    tree=BVHTree.FromBMesh(bm)
    problems=[(a,b) for a,b in tree.overlap(tree) if a<b and not set(sc.F[a]).intersection(sc.F[b])]
    print("intersections",len(problems),Counter((sc.REG[a],sc.REG[b]) for a,b in problems))
    if "debug" in args:
        for a,b in problems[:20]: print(a,b,*[np.round(sc.mid(sc.F[t]),1) for t in (a,b)])
        for e in bm.edges:
            if e.calc_length()<.008 or e.is_manifold and e.calc_face_angle()>2.45:print("edge",np.round(e.calc_length(),4),[(np.round(v.co.x*545),round(v.co.y*545),round(854-v.co.z*545)) for v in e.verts])
    bm.to_mesh(mesh);bm.free()
    body.data=mesh
    assert not problems
    for b in rig.data.bones:body.vertex_groups.new(name=b.name)
    for i,k in enumerate(used):
        for b,v in sc.W[k].items():
            if v>0:body.vertex_groups[b].add([i],v,'REPLACE')
    bpy.context.view_layer.update()
    return used
used=build()
if 'clay' in args:
    camera(1800,565,2.45,1.276)
    if 'full' in args:camera(2000,730,4.82,.76)
    sh=s.display.shading;sh.light='STUDIO';sh.color_type='SINGLE';sh.show_cavity=True;sh.cavity_type='BOTH';sh.show_specular_highlight=False
    for i,ang in enumerate((0,-90,180,90,-37)):
        o=bpy.data.objects.new(str(i),body.data)
        s.collection.objects.link(o)
        o.rotation_euler.z=radians(ang);o.location.x=(i-2)*s.camera.data.ortho_scale*.2
    body.hide_render=True
    render('tmp/clay');sys.exit()
import paint
def make_texture(ss):
    from mathutils.bvhtree import BVHTree
    m=body.data
    tree=BVHTree.FromPolygons([v.co for v in m.vertices],[tuple(f.vertices) for f in m.polygons],all_triangles=True)
    norm={};occ={}
    dirs=[]
    for j in range(120):
        h=(j+.5)/60-1;a=j*2.39996323
        dirs.append(Vector((sqrt(1-h*h)*sin(a),sqrt(1-h*h)*cos(a),h)))
    for j,i in enumerate(used):
        vert=m.vertices[j];n=vert.normal;pos=vert.co+n*.0025
        norm[i]=tuple(n)
        o=0
        for d in dirs:
            ct=d.dot(n)
            if ct<0:continue
            length=tree.ray_cast(pos,d,.18)[3]
            if length is not None:o+=ct*(1-length/.18)
        occ[i]=o/30
    result=paint.bake(array(src),norm,occ,ss)
    save(result,'tmp/paint.png')
    img=bpy.data.images.load(P+'/tmp/paint.png')
    s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=98
    img.save_render(filepath=P+'/tmp/paint.jpg',scene=s)
if 'fast' not in args:make_texture(2 if 'final' in args else 1)
img=bpy.data.images.load(P+'/tmp/paint.jpg')
mat=bpy.data.materials['wax']

tex=mat.node_tree.nodes.new('ShaderNodeTexImage')
tex.image=img
mat.node_tree.links.new(tex.outputs[0],mat.node_tree.nodes.get('Principled BSDF').inputs[0])
mat.node_tree.nodes.active=tex
body.data.materials.append(mat)
def turn(head=False):
    camera(2200,820,4.98,.765)
    if head:camera(2100,722,1.68,1.282)
    s.display.shading.color_type='TEXTURE'
    angles=(0,-52,106) if head else (0,-90,180,90,-37)
    for i,ang in enumerate(angles):
        o=bpy.data.objects.new(str(i),body.data)
        s.collection.objects.link(o)
        o.rotation_euler.z=radians(ang);o.location.x=(i-len(angles)*.5+.5)*s.camera.data.ortho_scale/len(angles)
    body.hide_render=True
    render('tmp/heads' if head else 'tmp/turn')
    for o in list(s.objects):
        if o.name.isnumeric():bpy.data.objects.remove(o,do_unlink=True)
    body.hide_render=False
if 'final' not in args or 'preview' in args:
    turn();turn(True)
def pose(name,frame):
    rig.data.pose_position='POSE' if name else 'REST'
    if name:
        rig.animation_data_create()
        ad=rig.animation_data;ad.use_nla=False
        ad.action=bpy.data.actions[name];ad.action_slot=ad.action.slots[0]
        s.frame_set(int(frame),subframe=frame-int(frame))
    bpy.context.view_layer.update()
    ob=body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    return ob
def audit_pose(step):
    """Weld coincident UV copies for adjacency, then check the deformed mesh."""
    from mathutils.bvhtree import BVHTree
    m=body.data
    _,ids,index=np.unique(np.array([v.co[:] for v in m.vertices]),axis=0,return_index=True,return_inverse=True)
    index=index.ravel()
    polys=[tuple(int(index[v]) for v in f.vertices) for f in m.polygons]
    coords=np.empty(len(m.vertices)*3,np.float32)
    count=0
    for act in bpy.data.actions:
        problems=[]
        for frame in np.arange(1,int(act.frame_range[1])+.001,step):
            ob=pose(act.name,frame)
            ob.data.vertices.foreach_get('co',coords)
            points=coords.reshape(-1,3)[ids]
            assert np.all(np.isfinite(points))
            tr=BVHTree.FromPolygons(points.tolist(),polys,all_triangles=True)
            pr=[(a,b) for a,b in tr.overlap(tr) if a<b and not set(polys[a]).intersection(polys[b])]
            if pr: problems.append((round(float(frame),2),len(pr)))
            count+=1
        print(act.name,'intersections',problems[:10],flush=True)
        assert not problems,act.name
    print(count,'poses passed')
if 'audit' in args:audit_pose(.25 if 'sub' in args else 1)
def check():
    camera(1800,1320,5.2,0)
    s.display.shading.color_type='TEXTURE'
    for i,(action,fr,yaw,pitch) in enumerate([('cheer',10,0,0),('cheer',10,-40,30),('sad',51,14,6),('sprint',11,55,0),('idle',42,-21,0),('kick',6,25,30),('fall',23,45,15),('slide',12,15,15)]):
        m=bpy.data.meshes.new_from_object(pose(action,fr))
        o=bpy.data.objects.new('check',m);s.collection.objects.link(o)
        mat=Matrix.Rotation(radians(pitch),4,'X')@Matrix.Rotation(radians(yaw),4,'Z')
        o.matrix_world=mat
        pts=np.array([tuple(mat@v.co) for v in o.data.vertices])
        p=(pts.min(0)+pts.max(0))*.5
        o.location.x=(i%4-1.5)*1.3-p[0];o.location.z=.92-(i//4)*1.84-p[2]
    body.hide_render=True
    render('tmp/check')
if 'check' in args:check()
if 'export' in args or 'final' in args:
    import export_player
    export_player.make(body)
    export_player.verify()
if 'sheet' in args or 'final' in args:
    import sheet
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.fps=24
    bpy.ops.import_scene.gltf(filepath=P+'/out/lh-kickabout-fish3.glb',bone_heuristic='BLENDER')
    body=bpy.data.objects['body']
    rig=next(o for o in s.objects if o.type=='ARMATURE')
    mt=body.data.materials[0]
    mt.node_tree.nodes.active=next(n for n in mt.node_tree.nodes if n.type=='TEX_IMAGE')
    if 'final' in args:audit_pose(.25)
    for game in [False,True]:sheet.compose(s,body,pose,camera,render,array,save,P,game)
