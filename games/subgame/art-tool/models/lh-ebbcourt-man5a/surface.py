import bpy, numpy as np, math, time
from collections import Counter, defaultdict
from mathutils.bvhtree import BVHTree
from mathutils import Vector
def unwrap(me,g,cache=False):
 start=time.time()
 uv=me.uv_layers.new(name='Atlas')
 def update(data):
  uv.data.foreach_set('uv',data.astype('f').ravel())
  me.update()
 if cache:
  update(np.load('tmp/uv.npy'))
  return
 bpy.ops.object.mode_set(mode='EDIT')
 bpy.ops.mesh.select_all(action='SELECT')
 bpy.ops.uv.unwrap(method='ANGLE_BASED',fill_holes=True,margin=.001)
 bpy.ops.uv.select_all(action='SELECT')
 bpy.ops.uv.average_islands_scale()
 bpy.ops.object.mode_set(mode='OBJECT')
 from bpy_extras.mesh_utils import mesh_linked_uv_islands
 islands=mesh_linked_uv_islands(me)
 print('islands',len(islands))
 uv=me.uv_layers.active;data=np.array([p.uv[:] for p in uv.data])
 for island in islands:
  kind=Counter(g.parts[p] for p in island).most_common()[0][0]
  loops=[i for p in island for i in me.polygons[p].loop_indices]
  scale={'face':2.18,'ear':1.24,'crest':1.08,'nape':1.21,'visor':1.18,'sole':.6,'digit':.89,'thumb':.92,'foot':1.03,'calf':.89,'arm':.96,'short':.98,'chin':.72}.get(kind,1)
  data[loops]*=scale
 update(data)
 bpy.ops.object.mode_set(mode='EDIT')
 bpy.ops.uv.select_all(action='SELECT')
 bpy.ops.uv.pack_islands(rotate=True,rotate_method='ANY',margin_method='FRACTION',margin=.0051,shape_method='CONVEX')
 bpy.ops.object.mode_set(mode='OBJECT')
 uv=me.uv_layers.active;data=np.array([p.uv[:] for p in uv.data])
 # Untangle any concave boundary at a lock tip before the bake.
 me.calc_loop_triangles()
 from collections import defaultdict
 for _ in range(18):
  byloop=defaultdict(list)
  for i,uvco in enumerate(data):byloop[tuple(uvco)].append(i)
  fixes={}
  for t in me.loop_triangles:
   a,b,c=data[list(t.loops)]
   u,v=b-a,c-a
   det=u[0]*v[1]-u[1]*v[0]
   if det>1.1e-6:continue
   for orig,left,right in [(a,b,c),(b,c,a),(c,a,b)]:
    edge=right-left
    if np.linalg.norm(edge)<1.e-9:continue
    offs=(1.6e-6-det)*np.array([-edge[1],edge[0]])/np.dot(edge,edge)
    fixes[tuple(orig)]=offs*.45
  if not fixes:break
  for orig,offset in fixes.items():data[byloop[orig]]+=offset
 update(data)
 np.save('tmp/uv.npy',data)
 print('unwrap took',time.time()-start)
def ambient(me):
 # cosine weighted occlusion sampled on the actual connected mesh
 bvh=BVHTree.FromPolygons([v.co for v in me.vertices],[list(t.vertices) for t in me.loop_triangles],all_triangles=True)
 samples=80
 d=[]
 for i in range(samples):
  r=math.sqrt((i+.5)/samples);a=i*2.39996323
  d.append(Vector((r*math.cos(a),r*math.sin(a),math.sqrt(1-r*r))))
 values=[]
 for v in me.vertices:
  n=v.normal.normalized()
  M=n.to_track_quat('Z','Y').to_matrix()
  o=v.co+n*.0015
  total=0
  for u in d:
   hit=bvh.ray_cast(o,M@u,.21)[-1]
   if hit is not None:total+=(1-hit/.21)**1.5
  values.append(total/samples)
 return values
def bake(me,g,shader,size=1024):
 me.calc_loop_triangles()
 uv=np.array([p.uv[:] for p in me.uv_layers.active.data])*size-.5
 xyz=np.array(g.P)
 normal=np.array([v.normal[:] for v in me.vertices])
 attrs=np.array(g.A)
 ao=ambient(me)
 features=np.column_stack((xyz,normal,ao,attrs))
 pix=np.zeros((size,size,11),dtype='f')
 group=np.zeros((size,size),dtype='i')
 labels=['none']+sorted(set(g.parts));dups=Counter();flips=Counter()
 for t in me.loop_triangles:
  k=g.parts[t.polygon_index]
  a,b,c=uv[list(t.loops)]
  low=np.ceil(np.minimum(np.minimum(a,b),c)).astype(int)
  high=np.floor(np.maximum(np.maximum(a,b),c)).astype(int)
  b=b-a;c=c-a
  det=b[0]*c[1]-b[1]*c[0]
  if det<=0:flips[k]+=1
  if abs(det)<1.e-7:continue
  y,x=np.mgrid[low[1]:high[1]+1,low[0]:high[0]+1]
  r=x-a[0];s=y-a[1]
  u=(r*c[1]-s*c[0])/det;v=(s*b[0]-r*b[1])/det
  mask=(u>=0)&(v>=0)&(u+v<=1)
  y=y[mask];x=x[mask];u=u[mask];v=v[mask]
  dups[k]+=np.count_nonzero(group[y,x])
  local=features[list(t.vertices)]
  if k=='crest':
   root=(local[:,-1]<0)|(local[:,-4]==0)
   local[root,-4]=0
   if root.any() and not root.all():
    local[root,-3:]=local[~root,-3:].mean(axis=0)
  if k=='ear':local[local[:,-1]<0,-4]=-.7
  pix[y,x]=np.column_stack((1-u-v,u,v))@local
  group[y,x]=labels.index(k)
 print('raster',np.count_nonzero(group)/size**2, 'inversions',flips,'overlap',+dups)
 rgb=np.zeros((size,size,3),dtype='f')
 for i,k in enumerate(labels[1:],1):
  mask=group==i
  if not mask.any():continue
  rgb[mask]=shader(k,*pix[mask].T)
 mask=group>0
 # nearest colour bleed
 for i in range(11):
  chosen=mask.copy()
  for axis in [0,1]:
   for shift in [-1,1]:
    take=np.roll(mask,shift,axis)&~chosen
    rgb[take]=np.roll(rgb,shift,axis)[take]
    chosen|=take
  mask=chosen
 rgb[~mask]=[149,77,54]
 im=bpy.data.images.new('Low tide',width=size,height=size,alpha=False)
 rgba=np.ones((size,size,4),dtype='f')
 rgba[:,:,:3]=np.clip(rgb/255,0,1)
 im.pixels.foreach_set(rgba.ravel())
 im.update()
 sc=bpy.context.scene
 sc.render.image_settings.file_format='JPEG'
 sc.render.image_settings.quality=98
 sc.render.image_settings.color_mode='RGB'
 import os
 # Save with standard sRGB transfer
 im.save_render(os.path.abspath('tmp/color.jpg'),scene=sc)
 img=bpy.data.images.load(os.path.abspath('tmp/color.jpg'))
 mat=bpy.data.materials.get('wax')
 mat.use_nodes=True
 tree=mat.node_tree
 tree.nodes.clear()
 out=tree.nodes.new('ShaderNodeOutputMaterial')
 node=tree.nodes.new('ShaderNodeBsdfPrincipled')
 tex=tree.nodes.new('ShaderNodeTexImage')
 tex.image=img
 tree.links.new(tex.outputs[0],node.inputs['Base Color'])
 tree.links.new(node.outputs[0],out.inputs[0])
 tree.nodes.active=tex
 me.materials.append(mat)
 return img
