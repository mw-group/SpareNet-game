import os,sys,struct,json,bpy,math,collections,hashlib
import numpy as np
from math import sin, cos, pi, radians, sqrt, atan2
from mathutils import Matrix,Vector
from pathlib import Path
os.chdir(Path(__file__).resolve().parent)
Path('out').mkdir(exist_ok=True)
Path('tmp').mkdir(exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
mode=args[0] if args else 'all'
names='d-clam d-crab d-curio d-glass d-kelp d-rope d-stone d-wood pebble rock stump mud0 mud1 rod can oranges'.split()
budgets=dict(zip(names,[270,440,220,230,340,700,230,230,230,230,260,1020,1020,130,240,460]))
def glb(path):
 b=Path(path).read_bytes()
 s=struct.unpack_from('<I',b,12)[0]
 g=json.loads(b[20:20+s])
 buf=b[28+s:]
 def view(i):
  v=g['bufferViews'][i]; o=v.get('byteOffset',0)
  return buf[o:o+v['byteLength']]
 def acc(i):
  a=g['accessors'][i]; t={5126:'<f4',5125:'<u4',5123:'<u2',5121:'u1'}[a['componentType']]
  return np.frombuffer(view(a['bufferView']),dtype=t,offset=a.get('byteOffset',0)).reshape(a['count'],-1)
 p=g['meshes'][0]['primitives'][0]
 d={k:acc(i) for k,i in p['attributes'].items()}
 d['idx']=acc(p['indices']).reshape(-1,3)
 d['v']=d['POSITION'][:,[0,2,1]]*[1,-1,1]
 return g,d,view(g['images'][0]['bufferView']) if 'images' in g else None
refs={n:glb('refs/'+n+'.glb') for n in names}
def clear():
 bpy.ops.wm.read_factory_settings(use_empty=True)
def obj(name,verts,faces,mat,uv=None,col=None):
 m=bpy.data.meshes.new(name); m.from_pydata(verts,[],faces);m.update()
 o=bpy.data.objects.new(name,m);bpy.context.collection.objects.link(o)
 m.materials.append(mat)
 if col is not None:
  attr=m.color_attributes.new(name='Col',type='FLOAT_COLOR',domain='POINT')
  attr.data.foreach_set("color",np.column_stack((col,np.ones(len(col)))).astype('f').ravel())
 if uv is not None:
  layer=m.uv_layers.new()
  layer.data.foreach_set('uv',np.array(uv,dtype='f').ravel())
 return o
def emission(name,c=None,img=None):
 mat=bpy.data.materials.new(name);mat.use_nodes=True
 nd=mat.node_tree.nodes;lk=mat.node_tree.links
 em=nd.new('ShaderNodeEmission')
 lk.new(em.outputs[0],nd.get('Material Output').inputs[0])
 if c is not None:em.inputs[0].default_value=(*c,1)
 else:
  if img:
   src=nd.new('ShaderNodeTexImage');src.image=img
  else:src=nd.new('ShaderNodeVertexColor');src.layer_name='Col'
  lk.new(src.outputs[0],em.inputs[0])
 return mat
def title(x,y,z,s,h,mat):
 t=bpy.data.curves.new(s,'FONT');t.body=s;t.align_x='CENTER';t.align_y='CENTER';t.size=h
 t.space_character=1.18;t.offset=.21
 o=bpy.data.objects.new(s,t);bpy.context.collection.objects.link(o);o.location=(x,y,z); t.materials.append(mat)
def render(w,h,path,samples=4):
 scene=bpy.context.scene;scene.world=bpy.data.worlds.new("Ground");scene.world.use_nodes=True; scene.world.node_tree.nodes.get('Background').inputs[0].default_value=(.962,.932,.86,1)
 scene.render.engine='CYCLES';scene.cycles.samples=samples;scene.cycles.use_denoising=False
 scene.cycles.max_bounces=0;scene.view_settings.view_transform='Standard'
 bpy.ops.object.camera_add(location=(w/2,-h/2,5000))
 cam=bpy.context.object;scene.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=max(w,h);cam.data.clip_end=10000
 scene.render.dither_intensity=0;scene.render.resolution_x=w;scene.render.resolution_y=h;scene.render.resolution_percentage=100
 scene.render.filepath=os.path.abspath(path);scene.render.image_settings.file_format='PNG'
 bpy.ops.render.render(write_still=True)
exec(Path('layouts.py').read_text())
def sheet(old=False,views=None,path='out/sheet.png',W=1600,H=1600,cols=2,samples=5,dist=False):
 clear()
 full=views is None
 if full:
  global rule_mat
  rule_mat=emission('brass',(.57,.48,.28))
  backdrop(W,H)
  views=angles['d-clam']
 width=W/cols;frame=width/len(views);row=H/((len(names)+cols-1)//cols)
 mat=emission('paint',img=None if old else bpy.data.images.load(os.path.abspath("tmp/color.jpg")))
 ink=emission('ink',(.078,.148,.143))
 for i,n in enumerate(names):
  g,d,im=refs[n] if old else glb('out/'+n+'.glb')
  v=d['v'];f=d['idx'].astype(int)
  uv=None if old else (d['TEXCOORD_0']*[1,-1]+[0,1])[f]
  col=d['COLOR_0']/65535 if old else None
  x=(i%cols)*width;y=-(i//cols)*row
  ls=[]
  for ang,tilt in (angles[n] if full else views):
   rot=Matrix.Rotation(radians(tilt-90),3,'X')@Matrix.Rotation(radians(ang),3,'Z')
   if full and n=='rod':rot=Matrix.Rotation(radians(-51 if ang>0 else 51),3,'Z')@rot
   p=v@np.array(rot).T
   ls.append(p-(p.max(0)+p.min(0))/2)
  dx,dy=np.max([np.ptp(p,0) for p in ls],0)[:2]
  scale=min((frame-48)/dx,(row-76)/dy) if full else min((frame-30)/dx,(row-54)/dy)
  # 1080 px high viewport, 60 degree vertical field of view
  if dist:scale=min(scale,1080/(2*math.tan(pi/6)*6))
  for j,p in enumerate(ls):
   obj(n,p*(scale/(j+1) if dist else scale)+[x+(j+.5)*frame,y-row/2+13,0],f,mat,uv,col)
  if full:rule(x+width/2,y-row+29,47,24+len(n)*5.6)
  title(x+width/2,y-row+(29 if full else 18),600,n,24 if full else 20,ink)
 render(W,H,path,samples)
if mode=='refs':
 sheet(True,[(-26,39),(135,28)],'tmp/references.png',1600,1240,4,4)
else:
 exec(Path("build.py").read_text())
