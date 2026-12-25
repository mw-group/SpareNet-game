"""Rebuild with python3 make.py, or run node blender.mjs make.py followed by python3 sheet.py.
Optional Blender arguments --check (existing GLB), --probe (raw poses), --viewport (Workbench).
"""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
os.chdir(sys.path[0])
os.makedirs('out',exist_ok=True)
os.makedirs('tmp',exist_ok=True)
if __name__=='__main__' and 'bpy' not in sys.modules:
    import importlib.util
    if importlib.util.find_spec('bpy') is None:
        import subprocess
        subprocess.run(['node','blender.mjs','make.py'],check=True)
        subprocess.run([sys.executable,'sheet.py'],check=True)
        sys.exit(0)
if __name__=='__main__' and '--viewport' in sys.argv:
    import viewport
    viewport.render()
    sys.exit(0)
import bpy
from motion import *
from mathutils.bvhtree import BVHTree
from mathutils import Vector,Matrix,Quaternion
gl=loadfile()
import validate
from publish import pack,flip
def check(g,each):
    body,weapon=g.meshes
    tags=np.array(list(bones))[body['W'][body['F']].mean(1).argmax(1)]
    G,Q=rest['gripR']
    blade=((weapon['P'][weapon['F']].mean(1)-G)@Q[:,0])>.072
    result={}
    for name,ts,fs in each:
        hits={}; bodyhits={};swordhits={}
        for t,f in zip(ts,fs):
            for j in cloth:
                if j not in f.d:f.attached(j)
            a,b=(BVHTree.FromPolygons(points(m,f).tolist(),m['F'].tolist(),all_triangles=True) for m in (body,weapon))
            for i,j in a.overlap(b):
                k=str(tags[i])
                if k in ('handR','fingersR') and not blade[j]:continue
                hits.setdefault(('blade ' if blade[j] else 'guard ')+k,set()).add(t)
                if blade[j]:swordhits.setdefault(k,set()).add(t)
            if '--probe' in sys.argv:
                for i,j in a.overlap(a):
                    if i>=j:continue
                    x,y=sorted([str(tags[i]),str(tags[j])])
                    if x==y or bones[x][0]==y or bones[y][0]==x or x[-1]==y[-1] and x[-1] in 'RL' and (x.startswith(('arm','fore','fingers','hand','shoulder'))==y.startswith(('arm','fore','fingers','hand','shoulder'))):continue
                    bodyhits.setdefault((x,y),set()).add(t)
        result[name]=swordhits
        for d in [hits,bodyhits]:
            print(name,[(k,round(float(min(a)),2),round(float(max(a)),2),len(a)) for k,a in d.items()])
    return result
def probe():
    import model
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for i,(b,n) in enumerate([(model.build,'body'),(model.steel,'sword')]):
        ob=model.mesh(b(),n);p=np.array([a.co[:] for a in ob.data.vertices])*[-1,-1,1]
        print(n,len(p),'rest delta',max(min(norms) for norms in np.linalg.norm(p[:,None,:]-gl.meshes[i]['P'],axis=2)))
    check(gl,((n,np.arange(0,m+.1,.5),[pose(n,t) for t in np.arange(0,m+.1,.5)]) for n,m in lengths.items()))
if __name__=='__main__' and '--probe' in sys.argv:probe()
from drape import samples,drape
import model
from copy import deepcopy
OUT='out/sw-moves-more.glb'
def imported_mesh(g):
    objs=[]
    open('tmp/field.jpg','wb').write(g.image)
    img=bpy.data.images.load(os.path.abspath('tmp/field.jpg'));img.pack()
    mat=bpy.data.materials.new('Porcelain');mat.use_nodes=True
    nodes=mat.node_tree.nodes
    tex=nodes.new('ShaderNodeTexImage');tex.image=img
    mat.node_tree.links.new(tex.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
    for src,n,m in zip((model.build,model.steel),('body','sword'),g.meshes):
        ob=model.mesh(src(),n);mesh=ob.data
        # Preserve the approved triangulation and exact corner UVs across the seam splits.
        index={tuple(v.co):v.index for v in mesh.vertices}
        back=np.array([index[tuple(flip@p)] for p in m['P']])
        co=[v.co[:] for v in mesh.vertices]
        assert len(set(back))==len(co)
        mesh.clear_geometry()
        mesh.from_pydata(co,[],back[m['F']].tolist())
        for i,nm in enumerate(bones):
            if nm not in ob.vertex_groups:ob.vertex_groups.new(name=nm)
            w=m['W'][:,i]
            for a in np.where(w>0)[0]:ob.vertex_groups[nm].add([int(back[a])],float(w[a]),'REPLACE')
        uv=m['U'][m['F']].copy();uv[:,:,1]=1-uv[:,:,1]
        mesh.uv_layers.new().data.foreach_set('uv',uv.astype('f').ravel())
        for face in mesh.polygons:face.use_smooth=True
        mesh.materials.append(mat);mesh.update()
        objs.append(ob)
    objs[1]['mass_kg']=1.2
    return objs
def rig_scene(g):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    objects=imported_mesh(g)
    bpy.ops.object.select_all(action='DESELECT')
    arm=bpy.data.objects.new('sw-human',bpy.data.armatures.new('sw-human'))
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active=arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for name,(parent,head,tail) in bones.items():
        b=arm.data.edit_bones.new(name)
        b.head=flip@head;b.tail=flip@tail
        if name in cloth:b.roll=0.
        else:b.align_roll(Vector(flip@rest[name][1][:,1]))
        if parent:b.parent=arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    for ob in objects:
        ob.parent=arm
        ob.modifiers.new('sw-human','ARMATURE').object=arm
    bpy.context.scene.render.fps=30
    bpy.context.scene.frame_start=0
    bpy.context.scene.frame_end=78
    bpy.context.view_layer.update()
    return arm
def quat(a):
    return Quaternion((a[3],a[0],a[1],a[2]))
def xyzw(q):return [q.x,q.y,q.z,q.w]
def bake():
    arm=rig_scene(gl)
    R={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
    # Reuse the exact static binary payload, omitting every old sampler and track.
    g=deepcopy(gl.g)
    first=min(s['input'] for a in g.pop('animations') for s in a['samplers'])
    view=g['accessors'][first]['bufferView']
    buf=bytearray(gl.bin[:g['bufferViews'][view]['byteOffset']])
    g['accessors']=g['accessors'][:first];g['bufferViews']=g['bufferViews'][:view]
    ids=gl.ids.copy()
    def append(values):
        a=np.asarray(values,dtype='<f4')
        buf.extend(b'\0'*(-len(buf)%4))
        spec=dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes)
        buf.extend(a.tobytes());return spec
    def access(values,kind):
        g['bufferViews'].append(append(values))
        a=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(values),componentType=5126)
        if kind=='SCALAR':a.update(min=[float(np.float32(min(values)))],max=[float(np.float32(max(values)))])
        g['accessors'].append(a);return len(g['accessors'])-1
    skin=g['skins'][0]
    acc=g['accessors'][skin['inverseBindMatrices']]
    binds=list(gl.arr(skin['inverseBindMatrices']))
    conv=Matrix(((1,0,0,0),(0,0,1,0),(0,-1,0,0),(0,0,0,1)))
    for n in cloth:
        b=arm.data.bones[n];local=b.parent.matrix_local.inverted()@b.matrix_local
        ids[n]=len(g['nodes']);skin['joints'].append(ids[n])
        g['nodes'][ids[b.parent.name]].setdefault('children',[]).append(ids[n])
        g['nodes'].append(dict(name=n,translation=list(local.to_translation()),rotation=xyzw(local.to_quaternion())))
        binds.append(np.array((conv@b.matrix_local).inverted()).T.ravel())
    acc['count']=len(binds);g['bufferViews'][acc['bufferView']]=append(binds)
    g['animations']=[]
    arm.animation_data_create()
    ready=gl.clips['ready'][1]
    def endpoint(n,i):
        return i==0 and n in ('toss','take','push','dragged','sit-down') or i==-1 and n not in ('caught','climb','sit-down')
    prepared={};standard=None
    for name in lengths:
        ts=samples(name);fs=drape(name,ts,gl.meshes[0])
        if standard is None:standard=deepcopy(fs[0])
        for i in [0,-1]:
            if endpoint(name,i):
                target=standard
            elif name=='climb-off' and i==0:target=prepared['climb'][1][0]
            else:continue
            for j in cloth:
                dif=fs[i].rot(j).T@target.rot(j)
                corr=Matrix(dif).to_quaternion()
                for t,f in zip(ts,fs):
                    u=ease(abs(ts[i]-t),4,0)
                    if u:f.attached(j,f.rot(j)@np.array(Quaternion().slerp(corr,u).to_matrix()))
            fs[i]=deepcopy(target)
        prepared[name]=(ts,fs)
    for name,(ts,fs) in prepared.items():
        act=bpy.data.actions.new(name);act.use_fake_user=True
        arm.animation_data.action=act
        anim=dict(name=name,channels=[],samplers=[]);g['animations'].append(anim)
        time=access(ts/30,'SCALAR')
        def channel(n,path,values):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=path)))
            anim['samplers'].append(dict(input=time,output=access(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        for n,(parent,_,_) in bones.items():
            pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
            node=g['nodes'][ids[n]]
            basis=quat(node.get('rotation',[0,0,0,1])).normalized()
            qprev=None;rotations=[];locations=[]
            def joint(f):
                if not parent:return Quaternion()
                return Matrix(R[n].T@flip@f.rot(parent).T@f.rot(n)@flip@R[n]).to_quaternion()
            for i,(t,p) in enumerate(zip(ts,fs)):
                q=joint(p)
                # Equal one-sided local angular and translational derivatives.
                seam=name in ('climb','caught') and i in (1,len(ts)-2)
                if seam:
                    q0=joint(fs[0])
                    dq=q0.rotation_difference(joint(fs[1])).slerp(joint(fs[-2]).rotation_difference(q0),.5)
                    q=q0@(dq if i==1 else dq.inverted())
                if qprev and q.dot(qprev)<0:q.negate()
                qprev=q
                pb.rotation_quaternion=q;pb.keyframe_insert('rotation_quaternion',frame=float(t),group=n)
                qnode=(basis@q).normalized()
                exact=(i==0 and endpoint(name,0)) or (i==len(ts)-1 and endpoint(name,-1))
                if exact and n not in cloth:
                    key=ids[n],'rotation'
                    orig=ready[key][0] if key in ready else node.get('rotation',[0,0,0,1])
                    raw=np.array(orig)
                    if np.dot(raw,xyzw(qnode))<0:raw=-raw
                    rotations.append(raw)
                else:rotations.append(xyzw(qnode))
                if n=='hips':
                    loc=R[n].T@flip@(p.pos(n)-rest[n][0])
                    if seam:
                        delta=(fs[1].pos(n)-fs[-2].pos(n))*.5
                        loc=R[n].T@flip@(fs[0].pos(n)-rest[n][0]+delta*(1 if i==1 else -1))
                    pb.location=loc;pb.keyframe_insert('location',frame=float(t),group=n)
                    locations.append(ready[ids[n],'translation'][0] if exact else list(Vector(node['translation'])+basis@Vector(loc)))
            channel(n,'rotation',rotations)
            if locations:channel(n,'translation',locations)
        for layer in act.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for kp in fc.keyframe_points:kp.interpolation='LINEAR'
        print('baked',name,act.frame_range[:],len(ts))
        arm.animation_data.action=None
    arm.animation_data.action=bpy.data.actions['toss']
    bpy.context.scene.frame_set(0)
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/motion.blend'))
    pack(g,buf,OUT)
def audit():
    import verify
    g=verify.gl
    assert g.image==gl.image
    assert g.g['meshes']==gl.g['meshes']
    assert len(g.joints)==len(bones)==32
    assert set(g.clips)==set(lengths)
    assert g.nodes[:len(gl.nodes)]==gl.nodes or all({k:v for k,v in a.items() if k!='children'}=={k:v for k,v in b.items() if k!='children'} for a,b in zip(g.nodes,gl.nodes))
    assert all(np.array_equal(g.bind[j],gl.bind[j]) for j in gl.joints)
    for a in g.g['animations']:
        assert all(s['interpolation']=='LINEAR' for s in a['samplers'])
        assert len(a['channels'])==len(bones)+1
    for name,(ts,_) in g.clips.items():
        assert abs(ts[-1]-lengths[name])<1e-4
    idxs=g.meshes[0]['F']
    labels=np.array(list(bones))[g.meshes[0]['W'][idxs].mean(1).argmax(1)]
    def allframes():
        for n,(ts,d) in g.clips.items():
            ts=np.unique(np.r_[ts,(ts[1:]+ts[:-1])*.5])
            fs=[g.pose(n,t) for t in ts]
            yield n,ts,fs
    hits=check(g,allframes())
    clothhits={}
    for n,(ts,d) in g.clips.items():
        for t in np.unique(np.r_[ts,(ts[1:]+ts[:-1])*.5]):
            f=g.pose(n,t)
            a=BVHTree.FromPolygons(points(g.meshes[0],f).tolist(),idxs.tolist(),all_triangles=True)
            for j in cloth:
                v1=f.pos(j);vec=f.rot(j)@(bones[j][2]-bones[j][1])
                hit,_,ix,depth=a.ray_cast(Vector(v1),Vector(unit(vec)),norm(vec))
                if hit is not None:clothhits.setdefault((n,j,str(labels[ix])),[]).append([float(t),float(depth)])
    print('cloth intersections',[(k,len(a),round(min(a)[0],2),round(max(a)[0],2),round(min(p[1] for p in a),3)) for k,a in clothhits.items()])
    print('blade intersections',hits)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=os.path.abspath(OUT))
    arm=bpy.data.objects['sw-human']
    print('reimport',[(a.name,a.frame_range[:]) for a in bpy.data.actions],len(arm.data.bones))
    assert len(bpy.data.actions)==10 and len(arm.data.bones)==32
    verify.report(hits,clothhits)
if __name__=='__main__' and '--probe' not in sys.argv:
    if '--check' not in sys.argv:bake()
    audit()
