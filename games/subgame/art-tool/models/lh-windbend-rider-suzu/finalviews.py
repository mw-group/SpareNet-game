# Open the shipped asset afresh and frame the poses in camera space.
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=D+'/out/lh-windbend-rider-suzu.glb',bone_heuristic='BLENDER')
sc=bpy.context.scene
rig=next(o for o in sc.objects if o.type=='ARMATURE')
rig.animation_data_clear()
exec(open('views.py').read().split("if 'check'")[0])
sc.render.film_transparent=True
sc.render.image_settings.color_mode='RGBA'
def framed(index,ang,elev,name='',t=0):
 rig.animation_data_clear()
 for b in rig.pose.bones:b.matrix_basis=Matrix.Identity(4)
 if name:
  an=rig.animation_data_create();act=bpy.data.actions[name]
  an.action=act;an.action_slot=act.slots[0]
 sc.frame_set(t)
 bpy.context.view_layer.update()
 dep=bpy.context.evaluated_depsgraph_get()
 cam.rotation_euler=(radians(90-elev),0,radians(ang))
 rot=cam.rotation_euler.to_matrix()
 pts=[]
 for nm in ('frame','frame-light'):
  o=bpy.data.objects[nm].evaluated_get(dep)
  pts.extend([rot.transposed()@(o.matrix_world@v.co) for v in o.data.vertices])
 mn,mx=np.min(pts,0),np.max(pts,0)
 cx=rot@Vector((mn+mx)*.5)
 w,h=(mx-mn)[:2]+.07
 scale=max(w,h)
 px=1770 if index<4 else 1400
 render('sheet%d'%index,ang,elev,scale,round(px*w/scale),round(px*h/scale),cx,name,t)
for index,spec in enumerate([(0,4),(90,5),(180,6),(44,14),(-56,11,'wait',17),(138,18,'lean',4),(-40,10,'air',5),(77,8,'stunt',11),(186,70,'fall',40),(-20,10,'cheer',8)]):
 framed(index,*spec)
subprocess.run(['/opt/homebrew/bin/python3','sheet.py'],check=True)
