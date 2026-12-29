from form import *
import bmesh,time
start=time.time()
def stamp(*a):print(round(time.time()-start,2),*a,flush=True)
def packing(h):
 group=[i for i,c in enumerate(C) if c[1]==h]
 def go(density):
  free=[(0,0,4096,4096)];rects={}
  for i in sorted(group,key=lambda i:-max(C[i][-2:])):
   w,h=[ceil(v*density)+20 for v in C[i][-2:]]
   best=None
   for x,y,a,b in free:
    for t,p,q in [(0,w,h),(1,h,w)]:
     if p>a or q>b:continue
     cand=(min(a-p,b-q),max(a-p,b-q),x,y,p,q,t)
     if not best or cand<best:best=cand
   if not best:return None
   _,_,x,y,p,q,t=best
   rects[i]=(x+10,y+10,p-20,q-20,t)
   nextfree=[]
   for u,v,a,b in free:
    if u+a<=x or v+b<=y or u>=x+p or v>=y+q:nextfree.append((u,v,a,b));continue
    if u<x:nextfree.append((u,v,x-u,b))
    if v<y:nextfree.append((u,v,a,y-v))
    if u+a>x+p:nextfree.append((x+p,v,u+a-x-p,b))
    if v+b>y+q:nextfree.append((u,y+q,a,v+b-y-q))
   free=[r for r in set(nextfree) if min(r[2:])>19 and not any(l<=r[0] and m<=r[1] and l+a>=r[0]+r[2] and m+b>=r[1]+r[3] and (l,m,a,b)!=r for l,m,a,b in nextfree)]
  return rects
 lo=.2;hi=14
 for j in range(12):
  mid=(lo+hi)/2
  if go(mid):lo=mid
  else:hi=mid
 stamp('density',lo)
 return go(lo)
rects=packing(0)|packing(1)
def meshmake():
 mesh=bpy.data.meshes.new('body')
 mesh.from_pydata((A(V)*.001).tolist(),[],F)
 mesh.uv_layers.new(name='UVMap')
 uv=mesh.uv_layers.active.data
 attr=mesh.attributes.new('tailor','INT','FACE')
 ob=bpy.data.objects.new('body',mesh);sc.collection.objects.link(ob)
 for i,(kind,h,a,b,*_) in enumerate(C):
  l,t,x,y,rot=rects[i]
  for j in range(a,b):
   face=mesh.polygons[j];face.use_smooth=True;face.material_index=h
   attr.data[j].value=i
   for idx,(u,v) in zip(face.loop_indices,UV[j]):
    if rot:u,v=1-v,u
    uv[idx].uv=((l+u*x)/4096,(t+v*y)/4096)
 bm=bmesh.new();bm.from_mesh(mesh)
 bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
 # orient open circular pieces by radial outward direction
 bm.faces.ensure_lookup_table()
 for i,(kind,h,a,b,*_) in enumerate(C):
  if kind not in ['bronze','rubber','band','gstrap','edge','filter','lens','mask','lace']:continue
  fs=[bm.faces[j] for j in range(a,b)]
  vs=set(v for f in fs for v in f.verts)
  if not any(e.is_boundary for f in fs for e in f.edges):continue
  mid=sum((v.co for v in vs),Vector())/len(vs)
  val=sum(f.calc_area()*f.normal.dot(f.calc_center_median()-mid) for f in fs)
  if kind in ['lens','filter']:val=-sum(f.normal.y*f.calc_area() for f in fs)
  if val<0:bmesh.ops.reverse_faces(bm,faces=fs)
 print('boundary',sum(e.is_boundary for e in bm.edges),'overlaps',sum(len(e.link_faces)>2 for e in bm.edges))
 bm.to_mesh(mesh);bm.free();mesh.update()
 for name in rig.data.bones.keys():
  vg=ob.vertex_groups.new(name=name)
  for i,w in enumerate(W):
   if name in w:vg.add([i],w[name]/sum(w.values()),'REPLACE')
 ob.parent=rig
 mod=ob.modifiers.new('skin','ARMATURE');mod.object=rig
 bpy.context.view_layer.objects.active=ob;ob.select_set(True)
 rig.animation_data_clear()
 rig.data.pose_position='REST'
 return ob
ob=meshmake()
stamp('built')
exec(open('pose.py').read())
exec(open('clearance.py').read())
def nodecolor(c):return tuple((x/255)**2.2 for x in c)+(1,)
def flatcolor():
 palette={'trouser':'aa6421','arm':'ab7051','face':'be805b','hair':'34241b','vest':'97816b','belt':'4c3021','lens':'142125','bronze':'ae9170','mask':'c4b6a3','tool':'898887','filter':'756251'}
 for i,(kind,h,a,b,*_) in enumerate(C):
  k=kind
  for name,keys in [('trouser','wrap knot sash cuff flap pocket seat'),('belt','pouch boot band lace keeper wood oxide'),('arm','ear thumb digit palm'),('hair','lock gstrap rubber sole'),('bronze','snap brass steel'),('mask','edge')]:
   if kind in keys.split():k=name
  col=nodecolor(bytes.fromhex(palette.get(k,'af805e')))
  mat=bpy.data.materials.new(kind);mat.diffuse_color=col
  ob.data.materials.append(mat)
 for p in ob.data.polygons:p.material_index=ob.data.attributes['tailor'].data[p.index].value
if 'clay' in args:flatcolor()
else:exec(open('bake.py').read())
exec(open('stage.py').read())
