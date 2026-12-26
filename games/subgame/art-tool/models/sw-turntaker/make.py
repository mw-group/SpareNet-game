"""Run with node blender.mjs make.py from this folder. Blender 5.1."""
import bpy,os,sys,json,struct,time,subprocess
from pathlib import Path
from mathutils import Matrix,Vector,Quaternion
from mathutils.bvhtree import BVHTree
base=Path(__file__).resolve().parent
os.chdir(base)
sys.path.insert(0,str(base))
from brush import *

start=time.time()
os.makedirs('out',exist_ok=True)
os.makedirs('tmp',exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=30;sc.frame_start=0;sc.frame_end=90
sc.view_settings.view_transform='Standard'
def load(path):
    im=bpy.data.images.load(str(base/path))
    im.colorspace_settings.name='Non-Color'
    return np.array(im.pixels[:],dtype='f').reshape(im.size[1],im.size[0],4)[::-1,:,:3].astype(float)@V(.299,.587,.114)*255
def texture():
    value=bake(load('pigment.png'),load('concept.png'))
    img=bpy.data.images.new('In turns',1024,1024,alpha=False)
    buf=np.ones((1024,1024,4),'f');buf[:,:,:3]=value[::-1,:,None]/255
    img.pixels.foreach_set(buf.ravel())
    img.file_format='JPEG'
    img.filepath_raw=str(base/'tmp/ink.jpg')
    img.save(quality=98)
    mat=bpy.data.materials.new('Soot and chalk')
    mat.use_nodes=True
    tree=mat.node_tree
    t=tree.nodes.new('ShaderNodeTexImage')
    t.image=bpy.data.images.load(str(base/'tmp/ink.jpg'))
    tree.links.new(t.outputs['Color'],tree.nodes.get('Principled BSDF').inputs['Base Color'])
    tree.nodes.active=t
    return mat
offs={key: O if key in handles else X*(-.995 if key.startswith('a-') else .995 if key.startswith('b-') else 0) for key in bind}
def armature():
    data=bpy.data.armatures.new('sw-turntaker')
    obj=bpy.data.objects.new(data.name,data)
    bpy.context.collection.objects.link(obj)
    bpy.context.view_layer.objects.active=obj
    obj.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for name,p in bind.items():
        eb=data.edit_bones.new(name);eb.head=p+offs[name];eb.tail=tails[name]+offs[name]
        if parents[name]:eb.parent=data.edit_bones[parents[name]]
    bpy.ops.object.mode_set(mode='OBJECT')
    bpy.context.view_layer.update()
    return obj
def shell(m,mat,arm):
    me=bpy.data.meshes.new(m.name)
    off=offs.get(m.name+'-root',O)
    me.from_pydata((m.P+off).tolist(),[],m.F.tolist())
    me.update()
    uv=me.uv_layers.new()
    uv.data.foreach_set('uv',((m.UV/1024*[1,-1]+[0,1])).astype('f').ravel())
    me.materials.append(mat)
    for p in me.polygons:p.use_smooth=True
    ob=bpy.data.objects.new(m.name,me)
    bpy.context.collection.objects.link(ob)
    ob.parent=arm;ob.modifiers.new('Carry','ARMATURE').object=arm
    for n,w in zip(bind,m.W.T):
        group=ob.vertex_groups.new(name=n)
        for j in np.where(w>0)[0]:group.add([int(j)],float(w[j]),'REPLACE')
    tree=BVHTree.FromPolygons(m.P.tolist(),m.F.tolist(),all_triangles=True)
    hits=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(m.F[i])&set(m.F[j])]
    close=[]
    neighbors=[set() for p in m.P]
    for t in m.F:
        for i in t:neighbors[i].update(t)
    for i,v in enumerate(me.vertices):
        for q,n,k,d in tree.find_nearest_range(m.P[i],.006):
            if not neighbors[i].intersection(m.F[k]) and n.dot(v.normal)>.6:close.append((i,k,round(d,4)))
    print(m.name,len(m.P),'vertices',len(me.polygons),'triangles. bind intersections',len(hits),'close',len(close),close[:6])
    return ob
def glb(file):
    with open(file,'rb') as fp:
        fp.seek(12);n,_=struct.unpack('<II',fp.read(8));g=json.loads(fp.read(n));fp.read(8)
        return g,bytearray(fp.read())
def write(g,buf):
    g['buffers'][0]['byteLength']=len(buf)
    header=json.dumps(g,separators=(',',':')).encode()
    header+=b' '*(-len(header)%4)
    buf+=b'\0'*(-len(buf)%4)
    with open('out/sw-turntaker.glb','wb') as fp:
        fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(header)+len(buf),len(header),b'JSON')+header+struct.pack('<I4s',len(buf),b'BIN\0')+buf)

def animate(arm):
    g,buf=glb('tmp/skin.glb')
    g['extensionsUsed']=['KHR_materials_unlit']
    g['materials'][0]['extensions']={'KHR_materials_unlit':{}}
    g['materials'][0]['doubleSided']=True
    assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
    ids={n['name']:i for i,n in enumerate(g['nodes'])}
    init={n:dict(g['nodes'][ids[n]]) for n in bind}
    R={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
    arm.animation_data_create()
    def access(a,kind):
        arr=np.asarray(a,'<f4')
        buf.extend(b'\0'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=arr.nbytes))
        buf.extend(arr.tobytes())
        entry=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(arr),componentType=5126)
        if kind=='SCALAR':entry.update(min=[float(arr.min())],max=[float(arr.max())])
        g['accessors'].append(entry)
        return len(g['accessors'])-1
    g['animations']=[]
    for clip,N in lengths.items():
        act=bpy.data.actions.new(clip);act.use_fake_user=True
        arm.animation_data.action=act
        slot=act.slots.new('OBJECT',arm.name)
        arm.animation_data.action_slot=slot
        bag=act.layers.new('IK bake').strips.new(type='KEYFRAME').channelbags.new(slot)
        times=np.unique(np.r_[np.arange(0,N+.01,.5 if clip.startswith('walk') else 1.),.0625,N-.0625])
        poses=[evaluate(clip,t) for t in times]
        anim=dict(name=clip,channels=[],samplers=[])
        g['animations'].append(anim)
        source=access(times/30,'SCALAR')
        def channel(n,path,values):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=path)))
            anim['samplers'].append(dict(input=source,output=access(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
            if clip=='carries':g['nodes'][ids[n]][path]=list(map(float,values[0]))
        def curves(path,vs):
            for j,col in enumerate(np.array(vs).T):
                fc=bag.fcurves.new(pb.path_from_id(path),index=j)
                fc.keyframe_points.add(len(times))
                fc.keyframe_points.foreach_set('co',np.stack([times,col],1).astype('f').ravel())
                for pt in fc.keyframe_points:pt.interpolation='LINEAR'
                fc.update()
        for n,p in parents.items():
            pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
            node=init[n]
            x,y,z,w=node.get('rotation',[0,0,0,1])
            basis=Quaternion((w,x,y,z))
            Q=[];L=[]
            for f in poses:
                a,r=f[n];b,s=f[p] if p else (O,I)
                q=Matrix(R[n].T@s.T@r@R[n]).to_quaternion()
                if Q and q.dot(Q[-1])<0:q.negate()
                Q.append(q)
                delta=bind[n]+offs[n]-bind[p]-offs[p] if p else O
                L.append(R[n].T@(s.T@(a-b)-delta))
            # Mirror the small incoming / outgoing increments in quaternion space.
            right=Q[0].rotation_difference(Q[1])
            left=Q[-2].rotation_difference(Q[-1])
            delta=right.slerp(left,.5)
            Q[1]=Q[0]@delta;Q[-2]=Q[-1]@delta.inverted()
            delta=(L[1]-L[-2])*.5
            L[1]=L[0]+delta;L[-2]=L[-1]-delta
            curves('rotation_quaternion',Q)
            rotations=[]
            for q in Q:
                z=basis@q
                rotations.append([z.x,z.y,z.z,z.w])
            channel(n,'rotation',rotations)
            if n=='root' or n.endswith('-root') or n in handles:
                curves('location',L)
                channel(n,'translation',[Vector(node.get('translation',(0,0,0)))+basis@Vector(v) for v in L])
            else:assert np.max(np.abs(L))<1e-4,(n,np.max(np.abs(L)))
        print(clip,act.frame_range[:],len(times),'baked samples')
        arm.animation_data.action=None
    write(g,buf)
    arm.animation_data.action=bpy.data.actions['carries']
    sc.frame_set(0)
    bpy.context.view_layer.update()

def flat_render(obs,models,mat):
    # Inspect skinning directly in Blender, then lay out several views in one exposure.
    deps=bpy.context.evaluated_depsgraph_get()
    for ob,m in zip(obs,models):
        q=ob.evaluated_get(deps)
        actual=np.array([v.co[:] for v in q.data.vertices])
        print('blender pose error',m.name,np.abs(actual-m.deform(evaluate('carries',0))).max())
    for o in obs:o.hide_render=True
    for j,a in enumerate([0,45,90,135,180,-45,-90,-135]):
        f=evaluate('carries' if j<5 else 'carries2',0)
        for m,o in zip(models,obs):
            p=m.deform(f)@rz(-a).T+V((j%4-1.5)*1.83,0,1.28-(j//4)*2.56)
            q=bpy.data.objects.new('Proof',o.data.copy())
            q.data.vertices.foreach_set('co',p.astype('f').ravel());q.data.update()
            bpy.context.collection.objects.link(q)
    ca=bpy.data.cameras.new('proof');ca.type='ORTHO';ca.ortho_scale=7.32
    cam=bpy.data.objects.new('proof',ca);bpy.context.collection.objects.link(cam)
    cam.location=(0,-15,1.54);cam.rotation_euler=(radians(88.5),0,0);sc.camera=cam
    sc.render.resolution_x=1600;sc.render.resolution_y=1120;sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG';sc.render.filepath=str(base/'tmp/blender.png')
    sc.world=bpy.data.worlds.new('Grey');sc.world.color=(.31,)*3
    sc.render.engine='BLENDER_WORKBENCH'
    sh=sc.display.shading;sh.light='FLAT';sh.color_type='TEXTURE';sh.show_shadows=False;sh.show_specular_highlight=False;sh.show_cavity=False;sh.show_object_outline=False
    bpy.ops.render.render(write_still=True)
mat=texture();models=build()
arm=armature()
objects=[shell(m,mat,arm) for m in models]
bpy.context.view_layer.update()
bpy.ops.export_scene.gltf(filepath=str(base/'tmp/skin.glb'),export_format='GLB',export_animations=False,export_yup=True,export_image_format='JPEG',export_jpeg_quality=98,export_skins=True,export_attributes=False,export_normals=True,export_texcoords=True,export_all_influences=False,export_rest_position_armature=True)
animate(arm)
bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(base/'tmp/work.blend'))
flat_render(objects,models,mat)
if Path('sheet.py').exists():
    subprocess.run(['/opt/homebrew/bin/python3','sheet.py'],check=True)
print('Finished in',time.time()-start)
