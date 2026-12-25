"""node blender.mjs make.py
Assemble the animation project inside Blender, then bake the solved actions to
the original skin. python3 review.py performs the independent check and sheet.
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Matrix,Vector,Quaternion
from choreography import *
from publish import write

def project():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene
    sc.render.fps=30;sc.frame_start=0;sc.frame_end=120
    arm=bpy.data.objects.new('sw-glutton',bpy.data.armatures.new('sw-glutton'))
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active=arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(p,a,b) in bones.items():
        bone=arm.data.edit_bones.new(n)
        bone.head=a;bone.tail=b
        bone.align_roll(Vector(Y if abs(unit(b-a)@Y)<.9 else Z))
        if p:bone.parent=arm.data.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    arm.animation_data_create()
    jpeg='tmp/ink.jpg'
    with open(jpeg,'wb') as out:out.write(view(g['images'][0]['bufferView']))
    img=bpy.data.images.load(os.path.abspath(jpeg));img.pack()
    material=bpy.data.materials.new('Vellum')
    material.use_nodes=True
    tree=material.node_tree;tree.nodes.clear()
    tex=tree.nodes.new('ShaderNodeTexImage');tex.image=img
    em=tree.nodes.new('ShaderNodeEmission')
    out=tree.nodes.new('ShaderNodeOutputMaterial')
    tree.links.new(tex.outputs[0],em.inputs[0]);tree.links.new(em.outputs[0],out.inputs[0])
    tree.nodes.active=tex
    for name,(p,fs,w,u) in zip(['heavy','light'],meshes):
        m=bpy.data.meshes.new(name)
        m.from_pydata(p.tolist(),[],fs.tolist())
        m.update()
        uv=m.uv_layers.new()
        uv.data.foreach_set('uv',((u[fs]*[1,-1]+[0,1]).astype('f')).ravel())
        obj=bpy.data.objects.new(name,m)
        bpy.context.collection.objects.link(obj)
        obj.data.materials.append(material)
        obj.parent=arm;obj.modifiers.new('sw-glutton','ARMATURE').object=arm
        for j,n in enumerate(bones):
            vg=obj.vertex_groups.new(name=n)
            for i in np.where(w[:,j]>0)[0]:vg.add([int(i)],float(w[i,j]),'REPLACE')
        obj.hide_render=name=='light';obj.hide_set(name=='light')
    bpy.context.view_layer.update()
    return arm

def timeline(name,end):
    ts=set(np.arange(end+1,dtype=float))
    # Extra samples for launch, contact and the fast snaps. Frame 37.5 is
    # the exact branch into the reverse sweep.
    if name in hits:
        a,b=hits[name]
        if name=='gulp':a=27
        if name=='bellyfall':a=31
        ts.update(np.arange(int(a)-3,int(b)+3,.5))
    if name=="retch":ts.update(np.arange(72,92,.5))
    if name=="stamp":ts.update(np.arange(0,7,.5))
    if name=="open":ts.update(np.arange(20,36,.5))
    if name=="rise":ts.update(np.arange(11,26,.5))
    if name=="bellyfall":ts.update(np.arange(78,94,.5))
    if name=='killed':ts.update([17.5,18.5,31.5,32.5])
    return np.array(sorted(ts))

def bake(arm):
    ids={o['name']:i for i,o in enumerate(g['nodes'])}
    axes={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
    doc,raw=read(source)
    doc['animations']=[]
    doc['accessors']=doc['accessors'][:13]
    doc['bufferViews']=doc['bufferViews'][:14]
    raw=raw[:g['bufferViews'][14]['byteOffset']]
    def accout(a,kind):
        a=np.array(a,dtype='<f4')
        raw.extend(b'\0'*(-len(raw)%4))
        doc['bufferViews'].append(dict(buffer=0,byteOffset=len(raw),byteLength=a.nbytes))
        raw.extend(a.tobytes())
        item=dict(bufferView=len(doc['bufferViews'])-1,type=kind,count=len(a),componentType=5126)
        if kind=='SCALAR':item.update(min=[float(a.min())],max=[float(a.max())])
        doc['accessors'].append(item)
        return len(doc['accessors'])-1
    # Adopt reference keys verbatim at idle and float junctions.
    def first(clip):
        a=next(x for x in g['animations'] if x['name']==clip)
        return {(c['target']['node'],c['target']['path']):acc(a['samplers'][c['sampler']]['output'])[0] for c in a['channels']}
    idlekey=first('idle');floatkey=first('float')
    for name,end in clips.items():
        ts=timeline(name,end)
        seq=[sample(name,float(t)) for t in ts]
        action=bpy.data.actions.new(name)
        action.use_fake_user=True
        slot=action.slots.new('OBJECT',arm.name)
        layer=action.layers.new('Bake')
        strip=layer.strips.new(type='KEYFRAME')
        bag=strip.channelbags.new(slot)
        timeID=accout(ts/30,'SCALAR')
        anim=dict(name=name,channels=[],samplers=[])
        doc['animations'].append(anim)
        def channel(n,path,vals):
            values=np.array(vals)
            for i,key in [(0,idlekey if seq[0] is home else None),(-1,idlekey if seq[-1] is home else floatkey if seq[-1] is aloft else None)]:
                if key is not None and (ids[n],path) in key:
                    q=key[ids[n],path]
                    values[i]=-q if path=='rotation' and values[i]@q<0 else q
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=path)))
            anim['samplers'].append(dict(input=timeID,output=accout(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        def fcurves(n,path,vals):
            pb=arm.pose.bones[n]
            for j,row in enumerate(np.array(vals).T):
                curve=bag.fcurves.new(pb.path_from_id(path),index=j)
                keys=curve.keyframe_points;keys.add(len(ts))
                keys.foreach_set('co',np.column_stack([ts,row]).astype('f').ravel())
                for k in keys:k.interpolation='LINEAR'
                curve.update()
        for n,(p,a,b) in bones.items():
            pb=arm.pose.bones[n]
            pb.rotation_mode='QUATERNION'
            node=g['nodes'][ids[n]]
            x,y,z,w=node.get('rotation',[0,0,0,1])
            basis=Quaternion((w,x,y,z))
            R=axes[n];local=[];rotations=[];loc=[];scale=[]
            for f in seq:
                q=Matrix(R.T@f.r[p].T@f.r[n]@R).to_quaternion() if p else Quaternion()
                if local and local[-1].dot(q)<0:q.negate()
                local.append(q)
                r=basis@q
                rotations.append([r.x,r.y,r.z,r.w])
                if n=='hips':loc.append(R.T@(f.pos[n]-a))
                if n.startswith('belly'):scale.append([f.scale[n]/f.scale[p]]*3)
            fcurves(n,'rotation_quaternion',local)
            channel(n,'rotation',rotations)
            if loc:
                fcurves(n,'location',loc)
                channel(n,'translation',[Vector(node['translation'])+basis@Vector(u) for u in loc])
            if scale:
                fcurves(n,'scale',scale)
                channel(n,'scale',scale)
        arm.animation_data.action=action
        arm.animation_data.action_slot=slot
        # Sample the resulting Blender pose, including hierarchy and scale.
        for idx in [0,len(ts)//2,len(ts)-1]:
            bpy.context.scene.frame_set(int(ts[idx]),subframe=ts[idx]%1)
            M=np.array([np.array(arm.pose.bones[n].matrix@arm.data.bones[n].matrix_local.inverted())[:3] for n in bones])
            err=abs(M-seq[idx].matrices()).max()
            assert err<.00005,(name,idx,err)
        print('Baked',name,len(ts),action.frame_range[:],flush=True)
    write(output,doc,raw)
    arm.animation_data.action=bpy.data.actions['weigh']
    bpy.context.scene.frame_set(0)

def proof(arm):
    sc=bpy.context.scene
    sc.render.engine='BLENDER_WORKBENCH'
    sh=sc.display.shading
    sh.light='FLAT';sh.color_type='TEXTURE';sh.show_shadows=False;sh.show_cavity=False
    sh.show_specular_highlight=False;sh.show_object_outline=False
    sc.render.resolution_percentage=100
    sc.render.resolution_x=sc.render.resolution_y=680
    sc.render.film_transparent=True
    sc.view_settings.view_transform='Standard'
    cam=bpy.data.objects.new('Review',bpy.data.cameras.new('Review'))
    bpy.context.collection.objects.link(cam)
    cam.data.type='ORTHO';sc.camera=cam
    for n,t,a,h,d in [('weigh',0,-20,2,4.6),('bellyfall',25,38,3.6,7.9),('armsweep',32,60,2.1,6.5),('open',66,20,1.3,6)]:
        arm.animation_data.action=bpy.data.actions[n];sc.frame_set(t)
        cam.location=yaw(a)@v(0,-11,1.45)
        cam.rotation_euler=(Vector((0,-.52,h))-cam.location).to_track_quat('-Z','Y').to_euler()
        cam.data.ortho_scale=d
        sc.render.filepath=os.path.abspath('tmp/blender-'+n+'.png')
        bpy.ops.render.render(write_still=True)

if __name__=='__main__':
    os.makedirs('out',exist_ok=True);os.makedirs('tmp',exist_ok=True)
    arm=project()
    bake(arm)
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/performance.blend'),compress=True)
    if 'proof' in sys.argv:proof(arm)
