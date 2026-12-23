# Every figure is a snapshot of the evaluated skinned mesh. Rendering
# several copies in one scene keeps identical color and filtering.
camd=bpy.data.cameras.new('check');cam=bpy.data.objects.new('check',camd)
sc.collection.objects.link(cam);sc.camera=cam
cam.location=(0,-20,0);cam.rotation_euler[0]=pi/2;camd.type='ORTHO'
sc.render.engine='BLENDER_WORKBENCH';sh=sc.display.shading;sh.light='FLAT';sh.color_type='TEXTURE'
sh.show_shadows=False;sh.show_cavity=False;sh.show_specular_highlight=False
sc.view_settings.view_transform='Standard';sc.render.resolution_percentage=100
sc.render.film_transparent=True;sc.render.image_settings.color_mode='RGBA'
sc.display.render_aa='16'
sc.world=bpy.data.worlds.new('Backdrop')
snaps=[]
def snap(name,x,z,a=0,scale=1,elev=0,focus=None):
    pose(name)
    dg=bpy.context.evaluated_depsgraph_get()
    mesh=bpy.data.meshes.new_from_object(obj.evaluated_get(dg),depsgraph=dg)
    tmp=bpy.data.objects.new(name,mesh);sc.collection.objects.link(tmp);snaps.append(tmp)
    matrix=Matrix.Rotation(math.radians(elev),4,'X')@Matrix.Rotation(math.radians(a),4,'Z')
    if focus is None:focus=(0,0,.86)
    tmp.matrix_world=Matrix.Translation((x,0,z))@matrix@Matrix.Scale(scale,4)@Matrix.Translation(-Vector(focus))
    return tmp
def render(name,w,h,width):
    obj.hide_render=True
    sc.render.resolution_x=w;sc.render.resolution_y=h
    camd.ortho_scale=width*max(w,h)/w
    sc.render.filepath=os.path.abspath(name)
    bpy.ops.render.render(write_still=True)
    for ob in snaps:bpy.data.objects.remove(ob,do_unlink=True)
    snaps.clear()
if 'look' in sys.argv or 'fast' in sys.argv:
    for j,a in enumerate([0,90,180,-39]):snap('idle',(j-1.5)*.885,.51,a)
    snap('idle',-1.1,-.92,-3,3,(0),focus=(0,0,1.534))
    snap('idle',0,-.92,64,3,focus=(0,0,1.534))
    snap('idle',1.07,-.92,-102,3,focus=(0,0,1.534))
    render('look.png',1760,1440,3.54)
poses=['squat','tuck','reach','cross','fold','twist','bend','shift','kick']
angles=[-23,-64,-14,-28,68,-12,-18,0,-59]
if 'poses' in sys.argv:
    for j,(n,a) in enumerate(zip(poses,angles)):
        snap(n,(j%3-1)*1.69+(.34 if j==8 else .13 if j==1 else 0),(1-j//3)*1.94,a,.86 if j==2 else 1,0,focus=(0,0,[.54,.86,1.01,.86,.86,.86,.86,.86,.86][j]))
    render('poses.png',1520,1760,5.12)
if 'detail' in sys.argv:
    snap('rest',0,.5,0)
    snap('idle',-1.3,.71,33,.44,-15)
    snap('idle',1.3,.71,-92,.48,-16)
    snap('rest',-.89,-.91,6,5,66,(.739,0,1.362))
    snap('rest',.89,-.91,-6,5,66,(-.739,0,1.362))
    render('detail.png',1580,1410,3.5)
if 'finish' in sys.argv or not any(k in sys.argv for k in ('look','detail','poses','fast')):
    runpart('sheet.py')
