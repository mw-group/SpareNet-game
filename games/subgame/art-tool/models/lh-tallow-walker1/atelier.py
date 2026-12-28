import bpy, bmesh, math, os
import numpy as np
import sculpt as S
from mathutils.bvhtree import BVHTree

def extend(col,valid,steps):
 for j in range(steps):
  around=np.zeros_like(valid)
  for a,b in ((1,0),(0,1),(-1,0),(0,-1),(1,-1),(-1,-1),(1,1),(-1,1)):
   win=np.roll(valid,(a,b),(0,1)) & ~valid & ~around
   yy,xx=np.nonzero(win)
   col[yy,xx]=col[(yy-a)%len(col),(xx-b)%col.shape[1]]
   around|=win
  valid|=around
 return col
def raster():
 shape=(1024,1024)
 coords=np.zeros((*shape,13),np.float32)
 ao=shadows()
 fill=np.zeros(shape,np.int32)
 emissive=np.zeros(shape,bool)
 for ids,uv,paint,m in S.F:
  (x0,y0),(x1,y1),(x2,y2)=uv
  y,x=np.mgrid[int(min(y0,y1,y2)):math.ceil(max(y0,y1,y2)),int(min(x0,x1,x2)):math.ceil(max(x0,x1,x2))]
  den=(x1-x0)*(y2-y0)-(y1-y0)*(x2-x0)
  if abs(den)<.01:raise ValueError(uv)
  dx=x+.5-x0;dy=y+.5-y0
  a=(dx*(y2-y0)-dy*(x2-x0))/den
  b=(dy*(x1-x0)-dx*(y1-y0))/den
  ok=(a>=-1e-6)&(b>=-1e-6)&(a+b<=1.000001)
  ix=(y[ok],x[ok])
  fill[ix]+=1
  if m:emissive[ix]=1
  paint=np.column_stack([paint,ao[ids]])
  coords[ix]=paint[0]+(paint[1]-paint[0])*a[ok,None]+(paint[2]-paint[0])*b[ok,None]
 print('Atlas fill',np.mean(fill>0))
 return coords,fill>0,emissive
def bake(src):
 coords,fill,shine=raster()
 ok=(src[:,:,0]>src[:,:,2]*1.41)|( (src[:,:,0]>src[:,:,2]*1.04)&(src[:,:,2]<55))
 ok=ok & np.roll(ok,1,0) & np.roll(ok,-1,0) & np.roll(ok,1,1) & np.roll(ok,-1,1)
 hemend=np.max(np.where((src[650:707,:,0]>172)&(src[650:707,:,1]>105),np.arange(650,707)[:,None],0),axis=0)
 hemend=np.maximum(669,hemend)
 hemend=sum(np.roll(hemend,i) for i in range(-2,3))/5
 # Dilation is confined to the paint under the projected contours
 src=extend(src,ok,18)
 def at(x,y):
  i=np.clip(np.floor(x).astype(int),0,1534)
  j=np.clip(np.floor(y).astype(int),0,1022)
  u=(x-i)[:,None];v=(y-j)[:,None]
  return (src[j,i]*(1-u)+src[j,i+1]*u)*(1-v)+(src[j+1,i]*(1-u)+src[j+1,i+1]*u)*v
 x,y,bx,by,b,sx,sy,sw,k,du,dv,special,ao=coords[fill].T.copy()
 hem=special<-.5
 # Register bright edge to the contours of the scallops
 for px,py in [(x,y),(bx,by)]:
  t=np.clip((dv-.28)/.72,0,1)
  actual=hemend[px.astype(int)]-7
  py[hem]=np.minimum(actual[hem],py[hem]+t[hem]*(actual[hem]-py[hem]))
 A=at(x,y);B=at(bx,by);C=at(sx,sy)
 a=A+(B-A)*b[:,None]
 a+=(C-a)*sw[:,None]
 a*=k[:,None]
 ygrid,xgrid=np.nonzero(fill)
 def blend(ok,rgb,w):
  a[ok]=a[ok]+(rgb-a[ok])*np.clip(w,0,1)[:,None]
 # Repaint the turned edge, with a narrow luminous accent on the upper lip.
 t=dv[hem]
 ridge=np.exp(-((t-.97)/.052)**2)
 rim=np.stack([232+24*ridge,148+77*ridge,52+89*ridge],axis=1)
 rim*=1-.35*np.clip((t[:,None]-1.03)/.17,0,1)
 blend(hem,rim,np.clip((t-.75)*4.6,0,1))
 drops=(ygrid>=874)&(ygrid<=988)&(xgrid<390)
 u=((xgrid[drops]-6)%55+.5)/43
 v=(ygrid[drops]-874+.5)/67
 d0=np.cos(2*np.pi*(u-.125))
 spec=np.exp(-((u-.16)/.107)**2-((v-.71)/.145)**2)
 col=np.array([241,164,64])*(.82+.165*d0[:,None]+.05*v[:,None])+np.array([65,112,131])*spec[:,None]
 col+=np.exp(-((u-.64)/.12)**2-((v-.69)/.21)**2)[:,None]*np.array([67,70,41])
 col[v>1]=[211,128,44]
 a[drops]=col
 # Hand-painted shading on each finger. Knuckle light, cooler joint band, reflected light on tips.
 finger=(xgrid>=684)&(ygrid>=904)
 u=((np.where(xgrid[finger]<851,xgrid[finger]-686,xgrid[finger]-858)+.5)%34.5)/22
 v=(ygrid[finger]-904+.5)/92
 stripe=np.cos(2*np.pi*(u-.125))
 lightness=.87+.09*stripe+.018*np.sin(2*np.pi*(u+.21))+.037*np.sin(v*np.pi)
 lightness-=.138*np.exp(-(v/.165)**2)
 lightness+=.051*np.sin(4*np.pi*(u+.03))
 lightness-=.12*np.exp(-((v-.43)/.075)**2)
 gloss=np.exp(-((u-.115)/.085)**2)*(np.exp(-((v-.73)/.18)**2)+.85*np.exp(-((v-.26)/.12)**2))
 col=np.array([235,160,68])*lightness[:,None]+np.array([51,51,40])*gloss[:,None]
 back=np.exp(-((u-.632)/.117)**2)
 col+=back[:,None]*(np.exp(-((v-.2)/.14)**2)+.65*np.exp(-((v-.79)/.19)**2))[:,None]*np.array([52,58,48])
 col[v>1]=[216,142,60]
 a[finger]=col
 # Blend the painted palm into all four first knuckles, and roll light off the thumb.
 palm=(xgrid>=685)&(ygrid>855)&(ygrid<=891)
 amp=np.clip((ygrid[palm]-869)/22,0,1)**1.5
 a[palm]*=(1-amp*.1)[:,None]
 a[palm]+=(np.array([184,125,55])-a[palm])*(amp*.45)[:,None]
 a*=ao[:,None]
 light=shine[fill]
 r=(du**2+dv**2)**.5
 # hot centre and amber penumbra
 a[light]=np.stack([np.interp(r[light],[0,.35,.75,1],[255,255,255,198]),np.interp(r[light],[0,.35,.75,1],[255,246,154,68]),np.interp(r[light],[0,.35,.75,1],[234,154,31,12])],axis=1)
 img=np.full(src[:,:1024].shape,[80,45,30],np.float32)
 img[fill]=a
 img=extend(np.clip(img,0,255),fill,7)
 # Local contrast brings out fine brushwork through texture filtering
 soft=img
 for _ in range(2):
  soft=(soft*4+sum(np.roll(soft,d,k) for d in (-1,1) for k in [0,1]))*.125
 img+=.51*(img-soft)
 return np.clip(img,0,255)
def save(tex,fn):
 im=bpy.data.images.new('Candlelight',width=1024,height=1024,alpha=False)
 im.colorspace_settings.name='Non-Color'
 p=np.ones((1024,1024,4),np.float32)
 p[:,:,:3]=tex[::-1]/255
 im.pixels.foreach_set(p.ravel());im.update()
 im.file_format='JPEG'
 im.filepath_raw=os.path.abspath(fn)
 im.save(quality=97)
 bpy.data.images.remove(im)
 return bpy.data.images.load(os.path.abspath(fn))
def build(rig,img):
 mats=[]
 for name,mat in [('body','wax'),('glow','eyes_shine')]:
  bpy.data.objects.remove(bpy.data.objects[name],do_unlink=True)
  m=bpy.data.materials[mat]
  m.use_nodes=True
  nodes=m.node_tree.nodes
  nodes.clear()
  bs=nodes.new('ShaderNodeBsdfPrincipled')
  tx=nodes.new('ShaderNodeTexImage')
  tx.image=img
  out=nodes.new('ShaderNodeOutputMaterial')
  m.node_tree.links.new(bs.inputs['Base Color'],tx.outputs[0])
  m.node_tree.links.new(bs.outputs[0],out.inputs[0])
  nodes.active=tx
  mats.append(m)
 bm=bmesh.new()
 uv=bm.loops.layers.uv.new()
 vs=[bm.verts.new([c*.001 for c in p]) for p in S.V]
 for ids,U,_,m in S.F:
  f=bm.faces.new([vs[i] for i in ids])
  f.material_index=m;f.smooth=True
  for loop,(x,y) in zip(f.loops,U):loop[uv].uv=(x/1024,1-y/1024)
 bm.verts.index_update();bm.faces.index_update()
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 assert all(e.is_contiguous for e in bm.edges)
 print('Signed volume',bm.calc_volume(signed=True))
 tree=BVHTree.FromBMesh(bm)
 def overlap(bm,tree):
  bm.faces.ensure_lookup_table()
  clashes=[(i,j) for i,j in tree.overlap(tree) if i<j and not set(bm.faces[i].verts).intersection(bm.faces[j].verts)]
  print('Self intersections',len(clashes),clashes[:12])
  for i,j in clashes[:5]:print([[v.index for v in bm.faces[k].verts] for k in [i,j]],bm.faces[i].calc_center_median())
 overlap(bm,tree)
 for m,name in enumerate(('body','glow')):
  mesh=bpy.data.meshes.new(name+'.geo')
  ob=bpy.data.objects.new(name,mesh)
  bpy.context.scene.collection.objects.link(ob)
  mesh.materials.append(mats[m])
  fs=[f for f in bm.faces if f.material_index==m]
  ids=sorted(set(v.index for f in fs for v in f.verts));local={v:i for i,v in enumerate(ids)}
  mesh.from_pydata([[x*.001 for x in S.V[i]] for i in ids],[],[[local[v.index] for v in f.verts] for f in fs])
  uvl=mesh.uv_layers.new(name='Pigment')
  uvl.data.foreach_set('uv',np.array([l[uv].uv[:] for f in fs for l in f.loops],np.float32).ravel())
  mesh.polygons.foreach_set('use_smooth',np.ones(len(fs),bool))
  mesh.update()
  for bone in rig.data.bones:ob.vertex_groups.new(name=bone.name)
  for i,idx in enumerate(ids):
   for key,val in S.W[idx].items():
    if val>0:ob.vertex_groups[key].add([i],val,'REPLACE')
  ob.parent=rig
  mod=ob.modifiers.new('walker1','ARMATURE')
  mod.object=rig
 bm.free()
 bpy.context.view_layer.update()

def shadows():
 # Soft contact shadows for the model itself, sampled in rest position
 from mathutils import Vector
 bm=bmesh.new()
 vs=[bm.verts.new(p) for p in S.V]
 for ids,uv,pa,m in S.F:bm.faces.new([vs[i] for i in ids])
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
 bm.normal_update()
 tree=BVHTree.FromBMesh(bm)
 dirs=[Vector((math.cos(i*2.4)*math.sqrt(1-z*z),math.sin(i*2.4)*math.sqrt(1-z*z),z)) for i in range(168) for z in [(i+.5)/84-1]]
 ao=[]
 for vertex in vs:
  n=vertex.normal;org=vertex.co+n*.5
  nsum=0;shadow=0
  for v in dirs:
   dot=n.dot(v)
   if dot<=0:continue
   nsum+=dot
   hit=tree.ray_cast(org,v,176.)
   if hit[-1]!=None:
    shadow+=dot*(1-hit[-1]/176.)**1.6
  f=shadow/(nsum+.01)
  ao.append(1-min(.22,f*.39)+.044*max(0,n.z)+.008*n.x)
 bm.free()
 return np.array(ao)
