import bpy, numpy as np, math, os,time
from mathutils.bvhtree import BVHTree
from mathutils import Vector
from collections import defaultdict, Counter
import sculpt as m
def key(name):
 return name.strip('+-0123456789')
def uvmap(obj):
 me=obj.data
 me.uv_layers.new(name='Ines')
 bpy.context.view_layer.objects.active=obj
 bpy.ops.object.select_all(action='DESELECT');obj.select_set(True)
 seams={}
 for f,c,uv in zip(m.F,m.C,m.D):
  cat=key(c)
  for j,a in enumerate(f):
   b=f[j-1];e=tuple(sorted([a,b]));q=tuple(round(x,4) for x in uv[j if a<b else j-1])
   cut=c
   if cat=='smock': cut+=str(uv[0][1]>=17)
   if cat=='sleeveR' or cat=='sleeveL':cut+=str(uv[0][1]>=5)
   if cat=='jeansR' or cat=='jeansL':cut+=str(uv[0][1]>=3)
   if cat=='mane':cut+=str(uv[0][0]>=.5)
   if cat in ('face','ear','soleR','soleL') or c.startswith(('tip','bowEnd','thumbtip','tailtip')):q=0
   pair=(cut,q)
   seams[e]=pair if e not in seams else pair!=seams[e]
 for e in me.edges:e.use_seam=seams[e.key]
 bpy.ops.object.mode_set(mode='EDIT')
 bpy.ops.mesh.select_all(action='SELECT')
 bpy.ops.uv.unwrap(method='ANGLE_BASED',margin=.001)
 bpy.ops.object.mode_set(mode='OBJECT')
 uv=me.uv_layers.active.data
 for p,c,f,d in zip(me.polygons,m.C,m.F,m.D):
  if key(c)=='curl':
   for i in p.loop_indices:
    a,b=d[f.index(me.loops[i].vertex_index)]
    uv[i].uv=((a if c=='curl1' else 1-a)*.11,b*.03)
 bpy.ops.object.mode_set(mode='EDIT')
 bpy.ops.uv.average_islands_scale()
 bpy.ops.object.mode_set(mode='OBJECT')
 uv=me.uv_layers.active.data
 for p,c in zip(me.polygons,m.C):
  a=key(c);sz={'face':1.94,'smock':1.27,'neck':.76,'seat':.8,'ear':1,'mane':1.02,'mantle':1,'bang':1.17,'soleR':.88,'soleL':.88}.get(a,1)
  for i in p.loop_indices:uv[i].uv*=sz
 bpy.ops.object.mode_set(mode='EDIT')
 bpy.ops.uv.select_all(action='SELECT')
 bpy.ops.uv.pack_islands(rotate=True,margin_method='FRACTION',margin=.00435,shape_method='CONCAVE',rotate_method='ANY')
 bpy.ops.object.mode_set(mode='OBJECT')
 me.calc_loop_triangles()
 report(me)
 np.save("tmp/uv.npy",np.array([v.uv for v in me.uv_layers.active.data]))
def report(me):
 uv=me.uv_layers.active.data
 triangles=me.loop_triangles
 xy=np.array([[uv[i].uv for i in t.loops] for t in triangles])
 ab=xy[:,1]-xy[:,0];ac=xy[:,2]-xy[:,0]; area=(ab[:,0]*ac[:,1]-ac[:,0]*ab[:,1])*.5
 names=[m.C[t.polygon_index] for t in triangles]
 print('coverage',abs(area).sum(),'flips',Counter(names[i] for i in np.where(area<=0)[0]))
 for i in np.where(area<0)[0][:16]:
  p=triangles[i].polygon_index
  print(p,names[i],m.D[p][0],area[i]*1024**2)
 print('density',[(n,round(1024*np.sqrt(sum(abs(a) for a,c in zip(area,names) if c==n)/sum(t.area for t,c in zip(triangles,names) if c==n)))) for n in dict.fromkeys(names)])
def ao(me):
 # cosine-weighted hemisphere, broad and tight occlusion
 tree=BVHTree.FromPolygons([v.co for v in me.vertices],[p.vertices[:] for p in me.polygons])
 steps=128;A=[]
 rays=[]
 for j in range(steps):
  a=j*2.399963;r=math.sqrt((j+.5)/steps);rays.append(Vector((r*math.cos(a),r*math.sin(a),math.sqrt(1-r*r))))
 for v in me.vertices:
  n=v.normal;p=v.co+n*.0015
  rot=n.to_track_quat('Z','Y');tot=0
  for ray in rays:
   d=tree.ray_cast(p,rot@ray,.32)[3]
   if d!=None:tot+=.42*math.exp(-d/.04)+.58*math.exp(-d/.19)
  A.append(tot/steps)
 return A
def raster(me,N=1024):
 uv=me.uv_layers.active.data
 occ=ao(me)
 attr=np.asarray([(*np.array(v.co)*1000,*np.array(v.normal),a) for v,a in zip(me.vertices,occ)])
 P=[];L=[];tri=[]
 for t in me.loop_triangles:
  face=t.polygon_index;f=m.F[face]
  xy=np.array([uv[i].uv for i in t.loops])*N-.5
  lo=np.maximum(np.ceil(xy.min(0)).astype(int),0);hi=np.minimum(np.floor(xy.max(0)).astype(int),N-1)
  if np.any(lo>hi):continue
  y,x=np.mgrid[lo[1]:hi[1]+1,lo[0]:hi[0]+1]
  xy0=xy[0];matrix=np.linalg.inv((xy[1:]-xy0).T)
  weights=(np.column_stack([x.ravel(),y.ravel()])-xy0)@matrix.T
  mat=np.column_stack([1-weights.sum(1),weights])
  ix=np.all(mat>=-1e-8,axis=1)
  if not ix.any():continue
  verts=list(t.vertices); ad=np.column_stack([attr[verts],np.array([m.D[face][f.index(v)] for v in verts])])
  P.append(mat[ix]@ad)
  L.append((y.ravel()*N+x.ravel())[ix])
  tri.append(np.full(ix.sum(),face))
 data=np.concatenate(P).astype('f'); ids=np.concatenate(L);faces=np.concatenate(tri)
 bad,count=np.unique(ids,return_counts=True);hits=bad[count>1]
 print('overlap px',len(hits),Counter(m.C[int(i)] for i in faces[np.isin(ids,hits)]).most_common(20))
 np.savez('tmp/bake.npz',data=data,ids=ids,faces=faces,N=N)
def finish(me):
 import paint
 src=np.load('tmp/bake.npz');data=src['data'];ids=src['ids'];faces=src['faces'];N=int(src['N'])
 surface=np.zeros((N*N,3),dtype='f')
 labels=np.array([key(c) for c in m.C])
 for cat in dict.fromkeys(labels):
  idx=np.where(np.isin(faces,np.where(labels==cat)[0]))[0]
  if len(idx):surface[ids[idx]]=paint.shade(cat,*data[idx].T)
 ok=np.zeros(N*N,dtype=bool);ok[ids]=True
 surface=surface.reshape(N,N,3);ok=ok.reshape(N,N)
 # extend paint into the gutters
 for j in range(7*N//1024):
  total=np.zeros_like(surface);cnt=np.zeros(ok.shape,dtype='f')
  for off,axis in [(1,0),(1,1),(-1,0),(-1,1)]:
   total+=np.roll(surface,off,axis);cnt+=np.roll(ok,off,axis)
  ix=(~ok)&(cnt>0)
  surface[ix]=total[ix]/cnt[ix,None]
  ok|=ix
 surface[~ok]=[105,50,38]
 f=N//1024
 img=bpy.data.images.new('Clementine',width=1024,height=1024,alpha=False)
 rgba=np.ones((1024,1024,4),dtype='f')
 rgba[:,:,:3]=np.clip(surface.reshape(1024,f,1024,f,3).mean((1,3))/255,0,1)
 img.pixels.foreach_set(rgba.ravel())
 img.filepath_raw=os.path.abspath('tmp/paint.jpg')
 img.file_format='JPEG';img.save(quality=99)
 tex=bpy.data.images.load(img.filepath_raw)
 mat=bpy.data.materials.get('wax')
 mat.use_nodes=True
 nodes=mat.node_tree.nodes;nodes.clear()
 out=nodes.new('ShaderNodeOutputMaterial')
 bs=nodes.new('ShaderNodeBsdfPrincipled')
 it=nodes.new('ShaderNodeTexImage');it.image=tex;nodes.active=it
 mat.node_tree.links.new(it.outputs[0],bs.inputs['Base Color'])
 mat.node_tree.links.new(bs.outputs[0],out.inputs[0])
 me.materials.clear();me.materials.append(mat)
