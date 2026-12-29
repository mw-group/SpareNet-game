import pickle
from mathutils import Vector
def camera(pos,target=(0,190,15),ortho=1080):
 global cam
 sc=bpy.context.scene
 ca=bpy.data.cameras.new("inspection")
 cam=link(ca,'camera');sc.camera=cam;cam.location=pos
 cam.rotation_euler=(Vector(target)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
 ca.clip_start=.5;ca.clip_end=10000
 if ortho:ca.type="ORTHO";ca.ortho_scale=ortho
 else:ca.lens=36/(2*math.tan(radians(65/2))*16/9)
def setup(flat=False):
 global sc
 sc=bpy.context.scene
 sc.render.engine='BLENDER_WORKBENCH'
 sc.render.film_transparent=True
 sh=sc.display.shading;sh.light='FLAT' if flat else 'STUDIO';sh.color_type='TEXTURE' if flat else 'MATERIAL'
 sh.show_cavity=not flat;sh.cavity_type='BOTH'
 sc.display.render_aa='8'
 sc.view_settings.view_transform='Standard'
def snap(fn,w,h):
 sc.render.resolution_percentage=100;sc.render.resolution_x=w;sc.render.resolution_y=h
 sc.render.filepath=os.path.abspath('tmp/'+fn+'.png')
 bpy.ops.render.render(write_still=True)
def mesh(v,f,n,uv=None,mat=None):
 me=bpy.data.meshes.new('Surface');me.from_pydata(v.tolist(),[],f.tolist())
 for p in me.polygons:p.use_smooth=True
 if uv is not None:
  u=me.uv_layers.new();u.data.foreach_set('uv',np.ascontiguousarray(uv.reshape(-1).astype('f')))
 if mat:me.materials.append(mat)
 if mode!='pose':me.normals_split_custom_set(n.reshape(-1,3).tolist());me.update()
 return link(me,'model')
if mode=='preview':
 clean();setup()
 mats=[]
 for c in ['454a4e','262b30','626469','383e46','323232','262322','803f29','696a46','454736','ce9e55','ad603d','83827b','de9e33','efe1b9','101216','4e4a45']:
  m=bpy.data.materials.new(c);m.diffuse_color=[(a/255)**1.85 for a in bytes.fromhex(c)]+[1];mats.append(m)
 hi,lo=pickle.load(open('tmp/body.pkl','rb'))
 for num,label,group,wt,v,f,n,mi in lo:
  obj=mesh(v,f,n);me=obj.data
  for m in mats:me.materials.append(m)
  me.polygons.foreach_set('material_index',mi)
 for i,pt in enumerate([(-1200,190,20),(1250,-270,410),(-630,-930,455),(0,1350,10),(0,-980,10)]):
  camera(pt,ortho=[1060,1120,860,375,375][i]);snap('study'+str(i),*( (1500,510) if i<2 else (1200,700) if i==2 else (530,500)))
def shader(paths,flat=False):
 mat=bpy.data.materials.new('Oxide');mat.use_nodes=True
 nd=mat.node_tree.nodes;wire=mat.node_tree.links.new;bs=nd.get("Principled BSDF")
 imgs=[]
 for j,f in enumerate(paths):
  node=nd.new('ShaderNodeTexImage');node.image=bpy.data.images.load(os.path.abspath(f),check_existing=True)
  if j:node.image.colorspace_settings.name='Non-Color'
  imgs.append(node)
 nd.active=imgs[0]
 wire(imgs[0].outputs[0],bs.inputs['Base Color'])
 if len(paths)>1 and not flat:
  norm=nd.new('ShaderNodeNormalMap');wire(imgs[1].outputs[0],norm.inputs[1]);wire(norm.outputs[0],bs.inputs['Normal'])
  sep=nd.new('ShaderNodeSeparateColor');wire(imgs[2].outputs[0],sep.inputs[0]);wire(sep.outputs[1],bs.inputs['Roughness']);wire(sep.outputs[2],bs.inputs['Metallic'])
 return mat
def gunmesh(world=False,flat=True):
 mat=shader(['tmp/'+f+'.jpg' for f in ('color','normal','orm')],flat)
 if world:rows=pickle.load(open('tmp/world.pkl','rb'))
 else:
  low,u=pickle.load(open('tmp/low.pkl','rb'))
  rows=[(r[2],*r[4:7],us) for r,us in zip(low,u)]
 for name,v,f,n,u in rows:mesh(v,f,n,u,mat)
if mode=='inspect':
 for world in [False,True]:
  clean();setup(True);gunmesh(world)
  for j,pt in enumerate([(-1200,-80,220),(1000,105,130),(-340,-310,330)]):
   if j==2:camera(pt,(0,100,53),540);snap('detail'+str(int(world)),1250,800);continue
   camera(pt,ortho=1070);snap('plain'+str(2*world+j),1600,520)
from rig import readglb,access,worlds,trans
basis=np.array([[-1,0,0],[0,0,1],[0,1,0]])
def loadmodel(path,flat=False):
 g,b=readglb(path)
 mats=[]
 for i,img in enumerate(g['images']):
  v=g['bufferViews'][img['bufferView']];offset=v.get('byteOffset',0)
  dest='tmp/'+os.path.basename(path)+str(i)+'.jpg';open(dest,'wb').write(b[offset:offset+v['byteLength']]);mats.append(dest)
 m=shader(mats,flat)
 sk='skins' in g;rows=[]
 if sk:ibm=access(g,b,g['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
 for me in g['meshes']:
  for p in me['primitives']:
   a={k:access(g,b,i) for k,i in p['attributes'].items()}
   f=access(g,b,p['indices']).reshape(-1,3).astype('i')
   u=a['TEXCOORD_0'].copy();u[:,1]=1-u[:,1]
   pos=a['POSITION'];norm=a['NORMAL']
   obj=mesh((pos@basis)*1000,f,(norm@basis)[f],u[f],m)
   if sk:rows.append((obj.data,f,pos,norm,a['JOINTS_0'],a['WEIGHTS_0']))
 if not sk:return
 def update(world):
  tr=(world@ibm)[:,:3,:].astype('f')
  for me,f,pos,norm,joints,weights in rows:
   skin=(tr[joints]*weights[:,:,None,None]).sum(1)
   p=((skin[:,:,:3]@pos[:,:,None])[:,:,0]+skin[:,:,3])@basis*1000
   n=(skin[:,:,:3]@norm[:,:,None])[:,:,0]@basis
   me.vertices.foreach_set('co',np.ascontiguousarray(p.astype('f').reshape(-1)))
   if not flat:me.normals_split_custom_set(n[f].reshape(-1,3).tolist())
   me.update()
 return update
def poses():
 g,b=readglb('out/vm-mg-belt.glb')
 def pose(act,f=0):
  anim=next(a for a in g['animations'] if a['name']==act)
  sam=anim['samplers']
  def v(i):return access(g,b,sam[i]['output'])[f]
  return worlds([trans(v(2*i),v(2*i+1)) for i in range(49)])
 return pose
if mode=='pose':
 clean();setup(True)
 gun=loadmodel('out/vm-mg-belt.glb',True);hands=loadmodel('refs/arms-police.glb',True);pose=poses()
 camera((0,0,0),(0,100,0),None)
 for act,f in [('idle',0),('aim-idle',0),('run',9),('look',37),('fire',2),('draw',0)]+[('reload-empty',f) for f in [11,17,23,34,42,51,60,70,74,88,99,106]]:
  w=pose(act,f);gun(w);hands(w);snap(act+str(f),816,459)
def lit(game=False,samples=8):
 global sc
 sc=bpy.context.scene
 sc.render.engine='CYCLES';sc.cycles.device='CPU'
 sc.cycles.samples=samples;sc.cycles.use_adaptive_sampling=True;sc.cycles.adaptive_threshold=.06
 sc.cycles.use_denoising=True
 sc.cycles.max_bounces=3;sc.cycles.diffuse_bounces=1;sc.cycles.glossy_bounces=2
 sc.render.film_transparent=True;sc.render.image_settings.color_mode='RGBA'
 sc.world=bpy.data.worlds.new('studio');sc.world.color=(.35,.39,.48) if not game else (.52,.61,.75)
 sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast'
 sc.view_settings.exposure=-.15
 def area(pos,energy,size,col,aspect=1):
  light=bpy.data.lights.new('strip','AREA')
  light.color=col;light.energy=energy*1e6;light.shape='RECTANGLE'
  light.size=size;light.size_y=size*aspect
  ob=link(light,'strip');ob.location=pos;ob.rotation_euler=(Vector((0,185,0))-Vector(pos)).to_track_quat('-Z','Y').to_euler()
 if not game:
  area((-690,-370,870),24,1400,(1.,.91,.80),.54)
  area((550,410,740),27,1220,(.74,.84,1.),.36)
  area((900,-660,190),9,780,(1,.9,.78),1.2)
  area((-290,650,-390),5,950,(.61,.78,1),.32)
 else:
  area((-830,820,920),34,600,(1,.70,.44),.75)
  area((220,20,1150),15,1100,(.62,.79,1.),.54)
  area((-600,-680,330),11,1000,(.85,.88,1.),.78)
def move_vm():
 # remove the bind transform for orthographic product views
 from rig import rest,ref
 w=ref('aim-idle');G=w[38,:3,3].copy()
 w[:,:3,3]-=G
 return w
def products(quick=False):
 for world in ([False] if quick else [False,True]):
  if mode=="world" and not world:continue
  for flat in ([False] if quick else [False,True]):
   clean()
   if flat:setup(True)
   else:lit(samples=5 if quick else 12)
   up=loadmodel('out/'+('w' if world else 'vm')+'-mg-belt.glb',flat)
   if up:
    # Gun geometry has an identical rigid rest map on all children.
    from rig import rest,ref
    w=move_vm();up((w[38]@np.linalg.inv(rest[38]))@rest)
   prefix=('w' if world else 'vm')+('Flat' if flat else 'Lit')
   for i,pt in enumerate([(-1450,130,100),(1110,-273,320)]):
    if world:pt=[(-1400,406,198),(1450,220,115)][i]
    camera(pt,(0,202,14),1030 if i==0 or world else 989);snap(prefix+str(i),1472,535)
   if not world and not flat:
    camera((-370,-323,302),(0,83,80),420);snap('hero',1600,760)
    camera((-570,510,291),(0,315,76),380);snap('cooler',1152,640)
def player(quick=False):
 clean();lit(True,6 if quick else 12)
 gun=loadmodel('out/vm-mg-belt.glb');hands=loadmodel('refs/arms-police.glb');pose=poses()
 camera((0,0,0),(0,100,0),None)
 shots=[('idle',0),('run',9),('fire',2),('aim-idle',0),('reload',18),('reload',42),('reload-empty',99),('look',32)]
 for i,(act,f) in enumerate(shots[:1] if quick else shots):
  w=pose(act,f);gun(w);hands(w);snap('game'+str(i),1056,594)
if mode in ('all','render','lights','products','world'):products(mode=='lights')
if mode in ('all','render','lights','player'):player(mode=='lights')
