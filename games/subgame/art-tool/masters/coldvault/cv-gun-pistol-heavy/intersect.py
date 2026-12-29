def crossing(o,p=None):
 a=o.data
 b=p.data if p else a
 def tree(m):
  return mu.bvhtree.BVHTree.FromPolygons([v.co for v in m.vertices],[p.vertices[:] for p in m.polygons],all_triangles=True)
 t=tree(a)
 overlap=t.overlap(tree(b) if p else t)
 if p:return overlap
 return [(x,y) for x,y in overlap if x<y and not set(a.polygons[x].vertices).intersection(a.polygons[y].vertices)]
for i,(o,*_) in enumerate(parts):
 hits=crossing(o)
 if hits:print('folds',o.name,len(hits),[tuple(round(e,2) for e in o.data.polygons[x].center) for x,_ in hits[:6]])
 for p,*_ in parts[:i]:
  hits=crossing(o,p)
  if hits: print('cross',o.name,p.name,len(hits))
