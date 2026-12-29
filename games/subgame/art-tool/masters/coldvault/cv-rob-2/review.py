def rifle():
 # Silhouette gauge for pose review only, relative to hold.R (-Y along barrel)
 verts=[];faces=[]
 for x,y,z,a,b,c in [(0,19,25,34,36,98),(0,11,78,54,222,70),(0,-194,79,50,200,52),(0,-364,84,19,167,20),(0,193,80,42,177,55),(0,266,59,44,35,86),(0,-69,13,31,67,110),(0,12,122,42,51,23),(0,-247,119,15,19,34)]:
  f=len(verts)
  verts.extend([(X*.001,Y*.001,Z*.001) for Z in [z-c/2,z+c/2] for X,Y in [(x-a/2,y-b/2),(x+a/2,y-b/2),(x+a/2,y+b/2),(x-a/2,y+b/2)]])
  for poly in ((0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):faces.append([f+i for i in poly])
 mesh=bpy.data.meshes.new('gauge');mesh.from_pydata(verts,[],faces)
 o=bpy.data.objects.new('fit check',mesh);sc.collection.objects.link(o)
 mat=bpy.data.materials.new('gauge');mat.diffuse_color=(.07,.082,.09,1);mesh.materials.append(mat)
 return o
def fitcam(angle,elev=0,margin=1.12,ratio=1,geo=None):
 dg=bpy.context.evaluated_depsgraph_get()
 view=Vector((sin(radians(angle))*cos(radians(elev)),-cos(radians(angle))*cos(radians(elev)),sin(radians(elev))))
 rot=(-view).to_track_quat('-Z','Y').to_matrix()
 pts=getarr((geo or ob).evaluated_get(dg).data.vertices,'co',3)@np.array(rot)
 mx,mn=pts.max(0),pts.min(0)
 target=rot@Vector((mx+mn)*.5)
 h=margin*max((mx-mn)[1],(mx-mn)[0]/ratio)
 return h,target
if 'review' in args:
 gun=rifle()
 wb()
 for act in bpy.data.actions:
  for j,t in enumerate([.18,.55,.85]):
   pose(act.name,t)
   hand=rig.pose.bones['hold.R']
   gun.matrix_world=hand.matrix@hand.bone.matrix_local.inverted()@Matrix.Translation(hand.bone.head_local)@Matrix.Rotation(-pi/2,4,"X")@Matrix.Rotation(pi,4,"Y")
   if act.name=='rifle-fire' and j==0:print('Rifle grip',gun.matrix_world,rig.pose.bones['hold.L'].head,flush=True)
   az=[-47,45,125][j]
   h,target=fitcam(az,13,1.09,.85)
   shot('motion_'+act.name+'_'+str(j),az,238,280,h,target,13)
 bpy.data.objects.remove(gun,do_unlink=True)
 rig.data.pose_position='REST'
if 'check' in args:
 wb()
 gun=rifle()
 for idx,(name,t,az) in enumerate([('crouch-f',.2,-54),('rifle-fire',.35,52),('run-f',.44,-45),('work',.64,48),('glad',.17,-49),('ladder',.68,-15)]):
  pose(name,t)
  hand=rig.pose.bones['hold.R'];gun.matrix_world=hand.matrix@hand.bone.matrix_local.inverted()@Matrix.Translation(hand.bone.head_local)@Matrix.Rotation(-pi/2,4,"X")@Matrix.Rotation(pi,4,"Y")
  h,target=fitcam(az,7,1.1,.72)
  shot('close%d'%idx,az,572,780,h,target,7)
 bpy.data.objects.remove(gun,do_unlink=True)
 rig.data.pose_position='REST'
