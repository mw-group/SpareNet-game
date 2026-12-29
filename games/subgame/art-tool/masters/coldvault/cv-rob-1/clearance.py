# sample signed clearance to the local jacket surface throughout the clips
def clearances():
 fs=[];points=[];tags=[]
 uv_layer=me.uv_layers.active.data
 menu=[(*c['xywh'],c['name']) for c in charts if c['mat']==0]
 tagged=set()
 for p in me.polygons:
  if p.material_index!=0:continue
  u,v=uv_layer[p.loop_start].uv*4096
  k=next(k for x,y,w,h,k in menu if x-.1<=u<=x+w+.1 and y-.1<=v<=y+h+.1)
  if k in ('coat','yoke'):fs.append(tuple(p.vertices))
  if k in ('canvas','web','welt'):
   for vi in p.vertices:
    if vi not in tagged:points.append(vi);tags.append(k);tagged.add(vi)
 run('motion')
 framecount=0;worst={}
 for a in bpy.data.actions:
  total=round(a.frame_range[1])
  for j in sorted(set([total]+list(range(0,total,1)))):
   pose(a.name,j/max(1,total))
   obj=ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
   coords=np.empty(3*len(me.vertices),dtype='f')
   obj.data.vertices.foreach_get('co',coords)
   coords=(coords.reshape(-1,3)*1000).tolist()
   tree=bvhtree.BVHTree.FromPolygons(coords,fs)
   for vid,tag in zip(points,tags):
    v=Vector(coords[vid]);co,n,idx,dist=tree.find_nearest(v,65)
    if co is None:continue
    sep=(co-v).dot(n)
    if sep>worst.get(tag,(0,))[0]:worst[tag]=(sep,a.name,j,vid,tuple(me.vertices[vid].co))
   framecount+=1
 print('clearance',framecount,worst)
clearances()
