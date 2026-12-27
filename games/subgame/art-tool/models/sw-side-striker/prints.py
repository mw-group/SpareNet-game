"""Flat proof passes from the skinned coordinates of the game file."""
import bpy
from glb import *
def projection(P,az=0,elev=0,distance=0,target=.86):
    a,e=radians(az),radians(elev)
    right=v(cos(a),0,-sin(a))
    out=v(sin(a)*cos(e),sin(e),cos(a)*cos(e))
    up=np.cross(out,right)
    q=(P-Y*target)@np.stack([right,up,out]).T
    if distance:
        q[:,:2]*=distance/(distance-q[:,2:])
    return q
def render(src,tiles,w,h,path,texts=()):
    scene=bpy.context.scene
    tex='tmp/map.jpg'
    Path(tex).write_bytes(src.chunk(src.g['images'][0]['bufferView']))
    V=[];F=[];UV=[];base=0
    for x,y,scale,group,params in tiles:
        for m,P in zip(src.meshes,group):
            q=projection(P,*params)*scale
            V.append(np.c_[x+q[:,0],-q[:,2],h-y+q[:,1]])
            F.append(m.F+base);UV.append(m.UV)
            base+=len(P)
    data=bpy.data.meshes.new('Proofs')
    data.from_pydata(np.vstack(V).tolist(),[],np.vstack(F).tolist())
    uv=data.uv_layers.new(name='Wash')
    uv.data.foreach_set('uv',(np.vstack(UV)*np.array([1,-1],'f')+np.array([0,1],'f')).ravel())
    ob=bpy.data.objects.new('Proofs',data);scene.collection.objects.link(ob)
    mat=bpy.data.materials.new('Print');mat.use_nodes=True
    nodes=mat.node_tree.nodes
    t=nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(Path(tex).resolve()))
    mat.node_tree.links.new(t.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
    nodes.active=t
    data.materials.append(mat)
    cam=bpy.data.cameras.new('Press');obj=bpy.data.objects.new('Press',cam);scene.collection.objects.link(obj);scene.camera=obj
    cam.type='ORTHO';cam.ortho_scale=max(w,h);cam.clip_start=1;cam.clip_end=12000
    obj.location=(w/2,-4000,h/2);obj.rotation_euler=(pi/2,0,0)
    scene.render.resolution_x=w;scene.render.resolution_y=h;scene.render.resolution_percentage=100
    scene.render.image_settings.file_format='PNG';scene.render.image_settings.color_mode='RGBA';scene.render.film_transparent=True
    scene.view_settings.view_transform='Standard';scene.render.filepath=str(Path(path).resolve())
    labels=[]
    for x,y,label,cap,align,sp,wt in texts:
        font=bpy.data.curves.new('Type','FONT')
        font.body=label;font.size=cap/.684;font.align_x=align
        font.align_y='TOP_BASELINE';font.space_character=sp
        font.offset=wt
        txt=bpy.data.objects.new('Type',font);scene.collection.objects.link(txt)
        txt.location=(x,-200,h-y);txt.rotation_euler=(pi/2,0,0)
        labels.append(txt)
    try:
        scene.render.engine='BLENDER_WORKBENCH'
        sh=scene.display.shading;sh.light='FLAT';sh.color_type='TEXTURE';sh.show_shadows=False;sh.show_cavity=False;sh.show_object_outline=False
        scene.display.render_aa='16'
        bpy.ops.render.render(write_still=True)
    except Exception as e:
        print(e)
        scene.render.engine='CYCLES';scene.cycles.device='CPU';scene.cycles.samples=4
        em=nodes.new('ShaderNodeEmission')
        mat.node_tree.links.new(t.outputs[0],em.inputs[0])
        mat.node_tree.links.new(em.outputs[0],nodes.get('Material Output').inputs[0])
        bpy.ops.render.render(write_still=True)
    for lab in labels:bpy.data.objects.remove(lab,do_unlink=True)
    bpy.data.objects.remove(ob,do_unlink=True)
    bpy.data.objects.remove(obj,do_unlink=True)
def reels(src,samples,tag):
    items=[]
    for i,frames in enumerate(samples):
        for j,P in enumerate(frames):
            for row,(cx,scale,params) in enumerate([(39,166,(0,)),(75,159,(90,)),(42,144,(0,26,4.35,.70))]):
                items.append((150+cx+300*j,180+(3*i+row)*360,scale,P,params))
    render(src,items,3600,2160,'tmp/'+tag+'.png')
