"""Build with node blender.mjs make.py, then python3 finish.py for the CPU contact sheets."""
import os,sys
sys.path[:0]=[os.getcwd(),os.path.abspath('refs')]
import bpy,bmesh,model
from mathutils import Matrix,Vector
from mathutils.bvhtree import BVHTree
from bake import *
from validate_motion import filecheck
from prop import F as propfaces
from collections import defaultdict
flip=np.diag([-1.,-1.,1.])
def prepare():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=30;scene.frame_start=0;scene.frame_end=120
    # Original construction script. Copy the exact accepted triangulation, UV map,
    # texture and four-weight skin out of the source rather than unwrapping again.
    src=model.mesh(model.build(),'construction')
    ref={tuple(np.round(x.co[:],6)) for x in src.data.vertices}
    P,W,F,U=walk.meshes[0]
    vs,idx=np.unique(P,axis=0,return_inverse=True)
    idx=idx.ravel()
    # Compare the script scaffold to the accepted final surface.
    p=np.array([x.co[:] for x in src.data.vertices])
    from mathutils.kdtree import KDTree
    tree=KDTree(len(p))
    for i,co in enumerate(p):tree.insert(co,i)
    tree.balance()
    distance=max(tree.find(co)[2] for co in vs@flip)
    print('Source vertices',len(ref),'welded',len(vs),'max rest delta',distance)
    # The accepted file is authoritative for the final tuned vertex positions.
    assert len(ref)==len(vs)
    bpy.data.objects.remove(src,do_unlink=True)
    me=bpy.data.meshes.new('body');me.from_pydata((vs@flip).tolist(),[],idx[F].tolist());me.update()
    uv=me.uv_layers.new()
    corners=U[F].reshape(-1,2).copy();corners[:,1]=1-corners[:,1]
    uv.data.foreach_set('uv',corners.astype('f').ravel())
    ob=bpy.data.objects.new('body',me);bpy.context.collection.objects.link(ob)
    for n in bones:ob.vertex_groups.new(name=n)
    seen=set()
    for i,j in enumerate(idx):
        if j in seen:continue
        for h in np.where(W[i]>0)[0]:ob.vertex_groups[int(h)].add([int(j)],float(W[i,h]),'REPLACE')
        seen.add(j)
    for p in me.polygons:p.use_smooth=True
    path=os.path.abspath('tmp/accepted.jpg')
    open(path,'wb').write(walk.tex)
    tex=bpy.data.images.load(path);tex.pack()
    mat=bpy.data.materials.new('Porcelain');mat.use_nodes=True
    node=mat.node_tree.nodes.new('ShaderNodeTexImage');node.image=tex
    mat.node_tree.links.new(node.outputs['Color'],mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
    me.materials.append(mat)
    bm=bmesh.new();bm.from_mesh(me)
    unseen=set(bm.verts);shells=0
    while unseen:
        wave=[unseen.pop()];shells+=1
        for x in wave:
            for e in x.link_edges:
                y=e.other_vert(x)
                if y in unseen:unseen.remove(y);wave.append(y)
    print('Body',len(bm.faces),'triangles',shells,'shells',sum(not e.is_manifold for e in bm.edges),'nonmanifold edges')
    bm.free()
    arm=bpy.data.objects.new('sw-human',bpy.data.armatures.new('sw-human'))
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active=arm;arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for name,(parent,head,tail) in bones.items():
        b=arm.data.edit_bones.new(name)
        b.head=flip@head;b.tail=flip@tail
        if name not in cloth:b.align_roll(Vector(flip@rest[name][1][:,1]))
        if parent:b.parent=arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    ob.parent=arm;ob.modifiers.new('sw-human','ARMATURE').object=arm
    bpy.context.view_layer.update()
    print('rest basis deviation',max((np.max(abs(flip@np.array(b.matrix_local.to_3x3())-walk.R[b.name])),b.name) for b in arm.data.bones))
    return arm
def keyactions(arm):
    data=arm.animation_data_create()
    def emit(name,ts,tracks):
        act=bpy.data.actions.new(name);act.use_fake_user=True
        slot=act.slots.new('OBJECT',arm.name)
        bag=act.layers.new('Controls').strips.new(type='KEYFRAME').channelbags.new(slot)
        for (n,what),vals in tracks.items():
            pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
            node=walk.nodes[walk.ids[n]]
            Q=orient(node.get('rotation',[0,0,0,1]))
            if what=='rotation':
                value=np.array([quat(Q.T@orient(q)) for q in vals])[:,[3,0,1,2]]
                for j in range(1,len(value)):
                    if value[j]@value[j-1]<0:value[j]*=-1
                path='rotation_quaternion'
            else:
                value=(vals-np.array(node.get('translation',O)))@Q
                path='location'
            for i,track in enumerate(value.T):
                fc=bag.fcurves.new(pb.path_from_id(path),index=i)
                fc.keyframe_points.add(len(ts))
                fc.keyframe_points.foreach_set('co',np.c_[ts*30,track].astype('f').ravel())
                for key in fc.keyframe_points:key.interpolation='LINEAR'
                fc.update()
    return emit
def collisions():
    gl=Glb(output);m=gl.meshes[0];F=m[2].tolist()
    tags=np.array(list(bones))[m[1][m[2]].mean(1).argmax(1)]
    summary={}
    for n,(ts,tracks) in gl.clips.items():
        contact=defaultdict(list)
        for t in ts:
            f=gl.pose(n,t);Vb=points(m,f);Va=axe(f)[0]
            body=BVHTree.FromPolygons(Vb.tolist(),F,all_triangles=True)
            tool=BVHTree.FromPolygons(Va.tolist(),propfaces.tolist(),all_triangles=True)
            for part in set(('head' if min(propfaces[j])>=24 else 'haft',str(tags[i])) for i,j in body.overlap(tool)):
                if part[0]=='haft' and part[1] in ('handR','handL','fingersR','fingersL','foreR'):continue
                contact[part].append(t)
            for a,b in body.overlap(body):
                if a>=b:continue
                x,y=tags[a],tags[b]
                for x,y in [(x,y),(y,x)]:
                    if x in ('handL','fingersL','foreL') and y in ('head','chest','spine','hips','armR','foreR','handR','legR','legL'):
                        contact[str(x),str(y)].append(t)
            for k in cloth:
                p=f.pos(k);d=f.rot(k)@(bones[k][2]-bones[k][1]);length=norm(d)
                pos,normal,face,distance=body.ray_cast(Vector(p+.022*unit(d)),Vector(d),length-.022)
                if face is not None:contact[k,str(tags[face])].append(t)
        summary[n]={'/'.join(k):[min(x),max(x)] for k,x in contact.items()}
        print('contact',n,' '.join('%s/%s %.3f..%.3f x%d'%(k[0],k[1],min(v),max(v),len(v)) for k,v in contact.items()),flush=True)
    with open('tmp/contact-check.json','w') as fp:json.dump(summary,fp,indent=2)
def main():
    os.makedirs('out',exist_ok=True);os.makedirs('tmp',exist_ok=True)
    arm=prepare()
    bake(keyactions(arm))
    assert len(bpy.data.actions)==20
    arm.animation_data.action=bpy.data.actions['axe-ready']
    bpy.context.scene.frame_set(0)
    bpy.context.preferences.filepaths.save_version=0
    if hasattr(bpy.context.preferences.filepaths,'file_preview_type'):
        bpy.context.preferences.filepaths.file_preview_type='NONE' 
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/axe.blend'))
    # Also read back the finished GLB in Blender to check binding, names and action count.
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(output))
    print('Reimported',len(bpy.data.actions),'actions',len(bpy.data.objects['sw-human'].data.bones),'bones')
    assert len(bpy.data.actions)==20 and len(bpy.data.objects['sw-human'].data.bones)==32
    filecheck()
    collisions()
    print('Axe bake complete')
if __name__=='__main__':main()
