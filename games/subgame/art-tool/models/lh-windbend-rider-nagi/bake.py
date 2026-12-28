from mathutils.bvhtree import BVHTree
import zlib
N=1024
print('coords',np.min(V,axis=0),np.max(V,axis=0))
# Pack the original parameterizations with room for a separate color bleed at each edge
def pack(sc):
 boxes=[(0,0,N,N)]; layout={}
 for key in sorted(T,key=lambda k:-max(T[k])*min(T[k])**.4):
  w,h=[int(l*sc)+10 for l in T[key]]
  try:
   _,_,x,y,a,b,turn=min((min(m-a,n-b),max(m-a,n-b),x,y,a,b,rot) for x,y,m,n in boxes for a,b,rot in ((w,h,0),(h,w,1)) if m>=a and n>=b)
  except ValueError:return None
  layout[key]=(x+5,y+5,w-10,h-10,turn)
  new=set()
  for i,j,m,n in boxes:
   if i>=x+a or j>=y+b or i+m<=x or j+n<=y:new.add((i,j,m,n));continue
   if i<x:new.add((i,j,x-i,n))
   if j<y:new.add((i,j,m,y-j))
   if i+m>x+a:new.add((x+a,j,i+m-x-a,n))
   if j+n>y+b:new.add((i,y+b,m,j+n-y-b))
  boxes=[z for z in new if not any(z!=q and z[0]>=q[0] and z[1]>=q[1] and z[0]+z[2]<=q[0]+q[2] and z[1]+z[3]<=q[1]+q[3] for q in new)]
 return layout
for sc in np.arange(min(1.26,(N**2*.95/sum(x*y for x,y in T.values()))**.5),.4,-.01):
 tiles=pack(sc)
 if tiles:break
print('layout',sc, sum(w*h for x,y,w,h,d in tiles.values())/N**2)
def getuv(k,uv):
 x,y,w,h,t=tiles[k]
 a,b=uv[0]*w,uv[1]*h
 return ((x+(b if t else a))/N,(y+(a if t else b))/N)
for o in list(s.objects):
 if o.type=='MESH':bpy.data.objects.remove(o,do_unlink=True)
bm=bmesh.new()
vv=[bm.verts.new(p) for p in V]
ff=[bm.faces.new([vv[i] for i in f[1]]) for f in F]
bmesh.ops.recalc_face_normals(bm,faces=ff)
bm.normal_update()
P=np.array(V)
FN=np.array([f.normal[:] for f in ff])
VN=np.array([v.normal[:] for v in vv])
for i,(key,inds,uv,tag,lgt) in enumerate(F):
 if vv[inds[1]]!=ff[i].loops[[l.vert for l in ff[i].loops].index(vv[inds[0]])].link_loop_next.vert:
  F[i]=(key,inds[::-1],uv[::-1],tag,lgt)
bm.free()
tree=BVHTree.FromPolygons(V,[f[1] for f in F],all_triangles=True)
def ao():
 samples=48
 directions=[Vector((cos(i*2.4)*sqrt(1-z*z),sin(i*2.4)*sqrt(1-z*z),z)) for i in range(samples) for z in [(i+.5)*2/samples-1]]
 ret=[]
 for p,n in zip(V,VN):
  n=Vector(n)
  p=Vector(p)+.003*n
  accm=0
  for d in directions:
   nd=d.dot(n)
   if nd<.03:continue
   dist=tree.ray_cast(p,d,.3)[3]
   if dist!=None:accm+=nd*(1-dist/.3)**2
  ret.append(min(1,accm*4/samples))
 return np.array(ret)
run('audit');occ=ao()
run('paint')
def bake():
 atlas=np.zeros((N,N,3),'f')
 count=0; overlap=0
 for key,(x,y,w,h,rot) in tiles.items():
  factor=2
  w*=factor;h*=factor
  tag=None
  pix=np.zeros((h,w,10),'f')
  for f,(k,inds,uv,t,light) in enumerate(F):
   if k!=key:continue
   tag=t
   a,b,c=np.array(uv)*[w,h]
   lo=np.maximum(0,np.floor(np.minimum(a,np.minimum(b,c))).astype(int))
   hi=np.minimum([w,h],np.ceil(np.maximum(a,np.maximum(b,c))).astype(int))
   r,z=np.meshgrid(np.arange(lo[0],hi[0]),np.arange(lo[1],hi[1]))
   px,py=r+.5-a[0],z+.5-a[1]
   b=b-a;c=c-a
   den=b[0]*c[1]-b[1]*c[0]
   if abs(den)<1e-6:print('zero uv',key,inds);continue
   v=(px*c[1]-py*c[0])/den
   q=(py*b[0]-px*b[1])/den
   mask=(v>=-1e-8)&(q>=-1e-8)&(v+q<=1.00000001)
   weights=np.stack((1-v-q,v,q),axis=-1)[mask]
   ids=list(inds)
   y1,x1=z[mask],r[mask]
   inner=(weights.min(axis=1)>1e-6)
   over=np.count_nonzero(pix[y1[inner],x1[inner],9])
   if over>0: print('over',key,f,over)
   overlap+=over
   pix[y1,x1,:3]=weights@P[ids]
   pix[y1,x1,3:6]=weights@VN[ids]
   pix[y1,x1,6:9]=FN[f]
   pix[y1,x1,9]=weights@occ[ids]+1
  yy,xx=np.where(pix[:,:,9]>0)
  count+=len(xx)
  data=pix[yy,xx]
  rgb=paint(key,tag,(xx+.5)/w,(yy+.5)/h,data[:,:3],data[:,3:6],data[:,6:9],data[:,9]-1)
  img=np.zeros((h,w,3),np.float32)
  img[yy,xx]=np.clip(rgb,1,255)
  mask=img[:,:,0]>0
  for _ in range(16):
   if mask.all():break
   for ax,step in [(0,1),(0,-1),(1,1),(1,-1)]:
    ad=np.roll(mask,step,axis=ax)&~mask
    if ax==0:ad[0 if step==1 else -1]=False
    else:ad[:,0 if step==1 else -1]=False
    jj,ii=np.where(ad)
    img[jj,ii]=img[jj-(ax==0)*step,ii-(ax==1)*step]
    mask|=ad
  img=img.reshape(h//2,2,w//2,2,3).mean((1,3))
  if rot:img=img.transpose(1,0,2)
  atlas[y-5:y+img.shape[0]+5,x-5:x+img.shape[1]+5]=np.pad(img,((5,5),(5,5),(0,0)),mode='edge')
 print('coverage',count/(N*N*4),'overlap',overlap)
 return atlas
def savepng(file,array):
 h,w,c=array.shape
 def chunk(t,b):return struct.pack('>I',len(b))+t+b+struct.pack('>I',zlib.crc32(t+b))
 out=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>2I5B',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(b''.join(b'\0'+v.tobytes() for v in np.clip(array,0,255).astype('B')),3))+chunk(b'IEND',b'')
 open(file,'wb').write(out)
savepng('tmp/paint.png',bake()[::-1])
tex=bpy.data.images.load(root+'/tmp/paint.png')
s.view_settings.view_transform='Standard'
s.render.image_settings.quality=100
s.render.image_settings.file_format='JPEG'
s.render.image_settings.color_mode='RGB'
tex.save_render(root+'/tmp/Nagi.jpg',scene=s)
tex=bpy.data.images.load(root+'/tmp/Nagi.jpg')
s.render.image_settings.file_format='PNG'
s.render.image_settings.color_mode='RGBA'
new=[]
for lit,name,matname in [(False,'frame','solid'),(True,'frame-light','lit_shine')]:
 fset=[f for f in F if f[-1]==lit]
 if not fset:continue
 m=bpy.data.meshes.new(name)
 ids=sorted(set(i for f in fset for i in f[1]))
 remap={i:j for j,i in enumerate(ids)}
 m.from_pydata([V[i] for i in ids],[],[[remap[i] for i in f[1]] for f in fset])
 uv=m.uv_layers.new()
 for face,(key,inds,vals,t,l) in zip(m.polygons,fset):
  face.use_smooth=True
  for j,val in zip(face.loop_indices,vals):uv.data[j].uv=getuv(key,val)
 m.update()
 obj=bpy.data.objects.new(name,m)
 s.collection.objects.link(obj)
 obj.parent=rig
 mod=obj.modifiers.new('rider','ARMATURE');mod.object=rig
 groups={b.name:obj.vertex_groups.new(name=b.name) for b in rig.data.bones}
 for i,orig in enumerate(ids):
  for k,v in W[orig].items():groups[k].add([i],v,'REPLACE')
 mat=bpy.data.materials.get(matname) or bpy.data.materials.new(matname)
 mat.use_nodes=True
 nt=mat.node_tree
 nt.nodes.clear()
 texnode=nt.nodes.new('ShaderNodeTexImage');texnode.image=tex
 out=nt.nodes.new('ShaderNodeOutputMaterial')
 bs=nt.nodes.new('ShaderNodeBsdfPrincipled')
 nt.links.new(texnode.outputs[0],bs.inputs[0])
 nt.links.new(bs.outputs[0],out.inputs[0])
 obj.data.materials.append(mat)
 new.append(obj)
