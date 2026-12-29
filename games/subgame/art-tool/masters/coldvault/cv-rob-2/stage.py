def camera():
 cd=bpy.data.cameras.new('survey')
 cam=bpy.data.objects.new('survey',cd);sc.collection.objects.link(cam);sc.camera=cam;cd.type='ORTHO'
 sc.render.image_settings.file_format='PNG';sc.render.film_transparent=False
 sc.view_settings.view_transform='Standard'
 sc.world=bpy.data.worlds.new('Neutral');sc.world.color=(.225,.225,.225)
 return cam
cam=camera()
def shot(name,angle=0,width=540,height=1060,h=1.91,target=(0,0,.89),elev=0):
 angle=radians(angle);elev=radians(elev)
 delta=Vector((sin(angle)*cos(elev),-cos(angle)*cos(elev),sin(elev)))
 cam.location=Vector(target)+delta*5;cam.rotation_euler=(-delta).to_track_quat('-Z','Y').to_euler()
 cam.data.ortho_scale=h*max(1,width/height)
 sc.render.resolution_percentage=100;sc.render.resolution_x=width;sc.render.resolution_y=height
 sc.render.filepath=os.path.abspath('tmp/'+name+'.png')
 bpy.ops.render.render(write_still=True)
def wb(clay=False):
 sc.render.engine='BLENDER_WORKBENCH'
 s=sc.display.shading;s.light='STUDIO' if clay else 'FLAT'
 s.color_type='MATERIAL' if clay else 'TEXTURE'
 s.show_cavity=clay;s.cavity_type='BOTH';s.show_specular_highlight=clay
 s.background_type='WORLD';s.show_backface_culling=True
if 'clay' in args or 'test' in args:
 wb('clay' in args)
 for name,angle in zip(['front','side','back','angled','second'],[0,90,180,-38,-90]):shot(name,angle)
 for j,angle in enumerate([0,43,90]):shot('detail'+str(j),angle,600,680,.37,(0,.004,1.617))
def studio():
 sc.render.engine='CYCLES';sc.cycles.samples=5;sc.cycles.use_denoising=True;sc.cycles.max_bounces=2;sc.cycles.device='CPU'
 sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
 sc.world.use_nodes=True
 sc.world.node_tree.nodes.get('Background').inputs[0].default_value=(.24,.25,.29,1)
 def area(pt,power,size,c):
  la=bpy.data.lights.new('softbox','AREA');la.shape='DISK';la.energy=power;la.color=c;la.size=size
  o=bpy.data.objects.new('softbox',la);sc.collection.objects.link(o);o.location=pt
  o.rotation_euler=(Vector((0,0,1.1))-o.location).to_track_quat('-Z','Y').to_euler()
 area((-2,-2.4,3.9),252,2.6,(1,.84,.71));area((2,-2.3,1.65),116,2.3,(.77,.86,1))
 area((.2,2.1,2.9),149,1.7,(.97,.91,.83))
if 'lit' in args:
 studio()
 shot('lit',0,600,1176);shot('head',22,680,800,.39,(0,0,1.62));shot('litside',-55,600,1176)
exec(open('review.py').read())
if 'depth' in args:exec(open('fit.py').read())
if 'trim' in args:exec(open('trim.py').read())
if 'export' in args:exec(open('export.py').read())
if 'after' in args:
 wb()
 for j,a in enumerate([0,43,-53,180,90]):shot('after%d'%j,a)
if 'sheet' in args:exec(open('sheet.py').read())
