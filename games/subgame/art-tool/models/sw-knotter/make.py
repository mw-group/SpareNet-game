"""Build in Blender 5.1 with node blender.mjs make.py
The independent checker and print compositor can also be rerun with python3.
"""
import os,sys,struct,json,subprocess
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,bmesh
from mathutils import Matrix,Vector,Quaternion
from mathutils.bvhtree import BVHTree
import paint
from motion import *
from pathlib import Path

bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.fps=30
sc.frame_start=0;sc.frame_end=90
sc.view_settings.view_transform='Standard'
root=Path(__file__).resolve().parent
os.chdir(root)
Path('out').mkdir(exist_ok=True);Path('tmp').mkdir(exist_ok=True)
raw=bpy.data.images.load(str(root/'ink.png'))
print('Source image',raw.size[:])
if raw.size[:]!= (1254,1254):raw.scale(1254,1254)
ink=np.empty(1254*1254*4,'f')
raw.pixels.foreach_get(ink)
ink=ink.reshape(1254,1254,4)[::-1,:,:3]@v(76,150,29)
bpy.data.images.remove(raw)
m=make()
tex,uv=paint.bake(m,ink)
uv=uv/1024;uv[:,:,1]=1-uv[:,:,1]
img=bpy.data.images.new('Tally',width=1024,height=1024,alpha=False)
px=np.ones((1024,1024,4),'f');px[:,:,:3]=tex[::-1,:,None]/255.
img.pixels.foreach_set(px.ravel())
img.filepath_raw=str(root/'tmp/tally.jpg');img.file_format='JPEG'
img.save(quality=98)
bpy.data.images.remove(img)
img=bpy.data.images.load(str(root/'tmp/tally.jpg'))
mat=bpy.data.materials.new('Tally');mat.use_nodes=True
nt=mat.node_tree
bsdf=nt.nodes.get('Principled BSDF')
bsdf.inputs['Roughness'].default_value=1.
node=nt.nodes.new('ShaderNodeTexImage');node.image=img
nt.nodes.active=node;nt.links.new(node.outputs['Color'],bsdf.inputs['Base Color'])
def geo(name,xyz):
    me=bpy.data.meshes.new(name)
    me.from_pydata(xyz.tolist(),[],m.f.tolist())
    me.update()
    layer=me.uv_layers.new(name='Ink')
    layer.data.foreach_set('uv',uv.astype('f').ravel())
    me.materials.append(mat)
    me.polygons.foreach_set('use_smooth',np.ones(len(m.f),bool))
    ob=bpy.data.objects.new(name,me);sc.collection.objects.link(ob)
    return ob
body=geo('body',m.p)
def audit():
    bm=bmesh.new();bm.from_mesh(body.data)
    bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
    tree=BVHTree.FromBMesh(bm)
    print('Non-manifold edges',sum(not e.is_manifold for e in bm.edges))
    tight=[]
    for a in bm.verts:
        for co,n,i,d in tree.find_nearest_range(a.co,.006):
            f=bm.faces[i]
            if a in f.verts or a.normal.dot(n)<.60:continue
            if any(e.other_vert(a) in f.verts for e in a.link_edges):continue
            tight.append((a.index,i,round(d*1000,3)))
    print('Clearance violations',len(tight),tight[:30])
    def distinct(i,j):return i<j and not set(m.f[i])&set(m.f[j])
    print('Rest crosses',[(i,j) for i,j in tree.overlap(tree) if distinct(i,j)][:12])
    coords=[(*q,0) for q in uv.reshape(-1,2)]
    uvtree=BVHTree.FromPolygons(coords,np.arange(len(coords)).reshape(-1,3).tolist(),all_triangles=True)
    print('UV crosses',[(i,j) for i,j in uvtree.overlap(uvtree) if distinct(i,j)][:16])
    bm.free()
audit()
arm=bpy.data.objects.new('sw-knotter',bpy.data.armatures.new('sw-knotter'))
sc.collection.objects.link(arm)
bpy.context.view_layer.objects.active=arm
arm.select_set(True)
bpy.ops.object.mode_set(mode='EDIT')
for name,(parent,a,b) in bones.items():
    e=arm.data.edit_bones.new(name)
    e.head=a;e.tail=b
    e.align_roll(Vector(Y if abs(unit(b-a)@Y)<.95 else Z))
    if parent:e.parent=arm.data.edit_bones[parent]
bpy.ops.object.mode_set(mode='OBJECT')
body.parent=arm
body.modifiers.new('sw-knotter','ARMATURE').object=arm
for n in bones:body.vertex_groups.new(name=n)
for i,d in enumerate(m.w):
    assert len(d)<=4 and abs(sum(d.values())-1)<1e-7
    for n,w in d.items():body.vertex_groups[n].add([i],w,'REPLACE')
bpy.context.view_layer.update()
bpy.ops.export_scene.gltf(filepath=str(root/'tmp/rig.glb'),export_format='GLB',export_animations=False,export_yup=True,export_image_format='JPEG',export_jpeg_quality=98,export_skins=True,export_attributes=False,export_normals=True,export_texcoords=True,export_all_influences=False,export_rest_position_armature=True)
# preserve the armature and inverse bind from Blender. As on the hero, publish
# the baked keys explicitly to retain uneven/sub-frame timing and constant tracks.
blob=Path('tmp/rig.glb').read_bytes()
size=struct.unpack_from('<I',blob,12)[0]
g=json.loads(blob[20:20+size]);buf=bytearray(blob[28+size:])
g['animations']=[]
g['materials'][0].pop('doubleSided',None)
g['materials'][0]['pbrMetallicRoughness'].update(metallicFactor=0.,roughnessFactor=1.)
assert g['images'][0]['mimeType']=='image/jpeg'
ids={n['name']:i for i,n in enumerate(g['nodes'])}
print('Blender nodes',ids)
def accessor(data,kind):
    a=np.asarray(data,dtype='<f4')
    buf.extend(b'\0'*(-len(buf)%4))
    g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes))
    buf.extend(a.tobytes())
    rec=dict(bufferView=len(g['bufferViews'])-1,type=kind,count=len(a),componentType=5126)
    if kind=='SCALAR':rec.update(min=[float(a.min())],max=[float(a.max())])
    g['accessors'].append(rec)
    return len(g['accessors'])-1
def channel(n,path,values):
    ac['channels'].append(dict(sampler=len(ac['samplers']),target=dict(node=ids[n],path=path)))
    ac['samplers'].append(dict(input=timeline,output=accessor(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
R={n:np.array(b.matrix_local.to_3x3()) for n,b in arm.data.bones.items()}
arm.animation_data_create()
def inspect_pose(P):
    xyz=deformed(m,P)
    tree=BVHTree.FromPolygons(xyz.tolist(),m.f.tolist(),all_triangles=True)
    pairs=[(int(i),int(j)) for i,j in tree.overlap(tree) if i<j and not set(m.f[i])&set(m.f[j])]
    return len(pairs),xyz[:,2].min(),[(str(m.names[i]),str(m.names[j])) for i,j in pairs[:1]]
for name,(L,fn) in tracks.items():
    duration=L/30
    action=bpy.data.actions.new(name);action.use_fake_user=True
    arm.animation_data.action=action
    T=np.arange(0,L+.0001,.25 if name=='shuffles' else 1.)
    T=np.unique(np.r_[T,.05,L-.05])
    P=[fn(m,t) for t in T]
    ac=dict(name=name,channels=[],samplers=[])
    g['animations'].append(ac)
    timeline=accessor(T/30,'SCALAR')
    stats=[inspect_pose(p) for p in P]
    print('Skin',name,'min z',min(d[1] for d in stats),'intersections',[(float(t),n,what) for t,(n,_,what) in zip(T,stats) if n][:32])
    for n,(parent,head,tail) in bones.items():
        bone=arm.pose.bones[n];bone.rotation_mode='QUATERNION'
        rec=g['nodes'][ids[n]]
        x,y,z,w=rec.get('rotation',[0,0,0,1])
        rest=Quaternion((w,x,y,z))
        def local(p):
            if n=='root':return Quaternion()
            return Matrix(R[n].T@p.r(parent).T@p.r(n)@R[n]).to_quaternion()
        qs=[local(p) for p in P]
        left=qs[-2].rotation_difference(qs[0]);right=qs[0].rotation_difference(qs[1])
        tangent=left.slerp(right,.5)
        qs[1]=qs[0]@tangent;qs[-2]=qs[0]@tangent.inverted()
        vals=[];locs=[]
        for j,(t,p,q) in enumerate(zip(T,P,qs)):
            if j and q.dot(qs[j-1])<0:q.negate()
            bone.rotation_quaternion=q
            bone.keyframe_insert('rotation_quaternion',frame=float(t),group=n)
            value=rest@q
            vals.append((value.x,value.y,value.z,value.w))
            if n=='hips':
                d=p.pos(n)-head
                if j in (1,len(T)-2):
                    vel=(P[1].pos(n)-P[-2].pos(n))*.5
                    d=P[0].pos(n)-head+(vel if j==1 else -vel)
                loc=Vector(R[n].T@d);bone.location=loc
                bone.keyframe_insert('location',frame=float(t),group=n)
                locs.append(Vector(rec['translation'])+rest@loc)
        channel(n,'rotation',vals)
        if locs:channel(n,'translation',locs)
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for fc in bag.fcurves:
                    for kp in fc.keyframe_points:kp.interpolation='LINEAR'
    print('Action',action.name,action.frame_range[:])
    arm.animation_data.action=None
g['buffers'][0]['byteLength']=len(buf)
s=json.dumps(g,separators=(',',':')).encode();s+=b' '*(-len(s)%4)
buf+=b'\0'*(-len(buf)%4)
Path('out/sw-knotter.glb').write_bytes(struct.pack('<4sIII4s',b'glTF',2,28+len(s)+len(buf),len(s),b'JSON')+s+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
for b in arm.pose.bones:b.matrix_basis=Matrix.Identity(4)
arm.animation_data.action=bpy.data.actions['knots']
sc.frame_set(0);bpy.context.view_layer.update()
ev=body.evaluated_get(bpy.context.evaluated_depsgraph_get())
print('Baked vs analytic',np.max(abs(np.array([a.co[:] for a in ev.data.vertices])-deformed(m,knots(m,0)))))
img.pack()
# Skip the desktop thumbnail side effect in this restricted workspace.
prefs=bpy.context.preferences
if hasattr(prefs.filepaths,'file_preview_type'):prefs.filepaths.file_preview_type='NONE'
prefs.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(root/'tmp/work.blend'))
# All views in one supersampled flat Blender render. The same positions used for
# the IK bake supply the stress tests, which are intentionally not action clips.
body.hide_render=True
cols=7;rows=6;tile=832
plan=[]
def place(xyz,az=0,el=4,dist=0):
    R=turn(az)@pitch(-el)
    a=(xyz-v(0,0,.569))@R
    if dist:
        # cropped perspective at the stated eye distance, aim at mid body
        a[:,[0,2]]*=dist/(dist+a[:,1:2])
    lo=a.min(axis=0);hi=a.max(axis=0);mid=(lo+hi)*.5
    scale=.943/max((hi-lo)[0],(hi-lo)[2])
    j=len(plan)
    plan.append(dict(scale=float(scale*tile),mid=float(mid[2]),base=float((.5+scale*(mid[2]-lo[2]))*tile)))
    a=(a-mid)*scale
    a+=v(j%cols+.5-cols/2,0,rows/2-.5-j//cols)
    geo('Study %02d'%j,a)
for az in [0,90,180,-39,45,135,225,270]:place(m.p,az,3)
for dist in [3,10]:
    for a in [0,180]:place(m.p,a,2,dist)
for mode,ang,el in zip(modes,[13,19,70,49,-78,83],[7,5,7,7,9,6]):
    p=challenge(m,mode);print('Stress',mode,inspect_pose(p))
    place(deformed(m,p),ang,el)
for name,(L,fn) in tracks.items():
    for i in range(10):
        t=L*i/10
        place(deformed(m,fn(m,t)), -4 if name=='knots' else 61,8)
place(m.p,-19,14);place(m.p,155,15);place(m.p,0,0);place(m.p,105,7)
Path('tmp/layout.json').write_text(json.dumps(dict(cols=cols,rows=rows,tile=tile,views=plan)))
cam=bpy.data.objects.new('Proof',bpy.data.cameras.new('Proof'))
sc.collection.objects.link(cam);sc.camera=cam
cam.data.type='ORTHO';cam.data.ortho_scale=cols
cam.location=(0,-10,0);cam.rotation_euler=(pi/2,0,0)
sc.render.resolution_x=tile*cols;sc.render.resolution_y=tile*rows
sc.render.resolution_percentage=100;sc.render.film_transparent=True
sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
sc.render.filepath=str(root/'tmp/contact.png')
sc.render.engine='BLENDER_WORKBENCH'
sh=sc.display.shading;sh.light='FLAT';sh.color_type='TEXTURE'
sh.show_shadows=False;sh.show_cavity=False;sh.show_object_outline=False;sh.show_specular_highlight=False
sc.display.render_aa='8'
try:bpy.ops.render.render(write_still=True)
except Exception as ex:
    print('Using CPU emission',ex)
    sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=3;sc.cycles.use_denoising=False
    em=nt.nodes.new('ShaderNodeEmission');nt.links.new(node.outputs['Color'],em.inputs[0])
    nt.links.new(em.outputs[0],nt.nodes.get('Material Output').inputs['Surface'])
    bpy.ops.render.render(write_still=True)
for script in ('print_sheet.py','verify.py','interframe.py'):
    subprocess.run(['/opt/homebrew/bin/python3',script],check=True,cwd=root)
