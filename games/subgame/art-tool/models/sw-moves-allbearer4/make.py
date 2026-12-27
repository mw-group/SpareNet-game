"""node blender.mjs make.py [-- round-name]  then  python3 finish.py [round-name]"""
import os,sys,time,struct,json
sys.path.insert(0,os.path.abspath('.'))
from binary import GLB,source,dest
from controls import *
import bpy
from mathutils import Vector,Quaternion,Matrix
from mathutils.bvhtree import BVHTree
stamp=time.time()
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
label=[a for a in args if a!='--']
directory='tmp/'+(label[-1] if label else 'final')
os.makedirs(directory,exist_ok=True)
os.makedirs('out',exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
sc=bpy.context.scene
sc.render.fps=30;sc.frame_start=0;sc.frame_end=30
src=GLB(source)
ms=[src.mesh(k) for k in range(3)]
def material():
    # Read the original JPEG directly, no second encode even in the proof.
    path=os.path.abspath('tmp/Sumi.jpg')
    with open(path,'wb') as fp:fp.write(src.view(src.g['images'][0]['bufferView']))
    mat=bpy.data.materials.new('Sumi');mat.use_nodes=True
    tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(path)
    mat.node_tree.nodes.active=tex
    mat.node_tree.links.new(tex.outputs['Color'],mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
    return mat
mat=material()
def mesh(name,V,F,UV):
    m=bpy.data.meshes.new(name);m.from_pydata(V.tolist(),[],F.tolist());m.update()
    ob=bpy.data.objects.new(name,m);sc.collection.objects.link(ob)
    uv=m.uv_layers.new(name='Ink')
    uv.data.foreach_set('uv',((UV/1024*[1,-1]+[0,1]).astype('f')).ravel())
    m.materials.append(mat)
    return ob
def rig():
    arm=bpy.data.objects.new('sw-allbearer',bpy.data.armatures.new('sw-allbearer'))
    sc.collection.objects.link(arm);bpy.context.view_layer.objects.active=arm
    arm.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
    for n,(par,a,b) in bones.items():
        j=arm.data.edit_bones.new(n);j.head=a;j.tail=b
        if par:j.parent=arm.data.edit_bones[par]
    bpy.ops.object.mode_set(mode='OBJECT')
    for m in ms:
        o=mesh(m.name,m.V,m.F,m.UV)
        o.parent=arm;o.modifiers.new('Binding','ARMATURE').object=arm
        for f in o.data.polygons:f.use_smooth=True
        for j,n in enumerate(src.names):
            vg=o.vertex_groups.new(name=n)
            for idx in np.flatnonzero(m.W[:,j]):vg.add([int(idx)],float(m.W[idx,j]),'REPLACE')
        if m.name=='lump':o.hide_set(True);o.hide_render=True
    bpy.context.view_layer.update()
    return arm
def bake(arm):
    # Only the animation tail is replaced. The original BIN prefix contains
    # the vertex / index buffers, image, weights, UVs and inverse binds.
    g=src.g;ids=dict(zip(src.names,src.ids))
    first=min(s['input'] for a in g['animations'] for s in a['samplers'])
    view=g['accessors'][first]['bufferView']
    buf=bytearray(src.buf[:g['bufferViews'][view]['byteOffset']])
    g['accessors']=g['accessors'][:first];g['bufferViews']=g['bufferViews'][:view];g['animations']=[]
    def accessor(values,typ):
        a=np.asarray(values,dtype='<f4')
        spec=dict(bufferView=len(g['bufferViews']),type=typ,count=len(a),componentType=5126)
        if typ=='SCALAR':spec.update(min=[float(a.min())],max=[float(a.max())])
        g['accessors'].append(spec)
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes));buf.extend(a.tobytes())
        return len(g['accessors'])-1
    frames=np.sort(np.r_[np.arange(0,30.1,.25),.0625,29.9375])
    times=accessor(frames/30,'SCALAR')
    arm.animation_data_create()
    for i,name in enumerate(clips):
        a=bpy.data.actions.new(name);a.use_fake_user=True;arm.animation_data.action=a
        anim=dict(name=name,channels=[],samplers=[]);g['animations'].append(anim)
        start={(j,key):values[0] for j,key,t,values in files[int(i==2)].tracks(rests[i])}
        def channel(n,path,vals):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=path)))
            anim['samplers'].append(dict(input=times,output=accessor(vals,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        samples=[sample(i,t) for t in frames]
        print(name,'IK error',max(max(p.err.values()) for p in samples))
        for n,(par,h,_) in bones.items():
            pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
            node=g['nodes'][ids[n]]
            r=np.array(arm.data.bones[n].matrix_local.to_3x3())
            def local(p):return Matrix(r.T@(p.R(par).T if par else I)@p.R(n)@r).to_quaternion().normalized()
            # Use the reference local quaternion at the splice, including the
            # original sign. Apply relative rotations in that joint's space.
            anchor=start.get((ids[n],'rotation'),node.get('rotation',[0,0,0,1]))
            restQ=Quaternion(np.roll(anchor,1).tolist())
            keys=[local(p) for p in samples]
            q0=keys[0];dq=q0.rotation_difference(keys[1]).slerp(keys[-2].rotation_difference(q0),.5)
            keys[1]=q0@dq;keys[-2]=q0@dq.inverted()
            rots=[];locs=[]
            for j,(t,p) in enumerate(zip(frames,samples)):
                t=float(t)
                q=keys[j]
                if j and q.dot(keys[j-1])<0:q.negate()
                pb.rotation_quaternion=q;pb.keyframe_insert('rotation_quaternion',frame=t,group=n)
                qn=(restQ@q0.rotation_difference(q)).normalized()
                val=np.roll(np.array(qn),-1)
                rots.append(anchor if j in (0,len(samples)-1) or not par else val)
                if n in ('hips','hill','root'):
                    pos=p.at(n)
                    if j in (1,len(frames)-2):pos=samples[0].at(n)+(.5 if j==1 else -.5)*(samples[1].at(n)-samples[-2].at(n))
                    pb.location=r.T@(pos-h);pb.keyframe_insert('location',frame=t,group=n)
                    base=Quaternion(np.roll(node.get('rotation',[0,0,0,1]),1).tolist())
                    tr=start.get((ids[n],'translation'),np.array(node.get('translation',[0,0,0])))
                    locs.append(tr+np.array(base@Vector(r.T@(pos-samples[0].at(n)))))
            channel(n,'rotation',rots)
            if locs:channel(n,'translation',locs)
        for layer in a.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for key in fc.keyframe_points:key.interpolation='LINEAR'
        arm.animation_data.action=None
    g['buffers'][0]['byteLength']=len(buf)
    s=json.dumps(g,separators=(',',':')).encode('utf8');s+=b' '*(-len(s)%4)
    with open(dest,'wb') as fp:fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
    arm.animation_data.action=bpy.data.actions['turn'];sc.frame_set(0)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(directory+'/poses.blend'))
def checks(gl):
    m,h=ms[:2]
    tg=np.array(src.names)[m.W[m.F].sum(1).argmax(1)]
    # The head, open coat and limb roots have local skin folds even at frame
    # zero. Test the moving limbs independently against the solid torso.
    arm=np.isin(tg,[k+s for s in sides for k in ['arm','fore','hand','fingers','thumb','fingers2']])
    leg=np.isin(tg,[k+s for s in sides for k in ['leg','shin','foot']])
    core=np.isin(tg,['spine','chest','neck','head','jaw','hips'])&(m.V[m.F,2].mean(1)>2.21)
    calf=np.isin(tg,['shinL','shinR','footL','footR'])
    # Legs and the coat share weights. Isolate the actual thigh bands
    # below the seam and test them against the abdomen above the pelvis.
    thigh=leg & (m.F.min(1)>=1600) & (m.V[m.F,2].mean(1)<1.68)
    abdomen=core & (m.V[m.F,2].mean(1)>bones['spine'][1][2])
    upper=h.W[h.F][:,:,src.names.index('hillC')].max(1)<.01
    def tree(a,f):return BVHTree.FromPolygons(a.tolist(),f.tolist(),all_triangles=True)
    for i,n in enumerate(clips):
        ts=np.arange(0,30.1,.25)
        pp=gl.poses(n,ts)
        contacts=[];top=[];cross=[];minima=[];off=[]
        for t,p in zip(ts,pp):
            a=p.skin(m);b=p.skin(h)
            body=tree(a,m.F)
            contacts.append(len(body.overlap(tree(b,h.F[~upper]))))
            top.append(len(body.overlap(tree(b,h.F[upper]))))
            minima.append(a[:,2].min())
            arms=tree(a,m.F[arm]);trunk=tree(a,m.F[core])
            cross.append([len(trunk.overlap(arms)),len(arms.overlap(tree(a,m.F[leg]))),len(trunk.overlap(tree(a,m.F[calf]))),len(tree(a,m.F[abdomen]).overlap(tree(a,m.F[thigh])))])
            ref=sample(i,t)
            off.append(max(np.linalg.norm(ref.at(k)-p.at(k)) for k in bones))
        print(n,'seating',min(contacts),max(contacts),'limb/core',np.max(cross,0),'floor',min(minima),'joint accuracy',max(off))
        json.dump(dict(t=ts.tolist(),contacts=contacts,upper=top,cross=cross,ground=minima,err=off),open(directory+'/'+n+'.json','w'))
def shoot(gl):
    for ob in sc.objects:ob.hide_render=True
    sc.render.engine='BLENDER_WORKBENCH'
    sh=sc.display.shading;sh.light='FLAT';sh.color_type='TEXTURE'
    sh.show_shadows=False;sh.show_cavity=False;sh.show_object_outline=False
    sc.display.render_aa='8';sc.render.film_transparent=True
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
    sc.view_settings.view_transform='Standard';sc.render.resolution_percentage=100
    cam=bpy.data.cameras.new('Proof');cam.type='ORTHO';cam.clip_start=.01;cam.clip_end=160
    co=bpy.data.objects.new('Proof',cam);sc.collection.objects.link(co);sc.camera=co
    co.location=(0,-45,0);co.rotation_euler=(pi/2,0,0)
    def render(label,shots,cols,w,h,perspective=False):
        rows=len(shots)//cols;total=w*cols;height=h*rows
        P=[];F=[];U=[];off=0
        for l,(p,az,el,scale,focus) in enumerate(shots):
            R=rz(az)@rx(-el)
            V=[p.skin(m)@R for m in ms[:2]]
            pts=np.vstack(V)
            center=focus@R if focus is not None else (pts.max(0)+pts.min(0))*.5
            if not scale:scale=.926*min(w/np.ptp(pts[:,0]),h/np.ptp(pts[:,2]))
            dx=w*(l%cols+.5)-total/2;dz=height/2-h*(l//cols+.5)
            for m,pts in zip(ms,V):
                if perspective:
                    # Off-axis frusta on one large film. Offsets are multiplied
                    # by depth, so each tile has its own vanishing point.
                    q=pts-center
                    q[:,1]+=distance
                    q[:,0]+=dx*q[:,1]/scale
                    q[:,2]+=dz*q[:,1]/scale
                    P.append(q)
                else:P.append(((pts-center)*scale+v(dx,0,dz))*.004)
                F.append(m.F+off);U.append(m.UV);off+=len(pts)
        ob=mesh('Plate',np.vstack(P),np.vstack(F),np.vstack(U))
        if perspective:
            co.location=(0,0,0);cam.type='PERSP';cam.sensor_fit='HORIZONTAL';cam.lens=cam.sensor_width*scale/total
        else:
            co.location=(0,-45,0);cam.type='ORTHO';cam.ortho_scale=.004*max(height,total)
        sc.render.resolution_x=total;sc.render.resolution_y=height
        sc.render.filepath=os.path.abspath(directory+'/'+label+'.png');bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(ob,do_unlink=True)
    frames=np.arange(12)*2.5
    for i,n in enumerate(clips):
        pp=gl.poses(n,frames)
        for angle,az,el in [('front',0,1),('side',90,2),('game',0,26)]:
            # Front and side track the actor. Third view stands above the
            # player, looking into the entire engine turn from a fixed heading.
            focus=v(.23 if i==1 and angle=="front" else 0,[-.19,-.35,-.98][i],[2.19,1.99,1.46][i])
            render(n+'-'+angle,[(p,az+(30-2*t if angle=='game' else 0),el,
                     [87,89,60 if angle=='front' else 79][i] if angle!='game' else [77,71,60][i],focus) for p,t in zip(pp,frames)],4,476,438)
        # Fixed camera 3.85 m behind the hero, 4.6 m above the square.
        # His head at 1.8 m is just below the centre of the picture.
        aim=[1.86,1.60,1.07][i]
        dy=6.35
        distance=math.hypot(dy,4.6-aim)
        angle=math.degrees(math.atan2(4.6-aim,dy))
        render(n+'-hero',[(p,30-2*t,angle,[467,427,372][i],v(0,0,aim)) for p,t in zip(pp,frames)],4,640,544,True)
        # A separate high resolution plate for the rear view of the steps.
        render(n+'-steps',[(p,180,2,192,v(0,0,2.16)) for p,t in zip(pp,frames)],4,1432 if i==2 else 1080,980)
    render('study',[(p,az,2,0,None) for az,p in zip([0,90,180,-40,-90,44,144,-135],gl.poses('turn',[0,0,0,0,7,8,20,21]))],4,800,976)
    render('portrait',[(p,az,el,0,None) for n,t,az,el in [('turn',10,-28,4),('turn',18,38,2)] for p in gl.poses(n,[t])],2,1072,1256)
    render('story',[(p,az,1,0,None) for n,t,az in [('turn',13,0),('turn2',23.5,0),('low-turn',11,0)] for p in gl.poses(n,[t])],3,866,708)
arm=rig()
bake(arm)
gl=GLB(dest)
checks(gl)
shoot(gl)
print('Done',directory,round(time.time()-stamp,2))
