"""Workbench film plates. Vertices come from independent GLB playback.
Place all exposures in a single orthographic view; no lights or tone curve."""
import bpy,os
from motions import np,v,Z,unit,lengths,cos,sin,radians
def view(P,az,el):
 a,e=radians(az),radians(el)
 rt=v(cos(a),sin(a),0);eye=v(sin(a)*cos(e),-cos(a)*cos(e),sin(e))
 return P@np.stack((rt,np.cross(eye,rt),eye),1)
def hero(P,far=False):
 # Hero at y=-2500 mm, head at 1800. Lens 850 mm above and 1100 mm behind.
 eye=v(350,-6000 if far else -3600,2650);aim=v(0,-200,240)
 forward=unit(aim-eye);rt=unit(np.cross(forward,Z));up=np.cross(rt,forward)
 p=(P-eye)@np.stack((rt,up,forward),1)
 p[:,:2]*=np.linalg.norm(eye-aim)/p[:,2:]
 p[:,2]=np.linalg.norm(eye-aim)-p[:,2]
 return p
def centre(points):
 return (points.min(0)+points.max(0))/2
class Plate:
 def __init__(self,A,w,h):
  self.A=A;self.W=w;self.H=h;self.poses=[]
 def place(self,P,x,y,k,mid):
  self.poses.append((P-mid)*k+v(x,self.H-y,0))
 def fit(self,P,x,y,w,h):
  self.place(P,x,y,min(w/np.ptp(P[:,0]),h/np.ptp(P[:,1])),centre(P))
 def film(self,name,y,w,h,cam,x0=0,allow=0):
  cards=[cam(self.A.sample(name,t)) for t in np.linspace(0,lengths[name],12)]
  allP=np.concatenate(cards);mid=centre(allP)
  k=min((w-allow)/np.ptp(allP[:,0]),(h-allow)/np.ptp(allP[:,1]))
  for i,p in enumerate(cards):self.place(p,x0+(i+.5)*w,y,k,mid)
 def draw(self,fname,reset,linen,scale=1,aa=8):
  sc=reset();W=self.W;H=self.H
  cam=bpy.data.objects.new('Proof',bpy.data.cameras.new('Proof'))
  sc.collection.objects.link(cam);sc.camera=cam
  cam.location=(W*.0005,H*.0005,4);cam.data.type='ORTHO'
  cam.data.ortho_scale=max(W,H)*.001;cam.data.clip_start=.01;cam.data.clip_end=10
  F=self.A.F;N=len(self.poses)
  faces=F[None,:,:]+len(self.A.pts)*np.arange(N)[:,None,None]
  mesh=bpy.data.meshes.new('Exposures')
  mesh.from_pydata((np.concatenate(self.poses)*.001).tolist(),[],faces.reshape(-1,3).tolist());mesh.update()
  uv=self.A.uv.copy();uv[:,:,1]=1-uv[:,:,1]
  mesh.uv_layers.new().data.foreach_set('uv',np.tile(uv.astype('f').ravel(),N))
  o=bpy.data.objects.new('Exposures',mesh);sc.collection.objects.link(o);mesh.materials.append(linen())
  sc.render.film_transparent=True;sc.render.resolution_x=W*scale;sc.render.resolution_y=H*scale
  sc.render.resolution_percentage=100;sc.render.image_settings.file_format='PNG'
  sc.render.image_settings.color_mode='RGBA';sc.render.filepath=os.path.abspath('tmp/'+fname+'.png')
  sc.render.engine='BLENDER_WORKBENCH';cfg=sc.display.shading
  cfg.light='FLAT';cfg.color_type='TEXTURE';cfg.show_shadows=False;cfg.show_object_outline=False
  cfg.show_cavity=False;cfg.show_specular_highlight=False;cfg.show_backface_culling=True
  sc.display.render_aa=str(aa)
  try:bpy.ops.render.render(write_still=True)
  except RuntimeError:
   sc.render.engine='CYCLES';sc.cycles.device='CPU';sc.cycles.samples=4;sc.cycles.max_bounces=0;sc.cycles.use_denoising=False
   bpy.ops.render.render(write_still=True)
def render(a,reset,linen):
 w,h=280,186
 test=Plate(a,12*w,21*h)
 for i,n in enumerate(lengths):
  for j,cam in enumerate([lambda p:view(p,0,7),lambda p:view(p,-90,4),hero]):
   test.film(n,(3*i+j+.5)*h,w,h,cam,allow=12)
 test.draw('film',reset,linen)
 page=Plate(a,1600,2590)
 base=a.sample('clutch',0);warn=a.sample('clutch',15)
 page.fit(view(warn,-40,17),334,343,586,450)
 for j,(az,el) in enumerate([(0,11),(-90,10),(180,22),(-33,29)]):
  page.fit(view(base,az,el),844+487*(j%2),205+228*(j//2),416,156)
 # Matched scale between rest and warning
 for i,(pos,fn) in enumerate([(base,lambda p:hero(p,True)),(warn,lambda p:hero(p,True)),(warn,lambda p:view(p,-90,5))]):
  p=fn(pos);page.place(p,153+295*i,773,.124,centre(p))
 page.fit(view(a.sample('clutch',24),31,36),1106,773,356,204)
 page.fit(view(a.sample('clutch',42),17,23),1430,773,278,190)
 for i,n in enumerate(lengths):
  az,el=[(-13,34),(-15,41),(1,26),(-6,48),(-18,34),(-7,45),(-17,42)][i]
  page.film(n,1041+i*235,130,164,lambda p:view(p,az,el),x0=20,allow=6)
 page.draw('print',reset,linen,scale=2,aa=8)
