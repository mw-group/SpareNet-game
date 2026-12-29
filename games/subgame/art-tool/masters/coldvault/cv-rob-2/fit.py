def depth_test():
 # Probe secondary gear against the continuous skin, using signed nearest distance.
 m=ob.data
 cid=getarr(m.attributes['tailor'].data,'value',1,np.int32)[getarr(m.loop_triangles,'polygon_index',1,np.int32)]
 keys=A([c[0] for c in C])[cid]
 tr=getarr(m.loop_triangles,'vertices',3,np.int32)
 core=np.isin(keys,['vest','yoke','arm','palm','digit','thumb','face','seat','trouser','belt','sole','boot','wrap'])
 core|=(cid==next(i for i,v in enumerate(C) if v[0]=='hair'))
 trcore=tr[core].tolist();which=keys[core]
 group={k:np.unique(tr[keys==k]) for k in ['sash','knot','cuff','band','pouch','keeper','pocket','flap','mask','edge']}
 data={k:[] for k in group}
 for act in [None]+list(bpy.data.actions):
  name=act.name if act else 'bind'
  for t in ([.17,.47,.82] if act else [0]):
   if act:pose(name,t)
   model=ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
   xyz=getarr(model.vertices,'co',3)*1000
   tree=BVHTree.FromPolygons(xyz.tolist(),trcore,all_triangles=True)
   for k,ids in group.items():
    depths=[]
    for j,p in zip(ids,xyz[ids].tolist()):
     v,n,who,d=tree.find_nearest(p)
     if d>19 and n.dot(v-Vector(p))>0:
      def backface(q):
       _,normal,_,_=tree.ray_cast(p,q)
       return normal!=None and normal.dot(q)>0
      if sum(backface(Vector(q)) for q in ((.1,.2,1),(-1,.23,.7),(.1,-1,-.34)))>=2:depths.append((d,j,str(which[who])))
    depths.sort(reverse=True)
    if depths:data[k].append((round(depths[0][0],1),sum(d>20 for d,j,_ in depths),name,t,depths[0][2],np.round(A(V)[depths[0][1]],0).tolist()))
 import json
 with open('tmp/clearance.json','w') as output:json.dump(data,output)
 for key,vals in data.items():print('depth',key,len(group[key]),'worst',sorted(vals,reverse=True)[:3])
 rig.data.pose_position='REST'
depth_test()
