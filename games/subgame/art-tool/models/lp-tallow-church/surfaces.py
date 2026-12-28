# Bake trim, inlay and colour ramps to the common UV grid.
from PIL import Image
import numpy as np
from layout import slots
def sample(img,rect,u=None,v=None):
 if u is None:u=X
 if v is None:v=Y
 x,y,r,b=rect
 a=x+(r-x)*np.clip(u,0,1);c=y+(b-y)*np.clip(v,0,1)
 i=a.astype(int);j=c.astype(int);dx=a-i;dy=c-j;i=i[...,0];j=j[...,0]
 return (img[j,i]*(1-dx)+img[j,i+1]*dx)*(1-dy)+(img[j+1,i]*(1-dx)+img[j+1,i+1]*dx)*dy
def g(x,s):return np.exp(-(x/s)**2)
def mix(a,b,f):return a*(1-f)+b*f
def ramp(y,*colors):return np.stack([np.interp(y[...,0],[t for t,c in colors],[c[i] for t,c in colors]) for i in range(3)],axis=-1)
def bake():
 global X,Y
 out=np.zeros((1024,1024,3),np.uint8)
 tiles,trim,wax=[np.array(Image.open(p+'.png').convert('RGB'),float) for p in ('panels','trim','tallow')]
 def stone(u=None,v=None):return sample(tiles,(424,842,827,1248),u,v)
 def moss(u=None,v=None):return sample(tiles,(841,842,1248,1249),u,v)*[.69,.8,1]+[2,6,27]
 def vert(i,j,u=None,v=None):return sample(tiles,(i*418+4,j*418+4,i*418+413,j*418+413),u,v)
 def strip(a,b):return sample(trim,(4,a,1248,b))
 for key,(x,y,r,b) in slots.items():
  w,h=r-x-10,b-y-10
  Y,X=np.meshgrid(np.linspace(0,1,h*3),np.linspace(0,1,w*3),indexing='ij')
  X=X[:,:,None];Y=Y[:,:,None]
  edge=np.minimum(X,1-X)
  shade=(1-.31*g(edge,.085))*(1-.5*g(1-Y,.19)-.35*g(Y,.08))
  D=np.hypot(X-.5,Y-.5)*2
  if key=='wax':
   a=sample(wax,(4,1,1769,884))
   # Ivory rather than saturated lemon. Darken the foot in the socket.
   c=a*[.94,.92,.92]+[11,15,32]+g(Y,.23)*[17,22,33]
   c=c*(1-.22*g(1-Y,.13))*(.96+.045*np.cos(6.283*(X-.36)))
  elif key=='grave':
   base=stone()*[.7,.84,.87]+[3,14,14]
   u=(X-.5)*1.37+.5;v=(Y-.398)*1.55+.5
   f=np.clip(np.minimum(.5-abs(u-.5),.5-abs(v-.5))*10,0,1)
   c=mix(base,vert(1,0,u,v)*[1,1.09,1.16],f)
   c=c*(1-.52*g(Y-1,.22)-.33*g(edge,.17))*(.97+.22*g(Y,.28))
   c=mix(c,moss(),np.clip(10*(Y-.92-.06*np.sin(19*X)-.11*np.sin(5*X)+.002*(stone()[:,:,:1]-145)),0,1))
  elif key=='lid': c=vert(0,1)*[.96,1,1.13]*(.94+.15*g(Y,.29))
  elif key=='bell': c=strip(2,251)*[1.04,1.14,1.15]+[3,5,7]
  elif key=='brass':c=strip(255,497)*[1.08,1.18,1.15]+[3,5,7]
  elif key=='oak':c=strip(502,753)*[1.,1.08,1.18]+[1,3,6]
  elif key=='brick':c=strip(756,1013)*[.79,.88,1.03]*(1-.29*g(Y,.18)-.35*Y**2)
  elif key=='iron':c=strip(1017,1250)*[1.02,1.1,1.2]
  elif key=='pilaster':
   c=stone() * [.78,.89,1.1]*(1-.42*g(1-Y,.11)-.38*g(Y,.14))*(.62+.34*np.sin(X*3.14)+.26*g(X-.14,.076)-.19*g(X-.24,.089))
   c=mix(c,strip(286,423),.67*(g(Y-.092,.009)+g(Y-.91,.009)))
  elif key=='marble':
   light=g(X-.58,.262)*g(Y-.5,.34)
   c=(stone()*[1.07,1.17,1.23]+[8,8,14])*(.86+.145*g(edge,.072))
   c+=light*[71,47,6]
   c*=1-.57*g(X-.58,.158)*g(Y-.50,.087)
  elif key in ('dish','pool'):
   if key=='dish':
    xw=(X-.5)*.6;yw=(.5-Y)*.6
    points=[(0,.018,.087),(-.161,-.026,.061),(.165,-.027,.057),(.016,-.171,.049)]
   else:
    xw=(X-.5)*.581+.676;yw=(.5-Y)*.53-.663
    points=[(.7,-.7,.066),(.514,-.778,.054),(.815,-.518,.057),(.6,-.53,.043),(.823,-.829,.04)]
   c=sample(wax,(19,149,1768,886),.38+.032*np.cos(7*X+3*Y)+.01*np.cos(31*Y),.35+.21*np.sin(4*X+7*Y))*.71+[70,67,83]
   for px,py,rad in points:
    s=np.hypot(xw-px,yw-py)/rad
    c=c*(1-g(s,1.65)*[.38,.57,.68])+g(s-1.58,.12)*[9,8,6]
   c+=g(D-.82,.086)*[12,19,18]
  elif key=='arch':
   c=vert(0,0)*[.92,1,1.13]*(.81+.19*shade-.22*g(Y,.09)-.15*g(1-Y,.1))
  elif key=='cope':
   # Woven orphrey, with a second length of plain cloth on the atlas for the top.
   c=vert(1,1,X,np.clip(Y*1.04,0,.989))*[.95,1.03,1.12]+[5,2,7]
   c=mix(c,vert(1,1,.037+Y*.045,X),np.clip((Y-.951)*200,0,1))
   c*=.8+.18*g(X-.64,.32)+.12*g(Y,.12)
  elif key=='tracery':c=vert(2,1)*[.91,1,1.1]*(.78+.28*shade)+[2,3,8]
  elif key=='crest':c=vert(2,0)*[.94,1,1.1]*(1-.35*Y**3)+[1,2,4]
  elif key=='slab':c=stone()*[.9,1.02,1.15]*(1-.24*g(1-Y,.22)-.13*g(edge,.1))
  elif key=='shale':
   c=(stone(1-X,Y)*[.67,.784,.92]+[0,8,10])*(.94+.16*g(Y,.228)-.4*g(Y-1,.28)-.258*g(edge,.112))
   c=mix(c,moss(),np.clip(12*(Y-.97+.072*np.sin(8*X+1)+.002*(stone()[:,:,:1]-145)),0,1))
  elif key=='fern':c=moss()*np.maximum(.31,1.12-.48*D**2)
  elif key=='steps':c=strip(756,1013)*[.58,.66,.78]*(1-.38*Y**2)+[6,6,11]
  elif key=='cornice':c=strip(756,1013)*[1.18,1.32,1.38]*(1.17-.39*Y**1.6)+[8,8,11]
  elif key=='walnut':c=strip(502,753)*[.84,.93,1.04]*shade+[5,4,9]
  elif key=='basin':
   v=D+.017*np.sin(7*np.arctan2(Y-.5,X-.5))
   c=ramp(v,(0,(60,26,19)),(.12,(132,62,26)),(.29,(222,141,65)),(.5,(255,202,107)),(.69,(195,97,39)),(.81,(250,183,85)),(.94,(255,247,191)),(1,(255,228,156)))
   c+=.15*(stone()-145)+g(v-.47,.023)*g(X-.37,.15)*[12,38,63]
  elif key=='book':c=vert(0,2)*[1.1,1.12,1.08]
  elif key=='fire':
   c=ramp(Y,(0,(255,212,80)),(.29,(255,252,164)),(.54,(255,208,45)),(.83,(255,112,13)),(1,(205,56,22)))+g(X-.5,.21)*g(Y-.61,.29)*[1,116,200]
  elif key=='drop':
   c=ramp(X,(0,(251,204,122)),(.16,(243,169,66)),(.44,(255,212,128)),(.75,(252,184,84)),(.93,(233,144,53)),(1,(184,91,34)))
   c=c*(.68+.30*g(Y-.39,.31))+(g(Y-.34,.079)+g(.78-Y,.05)*.43)*[44,54,73]+g(Y-.36,.11)*g(X-.8,.047)*[68,98,132]
  elif key=='under':c=stone()*[.37,.42,.55]*(1-.36*Y)+[4,6,8]
  elif key=='ruby':
   c=vert(1,1,np.where(abs(X-.5)<.15,.25+.025*np.cos(X*51),X),.09+.018*np.sin(7*Y))*[1,.9,.98]+[0,2,6]
   c*=1-.60*g(Y-.57,.23)*g(X-.52,.54)
  # Three samples per axis, five texels of extrusion at every island edge
  c=c.reshape(h,3,w,3,3).mean((1,3))
  out[y:b,x:r]=np.pad(np.clip(c,0,255).astype(np.uint8),((5,5),(5,5),(0,0)),mode='edge')
 Image.fromarray(out).save('tmp/chapel.jpg',quality=96,subsampling=0)
if __name__=='__main__':bake()
