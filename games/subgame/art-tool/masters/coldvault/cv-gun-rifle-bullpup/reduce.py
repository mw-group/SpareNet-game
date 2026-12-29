import bpy, pickle, numpy as np,bmesh
from geometry import mod
from atlas import normal
from mathutils.bvhtree import BVHTree
def reduce():
 P=pickle.load(open("tmp/uv.pkl","rb"))
 bpy.ops.wm.read_factory_settings(use_empty=True)
 counts=[1160,248,90,98,140,1460,674,268,806,85,98,302,564,322,124,124,182,52,80,79]
 print('goal',sum(counts))
 for d,num in zip(P,counts):
  m=bpy.data.meshes.new(d['name']);m.from_pydata(d['v'].tolist(),[],d['f'].tolist());m.update()
  o=bpy.data.objects.new(d['name'],m);bpy.context.collection.objects.link(o)
  uv=m.uv_layers.new();uv.data.foreach_set("uv",(d['uv']/4096).astype('f').flatten())
  m.update()
  modifier=o.modifiers.new('resolution','DECIMATE');modifier.ratio=num/len(m.polygons);modifier.use_collapse_triangulate=True;mod(o,modifier)
  m=o.data;d['v']=np.array([v.co[:] for v in m.vertices])
  d['f']=np.array([p.vertices[:] for p in m.polygons]);d['uv']=np.array([v.uv[:] for v in m.uv_layers.active.data]).reshape(-1,3,2)*4096
  fn,areas=normal(d)
  bm=bmesh.new();bm.from_mesh(m)
  tree=BVHTree.FromBMesh(bm);overlap=tree.overlap(tree);bm.faces.ensure_lookup_table()
  inter=sum(i<j and not(set(bm.faces[i].verts)&set(bm.faces[j].verts)) for i,j in overlap)
  bm.free()
  print(d['name'],len(d['f']),inter)
 print('World',sum(len(d['f']) for d in P))
 pickle.dump(P,open('tmp/world.pkl','wb'),protocol=4)
