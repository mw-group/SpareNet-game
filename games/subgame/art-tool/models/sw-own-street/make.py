"""node blender.mjs make.py
Uses the source control rig and Blender for the action bake and scene,
and the accepted glTF buffers for the immutable mesh and skin.
"""
import sys,os,copy,subprocess
sys.dont_write_bytecode=True
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from motions import *
import bpy, model
from mathutils import Matrix,Quaternion,Vector
from mathutils.bvhtree import BVHTree
# Original publisher and validator refer to project-only modules. Supply just
# their missing dependencies from the reader and controls in this directory.
sys.modules.update(sample=sys.modules['motions'],inspectglb=sys.modules['scene'],metrics=sys.modules['motions'])
sys.modules['refs.inspectglb']=sys.modules['scene']
import publish,quality,validate
from collections import defaultdict,Counter
flip=publish.flip
path='out/sw-own-street.glb'
def construct():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene;scene.render.fps=30;scene.frame_start=0;scene.frame_end=39
    ob=model.mesh(model.build(),'body')
    mesh=ob.data
    # Transfer the accepted split corners onto the welded source mesh.
    m=body.meshes['body']
    xyz=np.asarray([p.co[:] for p in mesh.vertices])@flip
    dists=((xyz[:,None,:]-m['P'][None,:,:])**2).sum(2)
    idx=dists.argmin(0)
    assert dists.min(0).max()<1e-10 and len(np.unique(idx))==len(xyz)
    faces=idx[m['F']]; mesh.clear_geometry()
    mesh.from_pydata((xyz@flip).tolist(),[],faces.tolist());mesh.update()
    for p in mesh.polygons:p.use_smooth=True
    uv=mesh.uv_layers.new()
    tex=m['U'][m['F']].copy();tex[:,:,1]=1-tex[:,:,1]
    uv.data.foreach_set('uv',tex.astype('f').ravel())
    for k in bones:
        if k not in ob.vertex_groups:ob.vertex_groups.new(name=k)
    for j,i in enumerate(idx):
        for k,w in zip(body.joints,m['W'][j]):
            if w>0:ob.vertex_groups[k].add([int(i)],float(w),'REPLACE')
    open('tmp/field.jpg','wb').write(body.image)
    img=bpy.data.images.load(os.path.abspath('tmp/field.jpg'));img.pack()
    mat=bpy.data.materials.new('Porcelain');mat.use_nodes=True
    nodes=mat.node_tree.nodes;nodes.clear()
    tex=nodes.new('ShaderNodeTexImage');tex.image=img
    em=nodes.new('ShaderNodeEmission');output=nodes.new('ShaderNodeOutputMaterial')
    mat.node_tree.links.new(tex.outputs[0],em.inputs[0]);mat.node_tree.links.new(em.outputs[0],output.inputs[0])
    ob.data.materials.append(mat)
    arm=bpy.data.objects.new('sw-human',bpy.data.armatures.new('sw-human'))
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active=arm
    arm.select_set(True);ob.select_set(False)
    bpy.ops.object.mode_set(mode='EDIT')
    for name,(parent,head,tail) in bones.items():
        b=arm.data.edit_bones.new(name)
        b.head=flip@head;b.tail=flip@tail
        if name not in CLOTH:b.align_roll(Vector(flip@rest[name][1][:,1]))
        else:b.roll=0.
        if parent:b.parent=arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    ob.parent=arm
    ob.modifiers.new('sw-human','ARMATURE').object=arm
    bpy.context.view_layer.update()
    return arm
def bake(arm):
    g=copy.deepcopy(source.g)
    g['meshes']=g['meshes'][:1];g['accessors']=g['accessors'][:7];g['bufferViews']=g['bufferViews'][:8]
    g['animations']=[]
    # Locate the cloth by name. Replace the removed sword node with cape1.
    ns=g['nodes'];ns[30]['children'].remove(29)
    ns[29]=ns[31];del ns[31]
    change=lambda i:29 if i==31 else i-1 if i>31 else i
    for node in ns:
        if 'children' in node:node['children']=list(map(change,node['children']))
    skin=g['skins'][0];skin['joints']=list(map(change,skin['joints']))
    ids={node['name']:i for i,node in enumerate(ns)}
    last=g['bufferViews'][-1]
    buf=bytearray(source.bin[:last['byteOffset']+last['byteLength']])
    def access(a,kind):
        q=np.asarray(a,dtype='<f4')
        buf.extend(b'\0'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=q.nbytes))
        buf.extend(q.tobytes())
        info=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(q),componentType=5126)
        if kind=='SCALAR': info.update(min=[float(q.min())],max=[float(q.max())])
        g['accessors'].append(info)
        return len(g['accessors'])-1
    R={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
    print('rest matrices, max discrepancy',max(np.abs(R[n]-flip@source.B[n]).max() for n in bones))
    arm.animation_data_create()
    for name in DUR:
        ts=stations(name)
        poses=[evaluate(name,t) for t in ts]
        print('baking',name,len(ts),'IK residual',max(max(f.errors.values()) for f in poses))
        action=bpy.data.actions.new(name);action.use_fake_user=True
        arm.animation_data.action=action
        anim=dict(name=name,channels=[],samplers=[])
        g['animations'].append(anim)
        time=access(ts,'SCALAR')
        def channel(k,path,values):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[k],path=path)))
            anim['samplers'].append(dict(input=time,output=access(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        for n,(parent,head,_) in bones.items():
            pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
            node=ns[ids[n]];x,y,z,w=node.get('rotation',[0,0,0,1])
            basis=Quaternion((w,x,y,z))
            qprev=None;rotations=[];locations=[]
            for index,(t,p) in enumerate(zip(ts,poses)):
                rel=(p.rot(parent).T if parent else I)@p.rot(n)
                B=source.B[n];q=basis@Matrix(B.T@rel@B).to_quaternion()
                if n in ('root','fingersR','fingersL','back','belt','toeL','toeR','gripL'):q=basis.copy()
                if index in (0,len(ts)-1):
                    ref=source.clips['heavy'][1] if n in CLOTH else body.clips['ready'][1]
                    vals=ref.get((n,'rotation'))
                    if vals is None:q=basis.copy()
                    else:
                        x,y,z,w=vals[0];q=Quaternion((w,x,y,z))
                if qprev and q.dot(qprev)<0:q.negate()
                qprev=q
                rotations.append([q.x,q.y,q.z,q.w])
                pb.rotation_quaternion=Matrix(R[n].T@flip@rel@flip@R[n]).to_quaternion()
                pb.keyframe_insert('rotation_quaternion',frame=float(t*30),group=n)
                if n=='hips':
                    loc=R[n].T@flip@(p.pos(n)-head)
                    pb.location=loc
                    pb.keyframe_insert('location',frame=float(t*30),group=n)
                    a=Vector(node['translation'])+basis@Vector(B.T@(p.pos(n)-head))
                    if index in (0,len(ts)-1):a=body.clips['ready'][1]['hips','translation'][0]
                    locations.append(list(a))
            channel(n,'rotation',rotations)
            if locations:channel(n,'translation',locations)
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for kp in fc.keyframe_points:kp.interpolation='LINEAR'
        arm.animation_data.action=None
    arm.animation_data.action=bpy.data.actions[IRON]
    bpy.context.scene.frame_set(0)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/motion.blend'),compress=True)
    publish.pack(g,buf,path)

def verify():
    gl=File(path)
    m=gl.meshes['body'];F=m['F'].tolist()
    tags=np.array(gl.joints)[m['W'][m['F']].mean(1).argmax(1)]
    report={}
    for name,(ts,data) in gl.clips.items():
        crit=defaultdict(list)
        times=np.unique(np.round(np.r_[ts,(ts[1:]+ts[:-1])/2],7))
        def hit(key):crit[key].append(float(t))
        def tree(V,F):return BVHTree.FromPolygons(V.tolist(),F,all_triangles=True)
        bends=[];low=100
        for t in times:
            f=gl.pose(name,t)
            va=gl.skin(f)
            low=min(low,va[:,2].min())
            ta=tree(va,F)
            bends.append([validate.bend(f,x+k,y+k) for x,y in [('leg','shin'),('arm','fore')] for k in sides])
            for vb,prop in weapon(name,t,f):
                tb=tree(vb,prop['F'].tolist())
                tests=ta.overlap(tb)
                for tag in set(tags[i] for i,j in tests):
                    if tag not in ('fingersR','handR'):hit('weapon-'+tag)
                far=[(i,j) for i,j in tests if norm(prop['P'][prop['F'][j]].mean(0))>.078]
                for tag in set(tags[i] for i,j in far):
                    if tag not in ['handR','fingersR']:hit('far-'+tag)
            for k in CLOTH:
                pos=f.pos(k);d=f.rot(k)@(bones[k][2]-bones[k][1])
                q,_,i,dist=ta.ray_cast(Vector(pos),Vector(d),float(norm(d)))
                if i is not None:hit(k+'-'+tags[i])
            for k in ['L','R']:
                # Additional checks for the free fist, forearm and elbows.
                test=tags.copy()
                inside=np.isin(test,['hand'+k,'fingers'+k,'fore'+k])
                sub=tree(va,m['F'][inside].tolist())
                others=~np.isin(test,['hand'+k,'fingers'+k,'fore'+k,'arm'+k,'shoulder'+k])
                touch=sub.overlap(tree(va,m['F'][others].tolist()))
                for a,b in {(tags[inside][i],tags[others][j]) for i,j in touch}:
                    if k=='L' and b.endswith('R'):continue
                    if a.startswith(('hand','fingers')) and b.startswith(('hand','fingers')):hit('joined fists')
                    else:hit(a+'-'+b)
        print(name,'samples',len(times),'floor',round(float(low),6),'bend',np.round(np.min(bends,0),2),np.round(np.max(bends,0),2))
        for label,when in crit.items():
            blocks=np.split(when,np.flatnonzero(np.diff(when)>.009)+1)
            print(label,len(when),[(round(b[0].item(),4),round(b[-1].item(),4)) for b in blocks])
        report[name]=dict(contacts=crit,frames=len(times))
    json.dump(report,open('tmp/contact.json','w'))
if __name__=='__main__':
    os.makedirs('tmp',exist_ok=True);os.makedirs('out',exist_ok=True)
    bake(construct())
    verify()
    if os.path.isfile('review.py'):
        subprocess.run(['python3','-B','review.py'],check=True)
