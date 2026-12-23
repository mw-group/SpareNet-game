"""Quartermaster's palette. Pixel rectangles include a five-texel dilation on every side."""
import numpy as np
from math import *
layout={
'sun':(0,0,288,240),'old':(288,0,288,240),'thorn':(576,0,224,240),'floor':(800,0,224,240),
'foot':(0,240,448,112),'cap':(448,240,304,112),'shadow':(752,240,272,112),
'frieze':(0,352,304,120),'roof':(304,352,304,120),'bronze':(608,352,200,120),'beam':(808,352,216,120),
'oak':(0,472,232,200),'dial':(232,472,208,200),'rose':(440,472,192,200),'lancet':(632,472,160,240),'silk':(792,472,104,240),
'letter':(896,472,128,96),'leaf':(896,568,128,96),'bark':(896,664,128,48),
'wings':(0,672,304,136),'cord':(0,808,304,32),'column':(304,672,120,168),'vault':(424,672,208,168),
'velvet':(632,712,192,128),'riser':(824,712,200,128),
'ff':(0,840,224,184),'fb':(224,840,224,184),'hf':(448,840,104,124),'hb':(552,840,104,124),
'af':(656,840,104,96),'ab':(760,840,104,96),'lf':(656,936,104,88),'lb':(760,936,104,88),
'ef':(864,840,64,96),'eb':(928,840,64,96),'side':(864,936,128,88),'soffit':(448,964,208,60),'jamb':(992,840,32,184)
}
def uv(k,u,v):
 x,y,w,h=layout[k]
 return ((x+5+u*(w-10))/1024,1-(y+5+(1-v)*(h-10))/1024)
def rect(k,u=0,v=0,U=1,V=1):
 return [uv(k,a,b) for a,b in [(u,v),(U,v),(U,V),(u,V)]]
def patch(img,k,values):
 x,y,w,h=layout[k]; img[y:y+h,x:x+w]=np.pad(values,((5,5),(5,5),(0,0)),mode='edge')
def palette(load):
 s,d=[load(f+'.png')[:,:,:3].astype('f') for f in ('swatches','ornaments')]
 out=np.zeros((1024,1024,3),np.float32)
 def sample(img,x,y):
  a=np.clip(x-.5,0,1252.99);b=np.clip(y-.5,0,1252.99)
  i,j=a.astype(int),b.astype(int); fx=(a-i)[...,None];fy=(b-j)[...,None]
  return (img[j,i]*(1-fx)+img[j,i+1]*fx)*(1-fy)+(img[j+1,i]*(1-fx)+img[j+1,i+1]*fx)*fy
 def paint(k,box,source=s,gain=(1,1,1),light=None,warp=None):
  _,_,w,h=layout[k];w-=10;h-=10
  y,x=np.mgrid[0:h*3,0:w*3].astype('f');x=(x+.5)/(3*w);y=(y+.5)/(3*h)
  a,b,c,e=box;u,v=(x,y) if warp is None else warp(x,y)
  col=sample(source,a+u*(c-a),b+v*(e-b))*gain
  if light is not None:
   q=light(x,y)[...,None]
   col=col*q+(1-q)*np.array([41,9,34])
  patch(out,k,col.reshape(h,3,w,3,3).mean((1,3)))
 def ao(x,y):
  return 1.04-.33*np.exp(-y*11)-.21*np.exp(-(1-y)*18)-.18*(np.exp(-x*18)+np.exp(-(1-x)*18))+.026*np.cos(5*x+2*y)
 paint('sun',(0,0,418,418),gain=(1.035,1.075,1.102),light=ao)
 paint('old',(836,836,1254,1254),gain=(.965,.938,1.015),light=ao)
 paint('thorn',(836,0,1254,418),gain=(1,1.025,1.05),light=ao)
 paint('floor',(419,418,835,835),gain=(.97,.99,1.03))
 paint('foot',(418,0,836,206),gain=(1.04,1.11,1.26),light=lambda x,y:1.05-.24*np.exp(-y*11)-.38*y**4,warp=lambda x,y:(x*2%1,y))
 paint('cap',(835,836,1254,1043),gain=(1.035,1.09,1.12),light=lambda x,y:.98+.08*np.cos(y*pi)-.14*y**8)
 paint('shadow',(0,205,418,418),gain=(.91,.83,.95),light=lambda x,y:1-.44*np.exp(-y*5)-.2*y**5)
 paint('frieze',(1,418,417,836),gain=(1.05,1.1,1.16))
 paint('roof',(836,483,1254,822),gain=(.91,.87,1.01),light=lambda x,y:1-.27*np.exp(-y*9))
 paint('bronze',(418,837,836,1254),gain=(.94,.995,1.135))
 paint('beam',(0,898,417,1113),gain=(1.15,1.2,1.2),light=lambda x,y:1-.23*y+.08*np.cos(11*x))
 paint('oak',(0,837,418,1253),gain=(1.14,1.18,1.27),light=lambda x,y:1-.12*(2*y-1)**6)
 paint('dial',(15,2,605,594),d,gain=(.98,.985,1.02))
 paint('rose',(634,6,1236,592),d,gain=(.99,.98,1.01))
 paint('lancet',(29,598,296,1239),d)
 # The lancet is seated in limestone, up to the outside of its curved archivolt
 yy,xx=np.mgrid[0:230,0:150]
 stone=sample(s,xx*1.92,yy*1.64)
 area=out[477:707,637:787]
 dist=np.abs(xx-74.5)/75
 edge=np.interp(dist,[0,.28,.53,.74,.88,.954,1],[0,11,23,36,48,59,79])
 alpha=np.clip(.66+(edge-yy)*.55,0,1)[...,None]
 area[:]=area*(1-alpha)+alpha*stone*(1-.44*np.exp(-np.maximum(0,edge-yy)/10))[...,None]
 patch(out,'lancet',area)
 paint('silk',(330,610,565,1227),d,gain=(.92,.92,1.14),light=lambda x,y:.95+.12*np.cos(13*x+y*1.9)-.1*y)
 paint('letter',(636,1020,945,1228),d)
 paint('leaf',(989,1019,1235,1231),d)
 paint('bark',(4,906,416,959),gain=(.81,.61,1.21),light=lambda x,y:.61+.48*np.sin(pi*y)**2+.34*np.exp(-((y-.32)*12)**2))
 paint('wings',(595,602,1253,997),d,gain=(1,.995,1.04))
 paint('cord',(419,1045,834,1111),gain=(.96,1,1.12))
 paint('column',(3,2,138,99),gain=(1.015,1.085,1.12),light=lambda x,y:1.02-.24*np.exp(-y*11)-.15*np.exp((y-1)*12)-.1*x)
 paint('vault',(0,0,418,417),gain=(.82,.765,.915),light=lambda x,y:.78+.23*(2*x-1)**2-.14*y+.07*np.cos(4*y))
 # Plush runner, muted metal inlay. Use the unbordered center on the crown.
 y,x=np.mgrid[0:118,0:182];e=np.minimum(x,181-x)
 base=sample(s,849+(x%39),530+((y+x//14)%48))*[.742,.68,.81]
 base=base*(.96+.084*np.cos(x/16)-.17*np.exp(-e/12))[...,None]
 border=np.maximum(np.exp(-((e-6)/2.8)**4),.64*np.exp(-((e-12)/1.3)**4))[...,None]
 patch(out,'velvet',base*(1-border)+border*sample(s,635+y,1043+e*3))
 y,x=np.mgrid[0:174,0:22];u=x/21;v=1-y/173
 rachis=.45+.4*v**3-.06*np.sin(5*v)
 side=(u-rachis)
 rib=(v-abs(side)*.164)% .092
 val=.75+.14*np.cos(side*7)+.34*(rib/.092)-.33*np.exp(-(rib/.009)**2)
 val=np.where(v<.25,.98+.23*np.cos(u*6),val)
 val+=.44*np.exp(-((side+.042)/.071)**2)-.42*np.exp(-((side-.055)/.055)**2)
 rad=np.hypot((u-.49)*2.4,(v-.103)*13)
 val=np.where(rad<.98,.92+.38*np.sin(10*rad)+.16*np.cos(6*u),val)
 patch(out,'jamb',val[...,None]*[173,112,60])
 paint('riser',(0,417,418,548),gain=(1.005,1.02,1.06),light=lambda x,y:.99-.27*np.exp(-y*9)-.23*y**4)
 return np.clip(out,0,255).astype('uint8')
if __name__=='__main__':
 from PIL import Image
 Image.fromarray(palette(lambda p:np.array(Image.open(p)))).save('tmp/base.png')
