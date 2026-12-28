"""Run node blender.mjs make.py to rebuild the three deliverables.
Optional passes after -- are ref, clay, paint and test.
concept.png is the original painted master for the face.
"""
import bpy, numpy as np, os,sys,math, json,struct
from mathutils import Vector, Matrix
from math import sin,cos,pi,sqrt
D=os.path.dirname(os.path.abspath(__file__))
os.chdir(D)
os.makedirs('tmp',exist_ok=True)
os.makedirs('out',exist_ok=True)
sys.path.insert(0,D)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=24
bpy.ops.import_scene.gltf(filepath=D+'/refs/greens1.glb',bone_heuristic='BLENDER')
rig=next(o for o in sc.objects if o.type=='ARMATURE')
old=next(o for o in sc.objects if o.type=='MESH')
rig.data.pose_position='REST'
bpy.context.view_layer.update()
def info():
    for b in rig.data.bones: print(b.name, [round(x,5) for x in b.head_local],[round(x,5) for x in b.tail_local])
    print(old.matrix_world,rig.matrix_world,old.bound_box[:],len(old.data.vertices),list(old.data.color_attributes))
    print([(a.name,a.frame_range[:])for a in bpy.data.actions])
    print([(m.name,[n.type for n in m.node_tree.nodes]) for m in bpy.data.materials])
    a=np.array([list(v.co) for v in old.data.vertices])
    print(a.min(0),a.max(0))
    for z in np.arange(.01,1.65,.04):
        r=a[abs(a[:,2]-z)<.02]
        if len(r): print(round(z,3),len(r),r.min(0).round(3),r.max(0).round(3))
def setup():
    cam=bpy.data.objects.new('cam',bpy.data.cameras.new('cam'))
    sc.collection.objects.link(cam)
    cam.data.type='ORTHO'
    sc.camera=cam
    sc.render.engine='BLENDER_WORKBENCH'
    s=sc.display.shading
    s.color_type='VERTEX'
    s.light='FLAT'
    sc.display.render_aa='8'
    sc.view_settings.view_transform='Standard'
    sc.render.film_transparent=True
def snap(ang,el,w,h,scale,at=(0,0,.75),distance=6):
    cam=sc.camera
    t=math.radians(ang); e=math.radians(el)
    v=Vector((cos(e)*sin(t),-cos(e)*cos(t),sin(e)))
    cam.location=Vector(at)+v*distance
    cam.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
    cam.data.ortho_scale=scale
    sc.render.resolution_x=w
    sc.render.resolution_y=h
    sc.render.resolution_percentage=100
    sc.render.filepath=D+'/tmp/t.png'
    bpy.ops.render.render(write_still=True)
    im=bpy.data.images.load(sc.render.filepath,check_existing=False)
    a=np.empty(w*h*4,'f');im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    return a.reshape(h,w,4)
def page(name,arr,bg=(.57,.61,.64)):
    h,w=arr.shape[:2]
    im=bpy.data.images.new('page',w,h,alpha=False)
    arr[:,:,:3]=arr[:,:,:3]*arr[:,:,3:]+np.array(bg)*(1-arr[:,:,3:])
    arr[:,:,3]=1
    im.pixels.foreach_set(arr.ravel())
    im.filepath_raw=D+'/'+name+'.png';im.file_format='PNG';im.save()
    bpy.data.images.remove(im)
if 'ref' in args:
    info();setup()
    page('tmp/ref',np.hstack([snap(a,3,350,630,1.7,at=(0,0,.79)) for a in (0,90,180,-90,40)]))
    sys.exit()

from tailor import *
import bmesh
from mathutils.bvhtree import BVHTree
me=bpy.data.meshes.new('field')
me.from_pydata((np.array(P)/1000).tolist(),[],F)
me.update()
bpy.data.objects.remove(old,do_unlink=True)
body=bpy.data.objects.new('body',me)
sc.collection.objects.link(body)
body.parent=rig
md=body.modifiers.new('Fit','ARMATURE');md.object=rig
for b in rig.data.bones:
    g=body.vertex_groups.new(name=b.name)
    for i,w in enumerate(W):
        if b.name in w:g.add([i],w[b.name],'REPLACE')
bm=bmesh.new();bm.from_mesh(me)
bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
print('open',len([e for e in bm.edges if not e.is_manifold]))
bm.to_mesh(me);bm.free()
for p in me.polygons:p.use_smooth=True
def check(me,verbose=True):
    a=BVHTree.FromPolygons([v.co for v in me.vertices],F,all_triangles=True)
    pairs=[(i,j) for i,j in a.overlap(a) if i<j and not set(F[i]).intersection(F[j])]
    if verbose:
        from collections import Counter
        print('cross',len(pairs),Counter((C[i],C[j]) for i,j in pairs))
        for i,j in pairs[:12]: print(i,j,F[i],F[j],C[i],C[j],np.array(UV[i]).mean(0).round(2),np.array(UV[j]).mean(0).round(2))
        print('min edge',sorted([(round((me.vertices[a].co-me.vertices[b].co).length*1000,2),a,b)for a,b in (e.vertices for e in me.edges)])[:10])
    return pairs
assert not check(me)
setup()
if 'clay' in args:
    s=sc.display.shading
    s.color_type='SINGLE';s.light='STUDIO';s.single_color=(.72,.57,.41)
    s.show_cavity=True;s.cavity_type='BOTH'
    page('tmp/clay',np.hstack([snap(a,3,490,830,1.72,at=(0,0,.79))for a in (0,90,180,40)]))
    page('tmp/det',np.hstack([snap(a,6,440,560,.173,at=(.426,-.042,.612))for a in (0,95,-80,205)]))
    sys.exit()
import paint
atlas=paint.bake(me)
import audit; audit.audit(me)
im=bpy.data.images.new('Honey',1024,1024,alpha=False)
im.colorspace_settings.name='Non-Color'
im.pixels.foreach_set(np.dstack((np.clip(atlas/255,0,1),np.ones((1024,1024)))).astype('f').ravel())
im.filepath_raw=D+'/tmp/honey.jpg'
sc.render.image_settings.quality=97
im.file_format='JPEG';im.save(quality=97)
im=bpy.data.images.load(D+'/tmp/honey.jpg',check_existing=False)
mat=bpy.data.materials['wax']
nt=mat.node_tree
s=nt.nodes.new('ShaderNodeTexImage');s.image=im
nt.nodes.active=s
nt.links.new(s.outputs[0],next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED').inputs['Base Color'])
me.materials.append(mat)
sc.display.shading.color_type='TEXTURE'
sc.display.render_aa='16'
page('tmp/model',np.hstack([snap(a,2,525,890,1.72,at=(0,0,.79))for a in (0,90,180,-37)]),(.94,.93,.89))
page('tmp/head',np.hstack([snap(a,3,716,660,.76,at=(0,-.02,1.296))for a in (0,49)]),(.78,.87,.89))
def pose(name,k):
    rig.data.pose_position='POSE'
    ad=rig.animation_data
    ad.use_nla=False;ad.action=bpy.data.actions[name]
    ad.action_slot=ad.action.slots[0]
    sc.frame_set(k)
    bpy.context.view_layer.update()
    return body.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
def center(me):
    a=np.array([v.co for v in me.vertices]);return (a.max(0)+a.min(0))/2
if 'test' in args:
    from collections import Counter
    for ac in bpy.data.actions:
        rows=[];pairs=[];ak=[];fmax=int(ac.frame_range[1])
        to_show=np.rint(np.linspace(1,(fmax-1)/2+1,6)).astype(int)*2-1
        for k in range(1,fmax+1,2):
            m=pose(ac.name,k)
            pp=check(m,False)
            if k in to_show:rows.append(snap(-24,6,244,273,1.92,center(m)))
            pairs+=pp
            ak.append(len(pp))
        print('POSE',ac.name,to_show,ak,Counter((C[i],C[j])for i,j in pairs))
        if ac.name in ['cheer','kick','sprint','slide']:print(Counter((C[i],C[j],int(np.mean(UV[i],axis=0)[1]),int(np.mean(UV[j],axis=0)[1]))for i,j in pairs).most_common(15))
        page('tmp/'+ac.name,np.hstack(rows),(.88,.9,.86))
    page('tmp/far',np.hstack([snap(ang,32,236,240,2.18,center(pose('run',k))) for ang,k in zip([0,45,90,135,180,-45],[3,5,7,9,11,13])]),(.56,.7,.38))
    sys.exit()
import deliver
deliver.export(me)
deliver.audit_files()
if 'paint' not in args:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.fps=24
    bpy.ops.import_scene.gltf(filepath=D+'/'+deliver.GLB,bone_heuristic='BLENDER',merge_vertices=True)
    body=next(o for o in sc.objects if o.type=='MESH')
    rig=next(o for o in sc.objects if o.type=='ARMATURE')
    assert len(body.data.polygons)==3800 and body.name=='body'
    for node in body.active_material.node_tree.nodes:
        if node.type=='TEX_IMAGE':body.active_material.node_tree.nodes.active=node
    setup()
    audit.playback(body,bpy.data.actions,pose)
    import plates
    plates.sheet(snap,pose,center,rig,body,page)
    # Perspective at play distance. A 50 degree vertical field on a 900 px screen.
    sc.camera.data.type='PERSP'
    sc.camera.data.lens=36/(2*math.tan(math.radians(25)))
    far=[]
    for i,(ang,dist,k) in enumerate([(30,8,3),(-25,8,9),(75,12,1),(145,12,11),(15,15,3),(-60,15,9)]):
        at=center(pose('run',k))
        far.append(snap(ang,31,194,900,1,at,distance=dist)[328:572])
    page('tmp/play',np.hstack(far),(.45,.66,.36))
