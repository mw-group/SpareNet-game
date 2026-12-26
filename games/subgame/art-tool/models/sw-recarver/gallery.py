import bpy,bmesh,os,sys
from paint import *
from mathutils import Vector
flip=v(-1,-1,1)
def linear(g):
    c=g/255.
    return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
def material(img):
    mat=bpy.data.materials.new('Limestone')
    mat.use_nodes=True
    n=mat.node_tree.nodes
    a=n.new('ShaderNodeTexImage');a.image=img
    mat.node_tree.links.new(a.outputs[0],n.get('Principled BSDF').inputs['Base Color'])
    n.active=a
    em=n.new("ShaderNodeEmission");mat.node_tree.links.new(a.outputs[0],em.inputs[0])
    mat.node_tree.links.new(em.outputs[0],n.get("Material Output").inputs[0])
    return mat
def build(m,mat):
    me=bpy.data.meshes.new(m.name)
    me.from_pydata((np.array(m.V)*flip).tolist(),[],m.F)
    me.uv_layers.new()
    arr=np.array([uv(tag,p) for tag,coords in zip(m.labels,m.UV) for p in coords],dtype='f')
    me.uv_layers[0].data.foreach_set('uv',arr.ravel())
    me.materials.append(mat)
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bmesh.ops.triangulate(bm,faces=bm.faces[:],quad_method='BEAUTY',ngon_method='BEAUTY')
    bm.to_mesh(me);bm.free()
    me.update()
    return me
def scene(W,H,ss=1):
    sc=bpy.context.scene
    sc.render.engine="CYCLES";sc.cycles.device="CPU";sc.cycles.samples=3;sc.cycles.use_denoising=False
    sc.render.resolution_x=int(W*ss);sc.render.resolution_y=int(H*ss)
    sc.render.resolution_percentage=100
    sc.render.image_settings.file_format='PNG'
    sc.render.image_settings.color_mode='RGB'
    sc.view_settings.view_transform='Standard'
    sh=sc.display.shading
    sh.light='FLAT';sh.color_type='TEXTURE';sh.show_shadows=False
    sh.show_cavity=False;sh.show_object_outline=False;sh.show_specular_highlight=False
    sc.display.render_aa='8'
    sc.world=bpy.data.worlds.new('Water')
    sc.world.color=tuple(map(linear,[186,181,175]))
    cam=bpy.data.objects.new('proof',bpy.data.cameras.new('proof'))
    sc.collection.objects.link(cam);sc.camera=cam
    cam.location=(W*.5,-7000,-H*.5)
    cam.rotation_euler=(pi/2,0,0)
    cam.data.type='ORTHO';cam.data.ortho_scale=max(W,H);cam.data.clip_end=20000
def show(ms,meshes,f,x,y,sc,ang=0,el=0,cut=False,origin=(0,0,0),crop=None):
    R=pitch(el)@yaw(ang)
    for m,me in zip(ms,meshes):
        if m.name==('rope' if cut else 'end'):continue
        if crop and m.name not in crop:continue
        data=me.copy()
        P=(m.pose(f)-origin)@R.T
        p=P*flip*sc+v(x,0,-y)
        data.vertices.foreach_set('co',p.astype('f').ravel())
        data.update()
        ob=bpy.data.objects.new(m.name,data)
        bpy.context.collection.objects.link(ob)
def render(path):
    bpy.context.scene.render.filepath=os.path.abspath(path)
    bpy.ops.render.render(write_still=True)
def preview(ms,meshes):
    scene(1800,1300)
    f=idle(0)
    for i,a in enumerate((0,68,-92,180)):show(ms,meshes,f,207+i*444,535,346,a,0,origin=(0,.28,0))
    for i,a in enumerate((-37,32,148)):show(ms,meshes,idle(40 if i==1 else 0),251+i*482,1190,395,a,7,origin=(0,.28,0))
    show(ms,meshes,idle2(0),1630,1250,384,5,0,True)
    render('tmp/check.png')
