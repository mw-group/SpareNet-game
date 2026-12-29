import bpy,bmesh,form,math,numpy as np,os
from collections import defaultdict
from mathutils import Vector,Matrix
def bounds(parts):
 charts=defaultdict(list)
 for item in parts.values():
  for p,uv,c in item['fs']:charts[c].extend(uv)
 return {k:(np.min(t,0),np.maximum(np.ptp(t,axis=0),.001)) for k,t in charts.items()}
def pack(parts):
 boxes=bounds(parts)
 # split available space recursively, preserving surface density
 def attempt(m):
  result={}
  avail=[(0,0,4096,4096)]
  sizes={key:np.ceil(b[1]*form.DENS[key]*m+19).astype(int) for key,b in boxes.items()}
  for key in sorted(sizes,key=lambda k:-np.prod(sizes[k])**.62*max(sizes[k])**.38):
   w,h=sizes[key]
   fits=[(min(a-i,b-j),max(a-i,b-j),y,x,i,j,sw) for x,y,a,b in avail for i,j,sw in [(w,h,0),(h,w,1)] if a>=i and b>=j]
   if not fits:return
   _,_,y,x,i,j,sw=min(fits)
   result[key]=(np.array([x,y])+9.5,np.array([i,j])-19,sw)
   keep=[]
   for X,Y,W,H in avail:
    if X>=x+i or Y>=y+j or X+W<=x or Y+H<=y:keep.append((X,Y,W,H));continue
    if x>X:keep.append((X,Y,x-X,H))
    if x+i<X+W:keep.append((x+i,Y,X+W-x-i,H))
    if y>Y:keep.append((X,Y,W,y-Y))
    if y+j<Y+H:keep.append((X,y+j,W,Y+H-y-j))
   avail=[r for r in set(keep) if not any(s!=r and s[0]<=r[0] and s[1]<=r[1] and s[0]+s[2]>=r[0]+r[2] and s[1]+s[3]>=r[1]+r[3] for s in keep)]
  return result
 m=math.sqrt(4096**2/sum(np.prod(b[1])*form.DENS[k]**2 for k,b in boxes.items()))
 while not (r:=attempt(m)):m*=.981
 print('atlas scale',m,'fill',sum(np.prod(t[1]) for t in r.values())/4096**2,'charts',len(boxes))
 return r
def meshset(level,layout=None):
 parts=form.build(level)
 if layout is None:layout=pack(parts)
 bb=bounds(parts)
 objects={}
 for name,item in parts.items():
  vi={};faces=[];uvs=[]
  for p,uv,c in item['fs']:
   ix=[vi.setdefault(tuple(round(float(o),5) for o in v),len(vi)) for v in p]
   faces.append(ix)
   origin,sz,flip=layout[c]
   xy=(np.array(uv)-bb[c][0])/bb[c][1]
   uvs.extend((origin+(xy[:,::-1] if flip else xy)*sz)/4096)
  me=bpy.data.meshes.new(name)
  me.from_pydata(list(vi),[],faces);me.update()
  uv=me.uv_layers.new()
  uv.data.foreach_set('uv',np.asarray(uvs,'f').ravel())
  bm=bmesh.new();bm.from_mesh(me)
  bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
  if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
  bm.normal_update()
  for f in bm.faces:f.smooth=True
  for e in bm.edges:
   assert e.is_manifold,name
   e.smooth=e.calc_face_angle(3)<math.radians(37 if name in ("receiver","jacket","iris","saddle","chassis","magazine","fore","handle","carrier","race") else 46)
  bmesh.ops.triangulate(bm,faces=list(bm.faces),quad_method='BEAUTY',ngon_method='BEAUTY')
  bm.normal_update()
  for f in bm.faces:
   if f.calc_area()<.00001:print('tiny',name,f.calc_area())
  bm.to_mesh(me);bm.free();me.update()
  ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob)
  ob['bone']=item['joint'];objects[name]=ob
 return objects,layout
def collect(objects,tag):
 data={}
 for name,ob in objects.items():
  m=ob.data
  def grab(seq,k,n,d='f'):
   a=np.empty(len(seq)*n,dtype=d);seq.foreach_get(k,a);return a.reshape(-1,n)
  v=grab(m.vertices,'co',3);i=grab(m.loops,'vertex_index',1,'i')[:,0]
  m.calc_tangents()
  uv=grab(m.uv_layers.active.data,'uv',2)
  no=grab(m.corner_normals,'vector',3)
  tangent=grab(m.loops,'tangent',3);sign=grab(m.loops,'bitangent_sign',1)
  data[name]=np.hstack([v[i],no,uv,tangent,sign])
 np.savez('tmp/'+tag+'.npz',**data)
def clear():
 bpy.ops.wm.read_factory_settings(use_empty=True)
def scene():
 s=bpy.context.scene;s.render.engine='BLENDER_WORKBENCH'
 sh=s.display.shading
 sh.light='STUDIO';sh.color_type='OBJECT';sh.show_cavity=True;sh.cavity_type='BOTH'
 sh.curvature_ridge_factor=1.9;sh.curvature_valley_factor=1.45
 s.world=bpy.data.worlds.new('ground');s.world.color=(.38,.39,.405)
 s.view_settings.view_transform='Standard'
 s.render.image_settings.file_format='PNG';s.render.resolution_percentage=100
 cam=bpy.data.cameras.new('view');s.camera=bpy.data.objects.new('view',cam);s.collection.objects.link(s.camera)
 cam.clip_start=.1;cam.clip_end=10000
 return s
def camera(s,pos,target,w,h,scale=0):
 c=s.camera;c.location=pos;c.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
 c.data.type='ORTHO' if scale else 'PERSP'
 if scale:c.data.ortho_scale=scale
 else:c.data.angle=2*math.atan(w/h*math.tan(math.radians(32.5)))
 s.render.resolution_x=w;s.render.resolution_y=h
def render(s,n):
 s.render.filepath=os.path.abspath('tmp/'+n+'.png');bpy.ops.render.render(write_still=True)
def proof(obs):
 s=scene()
 for n,o in obs.items():o.color=(.148,.16,.19,1) if n not in ('stock','pad','grip','fore') else (.11,.105,.102,1)
 for i,pos in enumerate([(-1100,133,10),(1050,790,380),(-480,-900,330),(0,1500,36),(0,-1250,-6)]):
  camera(s,pos,(0,133,-4),1440 if i<3 else 410,540,1020 if i<3 else 350);render(s,'clay'+str(i))
 camera(s,(-158,-241,237),(0,480,105),1280,720)
 render(s,'clay5')
def forge(proofs=True):
 layout=pack(form.build(1))
 for i,t in [(2,'master'),(0,'world'),(1,'view')]:
  clear();obs,_=meshset(i,layout);collect(obs,t)
 if proofs:proof(obs)
