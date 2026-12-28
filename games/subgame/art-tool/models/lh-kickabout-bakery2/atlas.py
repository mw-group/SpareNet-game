import bpy, bmesh, math, numpy as np,model as M
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from collections import defaultdict
def unwrap(obj):
 mesh=obj.data
 bpy.context.view_layer.objects.active=obj
 obj.select_set(True)
 mesh.uv_layers.new(name='Canvas')
 def mode(s):bpy.ops.object.mode_set(mode=s)
 mode('EDIT')
 bpy.ops.mesh.select_all(action='SELECT')
 bpy.ops.uv.unwrap(method='MINIMUM_STRETCH',iterations=15,no_flip=True,fill_holes=True,correct_aspect=True,margin=0.001)
 mode('OBJECT')
 mesh.calc_loop_triangles()
 layer=mesh.uv_layers.active.data
 parent=list(range(len(M.F)))
 def root(k):
  while parent[k]!=k:k=parent[k]
  return k
 seen={}
 seams=set(e.key for e in mesh.edges if e.use_seam)
 for f in mesh.polygons:
  for k in f.edge_keys:
   if k in seams:continue
   if k in seen:parent[root(f.index)]=root(seen[k])
   else:seen[k]=f.index
 groups=defaultdict(list)
 for t in mesh.loop_triangles:groups[root(t.polygon_index)].append(t)
 print('islands',len(groups))
 for g,tris in groups.items():
  name=M.F[g][1]
  if name.startswith('thumb') or name in ('fringe','tie','bow'):
   for t in tris:
    ids,tag,uv=M.F[t.polygon_index]
    for i,v in zip(t.loops,t.vertices):
     a,b=uv[ids.index(v)]
     if name in ('tie','bow'):
      if min(co[1] for co in uv)==3:a=a*5/6+1/6
      layer[i].uv=((a if name=='tie' else -a), b*.226)
      continue
     layer[i].uv=((-a if name=='thumbR' else a), b*(.30 if name!='fringe' else .26))
  density=1.0
  for cat,rate in [('face',2.32),('rim',.72),('cap',.86),('band',.84),('fringe',1.2),('chin',.72),('inner',.9),('tie',1.2),('bow',1.05),('shirt',1.19),('thigh',1.19),('seat',1.17),('arm',.85),('end',.63),('tread',.8),('sole',.81),('hem',.7)]:
   if name.startswith(cat):density=rate
  idx=set();area=0;uvarea=0
  for t in tris:
   a,b,c=[layer[i].uv for i in t.loops]
   uvarea+=abs((b-a).cross(c-a))*.5;area+=t.area
   idx.update(t.loops)
  scale=density*math.sqrt(area/max(uvarea,1e-11))
  for i in idx:layer[i].uv*=scale
 mode('EDIT')
 bpy.ops.mesh.select_all(action='SELECT')
 bpy.ops.uv.select_all(action='SELECT')
 bpy.ops.uv.pack_islands(rotate=True,rotate_method='ANY',margin=.0104,margin_method='ADD',shape_method='CONCAVE')
 mode('OBJECT')
 mesh.calc_loop_triangles()
 layer=mesh.uv_layers.active.data
 uv=np.array([d.uv[:] for d in layer])
 print('uv range',uv.min(0),uv.max(0))
 area=0; signs=defaultdict(list)
 for t in mesh.loop_triangles:
  a,b,c=[layer[i].uv for i in t.loops]
  d=(b-a).cross(c-a)*.5
  area+=abs(d)
  if d<=1e-10:signs[M.F[t.polygon_index][1]].append((t.polygon_index,round(d*1024**2,2)))
 print('usage',round(area*100,2),'flips',dict(signs))
 return uv
def occlusion(mesh):
 # Cosine-weighted short-range sky occlusion baked on the cage
 bvh=BVHTree.FromPolygons([Vector(v) for v in M.V],[l.vertices for l in mesh.loop_triangles],all_triangles=True)
 result=[]
 rays=[]
 for i in range(192):
  d=(i+.5)/192;a=i*2.399963
  rays.append(Vector((math.cos(a)*math.sqrt(d),math.sin(a)*math.sqrt(d),math.sqrt(1-d))))
 for i,v in enumerate(mesh.vertices):
  normal=v.normal
  rot=normal.to_track_quat('Z','Y')
  pos=Vector(M.V[i])+normal*1.25
  occ=0
  for u in rays:
   ray=rot@u
   hit=bvh.ray_cast(pos,ray,235)[3]
   if hit!=None:occ+=math.exp(-hit*.009)*(1.05+.3*ray.z)
  result.append(occ/len(rays))
 return result
def gather(mesh,UV,ss):
 # Barycentric rasterizer. Paint all adjacent charts from the same surface attributes.
 n=1024*ss
 ao=occlusion(mesh)
 base=np.column_stack((np.array(M.V),np.array([v.normal[:] for v in mesh.vertices]),ao))
 samples=defaultdict(list)
 for t in mesh.loop_triangles:
  ids,tag,params=M.F[t.polygon_index]
  a,b,c=UV[list(t.loops)]*n-.5
  x0,y0=np.ceil(np.minimum(np.minimum(a,b),c)).astype('i')
  x1,y1=np.floor(np.maximum(np.maximum(a,b),c)).astype('i')
  if x1<x0 or y1<y0:continue
  y,x=np.mgrid[y0:y1+1,x0:x1+1]
  u,v=b-a;c1,c2=c-a
  det=u*c2-v*c1
  l=((x-a[0])*c2-(y-a[1])*c1)/det
  m=((y-a[1])*u-(x-a[0])*v)/det
  inside=(l>=0)&(m>=0)&(l+m<=1)
  tri=np.column_stack((base[list(t.vertices)],[params[ids.index(k)] for k in t.vertices]))
  l=l[inside,None];m=m[inside,None]
  q=tri[0]+l*(tri[1]-tri[0])+m*(tri[2]-tri[0])
  samples[tag].append((y[inside]*n+x[inside],q.astype('f')))
 return samples
def bake(mesh,UV,ss=2):
 import brush
 samples=gather(mesh,UV,ss)
 rgb=np.zeros(((1024*ss)**2,3),dtype=np.float32)
 mask=np.zeros(len(rgb),np.int8)
 for tag,rows in samples.items():
  ix,arr=[np.concatenate(g) for g in zip(*rows)]
  np.add.at(mask,ix,1)
  rgb[ix]=brush.paint(tag,*arr.T)
 print('UV overdraw count',np.sum(mask>1))
 n=1024
 mask=mask.reshape(n,ss,n,ss).sum(axis=(1,3))
 rgb=rgb.reshape(n,ss,n,ss,3).sum(axis=(1,3))/np.maximum(1,mask[:,:,None])
 valid=mask>0
 for k in range(12):
  old=valid.copy()
  for delta,axis in ((-1,0),(1,0),(1,1),(-1,1),((-1,-1),(0,1)),((1,1),(0,1)),((-1,1),(0,1)),((1,-1),(0,1))):
   edge=np.roll(old,delta,axis)&~valid
   rgb[edge]=np.roll(rgb,delta,axis)[edge]
   valid|=edge
 rgb[~valid]=[139,63,41]
 rgb=np.clip(rgb,1,255)/255
 return np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
