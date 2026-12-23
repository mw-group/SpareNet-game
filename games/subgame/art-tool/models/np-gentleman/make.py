"""Run from the work folder with node blender.mjs make.py."""
import bpy,bmesh,sys,os,math
from pathlib import Path
import numpy as np
from mathutils.bvhtree import BVHTree
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root))
os.chdir(root)
(root/"out").mkdir(exist_ok=True)
import form as g
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
me=bpy.data.meshes.new('body')
me.from_pydata(g.P,[],g.F)
me.update()
layer=me.uv_layers.new(name='Paint')
for poly,uvs in zip(me.polygons,g.UV):
    for k,(x,y) in zip(poly.loop_indices,uvs):
        layer.data[k].uv=(x/1024,1-y/1024)
bm=bmesh.new()
bm.from_mesh(me)
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
print('volume',bm.calc_volume(signed=True),'nonmanifold',sum(not e.is_manifold for e in bm.edges))
bm.to_mesh(me);bm.free()
for p in me.polygons:p.use_smooth=True
me.update()
body=bpy.data.objects.new('body',me)
scene.collection.objects.link(body)
me.calc_loop_triangles()
tris=[tuple(t.vertices) for t in me.loop_triangles]
polys=[t.polygon_index for t in me.loop_triangles]
print('TRIANGLES',len(tris))
def intersections(pos,detail=False):
    bvh=BVHTree.FromPolygons(pos,tris,all_triangles=True)
    bad=set()
    import collections
    stats=collections.Counter()
    for i,j in bvh.overlap(bvh):
        if i>=j or set(tris[i])&set(tris[j]):continue
        if (polys[i],polys[j]) in bad:continue
        bad.add((polys[i],polys[j]))
        stats[g.parts[polys[i]]+'+'+g.parts[polys[j]]]+=1
        if detail:
            print(*[str(g.parts[polys[n]])+str(polys[n])+str(np.round(np.mean([pos[k] for k in tris[n]],axis=0)*1000).astype(int).tolist()) for n in (i,j)])
    print('intersections',len(bad),stats)
    return bad
intersections(g.P,'check' in args)
if 'check' in args:
    for i,p in enumerate(me.polygons):
        if p.area<.00001:print('tiny',i,g.parts[i],p.area)
    print('render',scene.render.engine)
    sys.exit(0)
import paint
img=paint.make(root) if 'reuse' not in args else bpy.data.images.load(str(root/'nocturne.jpg'))
mat=bpy.data.materials.new('Moonlit wool')
mat.use_nodes=True
mat.use_backface_culling=True
nodes=mat.node_tree.nodes
tex=nodes.new('ShaderNodeTexImage');tex.image=img
bs=nodes.get('Principled BSDF')
mat.node_tree.links.new(tex.outputs[0],bs.inputs['Base Color'])
nodes.active=tex
me.materials.append(mat)
def setup():
    scene.render.engine='BLENDER_WORKBENCH'
    sh=scene.display.shading;sh.light='FLAT';sh.color_type='TEXTURE';sh.show_shadows=False
    sh.show_specular_highlight=False;sh.show_cavity=False;sh.show_object_outline=False
    sh.background_type='WORLD'
    scene.display.render_aa='16'
    scene.world=bpy.data.worlds.new('Gallery');scene.world.color=(.248,.226,.223)
    scene.view_settings.view_transform='Standard';scene.view_settings.look='None'
    camera=bpy.data.cameras.new('Orthographic')
    camera.type='ORTHO'
    cam=bpy.data.objects.new('Proof',camera)
    scene.collection.objects.link(cam)
    scene.camera=cam
    scene.render.image_settings.file_format='PNG'
    return cam
def render(name,width,height,scale,center,arr):
    cam=scene.camera
    cam.data.ortho_scale=scale
    cam.location=(0,-9,center)
    cam.rotation_euler=(math.pi/2,0,0)
    body.hide_render=True
    copies=[]
    for x,z,angle,pos in arr:
        obj=body.copy();obj.data=me.copy()
        obj.parent=None;obj.modifiers.clear()
        obj.data.vertices.foreach_set('co',np.array(pos,np.float32).ravel())
        obj.data.update()
        scene.collection.objects.link(obj)
        obj.hide_render=False;obj.location=(x,0,z);obj.rotation_euler[2]=math.radians(angle)
        copies.append(obj)
    scene.render.resolution_x=width;scene.render.resolution_y=height;scene.render.resolution_percentage=100
    scene.render.filepath=str(root/name)
    bpy.ops.render.render(write_still=True)
    for o in copies:bpy.data.objects.remove(o,do_unlink=True)
    body.hide_render=False
if 'preview' in args:
    setup()
    render('proof.png',2000,1060,3.6,.91,[((i-2)*.724,0,a,g.P) for i,a in enumerate([0,-90,180,90,-38])])
    render('detail.png',1500,800,1.08,1.55,[((i-1)*.35,0,a,g.P) for i,a in enumerate([0,-59,118])])
    sys.exit(0)
import motion as mot
if 'gait' in args:
    setup()
    render('stride.png',1920,1488,4.96,0,[(.818*(i-2.5),-1.89*(i//6)-.006,-78,mot.pose('walk',i*3)) if i<6 else (.818*(i-8.5),-1.89,-78,mot.pose('walk',i*3)) for i in range(12)])
    render('motion.png',1920,1024,3.58,.91,[((i-2)*.727,0,a,mot.pose(c,t)) for i,(c,t,a) in enumerate([('walk',0,-30),('walk',9,150),('bow',38,-68),('turn',90,0),('turn',90,146)])])
    render('lamp.png',1200,620,3.60,.91,[((i-2)*.71,0,a,g.P) for i,a in enumerate([-20,63,145,190,224])])
    sys.exit(0)
import rig
arm=rig.build(scene,body)
rig.export(root/'out'/'np-gentleman.glb',body,arm)
if 'test' in args:
    setup()
    render('walking.png',1780,920,3.65,.91,[((i-2)*.728,0,a,mot.pose('walk',f)) for i,(a,f) in enumerate([(-90,18),(-70,10),(151,5),(0,0),(38,15)])])
    render('crop.png',1728,940,1.738,1.365,[((i-1)*.58,0,a,g.P) for i,a in enumerate([-35,42,126])])
    sys.exit(0)
import verify,sheet
failed=[]
def final_bvh(clip,frame,pos,triangles):
    bvh=BVHTree.FromPolygons(pos,triangles,all_triangles=True)
    for i,j in bvh.overlap(bvh):
        if i>=j or set(triangles[i])&set(triangles[j]):continue
        failed.append((clip,frame,i,j))
verify.check(final_bvh)
print('animated collisions',len(failed),failed[:10])
sheet.build(scene,root,setup,render,verify.traces,g.P)
assert not failed
import review
review.distance(root,scene,setup,body)
(root/'out'/'notes.md').write_text(f"""# The Gentleman

{len(verify.tri):,} triangles · 1 embedded 1024 × 1024 JPEG · 2 closed shells

The body is continuous from hair to soles. The folded newspaper is the second shell. The 21 bones include two for the coat hem. All actions are sampled at 30 fps. The 1.2 s walk loops in place for 0.8 m/s travel. Play the turn once and hold the last frame.

I’d like more definition in the curled glove fingers. Their divisions are painted, and the silhouette still reads as a single shape up close.
""")
