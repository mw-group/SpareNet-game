"""Rebuild with node blender.mjs make.py. Use -- preview for draft images, -- reuse for the previous bake, or -- norender for geometry tests."""
import bpy,sys,os,json,time,math,struct
from pathlib import Path
root=Path(__file__).resolve().parent
os.chdir(root);sys.path.insert(0,str(root))
import geo,solar,master,subprocess,fit
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
Path('tmp').mkdir(exist_ok=True)
preview='preview' in args
if 'inspect' in args:
 import clearance
 clearance.run()
 sys.exit(0)
if 'cache' not in args or not all(Path('tmp/finish/'+i+'_orm.jpg').exists() for i in geo.art):
 python='/opt/homebrew/bin/python3'
 subprocess.run([python if Path(python).exists() else 'python3','relief.py'],check=True)
bpy.ops.wm.read_factory_settings(use_empty=True)
sc=bpy.context.scene
sc.render.engine='CYCLES'
sc.cycles.device='CPU'
sc.cycles.samples=10 if preview else 48
sc.cycles.max_bounces=2
sc.cycles.diffuse_bounces=1
sc.cycles.use_denoising=False
sc.render.bake.use_clear=True
sc.render.bake.margin=0
sc.view_settings.view_transform='Standard'
world=bpy.data.worlds.new('Sky');world.use_nodes=True;sc.world=world
world.node_tree.nodes.get('Background').inputs[0].default_value=(.34,.478,.82,1.)
def vec(p):return (p[0],-p[2],p[1])
def gl(p):return (p[0],p[2],-p[1])
def addlight(kind,point,power,rgb,size):
 light=bpy.data.lights.new('temporary',kind)
 light.energy=power
 light.color=rgb
 obj=bpy.data.objects.new('temporary',light)
 sc.collection.objects.link(obj)
 obj.location=vec(point)
 if kind=='SUN':
  light.angle=size
  obj.rotation_euler=Vector(vec(point)).to_track_quat('Z','Y').to_euler()
 else:light.shadow_soft_size=size
 return obj
sun=solar.sun
addlight('SUN',sun,5.15,(1,.58,.265),.052)
bulbs=[
 (-25,2.37,-9.48),(-25,2.37,9.48),(-24.1,3.27,7.51),(-21.45,3.08,7.97),
 (-13.52,3.16,-7.24),(13.52,3.16,7.21),
 (-29.64,3.19,-1.48),(-22.42,3.46,.17),(-16.3,3.48,1.66),(16.3,3.48,-1.66),
 (-14.27,3.4,-3.04),(14.27,3.4,3.04),
 (8.64,3.36,-8.7),(8.64,3.36,8.7),(-8.11,3.85,-8.6),(-8.11,3.85,8.6),
 (4.6,5.34,-9.38),(4.6,5.34,9.38)]
tubes=[(4.61,5.42,z) for z in (-4.12,0,4.12)]+[(4.6,2.34,z) for z in (-4.88,.0,4.88)]
for p in bulbs:addlight('POINT',p,49,(1,.37,.124),.21)
for p in tubes:addlight('POINT',p,51,(.65,1,.9),.29)
diffuse=bpy.data.materials.new('temporary');diffuse.use_nodes=True
nodes=diffuse.node_tree.nodes
bs=nodes.new('ShaderNodeBsdfDiffuse')
bs.inputs[0].default_value=(.42,.39,.35,1)
diffuse.node_tree.links.new(bs.outputs[0],nodes.get('Material Output').inputs[0])
obs={};info={};colors={}
basecounts={};contact={}
for room,(v,t,uv,meta),basecount in master.build('reuse' in args or 'lo' in args):
 basecounts[room]=basecount
 if 'lo' in args:contact[room]=np.ones(t.size,'f')
 elif 'reuse' in args:contact[room]=np.load('tmp/ao-'+room+'.npy')
 else:
  contact[room]=master.transfer(room,v,t,meta)
  np.save('tmp/ao-'+room+'.npy',contact[room])
 name='room-'+room
 mesh=bpy.data.meshes.new(name)
 mesh.from_pydata(list(map(vec,v)),[],t.tolist());mesh.update()
 ob=bpy.data.objects.new(name,mesh);sc.collection.objects.link(ob)
 obs[room]=ob
 info[room]=(v,t,uv,meta)
 ob.select_set(True)
 bpy.context.view_layer.objects.active=ob
 mesh.materials.append(diffuse)
 # Smooth the sides of circular profiles, preserving hard edges on the plates.
 smooth=np.array([a[2] in (310,202) for a in meta],dtype=bool)
 mesh.polygons.foreach_set('use_smooth',smooth)
 mesh.set_sharp_from_angle(angle=math.radians(52))
 mesh.polygons.foreach_set('use_smooth',smooth)
 light=mesh.color_attributes.new(name='Light',domain='CORNER',type='FLOAT_COLOR')
 mesh.color_attributes.active_color=light
 coords=mesh.uv_layers.new(name='UVMap')
 coords.data.foreach_set('uv',uv.flatten().astype('f'))
 print('ROOM',room,len(t),flush=True)
for p,amb in fit.fixtures:
 if min(math.dist(p,q) for q in bulbs)>.51:addlight('POINT',p,80 if amb else 62,(1.,.435,.171) if amb else (.675,1,.85),.18)
def surroundings():
 # Offstage shadow casters for adjoining rooms only. Unselected during the bake and discarded.
 v=[];t=[]
 for i,(r,l,h) in geo.solids.items():
  if r in obs: continue
  n=len(v)
  for a in (l[0],h[0]):
   for b in (l[1],h[1]):
    for c in (l[2],h[2]):v.append(vec([a,b,c]))
  for ids in [(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)]:
   t.append([n+i for i in ids])
 mesh=bpy.data.meshes.new('Caster');mesh.from_pydata(v,[],t)
 obj=bpy.data.objects.new('Caster',mesh);sc.collection.objects.link(obj);mesh.materials.append(diffuse)
 return obj
def bake():
 caster=surroundings()
 sc.render.bake.target='VERTEX_COLORS'
 print('Cycles vertex lighting',flush=True)
 bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'},target='VERTEX_COLORS')
 for name,o in obs.items():
  arr=np.zeros((len(o.data.loops),4),dtype='f')
  o.data.color_attributes['Light'].data.foreach_get('color',arr.ravel())
  colors[name]=arr[:,:3].copy()
  print(name,np.percentile(arr[:,:3],[0,10,25,50,75,90,99,100],axis=0),flush=True)
 bpy.data.objects.remove(caster,do_unlink=True)
 np.savez('tmp/light.npz',**colors)
if 'reuse' in args:colors=dict(np.load('tmp/light.npz'))
else:bake()
# Combine per-corner irradiance samples across flush surfaces at a common normal. 
palette={'smoke':(.62,.63,.68),'foot':(.48,.47,.43),'high':(.87,.75,.62),'yellow':(1,1,.88),'band':(.63,.63,.63),
 'dark':(.5,.48,.5),'faded':(.67,.66,.65),'warm':(1,.85,.7),'floor':(1,1,1),
 'cool':(.78,.82,1),'blue':(.67,.8,.89),'east':(.85,.79,.7),'ledge':(.62,.55,.57),'cap':(1.,1.,1.)}
def grade(room):
 v,t,uv,meta=info[room];l=colors[room]
 pts=v[t.ravel()]
 q=v[t];ns=np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]);ns/=np.linalg.norm(ns,axis=1)[:,None]
 normal=np.repeat(ns,3,axis=0)
 ids=t.ravel()*6+np.argmax(abs(normal),axis=1)*2+(normal.max(axis=1)>.7)
 counts=np.bincount(ids)
 light=np.array([np.bincount(ids,h)[ids]/counts[ids] for h in l.T]).T
 x,y,z=pts.T
 warm=np.maximum(light[:,0]-light[:,2]*.71,0.)
 # Leave shade blue and preserve warm point-source rolloff.
 light=light*[.89,.78,.74]+[.047,.077,.158]+np.minimum(warm,1.)[:,None]*[.23,.05,-.15]
 light[:,1]*=np.where(warm<.12,.91,1)
 light*=np.where((abs(normal[:,1])<.4)&(y<.65),.67+.48*y,1.)[:,None]
 light=np.maximum(light,[.227,.238,.254])
 mask=np.repeat([palette.get(m[1],(1.,1.,1.)) for m in meta],3,axis=0)
 light=np.minimum(light,1.)*mask
 grit=.972+.038*np.sin(x*1.83+np.cos(z*2.45)+.45*y)+.029*np.cos(4*y+z*2.7+x)
 light*=grit[:,None]
 # The brightest part of the warm practicals stays local to its diffuser.
 for p,warm in fit.fixtures:
  if not warm:continue
  ax,ay,az=p
  glow=np.maximum(1.-((x-ax)**2+(y-ay)**2+(z-az)**2)/1.19,0.)**3
  light+=glow[:,None]*[.33,.04,-.089]
 if room=='gate':
  rock=np.repeat([m[2]==202 for m in meta],3)
  light[rock]*=(np.clip(.97+normal[rock,1]*.52+.14*np.cos(z[rock]*1.7+y[rock]*.32),.56,1.2))[:,None]*[1.,.94,.88]

 # Warm highlights on exposed steel flanges. Sink lower jambs and reveal edges into the ambient. 
 cladding=np.repeat([m[3] in ('P','B','G','M','F') for m in meta],3)
 light*=np.where(cladding,1.16,1)[:,None]
 low=(abs(normal[:,1])>.8)&(y<.02)
 base=np.minimum(abs(abs(z)-9),abs(abs(x)-13))
 if room=='yard':
  base=np.minimum(base,np.maximum(abs(abs(z)-4.9)-.65,abs(x+7.375)-.725))
 if room=='gate':base=np.minimum(base,np.minimum(abs(x+30.),abs(x+22.)))
 light[low]*=np.clip(.49+base[low,None]*.73,.44,1.)
 light*=np.where((abs(normal[:,1])<.45)&(y<.29),.59,1.)[:,None]
 
 light*=np.where(y<.03,np.where(abs(normal[:,1])>.8,1,.76),1)[:,None]
 light*=contact[room][:,None]
 tags=np.repeat(np.array([m[1] for m in meta]),3)
 light[tags=='coolwhite']=[.766,1.,1.]
 light[tags=='warmwhite']=[1.,.922,.77]
 glass=tags=='glaze'
 light[glass]=np.maximum(light[glass],[.54,.62,.59])
 light[tags=='glass']=np.clip(light[tags=='glass']*.81,[.26,.31,.33],[.54,.55,.49])
 light[tags=='vision']=[.46,.47,.44]
 # More separation between lit shoulders and the shade on painted flanges.
 hardware=np.repeat(np.array([m[2]>=300 and m[3] in ('Y','s','V','N') for m in meta]),3)
 light[hardware]*=1.17
 return np.round(np.clip(light,.22,1.)*255).clip(57,255).astype('uint8')
def materials():
 tex=[]
 sc.render.image_settings.file_format='JPEG';sc.render.image_settings.quality=95;sc.render.image_settings.color_mode='RGB'
 for name in geo.art:
  dest=str(root/'tmp/finish'/(name+'.jpg'))
  im=bpy.data.images.load(dest)
  mat=bpy.data.materials.new(name);mat.use_nodes=True;mat.use_backface_culling=True
  tree=mat.node_tree;ns=tree.nodes;ns.clear()
  def add(kind):return ns.new('ShaderNode'+kind)
  def wire(a,b):tree.links.new(a,b)
  it=add('TexImage');it.image=im;it.extension='REPEAT'
  vc=add('VertexColor');vc.layer_name='Light'
  mul=add('MixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=1
  em=add('Emission')
  wire(it.outputs[0],mul.inputs[1]);wire(vc.outputs[0],mul.inputs[2])
  wire(mul.outputs[0],em.inputs[0])
  output=add('OutputMaterial')
  if 'proof' in args:
   # PBR stress test only. The production sheet displays the vertex bake
   # alone, exactly as seen by the low-spec colour-only renderer.
   def datatex(tag):
    node=add('TexImage')
    node.image=bpy.data.images.load(str(root/'tmp/finish'/(name+'_'+tag+'.jpg')))
    node.image.colorspace_settings.name='Non-Color'
    return node.outputs[0]
   nm=add('NormalMap');wire(datatex('normal'),nm.inputs['Color'])
   channels=add('SeparateColor');wire(datatex('orm'),channels.inputs[0])
   bs=add('BsdfPrincipled')
   occ=add('MixRGB');occ.blend_type='MULTIPLY';occ.inputs[0].default_value=1.
   wire(mul.outputs[0],occ.inputs[1]);wire(channels.outputs[0],occ.inputs[2])
   wire(occ.outputs[0],bs.inputs['Base Color'])
   wire(nm.outputs[0],bs.inputs['Normal'])
   wire(channels.outputs[1],bs.inputs['Roughness']);wire(channels.outputs[2],bs.inputs['Metallic'])
   blend=add('MixShader');blend.inputs[0].default_value=.51
   wire(em.outputs[0],blend.inputs[1]);wire(bs.outputs[0],blend.inputs[2])
   wire(blend.outputs[0],output.inputs[0])
  else:wire(em.outputs[0],output.inputs[0])
  tex.append(mat)
 return tex
mats=materials()
graded={}
for room,obj in obs.items():
 mesh=obj.data
 mesh.materials.clear()
 for m in mats:mesh.materials.append(m)
 mesh.polygons.foreach_set('material_index',np.array([f[0] for f in info[room][-1]],dtype='i'))
 cl=graded[room]=grade(room)
 mesh.color_attributes['Light'].data.foreach_set('color',np.column_stack([cl.astype('f')/255,np.ones(len(cl),dtype='f')]).ravel())
 mesh.update()
for o in list(sc.objects):
 if o.type=='LIGHT':bpy.data.objects.remove(o,do_unlink=True)
def sky():
 nt=world.node_tree
 tc=nt.nodes.new('ShaderNodeTexCoord')
 sep=nt.nodes.new('ShaderNodeSeparateXYZ')
 nt.links.new(tc.outputs['Normal'],sep.inputs[0])
 m=nt.nodes.new('ShaderNodeMapRange');m.inputs[1].default_value=-.07;m.inputs[2].default_value=-.79
 nt.links.new(sep.outputs[2],m.inputs[0])
 ramp=nt.nodes.new('ShaderNodeValToRGB')
 ramp.color_ramp.elements[0].color=(.021,.024,.031,1);ramp.color_ramp.elements[1].color=(.16,.36,.68,1)
 ramp.color_ramp.elements.new(.096).color=(.89,.723,.584,1)
 ramp.color_ramp.elements.new(.052).color=(.036,.038,.051,1)
 ramp.color_ramp.elements.new(.47).color=(.48,.65,.83,1)
 nt.links.new(m.outputs[0],ramp.inputs[0]);nt.links.new(ramp.outputs[0],nt.nodes.get('Background').inputs[0])
views=[
 ((-29.1,1.65,-.65),(-23.43,2.15,6.04),85),
 ((-22.99,1.65,4.96),(-30.,6.28,-2.52),99),
 ((-20.52,1.65,7.83),(-17.03,2.07,-.84),84),
 ((-17.96,1.65,-7.24),(-11.,2.44,-7.02),92),
 ((-12.63,1.65,-.22),(4,6.62,-.22),107),
 ((-5.47,1.65,-4.77),(1.25,3.15,-6.45),89),
 ((12.27,1.65,4.33),(-2.8,3.74,-1.09),89),
 ((.53,1.65,3.76),(-8.32,3.63,-.02),88),
 ((5.54,4.65,-3.59),(2.1,4.35,-.71),91),
 ((20.36,1.65,2.61),(14.41,2.4,-2.86),87),
 ((-7.55,40,6.6),(-7.55,0,0),88),
 ((-14.3,17,-13),(-1.52,2.7,-.3),76)]
def render():
 sky()
 sc.render.image_settings.file_format='PNG'
 sc.render.image_settings.color_mode='RGB';sc.render.image_settings.compression=25
 sc.cycles.samples=10 if preview else 32
 sc.cycles.max_bounces=0
 if 'proof' in args:
  addlight('SUN',sun,3.2,(1,.88,.73),.22)
  sc.cycles.max_bounces=1
  sc.cycles.samples=12
  sc.cycles.use_denoising=True
  views[:]=[views[0],views[4],views[8],views[9],
   ((-28.647,1.65,-3.23),(-30.,1.67,-3.02),68),
   ((-18.76,1.65,4.8),(-17.79,2.77,5.32),77),
   ((-5.112,1.65,5.23),(-6.82,1.89,4.895),69),
   ((-16.75,1.65,-6.96),(-18.05,0.,-6.41),75)]
 sc.cycles.use_adaptive_sampling=False
 sc.render.use_persistent_data=True
 sc.render.filter_size=1.04
 camera=bpy.data.cameras.new('Lens')
 ob=bpy.data.objects.new('Eyes',camera)
 sc.collection.objects.link(ob);sc.camera=ob
 camera.clip_start=.04;camera.clip_end=250
 w=640 if preview else 784;h=round(w*.5625)
 sc.render.resolution_x=w;sc.render.resolution_y=h;sc.render.resolution_percentage=100
 for j,(p,target,fov) in enumerate(views):
  ob.location=vec(p);ob.rotation_euler=(Vector(vec(target))-Vector(vec(p))).to_track_quat('-Z','Y').to_euler()
  camera.angle=math.radians(fov)
  sc.render.filepath=str(root/'tmp'/(('proof%02d.png' if 'proof' in args else 'view%02d.png')%j))
  bpy.ops.render.render(write_still=True)
import deliver
if 'look' not in args:deliver.serialize(obs,graded)
rows=deliver.places(bulbs,tubes) if 'look' not in args else []
if 'norender' not in args:render()
if 'look' in args:sys.exit(0)
import audit
count,env,vis=audit.run(info,basecounts)
def assemble():
 w,h=784,441
 canvas=np.full((6*h+80,1600,4),[.062,.079,.091,1.],dtype='f')
 for i in range(12):
  im=bpy.data.images.load(str(root/'tmp'/('view%02d.png'%i)))
  raw=np.empty(h*w*4,dtype='f');im.pixels.foreach_get(raw)
  x=10+(i%2)*796;y=10+(5-i//2)*453
  canvas[y:y+h,x:x+w]=raw.reshape(h,w,4)
  bpy.data.images.remove(im)
 sheet=bpy.data.images.new('West intake',width=1600,height=len(canvas),alpha=False)
 sheet.pixels.foreach_set(canvas.ravel())
 sheet.file_format='PNG';sheet.filepath_raw=str(root/'out/sheet.png');sheet.save()
if 'norender' not in args and not preview:assemble()
def write_notes():
 assert len([r for r in rows if r['note'].startswith('cover-')])==11
 for s in geo.plan['solids']:
  if s['object'].startswith('cover-') and -10<s['min'][2] and s['max'][2]<10 and s['max'][0]<22:
   r=next(r for r in rows if r['note'].startswith(s['object']+'.'))
   assert np.allclose([r['x'],r['y'],r['z']],[(s['min'][0]+s['max'][0])/2,s['min'][1],(s['min'][2]+s['max'][2])/2])
 (root/'out'/'notes.md').write_text(f"""# West intake

{count:,} triangles in five room meshes. {sum(audit.shells.values()):,} connected shells including fasteners, glazing and other fittings. The structure has one continuous skin per room plus two isolated Yard returns at the neighbouring landings.

14 repeating 2048 × 2048 sets. Base colour, tangent +Y normal and packed occlusion, roughness and metalness are embedded as quality 95 JPEGs. Cycles lighting uses linear COLOR_0 from 57/255 to 1.

The GLB passed {env[1]:,} surface samples on {env[0]} solids and both ramps, maximum error {env[2]*100:.1f} cm. No misses on {vis[1]:,} blockout-directed rays from {vis[0]} eye positions. Open sky and routes into neighbouring sections are excluded.

The sheet shows the vertex-lit shell before {len(rows)} placements, including all 11 cover points. Fixed upper glazing is frosted. Lower panes, handrails and removable lamps are listed separately.

I still see some tiling on long concrete runs and soft shadow edges on the ramps. Contact checks do not rule out small overlaps at mounted fittings.
""")
if not preview:write_notes()
audit.smoke_test(count)
