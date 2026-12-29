from craft import *
def material(imgs,flat=False):
 mat=bpy.data.materials.new('Anvil');mat.use_nodes=True
 nd=mat.node_tree.nodes;link=mat.node_tree.links.new
 shader=nd.get('Principled BSDF')
 def tex(k):
  i=nd.new('ShaderNodeTexImage')
  i.image=bpy.data.images.load(os.path.abspath(imgs[k]),check_existing=True)
  if k:i.image.colorspace_settings.name='Non-Color'
  return i
 diff=tex(0);nd.active=diff
 if flat:
  sh=nd.new('ShaderNodeEmission');link(diff.outputs[0],sh.inputs[0]);link(sh.outputs[0],nd.get('Material Output').inputs['Surface'])
 else:
  link(diff.outputs[0],shader.inputs['Base Color'])
  n=nd.new('ShaderNodeNormalMap');link(tex(1).outputs[0],n.inputs[1]);link(n.outputs[0],shader.inputs['Normal'])
  split=nd.new('ShaderNodeSeparateColor');link(tex(2).outputs[0],split.inputs[0]);link(split.outputs[1],shader.inputs['Roughness']);link(split.outputs[2],shader.inputs['Metallic'])
 nd.active=diff
 return mat
maps=['tmp/'+n+'.jpg' for n in ('albedo','normal','orm')]
def workcheck():
 clear();obs,_=meshset(1);s=scene();mat=material(maps,True)
 for ob in obs.values():ob.data.materials.append(mat)
 sh=s.display.shading;sh.light='FLAT';sh.show_cavity=False;sh.color_type='TEXTURE'
 for i,pos in enumerate([(-1000,133,8),(1100,133,8),(-700,-825,510),(0,1110,28),(0,-1100,0)]):
  camera(s,pos,(0,133,-4),1640 if i<3 else 430,608,1020 if i<3 else 360);render(s,'flat'+str(i))
 camera(s,(-158,-241,237),(5,475,113),1440,810);render(s,'flat5')
def lighting(s,style='show',samples=5):
 s.render.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=samples;s.cycles.max_bounces=3;s.cycles.use_denoising=True;s.cycles.use_adaptive_sampling=False
 s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
 s.world.use_nodes=True;sky=s.world.node_tree.nodes.get('Background');sky.inputs[0].default_value=(.8,.851,.92,1);sky.inputs[1].default_value=.78;s.render.film_transparent=True
 s.render.image_settings.color_mode='RGBA'
 for ob in list(s.objects):
  if ob.type=='LIGHT':bpy.data.objects.remove(ob,do_unlink=True)
 def lamp(pos,power,color,w,h):
  light=bpy.data.lights.new('soft','AREA');light.energy=power*1000000;light.color=color
  light.shape='RECTANGLE';light.size=w;light.size_y=h
  o=bpy.data.objects.new('soft',light);s.collection.objects.link(o);o.location=pos
  o.rotation_euler=(Vector((0,160,0))-Vector(pos)).to_track_quat('-Z','Y').to_euler()
 if style=='show':
  lamp((-700,450,1040),19,(1,.88,.73),1200,500)
  lamp((700,50,680),14,(.76,.86,1),1350,360)
  lamp((30,-870,400),9,(1,.91,.83),500,600)
  lamp((-300,700,-610),4,(.69,.78,1),1200,270)
 else:
  sky.inputs[0].default_value=(.58,.68,.85,1);sky.inputs[1].default_value=.67
  lamp((-570,-280,70),5,(.82,.9,1),510,650)
  lamp((-500,-20,640),10,(.78,.86,1),850,620)
  lamp((750,770,370),28,(1,.68,.4),680,420)
  lamp((0,850,510),5,(1,.91,.73),820,380)
def display(doc,get,mat,shade=None):
 import playback
 objects=[]
 for a,i in playback.arrays(doc,get):
  p,n=playback.pose(a,shade)
  me=bpy.data.meshes.new('mesh');me.from_pydata(p.tolist(),[],i.reshape(-1,3).tolist());me.update()
  u=me.uv_layers.new();v=a['TEXCOORD_0'][i].copy();v[:,1]=1-v[:,1];u.data.foreach_set('uv',v.ravel())
  me.materials.append(mat);me.polygons.foreach_set('use_smooth',np.ones(len(i)//3,bool))
  me.normals_split_custom_set_from_vertices(n.tolist())
  ob=bpy.data.objects.new('sample',me);bpy.context.collection.objects.link(ob)
  objects.append((ob,a))
 return objects
def setpose(obs,k,f):
 import playback as pl
 b=pl.skeleton(k,f)
 for o,a in obs:
  p,n=pl.pose(a,b)
  me=o.data;me.vertices.foreach_set('co',p.astype('f').ravel());me.update()
  me.normals_split_custom_set_from_vertices(n.tolist())
def shooter(finish=False):
 import playback as pl
 clear();s=scene();s.render.film_transparent=True
 m=material(maps);arms=material(pl.write_arms())
 obs=display(pl.view,pl.V,m,pl.skeleton('idle',0))+display(pl.B,pl.C,arms,pl.skeleton('idle',0))
 camera(s,(0,0,0),(0,100,0),1280 if finish else 960,720 if finish else 540)
 if finish:lighting(s,'sun',9)
 else:
  sh=s.display.shading;sh.color_type='TEXTURE';sh.light='FLAT';sh.show_cavity=False
 for j,(k,f) in enumerate(pl.frames() if finish else pl.frames()+[('draw',0),('aim-fire',2),('reload',33),('look',62)]):
  setpose(obs,k,f);render(s,('game' if finish else 'test')+str(j))
 if not finish:
  lighting(s,'sun',4)
  for j in [0,3,4,7]:
   setpose(obs,*pl.frames()[j]);render(s,'style'+str(j))
  setpose(obs,'idle',0)
  for j,pos in enumerate([(-660,323,-103),(760,400,-140),(-370,521,-550)]):
   camera(s,pos,(90,365,-160),1152,650,590);render(s,'hold'+str(j))
def product(finish=True, variants=('view','world')):
 import playback as pl
 for variant in variants:
  clear();s=scene();m=material(maps);flat=material(maps,True)
  if variant=='view':
   off=Vector((0,-220,136.1))
   obs=display(pl.view,pl.V,m,pl.skeleton('aim-idle',0))
   for ob,a in obs:ob.location=off
  else:obs=display(pl.worldasset,pl.W,m)
  lighting(s,'show',12 if finish else 4)
  for mode in ['lit','unlit']:
   if mode=='unlit':
    for ob,a in obs:ob.data.materials[0]=flat
    s.cycles.samples=1;s.cycles.use_denoising=False;s.view_settings.view_transform='Standard';s.view_settings.look='None'
   for i,pos in enumerate([(-1180,137,3),(1150,715,333)] if variant=='view' else [(-1210,-291,292),(1250,137,5)]):
    camera(s,pos,(0,137,-4),1680 if finish else 1120,720 if finish else 480,1000 if i==int(variant=='world') else 951)
    render(s,variant+mode+str(i))
   if mode=='lit' and variant=='view':
    for i,(eye,at,scale) in enumerate([((-414,-245,220),(0,18,83),204),((-476,606,306),(0,362,78),251),((523,227,33),(0,86,38),200)]):
     camera(s,eye,at,1368 if finish else 912,816 if finish else 544,scale)
     render(s,'detail'+str(i))
