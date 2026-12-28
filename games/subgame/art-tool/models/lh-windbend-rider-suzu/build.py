from form import *
import subprocess, time
from mathutils.bvhtree import BVHTree
from gltfdata import Glb
person()
bike()
from skin import balance
balance(P,W,F)
def orient():
 edges=defaultdict(list)
 for i,(n,r,u) in enumerate(F):
  for a,b in zip(r,r[1:]+r[:1]):edges[tuple(sorted((a,b)))].append((i,a<b))
 graph=defaultdict(list)
 for e,v in edges.items():
  if len(v)<2:continue
  assert len(v)==2,(e,v)
  (a,i),(b,j)=v
  graph[a].append((b,i==j));graph[b].append((a,i==j))
 visited=set();groups=[]
 for i in range(len(F)):
  if i in visited:continue
  order={i:False};todo=[i]
  while todo:
   a=todo.pop()
   for b,sgn in graph[a]:
    flip=order[a]^sgn
    if b not in order: order[b]=flip;todo.append(b)
    else:assert order[b]==flip
  visited.update(order)
  arr=np.array([[P[j] for j in F[q][1]] for q in order])
  vol=(np.linalg.det(arr-arr.mean(axis=(0,1)))*(1-2*np.array(list(order.values())))).sum()
  groups.append((F[i][0],len(order)))
  for q in order:
   if order[q]^(vol<0):
    n,r,u=F[q];F[q]=n,r[::-1],u[::-1]
 return groups
groups=orient()
print('Components',groups,len(F))
def pack(scale):
 free=[(0,0,1023,1023)];out={}
 for name,(w,h) in sorted(C.items(),key=lambda item:-max(item[1])):
  w,h=max(8,int(w*scale))+10,max(8,int(h*scale))+10
  slots=[(min(a-p,b-q),max(a-p,b-q),y,x,p,q,k) for x,y,a,b in free for p,q,k in [(w,h,0),(h,w,1)] if a>=p and b>=q]
  if not slots:return
  _,_,y,x,w,h,k=min(slots)
  out[name]=(x+5,y+5,w-10,h-10,k)
  t=[]
  for i,j,a,b in free:
   if i>=x+w or j>=y+h or i+a<=x or j+b<=y:t.append((i,j,a,b));continue
   if i<x:t.append((i,j,x-i,b))
   if j<y:t.append((i,j,a,y-j))
   if i+a>x+w:t.append((x+w,j,i+a-x-w,b))
   if j+b>y+h:t.append((i,y+h,a,j+b-y-h))
  free=[v for i,v in enumerate(t) if not any(q!=i and l<=v[0] and m<=v[1] and l+a>=v[0]+v[2] and m+b>=v[1]+v[3] for q,(l,m,a,b) in enumerate(t))]
 return out
for scale in np.arange(1,.35,-.005):
 atlas=pack(scale)
 if atlas:break
print('Packing',scale,sum(a*b for x,y,a,b,k in atlas.values()))
# Check the exact chart bounds before rasterizing the atlas.
for i,(name,(x,y,a,b,k)) in enumerate(atlas.items()):
 for q,r,w,h,_ in list(atlas.values())[i+1:]:
  assert max(q-x-a,x-q-w,r-y-b,y-r-h)>=10
for name,ix,uvs in F:assert np.min(uvs)>=0 and np.max(uvs)<=1,(name,uvs)
def coord(n,u):
 x,y,a,b,k=atlas[n]
 return np.array([x,y])+np.array(u)[...,::-1 if k else 1]*[a,b]
obj={};NS=np.zeros((len(F),3,3));V=np.array(P)
exec(open("sockets.py").read())
for shine,na,mt in [(False,'frame','solid'),(True,'frame-light','lit_shine')]:
 o=obj[na]=bpy.data.objects[na]
 old=o.data
 mesh=bpy.data.meshes.new(na)
 faceids=[i for i,(n,r,u) in enumerate(F) if n.startswith('light')==shine]
 faceidx=[F[i][1] for i in faceids]
 vv=sorted(set(j for f in faceidx for j in f));ids={x:i for i,x in enumerate(vv)}
 mesh.from_pydata((V[vv]*.001).tolist(),[],[[ids[i] for i in r] for r in faceidx])
 o.data=mesh
 bpy.data.meshes.remove(old)
 mesh.name=na
 o.vertex_groups.clear()
 vgs={b.name:o.vertex_groups.new(name=b.name) for b in rig.data.bones}
 for x,j in ids.items():
  for bn,v in W[x].items():vgs[bn].add([j],v,'REPLACE')
 for p in mesh.polygons:p.use_smooth=True
 for e in mesh.edges:
  if tuple(sorted(vv[i] for i in e.vertices)) in hard:e.use_edge_sharp=True
 uv=mesh.uv_layers.new(name='UVMap')
 for j,i in enumerate(faceids):
  n,r,u=F[i]
  for l,a in enumerate(coord(n,u)):
   uv.data[3*j+l].uv=a/1024
 mesh.update()
 bpy.context.view_layer.update()
 NS[faceids]=np.array([tuple(n.vector) for n in mesh.corner_normals]).reshape((-1,3,3))
 mat=bpy.data.materials[mt]
 mesh.materials.append(mat)
 nt=mat.node_tree;nt.nodes.clear()
 sh=nt.nodes.new('ShaderNodeBsdfPrincipled')
 out=nt.nodes.new('ShaderNodeOutputMaterial')
 nt.links.new(sh.outputs[0],out.inputs[0])
 tx=nt.nodes.new('ShaderNodeTexImage');nt.nodes.active=tx
 nt.links.new(tx.outputs[0],sh.inputs[0])
obj['frame'].select_set(True)
bpy.context.view_layer.objects.active=obj['frame']
if "audit" in args:exec(open("audit.py").read())
if "hide" in args:exec(open("visible.py").read())
exec(open('bake.py').read())
tex=bpy.data.images.load(D+'/tmp/suzu.jpg')
for o in obj.values():o.data.materials[0].node_tree.nodes.active.image=tex
rig.data.pose_position='POSE'
rig.animation_data_clear()
for bone in rig.pose.bones:bone.matrix_basis=Matrix.Identity(4)
bpy.context.view_layer.update()
exec(open('views.py').read())
if 'export' in args or not args:
 exec(open('deliver.py').read())
 exec(open('finalviews.py').read())
