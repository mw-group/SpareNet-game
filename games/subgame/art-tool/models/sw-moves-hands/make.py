"""Run with node blender.mjs make.py. All paths relative to this job."""
import sys,os
sys.path[:0]=[os.getcwd(),os.path.abspath('refs')]
import bpy
from mathutils import Matrix,Quaternion,Vector
from gestures import *
import model
from copy import deepcopy
flip=np.diag([-1.,-1.,1.])
path='out/sw-moves-hands.glb'
# The model pipeline's original publish module has private dependencies.
# Use Blender's glTF bind frames for the exact accepted base and bake
# Blender actions and glTF LINEAR samplers from the same local keys.
def skeleton(src):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.render.fps=30;scene.frame_start=0;scene.frame_end=39
    objects=[model.mesh(model.build(),'body'),model.mesh(model.steel(),'sword')]
    bpy.ops.object.select_all(action='DESELECT')
    arm=bpy.data.objects.new('sw-human',bpy.data.armatures.new('sw-human'))
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active=arm;arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(parent,head,tail) in bones.items():
        b=arm.data.edit_bones.new(n)
        b.head=flip@head;b.tail=flip@tail
        if n in list(bones)[-4:]: b.roll=0
        else:b.align_roll(Vector(flip@rest[n][1][:,1]))
        if parent:b.parent=arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    with open('tmp/field.jpg','wb') as fp:fp.write(src.image)
    tex=bpy.data.images.load(os.path.abspath('tmp/field.jpg'))
    tex.pack()
    mat=bpy.data.materials.new('Porcelain');mat.use_nodes=True
    nodes=mat.node_tree.nodes
    im=nodes.new('ShaderNodeTexImage');im.image=tex
    mat.node_tree.links.new(im.outputs[0],nodes.get('Principled BSDF').inputs['Base Color'])
    for ob,m in zip(objects,src.meshes):
        # Reuse accepted triangulation, UVs, weights and texture without a new unwrap/bake.
        p=(m['P']@flip).astype('f')
        vs=np.array([ve.co[:] for ve in ob.data.vertices])
        dist=((vs[:,None,:]-p[None,:,:])**2).sum(2)
        remap=dist.argmin(0)
        assert np.sqrt(dist.min(0)).max()<1e-5
        original=ob.data
        me=bpy.data.meshes.new(ob.name+'.published')
        me.from_pydata(vs.tolist(),[],remap[m['F']].tolist())
        ob.data=me
        if not len(ob.vertex_groups):
            for n in bones:ob.vertex_groups.new(name=n)
        for j in range(len(vs)):
            w=m['W'][dist[j].argmin()]
            for i in np.nonzero(w)[0]:ob.vertex_groups[list(bones)[i]].add([j],w[i],'REPLACE')
        uv=me.uv_layers.new()
        coords=m['U'].copy();coords[:,:,1]=1-coords[:,:,1]
        uv.data.foreach_set('uv',coords.astype('f').ravel())
        ob.parent=arm;ob.modifiers.new('sw-human','ARMATURE').object=arm
        for poly in me.polygons:poly.use_smooth=True
        me.materials.append(mat)
        print('Accepted skin',ob.name,len(vs),len(me.polygons),'vertices, triangles')
    objects[1]['mass_kg']=1.2
    bpy.context.view_layer.update()
    return arm,mat

def pack(g,buf,path):
    g['buffers'][0]['byteLength']=len(buf)
    s=json.dumps(g,separators=(',',':')).encode('utf8')
    s+=b' '*(-len(s)%4)
    buf+=b'\0'*(-len(buf)%4)
    with open(path,'wb') as fp:
        fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf)

def publish(src,arm):
    g=deepcopy(src.g)
    g['animations']=[]
    buf=bytearray(src.bin[:g['bufferViews'][15]['byteOffset']])
    del g['bufferViews'][15:];del g['accessors'][13:]
    ids=src.ids
    def access(a,kind):
        vals=np.asarray(a,dtype='<f4')
        buf.extend(b'\0'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=vals.nbytes))
        buf.extend(vals.tobytes())
        spec=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(vals),componentType=5126)
        if kind=='SCALAR':spec.update(min=[float(vals.min())],max=[float(vals.max())])
        g['accessors'].append(spec)
        return len(g['accessors'])-1
    R={n:flip@np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
    for n in R:
        expected=C@np.linalg.inv(src.bind[ids[n]])[:3,:3]
        if np.max(abs(R[n]-expected))>1e-4:print('rest matrix difference',n,R[n],expected)
    arm.animation_data_create()
    start=src.pose('ready',0)
    for name,d in durations.items():
        a=bpy.data.actions.new(name)
        a.use_fake_user=True
        arm.animation_data.action=a
        important={'receive':[18.6],'kindle':[],'haul':[9.6,10.8,23.4,25.8]}[name]
        times=np.unique(np.r_[np.arange(0,d+.1,.25),important])
        anim=dict(name=name,channels=[],samplers=[])
        g['animations'].append(anim)
        source=access(times/30,'SCALAR')
        def channel(n,path,values):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=path)))
            anim['samplers'].append(dict(input=source,output=access(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        poses=[pose(name,t,start) for t in times]
        for n,(parent,_,_) in bones.items():
            pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
            node=g['nodes'][ids[n]]
            x,y,z,w=node.get('rotation',[0,0,0,1])
            basis=Quaternion((w,x,y,z))
            qprev=None;rotations=[];locations=[]
            for j,(t,p) in enumerate(zip(times,poses)):
                if p is start:
                    xyzw=src.clips['ready'][1][ids[n],'rotation'][0]
                    qnode=Quaternion(np.roll(xyzw,1))
                    q=basis.inverted()@qnode
                else:
                    rel=p.rot(parent).T@p.rot(n) if parent else I
                    q=Matrix(R[n].T@rel@R[n]).to_quaternion() if np.max(abs(rel-I))>1e-6 else Quaternion()
                    qnode=basis@q
                if qprev and q.dot(qprev)<0:q.negate();qnode.negate()
                qprev=q
                pb.rotation_quaternion=q
                pb.keyframe_insert('rotation_quaternion',frame=float(t),group=n)
                rotations.append([qnode.x,qnode.y,qnode.z,qnode.w])
                if n in ('hips','root'):
                    loc=R[n].T@(p.pos(n)-rest[n][0])
                    pb.location=loc
                    pb.keyframe_insert('location',frame=float(t),group=n)
                    locations.append(src.clips['ready'][1][ids[n],'translation'][0] if p is start else Vector(node.get('translation',(0,0,0)))+basis@Vector(loc))
            channel(n,'rotation',rotations)
            if locations:channel(n,'translation',locations)
        for layer in a.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for kp in fc.keyframe_points:kp.interpolation='LINEAR'
        print('baked',name,a.frame_range[:])
        arm.animation_data.action=None
    arm.animation_data.action=bpy.data.actions['receive']
    bpy.context.scene.frame_set(0)
    bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/motion.blend'))
    pack(g,buf,path)

def main():
    os.makedirs('tmp',exist_ok=True);os.makedirs('out',exist_ok=True)
    src=File('refs/sw-moves-walk.glb')
    arm,mat=skeleton(src)
    publish(src,arm)
    gl=File(path)
    from review import checks
    checks(gl,src)
    from render import film
    film(gl,mat)
if __name__=='__main__':main()
