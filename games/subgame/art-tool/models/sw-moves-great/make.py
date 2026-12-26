"""Run using node blender.mjs make.py . All generated data lives under this directory."""
import bpy, os, sys
sys.path.insert(0,os.getcwd())
from audit import *
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
import model,bmesh
flip=np.diag([-1.,-1.,1.])
def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    # Recreate the accepted continuous mesh. Use its original indexed triangles,
    # UVs, weights and JPEG in the game file, avoiding a second unwrap or bake.
    ob=model.mesh(model.build(),'body')
    me=ob.data;me.calc_loop_triangles()
    print('triangles',len(me.loop_triangles),len(body['F']))
    assert len(me.loop_triangles)==len(body['F'])
    # Recover the corner UVs on the source cage by matching each loop to its
    # nearest triangle centroid, including the side of each atlas seam.
    from mathutils.kdtree import KDTree
    F=body['F']; V=body['P']@flip
    centers=V[F].mean(1)
    tree=KDTree(len(F))
    for i,p in enumerate(centers):tree.insert(p,i)
    tree.balance()
    for face in me.polygons:
        ids=[i for co,i,d in tree.find_n(face.center,14)]
        vs=np.unique(F[ids].ravel())
        for li in face.loop_indices:
            p=me.vertices[me.loops[li].vertex_index].co
            j=vs[np.argmin(((V[vs]-p)**2).sum(1)+.05*((V[vs]-face.center)**2).sum(1))]
            matches=[vtx for idx in ids for vtx in F[idx] if norm(V[vtx]-p)<.0001]
            u,vv=body['U'][matches[0] if matches else j]
            me.uv_layers.active.data[li].uv=u,1-vv
    open('tmp/field.jpg','wb').write(walk.im)
    mat=bpy.data.materials.new('Porcelain');mat.use_nodes=True
    nt=mat.node_tree
    tex=nt.nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(os.path.abspath('tmp/field.jpg'));tex.image.pack()
    nt.links.new(tex.outputs[0],nt.nodes.get('Principled BSDF').inputs[0])
    me.materials.append(mat)
    arm=bpy.data.objects.new('sw-human',bpy.data.armatures.new('sw-human'))
    bpy.context.collection.objects.link(arm)
    bpy.ops.object.select_all(action='DESELECT')
    bpy.context.view_layer.objects.active=arm;arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(p,a,b) in bones.items():
        bone=arm.data.edit_bones.new(n)
        bone.head=flip@a;bone.tail=flip@b
        if n not in cloths:bone.align_roll(Vector(flip@base[n][:,2]))
        if p:bone.parent=arm.data.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    ob.parent=arm;ob.modifiers.new('sw-human','ARMATURE').object=arm
    for face in me.polygons:face.use_smooth=True
    bpy.context.scene.render.fps=30;bpy.context.scene.frame_start=0;bpy.context.scene.frame_end=120
    bpy.context.view_layer.update()
    arm.animation_data_create()
    return arm
def bake_action(name,ts,fs,data):
    act=bpy.data.actions.new(name);act.use_fake_user=True
    slot=act.slots.new('OBJECT','sw-human')
    layer=act.layers.new('Poses')
    bag=layer.strips.new(type='KEYFRAME').channelbag(slot,ensure=True)
    def settrack(n,path,values):
        for i,vv in enumerate(values.T):
            fc=bag.fcurves.new('pose.bones["'+n+'"].'+path,index=i)
            fc.keyframe_points.add(len(ts))
            fc.keyframe_points.foreach_set('co',np.column_stack((ts*30,vv)).astype('f').ravel())
            for k in fc.keyframe_points:k.interpolation='LINEAR'
            fc.update()
    for n,(p,a,b) in bones.items():
        R=flip@np.array(arm.data.bones[n].matrix_local.to_3x3())
        def delta(f):return f.rot(p).T@f.rot(n) if p else I
        q=quats(R.T@np.array([delta(f) for f in fs])@R)
        settrack(n,'rotation_quaternion',q[:,[3,0,1,2]])
        if n=='hips':
            settrack(n,'location',np.array([f.pos(n)-a for f in fs])@R)
    if name=='great-ready':
        arm.animation_data.action=act
        arm.animation_data.action_slot=slot
tags=np.array(body['names'])[body['W'][body['F']].mean(1).argmax(1)]
tris=body['F'].tolist()
def ray(n,t,f,m,coll,cloth):
    # Intersect the complete convex blade with the animated body triangles.
    # Only the deliberate left palm contacts are exempt.
    bodytree=BVHTree.FromPolygons(m.tolist(),tris,all_triangles=True)
    P=f.pos('gripR');M=blade(f)
    V=[P+M@v(x,y,z) for y in (.1,1.50) for x,z in [(-.009,-.06),(-.009,.06),(.009,.06),(.009,-.06)]]
    cut=BVHTree.FromPolygons(V,[(0,1,2,3),(4,7,6,5)]+[(i,i+4,(i+1)%4+4,(i+1)%4) for i in range(4)])
    parts=set(str(tags[i]) for i,j in bodytree.overlap(cut))
    if n in ('kill','backstab','guard','guard-walk'):parts-={'handL','fingersL'}
    if parts:coll.append((round(float(t),4),sorted(parts)))
    for k in cloths:
        d=f.rot(k)@(bones[k][2]-bones[k][1]);p=f.pos(k)
        a,b,c,l=bodytree.ray_cast(Vector(p),Vector(unit(d)),float(norm(d)))
        if a is not None:cloth.append((round(float(t),4),k,str(tags[c]),round(float(l),3)))
if __name__=='__main__':
    os.makedirs('out',exist_ok=True)
    os.makedirs('tmp',exist_ok=True)
    bpy.context.preferences.filepaths.save_version=0
    arm=build()
    export(bake_action)
    bpy.context.scene.frame_set(0)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/great.blend'))
    check(File('out/sw-moves-great.glb'),ray)
    print('Finished bake and geometry checks')
    import subprocess
    cmd=['/opt/homebrew/bin/python3','finish.py']
    if os.path.exists(cmd[0]) and os.path.exists(cmd[1]):
        subprocess.run(cmd,check=True,env={**os.environ,'TMPDIR':os.path.abspath('tmp')})
