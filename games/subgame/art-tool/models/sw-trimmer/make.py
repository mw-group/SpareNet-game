"""Build with node blender.mjs make.py. Run python3 -B sheet.py for typesetting."""
import os,sys,struct,json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
os.chdir(os.path.dirname(os.path.abspath(__file__)))
import bpy,bmesh
from mathutils import Matrix,Quaternion,Vector
from mathutils.bvhtree import BVHTree
from form import *
from paint import paint
from testform import crossing
from pathlib import Path
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=30;sc.frame_start=0;sc.frame_end=48
sc.view_settings.view_transform='Standard'
flip=np.diag([-1.,-1.,1.])
def read_sample(base):
    im=bpy.data.images.load(os.path.abspath(base+'.png'))
    x=np.empty(im.size[0]*im.size[1]*4,'f')
    im.pixels.foreach_get(x)
    x=x.reshape(im.size[1],im.size[0],4)[::-1,:,:3]
    if x.mean()<.20:x=np.where(x>.0031308,1.055*np.maximum(x,0)**(1/2.4)-.055,12.92*x)
    result=(x@np.array([.299,.587,.114],np.float32))*255.
    print('source',base,result.shape,result.mean(),result.min(),result.max())
    return result
def ink(atlas):
    im=bpy.data.images.new('Trimmer',width=512,height=512,alpha=False)
    im.pixels.foreach_set(np.concatenate([np.tile(atlas[::-1,:,None]/255.,(1,1,3)),np.ones((512,512,1))],2).astype('f').ravel())
    im.filepath_raw=os.path.abspath('tmp/Trimmer.jpg')
    im.file_format='JPEG'
    im.save(quality=98)
    im.reload()
    m=bpy.data.materials.new('Foundry ink')
    m.use_nodes=True
    node=m.node_tree.nodes.new('ShaderNodeTexImage')
    node.image=im;node.location=(-530,270)
    m.node_tree.nodes.active=node
    m.node_tree.links.new(node.outputs['Color'],m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
    m.use_backface_culling=True
    return m
def body(P,F,UV,mat,name='body'):
    me=bpy.data.meshes.new(name)
    me.from_pydata(P.tolist(),[],F.tolist());me.update()
    ob=bpy.data.objects.new(name,me)
    bpy.context.collection.objects.link(ob)
    uv=me.uv_layers.new(name='Ink')
    tc=UV.reshape(-1,2)/512.
    tc[:,1]=1-tc[:,1]
    uv.data.foreach_set('uv',tc.astype('f').ravel())
    me.materials.append(mat)
    for p in me.polygons:p.use_smooth=True
    me.update()
    return ob
def rig(mesh,W):
    arm=bpy.data.objects.new('sw-trimmer',bpy.data.armatures.new('sw-trimmer'))
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active=arm;arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for name,(parent,head,tail) in bones.items():
        b=arm.data.edit_bones.new(name);b.head=flip@head;b.tail=flip@tail
        ref=hub(name[-1])@Y if name.startswith(('cut','edge')) else (Z if name.startswith(('foot','root')) else Y)
        b.align_roll(Vector(flip@ref))
        if parent:b.parent=arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    for n,col in zip(names,W.T):
        group=mesh.vertex_groups.new(name=n)
        for i in np.flatnonzero(col>0):group.add([int(i)],float(col[i]),'REPLACE')
    mesh.parent=arm
    mesh.modifiers.new('sw-trimmer','ARMATURE').object=arm
    bpy.context.view_layer.update()
    return arm
def load_glb(path):
    b=Path(path).read_bytes();t=struct.unpack_from('<I',b,12)[0]
    return json.loads(b[20:20+t]),bytearray(b[28+t:])
def save_glb(g,buf,path):
    g['buffers'][0]['byteLength']=len(buf)
    b=json.dumps(g,separators=(',',':')).encode()
    b+=b' '*(-len(b)%4);buf+=b'\0'*(-len(buf)%4)
    Path(path).write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(b)+len(buf),len(b),b'JSON')+b+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
def publish(arm):
    # Blender does the bind, vertex split and axis conversion. Keep explicitly sampled
    # quaternions in the GLB, including the time samples on the loop boundary.
    bpy.ops.export_scene.gltf(filepath=os.path.abspath('tmp/bind.glb'),export_format='GLB',
      export_animations=False,export_yup=True,export_image_format='JPEG',export_jpeg_quality=98,
      export_skins=True,export_attributes=False,export_normals=True,export_texcoords=True,
      export_all_influences=False,export_rest_position_armature=True)
    g,buf=load_glb('tmp/bind.glb')
    print('base',g['materials'],g['images'])
    assert g['images'][0]['mimeType']=='image/jpeg'
    mat=g['materials'][0];mat.setdefault('extensions',{})['KHR_materials_unlit']={}
    if 'KHR_materials_unlit' not in g.setdefault('extensionsUsed',[]):g['extensionsUsed'].append('KHR_materials_unlit')
    ids={q['name']:j for j,q in enumerate(g['nodes'])}
    print('exported nodes',ids)
    g['animations']=[]
    def access(a,kind):
        ar=np.array(a,dtype='<f4')
        buf.extend(b'\0'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=ar.nbytes))
        buf.extend(ar.tobytes())
        sp=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(ar),componentType=5126)
        if kind=='SCALAR':sp.update(min=[float(ar.min())],max=[float(ar.max())])
        g['accessors'].append(sp)
        return len(g['accessors'])-1
    rots={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
    arm.animation_data_create()
    def vec(q):return [q.x,q.y,q.z,q.w]
    presentation=stand()
    for label,(duration,act) in clips.items():
        action=bpy.data.actions.new(label); action.use_fake_user=True
        arm.animation_data.action=action
        ts=np.unique(np.r_[np.arange(0,duration,.25 if label=='scurries' else .5),duration,.05,duration-.05])
        samples=[act(t) for t in ts]
        animation=dict(name=label,channels=[],samplers=[]);g['animations'].append(animation)
        src=access(ts/30.,'SCALAR')
        def channel(n,path,values):
            animation['channels'].append(dict(sampler=len(animation['samplers']),target=dict(node=ids[n],path=path)))
            animation['samplers'].append(dict(input=src,output=access(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        for n,(parent,_,_) in bones.items():
            pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
            node=g['nodes'][ids[n]]
            x,y,z,w=node.get('rotation',(0,0,0,1));base=Quaternion((w,x,y,z))
            offset=Vector(node.get('translation',(0,0,0)))
            def orient(f):
                if n=='root':return Quaternion()
                a=flip@rots[n]
                return Matrix(a.T@f.rot(parent).T@f.rot(n)@a).to_quaternion().normalized()
            angles=[orient(f) for f in samples]
            q0=angles[0]
            right=q0.rotation_difference(angles[1]);left=angles[-2].rotation_difference(q0)
            seam=right.slerp(left,.5)
            angles[1]=q0@seam;angles[-2]=q0@seam.inverted()
            r=[];p=[]
            for i,(q,t,f) in enumerate(zip(angles,ts,samples)):
                if i and q.dot(angles[i-1])<0:q.negate()
                pb.rotation_quaternion=q
                pb.keyframe_insert('rotation_quaternion',frame=float(t),group=n)
                r.append(vec((base@q).normalized()))
                if n=='hips':
                    pos=f.at(n)
                    if i==1 or i==len(ts)-2:
                        pos=samples[0].at(n)+(samples[1].at(n)-samples[-2].at(n))*(.5 if i==1 else -.5)
                    loc=Vector(rots[n].T@flip@(pos-start(n)))
                    pb.location=loc
                    pb.keyframe_insert('location',frame=float(t),group=n)
                    p.append(list(offset+base@loc))
            channel(n,'rotation',r)
            if p:channel(n,'translation',p)
            if label=='scurries':
                node['rotation']=vec((base@orient(presentation)).normalized())
                if n=='hips':node['translation']=list(offset+base@Vector(rots[n].T@flip@(presentation.at(n)-start(n))))
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for point in fc.keyframe_points:point.interpolation='LINEAR'
        print('baked',label,len(ts),action.frame_range[:])
        arm.animation_data.action=None
    save_glb(g,buf,'out/sw-trimmer.glb')
    arm.animation_data.action=bpy.data.actions['snips']
    sc.frame_set(8)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/Trimmer.blend'))
def checks(ob,mesh):
    P,W,F,UV,A,K=mesh
    bm=bmesh.new();bm.from_mesh(ob.data);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
    tree=BVHTree.FromBMesh(bm)
    tight=[]
    for a in bm.verts:
        adj={e.other_vert(a) for e in a.link_edges}
        for co,n,i,d in tree.find_nearest_range(a.co,.006):
            face=bm.faces[i]
            if a in face.verts or n.dot(a.normal)<.65 or adj.intersection(face.verts):continue
            tight.append((a.index,i,round(d,5)))
    print('same facing under 6mm',len(tight),tight[:15],'nonmanifold',sum(not e.is_manifold for e in bm.edges))
    print('body',len(P),len(F),'weights',max((W>0).sum(1)),'min edge',min(e.calc_length() for e in bm.edges))
    bm.free()
    for name,f in [('bind',None),('stand',stand())]+[('stress '+str(i),stress(i)) for i in range(4)]:
        v0=P if f is None else skin(P,W,f)
        print(name,'extent',v0.min(0),v0.max(0),'crossings',len(crossing(v0,F)))
    for n,(duration,fn) in clips.items():
        count=0
        for i in np.arange(0,duration,.25):
            p=skin(P,W,fn(i))
            count+=len(crossing(p,F))
        print(n,'crossings',count)
def proofs(mesh,mat,ob):
    P,W,F,UV,A,K=mesh
    # A single Workbench contact sheet. Each view receives a copy of the actual mesh,
    # posed with the same linear skin transforms used by the animation bake.
    ob.hide_render=True
    verts=[];faces=[];uv=[]
    def add(f,az,el,x,y,width,height):
        p=skin(P,W,f)
        a,b=radians(az),radians(el)
        n=v(sin(a)*cos(b),cos(a)*cos(b),sin(b));h=v(-cos(a),sin(a),0)
        q=p@np.array([h,np.cross(n,h),n]).T
        sca=min(width/np.ptp(q[:,0]),height/np.ptp(q[:,1]))*.93
        q=(q-(q.min(0)+q.max(0))*.5)*sca
        q+=v(x+width/2-1600,1500-y-height/2,0)
        verts.append(q/500);faces.append(F+(len(verts)-1)*len(P));uv.append(UV)
    for i,a in enumerate([0,45,90,135,180,-38]):add(stand(),a,0,i*533,0,533,735)
    for i,a in enumerate([(-8,9),(-58,10),(58,4),(12,56)]):add(stress(i),*a,i*800,735,800,595)
    for j,(name,(duration,fn)) in enumerate(clips.items()):
        for i,t in enumerate(np.arange(10)*duration/10):
            add(fn(t),0 if j==0 else 83,5,i*320,1330+j*480,320,480)
    for i,a in enumerate([-135,-90,-45,0,45,90,135,180]):add(stand(),a,12,i*400,2290,400,710)
    body(np.concatenate(verts),np.concatenate(faces),np.concatenate(uv),mat,'Contact sheet')
    cam=bpy.data.cameras.new('Proof');cam.type='ORTHO';cam.ortho_scale=6.4
    sc.camera=bpy.data.objects.new('Proof',cam);sc.collection.objects.link(sc.camera)
    sc.camera.location=(0,0,12)
    sc.render.engine='BLENDER_WORKBENCH'
    sc.render.resolution_x=3200;sc.render.resolution_y=3000;sc.render.resolution_percentage=100
    sc.render.film_transparent=True
    sc.display.render_aa='8'
    d=sc.display.shading;d.light='FLAT';d.color_type='TEXTURE';d.show_cavity=False;d.show_shadows=False;d.show_specular_highlight=False
    sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
    sc.render.filepath=os.path.abspath('tmp/workbench.png')
    bpy.ops.render.render(write_still=True)
def main():
    mesh=finish(design())
    P,W,F,UV,A,K=mesh
    atlas=paint(*mesh,read_sample('stroke'),read_sample('face'))
    mat=ink(atlas)
    ob=body(P@flip,F,UV,mat)
    arm=rig(ob,W)
    checks(ob,mesh)
    publish(arm)
    proofs(mesh,mat,ob)
    print('Trimmer complete')
if __name__=='__main__':main()
