sc.render.engine='BLENDER_WORKBENCH'
sc.view_settings.view_transform='Standard'
sh=sc.display.shading
sh.light='FLAT';sh.color_type='TEXTURE'
sc.world=bpy.data.worlds.new('bg')
sc.world.color=(.78,.80,.88)
cam=bpy.data.objects.new('camera',bpy.data.cameras.new('cam'))
sc.collection.objects.link(cam)
cam.data.type='ORTHO'
sc.camera=cam
sc.render.resolution_percentage=100
def render(file,a,e,scale,w,h,center=(0,-.028,1.022),act='',t=0):
 rig.animation_data_clear()
 for bone in rig.pose.bones:bone.matrix_basis=Matrix.Identity(4)
 if act:
  an=rig.animation_data_create();ac=bpy.data.actions[act]
  an.action=ac;an.action_slot=ac.slots[0]
 sc.frame_set(t)
 bpy.context.view_layer.update()
 cam.data.ortho_scale=scale
 sc.render.resolution_x,sc.render.resolution_y=w,h
 cam.rotation_euler=(radians(90-e),0,radians(a))
 cam.location=Vector(center)+cam.rotation_euler.to_matrix()@Vector((0,0,8))
 sc.render.filepath=D+'/tmp/'+file+'.png'
 bpy.ops.render.render(write_still=True)
if 'check' in args or 'look' in args:
 for i,a in enumerate([0,90,180,270,38,145]):
  render('p%d'%i,a,6 if i<4 else 20,2.45 if i%2 or i>3 else 1.75,980 if i%2 or i>3 else 550,690)
 render('head',-10,2,.56,630,590,(0,-.218,1.545))
 render('side',67,3,.55,675,545,(0,-.218,1.545))
 render('play',172,14,4.2,840,520,(0,0,1),'lean',16)
if 'motion' in args:
 for index,(act,t,a,e,scale,h,z,yy) in enumerate([
 ('wait',31,42,8,2.56,730,1.12,0),('lean',1,145,18,2.6,650,.93,0),('lean',31,11,7,2.55,660,.9,0),('air',7,-65,12,2.65,638,1,0),('stunt',14,90,13,2.7,661,.99,0),('cheer',12,-28,7,2.65,776,1.24,0),('fall',33,180,76,3.5,710,.23,0),('lean',16,0,0,2.6,621,.94,0)]):
  render('a%d'%index,a,e,scale,840,h,(0,yy,z),act,t)
if 'test' in args:
 render('crash',85,7,3.3,990,590,(-.5,0,1),'fall',13)
 render('knee',117,25,1.68,740,655,(0,.66,1.5),'stunt',11)
 render('hand',-5,5,.56,670,516,(.33,-.3,1.04))
