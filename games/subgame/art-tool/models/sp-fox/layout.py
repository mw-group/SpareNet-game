"""Orthographic Workbench flat proof. No render helpers go to the GLB."""
import bpy,numpy as np,blf,imbuf
from math import *
from pathlib import Path
from sculpt import V,F,tags,team
from build import geometry,material,imagefile
from rig import transforms
from mathutils import Vector
W=1600; H=1500
views=[
 ('Front',None,0,0,0),('Side',None,0,-90,0),('Back',None,0,180,0),('Three quarters',None,0,-31,5),
 ('Knead','knead',20,-15,3),('Throw','throw',8,8,5),('Fall back','fall-back',9,-33,11),('Fall front','fall-front',11,48,-1),
 ('Dizzy','dizzy',12,-11,3),('Run','run',7,-61,5),('Glad','glad',52,9,6),('Sad','sad',11,-9,0)]
def background(centers):
 x=np.arange(W,dtype='f')[None,:];y=np.arange(H,dtype='f')[:,None]
 rng=np.random.default_rng(11)
 bg=np.stack([np.interp(y.ravel(),[0,265,490,570,656,740,932,1006,1091,1163,1360,1444,1500],c) for c in
 [[255,255,254,243,255,255,252,241,255,255,245,231,255],
 [234,231,218,207,237,239,219,205,234,235,215,205,238],
 [205,212,206,206,215,220,209,203,218,219,220,220,222]]],-1)[:,None,:]*np.ones((1,W,1))
 bg+=np.exp(-((x-800)/650)**2)[:,:,None]*[1,4,8]
 for i,(cx,cy,sw) in enumerate(centers):
  for dx,dy,opacity in [(sw*1.6,30,.08),(sw,13,.14),(.53*sw,7,.27)]:
   if i in (7,10):opacity*=.45
   k=opacity*np.exp(-((x-cx)/dx)**2-((y-cy)/dy)**2)
   bg+=(np.array([95,41,91])-bg)*k[:,:,None]
 for _ in range(375):
  cx=rng.integers(15,W-15);cy=rng.integers(105,H-72)
  if min(abs(cy-z) for z in [611,1035,1450])<30:continue
  s=rng.uniform(.6,2.5);a=rng.uniform(.45,.96)
  yy,xx=np.mgrid[-10:11,-10:11]
  k=np.clip(s+.5-np.hypot(xx,yy),0,1)*a
  if rng.random()<.13:k=np.maximum(k,np.clip(7-abs(xx*yy)*1.4-np.hypot(xx,yy),0,1)*.8)
  v=bg[cy-10:cy+11,cx-10:cx+11];v+=(255-v)*k[:,:,None]
 for r in [652,1070]:
  bg[r:r+2,42:1558]=np.where((np.arange(1516)%16<8)[None,:,None],np.array([218,169,153]),bg[r:r+2,42:1558])
 # hand-cut six point snow crystal
 for i in range(6):
  theta=i*pi/3
  xx,yy=x[:,:107]-59,y[:105]-54
  a=cos(theta)*xx+sin(theta)*yy;b=cos(theta)*yy-sin(theta)*xx
  d=np.minimum(np.maximum(abs(a)-1.7,abs(b-14)-15),np.maximum(abs(b-abs(a)-13)-2.1,abs(a)-9))
  v=bg[:105,:107]
  v+=(np.array([201,57,37])-v)*np.clip(.5-d,0,1)[:,:,None]
 bg+=rng.normal(0,1.4,(H,W,1))
 return np.clip(bg,0,255)
def typography():
 buf=imbuf.load(str(Path('out/sheet.png').resolve()))
 def line(txt,x,y,sz,col,bold=0,align='center',space=0):
  blf.size(0,sz);blf.color(0,*(k/255 for k in col),1)
  widths=[blf.dimensions(0,c)[0]+space for c in txt]
  if align=='center':x-=sum(widths)/2
  if align=='right':x-=sum(widths)
  for c,w in zip(txt,widths):
   for dx in range(bold+1):
    blf.position(0,round(x)+dx,H-y,0);blf.draw_buffer(0,c)
   x+=w
 with blf.bind_imbuf(0,buf,display_name='sRGB'):
  dark=(9,59,64);red=(162,32,15);brown=(68,40,65)
  line('Snowball Fight',110,73,59,dark,3,'left',1.2)
  line('BRAMBLE   /   RED FOX',1546,52,27,dark,2,'right',2.2)
  line('21 ACTIONS    •    30 FPS    •    UNLIT',1546,82,15,brown,1,'right',1.55)
  for i,(label,a,f,ang,el) in enumerate(views):
   x=211+393*(i%4)
   if i<4:line(label.upper(),[201,580,956,1375][i],616,18,brown,1,space=1.2)
   else:
    y=1022 if i<8 else 1443
    line(label,x,y,26,dark,1,space=.65)
    line('F%02d'%f,x,y+27,15,red if i<8 else brown,1,space=1.2)
 imbuf.write(buf,filepath=str(Path('out/sheet.png').resolve()))
def sheet(ob,uv,atlas,pose):
 sc=bpy.context.scene
 for o in sc.objects:o.hide_render=True
 sc.render.engine='BLENDER_WORKBENCH'
 sh=sc.display.shading;sh.light='FLAT';sh.color_type='TEXTURE'
 sh.show_shadows=False;sh.show_cavity=False;sh.show_specular_highlight=False
 sc.display.render_aa='8'
 sc.render.film_transparent=True
 sc.view_settings.view_transform='Standard'
 sc.view_settings.look='None'
 sc.render.dither_intensity=0
 sc.render.image_settings.file_format='PNG';sc.render.image_settings.color_mode='RGBA'
 aa=2
 sc.render.resolution_x=W*aa;sc.render.resolution_y=H*aa;sc.render.resolution_percentage=100
 cam=bpy.data.cameras.new('Sheet');cam.type='ORTHO';cam.ortho_scale=W/100;cam.clip_end=100
 co=bpy.data.objects.new('Sheet',cam)
 sc.collection.objects.link(co);sc.camera=co
 co.location=(0,-40,0);co.rotation_euler=(pi/2,0,0)
 proof=[ob[0].data.materials[0]]
 px=np.empty((1024,1024,4),'f');atlas.pixels.foreach_get(px.ravel())
 iswool=np.isin(tags,team)
 for j,col in enumerate([[1,.142,.19],[.115,.59,.61]]):
  tmp=px.copy()
  # modulate only the scarf and pompom in the motion proofs
  for tag in team:
   t=uv[tags==tag].reshape(-1,2)
   a,b=t.min(0).astype(int)-4;c,d=t.max(0).astype(int)+4
   tmp[1024-d:1024-b,a:c,:3]*=col
  im=bpy.data.images.new('Team tint %d'%j,1024,1024,alpha=False)
  im.pixels.foreach_set(tmp.ravel());im.update();im.pack()
  proof.append(material('Team tint %d'%j,im))
 snow=snow_material()
 centers=[]
 for i,(label,a,f,angle,el) in enumerate(views):
  p=V if a is None else pose(a)[f]
  t=radians(angle);z=radians(el)
  eye=np.array([sin(t)*cos(z),-cos(t)*cos(z),sin(z)])
  right=np.array([cos(t),sin(t),0]);up=np.cross(eye,right)
  R=np.array([right,-eye,up])
  xyz=p@R.T;mx=xyz.max(0);mn=xyz.min(0)
  w,h=(mx-mn)[[0,2]]
  cx=211+393*(i%4);row=i//4
  if not a:cx=[201,580,956,1375][i]
  ymax=[570,975,1395][row]
  scale=min((370 if not a else 359)/w,(451 if not a else (284 if i==7 else 295))/h)
  if not a:scale=min(.293,(409 if i==3 else 357)/w)
  cx0=(mx[0]+mn[0])/2
  if i==7:ymax-=10
  if i==10:ymax-=12
  if a in ('knead','throw'):
   ball=R@transforms(a)[f,19,:3,3]*1000
   ball=(ball-[cx0,0,mn[2]])*scale+[cx-W/2,0,H/2-ymax]
   snowball(ball,102*scale,snow)
  xyz=(xyz-[cx0,0,mn[2]])*scale+[cx-W/2,0,H/2-ymax]
  near=xyz[xyz[:,2]<xyz[:,2].min()+8]
  shadow=np.mean(near[:,0])+.5*W
  centers.append((.87*shadow+.13*cx if i!=10 else cx,ymax if i!=10 else 1394,127 if row==0 else 104))
  geometry(label,xyz/100,F,uv,proof[row])
 sc.render.filepath=str(Path('tmp/proof.png').resolve())
 bpy.ops.render.render(write_still=True)
 im=bpy.data.images.load(sc.render.filepath,check_existing=False)
 buf=np.empty((H*aa,W*aa,4),dtype='f')
 im.pixels.foreach_get(buf.ravel());buf=buf[::-1]
 alpha=buf[:,:,3:]
 # straight RGBA pixels from the Workbench proof
 def shrink(q):return q.reshape(H,aa,W,aa,-1).mean((1,3))
 pic=shrink(buf[:,:,:3]*alpha)*255+background(centers)*(1-shrink(alpha))
 imagefile('out/sheet.png',np.clip(pic,0,255))
 typography()

def snow_material():
 # Baked peach highlight and violet core shadow, only on the demonstration prop
 from paint import noise,gradient
 y,x=np.mgrid[-1:1:256j,-1:1:256j]
 f=np.sqrt(np.maximum(0,1-x*x-y*y))
 rng=np.random.default_rng(52)
 grain=noise(x*26,y*26)*.44+noise(x*15,y*15)*.33+noise(x*54,y*54)*.26
 l=.51-.51*y-.26*x+.19*f+.13*grain
 c=gradient(l,[174,144,196],[213,190,221],[255,227,209],[255,248,220],[255,254,240])
 c+=rng.random((256,256,1))*5
 for i in range(68):
  a,b=rng.uniform(-.96,.96,2)
  r=rng.uniform(.012,.104)
  def area(t):return np.exp(-((x-a)/r)**2-((y-b+t)/r)**2)[:,:,None]
  c+=rng.uniform(8,19)*(area(-r*.43)-area(r*.2))
 c+=np.where(grain[:,:,None]>.46,25,0)
 return material('Snow proof',imagefile('tmp/snow.png',np.clip(c,0,255)))
def snowball(loc,radius,mat):
 # Render-only snowball centered on hold.R
 verts=[];faces=[]
 for j in range(21):
  z=pi*(j/20-.5);r=cos(z)
  for i in range(32):
   a=i*pi/16;rr=r*(1+.017*cos(a*8+2*j)+.011*sin(5*a-j))
   verts.append([sin(a)*rr,-cos(a)*rr,sin(z)])
   if j:
    k=(j-1)*32+i;l=(j-1)*32+(i+1)%32
    faces.extend([[k,l,l+32],[k,l+32,k+32]])
 p=np.array(verts);f=np.array(faces)
 tex=(p[f][:,:,[0,2]]*[.47,-.47]+.5)*1024
 geometry('hold.R • snow proof',(loc+p*radius)/100,f,tex,mat)
