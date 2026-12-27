"""Build with node blender.mjs make.py. Run python3 proof.py final for the laid-out
inspection sheet read from the binary. No external Python modules needed by Blender."""
import bpy,bmesh,sys,os,struct,json
from mathutils import Vector,Matrix,Quaternion
from mathutils.bvhtree import BVHTree
here=os.path.dirname(os.path.abspath(__file__))
os.chdir(here)
sys.path.insert(0,here)
from motion import *
from ink import atlas
flip=np.diag([-1.,-1.,1.])
def mesh(s,name,material):
    me=bpy.data.meshes.new(name)
    me.from_pydata((s.verts@flip).tolist(),[],s.faces.tolist())
    ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob)
    me.uv_layers.new(name='Ink')
    a=s.atlas.copy()
    a[:,:,1]=1-a[:,:,1]
    me.uv_layers[0].data.foreach_set('uv',a.astype('f').ravel())
    me.materials.append(material)
    for p in me.polygons:p.use_smooth=True
    for b in bones:ob.vertex_groups.new(name=b)
    for i,w in enumerate(s.weights):
        for n,q in w.items():ob.vertex_groups[n].add([i],q,'REPLACE')
    me.update()
    return ob
def material(pixels):
    img=bpy.data.images.new('Copyist',width=1024,height=1024,alpha=False)
    col=np.ones((1024,1024,4),'f')
    col[:,:,:3]=pixels[::-1,:,None]/255
    img.pixels.foreach_set(col.ravel());img.update()
    img.filepath_raw=os.path.abspath('tmp/ink.jpg')
    img.file_format='JPEG'
    img.save(quality=98)
    mat=bpy.data.materials.new('Lampblack')
    mat.use_nodes=True;mat.use_backface_culling=False
    nodes=mat.node_tree.nodes
    t=nodes.new('ShaderNodeTexImage');t.image=img;nodes.active=t
    mat.node_tree.links.new(t.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
    return mat
def inspect(objects,M):
    for ob,s in zip(objects,M):
        bm=bmesh.new();bm.from_mesh(ob.data)
        bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table();bm.normal_update()
        tree=BVHTree.FromBMesh(bm)
        near=[]
        for a in bm.verts:
            for co,n,i,d in tree.find_nearest_range(a.co,.006):
                f=bm.faces[i]
                if a in f.verts or a.normal.dot(n)<.6:continue
                if any(e.other_vert(a) in f.verts for e in a.link_edges):continue
                near.append((a.index,s.reg[i],round(1000*d,2)))
        hits=[(i,j) for i,j in tree.overlap(tree) if j>i and not set(bm.faces[i].verts)&set(bm.faces[j].verts)]
        print('REST',ob.name,'triangles',len(s.faces),'close',len(near),near[:25],'crosses',hits[:8],flush=True)
        print('unused',sum(not a.link_faces for a in bm.verts),'border',sum(e.is_boundary for e in bm.edges),'area',min(f.calc_area() for f in bm.faces))
        bm.free()
def rig(objects):
    arm=bpy.data.objects.new('sw-copyist',bpy.data.armatures.new('sw-copyist'))
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active=arm;arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(parent,a,b) in bones.items():
        q=arm.data.edit_bones.new(n)
        q.head=flip@a;q.tail=flip@b
        q.align_roll(Vector(flip@triad(b-a,Y if abs(unit(b-a)@Y)<.93 else Z)[:,1]))
        if parent:q.parent=arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    for o in objects:
        o.parent=arm
        o.modifiers.new('sw-copyist','ARMATURE').object=arm
    bpy.context.view_layer.update()
    return arm
def read():
    with open('tmp/base.glb','rb') as f:
        f.read(12);j,k=struct.unpack('<II',f.read(8));g=json.loads(f.read(j));f.read(8)
        return g,bytearray(f.read())
def pack(g,bin):
    g['buffers'][0]['byteLength']=len(bin)
    data=json.dumps(g,separators=(',',':')).encode()
    data+=b' '*(-len(data)%4)
    bin+=b'\0'*(-len(bin)%4)
    with open('out/sw-copyist.glb','wb') as f:
        f.write(struct.pack('<4sIII4s',b'glTF',2,28+len(data)+len(bin),len(data),b'JSON')+data+struct.pack('<I4s',len(bin),b'BIN\0')+bin)
def publish(arm):
    # Let Blender author the mesh splits, normals, skin, inverse bind matrices and UVs.
    # Write the samplers explicitly so even constant controls keep the identical timeline.
    bpy.ops.export_scene.gltf(filepath=os.path.abspath('tmp/base.glb'),export_format='GLB',export_animations=False,export_yup=True,export_image_format='JPEG',export_jpeg_quality=98,export_skins=True,export_attributes=False,export_normals=True,export_texcoords=True,export_all_influences=False,export_rest_position_armature=True)
    g,buf=read();ids={n['name']:i for i,n in enumerate(g['nodes']) if 'mesh' not in n}
    print('joints',ids,flush=True)
    g['materials'][0]['doubleSided']=True
    g['materials'][0]['extensions']={'KHR_materials_unlit':{}}
    g['extensionsUsed']=list(set(g.get('extensionsUsed',[])+['KHR_materials_unlit']))
    assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
    def access(vals,typ):
        a=np.array(vals,dtype='<f4');buf.extend(b'\0'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes));buf.extend(a.tobytes())
        d=dict(bufferView=len(g['bufferViews'])-1,type=typ,count=len(a),componentType=5126)
        if typ=='SCALAR':d.update(min=[float(a.min())],max=[float(a.max())])
        g['accessors'].append(d);return len(g['accessors'])-1
    R={n:flip@np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
    arm.animation_data_create();g['animations']=[]
    for name,length in lengths.items():
        action=bpy.data.actions.new(name);action.use_fake_user=True
        arm.animation_data.action=action
        times=np.r_[0,.0625,np.arange(1,length,dtype=float),length-.0625,length]
        poses=[pose(name,t) for t in times]
        clip=dict(name=name,channels=[],samplers=[]);g['animations'].append(clip)
        inp=access(times/30,'SCALAR')
        def channel(n,path,values):
            clip['channels'].append(dict(sampler=len(clip['samplers']),target=dict(node=ids[n],path=path)))
            clip['samplers'].append(dict(input=inp,output=access(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        for n,(par,a,b) in bones.items():
            pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
            node=g['nodes'][ids[n]]
            x,y,z,w=node.get('rotation',[0,0,0,1])
            basis=Quaternion((w,x,y,z));q0=None;rotations=[];locations=[]
            for i,(t,p) in enumerate(zip(times,poses)):
                if par:
                    rel=p.r[par].T@p.r[n]
                    shift=R[n].T@(p.r[par].T@(p.p[n]-p.p[par])-(a-head(par)))
                    q=Matrix(R[n].T@rel@R[n]).to_quaternion()
                else:q=Quaternion((1,0,0,0));shift=O
                # Extra linear samples either side of the loop put exactly the
                # same tangent on both sides of the cut, including for fast feet.
                if par and i in (1,len(times)-2):
                    def joint(m):
                        rel=m.r[par].T@m.r[n]
                        return Matrix(R[n].T@rel@R[n]).to_quaternion()
                    def pos(m):
                        return R[n].T@(m.r[par].T@(m.p[n]-m.p[par])-(a-head(par)))
                    center=joint(poses[0])
                    left=joint(poses[-2]).rotation_difference(center)
                    right=center.rotation_difference(joint(poses[1]))
                    avg=left.slerp(right,.5)
                    q=center@(avg if i==1 else avg.inverted())
                    shift=pos(poses[0])+(pos(poses[1])-pos(poses[-2]))*(.5 if i==1 else -.5)
                if q0 and q.dot(q0)<0:q.negate()
                q0=q
                pb.rotation_quaternion=q
                pb.keyframe_insert('rotation_quaternion',frame=float(t),group=n)
                vq=basis@q;rotations.append([vq.x,vq.y,vq.z,vq.w])
                if n in ('hips','sheet','leafB','root'):
                    pb.location=shift
                    pb.keyframe_insert('location',frame=float(t),group=n)
                    locations.append(list(Vector(node.get('translation',[0,0,0]))+basis@Vector(shift)))
            channel(n,'rotation',rotations)
            if locations:channel(n,'translation',locations)
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for k in fc.keyframe_points:k.interpolation='LINEAR'
        print(name,action.frame_range[:],flush=True)
        arm.animation_data.action=None
    pack(g,buf)
    bpy.context.scene.frame_set(0)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/copyist.blend'))
def preview(M,mat):
    # All inspection renders share one orthographic workbench exposure
    scene=bpy.context.scene
    for ob in scene.objects:ob.hide_render=True
    points=[];faces=[];uv=[]
    def card(f,x,z,angle,el,k,sheet):
        p=np.concatenate([(m.verts if f is None else f.skin(m)) for m in M[:1+int(sheet)]])
        p=p@yaw(angle)@pitch(-el)
        p=(p-(p.max(0)+p.min(0))/2)*k
        p[:,0]+=x;p[:,2]+=z
        start=len(points)
        for m in M[:1+int(sheet)]:
            faces.extend((m.faces+start).tolist());uv.extend(m.atlas.tolist());start+=len(m.verts)
        points.extend((p@flip).tolist())
    for j,ang in enumerate([0,45,90,135,180,-135,-90,-45]):card(None,7-2*j,9,ang,4,1.36,False)
    for j,n in enumerate(stress):card(challenge(n),6.62-j*2.644,6.42,[54,76,31,60,45,-55][j],7,.936,n=='dry')
    for i,(n,t) in enumerate(lengths.items()):
        for j in range(10):card(pose(n,j*t/10),7.2-1.6*j,4.31-1.81*i,[-40,52,38][i],19 if i==2 else 4,[.86,.975,1.04][i],i==2)
    me=bpy.data.meshes.new('contact')
    me.from_pydata(points,[],faces);me.uv_layers.new();a=np.array(uv)
    a[:,:,1]=1-a[:,:,1];me.uv_layers[0].data.foreach_set('uv',a.astype('f').ravel())
    me.materials.append(mat);me.update()
    ob=bpy.data.objects.new('contact',me);bpy.context.collection.objects.link(ob)
    cd=bpy.data.cameras.new('flat');cd.type='ORTHO';cd.ortho_scale=16.2
    cam=bpy.data.objects.new('flat',cd);bpy.context.collection.objects.link(cam)
    cam.location=(0,-25,5.05);cam.rotation_euler=(pi*.5,0,0);scene.camera=cam
    scene.render.engine='BLENDER_WORKBENCH'
    scene.view_settings.view_transform='Standard'
    scene.render.resolution_x=2800;scene.render.resolution_y=1900;scene.render.resolution_percentage=100
    if not scene.world:scene.world=bpy.data.worlds.new('grey')
    scene.world.color=(.46,)*3
    sh=scene.display.shading;sh.light='FLAT';sh.color_type='TEXTURE';sh.background_type='WORLD'
    sh.show_object_outline=False;sh.show_shadows=False;sh.show_cavity=False;sh.show_specular_highlight=False
    scene.display.render_aa='8'
    scene.render.filepath=os.path.abspath('tmp/workbench.png')
    bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene;scene.render.fps=30;scene.frame_start=0;scene.frame_end=120
    M=build();mat=material(atlas(M))
    objects=[mesh(m,n,mat) for m,n in zip(M,['body','sheet'])]
    inspect(objects,M)
    arm=rig(objects);publish(arm)
    preview(M,mat)
