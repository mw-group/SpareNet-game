"""Run node blender.mjs make.py -- [quick | final | review]
Local, reproducible assets. Blender 5.1, Cycles bake, GLB writer and emission contact sheet."""
import os,sys,math,bpy,time,struct,json
root=os.path.dirname(os.path.abspath(__file__))
os.chdir(root);sys.path.insert(0,root)
import numpy as np
from mathutils import Vector
from studio import matid,generate,build,mats,audit,plan
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
quick='quick' in args
t0=time.time()
def log(*msg):print('%.1fs'%(time.time()-t0),*msg,flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES'
sc.render.threads_mode='AUTO'
sc.world=bpy.data.worlds.new('Canyon')
sc.world.use_nodes=True
bg=sc.world.node_tree.nodes.get("Background")
bg.inputs[0].default_value=(.21,.49,1,1)
bg.inputs[1].default_value=.56
sc.view_settings.view_transform='Standard'
sc.view_settings.look='None'
sc.render.resolution_percentage=100
sc.cycles.device='CPU'
sc.cycles.max_bounces=2
sc.cycles.diffuse_bounces=1
sc.cycles.use_denoising=False
sc.cycles.samples=14 if quick else 96
sc.cycles.use_adaptive_sampling=False
os.makedirs('out',exist_ok=True)
os.makedirs('tmp',exist_ok=True)
def path(f):return os.path.join(root,f)
def bc(x,y,z):return (x,-z,y)
def light(p,energy,col,size=0.35,kind='POINT'):
 l=bpy.data.lights.new('Practicals',kind);o=bpy.data.objects.new('work',l)
 sc.collection.objects.link(o);o.location=bc(*p);l.energy=energy;l.color=col
 if kind=='POINT':l.shadow_soft_size=size
 return o
amb=(1,.31,.069);cool=(.32,1,.78)
lamps=[
 (-25,2.41,11.45,110,cool),(-25,1.04,14.2,94,amb),(-24.5,.37,17.14,158,cool),
 (-21.7,.21,19.36,72,amb),(-17.91,2.36,17.06,188,cool),(-15.24,2.2,15.43,57,amb),
 (-5.55,2.54,19.53,184,cool),(-11.65,3.86,18.96,310,amb),(-3.57,4.75,15.3,490,cool),
 (-9.5,3.25,11.23,358,amb),(1.86,4.5,17.5,486,amb),(4,2.13,11.82,95,cool),
 (5.3,5.4,11.81,380,cool),(-12.16,3,14.69,210,cool),(-7.63,4.9,21.13,400,amb),
 (7.54,2.99,17.65,112,amb),(11.92,2.34,14.74,114,amb),(20.5,2.72,21.45,115,cool),
 (24.37,2.35,9.51,136,amb),(25,2.3,-9.54,96,cool),(24.81,2.7,3.12,76,amb)]
light((12.1,3.84,20.03),305,(.61,1,.81),.68)
for x,h,z,e,c in lamps:light((x,h,z),e,c,.44)
for x in (-11,-6,-1,4):
 light((x,6.2,21.44),275,(1,.56,.3),.94)
sun=light((8,9,8),6.0,(1,.48,.17),kind='SUN')
sun.rotation_euler=Vector((.61,-1,-.84)).to_track_quat('-Z','Y').to_euler();sun.data.angle=.09
def graph_material(name):
 m=bpy.data.materials.new(name)
 m.use_nodes=True;m.node_tree.nodes.clear()
 return m,m.node_tree.nodes.new,m.node_tree.links.new
def target(make,link,node):
 o=make('ShaderNodeOutputMaterial');o.is_active_output=True;link(node.outputs[0],o.inputs['Surface'])
white,mk,conn=graph_material('Bounce')
dif=mk('ShaderNodeBsdfDiffuse')
dif.inputs[0].default_value=(.24,.22,.21,1)
target(mk,conn,dif)
def mesh(name,verts,tris,mat):
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],tris);me.update()
 o=bpy.data.objects.new(name,me);sc.collection.objects.link(o)
 me.materials.append(mat)
 return o
def proxies():
 # surrounding part ownership per plan. Temporary shadow casters and sightline stops only.
 objects=[]
 for s in plan['solids']:
  if s['object'] not in ['room-gate','room-switch','room-yard','room-sluice','room-lab','room-bridge']:continue
  a,h,c=s['min'];b,y,d=s['max']
  if d<7 and b<18 or c<-11.3 or b< -28:continue
  vs=[bc(x,l,z) for l in (h,y) for z in (d,c) for x in (a,b)]
  fs=[(0,2,3,1),(4,5,7,6),(0,1,5,4),(2,6,7,3),(0,4,6,2),(1,3,7,5)]
  objects.append(mesh('Outside',vs,fs,white))
 return objects
stuff=proxies()
data={}
for name,g in generate().items():
 v,t=build(g);audit(v,t)
 v=np.array(v,np.float32);i=np.array([r[0][::-1] for r in t],np.int32)
 uv=np.array([r[1][::-1] for r in t],np.float32)
 codes=np.array([r[2] for r in t])
 tags=np.array([r[3] for r in t])
 ob=mesh('room-'+name,[bc(x,h,z) for x,z,h in v],i.tolist(),white)
 me=ob.data
 uvs=me.uv_layers.new(name='UVMap')
 uvs.data.foreach_set('uv',uv.ravel())
 attr=me.color_attributes.new(name='Irradiance',type='FLOAT_COLOR',domain='CORNER')
 me.color_attributes.active_color=attr
 # Smooth only swept straight sections, leaving collar shoulders and panel creases sharp
 me.polygons.foreach_set('use_smooth',np.isin(tags,['tube','cable','wheel','bend']))
 import bmesh
 me.update()
 data[name]=(v,i,uv,codes,tags,ob)
log('Ready',len(data))
def bake():
 sc.render.bake.target='VERTEX_COLORS'
 bpy.ops.object.select_all(action='DESELECT')
 # Reuse other rooms after a local, enclosed edit to the dock
 selected={name:d for name,d in data.items() if 'dock' not in args or name=='dock'}
 for *_,o in selected.values():o.select_set(True)
 bpy.context.view_layer.objects.active=o
 for mode in ('DIFFUSE','AO'):
  opts={'pass_filter':{'DIRECT','INDIRECT'}} if mode=='DIFFUSE' else {}
  log('Baking',mode)
  if mode=='AO':
   sc.cycles.samples=12 if quick else 48
   occ=mk('ShaderNodeAmbientOcclusion');occ.inputs['Distance'].default_value=.91;occ.samples=4
   emit=mk('ShaderNodeEmission');conn(occ.outputs[0],emit.inputs[0]);target(mk,conn,emit)
  bpy.ops.object.bake(type=mode if mode!='AO' else 'EMIT',target='VERTEX_COLORS',**opts)
  for name,(v,i,uv,codes,tags,ob) in selected.items():
   col=np.zeros((len(i)*3,4),'f')
   ob.data.color_attributes['Irradiance'].data.foreach_get('color',col.ravel())
   log(mode,name,np.round(np.percentile(col[:,:3],[0,5,25,50,75,95,100]),3))
   np.save('tmp/'+name+mode+'.npy',col[:,:3])
if 'review' not in args:bake()
for ob in stuff:bpy.data.objects.remove(ob,do_unlink=True)
def prepare():
 tex=[]
 for j,n in enumerate(mats):
  f=path('tmp/hd/'+n+'.jpg')
  im=bpy.data.images.load(f);im.colorspace_settings.name='sRGB'
  m,make,link=graph_material(n)
  s=make('ShaderNodeTexImage');s.image=im;s.interpolation='Linear'
  vc=make('ShaderNodeVertexColor');vc.layer_name='Irradiance'
  mul=make('ShaderNodeMixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1.
  link(s.outputs[0],mul.inputs[1]);link(vc.outputs[0],mul.inputs[2])
  emission=make('ShaderNodeEmission');link(mul.outputs[0],emission.inputs[0])
  target(make,link,emission)
  tex.append(m)
 return tex
tex=prepare()
def grade():
 for name,(v,i,uv,codes,tags,ob) in data.items():
  me=ob.data
  irr=np.load('tmp/'+name+'DIFFUSE.npy')
  ao=np.load('tmp/'+name+'AO.npy')
  xyz=v[i].reshape(-1,3)
  cc=codes.repeat(3)
  inside=name in ('tunnel','turbine')
  # Flat-face filtering along a shared edge preserves normal breaks.
  normal=np.cross(v[i[:,1]]-v[i[:,0]],v[i[:,2]]-v[i[:,0]])
  normal/=np.linalg.norm(normal,axis=1)[:,None]
  _,grp=np.unique(np.column_stack([i.ravel(),np.round(normal.repeat(3,0),2)]),axis=0,return_inverse=True)
  grp=grp.ravel()
  def denoise(arr):
   sm=np.zeros((grp.max()+1,3));np.add.at(sm,grp,arr)
   return (sm/np.bincount(grp)[:,None])[grp]
  irr=denoise(irr);ao=denoise(ao)
  if inside:
   val=.22+np.minimum(.78,(irr*.65)**1.67)
  else:
   val=.22+np.minimum(.78,(irr*.86)**1.63)
  val+=np.array([0,.022,.055])*np.sqrt(ao)
  # Dedicated light pools from windows and open bay. Suppress excess bleed at coves.
  x,z,y=xyz.T
  if name=='turbine':
   for n in [-11.3,-7.5,-3.7,.1,3.9]:
    mask=np.maximum(0,1-abs(x-n+.44*(z-22)-.52*y)*.87)
    mask*=np.clip((z-12)*.32,0,1)*np.clip(1-y/6.5,0,1)
    val+=mask[:,None]*np.array([.79,.32,.068])
   # Raking light between the upper chords
   shaft=x-.8*y+.4*(z-18)
   band=np.maximum(0,1-abs((shaft+1.72)%3.8-1.9)*1.06)*np.clip((y-2)*.6,0,1)
   val+=band[:,None]*np.array([.78,.36,.09])
  if name=='tunnel':
   val+=np.clip((12.7-z)/2,0,1)[:,None]*np.array([.48,.21,.04])
  val=.22+(val-.22)*(.08+.92*ao**1.82)
  # directional wear lighting on steel ridges and the narrow sandstone ledges
  nn=np.empty_like(xyz)
  me.corner_normals.foreach_get('vector',nn.ravel())
  nn[:,1]*=-1
  roll=np.isin(tags,['tube','bend','cable','tubejoin','cablejoin','cablefoot','tubefoot']).repeat(3)
  val[roll]=.22+(val[roll]-.22)*np.clip(1+nn[roll,2:3]*1.35,.21,1.5)+.42*np.maximum(0,nn[roll,2:3])**2
  # Rounded pipe crown, dust and scars are also legible on colour-only hardware.
  details=np.isin(tags,['ring','fastener','blade','impeller','bearing','lock','stud','wheel','boss','spoke']).repeat(3)
  val[details]+=.26*np.maximum(0,nn[details,2:3])+.07
  val[(tags=='impeller').repeat(3)]+=.1
  val[cc==28]*=.79
  # Clean light on the turned collar shoulders and narrow bevel edges.
  mask=np.isin(tags,['grille','pressed','shutter','jamb','canopy','pier','panes','cablejoin','tubejoin']).repeat(3)
  val[mask]+=.25*np.maximum(0,nn[mask,2:3])+.088*np.maximum(0,nn[mask,0:1])
  val[(tags=='grille').repeat(3)]+=.07
  val[(tags=='lattice').repeat(3)]=.22
  val[(tags=='fastener').repeat(3)]+=.09
  val[(tags=='blade').repeat(3) & (cc==24)]+=.08
  # Locally increase the range of indirect fill for the ceiling coves.
  if inside:
   val+=np.clip((y-1.)*.078,0,.13)[:,None]*np.array([.5,.58,.57])
  else:
   val+=np.maximum(0,nn[:,2:3])*.074
  ledge=cc==4
  val[ledge]=.22+(val[ledge]-.22)*np.clip(.96+nn[ledge,2:3]*2.2,.16,1.65)
  lightband=(cc==13) | (cc==32)
  wt=.72+.22*np.cos(x*.91+z*1.34+y*.1)+.16*np.sin(x*1.28-z*1.64)
  wt=np.clip(wt,.32,1)
  val[lightband]=np.stack((.48+.77*wt,.20+.71*wt,.07+.43*wt),-1)[lightband]
  val[cc==32]=np.stack((.25+.46*wt,.37+.63*wt,.41+.48*wt),-1)[cc==32]
  # Mineral streaks and accumulated dust break up the large 4 m material repeats.
  oc=np.clip(.86+.12*np.sin(x*1.37+z*.54+y*.4)+.09*np.cos(z*2.53-x*.7-y*.2),.67,1)
  weather=np.isin(cc,[0,1,2,3,4,5,6])
  val[weather]=.22+(val[weather]-.22)*oc[weather,None]
  # Baked ambient component, retaining contrast underneath beltings.
  val+=.045*ao*ao
  val=.22+(val-.22)*1.14
  # Grade for mobile. The diffuse bake determines occlusion and key direction.
  # Boost colour separation at fittings that will carry practical fixtures.
  soft=ao**.62
  if inside:
   val=.22+np.maximum(0,val-.244)*1.12
   if name=='tunnel':
    # Sun spill from the top of the return, amber caged lights in the landing
    foot=np.where(z<15,-(z-10)*.5,np.minimum(0,np.maximum(-2.5,(x+16)*.5)))
    height=y-foot
    lip=np.clip((x+19)*.37,0,1)*np.clip((17.9-z)*1.9,0,1)
    val+=lip[:,None]*np.array([.53,.224,.07])*soft
    local=[(-21.6,-.05,19.69,1.27,(.85,.34,.045)),(-24.5,.28,17.15,1.43,(.19,.64,.48)),(-17.9,2.15,17.06,1.63,(.24,.69,.48)),(-23.24,.7,14.1,1.35,(.86,.3,.055))]
    # soft fill under the green work tubes
    val+=np.exp(-((x+17.9)**2+(z-17.15)**2)*.43)[:,None]*np.array([.15,.38,.22])*soft
   else:
    height=y
    local=[(-5.55,2.73,19.57,1.59,(.19,.66,.49)),(-4.6,1.84,20.75,1.08,(.56,.24,.05)),(-7.8,1.35,17.93,1.58,(.47,.225,.07)),(1.88,2.88,17.96,1.84,(.62,.235,.05)),(-10.84,4.07,19.48,1.71,(.61,.27,.075))]
   for px,py,pz,w,col in local:
    rad=((x-px)**2+(z-pz)**2+(y-py)**2*.62)/(w*w)
    val+=np.exp(-rad)[:,None]*np.float32(col)*soft
   # indirect light cut at the junction of painted wall and skirting
   zone=(np.abs(nn[:,2])<.56)&(height<1.18)&(cc!=13)
   val[zone]=.22+(val[zone]-.22)*np.clip(height[zone,None]*1.29,.05,1)
  else:
   # Clerestory glow and reflected blue sky on the shade side of the flume.
   sun=np.clip((irr[:,0]-irr[:,2]*.6)*1.25,0,1)
   shade=(1-sun)[:,None]*soft
   val+=shade*np.float32([.005,.044,.154])
   val+=sun[:,None]*np.float32([.15,.03,-.041])
   val[cc==4]=.22+np.maximum(0,val[cc==4]-.25)*1.28
  # soft wear line on turned metal and the tops of fasteners
  isbolt=(tags=='fastener').repeat(3)
  val[isbolt]=.22+(val[isbolt]-.22)*np.clip(.74+.57*nn[isbolt,2:3],.06,1.33)
  castings=np.isin(tags,['boss','spoke','wheel','ring','grille']).repeat(3)
  val[castings]+=(.48*nn[castings,2:3]+.16*nn[castings,:1])*.98
  # average samples across the smooth sections of a lathed surface
  curve=np.isin(tags,['tube','cable','bend','wheel']).repeat(3)
  k=i.ravel()[curve]
  weights=np.maximum(1,np.bincount(k,minlength=len(v)))
  for c in range(3):
   sums=np.bincount(k,weights=val[curve,c],minlength=len(v))
   val[curve,c]=(sums/weights)[k]
  col=np.ones((len(i)*3,4),'f');col[:,:3]=np.clip(val,.22,1)
  me.color_attributes['Irradiance'].data.foreach_set('color',col.ravel())
  me.materials.clear()
  for m in tex:me.materials.append(m)
  me.polygons.foreach_set('material_index',matid(codes).astype('i'))
  me.update()
grade()
log('Texture and lighting complete')
from layout import placements
loose=placements(plan,lamps,cool)
with open('out/places.json','w') as f:json.dump(loose,f,ensure_ascii=False,indent=2)
exec(open('deliver.py').read())
exec(open('sheet.py').read())
if 'qa' in args or not quick:exec(open('verify.py').read())
