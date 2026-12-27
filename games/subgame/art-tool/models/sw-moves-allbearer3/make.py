"""node blender.mjs make.py   followed by python3 report.py"""
import os, sys, time
sys.path.insert(0,os.path.abspath('.'))
import bpy
from mathutils import Matrix,Vector,Quaternion
from mathutils.bvhtree import BVHTree
from bake import *
start=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene;sc.render.fps=30;sc.frame_start=0;sc.frame_end=126
os.makedirs('tmp',exist_ok=True);os.makedirs('out',exist_ok=True)

def armature():
    arm=bpy.data.objects.new('sw-allbearer',bpy.data.armatures.new('sw-allbearer'))
    sc.collection.objects.link(arm);bpy.context.view_layer.objects.active=arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(parent,head,tail) in bones.items():
        b=arm.data.edit_bones.new(n);b.head=head;b.tail=tail
        if parent:b.parent=arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT');arm.animation_data_create()
    return arm

def key(arm,name,actions):
    t,loc,rot=actions
    a=bpy.data.actions.new(name);a.use_fake_user=True;arm.animation_data.action=a
    for j,i in zip(base.names,base.ids):
        pb=arm.pose.bones[j];pb.rotation_mode='QUATERNION'
        q=Quaternion(base.rot[i][[3,0,1,2]]).inverted()
        for f,r,l in zip(t,rot[:,i],loc[:,i]):
            pb.rotation_quaternion=q@Quaternion(r[[3,0,1,2]])
            pb.keyframe_insert('rotation_quaternion',frame=float(f),group=j)
            if j in ('root','hill','hips'):
                pb.location=q@Vector(l-base.loc[i]);pb.keyframe_insert('location',frame=float(f),group=j)
    for layer in a.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for k in fc.keyframe_points:k.interpolation='LINEAR'
    sc.frame_set(19)
    ref=base.solve(loc[t==19],rot[t==19])[0][0]
    error=max(norm(np.array(arm.pose.bones[j].matrix.translation)-ref[base.idx[j]]) for j in bones)
    print('Baked',name,len(t),'samples, rig residual',round(error,6))
    arm.animation_data.action=None

def collisions(name,body,hill):
    # BVH triangle pairs. Exclude actual joints (shoulder yoke, hip skirt)
    # from the tests for one region crossing another.
    v,w,tri,uv=base.m['body']
    core=base.group('hips','spine','chest','neck','head','jaw','coatF','coatB')
    ct=tri[core[tri].all(1)]
    back=tri[(core[tri]&(v[tri,1]>.01)&(v[tri,2]>2.15)&(v[tri,2]<3.8)).all(1)]
    limbs=[]
    for k in 'RL':
        arm=base.group('arm'+k,'fore'+k,'hand'+k,'thumb'+k,'fingers'+k,'fingers2'+k)&(v[:,2]<2.89)
        leg=base.group('shin'+k,'foot'+k)&(v[:,2]<1.24)
        limbs.append(tri[(arm|leg)[tri].all(1)])
    foot=base.m['hill'][2]
    foot=foot[(base.m['hill'][0][foot,2]<.62).all(1)]
    def compact(f):
        idx,inv=np.unique(f.ravel(),return_inverse=True)
        return idx,inv.reshape(-1,3).tolist()
    ct,back,foot,*limbs=map(compact,[ct,back,foot,*limbs])
    def tree(V,F):return BVHTree.FromPolygons(V[F[0]].tolist(),F[1],all_triangles=True)
    rec=[]
    for V,H in zip(body,hill):
        target=tree(V,ct);load=tree(H,foot)
        seat=tree(V,back)
        contacts=len(seat.overlap(load))
        gap=0 if contacts else min(seat.find_nearest(a)[3] for a in H[foot[0]])
        rec.append([*[len(target.overlap(tree(V,L))) for L in limbs],contacts,gap])
    r=np.array(rec);np.savetxt('tmp/'+name+'-check.txt',r,fmt='%.6f')
    print(name,'limb crossings at',np.where(r[:,:2].sum(1)>0)[0]/4,'heel gap',r[:,3].max(),'floor',body[:,:,2].min())

def mesh(P,F,UV,mat,label):
    me=bpy.data.meshes.new(label);me.from_pydata(P.tolist(),[],F.tolist());me.update()
    ob=bpy.data.objects.new(label,me);sc.collection.objects.link(ob)
    uv=me.uv_layers.new(name='Ink')
    uv.data.foreach_set('uv',((UV*[1,-1]+[0,1]).astype(np.float32)).ravel())
    me.materials.append(mat);return ob

def material():
    with open('tmp/atlas.jpg','wb') as f:f.write(base.view(base.g['images'][0]['bufferView']))
    mat=bpy.data.materials.new('Sumi');mat.use_nodes=True
    tree=mat.node_tree;tex=tree.nodes.new('ShaderNodeTexImage')
    tex.image=bpy.data.images.load(os.path.abspath('tmp/atlas.jpg'));tree.nodes.active=tex
    tree.links.new(tex.outputs['Color'],tree.nodes.get('Principled BSDF').inputs['Base Color'])
    return mat

def shoot(ass,mat):
    for ob in sc.objects:ob.hide_render=True
    sc.render.engine='BLENDER_WORKBENCH'
    sh=sc.display.shading;sh.light='FLAT';sh.color_type='TEXTURE'
    sh.show_shadows=False;sh.show_cavity=False;sh.show_object_outline=False
    sc.display.render_aa='8'
    sc.render.film_transparent=True;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
    sc.view_settings.view_transform='Standard';sc.render.resolution_percentage=100
    cam=bpy.data.cameras.new('Proof');cam.type='ORTHO';cam.clip_start=.01;cam.clip_end=160
    co=bpy.data.objects.new('Proof',cam);sc.collection.objects.link(co);sc.camera=co;co.location=(0,-45,0);co.rotation_euler=(pi/2,0,0)
    @lru_cache(None)
    def atframe(n,t):
        X=ass.solve(*ass.sample(n,t))
        return [ass.skin(j,*X)[0] for j in ('body','hill')]
    def strip(label,shots,w,h,scale=0):
        # pack multiple full 3-D, skinned poses into a single flat Workbench exposure
        P=[];F=[];U=[];off=0;total=w*len(shots);left=-total/2
        for n,t,az,el in shots:
            V=atframe(n,t)
            if az=='eye':
                # perspective from above the 1.8 m hero looking down the approach
                def eye(a):
                    p=(a-v(0,-5.9,3.24))@rx(-17)
                    return p*np.column_stack((5.9/p[:,1],np.ones(len(p)),5.9/p[:,1]))
                V=[eye(q) for q in V]
            else:V=[q@rz(az)@rx(-el) for q in V]
            allv=np.vstack(V);center=(allv.max(0)+allv.min(0))*.5
            k=scale or .932*min(w/np.ptp(allv[:,0]),h/np.ptp(allv[:,2]))
            if scale:
                center[2]=h*.46/k
                if isinstance(az,int) and az==0:center[0]=-.75 if n!='quake' else 0.
            for j,pts in zip(('body','hill'),V):
                P.append(((pts-center)*k+v(left+w*.5,0,0))*.01)
                _,_,f,u=ass.m[j]
                F.append(f+off);U.append(u[f]);off+=len(pts)
            left+=w
        ob=mesh(np.vstack(P),np.vstack(F),np.vstack(U),mat,'Expose')
        cam.ortho_scale=.01*max(h,total)
        sc.render.resolution_x=total;sc.render.resolution_y=h
        sc.render.filepath=os.path.abspath('tmp/'+label+'.png');bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(ob,do_unlink=True)
    strip('turn',[('press',0,a,4) for a in (0,90,180,-40)],640,670)
    strip('poses',[(n,f,0,0) for n,f in [('press',0),('press',20),('spare',20),('low-press',20),('low-spare',20),('quake',24),('quake',51)]],540,465)
    strip('large',[(n,f,a,4) for n,f,a in [('press',20,-18),('low-press',21,-30),('quake',25,17)]],950,800)
    for n,L in clips.items():
        for label,az,el in [('front',0,0),('side',-90,3),('eye','eye',0)]:
            strip(n+'-'+label,[(n,t,az,el) for t in np.linspace(0,L,12)],352,302,47 if az==0 else 0)
        for f in ([36,60] if n=='quake' else [33]):
            strip(n+str(f),[(n,t,-19,8) for t in np.arange(f-6,f+2)],420,350)
    strip('close',[(n,f,0,0) for n,f in [('press',20),('low-press',21),('quake',24)]],1152,920)
    strip('wall',[(n,f,0,0) for n,f in [('press',0),('press',20),('low-press',20),('quake',23),('quake',51)]],620,480,83)
    strip('camera',[('press',20,'eye',0),('quake',24,'eye',0)],780,640)
    print('All exposures',round(time.time()-start,2))

def run():
    if "resume" in sys.argv:
        check_and_render();return
    arm=armature()
    local={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
    actions={}
    for n in clips:
        actions[n]=solve_action(n,local)
        key(arm,n,actions[n])
    package(actions)
    check_and_render()

def check_and_render():
    # Reload the packed tracks to drive the checks and film proofs.
    ass=Asset(dest)
    mat=material();shoot(ass,mat)
    for n,L in clips.items():
        if "plates" in sys.argv:break
        args=ass.solve(*ass.sample(n,np.arange(L*4+1)/4))
        collisions(n,ass.skin('body',*args),ass.skin('hill',*args))
    print('Finished',time.time()-start)
run()
