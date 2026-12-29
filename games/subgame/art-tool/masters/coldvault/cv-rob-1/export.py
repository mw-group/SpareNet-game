import json,struct
def materials(mesh,mode='base'):
 for j,m in enumerate(mesh.materials):
  m.use_nodes=True
  m.use_backface_culling=True
  nt=m.node_tree;nt.nodes.clear()
  def node(typ):return nt.nodes.new('ShaderNode'+typ)
  def link(t,n,inp,out=0):nt.links.new(t.outputs[out],n.inputs[inp])
  def tex(label):
   img=node('TexImage');img.image=bpy.data.images.load(os.path.abspath('tmp/'+str(j)+'-'+label+'.jpg'),check_existing=True)
   if label!='base':img.image.colorspace_settings.name='Non-Color'
   return img
  color=tex('base');out=node('OutputMaterial')
  if mode=='base':
   emission=node('Emission');link(color,emission,'Color');link(emission,out,'Surface')
  else:
   p=node('BsdfPrincipled');link(p,out,'Surface')
   normal=node('NormalMap');link(tex('normal'),normal,'Color');normal.inputs['Strength'].default_value=.85
   link(normal,p,'Normal')
   orm=node('SeparateColor');link(tex('orm'),orm,'Color')
   link(orm,p,'Roughness',1);link(orm,p,'Metallic',2)
   mul=node('MixRGB');mul.blend_type='MULTIPLY';mul.inputs[0].default_value=.48
   link(color,mul,1);link(orm,mul,2,0)
   link(mul,p,'Base Color')
def emit():
 sc.render.engine='CYCLES';sc.cycles.samples=2;sc.cycles.use_denoising=False;sc.cycles.max_bounces=0
 sc.cycles.device='CPU'
def review():
 camera();emit();materials(me)
 for i,a in enumerate([0,90,180,-38]):shoot('q'+str(i),a,516,1080,1.87)
 closeup()
 shoot('range',-22,106,220,1.92)
run('stage')
if 'reload' in args:pass
elif 'geo' in args:pass
elif 'review' in args:review()
else:run('save')
