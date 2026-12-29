# Assemble Blender views on a neutral contact sheet
def prop():
 obj=rifle()
 for i,c in enumerate([(53,56,59),(87,57,41),(32,32,34),(104,107,105)]):
  m=bpy.data.materials.new('sample');m.diffuse_color=nodecolor(c);m.roughness=.48;m.metallic=.45 if i!=1 else 0.
  m.use_nodes=True
  bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Base Color'].default_value=nodecolor(c)
  bs.inputs['Metallic'].default_value=m.metallic;bs.inputs['Roughness'].default_value=m.roughness
  obj.data.materials.append(m)
 for f in obj.data.polygons:f.material_index=[2,1,2,1,2,3,1,3,1][f.index//6]
 bm=bmesh.new();bm.from_mesh(obj.data)
 def trimbox(c,w,i):
  v=bmesh.ops.create_cube(bm,size=1)['verts']
  for p in v:
   for j in range(3):p.co[j]=(p.co[j]*w[j]+c[j])*.001
  for p in v:
   for f in p.link_faces:f.material_index=i
 for y in [-104,-129,-272,-290]:
  trimbox((0,y,79),(54,9,58),3)
 for y in range(-146,-239,-15):
  trimbox((0,y,94),(52,7,9),3)
 trimbox((0,-432,83),(25,54,26),1)
 trimbox((0,2,119),(37,174,15),3)
 for y in range(-74,74,14):trimbox((0,y,129),(33,7,5),1)
 trimbox((0,-89,54),(57,50,41),1)
 trimbox((0,33,81),(57,112,30),3)
 trimbox((0,34,86),(61,75,14),1)
 trimbox((0,60,89),(83,14,14),3)
 trimbox((0,-71,-45),(36,69,11),1)
 bm.to_mesh(obj.data);bm.free()
 mod=obj.modifiers.new('round','BEVEL');mod.width=.005;mod.segments=3
 return obj
def attach(obj):
 hand=rig.pose.bones['hold.R']
 obj.matrix_world=hand.matrix@hand.bone.matrix_local.inverted()@Matrix.Translation(hand.bone.head_local)@Matrix.Rotation(-pi/2,4,"X")@Matrix.Rotation(pi,4,"Y")
 bpy.context.view_layer.update()
def compose():
 Wd,Ht=1600,2440
 board=np.zeros((Ht,Wd,4),np.float32);board[:,:,3]=1
 sc.render.film_transparent=True;sc.render.image_settings.color_mode='RGBA'
 def panel(i,l,t,w,h,az,elev,H,center):
  path='tmp/plate%d.png'%i
  if 'layout' not in args:shot('plate%d'%i,az,w,h,H,center,elev)
  im=bpy.data.images.load(os.path.abspath(path));im.colorspace_settings.name='Non-Color'
  a=np.empty(w*h*4,np.float32);im.pixels.foreach_get(a);a=a.reshape(h,w,4)[::-1]
  # display-referred PNG, straight alpha
  alpha=a[:,:,3:4];fg=a[:,:,:3]*255
  xx,yy=np.meshgrid(np.arange(w),np.arange(h))
  v=yy/h;u=xx/w
  if i in (4,9):
   bg=A([93,82,76])+(A([175,163,150])-A([93,82,76]))*np.sin(v[:,:,None]*pi*.86)
  else:
   bg=A([96,100,102])+(A([165,170,168])-A([96,100,102]))*np.sin(v[:,:,None]*pi*.727)
   if i>=10:bg=bg*A([1.02,.976,.958])
   bg-=np.maximum(0,v-.91)[:,:,None]*95
   if i<5 or i>=10:
    nz=np.where(alpha[:,:,0]>.7)
    if len(nz[0]):
     yb=np.max(nz[0]);xs=nz[1][nz[0]>yb-8]
     r=w*.29
     o=np.exp(-((xx-xs.mean())/(w*.36))**2-((yy-yb)/(.017*h))**2)*.26
     for q in [xs[xs<w/2],xs[xs>=w/2]]:
      if len(q)>5:o+=.52*np.exp(-((xx-q.mean())/(np.ptp(q)*.62+5))**2-((yy-yb)/(.005*h))**2)
     bg*=1-(np.clip(o,0,.78)*np.minimum(1,15*np.minimum(u,1-u)))[:,:,None]
  bg+=np.random.default_rng(i).normal(0,1.1,(h,w,1))
  board[t:t+h,l:l+w,:3]=np.clip((fg*alpha+bg*(1-alpha))/255,0,1)
  bpy.data.images.remove(im)
 rig.data.pose_position='REST'
 for row in [0,1]:
  if row==0:
   studio();sc.cycles.samples=12 if 'draft' not in args else 4
  else:wb()
  for j,az in enumerate([0,90,180,-39]):
   panel(j+row*5,j*310,row*736,310,736,az,1.0,1.946,(0,0,.89))
  panel(4+row*5,1240,row*736,360,736,18 if row==0 else 0,2,.528,(0,.016 if row==0 else .003,1.562))
 studio();sc.cycles.samples=7 if 'draft' not in args else 3
 gun=prop()
 for j,(name,t,az,elev) in enumerate([('run-f',.28,-47,5),('crouch-f',.34,36,6),('rifle-fire',.24,-62,6),('rifle-reload',.53,52,8),('work',.44,-49,7),('out-back',.477,-62,17),('glad',.21,26,4),('stand-1',.58,-22,5)]):
  pose(name,t);gun.hide_render=j not in [2,3];attach(gun)
  H,center=fitcam(az,elev,1.139,400/484)
  if not gun.hide_render:
   H*=1.081;center[1]-=.068
  panel(10+j,(j%4)*400,1472+(j//4)*484,400,484,az,elev,H,center)
 bpy.data.objects.remove(gun,do_unlink=True)
 result=bpy.data.images.new('contact sheet',width=Wd,height=Ht,alpha=False,is_data=True)
 result.pixels.foreach_set(board[::-1].ravel());result.update()
 sc.render.image_settings.color_mode='RGB';sc.view_settings.view_transform='Raw';sc.view_settings.look='None'
 result.save_render(os.path.abspath('out/sheet.png'),scene=sc)
compose()
