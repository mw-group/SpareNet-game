"""Regenerate the Sweeper with node blender.mjs make.py, then run python3 inspect_asset.py
to read the GLB independently and lay out out/sheet.png.
"""
import os,sys,json,struct
os.chdir(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0,os.getcwd())
import bpy
from mathutils import Matrix,Vector,Quaternion
from mathutils.bvhtree import BVHTree
from shape import *
import wash
os.makedirs('out',exist_ok=True)
os.makedirs('tmp',exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.render.fps=30
scene.frame_start=0;scene.frame_end=120
data=build()
def new_object(name,me):
    ob=bpy.data.objects.new(name,me)
    bpy.context.collection.objects.link(ob)
    return ob
def image_plate():
    im=bpy.data.images.load(os.path.abspath('concept.png'))
    w,h=im.size
    pixels=np.empty((h,w,4),np.float32)
    im.pixels.foreach_get(pixels.ravel())
    pixels=pixels[::-1,:,:3].astype(float)
    srgb=pixels
    art=np.rint((srgb@[.299,.587,.114])*255).clip(0,255)
    canvas=wash.create(art)
    atlas=bpy.data.images.new('Sweeper_Ink',width=1024,height=1024,alpha=False)
    rgba=np.ones((1024,1024,4),dtype=np.float32)
    rgba[:,:,:3]=canvas[::-1,:,None]/255.
    atlas.pixels.foreach_set(rgba.ravel())
    atlas.file_format='JPEG';atlas.filepath_raw=os.path.abspath('tmp/ink.jpg')
    atlas.save(quality=97)
    mat=bpy.data.materials.new('Ink on linen')
    mat.use_nodes=True
    tree=mat.node_tree;tex=tree.nodes.new('ShaderNodeTexImage')
    tex.image=atlas
    tree.links.new(tex.outputs['Color'],tree.nodes.get('Principled BSDF').inputs['Base Color'])
    tree.nodes.active=tex
    return mat

def mesh(name,P,T,U):
    me=bpy.data.meshes.new(name)
    me.from_pydata(P.tolist(),[],T.tolist())
    me.update()
    assert not me.validate(verbose=True)
    uv=me.uv_layers.new(name='Ink')
    for face,chart in zip(me.polygons,U):
        face.use_smooth=True
        for i,(x,y) in zip(face.loop_indices,chart):
            uv.data[i].uv=(x/1024.,1.-y/1024.)
    me.materials.append(mat)
    return new_object(name,me)
def checks():
    for obj in data:
        near=[]
        p=obj.P
        tree=BVHTree.FromPolygons(p.tolist(),obj.T.tolist(),all_triangles=True)
        normal=np.zeros_like(p)
        for i,(a,b,c) in enumerate(obj.T):
            n=unit(np.cross(p[b]-p[a],p[c]-p[a]))
            normal[obj.T[i]]+=n
        for i,pt in enumerate(p):
            for co,n,k,d in tree.find_nearest_range(pt,.006):
                if i not in obj.T[k] and n.dot(Vector(unit(normal[i])))>.65:
                    near.append((i,k,round(d,5)))
        print(obj.name,'near',len(near),near[:12])
    a,b=data
    tags=a.tags+b.tags
    faces=np.vstack((a.T,b.T+len(a.P)))
    # The two named meshes share the cut perimeter at the wrist. Treat
    # coincident endpoints with identical skin weights as adjacent there too.
    _,weld=np.unique(np.round(np.column_stack([np.vstack((a.P,b.P)),np.vstack((a.W,b.W))]),7),axis=0,return_inverse=True)
    adj=list(map(set,weld.reshape(-1)[faces]))
    ff=faces.tolist()
    for clip,n in list(clips.items())+[(k,0) for k in ['bow','push','seat','draw','lean']]+[('lift',360)]:
        count=0
        for t in range(n+1):
            pose_d=pose(clip,t)
            verts=np.vstack([m.skin(pose_d) for m in data])
            tree=BVHTree.FromPolygons(verts.tolist(),ff,all_triangles=True)
            hits=[(i,j) for i,j in tree.overlap(tree) if i<j and adj[i].isdisjoint(adj[j])]
            if hits and not count:print('first BVH contacts',t,[(tags[i],tags[j]) for i,j in hits[:6]])
            count+=len(hits)
        print(clip,n+1,'snapshots, BVH contacts including shared cut edges',count)
    print('UV fraction',sum(np.abs(np.linalg.det(m.U[:,:2]-m.U[:,2:])).sum() for m in data)/2/1024**2)
def character():
    arm=new_object('sw-sweeper',bpy.data.armatures.new('sw-sweeper'))
    bpy.context.view_layer.objects.active=arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(p,h,t) in bones.items():
        b=arm.data.edit_bones.new(n);b.head=h;b.tail=t
        b.align_roll(Vector(X if abs(unit(t-h)@X)<.8 else Y))
        if p:b.parent=arm.data.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    arm.show_in_front=True
    for m in data:
        ob=mesh(m.name,m.P,m.T,m.U)
        ob.parent=arm
        ob.modifiers.new('sw-sweeper','ARMATURE').object=arm
        for j,n in enumerate(bones):
            g=ob.vertex_groups.new(name=n)
            for i in np.where(m.W[:,j]>0)[0]:
                g.add([int(i)],float(m.W[i,j]),'REPLACE')
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=os.path.abspath('tmp/skin.glb'),export_format='GLB',export_yup=True,export_animations=False,export_normals=True,export_texcoords=True,export_skins=True,export_attributes=False,export_all_influences=False,export_image_format='JPEG',export_jpeg_quality=97,export_rest_position_armature=True)
    return arm
def pack(g,buf,path):
    g['buffers'][0]['byteLength']=len(buf)
    s=json.dumps(g,separators=(',',':')).encode()
    s+=b' '*(-len(s)%4);buf+=b'\0'*(-len(buf)%4)
    with open(path,'wb') as fp:
        fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
def bake_actions(arm):
    raw=open('tmp/skin.glb','rb').read()
    end=20+struct.unpack_from('<I',raw,12)[0]
    g=json.loads(raw[20:end]);buf=bytearray(raw[end+8:])
    assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
    ids={g['nodes'][i]['name']:i for i in g['skins'][0]['joints']}
    print('exported skin',ids)
    g['animations']=[]
    # Keep the single base colour sampler, and read as unlit in general glTF viewers too
    g['materials'][0].setdefault('extensions',{})['KHR_materials_unlit']={}
    g.setdefault('extensionsUsed',[]).append('KHR_materials_unlit')
    def accessor(array,kind):
        values=np.asarray(array,dtype='<f4')
        buf.extend(b'\0'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=values.nbytes))
        buf.extend(values.tobytes())
        a=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(values),componentType=5126)
        if kind=='SCALAR':a.update(min=[float(values.min())],max=[float(values.max())])
        g['accessors'].append(a)
        return len(g['accessors'])-1
    R={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
    arm.animation_data_create()
    for label,frames in clips.items():
        a=bpy.data.actions.new(label)
        a.use_fake_user=True
        arm.animation_data.action=a
        times=np.arange(frames+1,dtype=float)
        source=accessor(times/30,'SCALAR')
        anim=dict(name=label,samplers=[],channels=[])
        g['animations'].append(anim)
        controls=[pose(label,t) for t in times]
        def curve(n,path,array):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=path)))
            anim['samplers'].append(dict(input=source,output=accessor(array,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        for n,(parent,h,_) in bones.items():
            pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
            node=g['nodes'][ids[n]]
            x,y,z,w=node.get('rotation',[0,0,0,1])
            basis=Quaternion((w,x,y,z))
            offset=Vector(node.get('translation',[0,0,0]))
            positions=[];quats=[]
            for c in controls:
                pos,r=c[n];p,m=c[parent] if parent else (O,I)
                base=h-bones[parent][1] if parent else h
                loc=R[n].T@(m.T@(pos-p)-base)
                q=Matrix(R[n].T@m.T@r@R[n]).to_quaternion().normalized()
                if quats and quats[-1].dot(q)<0:q.negate()
                positions.append(loc);quats.append(q)
            # Match both seam slopes, not just the endpoints
            delta=(positions[1]-positions[-2])/2
            positions[1],positions[-2]=positions[0]+delta,positions[0]-delta
            q0=quats[0]
            tangent=q0.rotation_difference(quats[1]).slerp(quats[-2].rotation_difference(q0),.5)
            quats[1]=q0@tangent;quats[-2]=q0@tangent.inverted()
            keys=[];locations=[]
            for t,q,loc in zip(times,quats,positions):
                pb.rotation_quaternion=q;pb.location=loc
                pb.keyframe_insert('rotation_quaternion',frame=float(t),group=n)
                pb.keyframe_insert('location',frame=float(t),group=n)
                k=(basis@q).normalized()
                keys.append([k.x,k.y,k.z,k.w])
                locations.append(offset+basis@Vector(loc))
            curve(n,'rotation',keys)
            curve(n,'translation',locations)
        for layer in a.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for kp in fc.keyframe_points:kp.interpolation='LINEAR'
        print('action',a.name,tuple(a.frame_range))
        scene.frame_set(frames//2)
        deps=bpy.context.evaluated_depsgraph_get()
        for m in data:
            ob=bpy.data.objects[m.name].evaluated_get(deps)
            points=np.array([x.co[:] for x in ob.data.vertices])
            print('evaluated',m.name,'max bone bake delta',np.abs(points-m.skin(controls[frames//2])).max())
        arm.animation_data.action=None
    pack(g,buf,'out/sw-sweeper.glb')
    scene.frame_set(0)
    for pb in arm.pose.bones:pb.matrix_basis=Matrix.Identity(4)
    # Probe the actual evaluated Blender modifier at the requested extremes
    # without adding stress-test actions to the game.
    for action,t in [('draw',0),('lean',0),('push',0),('lift',90),('lift',195),('lift',350),('bow',0),('seat',0)]:
        controls=pose(action,t)
        targets={}
        for n,(parent,h,_) in bones.items():
            pb=arm.pose.bones[n]
            p,r=controls[n]
            target=Matrix(r@R[n]).to_4x4()
            target.translation=Vector(p)
            targets[n]=target
            base=pb.bone.matrix_local.copy()
            if parent:base=targets[parent]@arm.pose.bones[parent].bone.matrix_local.inverted()@base
            pb.matrix_basis=base.inverted()@target
        bpy.context.view_layer.update()
        dg=bpy.context.evaluated_depsgraph_get()
        max_err=0
        for m in data:
            ob=bpy.data.objects[m.name].evaluated_get(dg)
            points=np.array([x.co[:] for x in ob.data.vertices])
            max_err=max(max_err,np.abs(points-m.skin(controls)).max())
        print('pose',action,t,'Blender vs controls',max_err)
    for pb in arm.pose.bones:pb.matrix_basis=Matrix.Identity(4)
    bpy.context.view_layer.update()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/sweeper.blend'))

def contact_sheet():
    # Single Blender render for inspection. No camera or world objects in the asset.
    for o in list(scene.objects):o.hide_render=True
    vert=[];tri=[];uv=[];offset=0
    def put(az,el,cx,cz,width,height,act='',t=0):
        nonlocal offset
        d=pose(act,t)
        p=[obj.skin(d)@(yaw(az)@turn(-el)) for obj in data]
        low=np.vstack(p).min(0);high=np.vstack(p).max(0)
        factor=min(width/(high[0]-low[0]),height/(high[2]-low[2]))
        for a,obj in zip(p,data):
            vert.append((a-(low+high)*.5)*factor+v(cx,0,cz))
            tri.append(obj.T+offset);offset+=len(a);uv.append(obj.U)
    for i,az in enumerate([0,45,90,135,180,225,270,315]):
        put(az,5,2+4*(i%4),17.4-5.1*(i//4),3.78,4.91)
    for i,k in enumerate(['lean','draw','push','lift','bow','seat']):
        put(69,5,1.33+2.665*i,8.22,2.57,2.89,k,32)
    for j,label in enumerate(clips):
        for i in range(10):put(18 if not j else 81,5,.8+i*1.6,4.97-j*3.27,1.56,3.17,label,clips[label]*i/10)
    mesh('inspection',np.vstack(vert),np.vstack(tri),np.vstack(uv))
    cam=new_object('Review camera',bpy.data.cameras.new('Review camera'))
    scene.camera=cam
    cam.location=(8,-36,10);cam.rotation_euler=(pi/2,0,0)
    cam.data.type='ORTHO';cam.data.ortho_scale=20.
    scene.render.resolution_x=1920;scene.render.resolution_y=2400
    scene.render.resolution_percentage=100
    scene.view_settings.view_transform='Standard'
    scene.render.filepath=os.path.abspath('tmp/blender.png')
    scene.render.image_settings.file_format='PNG'
    scene.render.film_transparent=True
    try:
        scene.render.engine='BLENDER_WORKBENCH'
        sh=scene.display.shading
        sh.light='FLAT';sh.color_type='TEXTURE';sh.show_shadows=False;sh.show_specular_highlight=False;sh.show_cavity=False
        bpy.ops.render.render(write_still=True)
    except Exception as error:
        print('CPU render',error)
        scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=3
        scene.cycles.use_denoising=False
        nodes=mat.node_tree.nodes;em=nodes.new('ShaderNodeEmission')
        mat.node_tree.links.new(nodes.get('Image Texture').outputs[0],em.inputs[0])
        mat.node_tree.links.new(em.outputs[0],nodes.get('Material Output').inputs[0])
        bpy.ops.render.render(write_still=True)
checks()
mat=image_plate()
arm=character()
bake_actions(arm)
contact_sheet()
