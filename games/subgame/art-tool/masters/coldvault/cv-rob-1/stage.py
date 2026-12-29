def camera():
 c=bpy.data.cameras.new('Review');cam=bpy.data.objects.new('cam',c);sc.collection.objects.link(cam);sc.camera=cam;c.type='ORTHO'
 sc.world=bpy.data.worlds.new('Sky')
 sc.world.color=(.18,.18,.18)
 sc.render.resolution_percentage=100
 sc.render.image_settings.file_format='PNG'
 sc.render.image_settings.color_mode='RGBA'
 sc.render.film_transparent=True
 sc.view_settings.view_transform='Standard'
 sc.render.engine='BLENDER_WORKBENCH'
 sh=sc.display.shading;sh.light='STUDIO';sh.studio_light='paint.sl';sh.color_type='MATERIAL';sh.show_cavity=True;sh.cavity_type='BOTH'
 sc.display.render_aa='8'
def shoot(path,angle,w,h,scale,ctr=(0,0,.89),elev=0):
 cam=sc.camera;co=Vector(ctr);v=Vector((sin(radians(angle)), -cos(radians(angle)),elev))
 cam.location=co+v*5;cam.rotation_euler=(-v).to_track_quat('-Z','Y').to_euler()
 cam.data.ortho_scale=scale
 sc.render.resolution_x=w;sc.render.resolution_y=h
 bpy.context.view_layer.update()
 sc.render.filepath=os.path.abspath('tmp/'+path+'.png')
 bpy.ops.render.render(write_still=True)
def quick():
 camera()
 for i,a in enumerate([0,90,180,-38]):shoot('q'+str(i),a,520,1060,1.88)
def closeup():
 for i,a in enumerate([0,60,-119]):
  shoot('detail'+str(i),a,550,640,.43,(0,-.025,1.584))
