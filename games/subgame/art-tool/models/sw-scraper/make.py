"""Run in this directory with node blender.mjs make.py
Then run python3 sheet.py for the independent playback proof."""
import os,sys,json,struct
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy,bmesh
from mathutils import Matrix,Quaternion,Vector
from mathutils.bvhtree import BVHTree
from motion import *
import wash
B=np.diag([1.,-1.,1.])
def create_material(rgb):
    img=bpy.data.images.new('Scraper wash',1024,1024,alpha=False)
    px=np.ones((1024,1024,4),dtype='f')
    px[:,:,:3]=rgb[::-1]/255.
    img.pixels.foreach_set(px.ravel())
    img.filepath_raw=os.path.abspath('tmp/scraper.jpg')
    img.file_format='JPEG'
    img.save(quality=98)
    im=bpy.data.images.load(img.filepath_raw)
    mat=bpy.data.materials.new('Lampblack')
    mat.use_nodes=True
    tree=mat.node_tree
    tex=tree.nodes.new('ShaderNodeTexImage')
    tex.image=im
    tree.nodes.active=tex
    tree.links.new(tex.outputs['Color'],tree.nodes.get('Principled BSDF').inputs['Base Color'])
    return mat
def geom(name,p,f,uv,mat):
    me=bpy.data.meshes.new(name)
    me.from_pydata((p@B*.001).tolist(),[],f[:,::-1].tolist())
    me.update()
    layer=me.uv_layers.new(name='UVMap')
    xy=uv[:,::-1].reshape(-1,2)/1024.
    xy[:,1]=1-xy[:,1]
    layer.data.foreach_set('uv',xy.astype('f').ravel())
    me.materials.append(mat)
    ob=bpy.data.objects.new(name,me)
    bpy.context.collection.objects.link(ob)
    me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),dtype=bool))
    return ob
def check(obj):
    bm=bmesh.new();bm.from_mesh(obj.data)
    bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
    assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
    tree=BVHTree.FromBMesh(bm)
    near=[]
    for v in bm.verts:
        for _,n,i,d in tree.find_nearest_range(v.co,.006):
            f=bm.faces[i]
            if v in f.verts or n.dot(v.normal)<.65:continue
            if any(e.other_vert(v) in f.verts for e in v.link_edges):continue
            near.append((v.index,i,round(d,6)))
    def separate(i,j):return i<j and not set(bm.faces[i].verts)&set(bm.faces[j].verts)
    overlaps=[(i,j) for i,j in tree.overlap(tree) if separate(i,j)]
    print(obj.name,'triangles',len(bm.faces),'near',len(near),near[:6],'crosses',len(overlaps),overlaps[:6],'volume',round(bm.calc_volume(signed=True),4))
    bm.free()
def rig(objects):
    arm=bpy.data.objects.new('sw-scraper',bpy.data.armatures.new('sw-scraper'))
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active=arm
    arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(parent,p,q) in bones.items():
        b=arm.data.edit_bones.new(n)
        b.head=B@p*.001;b.tail=B@q*.001
        b.align_roll(Vector(B@(Y if abs(unit(q-p)@Y)<.89 else Z)))
        if parent:b.parent=arm.data.edit_bones[parent]
    bpy.ops.object.mode_set(mode='OBJECT')
    for obj,m in objects:
        obj.parent=arm
        obj.modifiers.new('sw-scraper','ARMATURE').object=arm
        groups={n:obj.vertex_groups.new(name=n) for n in bones}
        for j,w in enumerate(m.w):
            assert len(w)<=4 and abs(sum(w.values())-1)<1e-6
            for n,a in w.items():groups[n].add([j],a,'REPLACE')
    bpy.context.view_layer.update()
    return arm
def save_glb(g,buf):
    buf+=b'\0'*(-len(buf)%4)
    g['buffers'][0]['byteLength']=len(buf)
    meta=json.dumps(g,separators=(',',':')).encode()
    meta+=b' '*(-len(meta)%4)
    with open('out/sw-scraper.glb','wb') as fp:
        fp.write(struct.pack('<4sIII4s',b'glTF',2,28+len(meta)+len(buf),len(meta),b'JSON')+meta+struct.pack('<I4s',len(buf),b'BIN\0')+buf)
def publish(arm):
    # Emit the Blender mesh/skin, retain the exact fractional samples on export.
    bpy.ops.export_scene.gltf(filepath=os.path.abspath('tmp/skin.glb'),export_format='GLB',export_animations=False,export_yup=True,export_image_format='JPEG',export_jpeg_quality=98,export_skins=True,export_attributes=False,export_normals=True,export_texcoords=True,export_all_influences=False,export_rest_position_armature=True)
    raw=open('tmp/skin.glb','rb').read()
    size=struct.unpack_from('<I',raw,12)[0]
    g=json.loads(raw[20:20+size]);buf=bytearray(raw[28+size:])
    assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
    g['materials'][0].update(doubleSided=False,extensions={'KHR_materials_unlit':{}})
    g['extensionsUsed']=['KHR_materials_unlit']
    ids={n['name']:i for i,n in enumerate(g['nodes']) if i in g['skins'][0]['joints']}
    print(ids)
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
    for name,N in lengths.items():
        a=bpy.data.actions.new(name);a.use_fake_user=True;arm.animation_data.action=a
        ts=times(name)
        anim=dict(name=name,channels=[],samplers=[])
        g['animations'].append(anim)
        source=access(ts/30,'SCALAR')
        def channel(n,path,values):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=path)))
            anim['samplers'].append(dict(input=source,output=access(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        poses=[evaluate(name,t) for t in ts]
        for n,(parent,p,q) in bones.items():
            pb=arm.pose.bones[n]
            pb.rotation_mode='QUATERNION'
            node=g['nodes'][ids[n]]
            x,y,z,w=node.get('rotation',[0,0,0,1])
            basis=Quaternion((w,x,y,z))
            qprev=None;rotations=[];locations=[]
            def key(f):
                rel=f.r[parent].T@f.r[n] if parent else I
                return Matrix(R[n].T@B@rel@B@R[n]).to_quaternion()
            def loc(f):
                delta=f.r[parent].T@(f.p[n]-f.p[parent])-(p-bones[parent][1])
                return R[n].T@B@delta*.001
            for index,(t,f) in enumerate(zip(ts,poses)):
                qr=key(f)
                seam=index in (1,len(ts)-2)
                if seam:
                    base=key(poses[0])
                    tangent=base.rotation_difference(key(poses[1])).slerp(key(poses[-2]).rotation_difference(base),.5)
                    qr=base@(tangent if index==1 else tangent.inverted())
                if qprev is not None and qr.dot(qprev)<0:qr.negate()
                qprev=qr
                pb.rotation_quaternion=qr
                pb.keyframe_insert('rotation_quaternion',frame=float(t),group=n)
                qnode=basis@qr
                rotations.append([qnode.x,qnode.y,qnode.z,qnode.w])
                if n in ['hips','leak']:
                    v=loc(f)
                    if seam:v=loc(poses[0])+(loc(poses[1])-loc(poses[-2]))*(.5 if index==1 else -.5)
                    pb.location=v
                    pb.keyframe_insert('location',frame=float(t),group=n)
                    locations.append(Vector(node.get('translation',(0,0,0)))+basis@Vector(v))
            channel(n,'rotation',rotations)
            if locations:channel(n,'translation',locations)
        for layer in a.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for kp in fc.keyframe_points:kp.interpolation='LINEAR'
        print('baked',name,a.frame_range[:])
        arm.animation_data.action=None
    save_glb(g,buf)
    for pb in arm.pose.bones:pb.matrix_basis=Matrix.Identity(4)
    bpy.context.scene.frame_set(0)
    bpy.data.objects['flat'].hide_set(True)
    if hasattr(bpy.context.preferences.filepaths,'file_preview_type'):
        bpy.context.preferences.filepaths.file_preview_type='NONE'
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('tmp/scraper.blend'))
def contact(skins,mat):
    # Assemble all angles, stress poses and time samples in one Workbench exposure.
    for ob in list(bpy.context.scene.objects):ob.hide_render=True
    scene=bpy.context.scene
    scene.render.engine='BLENDER_WORKBENCH'
    sh=scene.display.shading;sh.light='FLAT';sh.color_type='TEXTURE';sh.show_specular_highlight=False
    sh.show_shadows=False;sh.show_cavity=False;sh.show_object_outline=False
    scene.view_settings.view_transform='Standard'
    if not scene.world:scene.world=bpy.data.worlds.new('Paper')
    scene.world.color=(.38,.36,.335)
    camera=bpy.data.objects.new('Contact',bpy.data.cameras.new('Orthographic'))
    scene.collection.objects.link(camera)
    scene.camera=camera;camera.data.type='ORTHO';camera.data.ortho_scale=16.
    camera.location=(0,-12,0);camera.rotation_euler=(pi/2,0,0)
    scene.render.resolution_x=2400;scene.render.resolution_y=1680;scene.render.resolution_percentage=100
    V0=[];F=[];U=[];count=0
    def cell(pose,angle,xc,zc,width,height,flat=False):
        nonlocal count
        pairs=[]
        for m in (skins[0],skins[2 if flat else 1]):
            v=(pose.skin(m) if pose else m.p)@yaw(-angle).T@nod(-5).T
            pairs.append((m,v))
        v=np.concatenate([v for _,v in pairs]);mi=v.min(0);ma=v.max(0)
        sc=.93*min(width/(ma-mi)[0],height/(ma-mi)[2])
        for m,p in pairs:
            V0.append((p-.5*(ma+mi))*sc+[xc,0,zc]);F.append(count+m.f);U.append(m.uv);count+=len(m.p)
    for j,angle in enumerate([0,45,90,135,180,225,270,315,160,215]):
        cell(None,angle,(j%5-2)*3200,4090-2970*(j//5),3190,2950,j>=8)
    for j,(_,p,angle) in enumerate(extremes(skins)):
        cell(p,angle,(j-2.5)*2600,-1230,2580,1640)
    for i,(name,N) in enumerate(lengths.items()):
        for j in range(10):cell(evaluate(name,j*N/10),58,(j-4.5)*1598,-2650-i*1180,1590,1170)
    geom('proof',np.concatenate(V0),np.concatenate(F),np.concatenate(U),mat)
    scene.render.filepath=os.path.abspath('tmp/workbench.png')
    bpy.ops.render.render(write_still=True)
def main():
    os.makedirs('tmp',exist_ok=True);os.makedirs('out',exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene;scene.render.fps=30;scene.frame_start=0;scene.frame_end=66
    skins=allskins()
    mat=create_material(wash.bake(skins))
    objects=[(geom(m.name,m.p,m.f,m.uv,mat),m) for m in skins]
    for ob,m in objects:check(ob)
    arm=rig(objects)
    publish(arm)
    contact(skins,mat)
if __name__=='__main__':main()
