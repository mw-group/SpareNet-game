"""Rebuild in Blender 5.1 with node blender.mjs make.py
Run python3 sheet.py after the build to proof the actual GLB in the game palette.
"""
import os,sys,struct,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Matrix,Quaternion,Vector
from mathutils.bvhtree import BVHTree
from motion import *
from atlas import unwrap
from ink import bake
from collections import Counter
D=np.diag([1.,1.,-1.])
def source(path):
    image=bpy.data.images.load(os.path.abspath(path))
    w,h=image.size
    p=np.empty(w*h*4,'f')
    image.pixels.foreach_get(p)
    img=p.reshape(h,w,4)[::-1,:,:3]@V(.299,.587,.114)*255
    bpy.data.images.remove(image)
    return img
def material(canvas):
    img=bpy.data.images.new('Ash and vellum',width=1024,height=1024,alpha=False)
    pix=np.ones((1024,1024,4),'f');pix[:,:,:3]=canvas[::-1]/255
    img.pixels.foreach_set(pix.ravel())
    img.file_format='JPEG'
    img.filepath_raw=os.path.abspath('tmp/linked.jpg')
    img.save(quality=98)
    img=bpy.data.images.load(img.filepath_raw)
    mat=bpy.data.materials.new('Ash and vellum')
    mat.use_nodes=True;nodes=mat.node_tree.nodes
    im=nodes.new('ShaderNodeTexImage');im.image=img;im.location=(-560,210)
    mat.node_tree.links.new(im.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
    nodes.active=im
    return mat
def create(m,mat):
    me=bpy.data.meshes.new(m.name)
    me.from_pydata((m.v@D).tolist(),[],m.F[:,::-1].tolist())
    me.update()
    ob=bpy.data.objects.new(m.name,me);bpy.context.collection.objects.link(ob)
    uv=me.uv_layers.new(name='Ink')
    coords=m.uv[:,::-1].copy();coords[:,:,1]=1-coords[:,:,1]
    uv.data.foreach_set('uv',coords.astype('f').ravel())
    for e in me.edges:e.use_seam=tuple(sorted(e.vertices)) in m.seams
    for p in me.polygons:p.use_smooth=True
    for n in bones:ob.vertex_groups.new(name=n)
    for j,w in enumerate(m.w):
        assert len(w)<=4
        for n,r in w.items():ob.vertex_groups[n].add([j],r,'REPLACE')
    me.materials.append(mat)
    return ob
def rig(obs):
    arm=bpy.data.objects.new('sw-linked',bpy.data.armatures.new('sw-linked'))
    bpy.context.collection.objects.link(arm);bpy.context.view_layer.objects.active=arm
    arm.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
    for n,(parent,head,tail) in bones.items():
        b=arm.data.edit_bones.new(n);b.head=D@head;b.tail=D@tail
        b.align_roll(Vector((0,0,1) if n=='root' else (0,-1,0)))
        if parent:b.parent=arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    for ob in obs:
        ob.parent=arm;ob.modifiers.new('sw-linked','ARMATURE').object=arm
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=os.path.abspath('tmp/base.glb'),export_format='GLB',export_animations=False,export_yup=True,export_image_format='JPEG',export_jpeg_quality=98,export_skins=True,export_attributes=False,export_normals=True,export_texcoords=True,export_all_influences=False,export_rest_position_armature=True)
    return arm
def loadbase():
    d=open('tmp/base.glb','rb').read();n=struct.unpack_from('<I',d,12)[0]
    return json.loads(d[20:20+n]),bytearray(d[n+28:])
def pack(g,buf):
    g['buffers'][0]['byteLength']=len(buf)
    s=json.dumps(g,separators=(',',':')).encode('utf8')
    s+=b' '*(-len(s)%4);buf+=b'\0'*(-len(buf)%4)
    with open('out/sw-linked.glb','wb') as fp:
        fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
def bake_actions(arm):
    g,buf=loadbase()
    assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
    print('exported',g['materials'],len(g['skins']),'skins',len(g['nodes']),'nodes')
    # Interoperability with ordinary glTF viewers in addition to the game's unlit pass.
    for mat in g['materials']:
        mat['pbrMetallicRoughness']['roughnessFactor']=1
        mat['extensions']={'KHR_materials_unlit':{}}
        mat['doubleSided']=False
    g['extensionsUsed']=sorted(set(g.get('extensionsUsed',[]))|{'KHR_materials_unlit'})
    ids={n['name']:i for i,n in enumerate(g['nodes'])}
    g['animations']=[]
    def access(a,kind):
        v=np.asarray(a,dtype='<f4')
        buf.extend(b'\0'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=v.nbytes))
        buf.extend(v.tobytes())
        spec=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(v),componentType=5126)
        if kind=='SCALAR':spec.update(min=[float(v.min())],max=[float(v.max())])
        g['accessors'].append(spec)
        return len(g['accessors'])-1
    R={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
    arm.animation_data_create()
    for name,length in [('hangs',150),('reaches',60)]:
        a=bpy.data.actions.new(name);a.use_fake_user=True
        arm.animation_data.action=a
        times=np.arange(length+1,dtype=float)
        anim=dict(name=name,channels=[],samplers=[])
        g['animations'].append(anim)
        source=access(times/30,'SCALAR')
        def channel(n,path,values):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=path)))
            anim['samplers'].append(dict(input=source,output=access(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        poses=[pose(name,t) for t in times]
        for n,(parent,start,_) in bones.items():
            pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
            node=g['nodes'][ids[n]]
            x,y,z,w=node.get('rotation',[0,0,0,1])
            basis=Quaternion((w,x,y,z))
            ofs=Vector(node.get('translation',(0,0,0)))
            qprev=None;rotations=[];locations=[]
            def delta(f):
                p,r=f[n];pp,pr=f[parent] if parent else (O,I)
                v0=bones[parent][1] if parent else O
                L=R[n].T@D
                loc=L@(pr.T@(p-pp)-(start-v0))
                q=Matrix(L@pr.T@r@L.T).to_quaternion()
                if n=='root':q=Quaternion()
                return q,loc
            curves=[delta(f) for f in poses]
            # Match endpoint tangents in local space exactly, including the lagging hands.
            q0,l0=curves[0]
            dq=q0.rotation_difference(curves[1][0]).slerp(curves[-2][0].rotation_difference(q0),.5)
            dl=(curves[1][1]-curves[-2][1])*.5
            curves[1]=q0@dq,l0+dl;curves[-2]=q0@dq.inverted(),l0-dl
            curves[-1]=curves[0]
            for t,(q,loc) in zip(times,curves):
                if qprev and q.dot(qprev)<0:q.negate()
                qprev=q
                pb.rotation_quaternion=q;pb.location=loc
                pb.keyframe_insert('rotation_quaternion',frame=float(t),group=n)
                pb.keyframe_insert('location',frame=float(t),group=n)
                qnode=(basis@q).normalized()
                rotations.append([qnode.x,qnode.y,qnode.z,qnode.w])
                locations.append(list(ofs+basis@Vector(loc)))
            channel(n,'rotation',rotations);channel(n,'translation',locations)
        for layer in a.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for kp in fc.keyframe_points:kp.interpolation='LINEAR'
        print('baked',name,a.frame_range[:])
        arm.animation_data.action=None
    for b in arm.pose.bones:b.matrix_basis=Matrix.Identity(4)
    bpy.context.scene.frame_set(0)
    pack(g,buf)
    bpy.context.preferences.filepaths.save_version=0
    if hasattr(bpy.context.preferences.filepaths,'file_preview_type'):
        bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/linked.blend'))
def validate(ms):
    allfaces=np.vstack((ms[0].F,ms[1].F+len(ms[0].v)))
    tags=np.concatenate([m.T for m in ms])
    uv=np.vstack([m.uv for m in ms]).reshape(-1,2)
    tr=BVHTree.FromPolygons(np.column_stack((uv,np.zeros(len(uv)))).tolist(),np.arange(len(uv)).reshape(-1,3).tolist(),all_triangles=True)
    hits=[(i,j) for i,j in tr.overlap(tr) if i<j and not set(allfaces[i])&set(allfaces[j])]
    print('UV crosses',len(hits),hits[:3])
    for k,frames in [('rest',[0]),('gather',[0]),('full',[0]),('release',[0]),('forward',[0]),('hangs',range(150)),('reaches',range(60))]:
        fs=ms[0].F if k=='release' else allfaces
        pairs=Counter();extrema=[];near=set()
        for t in frames:
            p=pose(k,t)
            v=np.vstack([deform(m,p) for m in (ms[:1] if k=='release' else ms)])
            extrema.append(v.max(0))
            tree=BVHTree.FromPolygons(v.tolist(),fs.tolist(),all_triangles=True)
            for i,j in tree.overlap(tree):
                if i<j and not set(fs[i])&set(fs[j]):pairs[str(tags[i]),str(tags[j])]+=1
            if t==0:
                fn=np.cross(v[fs[:,1]]-v[fs[:,0]],v[fs[:,2]]-v[fs[:,0]])
                vn=np.zeros_like(v);adj=[set() for a in v]
                for j in fs.T:np.add.at(vn,j,fn)
                for f in fs:
                    for j in f:adj[j].update(f)
                for j,pt in enumerate(v):
                    for _,n,i,d in tree.find_nearest_range(Vector(pt),.006):
                        if not set(fs[i])&adj[j] and unit(vn[j])@np.array(n)>.65:near.add((j,i))
        print('CHECK',k,'crossings',pairs.most_common(6),'close',len(near),list(near)[:4],'length',np.min(extrema,0)[2],np.max(extrema,0)[2],flush=True)
def gallery(obs,ms):
    # One unlit Workbench render of all elevations, poses and action samples.
    scene=bpy.context.scene
    for ob in obs:ob.hide_render=True
    def place(which,angle,x,z,scale=1.0):
        for j,(ob,m) in enumerate(zip(obs,ms)):
            if which=='release' and j:continue
            data=ob.data.copy()
            o=bpy.data.objects.new('proof',data);scene.collection.objects.link(o)
            P=m.v if which=='rest' else deform(m,pose(*which) if type(which)==tuple else pose(which))
            data.vertices.foreach_set('co',(P@D).astype('f').ravel());data.update()
            o.location=(x,0,z);o.rotation_euler.z=-radians(angle);o.scale=(scale,)*3
    for j,ang in enumerate([0,45,90,135,180,225,270,315]):place('rest',ang,(j-3.5)*1.52,4.)
    for j in range(10):
        place(('hangs',15*j),0,-5.5+j*1.22,-4,.495)
        place(('reaches',6*j),35,-5.5+j*1.22,-8,.48)
    place('gather',96,-4.,-12)
    place('release',0,-1.2,-12)
    place('forward',90,.56,-12,.285)
    place('full',0,2,-12,.285)
    place('gather',158,4.4,-12)
    cd=bpy.data.cameras.new('Proof');cam=bpy.data.objects.new('Proof',cd)
    scene.collection.objects.link(cam);scene.camera=cam;cam.location=(0,-15,-5.2);cam.rotation_euler.x=pi/2
    cd.type='ORTHO';cd.ortho_scale=19.5
    scene.render.resolution_x=1600;scene.render.resolution_y=2480;scene.render.resolution_percentage=100
    scene.render.engine='BLENDER_WORKBENCH';scene.display.shading.light='FLAT'
    scene.display.shading.color_type='TEXTURE';scene.display.shading.show_specular_highlight=False
    scene.display.shading.show_cavity=False;scene.display.shading.show_shadows=False
    scene.view_settings.view_transform='Standard'
    scene.render.film_transparent=True
    scene.render.image_settings.file_format='PNG';scene.render.filepath=os.path.abspath('tmp/workbench.png')
    bpy.ops.render.render(write_still=True)
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene;scene.render.fps=30;scene.frame_start=0;scene.frame_end=150
    ms=unwrap(build())
    mat=material(bake(ms,[source('concept.png'),source('portrait.png')]))
    obs=[create(m,mat) for m in ms];arm=rig(obs)
    bake_actions(arm);validate(ms)
    gallery(obs,ms)
if __name__=='__main__':main()
