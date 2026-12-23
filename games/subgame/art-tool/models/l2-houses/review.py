from mathutils.bvhtree import BVHTree
def debuggeo(obj,me,faces,mats):
 tris=me.loop_triangles
 tree=BVHTree.FromPolygons(pts,[t.vertices[:] for t in tris],all_triangles=True)
 data=[]
 for a,b in tree.overlap(tree):
  if a>=b or set(tris[a].vertices)&set(tris[b].vertices):continue
  i,j=[tris[t].polygon_index for t in (a,b)]
  data.append((mats[i],mats[j],i,j,*[np.round(tris[t].center,2) for t in [a,b]]))
 print('crossings',len(data),Counter((a,b) for a,b,*_ in data).most_common(25))
 Path('tmp/'+obj.name+'-joins.txt').write_text('\n'.join(map(str,data)))
def review():
 scene=bpy.context.scene
 scene.render.engine='CYCLES';scene.cycles.samples=2;scene.cycles.use_denoising=False
 scene.cycles.device='CPU';scene.render.resolution_percentage=100
 scene.render.image_settings.file_format='PNG';scene.render.film_transparent=True
 scene.view_settings.view_transform='Standard';scene.view_settings.look='None'
 cam=bpy.data.objects.new('Proof camera',bpy.data.cameras.new('Lens'));scene.collection.objects.link(cam)
 cam.data.type='ORTHO';scene.camera=cam
 for name,az,alt in [('house-a',30,16),('house-b',-152,15),('winder',17,10),('pump',-47,22),('wheel',28,15),('beam',64,23)]:
  obj=bpy.data.objects.get(name)
  if not obj:continue
  for ob in list(scene.objects):
   if ob.type=='MESH':ob.hide_render=ob!=obj
  az=math.radians(az);alt=math.radians(alt)
  pos=V((sin(az)*cos(alt),-cos(az)*cos(alt),sin(alt)))
  cam.rotation_euler=(-pos).to_track_quat('-Z','Y').to_euler()
  R=cam.rotation_euler.to_matrix()
  Q=np.array([R.transposed()@v.co for v in obj.data.vertices])
  sz=np.ptp(Q,axis=0)
  cam.location=R@V((Q.max(0)+Q.min(0))*.5)+pos*58
  scene.render.resolution_x=int(680*sz[0]/max(sz[:2]));scene.render.resolution_y=int(680*sz[1]/max(sz[:2]))
  cam.data.ortho_scale=max(sz[:2])*1.06
  scene.render.filepath=str(home/f'tmp/cycles-{name}.png')
  bpy.ops.render.render(write_still=True)
