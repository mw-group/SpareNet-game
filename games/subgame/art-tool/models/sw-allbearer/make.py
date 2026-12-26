"""Rebuild with node blender.mjs make.py then run python3 sheet.py for typesetting."""
import sys,os,struct,json
sys.path.insert(0,os.path.abspath('.'))
import bpy,bmesh
from mathutils import Matrix,Vector,Quaternion
from mathutils.bvhtree import BVHTree
from motion import *
from lead import hill,lump
from wash import atlas
from plates import plates
import time
start=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=30;sc.frame_start=0;sc.frame_end=120
def ref(path):
    img=bpy.data.images.load(os.path.abspath(path))
    img.colorspace_settings.name='Non-Color'
    w,h=img.size
    data=np.empty(w*h*4,dtype=np.float32);img.pixels.foreach_get(data)
    return data.reshape(h,w,4)[::-1,:,:3]@np.array([.299,.587,.114])*255
def material(field):
    # Targa is a lossless interchange to keep grey values exact during Blender colour management.
    with open('tmp/paint.tga','wb') as fp:
        fp.write(struct.pack('<BBBHHBHHHHBB',0,0,2,0,0,0,0,0,1024,1024,24,32))
        fp.write(np.repeat(field[:,:,None],3,axis=-1).tobytes())
    img=bpy.data.images.load(os.path.abspath('tmp/paint.tga'))
    print('grey file',tuple(img.size),img.has_data)
    if not img.has_data:
        img=bpy.data.images.new('Ink',width=1024,height=1024,alpha=False)
        img.pixels.foreach_set(np.dstack((field[::-1]/255,field[::-1]/255,field[::-1]/255,np.ones_like(field))).astype('f').ravel())
    img.filepath_raw=os.path.abspath('tmp/allbearer.jpg');img.file_format='JPEG';img.save(quality=98)
    mat=bpy.data.materials.new('Sumi');mat.use_nodes=True
    tree=mat.node_tree;tex=tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(os.path.abspath('tmp/allbearer.jpg'))
    tree.nodes.active=tex
    bs=tree.nodes.get('Principled BSDF');tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
    return mat
def mesh(name,P,F,UV,mat):
    me=bpy.data.meshes.new(name);me.from_pydata(P.tolist(),[],F.tolist());me.update()
    ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob)
    uv=me.uv_layers.new(name='Ink')
    uv.data.foreach_set('uv',((UV/1024*[1,-1]+[0,1]).astype(np.float32)).ravel())
    me.materials.append(mat)
    return ob
def check(o):
    bm=bmesh.new();bm.from_mesh(o.data)
    bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
    tree=BVHTree.FromBMesh(bm)
    hit=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(bm.faces[i].verts)&set(bm.faces[j].verts)]
    close=[]
    for a in bm.verts:
        for co,n,i,d in tree.find_nearest_range(a.co,.006):
            f=bm.faces[i]
            if a in f.verts or n.dot(a.normal)<.65 or any(e.other_vert(a) in f.verts for e in a.link_edges):continue
            close.append((a.index,i,round(d,5)))
    print(o.name,'crossing',len(hit),hit[:6],'tight',len(close),close[:10],'nonmanifold',sum(not e.is_manifold for e in bm.edges))
    bm.free()
def skin(ms,mat):
    arm=bpy.data.objects.new('sw-allbearer',bpy.data.armatures.new('sw-allbearer'))
    bpy.context.collection.objects.link(arm);bpy.context.view_layer.objects.active=arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(parent,head,tail) in bones.items():
        b=arm.data.edit_bones.new(n);b.head=head;b.tail=tail
        if parent:b.parent=arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    for m in ms:
        o=mesh(m.name,m.V,m.F,m.UV,mat)
        o.parent=arm;o.modifiers.new('Binding','ARMATURE').object=arm
        for f in o.data.polygons:f.use_smooth=True
        for n in bones:o.vertex_groups.new(name=n)
        for i,wt in enumerate(m.W):
            for n,a in wt.items():o.vertex_groups[n].add([i],a,'REPLACE')
        check(o)
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=os.path.abspath('tmp/rig.glb'),export_format='GLB',export_animations=False,export_yup=True,export_image_format='JPEG',export_jpeg_quality=98,export_skins=True,export_attributes=False,export_normals=True,export_texcoords=True,export_all_influences=False,export_rest_position_armature=True)
    return arm

def animated(arm):
    raw=open('tmp/rig.glb','rb').read()
    l=struct.unpack_from('<I',raw,12)[0];g=json.loads(raw[20:20+l]);buf=bytearray(raw[28+l:])
    assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
    ids={n['name']:i for i,n in enumerate(g['nodes'])}
    print('node map',ids)
    # Blender requires globally unique object names. Keep both the load joint
    # and the mesh name exact in the binary.
    jointids=set(g['skins'][0]['joints'])
    ids.update({g['nodes'][i]['name']:i for i in jointids})
    g['animations']=[]
    def accessor(values,typ):
        a=np.asarray(values,dtype='<f4');buf.extend(b'\0'*(-len(buf)%4))
        spec=dict(bufferView=len(g['bufferViews']),type=typ,count=len(a),componentType=5126)
        if typ=='SCALAR':spec.update(min=[float(a.min())],max=[float(a.max())])
        g['accessors'].append(spec)
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes));buf.extend(a.tobytes())
        return len(g['accessors'])-1
    local={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
    arm.animation_data_create()
    for name,T in lengths.items():
        a=bpy.data.actions.new(name);a.use_fake_user=True;arm.animation_data.action=a
        frames=np.sort(np.r_[np.arange(T+1),.05,T-.05]);samples=[pose(name,t) for t in frames]
        source=accessor(frames/30,'SCALAR')
        anim=dict(name=name,channels=[],samplers=[]);g['animations'].append(anim)
        def channel(n,path,vals):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=path)))
            anim['samplers'].append(dict(input=source,output=accessor(vals,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        for n,(par,h,_) in bones.items():
            pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
            node=g['nodes'][ids[n]];x,y,z,q=node.get('rotation',(0,0,0,1));base=Quaternion((q,x,y,z))
            rots=[];locs=[];prior=None
            def rotation(p):
                r=local[n]
                return Matrix(r.T@(p.R(par).T if par else I)@p.R(n)@r).to_quaternion()
            q0=rotation(samples[0])
            delta=q0.rotation_difference(rotation(samples[1])).slerp(rotation(samples[-2]).rotation_difference(q0),.5)
            for i,(t,p) in enumerate(zip(frames,samples)):
                t=float(t)
                r=local[n]
                qr=rotation(p)
                # Match the velocity on the two sides of the wrap exactly.
                if i in (1,len(frames)-2):qr=q0@(delta if i==1 else delta.inverted())
                if prior and qr.dot(prior)<0:qr.negate()
                prior=qr
                pb.rotation_quaternion=qr;pb.keyframe_insert('rotation_quaternion',frame=t,group=n)
                qn=base@qr;rots.append([qn.x,qn.y,qn.z,qn.w])
                if n in ('root','hips','hill'):
                    pos=p.at(n)
                    if i in (1,len(frames)-2):
                        pos=samples[0].at(n)+(.5 if i==1 else -.5)*(samples[1].at(n)-samples[-2].at(n))
                    vec=r.T@(pos-h)
                    pb.location=vec;pb.keyframe_insert('location',frame=t,group=n)
                    locs.append(Vector(node.get('translation',(0,0,0)))+base@Vector(vec))
            channel(n,'rotation',rots)
            if locs:channel(n,'translation',locs)
        for layer in a.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for k in fc.keyframe_points:k.interpolation='LINEAR'
        print(name,T,'max planted residual (mm)',round(1000*max([f.err[k] for f in samples for k in f.err if f.contact[k]]),4))
        arm.animation_data.action=None
    for pb in arm.pose.bones:pb.matrix_basis=Matrix.Identity(4)
    sc.frame_set(0)
    g['buffers'][0]['byteLength']=len(buf)
    s=json.dumps(g,separators=(',',':')).encode('utf8');s+=b' '*(-len(s)%4);buf+=b'\0'*(-len(buf)%4)
    with open('out/sw-allbearer.glb','wb') as fp:
        fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/allbearer.blend'))
    print('exported',time.time()-start)

def shoot(ms,mat):
    for ob in sc.objects:ob.hide_render=True
    sc.render.engine='BLENDER_WORKBENCH'
    sc.display.shading.light='FLAT';sc.display.shading.color_type='TEXTURE'
    sc.display.shading.show_shadows=False;sc.display.shading.show_cavity=False;sc.display.shading.show_object_outline=False
    sc.display.render_aa='8'
    sc.render.film_transparent=True;sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
    sc.view_settings.view_transform='Standard';sc.render.resolution_percentage=100
    cam=bpy.data.cameras.new('Proof');cam.type='ORTHO';cam.clip_start=.01;cam.clip_end=160
    co=bpy.data.objects.new('Proof',cam);sc.collection.objects.link(co);sc.camera=co;co.location=(0,-45,0);co.rotation_euler=(pi/2,0,0)
    for label,shots in plates():
        P=[];F=[];U=[];off=0;total=sum(s[4] for s in shots);left=-total/2
        for p,idx,az,el,w,h,scale,focus in shots:
            r=rz(az)@rx(-el)
            V=[(p.skin(ms[j]) if p else ms[j].V)@r for j in idx]
            allv=np.vstack(V);center=np.array(focus)@r if focus is not None else (allv.max(0)+allv.min(0))*.5
            if not scale:scale=.916*min(w/np.ptp(allv[:,0]),h/np.ptp(allv[:,2]))
            for j,pts in zip(idx,V):
                P.append(((pts-center)*scale+v(left+w*.5,0,0))*.01)
                F.append(ms[j].F+off);U.append(ms[j].UV);off+=len(pts)
            left+=w
        ob=mesh('Plate',np.vstack(P),np.vstack(F),np.vstack(U),mat)
        cam.ortho_scale=.01*max(h,total)
        sc.render.resolution_x=total*2;sc.render.resolution_y=h*2
        sc.render.filepath=os.path.abspath('tmp/'+label+'.png');bpy.ops.render.render(write_still=True)
        bpy.data.objects.remove(ob,do_unlink=True)
    print('all proofs',round(time.time()-start,2))
ms=[body(),hill(),lump()]
mat=material(atlas(ms,ref))
arm=skin(ms,mat);animated(arm)
shoot(ms,mat)
