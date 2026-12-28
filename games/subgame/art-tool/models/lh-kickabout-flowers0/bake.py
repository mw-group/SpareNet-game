import numpy as np, bpy,bmesh,os,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import sculpt as m
from collections import Counter
def pack(scale,pad=10):
 slots=[(1,1,1022,1022)];fit={}
 for key,(w,h) in sorted(m.boxes.items(),key=lambda k:-max(k[1])):
  w,h=int(w*scale)+pad,int(h*scale)+pad
  choices=[(min(a-i,b-j),max(a-i,b-j),x,y,i,j,r) for x,y,a,b in slots for i,j,r in [(w,h,False),(h,w,True)] if i<=a and j<=b]
  if not choices:return
  _,_,x,y,w,h,r=min(choices)
  fit[key]=(x+pad/2,y+pad/2,w-pad,h-pad,r)
  remaining=set()
  for l,t,a,b in slots:
   if x+w<=l or y+h<=t or x>=l+a or y>=t+b:remaining.add((l,t,a,b));continue
   if x>l:remaining.add((l,t,x-l,b))
   if y>t:remaining.add((l,t,a,y-t))
   if x+w<l+a:remaining.add((x+w,t,l+a-x-w,b))
   if y+h<t+b:remaining.add((l,y+h,a,t+b-y-h))
  slots=[(l,t,a,b) for l,t,a,b in remaining if not any(xx<=l and yy<=t and xx+ww>=l+a and yy+hh>=t+b and (xx,yy,ww,hh)!=(l,t,a,b) for xx,yy,ww,hh in remaining)]
 return fit
def uv(fit,k,u,v):
 x,y,w,h,r=fit[k]
 if r:u,v=v,1-u
 return ((x+w*u)/1024,(y+h*v)/1024)
def build(body):
 for sc in np.arange(1.12,.7,-.005):
  fit=pack(sc)
  if fit:break
 print('Packing',sc, sum(w*h for x,y,w,h,r in fit.values())/1024**2)
 used=sorted(set(i for k,vs,uvs in m.F for i in vs))
 mp={k:i for i,k in enumerate(used)}
 mesh=bpy.data.meshes.new('garden')
 mesh.from_pydata(np.asarray(m.P)[used]/1000,[],[[mp[i] for i in vs] for k,vs,uvs in m.F])
 mesh.update()
 chart=mesh.uv_layers.new(name='Atlas')
 for p,(k,vs,uvs) in zip(mesh.polygons,m.F):
  for li,(u,v) in zip(p.loop_indices,uvs):chart.data[li].uv=uv(fit,k,u,v)
  p.use_smooth=True
 bm=bmesh.new();bm.from_mesh(mesh);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 print('manifold violations',sum(not x.is_manifold for x in bm.edges))
 bm.to_mesh(mesh);bm.free()
 body.data=mesh
 body.vertex_groups.clear()
 groups={b.name:body.vertex_groups.new(name=b.name) for b in body.parent.data.bones}
 for i,k in enumerate(used):
  for g,w in m.W[k].items():
   if w>1e-6:groups[g].add([i],w,'REPLACE')
 mesh.calc_loop_triangles();print('verts',len(mesh.vertices),'tri',len(mesh.loop_triangles))
 audit(mesh)
 return mesh,fit
def audit(mesh):
 verts=[v.co*1000 for v in mesh.vertices];ts=[tuple(t.vertices) for t in mesh.loop_triangles]
 tree=BVHTree.FromPolygons(verts,ts,all_triangles=True)
 pairs=set()
 for x,y in tree.overlap(tree):
  if x<y and not set(ts[x]).intersection(ts[y]):
   pairs.add(tuple(sorted((mesh.loop_triangles[x].polygon_index,mesh.loop_triangles[y].polygon_index))))
 print('Crossings',len(pairs),Counter(tuple(m.F[i][0] for i in p) for p in pairs))
 for a,b in sorted(pairs)[:90]:
  def info(i):
   k,vs,st=m.F[i]
   return (k,tuple(np.round(np.mean(st,axis=0),3).tolist()),tuple(map(round,np.mean([m.P[v] for v in vs],axis=0))))
  print(info(a),info(b))
 for e in mesh.edges:
  a,b=(verts[i] for i in e.vertices)
  if (a-b).length<7.95:print('tiny',tuple(map(round,a)),tuple(map(round,b)))
def occ(mesh):
 verts=[v.co*1000 for v in mesh.vertices];nn=[v.normal.copy() for v in mesh.vertices]
 tree=BVHTree.FromPolygons(verts,[list(t.vertices) for t in mesh.loop_triangles],all_triangles=True)
 ao=[]
 for p,n in zip(verts,nn):
  b=n.orthogonal().normalized();a=b.cross(n);s=0.
  for i in range(64):
   r=math.sqrt((i+.5)/64);an=i*2.39996
   ray=(a*math.cos(an)+b*math.sin(an))*r+n*math.sqrt(1-r*r)
   dis=tree.ray_cast(p+n*1.1,ray,176)[3]
   if dis!=None:s+=(1-dis/176)**1.65
  ao.append(s/64)
 return np.array(ao)
def paint(mesh,fit):
 import pigments
 chart=mesh.uv_layers.active
 atlas=np.zeros((1024,1024,3),np.float32)
 points=np.asarray([(*v.co*1000,*v.normal,d) for v,d in zip(mesh.vertices,occ(mesh))])
 triangles={k:[] for k in fit}
 for t in mesh.loop_triangles:
  k=m.F[t.polygon_index][0]
  triangles[k].append((np.asarray([chart.data[l].uv for l in t.loops])*1024,points[list(t.vertices)]))
 for k,(x,y,w,h,r) in fit.items():
  x,y=int(x),int(y)
  Y,X=np.mgrid[0:h,0:w]+.5
  pixels=np.zeros((h,w,7))
  for uv,vtx in triangles[k]:
   uv-=np.array([x,y])
   u,v=np.maximum(0,np.floor(uv.min(axis=0)).astype(int))
   i,j=np.minimum([w,h],np.ceil(uv.max(axis=0)).astype(int))
   if i<=u or j<=v:continue
   dx,dy=X[v:j,u:i]-uv[0,0],Y[v:j,u:i]-uv[0,1]
   (a,b),(c,d)=uv[1:]-uv[0]
   det=a*d-b*c
   t=(dx*d-dy*c)/det;q=(dy*a-dx*b)/det
   ok=(t>=-.0001)&(q>=-.0001)&(t+q<=1.0001)
   pixels[v:j,u:i][ok]=vtx[0]+t[ok,None]*(vtx[1]-vtx[0])+q[ok,None]*(vtx[2]-vtx[0])
  ok=np.any(pixels!=0,axis=2)
  U,V=X[ok]/w,Y[ok]/h
  if r:U,V=1-V,U
  block=np.zeros((h+10,w+10,3))
  block[5:-5,5:-5][ok]=pigments.color(k,U,V,*pixels[ok].T)
  mask=np.pad(ok,5)
  for _ in range(6):
   ex=mask.copy()
   for dy,dx in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,1),(1,-1),(-1,-1)]:
    target=(slice(max(0,dy),min(h+10,h+10+dy)),slice(max(0,dx),min(w+10,w+10+dx)))
    src=(slice(max(0,-dy),min(h+10,h+10-dy)),slice(max(0,-dx),min(w+10,w+10-dx)))
    msk=mask[src]&~ex[target]
    block[target][msk]=block[src][msk];ex[target]|=mask[src]
   mask=ex
  atlas[y-5:y+h+5,x-5:x+w+5]=block
 rgba=np.concatenate((np.clip(atlas/255,0,1),np.ones((1024,1024,1),np.float32)),axis=2)
 image=bpy.data.images.new('Flo',1024,1024,alpha=False)
 image.pixels.foreach_set(rgba.ravel())
 image.filepath_raw=os.path.abspath('garden.jpg')
 image.file_format='JPEG'
 opts=bpy.context.scene.render.image_settings
 opts.file_format='JPEG';opts.color_mode='RGB';opts.quality=98
 bpy.context.scene.view_settings.view_transform='Standard'
 image.save_render(image.filepath_raw)
 image=bpy.data.images.load(image.filepath_raw)
 mat=bpy.data.materials.get('wax');mat.use_nodes=True
 nt=mat.node_tree;nt.nodes.clear()
 bs=nt.nodes.new('ShaderNodeBsdfPrincipled');tex=nt.nodes.new('ShaderNodeTexImage')
 tex.image=image;out=nt.nodes.new('ShaderNodeOutputMaterial')
 nt.links.new(tex.outputs[0],bs.inputs['Base Color']);nt.links.new(bs.outputs[0],out.inputs['Surface'])
 nt.nodes.active=tex
 mesh.materials.append(mat)
