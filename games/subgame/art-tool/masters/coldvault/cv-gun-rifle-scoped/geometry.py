import os,sys,bpy,mathutils,bmesh,numpy as np,shape,collections,pickle
def arrays(f,level):
 m=bpy.data.meshes.new(f.name);m.from_pydata(f.v,[],f.f)
 m.update()
 sharp=[]
 for e in m.edges:
  if tuple(sorted(e.vertices)) in f.smooth:e.use_edge_sharp=True
 m.polygons.foreach_set('use_smooth',np.ones(len(f.f),bool))
 uv=m.uv_layers.new()
 pts=np.array(f.v,dtype='f')
 v=np.empty(len(m.loops),'i');m.loops.foreach_get('vertex_index',v)
 m.calc_loop_triangles()
 tri=np.empty(len(m.loop_triangles)*3,'i')
 m.loop_triangles.foreach_get('loops',tri);tri=tri.reshape(-1,3)
 def dot(a,b):return (a*b).sum(-1)
 a,b,c=pts[v[tri]].transpose(1,0,2)
 norm=np.cross(b-a,c-a)
 sign=-1 if dot(a,norm).sum()<0 else 1
 # Loop normals are Blender split normals, independently interpolated on each side of machined edges.
 n=np.empty(len(v)*3,'f')
 m.corner_normals.foreach_get('vector',n)
 n=n.reshape(-1,3)*sign
 if level==1:
  # Use the UV parameterization in physical units for tangent generation.
  uv.data.foreach_set('uv',np.array([u for face in f.uv for u in face],dtype='f').flatten())
  m.calc_tangents()
  tan=np.empty(len(v)*3,'f');bt=np.empty(len(v),'f')
  m.loops.foreach_get('tangent',tan);m.loops.foreach_get('bitangent_sign',bt)
  tangent=np.c_[tan.reshape(-1,3),bt*sign]
 else:tangent=np.zeros((len(v),4))
 tv=tri[:,::sign]
 valid=np.linalg.norm(norm,axis=1)>1.e-5
 if not valid.all():print('degenerate',f.name,(~valid).sum())
 tv=tv[valid]
 out=np.c_[pts[v],n,tangent].astype('f')
 bpy.data.meshes.remove(m)
 return tv,out
def pack(forms):
 group={}
 for f in forms:
  for (ch,k),face in zip(f.chart,f.uv):
   group.setdefault(ch, ([],k))[0].extend(face)
 boxes={ch:(np.min(uv,0),np.ptp(uv,axis=0),k) for ch,(uv,k) in group.items()}
 print('area',sum(np.prod(s)*k*k for _,s,k in boxes.values()),len(boxes))
 def fit(density):
  skyline=np.zeros(4096,dtype=int)
  placed={}
  wh=[(ch,*np.ceil(s*k*density+18).astype(int)) for ch,(x,s,k) in boxes.items()]
  for ch,w,h in sorted(wh,key=lambda p:max(p[1:])+.45*min(p[1:]),reverse=True):
   best=(1.e9,)
   dx=np.where(np.diff(np.r_[-1,skyline,-1])!=0)[0]
   for rotate in (0,1):
    ew,eh=(h,w) if rotate else (w,h)
    for pos in np.r_[dx,dx-ew]:
     if pos<0 or pos+ew>4096:continue
     strip=skyline[pos:pos+ew];bot=int(strip.max())
     if bot+eh>4096:continue
     score=bot+.12*eh+.45*(bot-strip.mean())
     if score<best[0]:best=score,pos,bot,ew,eh,rotate
   if best[0]==1.e9:return None
   _,x,y,w,h,rot=best
   skyline[x:x+w]=y+h
   placed[ch]=(np.array([x+9,y+9]),rot)
  return placed
 density=6.45
 while True:
  placement=fit(density)
  if placement:break
  density-=.14
 print('density',density, 'main',density*1.17*1.18)
 return {ch:(x,s,k*density,*placement[ch]) for ch,(x,s,k) in boxes.items()}
def layout(f,layout,level):
 grouped={}
 for (key,k),face in zip(f.chart,f.uv):grouped.setdefault(key,[]).extend(face)
 cnv={}
 for key,pts in grouped.items():
  origin,size,rate,xy,rot=layout[key]
  base=np.min(pts,0);span=np.maximum(.01,np.ptp(pts,axis=0))
  scale=size/span*rate
  cnv[key]=(base,scale,rot,xy,size*rate)
 uv=[];tags=[]
 for (key,k),face in zip(f.chart,f.uv):
  base,s,rot,offset,sz=cnv[key];p=(np.array(face)-base)*s
  if rot:p=np.stack((p[:,1],sz[0]-p[:,0]),axis=1)
  uv.extend(p+offset);tags.extend([rot]*len(p))
 return np.array(uv)/4096,np.array(tags,bool)
def build():
 manifest=[];data={}
 for level in [2,1,0]:
  forms=shape.build(level)
  if level==1:uvs=pack(forms)
  if level==2:manifest=[(f.name,f.kind) for f in forms]
  raw=[];parts=[]
  for f in forms:
   faces,A=arrays(f,level);id=manifest.index((f.name,f.kind))
   if level==2:raw.append(np.c_[A[faces,:6].reshape(-1,18),np.full(len(faces),id)])
   else:
    uv,rot=layout(f,uvs,level)
    if level==1:
     A[rot,6:9]=np.cross(A[rot,3:6],A[rot,6:9])*A[rot,9:10]
    combined=np.c_[A,uv].astype('f')
    if level:raw.append(np.c_[combined[faces].reshape(-1,36),np.full(len(faces),id)])
    parts.append((f.stock,f.bone,combined,faces))
  if raw:np.concatenate(raw).astype('f').tofile(f'tmp/l{level}')
  data[level]=parts
  print(level,'count',sum(len(faces) for _,_,_,faces in parts) if level!=2 else sum(map(len,raw)))
 pickle.dump(data,open('tmp/meshes','wb'))
 open('tmp/forms','w').write('\n'.join(a+' '+b for a,b in manifest))
