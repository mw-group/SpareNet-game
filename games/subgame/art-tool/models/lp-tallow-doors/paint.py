"""Atlas coordinates in pixels from upper left. Each trim includes five pixels of bleed."""
import bpy,numpy as np,os
from math import pi
tiles={
 'iron':(5,5,338,530),'oak':(349,5,682,530),'honey':(693,5,1018,530),
 'shaft':(5,541,159,952),'marble':(170,541,347,1018),
 'bar':(358,541,409,1018),'pipe':(420,541,541,860),'gold':(552,541,627,860),
 'red':(638,541,695,860),'wside':(706,541,823,860),
 'candle':(834,541,1018,768),'tear':(834,779,1018,1018),
 'knob':(5,963,55,1018),'key':(66,963,105,1018),'fire':(116,963,159,1018),
 'brace':(420,871,610,911),'band':(420,922,610,962),'dark':(420,973,610,1018),
 'oakside':(621,871,658,1018),'bolt':(669,871,735,940),'well':(746,871,823,940),
 'rock':(669,951,823,1018)
}
def uv(name,x,y):
 x0,y0,x1,y1=tiles[name]
 return ((x0+.5+(x1-x0)*x)/1024,1-(y0+.5+(y1-y0)*y)/1024)
def sat(a):return np.clip(a,0,1)
def mix(x,y,k):return x*(1-k)+y*k
def load(f):
 img=bpy.data.images.load(os.path.abspath(f+'.png'))
 img.colorspace_settings.name='Non-Color'
 w,h=img.size
 a=np.empty((h,w,4),dtype=np.float32)
 img.pixels.foreach_get(a.ravel())
 bpy.data.images.remove(img)
 return a[::-1,:,:3].copy()*255
def get(im,x,y):
 X=np.clip(x,0,im.shape[1]-1.01);Y=np.clip(y,0,im.shape[0]-1.01)
 x0=np.floor(X).astype(int);y0=np.floor(Y).astype(int)
 return mix(mix(im[y0,x0],im[y0,x0+1],(X-x0)[...,None]),mix(im[y0+1,x0],im[y0+1,x0+1],(X-x0)[...,None]),(Y-y0)[...,None])
def grid(name):
 a,b,c,d=tiles[name]
 v,u=np.mgrid[:(d-b+1)*3,:(c-a+1)*3].astype(np.float32)
 return (u-1)/(3*(c-a)),(v-1)/(3*(d-b))
def G(x):return np.exp(-x*x)
def M(c,v):return np.array(c)*np.asarray(v)[...,None]
def create():
 atlas=np.zeros((1024,1024,3),np.float32)
 def put(name,im):
  a,b,c,d=tiles[name]
  im=np.clip(im,0,255).reshape(d-b+1,3,c-a+1,3,3).mean((1,3))
  atlas[b-5:d+6,a-5:c+6]=np.pad(im,((5,5),(5,5),(0,0)),mode='edge')
 door=load('doors');stone=load('trim');wax=load('wax')
 for name in ['iron','oak']:
  u,v=grid(name);oak=name=='oak'
  c=get(door,(705 if oak else 5)+u*690,5+1110*v)
  x=(u-.5)*(1.95 if oak else 1.94); z=3.08-3.06*v
  if oak:
   r=np.sqrt(((x-.748)/.085)**2+((z-1.41)/.18)**2)
   shadow=.62*G((r/1.38)**3)+.5*G((np.clip(x-.57,-.11,.11)-(x-.57))/.044)*G((z-1.405)/.058)
   c=c*[.86,.83,.88]+[0,1,5]
  else:
   r=np.hypot(x-.62,z-1.54)
   shadow=.76*G(r/.158)+.43*G((np.hypot(x-.626,z-1.384)-.123)/.035)
   c=c*[.97,1.03,1.10]
  c=M(c,(1-.21*v**2+.04*G((v-.19)/.32))*(1-.88*sat(shadow)))
  put(name,c)
 u,v=grid('honey')
 def butter(c,v):
  lum=np.maximum(0,1-c[:,:,2]/219)
  return M(c,(1-.17*v+.09*G((v-.93)/.031)))*[1,.992,1.068]+M([-28,-39,-23],lum**2.9)+M([5,6,10],1-lum)
 put('honey',butter(get(wax,13+997*u,34+1481*v),v))
 u,v=grid('wside')
 t=(.5-abs(u-.5))*2
 c=get(wax,13+997*(u>.5),34+1481*v)
 inner=get(wax,370+391*u,34+1481*v)
 put('wside',M(butter(mix(c,inner,sat(t*3.5)[...,None]),v),1-.19*np.sin(pi*u)) +M([29,22,10],G((u-.16)/.08)))
 u,v=grid('candle')
 c=get(wax,31+947*u,45+1360*v)
 c=mix(c,get(wax,30+2*(u>.5),45+1360*v),sat((abs(u-.5)-.436)*16.2)[...,None])
 k=1-.19*G((v-.91)/.11)+.09*G((v-.072)/.08)
 put('candle',M(butter(c,v*.7),k))
 u,v=grid('tear')
 x=(u-.5)*2
 q=v+.04*np.sin(x*6+v*5)
 s=.15+.5*(1-x*x)+.19*np.cos(2*pi*q*.91)+.11*G((v-.75)/.16)
 s+=.15*G((x+.25)/.23)-.17*G((v-.97)/.048)-.35*G((v-.0)/.046)
 s+=.04*np.sin(x*17+q*3)*np.sin(pi*v)*(1-x*x)
 shine=G((x+.28+.072*np.sin(v*7))/.098)*(.36*G((v-.48)/.28)+.93*G((v-.13)/.09))+.85*G((x+.10)/.24)*G((v-.814-.06*x)/.044)+.26*G((x-.45)/.15)*G((v-.69)/.12)
 gx=475+6*v+(u-.5)*2*(32+22*v**2)
 gy=253+v*827
 core=butter(get(wax,gx,gy),v*.38)
 # keep the gradients in the folds continuous across the U seam
 # Swag of pooled wax spanning between the long tips
 xo=.01+.98*abs(x)
 yo=.245+.255*abs(x)**.77
 seam=get(wax,108+128*xo,38+144*v+48*abs(x)**.93)
 seam=mix(seam,M([242,172,86],1-.09*v+.09*G((v-.12)/.24)),.41)
 seam=M(seam,1-.07*v-.09*G((v-.964)/.1))
 seam+=M([15,12,10],G((v-yo+.08)/.096))
 core=mix(core,seam,sat((abs(x)-.48)*2.4)[...,None])
 put('tear',M(core,.906+.158*sat(s)-.075*abs(x)**2.5-.12*G((v-.965)/.058)) + M([68,79,98],shine)-M([14,17,11],G((v-.82)/.32)*(abs(x)**3)))
 for name in ['shaft','marble','rock']:
  u,v=grid(name)
  if name=='shaft':c=get(stone,6+370*u,8+1000*v);k=.90-.37*G(v/.137)-.155*G((v-1)/.12)+.061*G((v-.33)/.2)
  if name=='marble':c=get(stone,391+371*u,7+1010*v);k=.93
  if name=='rock':c=get(stone,395+358*u,28+194*v);k=.94-.26*G((v-.18)/.31)
  if name=='marble':
   # Set a polished brass fastening in the lower masonry course
   x,y=(u-.5)*7.1,(v-.608)*8.9
   inset=get(door,35+x*26,36+y*26)
   c=mix(M(c,1-.55*G(np.hypot(x,y-.21)/.92)),inset,sat((.836-np.hypot(x,y))*13)[...,None])
  if name=='marble':
   k=k*(1-.22*G((v-.938)/.059)-.22*G((v-.211)/.037)-.32*G((v-.705)/.029))
  put(name,M(c,k)*[.94,.986,1.089])
 for name in ['pipe','bar','gold','red','brace','band','dark']:
  u,v=grid(name)
  horizontal=name in ('brace','band','dark')
  if horizontal:u,v=v,u
  gold=name in ('gold','band')
  c=get(stone,(1157 if gold else 774)+371*u,17+987*v)
  # directional metal reflections with broken brush accents and a warm rim
  w=.023*np.sin(v*19)+.014*np.sin(v*5+u*2)+.002*np.sin(72*v)
  q=u+.32*w
  rim=G((q-.08)/.037)+.44*G((q-.93)/.044)
  hit=G((q-.342)/.123)*(.7+.31*np.cos(11*v+1))
  stripe=G((q-.29)/.023)*(.75+.25*np.sin(v*46))
  k=.56+.49*G((q-.35)/.32)+.18*G((q-.85)/.11)+.12*np.cos(10*v+2*u)
  if gold:
   col=M(c,k*1.10)+M([131,108,59],hit)+M([111,84,37],rim)+M([102,84,92],stripe)+M([54,27,9],G((q-.81)/.04))
  elif name=='red':
   col=M([175,22,18],k)+M([55,8,0],np.cos(v*7)+.16)+M(c,.175)+M([112,65,35],hit)+M([112,75,38],rim)+M([115,110,65],stripe)
   wear=np.maximum(sat((c[:,:,0]-120)/38)*G((u-.073)/.035),sat((c[:,:,0]-104)/17)*G((u-.514)/.11))
   col=mix(col,c*[1.17,1.21,1.19],wear[...,None])
   col=M(col,.76+.24*G((q-.34)/.21))
  else:
   col=M(c,k*1.16)*[1.04,.975,1.11]+M([55,37,18],hit)+M([89,62,42],rim)+M([49,37,27],stripe)
   if name=='pipe':
    col=col*[.91,1.,1.08]
    col=M(col,1-.39*G(v/.085)-.43*G((1-v)/.13))
    # etched gold pinlines and glints
    col+=M([108,67,29],G((v-.095)/.005)+.74*G((v-.902)/.005))
    col+=M([72,42,15],G((v-.115)/.003)+.5*G((v-.88)/.003))
  if name=='bar':col=M(col,.98-.35*(G(v/.036)+G((1-v)/.035))-.18*v)
  if name=='red':
   # Flaked paint along the two exposed edges of the enamel rim
   bright=get(stone,782+357*u,21+982*v).mean(axis=2)
   scratch=G((u-.19-.025*np.sin(58*v))/.049)*sat((bright-74)/19)*sat(1.1*np.cos(v*127)+.5)
   scratch+=G((u-.475-.028*np.sin(v*136))/.024)*sat((bright-65)/29)*sat(np.sin(72*v)*1.73)
   col=mix(col,np.array([255,201,125]),sat(scratch)[...,None])
   blend=G((np.minimum(v,1-v))/.045)*.50
   col=mix(col,col[::-1],blend[...,None])
  if horizontal:col=M(col,1-.4*u**2+G((q-.1)/.053)*.26)
  if name=='dark':col=col*.5
  put(name,col)
 u,v=grid('knob')
 x=(u-.5)*1.42;y=(v-.5)*1.72
 put('knob',mix(get(door,88+113*u,319+20*v),get(door,36+32*x,36+32*y),sat((.832-np.hypot(x,y))*9)[...,None]))
 u,v=grid('key')
 c=get(stone,1159+366*u,45+927*v)*[1.25,1.21,1.28]
 def slot(x,y):return np.minimum(np.hypot(x*1.87,y)-.149,np.maximum(abs(x)*1.26-.061-y*.19,abs(y-.22)-.17))
 s=slot(u-.50,(v-.655)*2.42);ss=slot(u-.5,(v-.67)*2.42)
 put('key',mix(c+M([120,114,89],sat(.38-ss*50)),np.array([35,14,14]),sat(.6-54*s)[...,None]))
 u,v=grid('fire')
 put('fire',np.array([255,132,24])+M([0,140,45],np.sin(pi*u))+M([0,30,166],G((u-.49)/.24)*G((v-.64)/.33)))
 u,v=grid('oakside')
 put('oakside',M(get(door,837+82*u,316+532*v),.56+.16*np.cos(u*2*pi)-.13*v))
 u,v=grid('bolt')
 put('bolt',get(door,254+198*u,84+207*v))
 u,v=grid('well')
 r=np.hypot(u-.5,v-.5)*2
 put('well',M([169,84,32],1-sat(r))+M([255,218,135],sat(r))+M([16,32,60],G((r-.78)/.12)*(.6+.5*np.sin(u*12)))-M([115,63,19],G(r/.27)))
 im=bpy.data.images.new('Tallow',width=1024,height=1024,alpha=False)
 im.colorspace_settings.name='Non-Color'
 arr=np.ones((1024,1024,4),np.float32)
 arr[:,:,:3]=atlas[::-1]/255
 im.pixels.foreach_set(arr.ravel())
 scene=bpy.context.scene
 scene.view_settings.view_transform='Raw'
 st=scene.render.image_settings
 st.color_mode='RGB';st.file_format='JPEG';st.quality=98
 im.save_render(os.path.abspath('guild.jpg'),scene=scene)
 bpy.data.images.remove(im)
 scene.view_settings.view_transform='Standard';st.file_format='PNG'
