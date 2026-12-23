"""Contact print using only emission, the delivered meshes and half-size texture."""
from forms import *
from pathlib import Path
import atlas

def reopen(names):
 models={}
 for name in names:
  bpy.ops.object.select_all(action='DESELECT')
  bpy.ops.import_scene.gltf(filepath=str(Path('out',name+'.glb').resolve()))
  meshes=[ob.data.copy() for ob in bpy.context.selected_objects if ob.type=='MESH']
  assert len(meshes)==(2 if name=='chest-open' else 1)
  models[name]=meshes
 return models

def lettering(s,x,y,size,color,anchor='CENTER',space=1.06):
 curve=bpy.data.curves.new('Legend','FONT')
 curve.body=s;curve.size=size;curve.align_x=anchor;curve.align_y='CENTER';curve.space_character=space
 ob=bpy.data.objects.new('Legend',curve);bpy.context.scene.collection.objects.link(ob);ob.location=(x,-y,500)
 mat=bpy.data.materials.new('Sepia');mat.use_nodes=True
 t=mat.node_tree;e=t.nodes.new('ShaderNodeEmission')
 e.inputs[0].default_value=(*atlas.linear(np.array(color)/255),1)
 t.links.new(e.outputs[0],t.nodes.get('Material Output').inputs[0])
 curve.materials.append(mat)

class Page:
 def __init__(self,w,h):
  self.w=w;self.h=h
  self.paper=np.empty((h,w,3),np.float32)
  self.paper[:]=[1.,.974,.924]
  self.umber=[.54,.27,.116]
  self.paper[81:83,51:w-51]=[.80,.64,.43]
  self.paper[94:h-32,799:801]=[.94,.876,.768]
  for j in range(1,6):self.paper[81+j*409:82+j*409,51:w-51]=[.878,.785,.645]
  lettering('LOST LETTERS',52,45,36,(112,52,27),'LEFT',1.27)
  lettering('COURIER PROPS    /    UNLIT    /    512 PX',w-52,47,20,(140,81,40),'RIGHT',1.15)
 def label(self,n,name):
  x=400+800*(n%2);y=456+409*(n//2)
  lettering(name,x,y,31,(104,54,29),space=1.09)
 def contact(self,name,loc,scale,r,p):
  if name in ('horn','bell-cup','kite'):return
  a=np.array([tuple((loc+float(scale)*(r@v))[:2]) for v in p if v.z<.006])
  if not len(a):return
  a[:,1]*=-1
  # Small separate patches at the actual foot positions, with overhead fill
  if name in ('bell','cart'):
   groups=[]
   for v in a:
    keep=[b for b in groups if np.min(np.linalg.norm(np.array(b)-v,axis=1))<scale*.46]
    cur=[v]
    for b in keep:cur.extend(b);groups=[c for c in groups if c is not b]
    groups.append(cur)
  else:groups=[a]
  for patch in groups:
   b=np.array(patch);x,y=(np.max(b,axis=0)+np.min(b,axis=0))*.5
   rx,ry=np.ptp(b,axis=0)*.5
   rx=max(15,rx);ry=max(4,ry)
   x0,x1=max(0,int(x-rx*2-43)),min(self.w,int(x+rx*2+58))
   y0,y1=max(0,int(y-ry*2-26)),min(self.h,int(y+ry*2+28))
   v,u=np.mgrid[y0:y1,x0:x1]
   f=.17*np.exp(-((u-x-7)/(rx+17))**2-((v-y)/(ry+6))**2)
   f+=.20*np.exp(-((u-x)/(rx+.5))**4-((v-y)/(ry+1.8))**2)
   self.paper[y0:y1,x0:x1]-=f[...,None]*[.655,.793,.847]
 def mount(self,emission):
  w,h=self.w,self.h
  m=bpy.data.meshes.new('paper')
  m.from_pydata([(0,-h,-600),(w,-h,-600),(w,0,-600),(0,0,-600)],[],[(0,1,2,3)])
  layer=m.uv_layers.new(name='UVMap');layer.data.foreach_set('uv',np.array([0,0,1,0,1,1,0,1],np.float32))
  m.materials.append(emission(atlas.img(self.paper,'paper')))
  bpy.context.scene.collection.objects.link(bpy.data.objects.new('paper',m))

def angles(name):
 return {
 'letterbox':[(.235,.112),(pi-.84,.24)],
 'letterbox-far':[(.235,.112),(pi-.84,.24)],
 'chest':[(.47,.29),(pi+.78,.32)],
 'chest-open':[(.61,.441),(pi+.42,.348)],
 'crate':[(.46,.32),(pi-.77,.51)],
 'cart':[(-.38,.314),(pi-.88,.458)],
 'well':[(.382,.20),(pi-.85,.353)],
 'bell':[(.18,.085),(pi+.86,.235)],
 'bell-cup':[(.32,-.136),(pi-.923,.32)],
 'dummy':[(.19,.039),(pi-.68,.124)],
 'kite':[(.29,1.19),(pi+.33,-.91)],
 'horn':[(.48,.112),(pi-.747,-.26)]
 }[name]
