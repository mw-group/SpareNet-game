"""Rebuild with node blender.mjs make.py followed by python3 sheet.py.
The Blender pass creates the mesh, UVs, materials, skeleton and nine baked actions.
The second pass samples the published glTF directly, including skinning and interpolation."""
import os, sys, json, struct
from pathlib import Path
here=Path(__file__).resolve().parent
os.chdir(here)
sys.path.insert(0,str(here))
if __name__=='__main__' and Path(sys.argv[0]).name=='make.py' and 'bpy' not in sys.modules:
    # The standard host runner supplies Pillow for the final typography pass.
    import subprocess
    subprocess.run(['node','blender.mjs','make.py'],check=True)
    subprocess.run([sys.executable,'sheet.py'],check=True)
    sys.exit()
import bpy, bmesh
from mathutils import Matrix, Quaternion, Vector
from mathutils.bvhtree import BVHTree
from motion import *
import casting,paint,proof

def read(path):
    b=Path(path).read_bytes()
    n=struct.unpack_from('<I',b,12)[0]
    return json.loads(b[20:20+n]),bytearray(b[28+n:])
def pack(g,b,path):
    g['buffers'][0]['byteLength']=len(b)
    h=json.dumps(g,separators=(',',':')).encode()
    h+=b' '*(-len(h)%4);b+=b'\0'*(-len(b)%4)
    Path(path).write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(h)+len(b)+28,len(h),b'JSON')+h+struct.pack('<I4s',len(b),b'BIN\0')+b)
def image_file(p,path,fmt):
    sc=bpy.context.scene
    h,w=p.shape
    im=bpy.data.images.new('Wash',w,h,alpha=False,float_buffer=True)
    a=np.flipud(p).astype('f')/255
    col=np.where(a>.04045,((a+.055)/1.055)**2.4,a/12.92)
    pix=np.ones((h,w,4),'f')
    pix[:,:,:3]=col[:,:,None]
    im.pixels.foreach_set(pix.ravel())
    im.update()
    sc.render.image_settings.file_format=fmt
    sc.render.image_settings.color_mode='RGB';sc.render.image_settings.quality=98
    sc.view_settings.view_transform='Standard'
    im.save_render(str(here/path),scene=sc)
    bpy.data.images.remove(im)
def object_for(m,name,tex,rects):
    data=proof.rigged(m,rects)
    me=bpy.data.meshes.new(name)
    me.from_pydata(m.xyz,[],data[2].tolist());me.update()
    uv=me.uv_layers.new(name='Cast')
    coords=data[3]/1024
    coords[:,:,1]=1-coords[:,:,1]
    uv.data.foreach_set('uv',np.array(coords,dtype='f').flatten())
    for p in me.polygons:p.use_smooth=True
    ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob)
    mat=bpy.data.materials.new('Milk_glow' if name=='seed' else 'Cold lead')
    mat.use_nodes=True
    tree=mat.node_tree
    sh=tree.nodes.get('Principled BSDF')
    sh.inputs['Roughness'].default_value=1
    tx=tree.nodes.new('ShaderNodeTexImage');tx.image=tex;tx.location=(-480,380)
    tree.links.new(tx.outputs['Color'],sh.inputs['Base Color'])
    tree.nodes.active=tx
    ob.data.materials.append(mat)
    for j,n in enumerate(bind):
        grp=ob.vertex_groups.new(name=n)
        for a in np.unique(data[1][:,j]):
            if a:grp.add(np.where(data[1][:,j]==a)[0].tolist(),float(a),'REPLACE')
    print(name,len(me.polygons),'triangles',len(m.names),'closed castings',m.names)
    bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table();bm.faces.ensure_lookup_table()
    tree=BVHTree.FromBMesh(bm)
    hits=[(a,b) for a,b in tree.overlap(tree) if a<b and not set(bm.faces[a].verts)&set(bm.faces[b].verts)]
    tight=[]
    for a in bm.verts:
        for co,no,i,d in tree.find_nearest_range(a.co,.006):
            if a in bm.faces[i].verts or no.dot(a.normal)<.65:continue
            if any(e.other_vert(a) in bm.faces[i].verts for e in a.link_edges):continue
            tight.append((a.index,m.faces[i][0],round(d,5)))
    print('REST',len(hits),'crosses',hits[:8],len(tight),'under 6mm',tight[:20],sum(not e.is_manifold for e in bm.edges),'nonmanifold')
    # A flat BVH catches any UV triangle overlap independently of the packer.
    coords3=np.pad(data[3].reshape(-1,2),((0,0),(0,1)))
    uv_tree=BVHTree.FromPolygons(coords3.tolist(),np.arange(len(coords3)).reshape(-1,3).tolist(),all_triangles=True)
    overlap=[(a,b) for a,b in uv_tree.overlap(uv_tree) if a<b and not set(bm.faces[a].verts)&set(bm.faces[b].verts)]
    print('UV overlaps',len(overlap),overlap[:5])
    bm.free()
    return ob
def rig(objects):
    arm=bpy.data.objects.new('sw-miscast',bpy.data.armatures.new('sw-miscast'))
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active=arm;arm.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    for n,(p,a,b) in bones.items():
        j=arm.data.edit_bones.new(n);j.head=a;j.tail=b
        j.align_roll(Vector(bind[n][1][:,2]))
        if p:j.parent=arm.data.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    for n,j in arm.data.bones.items():
        assert np.allclose(np.array(j.matrix_local.to_3x3()),bind[n][1],atol=1e-5),n
    for ob in objects:
        ob.parent=arm
        ob.modifiers.new('Cast','ARMATURE').object=arm
    bpy.context.view_layer.update()
    return arm
def bake(arm,fn):
    g,buf=read(fn)
    ids={g['nodes'][i]['name']:i for i in g['skins'][0]['joints']}
    print('Export',ids,g['images'])
    assert len(g['images'])==1 and g['images'][0]['mimeType']=='image/jpeg'
    g['textures']=g['textures'][:1]
    for mat in g['materials']:
        mat['pbrMetallicRoughness']['baseColorTexture']['index']=0
        mat['extensions']={'KHR_materials_unlit':{}}
        mat.pop('doubleSided',None)
    g['extensionsUsed']=['KHR_materials_unlit']
    g['animations']=[]
    def acc(values,kind):
        a=np.asarray(values,dtype='<f4')
        buf.extend(b'\0'*(-len(buf)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(buf),byteLength=a.nbytes))
        buf.extend(a.tobytes())
        info=dict(bufferView=len(g['bufferViews'])-1,componentType=5126,type=kind,count=len(a))
        if kind=='SCALAR':info.update(min=[float(a.min())],max=[float(a.max())])
        g['accessors'].append(info)
        return len(g['accessors'])-1
    arm.animation_data_create()
    for name,length in DUR.items():
        loop=not name.startswith('melt')
        action=bpy.data.actions.new(name);action.use_fake_user=True;arm.animation_data.action=action
        times=np.arange(0,length+.01,.5 if name in SPEED or not loop else 1.)
        if loop:times=np.r_[0,.08,times[1:-1],length-.08,length]
        frames=[pose(name,t) for t in times]
        source=acc(times/30,'SCALAR')
        anim=dict(name=name,channels=[],samplers=[])
        g['animations'].append(anim)
        def channel(n,path,values):
            anim['channels'].append(dict(sampler=len(anim['samplers']),target=dict(node=ids[n],path=path)))
            anim['samplers'].append(dict(input=source,output=acc(values,'VEC4' if path=='rotation' else 'VEC3'),interpolation='LINEAR'))
        for n,(parent,H,_) in bones.items():
            node=g['nodes'][ids[n]];x,y,z,w=node.get('rotation',[0,0,0,1])
            Q=Quaternion((w,x,y,z));offset=Vector(node.get('translation',[0,0,0]))
            rot=[];loc=[];scale=[]
            B=bind[n][1]
            for f in frames:
                A,R=f[n];sz=np.linalg.norm(R,axis=0)
                if parent:
                    h,P=f[parent];p,U=bind[parent]
                    rotp=U@P.T
                    dl=B.T@(rotp@(A-h)+p-H)
                    dq=Matrix(B.T@rotp@(R/sz)).to_quaternion()
                else:dl=O;dq=Quaternion()
                if rot and rot[-1].dot(dq)<0:dq.negate()
                rot.append(dq);loc.append(dl);scale.append(sz)
            if loop:
                for a in (loc,scale):
                    step=(a[1]-a[-2])*.5
                    a[1]=a[0]+step;a[-2]=a[0]-step
                before=rot[-2].rotation_difference(rot[-1])
                after=rot[0].rotation_difference(rot[1])
                step=before.slerp(after,.5)
                rot[1]=rot[0]@step;rot[-2]=rot[-1]@step.inverted()
            pb=arm.pose.bones[n];pb.rotation_mode='QUATERNION'
            for t,q,vv,s in zip(times,rot,loc,scale):
                pb.location=vv;pb.rotation_quaternion=q;pb.scale=s
                for path in ('location','rotation_quaternion','scale'):
                    pb.keyframe_insert(path,frame=float(t),group=n)
            channel(n,'translation',[list(offset+Q@Vector(vv)) for vv in loc])
            channel(n,'rotation',[[r.x,r.y,r.z,r.w] for r in (Q@q for q in rot)])
            channel(n,'scale',scale)
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for fc in bag.fcurves:
                        for k in fc.keyframe_points:k.interpolation='LINEAR'
        arm.animation_data.action=None
        print('baked',name,action.frame_range[:])
    pack(g,buf,'out/sw-miscast.glb')
    arm.animation_data.action=bpy.data.actions['towers']
    bpy.context.scene.frame_set(0)
    # Save only project data. No desktop previews on the render worker.
    try:bpy.context.preferences.filepaths.file_preview_type='NONE'
    except (AttributeError,TypeError):pass
    bpy.ops.wm.save_as_mainfile(filepath=str(here/'tmp/miscast.blend'))
def workbench(data,objects):
    # One flat Workbench render of 15 views. These preview objects are built after export.
    sc=bpy.context.scene
    for ob in objects:ob.hide_render=True
    cam=bpy.data.cameras.new('Preview');cam.type='ORTHO';cam.ortho_scale=10.
    sc.camera=bpy.data.objects.new('Preview',cam);bpy.context.collection.objects.link(sc.camera)
    sc.camera.location=(0,0,10)
    for row,n in enumerate(['towers','spreads','crouches']):
        for col,deg in enumerate([0,45,90,135,180]):
            P=proof.skin(data,pose(n))@proof.eyes(deg,18 if row==2 else 7).T
            P-=(P.min(0)+P.max(0))/2;P*=min([.98,.604,.86][row],1.87/np.ptp(P[:,0]))
            P+=v(2*(col-2),[1.4,-.745,-2.12][row],0)
            me=bpy.data.meshes.new('Review')
            me.from_pydata(P.tolist(),[],data[2].tolist());me.update()
            uv=me.uv_layers.new(name='Cast')
            u=data[3]/1024;u[:,:,1]=1-u[:,:,1]
            uv.data.foreach_set('uv',u.astype('f').flatten())
            me.materials.append(objects[0].data.materials[0])
            bpy.context.collection.objects.link(bpy.data.objects.new('Review',me))
    sc.world=bpy.data.worlds.new('Slate');sc.world.color=(.19,.19,.19)
    sc.render.engine='BLENDER_WORKBENCH'
    shade=sc.display.shading;shade.light='FLAT';shade.color_type='TEXTURE';shade.background_type='WORLD'
    shade.show_shadows=False;shade.show_cavity=False;shade.show_object_outline=False
    sc.render.image_settings.file_format='PNG'
    sc.render.resolution_x=2400;sc.render.resolution_y=1440;sc.render.resolution_percentage=100
    sc.render.filepath=str(here/'tmp/workbench.png')
    bpy.ops.render.render(write_still=True)
def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc=bpy.context.scene;sc.render.fps=30;sc.frame_start=0;sc.frame_end=90
    (here/'out').mkdir(exist_ok=True);(here/'tmp').mkdir(exist_ok=True)
    meshes=casting.model()
    assert [len(m.faces) for m in meshes]==[2914,80]
    data,coords=proof.layout(meshes)
    from inspectmesh import margin
    margin(data)
    atlas=paint.paint(meshes,coords)
    image_file(atlas,'tmp/Miscast.jpg','JPEG')
    tex=bpy.data.images.load(str(here/'tmp/Miscast.jpg'));tex.pack()
    objects=[object_for(m,n,tex,coords) for m,n in zip(meshes,['body','seed'])]
    arm=rig(objects);fn=str(here/'tmp/bind.glb')
    bpy.ops.export_scene.gltf(filepath=fn,export_format='GLB',export_animations=False,export_yup=True,export_image_format='JPEG',export_jpeg_quality=98,export_skins=True,export_attributes=False,export_normals=True,export_texcoords=True,export_all_influences=False,export_rest_position_armature=True)
    bake(arm,fn)
    # Unlit motion contacts, in one background job.
    strips=[]
    for n,d in DUR.items():
        poses=[proof.skin(data,pose(n,t)) for t in np.linspace(0,d,10,endpoint=n.startswith('melt'))]
        strips.append(np.hstack([proof.flat(P,data[2],data[3],atlas,(154,160),52 if n in SPEED else 20,11,bg=138,aa=2) for P in poses]))
    image_file(np.vstack(strips),'tmp/motion.png','PNG')
    workbench(data,objects)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.render.fps=30
    bpy.ops.import_scene.gltf(filepath=str(here/'out/sw-miscast.glb'))
    print('Readback',[(j.name,j.frame_range[:]) for j in bpy.data.actions])
main()
