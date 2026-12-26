"""Build with node blender.mjs make.py. Use -- draft to skip proofing and reports."""
import os,sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from controls import *
import bpy, bmesh, model, copy
from mathutils import Vector, Matrix, Quaternion
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
flip=np.diag([-1.,-1.,1.])

def armature():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=30
    scene.frame_start=0;scene.frame_end=90
    arm=bpy.data.objects.new('sw-human',bpy.data.armatures.new('sw-human'))
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active=arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(p,h,e) in bones.items():
        b=arm.data.edit_bones.new(n)
        b.head=flip@h;b.tail=flip@e
        if n in ('cape1','cape2','skirtF','skirtB'):b.roll=0
        else:b.align_roll(Vector(flip@rest[n][1][:,1]))
        if p:b.parent=arm.data.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    R={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
    print('Rest matrix differences',[(n,round(float(np.abs(flip@R[n]-pole.basis[n]).max()),5)) for n in R if np.abs(flip@R[n]-pole.basis[n]).max()>1e-5])
    return arm,R
def models(arm):
    # Regenerate the original continuous surface. Compare the vertex set with
    # the published bind mesh, and restore its triangulation, UV splits and JPEG.
    original=model.mesh(model.build(),'body')
    orig=original.data
    tree=KDTree(len(orig.vertices))
    for vtx in orig.vertices:tree.insert(vtx.co,vtx.index)
    tree.balance()
    beam=File('refs/sw-pole.glb')
    raw=File('refs/sw-body.glb')
    assert raw.image(0)==pole.image(0) and beam.image(0)==pole.image(1)
    for field in ('P','U','F','W','J'):assert np.array_equal(pole.meshes[0][field],raw.meshes[0][field])
    # Roll the iron crosspiece to the same register as pole-light1.
    G,Q=rest['gripR']
    coords=G+beam.arr(0)@np.array([Q[:,1],Q[:,0],-Q[:,2]])
    assert np.max(abs(pole.meshes[1]['P']-coords))<.000002
    assert np.array_equal(beam.arr(2),pole.meshes[1]['U'])
    assert np.array_equal(beam.arr(3).ravel(),pole.meshes[1]['F'].ravel())
    for index,m in enumerate(pole.meshes):
        name=['body','sw-pole'][index]
        verts=m['P']@flip
        indices=m['F']
        if index==0:
            found=[tree.find(x) for x in verts]
            print('Reconstructed surface max difference',max(k[2] for k in found))
            assert max(k[2] for k in found)<.00002
            lookup=np.array([k[1] for k in found])
            verts=np.array([q.co[:] for q in orig.vertices])
            indices=lookup[indices]
        me=bpy.data.meshes.new(name)
        me.from_pydata(verts.tolist(),[],indices.tolist())
        me.update()
        ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob)
        uv=me.uv_layers.new()
        uv.data.foreach_set('uv',np.ascontiguousarray((m['U'][m['F']]*[1,-1]+[0,1]).ravel(),dtype='f'))
        if index==0:
            for g in original.vertex_groups:ob.vertex_groups.new(name=g.name)
            for pt in orig.vertices:
                for g in pt.groups:ob.vertex_groups[g.group].add([pt.index],g.weight,'REPLACE')
            bpy.data.objects.remove(original,do_unlink=True)
            ob.name=name
        else:
            ob.vertex_groups.new(name='gripR').add(list(range(len(verts))),1,'REPLACE')
        for poly in me.polygons:poly.use_smooth=True
        ob.parent=arm
        ob.modifiers.new('sw-human','ARMATURE').object=arm
        imagefile=os.path.abspath('tmp/'+name+'.jpg')
        open(imagefile,'wb').write(pole.image(index))
        img=bpy.data.images.load(imagefile);img.pack()
        mat=bpy.data.materials.new(pole.g['materials'][index]['name'])
        if mat.node_tree is None:mat.use_nodes=True
        nodes=mat.node_tree.nodes;links=mat.node_tree.links
        tex=nodes.new('ShaderNodeTexImage');tex.image=img
        emit=nodes.new('ShaderNodeEmission')
        links.new(tex.outputs['Color'],emit.inputs['Color'])
        links.new(emit.outputs[0],nodes.get('Material Output').inputs['Surface'])
        me.materials.append(mat)
        print(name,me.name,len(me.polygons),img.size[:])
    bpy.context.view_layer.objects.active=arm
    bpy.context.view_layer.update()

def pack(g,buf,path):
    g['buffers'][0]['byteLength']=len(buf)
    s=json.dumps(g,separators=(',',':')).encode('utf8')
    s+=b' '*(-len(s)%4);buf+=b'\0'*(-len(buf)%4)
    with open(path,'wb') as fp:
        fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
def qvec(q):return np.array([q.x,q.y,q.z,q.w])
def quat(v):return Quaternion((v[3],v[0],v[1],v[2]))
def linear_curve(bag,dp,d,keyframes,values):
    fc=bag.fcurves.new(dp,index=d)
    fc.keyframe_points.add(len(keyframes))
    fc.keyframe_points.foreach_set('co',np.column_stack((keyframes,values)).astype('f').ravel())
    for point in fc.keyframe_points:point.interpolation='LINEAR'
    fc.update()
def bake(arm,R):
    # The accepted static buffer is immutable. Replace all action accessors and
    # their backing storage. This keeps the original bind matrices bit-exact.
    g=copy.deepcopy(pole.g)
    offset=g['bufferViews'][15]['byteOffset']
    buf=bytearray(pole.bin[:offset])
    del g['bufferViews'][15:];del g['accessors'][13:]
    g['animations']=[]
    g['asset']['generator']='Blender 5.1 / Hand scale locomotion'
    def access(a,kind):
        w=np.ascontiguousarray(a,dtype='<f4')
        buf.extend(b'\0'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=w.nbytes))
        buf.extend(w.tobytes())
        spec=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(w),componentType=5126)
        if kind=='SCALAR':spec.update(min=[float(w.min())],max=[float(w.max())])
        g['accessors'].append(spec)
        return len(g['accessors'])-1
    first=pole.sample('pole-light1',0)
    arm.animation_data_create()
    for n in dur:
        name='pole-'+n
        times=keys(n)
        poses=[control(n,t) for t in times]
        for t,f in zip(times,poses):drape(n,t,f)
        a=bpy.data.actions.new(name)
        a.use_fake_user=True
        slot=a.slots.new('OBJECT',arm.name)
        bag=a.layers.new('Motion').strips.new(type='KEYFRAME').channelbag(slot,ensure=True)
        an=dict(name=name,channels=[],samplers=[])
        g['animations'].append(an)
        source=access(times/30,'SCALAR')
        def channel(nm,path,values):
            an['channels'].append(dict(sampler=len(an['samplers']),target=dict(node=pole.ids[nm],path=path)))
            an['samplers'].append(dict(input=source,output=access(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        for j,(p,*_) in bones.items():
            pb=arm.pose.bones[j]
            pb.rotation_mode='QUATERNION'
            ori,restpos=pole.local[j];base=quat(ori)
            # Resolve world IK frames through Blender bone rest axes as in publish.py.
            rotations=[]
            follow=n in speeds and (j=='hips' or j.startswith(('leg','shin','toe','foot')))
            if follow:
                rotations=steps.clips[n][1][j,'rotation'].copy()
            else:
                for f in poses:
                    k=f.rot(p).T@f.rot(j) if p else I
                    q=base@Matrix(R[j].T@flip@k@flip@R[j]).to_quaternion()
                    rotations.append(qvec(q.normalized()))
                rotations=np.array(rotations)
            if n in ('toss','ready'):
                rotations[0]=rotations[-1]=first[j,'rotation']
            if n!='toss':
                rotations[-1]=rotations[0]
                if not follow:
                    q0=quat(rotations[0])
                    diff=quat(rotations[-2]).rotation_difference(q0).slerp(q0.rotation_difference(quat(rotations[1])),.5)
                    rotations[1]=qvec(q0@diff);rotations[-2]=qvec(q0@diff.inverted())
            for i in range(1,len(times)):
                if rotations[i-1]@rotations[i]<0:rotations[i]*=-1
            qlocal=np.array([(base.inverted()@quat(q)).normalized()[:] for q in rotations])
            for d in range(4):linear_curve(bag,pb.path_from_id('rotation_quaternion'),d,times,qlocal[:,d])
            channel(j,'rotation',rotations)
            if j=='skirtF' and n in ('ready','toss'):
                channel(j,'translation',np.tile(first[j,'translation'],(len(times),1)))
            if j in ['hips','root']:
                loc=np.array([f.pos(j) for f in poses])
                if follow:loc=steps.clips[n][1][j,'translation'].copy()
                if j=='root':loc[:]=0
                if n in ('toss','ready') and j=='hips':loc[0]=loc[-1]=first[j,'translation']
                if n!='toss' and not follow:
                    loc[-1]=loc[0];delta=.5*(loc[1]-loc[-2])
                    loc[1]=loc[0]+delta;loc[-2]=loc[0]-delta
                local=(loc-restpos)@orient(ori)
                for d in range(3):linear_curve(bag,pb.path_from_id('location'),d,times,local[:,d])
                channel(j,'translation',loc)
        print('Baked',name,len(times),a.frame_range[:])
    arm.animation_data.action=bpy.data.actions['pole-ready']
    bpy.context.scene.frame_set(0)
    pack(g,buf,out_path)
    bpy.context.preferences.filepaths.save_version=0
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/locomotion.blend'))
if __name__=='__main__':
    if 'verify' not in sys.argv:
        arm,R=armature()
        models(arm)
        bake(arm,R)
        if 'draft' not in sys.argv:
            from studio import shoot
            shoot(arm)
    if 'draft' not in sys.argv:
        from checks import check
        check()

        if 'verify' not in sys.argv:
            import subprocess
            subprocess.run(['python3','dailies.py','sheet'],check=True)
