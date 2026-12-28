scene.render.engine='BLENDER_WORKBENCH'
s=scene.display.shading
s.light='FLAT'
s.color_type='TEXTURE'
s.show_specular_highlight=False
s.show_object_outline=False
scene.view_settings.view_transform='Standard'
scene.render.film_transparent=True
scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.image_settings.color_mode='RGBA'
bpy.ops.object.camera_add(location=(0,-5,.85),rotation=(pi/2,0,0))
cam=scene.camera=bpy.context.object
cam.data.type='ORTHO'
rig.hide_render=True
def stage(name,views,w,h,scale,height,tilt=0):
 cam.data.ortho_scale=scale
 cam.rotation_euler=(pi/2-radians(tilt),0,0)
 cam.location=(0,-5*cos(radians(tilt)),height+5*sin(radians(tilt)))
 scene.render.resolution_x=w
 scene.render.resolution_y=h
 objs=[]
 body.hide_render=True
 for i,a in enumerate(views):
  o=bpy.data.objects.new('turn',mesh)
  scene.collection.objects.link(o)
  o.location.x=(i-(len(views)-1)*.5)*scale/len(views)
  o.rotation_euler.z=radians(a)
  objs.append(o)
 scene.render.filepath=path+'/'+name+'.png'
 bpy.ops.render.render(write_still=True)
 for o in objs:bpy.data.objects.remove(o,do_unlink=True)
 body.hide_render=False
if "fast" not in args:stage('turn',[0,90,180,270,-38],2000,682,5.86,.85)
if "fast" not in args:stage('close',[0,-50,80,157],1700,556,2.24,1.404,4)
if "fast" not in args:stage('afar',[20,-38,145,234],665,246,5.2,.855,33)
def pose(name,frame):
 if name:
  rig.data.pose_position='POSE'
  if not rig.animation_data:rig.animation_data_create()
  ad=rig.animation_data
  ad.use_nla=False
  ad.action=bpy.data.actions[name]
  ad.action_slot=ad.action.slots[0]
  scene.frame_set(int(frame),subframe=frame-int(frame))
 else:
  rig.data.pose_position='REST'
 bpy.context.view_layer.update()
 return body.evaluated_get(bpy.context.evaluated_depsgraph_get())
def duplicate(name,frame,az,el=0):
 ob=pose(name,frame)
 dup=bpy.data.meshes.new_from_object(ob)
 obj=bpy.data.objects.new('pose',dup);scene.collection.objects.link(obj)
 mat=Matrix.Rotation(radians(-el),4,'X')@Matrix.Rotation(radians(az),4,'Z')
 dup.transform(mat)
 co=np.empty(len(dup.vertices)*3,np.float32);dup.vertices.foreach_get('co',co);co=co.reshape(-1,3)
 c,h=(co.max(0)+co.min(0))*.5,co.max(0)-co.min(0)
 obj.location=-Vector(c)
 return obj,h
def render(name,width,height):
 scene.render.resolution_x=width
 scene.render.resolution_y=height
 scene.render.filepath=path+'/'+name+'.png'
 bpy.ops.render.render(write_still=True)
def gallery(name,items,columns=6,w=245,h=260):
 rows=ceil(len(items)/columns);objs=[]
 for i,item in enumerate(items):
  o,b=duplicate(*item)
  sc=min((w-12)/b[0],(h-10)/b[2])/140
  o.scale=(sc,)*3
  o.location=o.location*sc+Vector((((i%columns)-(columns-1)/2)*w/140,0,((rows-1)/2-i//columns)*h/140))
  objs.append(o)
 body.hide_render=True
 cam.location=(0,-9,0)
 cam.rotation_euler=(pi/2,0,0)
 cam.data.ortho_scale=max(w*columns,h*rows)/140
 render(name,columns*w,rows*h)
 for o in objs:bpy.data.objects.remove(o,do_unlink=True)
 body.hide_render=False
if 'poses' in args:
 for i,names in enumerate((['run','pass','kick','slide','sprint','cheer'],['catch','diveL','draw','fall','hold','throw'],['idle','step','ready','sad','diveR'])):
  gallery('poses'+str(i),[(a,int(1+(bpy.data.actions[a].frame_range[1]-1)*p/6),[0,42,-36,25,-22,-64][p],6) for a in names for p in range(6)])
if final or 'stress' in args:exec(open('stress.py').read())
if 'fit' in args:exec(open('tailor.py').read())
if final:exec(open('sheet.py').read())
if 'detail' in args:
 stage('apron',[0,46,180],1560,831,2.18,.81)
 stage('glove',[0,-90,-37],1820,657,3.2,.745,20)
