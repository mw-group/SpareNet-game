"""Rebuild all five deliverables with node blender.mjs make.py
Optional single steps: refs, topo, build, inspect, angles, study, court, check, sheet.
The GLBs are re-imported for review and presentation. Render scenes never enter the exports.
"""
import os,sys,math
import bpy
from mathutils import Matrix,Vector
import numpy as np
ROOT=os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
sys.path.insert(0,ROOT)
sys.dont_write_bytecode=True
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
mode=args[0] if args else 'all'
assets=['table','bat0','bat1']
os.makedirs('tmp',exist_ok=True)
os.makedirs('out',exist_ok=True)

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def studio(w,h,samples=4):
    reset()
    s=bpy.context.scene
    s.render.engine='CYCLES'
    s.cycles.device='CPU'
    s.cycles.samples=samples
    s.cycles.use_denoising=False
    s.render.resolution_percentage=100
    s.render.resolution_x=w
    s.render.resolution_y=h
    s.render.film_transparent=True
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGBA'
    s.view_settings.view_transform='Standard'
    s.render.filter_size=1.15
    bpy.ops.object.camera_add(location=(0,0,4096))
    s.camera=bpy.context.object
    c=s.camera.data
    c.type='ORTHO'
    c.ortho_scale=max(w,h)
    c.clip_end=10000
    s.world=bpy.data.worlds.new('White')
    s.world.color=(1,1,1)
    return s

def loadset(folder):
    objs=[]
    for n in assets:
        bpy.ops.import_scene.gltf(filepath=os.path.abspath(folder+'/'+n+'.glb'))
        ob=next(o for o in bpy.context.selected_objects if o.type=='MESH')
        ob.hide_render=True
        m=ob.data.materials[0]
        nodes=m.node_tree.nodes
        if ob.data.color_attributes:
            tex=nodes.new('ShaderNodeVertexColor')
            tex.layer_name=ob.data.color_attributes[0].name
        else: tex=next(t for t in nodes if t.type=='TEX_IMAGE')
        em=nodes.new('ShaderNodeEmission')
        m.node_tree.links.new(tex.outputs[0],em.inputs[0])
        m.node_tree.links.new(em.outputs[0],next(t for t in nodes if t.type=='OUTPUT_MATERIAL').inputs[0])
        objs.append(ob)
    return objs

def place(o,x,y,size,az,el,roll=0,fit=None):
    s=bpy.context.scene
    ob=o.copy()
    s.collection.objects.link(ob)
    ob.hide_render=False
    R=Matrix.Rotation(math.radians(roll),4,'Z') @ Matrix.Rotation(math.radians(el-90),4,'X') @ Matrix.Rotation(math.radians(-az),4,'Z')
    # look straight at -Y from a positive distance
    v=np.array([R@a.co for a in o.data.vertices])
    mid=(v.min(0)+v.max(0))/2
    if fit: size=min(fit[0]/np.ptp(v[:,0]),fit[1]/np.ptp(v[:,1]))
    ob.matrix_world=Matrix.Translation((x-s.render.resolution_x/2-size*mid[0],s.render.resolution_y/2-y-size*mid[1],-size*mid[2]))@Matrix.Scale(size,4)@R
    return ob

def save(s,path):
    s.render.filepath=os.path.abspath(path)
    bpy.ops.render.render(write_still=True)

def proof(folder):
    s=studio(1500,1040,4)
    t,a,b=loadset(folder)
    for x,y,az,el in [(370,223,35,23),(1120,223,205,13),(260,565,0,3),(750,565,90,3),(1240,565,180,28)]:
        place(t,x,y,1,az,el,fit=(717,419) if y<500 else (470,250))
    for i,(o,az) in enumerate([(a,0),(a,70),(a,180),(b,0),(b,105),(b,180)]):
        place(o,160+236*i,863,1160,az,6)
    save(s,'tmp/'+folder+'.png')


def topo():
    import form
    for m in [form.table,lambda:form.bat(0)]:
        reset()
        mat=bpy.data.materials.new('solid')
        m().finish(mat)

def build():
    import form,paint
    reset()
    paint.bake()
    for i,n in enumerate(assets):
        reset()
        mat=bpy.data.materials.new('solid')
        nodes=mat.node_tree.nodes
        tex=nodes.new('ShaderNodeTexImage')
        tex.image=bpy.data.images.load(os.path.abspath('tmp/Bathhouse.jpg'))
        bs=nodes.get('Principled BSDF')
        mat.node_tree.links.new(tex.outputs['Color'],bs.inputs['Base Color'])
        bs.inputs['Roughness'].default_value=.75
        surf=form.table() if i==0 else form.bat(i-1)
        surf.finish(mat)
        bpy.ops.export_scene.gltf(filepath=os.path.abspath('out/'+n+'.glb'),export_format='GLB',
          export_yup=True,export_apply=True,export_image_format='AUTO',export_keep_originals=False,export_jpeg_quality=100,
          export_animations=False,export_cameras=False,export_lights=False,export_normals=True,export_texcoords=True)


def study():
    s=studio(1700,1160,12)
    t,a,b=loadset('out')
    place(t,850,390,510,64,12)
    place(t,430,971,260,233,-12)
    place(t,1270,970,300,0,0)
    save(s,'tmp/joinery.png')
    s=studio(1700,900,12)
    t,a,b=loadset('out')
    for j,(o,az,el) in enumerate([(a,15,6),(a,88,-6),(b,-28,-14),(b,186,15)]):
        place(o,[284,651,978,1456][j],450,3020,az,el)
    save(s,'tmp/rubbers.png')

def court():
    s=studio(1280,800,12)
    t,a,b=loadset('out')
    for o in [t,a,b]:o.hide_render=False
    a.location=(.50,-1.76,1.00)
    a.rotation_euler=(.3,.48,2.85)
    b.location=(-.22,1.68,1.09)
    b.rotation_euler=(.1,-.64,-.18)
    cam=s.camera
    cam.data.type='PERSP'
    cam.data.lens=45
    cam.location=(.45,-1.76-2.5,2.18)
    cam.rotation_euler=(Vector((0,0,.73))-cam.location).to_track_quat('-Z','Y').to_euler()
    s.render.film_transparent=False
    background=s.world.node_tree.nodes.get('Background') if s.world.node_tree else None
    if background:background.inputs[0].default_value=(.913,.872,.781,1)
    else:s.world.color=(.913,.872,.781)
    save(s,'tmp/court.png')


def sheet():
    W,H=1600,1310
    s=studio(W,H,8)
    table,red,blue=loadset('out')
    ivory=(249,244,232)
    mist=(226,237,235)
    blueink=(46,71,116)
    amber=(224,149,47)
    # Render unlit geometries and vector type into a single supersampled proof.
    m=bpy.data.materials.new('Ink')
    emission=m.node_tree.nodes.new('ShaderNodeEmission')
    emission.inputs['Color'].default_value=(*[((k/255+.055)/1.055)**2.4 for k in blueink],1)
    m.node_tree.links.new(emission.outputs[0],m.node_tree.nodes.get('Material Output').inputs[0])
    def type_at(text,x,y,size,align='CENTER',tracking=1.0):
        font=bpy.data.curves.new('Type','FONT')
        font.body=text
        font.align_x=align
        font.align_y='CENTER'
        font.size=size
        font.space_character=tracking
        font.resolution_u=16
        font.materials.append(m)
        ob=bpy.data.objects.new(text,font)
        s.collection.objects.link(ob)
        ob.location=(x-W/2,H/2-y,40)
    type_at('Bathhouse Games',109,51,45,'LEFT')
    type_at('TABLE TENNIS     /     EQUIPMENT STUDY',1551,54,19,'RIGHT',1.21)
    type_at('table',519,706,31)
    type_at('Back',1291,393,23)
    type_at('Profile',1291,706,23)
    type_at('bat0',404,1262,31)
    type_at('bat1',1196,1262,31)
    tabs=[
        place(table,515,389,1,51,21,fit=(946,548)),
        place(table,1290,243,1,196,11,fit=(486,246)),
        place(table,1290,555,1,-90,0,fit=(520,235))]
    paddles=[]
    for x,o in [(404,red),(1196,blue)]:
        for xx,angle in [(-209,0),(-7,82),(190,210)]:
            paddles.append(place(o,x+xx,997,1590,angle,0))
    s.render.resolution_percentage=200
    save(s,'tmp/press.png')
    render=bpy.data.images.load(os.path.abspath('tmp/press.png'),check_existing=False)
    raw=np.empty((2*H,2*W,4),'f')
    render.pixels.foreach_get(raw.ravel())
    raw=raw[::-1]
    Y,X=np.ogrid[0:H,0:W]
    page=np.empty((H,W,3),'f')
    page[:]=ivory
    page[751:]=mist
    page[750:752]=(201,214,210)
    page[:10]=blueink
    page[10:14]=amber
    page[86:88,48:-48]=(226,216,197)
    page[794:1214,799:801]=(205,219,216)
    def dot(x,y,r):
        a=np.clip(r+.5-np.hypot(X-x,Y-y),0,1)[...,None]
        page[:]=page*(1-a)+np.array(blueink)*a
    dot(68,50,10.6)
    for ix in [-1,1]:
        for iy in [-1,1]:dot(68+16*ix,50+11*iy,4.65)
    for cx,cy in [(519,706),(404,1262),(1196,1262)]:
        for d in [-1,1]:
            dx=cx+d*66
            page[cy-1:cy+2,dx-11:dx+11]=amber
    def shadow(cx,cy,rx,ry,weight):
        falloff=np.exp(-((X-cx)/rx)**2-((Y-cy)/ry)**2)
        page[:]*=(1-weight*falloff[...,None])
    def proj(o,p):
        v=o.matrix_world@Vector(p)
        return W/2+v.x,H/2-v.y
    for i,obj in enumerate(tabs):
        sc=obj.matrix_world.to_scale().x
        x,y=proj(obj,(0,0,0))
        shadow(x+4,y+6,sc*1.34,sc*(.43 if i==0 else .27),.092)
        for a in [-1,1]:
            for b in [-1,1]:
                xx,yy=proj(obj,(a*.689,b*1.229,0))
                shadow(xx,yy,sc*.193,sc*.043,.17)
                shadow(xx,yy-1,sc*.09,sc*.023,.25)
    for obj in paddles:
        cx,cy=proj(obj,(0,0,-.068))
        shadow(cx,cy+3,78,11,.135)
        shadow(cx,cy,34,6,.235)
    alpha=raw[:,:,3:4]
    layer=raw[:,:,:3]*alpha
    page=page*(1-alpha.reshape(H,2,W,2,1).mean((1,3)))+255*layer.reshape(H,2,W,2,3).mean((1,3))
    out=bpy.data.images.new('Equipment',width=W,height=H,alpha=False)
    pix=np.ones((H,W,4),'f')
    pix[:,:,:3]=np.clip(page[::-1]/255,0,1)
    out.pixels.foreach_set(pix.ravel())
    out.update()
    out.filepath_raw=os.path.abspath('out/sheet.png')
    out.file_format='PNG'
    out.save()

def angles():
    s=studio(1600,1380,8)
    t,a,b=loadset('out')
    for i,(az,el) in enumerate([(61,16),(57,14),(45,15),(63,18),(47,21),(49,11)]):
        place(t,400+800*(i%2),230+460*(i//2),1,az,el,fit=(772,428))
    save(s,'tmp/angles.png')

def checks():
    from audit import verify
    verify()

steps={'refs':lambda:proof('refs'),'topo':topo,'build':build,'inspect':lambda:proof('out'),
       'study':study,'angles':angles,'court':court,'check':checks,'sheet':sheet}
for task in (['refs','build','inspect','court','check','sheet'] if mode=='all' else [mode]):
    steps[task]()
