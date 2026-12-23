"""Trim layout. Pixel space has its origin in the upper left."""
import bpy,numpy as np,os
atlas=np.zeros((1024,1024,3),np.float32)
atlas[:]=[46,40,52]
tiles={}
def load(path):
 im=bpy.data.images.load(os.path.abspath(path))
 w,h=im.size
 a=np.empty(w*h*4,'f')
 im.pixels.foreach_get(a)
 bpy.data.images.remove(im)
 return 255*np.clip(a.reshape(h,w,4)[::-1,:,:3],0,1)
def save(array,path):
 h,w=array.shape[:2]
 im=bpy.data.images.new('Paint',width=w,height=h,alpha=False,float_buffer=True)
 rgb=np.ones((h,w,4),np.float32)
 rgb[:,:,:3]=np.where(array[::-1]>10,((np.clip(array[::-1],0,255)/255+.055)/1.055)**2.4,np.clip(array[::-1],0,255)/3294.6)
 im.pixels.foreach_set(rgb.ravel());im.update()
 s=bpy.context.scene;s.view_settings.view_transform='Standard'
 s.render.image_settings.file_format='JPEG' if path.endswith('jpg') else 'PNG'
 s.render.image_settings.color_mode='RGB';s.render.image_settings.quality=98
 im.save_render(os.path.abspath(path),scene=s)
 bpy.data.images.remove(im)
def resample(a,w,h):
 # Area filter for reductions, linear interpolation for enlargements
 def weights(m,n):
  step=m/n
  x=(np.arange(n)+.5)*step-.5
  d=abs(x[:,None]-np.arange(m))
  t=(np.maximum(0,1-d) if step<1 else np.clip((step+1)*.5-d,0,1))
  return (t/t.sum(1,keepdims=True)).astype('f')
 return np.stack([weights(a.shape[0],h)@v@weights(a.shape[1],w).T for v in a.transpose(2,0,1)],2)
def put(k,box,a,gain=1,amb=(0,0,0),ao=0,foot=0,sun=0,sat=1):
 x,y,X,Y=box
 w=X-x-8;h=Y-y-8
 v,u=np.mgrid[0:1:complex(h),0:1:complex(w)]
 if callable(a): a=a(u,v)
 if a.shape[:2]!=(h,w): a=resample(a,w,h)
 a=a*sat+(1-sat)*a.mean(2,keepdims=True)
 falloff=1-ao*(np.maximum(abs(2*u-1),abs(2*v-1))**5)-foot*v**2+sun*(.6-.3*u-v*.7)
 a=a*gain*falloff[:,:,None]+amb
 atlas[y:Y,x:X]=np.pad(a,((4,4),(4,4),(0,0)),'edge')
 tiles[k]=np.array([[x+4.5,y+4.5],[w-1,h-1]])
def uv(k,xy):
 a,b=tiles[k]
 p=np.array(xy,float)
 if p.max()>1.00001 or p.min()<-.00001:raise ValueError((k,xy))
 return (a+b*p.clip(0,1))/1024
def build():
 R,T,D=[load(f+'.png') for f in ('rock','trims','details')]
 def r(i,j):return R[j*418+4:(j+1)*418-4,i*418+4:(i+1)*418-4]
 def t(a,b):return T[a:b,9:-9]
 put('slate',(0,0,360,320),r(0,0),1.15,(2,4,4),ao=.19,foot=.26,sun=.19)
 put('top',(360,0,640,240),r(1,0)[:-28],1.07,ao=.085,sun=.21)
 put('wall',(640,0,800,240),r(2,0),1.12,ao=.14,foot=.10,sun=.13)
 put('door',(800,0,1024,240),D[3:411,5:415],.83,ao=.48,foot=.29,sun=-.18)
 put('moss',(360,240,568,400),r(0,1),1.03,foot=.25)
 put('bloom',(568,240,736,400),r(1,1),1.1,foot=.36)
 put('heap',(736,240,896,400),r(2,1),1.08,ao=.28,sun=.18)
 put('pick',(896,240,1024,368),r(0,2),1.10,ao=.24)
 put('shade',(0,320,360,400),r(0,0)[160:],.71,amb=(3,0,6),foot=.43)
 put('oak',(0,400,512,488),t(1,156),(.94,1.04,1.13),amb=(1,0,6),ao=.18,sat=.82)
 put('tar',(0,488,512,568),t(159,311),(.99,1.07,1.06),amb=(6,4,1),ao=.10,sat=.69)
 put('grey',(0,568,384,672),t(315,484),(.91,.93,.93),ao=.23,foot=.14)
 put('cart',(0,672,320,800),D[829:1251,4:415],(1,.97,.94),foot=.15,ao=.25,sun=.18)
 put('wet',(0,800,320,944),D[829:1250,422:833],1.13,ao=.09,foot=.10)
 put('iron',(0,944,304,1024),t(1102,1251),1.10,foot=.19)
 put('band',(512,400,800,464),t(488,626),1.16,foot=.15)
 put('green',(512,464,800,528),t(633,782),(.81,.96,1.01),foot=.28)
 put('rope',(512,528,800,576),t(790,943),.96)
 put('wheel',(800,400,896,496),r(2,2),1.19,foot=.17)
 put('horn',(896,368,1024,464),r(1,2)[46:-46],1.13,ao=.16)
 put('blade',(896,464,1024,576),D[420:820,424:828],1.16)
 put('end',(800,496,896,576),D[423:821,4:414],.85,ao=.15,sat=.80)
 bag=D[4:411,840:-5].copy()
 # cool the small buckle fastenings to a pewter colour
 buckles=bag[232:304];mask=(buckles[:,:,1]>89)&(buckles[:,:,0]>115)
 buckles[mask]=buckles[mask].mean(1,keepdims=True)*[1.08,1.08,1.12]
 put('bag',(384,568,512,672),bag,1.10,ao=.18)
 put('sign',(512,576,736,704),D[3:411,422:833],1.06)
 put('glass',(736,576,816,680),D[421:821,842:1251],1,sun=.18,ao=.23)
 put('roof',(816,576,960,680),D[827:1250,841:-5],1.04,foot=.2)
 def fire(u,v):
  a=np.clip(1.38-1.7*((u-.47)**2+(v-.64)**2)**.5,0,1)
  return np.dstack((255+0*a,68+172*a**1.7,20+146*a**4))
 put('fire',(960,576,1024,680),fire)
 put('gold',(320,672,512,744),t(950,1096),1.04,foot=.13)
 put('pit',(320,744,512,824),t(315,484),(.52,.48,.47),ao=.22,foot=.57)
 put('deck',(320,824,512,944),D[833:1248,72:347],.76,ao=.32,sun=.22)
 u,v=np.mgrid[0:1:72j,0:1:200j]
 socket=resample(r(1,0),200,72)
 shadow=1-.51*np.exp(-16*(abs(u-.48)**1.72+abs(v-.554)**1.72))
 put('socket',(304,944,512,1024),socket*shadow[:,:,None],1.05,sun=.13)
 put('edge',(736,680,1024,704),t(1101,1140),1.20)
 # narrow-grain trim for the small posts
 put('grain',(512,704,1024,760),t(26,140),(.88,1,1.05),sat=.72,ao=.25)
