import pickle
def new():
 global sc,cam
 bpy.ops.wm.read_factory_settings(use_empty=True)
 sc=bpy.context.scene;sc.render.engine='CYCLES';sc.cycles.samples=5;sc.cycles.use_denoising=True
 sc.cycles.max_bounces=3;sc.render.film_transparent=True
 sc.view_settings.view_transform='AgX'
 sc.view_settings.look='AgX - Medium High Contrast'
 sc.world=bpy.data.worlds.new('studio');sc.world.color=(.48,.51,.57)
 bpy.ops.object.camera_add()
 cam=bpy.context.object;sc.camera=cam;cam.data.clip_start=.01
def light(pos,power,size,col,target=(0,0,0)):
 bpy.ops.object.light_add(type='AREA',location=pos);l=bpy.context.object;l.data.energy=power;l.data.shape='DISK';l.data.size=size;l.data.color=col
 l.rotation_euler=(Vector(target)-l.location).to_track_quat('-Z','Y').to_euler()
def lighting():
 light((.65,-.35,1.35),35,1,(1,.88,.7))
 light((-1,.5,.72),32,1.2,(.74,.84,1))
 light((.15,1.25,.2),25,.6,(1,.77,.6))
 light((0,-1,-.45),13,.9,(.69,.8,1))
def render(label,pos,target,width,x=1600,y=460):
 cam.location=pos
 cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
 if width:
  cam.data.type='ORTHO';cam.data.ortho_scale=width
 else:
  cam.data.type='PERSP';cam.data.sensor_fit='VERTICAL';cam.data.sensor_height=32;cam.data.lens=16/tan(radians(32.5))
 sc.render.resolution_x=x;sc.render.resolution_y=y;sc.render.resolution_percentage=100
 sc.render.filepath=os.path.abspath('tmp/'+label+'.png')
 bpy.ops.render.render(write_still=True)
def mesh_obj(name,pos,nor,uv,faces,mat):
 me=bpy.data.meshes.new(name);me.from_pydata(pos.tolist(),[],faces.tolist());me.update()
 ob=bpy.data.objects.new(name,me);sc.collection.objects.link(ob)
 me.materials.append(mat)
 me.polygons.foreach_set('use_smooth',np.ones(len(faces),bool))
 me.normals_split_custom_set_from_vertices(nor.tolist())
 layer=me.uv_layers.new();layer.data.foreach_set('uv',np.float32(uv[faces]).ravel())
 return ob
if 'proof' in args:
 new()
 for p in pickle.load(open('tmp/vm.pkl','rb')):
  m=bpy.data.materials.new('M')
  m.diffuse_color=dict(sage=(.24,.26,.15,1),hide=(.33,.12,.06,1),gold=(.68,.4,.15,1),steel=(.33,.35,.4,1),glass=(.03,.18,.27,1)).get(p['mat'],(.055,.065,.08,1))
  mesh_obj(p['name'],p['pos'].reshape(-1,3)/1000,p['nor'].reshape(-1,3),p['uv'].reshape(-1,2),np.arange(len(p['pos'])*3).reshape(-1,3),m)
 lighting()
 render('proof1',(2,.19,.05),(0,.19,.05),1.026)
 render('proof2',(-1,-.72,.44),(0,.14,.058),.88)
import inspectref as read
def shader(prefix,flat=False):
 m=bpy.data.materials.new(prefix+str(flat));m.use_nodes=True
 nodes=m.node_tree.nodes;link=m.node_tree.links.new
 p=nodes.get('Principled BSDF')
 def texture(tag):
  q=nodes.new('ShaderNodeTexImage')
  q.image=bpy.data.images.load(os.path.abspath('tmp/'+prefix+tag+'.jpg'),check_existing=True)
  if tag!='color':q.image.colorspace_settings.name='Non-Color'
  return q.outputs['Color']
 C=texture('color')
 if flat:
  e=nodes.new('ShaderNodeEmission');link(C,e.inputs[0]);link(e.outputs[0],nodes.get('Material Output').inputs[0])
 else:
  link(C,p.inputs['Base Color']);normal=nodes.new('ShaderNodeNormalMap');link(texture('normal'),normal.inputs['Color']);link(normal.outputs['Normal'],p.inputs['Normal'])
  sep=nodes.new('ShaderNodeSeparateColor');link(texture('orm'),sep.inputs['Color'])
  tint=nodes.new('ShaderNodeMixRGB');tint.blend_type='MULTIPLY';tint.inputs[0].default_value=.24
  link(C,tint.inputs[1]);link(sep.outputs[0],tint.inputs[2]);link(tint.outputs[0],p.inputs['Base Color'])
  link(sep.outputs[1],p.inputs['Roughness']);link(sep.outputs[2],p.inputs['Metallic'])
 return m
def load_asset(file):
 read.g,read.data=read.read(file)
def load_mesh(mat,skin=None,rest=False):
 items=[]
 for nd in read.g['nodes']:
  if 'mesh' not in nd:continue
  for q in read.g['meshes'][nd['mesh']]['primitives']:
   attrs={k:read.arr(i) for k,i in q['attributes'].items()}
   pos=attrs['POSITION'];nor=attrs['NORMAL'];uv=attrs['TEXCOORD_0']*[1,-1]+[0,1];faces=read.arr(q['indices']).reshape(-1,3)
   if skin is not None:
    M=np.zeros((len(pos),3,4),'f')
    for j in range(4):M+=skin[attrs['JOINTS_0'][:,j],:3,:]*attrs['WEIGHTS_0'][:,j,None,None]
    pos=(M[:,:,:3]@pos[:,:,None])[:,:,0]+M[:,:,3]
    nor=(M[:,:,:3]@nor[:,:,None])[:,:,0]
    nor/=np.linalg.norm(nor,axis=1,keepdims=True)
   items.append(mesh_obj(nd['name'],pos@C.T,nor@C.T,uv,faces,mat))
 return items
def displace(clip,t):
 a=next(a for a in read.g['animations'] if a['name']==clip)
 M=np.tile(np.eye(4),(49,1,1))
 for ch in a['channels']:
  i=ch['target']['node'];k=read.arr(a['samplers'][ch['sampler']]['output'])[t]
  if len(k)==3:M[i,:3,3]=k
  else:M[i,:3,:3]=np.array(Quaternion((k[3],*k[:3])).to_matrix())
 for i,m in enumerate(M):
  for j in read.g['nodes'][i].get('children',[]):M[j]=m@M[j]
 return np.float32(M@read.arr(0).reshape(-1,4,4).transpose(0,2,1))
def clear(items):
 for x in items:
  mesh=x.data;bpy.data.objects.remove(x,do_unlink=True);bpy.data.meshes.remove(mesh)
C=np.float32([[-1,0,0],[0,0,1],[0,1,0]])
if run('render'):
 new();lighting()
 full=shader('');flat=shader('',True)
 sc.cycles.samples=6
 if 'hands' not in args:
  for mode in ['vm','w']:
   load_asset('out/'+mode+'-sniper-light.glb')
   move=None
   if mode=='vm':
    P=np.linalg.inv(read.arr(0).reshape(-1,4,4).transpose(0,2,1))
    u=P[47,:3,3]-P[38,:3,3];u[1]=0;u/=np.linalg.norm(u)
    G=np.eye(4);G[:3,:3]=np.stack([np.cross(u,[0,1,0]),u,[0,1,0]],1);G[:3,3]=P[38,:3,3]
    move=np.tile(np.block([[C.T,np.zeros((3,1))],[np.array([[0,0,0,1]])]])@np.linalg.inv(G),(49,1,1))
   items=load_mesh(full,move)
   for side,angle in [('side',1 if mode=='vm' else -1),('q',-1 if mode=='vm' else 1)]:
    if side=='side':render(mode+side,(angle*2,.188,.075),(0,.188,.05),1.025,1700,494)
    else:render(mode+side,(1.34*angle,-.73 if angle<0 else 1.055,.485),(0,.183,.052),.881,1700,710)
   if mode=='vm':
    render('close',(-.307,-.44,.268),(0,.002,.091),.335,1440,844)
   for ob in items:ob.data.materials[0]=flat
   sc.view_settings.view_transform='Standard';sc.view_settings.look='None';sc.cycles.samples=5;sc.cycles.use_denoising=False
   for sign,tag in [(1,'r'),(-1,'l')]:
    render(mode+'flat'+tag,(2*sign,.188,.051),(0,.188,.051),1.025,1500,415)
   if mode=='vm':
    render('front',(0,2,.051),(0,.188,.051),.274,440,710)
    render('back',(0,-2,.051),(0,.188,.051),.274,440,710)
   sc.view_settings.view_transform='AgX';sc.view_settings.look='AgX - Medium High Contrast';sc.cycles.samples=6;sc.cycles.use_denoising=True
   clear(items)
 if 'products' not in args:
  load_asset('refs/arms-police.glb')
  for tex,tag in zip(read.g['images'],['color','normal','orm']):
   view=read.g['bufferViews'][tex['bufferView']];offset=view.get('byteOffset',0)
   open('tmp/arms'+tag+'.jpg','wb').write(read.data[offset:offset+view['byteLength']])
  arms=shader('arms');sc.cycles.samples=5
  for lamp in sc.objects:
   if lamp.type=='LIGHT':lamp.location.y+=.36
  frames=[('idle',38),('aim-idle',30),('reload',18),('reload',45),('reload-empty',84),('look',25),('run',9),('fire',2),('bolt',7)]
  if 'extra' in args:frames=[('draw',0),('away',12),('look',45),('reload',29),('aim-fire',2),('bolt',15)]
  for act,t in frames:
   load_asset('out/vm-sniper-light.glb')
   skin=displace(act,t);items=load_mesh(full,skin)
   load_asset('refs/arms-police.glb')
   items+=load_mesh(arms,skin)
   render(act+str(t),(0,0,0),(0,1,0),0,1152,648)
   clear(items)
