# evaluate from the finished file
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.render.fps=24
bpy.ops.import_scene.gltf(filepath=root+'/'+outpath,bone_heuristic='BLENDER')
rig=next(o for o in s.objects if o.type=='ARMATURE')
ad=rig.animation_data
for track in ad.nla_tracks:track.mute=True
rig.data.pose_position='POSE'
setup()
def pose(name,frame):
 ad.action=None
 for b in rig.pose.bones:b.matrix_basis=mathutils.Matrix.Identity(4)
 ad.action=bpy.data.actions[name]
 ad.action_slot=ad.action.slots[0]
 s.frame_set(frame)
 bpy.context.view_layer.update()
def framing(name,frame,angle,el,w,h,margin=1.08):
 pose(name,frame)
 a,e=map(math.radians,(angle,el))
 dirs=np.array([(math.cos(a),math.sin(a),0),(-math.sin(e)*math.sin(a),math.sin(e)*math.cos(a),math.cos(e))])
 deps=bpy.context.evaluated_depsgraph_get()
 proj=[]
 for o in s.objects:
  if o.type!='MESH' or o.name not in ('frame','frame-light'):continue
  ob=o.evaluated_get(deps)
  proj.extend([v.co[:] for v in ob.data.vertices])
 coords=np.array(proj)@dirs.T
 center=((coords.max(0)+coords.min(0))*.5)@dirs
 return max(np.ptp(coords,axis=0)/[w,h])*max(w,h)*margin,center
moments=[('wait',24,58,7),('lean',9,146,14),('air',4,80,7),('stunt',13,72,6),('fall',38,96,54),('cheer',11,33,7)]
for name,fr,ang,elev in moments:
 shot(name,ang,elev,500,340,*framing(name,fr,ang,elev,500,340))
rig.data.pose_position='REST'
bpy.context.view_layer.update()
shot('chase',171,17,330,280,3.1,(0,.04,1.01))
run('verify')
if "extreme" in args:
 for n,f,ang in [('stunt',4,120),('fall',32,55),('wait',55,112),('cheer',19,45),('lean',29,172)]:
  shot(n+'peak',ang,12,740,550,*framing(n,f,ang,12,740,550))
 for i in [664,669,259,1525,1530]:
  print("stress",i,F[i][0],*[([round(x,3) for x in V[k]],W[k]) for k in F[i][1]])
if 'variants' in args:
 tests=[('stunt',12,89,8),('wait',5,32,5),('fall',51,90,85),('fall',45,90,70),('lean',26,207,11),('cheer',15,3,8),('cheer',5,13,6),('stunt',16,61,10)]
 for i,(n,f,a,e) in enumerate(tests):
  shot('v'+str(i),a,e,410,233,*framing(n,f,a,e,410,233))
if 'contact' in args:
 for name in ['wait','stunt','air','lean','cheer']:
  stats=[]
  for t in range(int(bpy.data.actions[name].frame_range[0]),int(bpy.data.actions[name].frame_range[1])+1):
   pose(name,t)
   def mat(b):return rig.pose.bones[b].matrix@rig.data.bones[b].matrix_local.inverted()
   p=Vector((-.343,-.417,.97))
   q=Vector((.343,-.417,.97))
   dl=(mat('foreL')@p-mat('fork')@p).length
   dr=(mat('foreR')@q-mat('fork')@q).length
   stats.append((t,round(dl,2),round(dr,2)))
  print('gap',name, stats[::(3 if name=='wait' else 2)])
