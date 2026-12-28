# A painted trim sheet, in top-down pixel coordinates. A continuous signed
# distance underpainting carries the shading even at the lower mip levels.
import numpy as np,math,json
from PIL import Image
from math import pi
S=3
R=np.random.default_rng(1456)
atlas=np.zeros((1024,1024,3),np.uint8)+90
rect={}
def sat(d): return np.clip(d,0,1)
def bell(d,width):return np.exp(-np.square(d/width))
def dot(a):return a[...,None]
def rgb(c):
 if type(c)==str:return np.array(list(bytes.fromhex(c)),dtype='f')
 return np.asarray(c,dtype='f')
def layer(c,a=1):
 global C
 a=dot(sat(np.asarray(a,dtype='f')))
 C=C*(1-a)+rgb(c)*a
def value(v,t=(1,.83,.64)):
 global C
 C=C+dot(np.asarray(v))*rgb(t)
def noise(w,h):
 a=Image.fromarray(R.standard_normal((h,w)).astype('f'))
 return np.asarray(a.resize((W*S,H*S),Image.Resampling.BICUBIC))
def start(name,left,top,w,h,base='46303b'):
 global C,x,y,u,v,X,Y,W,H,blur,rough,fine,grain,edge,macro
 W=w-10;H=h-10;X=left+5;Y=top+5;rect[name]=(X,Y,W,H)
 u,v=np.meshgrid((np.arange(W*S,dtype='f')+.5)/S,(np.arange(H*S,dtype='f')+.5)/S)
 x=u/W;y=v/H
 C=np.zeros((*x.shape,3),'f')+rgb(base)
 macro=noise(max(3,W//22),max(2,H//24))
 blur=noise(max(3,W//7),max(3,H//7))
 rough=noise(W//2,H//2)
 fine=noise(W,H)
 grain=noise(max(2,W//16),H)
 edge=np.minimum(np.minimum(u,W-u),np.minimum(v,H-v))
def save():
 value(.94*fine+.98*rough)
 b=np.uint8(np.clip(C.reshape(H,S,W,S,3).mean((1,3))+.5,0,255))
 atlas[Y-5:Y+H+5,X-5:X+W+5]=np.pad(b,((5,5),(5,5),(0,0)),mode='edge')
def sdf(x,y,w,h,r):
 a=abs(x)-w+r;b=abs(y)-h+r
 return np.hypot(np.maximum(0,a),np.maximum(0,b))+np.minimum(0,np.maximum(a,b))-r
def ink(d):return sat(.5-d*1.5)
def bevel(d,bright=38,shade=50,s=2,j=.17):
 # Worn edges, light from above left.
 d=d+blur*j+rough*j*.45
 wy,wx=np.gradient(d)
 L=sat((-.8*wy-.47*wx)*S+.28)
 value((bright*L-shade*(1-L))*bell(d+s*.62,s*.6)*ink(d))
 value(-shade*.76*bell(d,.72))
 value(bright*.84*L*bell(d+s*.95,.48)*(1+sat(blur*.7)))
def enamel(d,c,s=2,shadow=1,extra=0):
 if shadow:layer('42172a',bell(d-1,s*1.3)*.65*shadow)
 layer(c,ink(d));value((extra+blur*3+macro*4)*ink(d))
 bevel(d,54,46,s)
def timber(horizontal=True):
 a,b=(u,v) if horizontal else (v,u)
 n1=noise(max(3,W//32),H) if horizontal else noise(W,max(3,H//32))
 n2=noise(max(2,W//42),max(2,H//3)) if horizontal else noise(max(2,W//3),max(2,H//42))
 q=b+.67*np.sin(a*.09+b*.04)+.32*np.sin(a*.22+b*.1)+.68*macro+.2*blur
 z=3*np.sin(q*3.6+np.sin(q*.6))+2.5*np.sin(q*2.1)+4*n1+4.5*n2+3.7*blur+5*macro
 for _ in range(max(2,int(W*H/2100))):
  A=R.uniform(0,W if horizontal else H);B=R.uniform(0,H if horizontal else W)
  r=np.hypot((a-A)/3,q-B)
  z+=(-28*bell(r,1.6)+14*bell(r-2.35,.58)-11*bell(r-3.2,.48))*sat(R.random()+.35)
 return z
def plank(name,X,Y,W,H,col,n=1,hor=True,strength=1,ao=1):
 start(name,X,Y,W,H,col)
 a,b,h,w=(u,v,globals()['H'],globals()['W']) if hor else (v,u,globals()['W'],globals()['H'])
 s=h/n;j=(b+.4*blur+.32*macro+.16*rough)
 T=timber(hor)
 value(T*strength)
 for i in range(n):
  t=j-i*s
  value((R.uniform(-10,10)+10*np.sin(t/s*pi))*sat(t)*sat(s-t))
  value(-44*bell(t,s*.085)-20*bell(t,1.2)+26*bell(t-2,1.)+12*bell(t-s+1.5,.6))
  if n>1 and strength>.8:
   for pos in [7,w-7]:
    d=np.hypot(a-pos,b-(i+.5)*s)-1.55
    layer('5a3030',ink(d)*.82);value(67*bell(d-.55,.58)*sat(b-(i+.5)*s+.1))
 value(-28*bell(h-b,1.6)-33*bell(a,2)-28*bell(w-a,2))
 value(-ao*(47*bell(v,globals()['H']*.17)+24*bell(globals()['H']-v,globals()['H']*.1)+23*bell(u,globals()['W']*.06)+23*bell(globals()['W']-u,globals()['W']*.06)),(1,.99,.85))
 if name in ('porch','flank'):
  U=(x-.5)*(2.79 if name=='porch' else 2.19);Z=1.766-y*1.463
  def shadow(d,r):
   value(-29*bell(np.maximum(0,d),r)-31*bell(d,r*.34),(1,1.1,1.05))
  if name=='porch':
   q=np.hypot(U+.613,np.maximum(Z-1.142,0))-.575
   shadow(q,.069)
  center=.73 if name=='porch' else 0
  shadow(sdf(U-center,Z-1.127,.457,.425,.045),.057)
  shadow(sdf(U-center,Z-.657,.448,.079,.014),.062)
  value(-26*bell(Z-.623,.123)*bell((U-center)/.38,1))
 if name=='counter':
  xi=x*3.144-1.572;yi=(y-.5)*.754
  for d in [np.hypot(xi+.914,yi)-.219]+[sdf(xi+.044-.515*i,yi+.026,.209,.207,.03) for i in range(3)]+[sdf(xi-1.403*i,yi-.164,.078,.078,.012) for i in [-1,1]]:
   value(-48*bell(d,.06)-26*bell(d,.127))
 if name=='boards':
  # Burnished diagonal batten, with a pair of forged rivets
  d=sdf((x+y-1)*.705,(x-y)*.705,.06,.644,.019)*167
  enamel(d,'a85e2b',2.5,1,5*blur+6*macro+6*np.sin(355*(x+y)+macro))
  for f in [.099,.902]:
   enamel(np.hypot(u-(1-f)*globals()['W'],v-f*globals()['H'])-3.6,'684337',1.75)
 save()
def roof(name,X,col):
 start(name,X,0,312,238,col)
 # Curved fish-scale noses, shadow pockets, chipped slips and tile glints
 B=rgb(col)
 sx=W/8;sy=H/4
 val=noise(W,max(3,H//19))*3+noise(W//3,H//13)*3+blur*3+4*macro
 for j in range(4):
  q=(u+.48*blur+.33*rough+macro*.75)
  k=np.clip(np.floor(q/sx).astype(int),0,7)
  offsets=R.uniform(-1.35,1.35,8).astype('f');f=q/sx-k
  dd=np.sin(pi*sat(f))
  Y=sy*(j+1)-4.3+dd*4.45+offsets[k]+.4*blur+.24*rough
  t=(v-Y+sy)/sy
  sep=np.minimum(f,1-f)*sx
  mask=sat(np.minimum((1.3-t)*7,(t+.22)*6))
  if j==0:mask=sat((1.3-t)*7)
  if j==3:mask=sat((t+.22)*6)
  c=R.uniform(-10,11,8).astype('f')[k]+val+dd*18-15
  c+=7*np.cos(2*pi*(f-.18))+10*np.sin(t*2.6)
  c+=-39*bell(sep,1.15)-15*bell(sep,3.4)+19*bell(f-.085,.038)
  c+=-24*bell(t-.95,.035)-64*bell(t-1.01,.042)-39*bell(t-1.03,.185)
  c+=40*bell(t-.886,.018)*(1+sat(blur*1.3))+14*bell(t-.855,.054)+19*bell(t-.95,.009)
  c+=sat(rough+.6*blur-1.1)*bell(t-.88,.044)*43
  c-=48*bell(t,.16)+50*bell(t-.019,.039)
  if j>0:
   mask*=sat(t*47)
  layer(B+dot(c)*rgb((1,.84,.53) if X==0 else (.8,.94,.85)),mask)
 value(-18*bell(v,12)+12*bell(edge-2,1.2))
 save()
def flower(cx,cy,r,petal='fff2c9',count=8):
 a=u-cx;b=v-cy
 d=np.ones_like(u)*999
 for i in range(count):
  theta=(i+.22)*pi*2/count;l=np.cos(theta);m=np.sin(theta)
  d=np.minimum(d,np.hypot((a*l+b*m)/.215,(a*m-b*l-r*.59)/.43)*.23-r*.23)
 enamel(d,petal,r*.068,1.2,8*bell(d+2,2))
 enamel(np.hypot(a,b)-r*.29,'ffae1c',r*.085,1.32,-b*1.6)
 value(82*bell(np.hypot(a+r*.1,b+r*.14),r*.074))
def door(name,X,col):
 start(name,X,0,132,238,col)
 g=timber(False)
 value(g+14*np.sin(x*3)-26*y)
 for i in range(5):
  d=u-W*.2*i+.5*macro+.25*rough
  value(-43*bell(d,1.13)-14*bell(d,3.1)+27*bell(d-2,.81))
 r=np.hypot(u-W*.5,np.minimum((v-75)*W/150,0))
 value(-58*bell(r-W*.5,10)-49*bell(H-v,8))
 # Brass strap and hand forged hinge rings
 for yy in [H-31]:
  d=sdf(u-W/2,v-yy,W/2-3,11,3)
  enamel(d,rgb(col)+12,2,1,9+.7*g)
  for xx in (14,W/2,W-14):
   enamel(np.hypot(u-xx,v-yy)-4.45,'ffb534',1.6)
   value(110*bell(np.hypot(u-xx+1,v-yy+1.9),1.2))
 flower(W/2,66,27)
 d=sdf(u-W+24,v-131,10,19,6)
 enamel(d,'df8327',2.4,1.17,18*np.sin(v*.2))
 for dy in (-13,13):enamel(np.hypot(u-W+24,v-131-dy)-2,'73362a',1,.42)
 enamel(sdf(u-W+35,v-130,19,4.5,4.4),'ffc643',2,1.4)
 save()
roof('terra',0,'de5330')
roof('jade',312,'368989')
door('blue',624,'247b91');door('red',756,'b44e31')
plank('porch',0,238,306,196,'ffe3b3',7,True,.54,1.59)
plank('siding',716,238,188,196,'ffe3b3',7,True,.54,1.40)
plank('flank',888,0,136,154,'f7d8aa',7,True,.54,1.65)
plank('counter',888,154,136,84,'f6c57a',3,True,.83,.38)
plank('boards',306,238,180,196,'b2713e',7,False,1,1)
start('water',486,238,230,196,'55d2d0')
value(macro*5+blur*1.6-28*y,(1.2,.52,.25))
p=edge+macro*1.9+blur*.9
value(-58*bell(p,10)-61*bell(v,36)+33*bell(p-7,1.4)+16*bell(p-14,1.1),(1,.8,.57))
for i in range(48):
 a=R.uniform(4,W-4);b=R.uniform(5,H-5);s=R.uniform(3,26)
 d=np.hypot((u-a)/s,(v-b+macro*1.1+.35*blur)/R.uniform(.48,1.8))
 layer('edffef',sat(1.5-d)*R.uniform(.2,.8))
for a,b,s in [(92,65,29),(175,119,17),(116,126,35)]:
 r=np.hypot((u-a),2.65*(v-b))
 value((bell(r-s,1.6)*95+bell(r-s*.66,1.3)*57)*(1-.5*macro))
for a,b in [(26,93),(132,65),(162,94),(185,153),(99,123),(206,138)]:
 layer('ffffd9',sat(1.4-(abs((u-a)*.142)**.52+abs((v-b)*.1)**.52)))
save()
def window():
 start('glass',904,238,120,196,'ffbd39')
 # separate glowing surfaces behind carved muntins
 value(49*bell((x-.5),.36)*bell(y-.61,.5),(.3,1.28,1.96))
 value(-75*bell(edge,7)-27*bell(v,44),(1,1.46,.82))
 for a,b in [(.67,.2),(.84,.065),(.24,.06)]:
  layer('fffbbe',ink((abs(x+.65*y-a)-b)*120)*.31)
 for a,b in [(.29,.36),(.7,.56),(.57,.69)]:
  layer('fffed9',sat(1.45-(abs((x-a)*21)**.65+abs((y-b)*15)**.65)))
 save()
window()
start('rubble',0,434,296,76,'50343b')
for i in range(6):
 w=W/6
 a=u-(i+.5)*w+2.35*macro+1.35*blur+.24*rough
 b=v-H*.5+1.74*blur+.35*rough
 d=sdf(a,b,w*.5-.65,H*.5-1.5,10)
 layer('ad9082',ink(d))
 value(ink(d)*(R.uniform(-12,15)+4*rough+6*blur+6*macro+10*bell(a,18)))
 bevel(d,40,40,5,.4)
value(-37*bell(v,7)-42*bell(v-H,11))
save()
for i,c in enumerate(['d84427','26777d']):
 start(['rt','jt'][i],0,510+i*50,296,50,c)
 value(32*np.sin(pi*y)-19+macro*6+blur*4-14*bell(edge,1.2))
 for j in range(9):
  d=u-j*W/8+np.sin(y*pi)*2+.31*blur
  value(-62*bell(d,1.1)-22*bell(d,3)+43*bell(d-2,1))
 value(29*bell(y-.39,.075)+25*bell(edge-2,.62))
 save()
for i,(n,col) in enumerate([('beam','ac592c'),('dark','783722'),('honey','e39743'),('birch','efc184')]):
 plank(n,296,434+i*44,282,44,col,1,True,1,.26)
for i,n in enumerate(['rock','lightrock']):
 start(n,578,434+88*i,116,88,['a08c85','e8d1af'][i])
 p=edge+.9*blur+rough*.4
 value(macro*6+blur*5+rough*2-36*y+19-33*bell(p,2)+16*bell(p-4,1.5)+sat(rough+blur-1.7)*17)
 save()
start('brick',694,434,138,176,'67443b')
for j in range(4):
 for i in range(3):
  a=u-(i+.5-.5*(j%2))*W/2+1.38*macro+.85*blur
  b=v-(j+.5)*H/4+1.4*blur+.4*rough
  d=sdf(a,b,W/4-1.2,H/8-.95,6)
  layer('d2ac8e',ink(d));value(ink(d)*(R.uniform(-10,10)+4*rough+7*blur+5*macro))
  bevel(d,44,40,4,.36)
value(-37*bell(v,8)-43*bell(v-H,15))
save()
def cloth():
 value(6*macro+9*np.cos(x*19)+3*noise(W,6)-55*bell(y,.04)-11*bell(y,0.17)-36*bell(edge,1.6)+18*bell(edge-3,1))
 value(19*(np.sin(u*4)+np.sin(v*3))*.12)
def wave(y0,sz,col):
 d=(y-y0)*H+sz*np.sin((x+.07)*pi*2)
 layer(col,sat(d))
def stitch(y0):
 value(37*bell(y-y0,.005)*sat(np.sin(u*.9)*3))
for i in range(2):
 start(['bath','lantern'][i],832+i*96,434,96,176,['237da2','ffb72c'][i])
 if i==0:
  for t,c in [(.76,'93dbdb'),(.79,'1b6896'),(.81,'fff6cf'),(.87,'4ab9bf'),(.93,'1b648a')]:wave(t,5,c)
  for t,w in [(.51,5),(.43,5),(.35,5)]:
   d=np.hypot((x-.5)*W,(y-t)*H)-W*.23
   layer('fff4cc',ink(abs(d)-2.5)*sat((y-t)*200)*sat((.65-y)*100))
  for j in [-1,0,1]:
   layer('ffefc3',ink(abs(x-.5-j*.141+.022*np.sin(y*48))*W-2)*sat((y-.225-abs(j)*.055)*140)*sat((.407-y)*130))
  cloth();stitch(.965);stitch(.077)
 else:
  value(66*bell(x-.5,.44)*bell(y-.5,.37),(.2,1,2))
  value(-58*bell(edge,8)+9*blur)
  for j in [.09,.91,.13,.87]:value(-63*bell(y-j,.008))
  flower(W*.5,H*.5,29,'fff0a7')
 save()
# Striped sailcloth and heavy valance
start('awning',0,610,346,204,'fff1cd')
for j in range(8):
 d=u-j*W/8
 if j%2==0:layer('f05239',sat(d)*sat(W/8-d))
 value(-27*bell(d,2)+15*bell(d-3,.89)*sat(np.sin(v*1.1)*4))
value(15*np.sin(x*8*pi*2-1.5)-27*bell(v-H,12)+16*bell(v-5,2)+macro*4+noise(W,5)*4+3*rough)
stitch(.048);stitch(.943)
save()
start('tin',346,610,284,204,'526477')
value(6*macro+3*blur+5*noise(W,5)+16*np.cos(y*5.4)+9*bell(x+.45*y-.5,.12))
for i in range(7):
 d=u-i*W/6
 value(-39*bell(d+4,3)-28*bell(d-3,2)+53*bell(d,2.3)+30*bell(d-1,.6))
 for j in range(2):
  if i<6:enamel(np.hypot(d-5,v-H*(.039+j*.922))-1.8,'8b969e',1.3)
value(-32*bell(edge,1.2)+27*bell(v-H+3,1.3))
save()
start('apron',630,610,238,112,'fff0c5')
for j in range(6):
 d=u-j*W/6
 if j%2==0:layer('2785a3',sat(d)*sat(W/6-d))
 value(-39*bell(d,1.6)+12*bell(d-2,.81))
value(16*np.sin(x*6*pi*2-1.5)-48*bell(v,17)+15*bell(v-H+5,1)+macro*3+noise(W,5)*4)
stitch(.91)
save()
for i,col in enumerate(['e64532','fff0ce','348da6']):
 start(['scarlet','cream','ocean'][i],630+78*i,722,78 if i<2 else 82,92,col)
 value(7*np.sin(x*16)+3*blur-22*y+7-24*bell(edge,1.4))
 value(35*bell(y-.81,.027)+24*bell(y-.9,.014))
 stitch(.72)
 save()
start('iron',868,610,156,106,'3d4755')
value(36*bell(x-.24,.14)+12*bell(x-.91,.09)+macro*4-29*bell(edge,3)+10*np.sin(pi*y)+24*bell(y-.14,.036))
for j in range(6):
 value(31*bell(np.hypot(u-(j+.5)*W/6,v-14),2.4))
save()
start('steel',868,716,156,48,'678295')
value(51*bell(y-.27,.12)+15*np.sin(y*3.14)-28*bell(edge,2)+4*grain)
save()
start('brass',868,764,156,50,'fa9b24')
value(71*bell(y-.36,.19)+12*macro+4*blur-44*bell(edge,2))
save()
plank('table',0,814,298,130,'dc9046',4,True,1,.18)
plank('pine',0,944,298,80,'f8c780',2,True,.78,.2)
for j,n in enumerate(['post','rim','under','trim','ivory']):
 start(n,298,814+j*42,262,42,['9b5029','e58237','542536','663827','fff5d5'][j])
 if j<4:value(timber()*.9)
 else:value(4*grain)
 if j==0:
  value(-42*bell(x,.17)-45*bell(x-1,.12)+16*bell(y-.25,.2))
  for a in [.16,.86]:
   for k in [-1,0,1]:
    d=u-a*W+k*5+1.4*y
    layer('ca8f4a',ink(abs(d)-2.6))
    value(37*bell(d+1,1)-44*bell(d-2,.9))
 if j==4:value(-38*bell(y-1,.41)-50*bell(x,.05)-43*bell(x-1,.06))
 value(-26*bell(v,1.4)-28*bell(v-H,2)+22*bell(v-2,.94))
 save()
for i,(n,c) in enumerate([('apple','e33931'),('pear','8bbd30'),('lemon','ffaa11'),('leaf','72a627')]):
 start(n,560+i*90,814,90,82,c)
 if i==3:
  value(-48*y+24*bell(x-.5,.24)-18*bell(x-.51,.015)+13*bell(x-.47,.019)+12*np.sin(8*(y*3-abs(x-.5)))*sat(y*2))
 else:
  value(23-76*y**2-42*bell(x-.8,.14)*y+5*blur+23*bell(x-.22,.21))
  layer('fff6ce',.87*ink(np.hypot((x-.22)*1.6,y-.25)*H-5))
  layer('fff6ce',.67*ink(np.hypot(x-.305,y-.33)*H-1.8))
 save()
start('end',920,814,104,82,'efb669')
value(9*blur+5*macro-28*bell(edge,2)-18*np.sin(25*np.hypot(x-.47+.026*blur,y-.45)))
save()
for i,c in enumerate(['ffedc9','fc6633','ffb312']):
 start(['petal','poppy','sun'][i],560+83*i,896,83,82,'528125')
 value(-42*y+12*blur+8*macro)
 flower(W*.5,H*.475,W*.466,c,8)
 save()
start('pot',809,896,108,128,'37455d')
value(36*bell(x-.28,.12)+19*bell(x-.94,.15)+macro*3.5-24*bell(y-1,.27))
for j in [.27,.69,.74]:layer('f7b856',bell(y-j,.018))
layer('ffc87c',ink(abs(y-.48-.095*np.cos(x*pi*16))*H-1.5))
save()
start('tools',917,896,107,128,'573035')
value(timber(False)*.7-14*bell(np.sin(x*pi*6),.22))
enamel(sdf(u-49,v-30,48,6,1.5),'834327',2,1,timber()*.43)
for xx,z,col in [(20,72,'e59f4e'),(46,87,'be6140'),(74,75,'f7b35b')]:
 enamel(sdf(u-xx,v-(z+28)/2,3,(z-28)/2,2),col,1.5)
 enamel(np.hypot(u-xx,v-30)-2.4,'c09b6c',1)
 if xx==20:
  d=sdf(u-xx,v-z-4,9,13,8)
  enamel(d,'698393',2.3,1,16*np.sin(x*32))
 elif xx==46:
  enamel(sdf(u-xx,v-z-4,10,3.7,2),'798998',1.6)
  for a in [-8,0,8]:enamel(sdf(u-xx-a,v-z-10,1.48,6,1),'798998',1,.45)
 else:
  enamel(sdf(u-xx,v-z,12,5,2),'607387',1.8)
value(-48*bell(v,23)-34*bell(edge,9))
save()
start('moss',560,978,249,46,'71883a')
value(12*blur+5*rough+15*macro-36*y);save()
Image.fromarray(atlas).save('tmp/palette.jpg',quality=98,subsampling=0)
json.dump(rect,open('tmp/uv.json','w'))
