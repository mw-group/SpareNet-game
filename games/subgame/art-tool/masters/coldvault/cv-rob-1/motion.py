def pose(action,t):
 rig.data.pose_position='POSE'
 a=bpy.data.actions[action]
 ad=rig.animation_data;ad.action=None
 for pb in rig.pose.bones:pb.matrix_basis=Matrix.Identity(4)
 ad.action=a;ad.action_slot=a.slots[0]
 sc.frame_set(round(a.frame_range[1]*t));bpy.context.view_layer.update()
 if 'prop' in globals():prop.matrix_world=rig.pose.bones['hold.R'].matrix @ Matrix((( -1,0,0,0),(0,0,1,0),(0,1,0,0),(0,0,0,1)))
def gun():
 global prop
 verts=[];faces=[]
 # temporary unbranded rifle envelope for hand/shoulder clearance and review only
 for outline,w in [([(-303,5),(-303,110),(-125,109),(-67,80),(-36,77),(-36,49),(-140,49)],40),([(-94,46),(-94,121),(255,121),(263,72),(160,53),(100,28),(53,22),(40,38)],58),([(-26,-55),(8,-66),(30,53),(-9,57)],31),([(60,44),(115,42),(122,-16),(148,-108),(94,-124),(68,-38)],27),([(250,92),(250,109),(523,109),(523,92)],18),([(270,84),(270,137),(292,157),(299,84)],12),([(-62,118),(-52,147),(-34,147),(-24,118)],26),([(490,87),(490,115),(551,115),(551,87)],28)]:
  m=len(verts);n=len(outline)
  verts.extend([(.0005*w*d,y*.001,z*.001) for d in [-1,1] for y,z in outline])
  faces.extend([tuple(range(m,m+n)),tuple(range(m+2*n-1,m+n-1,-1))])
  for i in range(n):faces.append((m+i,m+(i+1)%n,m+n+(i+1)%n,m+n+i))
 data=bpy.data.meshes.new('clearance dummy');data.from_pydata(verts,[],faces)
 prop=bpy.data.objects.new('review rifle',data);sc.collection.objects.link(prop)
 b=prop.modifiers.new('cast','BEVEL');b.width=.005;b.segments=2
 m=bpy.data.materials.new('gauge');m.diffuse_color=(.04,.037,.033,1)
 m.use_nodes=True;nd=m.node_tree.nodes.get('Principled BSDF')
 nd.inputs['Base Color'].default_value=(.036,.033,.031,1)
 nd.inputs['Metallic'].default_value=.6;nd.inputs['Roughness'].default_value=.48
 nd.inputs['Emission Color'].default_value=(.024,.022,.02,1);nd.inputs['Emission Strength'].default_value=.85
 data.materials.append(m)
 for i,col in enumerate([(.065,.032,.017,1),(.016,.017,.018,1),(.055,.052,.045,1)]):
  t=m.copy();nt=t.node_tree.nodes.get('Principled BSDF')
  nt.inputs['Base Color'].default_value=col
  nt.inputs['Metallic'].default_value=[.06,.42,.72][i]
  nt.inputs['Emission Strength'].default_value=.25
  data.materials.append(t)
 for f in data.polygons:
  y,z=f.center.y,f.center.z
  f.material_index=1 if y<-.105 else 2 if z<.031 or y>.26 else 3 if f.normal.z>.45 else 0
def centering(w,h,pad=1.07):
 bpy.context.view_layer.update()
 eo=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
 bounds=np.array(eo.bound_box)
 lo=bounds.min(axis=0);hi=bounds.max(axis=0)
 return tuple((hi+lo)*.5),max((hi-lo)[2],1.13*max((hi-lo)[:2])*h/w)*pad*max(1,w/h)
def audit():
 camera();emit();materials(me);gun();sc.cycles.samples=1
 for i,a in enumerate(bpy.data.actions):
  pose(a.name,.44 if 'out' not in a.name else .62)
  ctr,scale=centering(310,380,1.08)
  shoot('test-'+a.name,(-58,32,-135)[i%3],310,380,scale,ctr,.08)
 subprocess.run(['python3','panel.py'],check=True)
def studio(az=0):
 for l in [o for o in sc.objects if o.type=='LIGHT']:bpy.data.objects.remove(l,do_unlink=True)
 def light(pt,power,size,tint):
  ld=bpy.data.lights.new('Box','AREA');ld.energy=power;ld.shape='DISK';ld.size=size;ld.color=tint
  l=bpy.data.objects.new('soft light',ld);sc.collection.objects.link(l)
  l.location=Matrix.Rotation(radians(az),3,'Z')@Vector(pt)
  l.rotation_euler=(Vector((0,0,1.10))-l.location).to_track_quat('-Z','Y').to_euler()
 light((-2.1,-2.5,3.4),145,2.5,(1,.82,.68))
 light((2,-1.4,1.5),63,2.2,(.68,.81,1))
 light((.9,1.6,2.6),184,1.4,(.81,.88,1))
 light((-1.55,.55,1.7),52,1.25,(1,.79,.59))
 sc.world.color=(.36,.37,.415)
 sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=12;sc.cycles.use_denoising=True
 sc.cycles.max_bounces=2
 sc.view_settings.view_transform='AgX'
 sc.view_settings.look='AgX - Medium High Contrast'
def sample_studio():
 camera();materials(me,'lit');studio(-30)
 shoot('lit',-30,510,1110,1.90)
 shoot('portrait',-22,580,710,.445,(0,-.033,1.577))
 gun()
 for i,a in enumerate(['rifle-fire','crouch-f','stand-1']):
  pose(a,.35)
  ctr,scale=centering(600,680)
  shoot('hand'+str(i),-65,600,680,scale,ctr,.12)
def framed(ang,elev):
 bpy.context.view_layer.update()
 D=bpy.context.evaluated_depsgraph_get()
 cam=Vector((sin(radians(ang)),-cos(radians(ang)),elev)).normalized()
 q=cam.to_track_quat('Z','Y')
 verts=[]
 for o in [ob,prop] if not prop.hide_render else [ob]:
  eo=o.evaluated_get(D);p=np.empty(len(eo.data.vertices)*3,dtype='f')
  eo.data.vertices.foreach_get('co',p)
  m=np.array(q.inverted().to_matrix().to_4x4() @ eo.matrix_world)
  verts.append(p.reshape(-1,3) @ m[:3,:3].T + m[:3,3])
 points=np.vstack(verts);lo=points.min(0);hi=points.max(0)
 size=max((hi-lo)[:2])*1.13
 return tuple(q @ Vector((hi+lo)*.5)),size
def sheet():
 camera();materials(me,'lit')
 if 'action' not in args:
  for i,ang in enumerate([0,90,180,-34,-19]):
   studio(ang)
   sc.cycles.samples=28 if i==4 else 20
   sc.render.resolution_percentage=150
   if i==4:shoot('hero4',ang,450,760,.475,(0,-.021,1.567))
   else:shoot('hero'+str(i),ang,380,760,1.948,(0,0,.888))
  sc.render.resolution_percentage=100
  materials(me)
  sc.view_settings.view_transform='Standard';sc.view_settings.look='None';emit();sc.cycles.samples=14
  for i,ang in enumerate([0,90,180,-34,0]):
   if i==4:shoot('flat4',ang,450,760,.475,(0,-.021,1.567))
   else:shoot('flat'+str(i),ang,380,760,1.948,(0,0,.888))
 if 'static' not in args:
  materials(me,'lit');gun()
  for i,(a,f,az,el,on) in enumerate([('run-f',.13,-48,.05,False),('crouch-f',.40,46,.01,False),('rifle-fire',.39,-55,.06,True),('rifle-reload',.43,32,.14,True),('work',.41,-68,.14,False),('out-back',.39,-55,.63,False),('glad',.62,14,.09,False),('stand-1',.12,-25,.01,True)]):
   pose(a,f);prop.hide_render=not on;studio(az);sc.cycles.samples=14
   ctr,scale=framed(az,el)
   shoot('act'+str(i),az,460,460,scale,ctr,el)
 subprocess.run(['python3','sheet.py'],check=True)
 if Path('verify.py').exists():subprocess.run(['python3','verify.py'],check=True)
