# Bake shared materials, gradients, mip-safe borders and distance swatches.
from PIL import Image,ImageFilter
import numpy as np
from layout import *
orig={n:Image.open(n+'.png').convert('RGB') for n in ('leaves','grain','concept','florets','clouds','spruce')}
def rgb(a):return Image.fromarray(np.clip(a+.5,0,255).astype('uint8'))
def sample(n,src,box):
 _,_,w,h=rects[n]
 return np.float32(orig[src].crop(box).resize((w-2*pad,h-2*pad),Image.Resampling.LANCZOS))
def field(n):
 _,_,w,h=rects[n]
 return np.linspace(0,1,w-2*pad)[None,:,None],np.linspace(0,1,h-2*pad)[:,None,None]
def periodic(a,k=7):
 # local colour match across repeats with a short falloff
 d=(a[:,:1]-a[:,-1:])*.5
 ramp=np.linspace(1,0,k)[None,:,None]**1.5
 a[:,:k]-=ramp*d
 a[:,-k:]+=ramp[:,::-1]*d
 return a
atlas=Image.new('RGB',(1024,1024))
regions={}
def bake(n,a):
 x,y,w,h=rects[n]
 assert a.shape==(h-2*pad,w-2*pad,3),(n,a.shape)
 regions[n]=rgb(a)
 atlas.paste(rgb(np.pad(a,((pad,pad),(pad,pad),(0,0)),mode='edge')),(x,y))
ramps={
 'oak':[[208,224,70],[164,197,45],[111,165,38],[65,133,45],[35,102,53],[20,76,59],[16,55,51]],
 'gold':[[255,223,91],[255,190,50],[249,153,35],[233,115,32],[203,78,33],[153,48,36],[107,35,39]],
 'birch':[[242,236,91],[210,225,60],[166,205,49],[123,181,46],[71,143,50],[40,112,55],[19,74,53]],
 'fir':[[134,202,133],[97,185,130],[63,159,120],[41,132,109],[26,107,96],[17,76,80],[13,49,62]]
}
def pigment(n,t):
 c=np.array(ramps[n])
 return np.stack([np.interp(t,np.linspace(0,1,len(v)),v) for v in c.T],axis=-1)
for n in ramps:
 x,y=field(n)
 x=x[:,:,0];y=y[:,:,0]
 if n!='fir':
  box={'oak':(148,0,1181,1024),'gold':(363,0,1107,1024),'birch':(371,0,1531,1024)}[n]
  a=sample(n,'clouds',box)
  value=a@np.array([.332,.556,.112])
  detail=(value-value.mean(axis=1,keepdims=True))/185.
  # Match edges softly to allow different lengths of wrap along a lobe.
  fade=np.minimum(1,np.minimum(x,1.-x)*10)*np.minimum(1,np.minimum(y,1.-y)*8)**.52
  coord=y-.63*detail*fade
  colour=pigment(n,coord)
  a=colour+fade[:,:,None]*detail[:,:,None]*[21,27,11]
 else:
  a=sample(n,'spruce',(0,0,1254,1254))
  value=a@np.array([.32,.57,.11])
  detail=(value-value.mean(axis=1,keepdims=True))/178.
  a=pigment(n,.91-.68*y-.91*detail)
 bake(n,periodic(a,12))
for i,n in enumerate(['wood','white','bark','vine','heart']):
 x,y=field(n)
 j=i%4
 a=sample(n,'grain',(314*j+4,4,min(314*j+309,1250),1249))
 # shadow at the foot and under the crown, light across fluted ridges
 if n=='heart':
  a=sample(n,'grain',(6,685,309,1249))
 if n in ('wood','heart'):
  t=(.81+.20*np.sin(x*np.pi)+.12*np.sin(x*6.28))*(1-.43*(1-y)**3-.39*y**6)
  if n=='heart': t=.69+.28*np.sin(np.pi*x)+.08*np.sin(x*6.28)
  a=a*t*[.98,1.04,1.15]+[4,4,9]
 if n=='white':a=a*[.98,1.05,1.18]*(.75+.25*np.sin(np.pi*x))*(1-.38*y**6-.4*(1-y)**3)+[6,6,9]
 if n=='bark':a=a*[.79,.8,.94]*(1-.45*y**5-.42*(1-y)**2)+[3,5,11]
 if n=='vine':
  # The main ridges follow the length of the stem. A fluted light-to-dark
  # cross section keeps the roundness even at a five-sided profile.
  h=sample(n,'grain',(12,744,308,1238))@np.array([.45,.42,.13])
  h=h[:,:,None]
  a=np.array([35,14,40])+np.array([77,35,61])*((h-53)/126)+np.array([43,22,39])*(.5-.5*np.cos(2*np.pi*x))**1.52
 a=periodic(a,8)
 if n=='vine' or n=='heart':a=periodic(a.transpose(1,0,2),9).transpose(1,0,2)
 bake(n,a)
for n,box in dict(rose=(2,1,625,625),leaf=(47,631,579,1246),bloom=(647,6,1246,605),board=(634,639,1245,1090)).items():
 a=sample(n,'florets',box)
 if n=='bloom':
  # Fold the petal painting into the bush material, fading at the four
  # edges so that the flower vertices share the leaf hues beside them.
  u,v=field(n)
  green=np.float32(regions['birch'].crop((47,105,153,192)).resize((a.shape[1],a.shape[0])))
  edge=np.clip(9*np.minimum(np.minimum(u,1-u),np.minimum(v,1-v)),0,1)
  petal=np.clip((a[:,:,0:1]-a[:,:,1:2]+17)/26,0,1)*np.clip((a[:,:,0:1]-91)/27,0,1)
  mask=petal*edge
  a=a*mask+green*(1-mask)
 if n=='rose':a=a*[1,1.08,1.11]+[1,6,11]
 if n=='leaf':a=a*[.95,.85,1.19]+[10,2,3]
 if n=='board':a=a*[.91,.88,1]+[2,0,7]
 bake(n,a)
a=sample('sign','concept',(269,523,402,575))
bake('sign',a)
x,y=field('rim')
a=sample('rim','florets',(640,629,1247,773))
bake('rim',a*(.44+.62*np.sin(np.pi*y)**.58)+[6,1,9])
x,y=field('nook')
a=sample('nook','concept',(283,587,391,756))
# The recess has its own hand-painted occlusion.
bake('nook',a*(.51+.42*np.sin(np.pi*x))*(.84+.15*np.sin(y*np.pi))+[4,2,4])
x,y=field('shade')
bake('shade',np.array([44,20,28])+[93,49,26]*x*(1-y*.58))
x,y=field('thorn')
a=sample('thorn','grain',(952,420,1232,1111))
a=(a-a.mean())*.19
c=(.59+.41*np.sin(np.pi*x)**.6)*(1.02-.711*y**2.2)
rose=a+np.array([239,196,181])*c+[21,6,23]-y*[0,66,31]
fade=np.clip((y-.66)*3,0,1)
bake('thorn',rose*(1-fade)+fade*([69,33,68]+12*np.sin(x*17)))
for n in ('oak','gold','fir','birch','wood','white','bark','vine'):
 w,h=rects['l'+n][2:]
 a=regions[n].resize((w-2*pad,h-2*pad),Image.Resampling.LANCZOS)
 a=np.float32(a)*.45+np.float32(a.filter(ImageFilter.GaussianBlur(2.3)))*.55
 if n in ramps:
  u,v=field('l'+n)
  u=u[:,:,0];v=v[:,:,0]
  from distance import average_paint
  paint=average_paint(n,atlas,u,v)
  if n!='fir':a=paint*.95+.05*pigment(n,v)
  else:a=paint*.977+.023*pigment(n,.30+.46*v)
 if n=='vine':
  a=a*[1.082,1.08,1.06]+[1,1,2]
 bake('l'+n,a if n in ramps else periodic(a))
x,y=field('lrose')
a=sample('lrose','grain',(951,228,1249,1105))*[.92,1.0,1.12]
flower=np.float32(regions['rose'].resize((40,34),Image.Resampling.LANCZOS))
yy,xx=np.mgrid[-1:1:34j,-1:1:40j]
mask=np.clip((1.22-xx**2-yy**2)*5.,0,1)[:,:,None]
a[18:52]=a[18:52]*(1-mask)+flower*mask
bake('lrose',a)
post=sample('lpost','concept',(222,491,446,758))
bake('lpost',post*[.84,.85,.92]+[3,3,6])
atlas.save('tmp/set.jpg',quality=97,subsampling=0,optimize=True)
