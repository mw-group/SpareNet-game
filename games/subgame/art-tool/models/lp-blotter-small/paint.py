"""Paint a single four-colour-family toy enamel atlas, in sRGB. All masks in local brush coordinates."""
import numpy as np
from numpy import pi,cos,sin,sqrt,exp,abs,arctan2,maximum as mx,minimum as mn
from PIL import Image,ImageDraw
from layout import *
rng=np.random.default_rng(1732)
S=3
atlas=Image.new('RGB',(1024,1024),'#723b30')
def sat(k):return np.clip(k,0,1)
def soft(x):return .5+.5*np.tanh(x)
def g(x,w):return exp(-((x/w)**2))
def d(x,y):return sqrt(x*x+y*y)
def rgb(c):
 if isinstance(c,str):return np.array(list(bytes.fromhex(c)),dtype='f')
 if isinstance(c,tuple):return np.array(c,dtype='f')
 return c
def v(x):return np.asarray(x,dtype='f')[...,None]
def blend(a,b,t):
 t=v(sat(t))
 return rgb(a)*(1-t)+rgb(b)*t
def ramp(x,*colors):
 a=rgb(colors[0][1])
 for (p,_),(q,b) in zip(colors,colors[1:]):
  a=blend(a,b,(x-p)/(q-p))
 return a
def noise(w,h):
 z=rng.normal(size=(h,w)).astype('f')
 return np.asarray(Image.fromarray(z).resize((W,H),Image.Resampling.BICUBIC))
def start(k):
 global W,H,U,V,x,y,r,a,t,col,tag,ns,grain,flecks,ww,hh
 tag=k
 _,_,ww,hh=rect[k]
 W,H=ww*S,hh*S
 U,V=np.meshgrid((np.arange(W,dtype='f')+.5)/W,1-(np.arange(H,dtype='f')+.5)/H)
 x,y=2*U-1,2*V-1
 r,a=d(x,y),arctan2(y,x)
 t=x*pi
 col=np.zeros((H,W,3),'f')
 ns=noise(32,23)*.54+noise(13,11)*.46
 grain=noise(ww,hh)
 flecks=noise(ww//2,hh//2)
def base(c):
 global col
 col[:]=rgb(c)
def wash(c,t):
 global col
 col=blend(col,c,t)
def add(k,c=(1,1,1)):
 global col
 col+=v(k)*rgb(c)
def end(rough=1.5):
 add((ns*1.1+grain*.9+flecks*.42)*rough)
 px,py,w,h=rect[tag]
 img=Image.fromarray(np.uint8(np.clip(col+.5,0,255))).resize((w,h),Image.Resampling.LANCZOS)
 atlas.paste(Image.fromarray(np.pad(np.asarray(img),((pad,pad),(pad,pad),(0,0)),mode='edge')),(px-pad,py-pad))
def seg(x,y,p,q):
 X,Y=x-p[0],y-p[1];dx,dy=q[0]-p[0],q[1]-p[1]
 u=sat((X*dx+Y*dy)/(dx*dx+dy*dy+1e-10))
 return d(X-u*dx,Y-u*dy)
def poly(x,y,pts):
 sign=np.ones_like(x)
 md=1e5
 for p,q in zip(pts,pts[1:]+pts[:1]):
  md=mn(md,seg(x,y,p,q))
  if p[1]!=q[1]:
   sign=np.where(((p[1]>y)!=(q[1]>y)) & (x<(q[0]-p[0])*(y-p[1])/(q[1]-p[1])+p[0]),-sign,sign)
 return md*sign
def emboss(s,fill='e8a340',edge=.025,shade='50232b',power=.82):
 gy,gx=np.gradient(s)
 L=(gy-gx*.66)/(d(gx,gy)+.000001)
 wash(shade,power*(.48*g(s,edge*2.05)+.48*g(s-edge*.28,edge*.68)-.22*g(s,edge)*L))
 wash(fill,soft(-s*6/edge))
 wash('823524',g(s+edge*.48,edge*.41)*sat(-L+.14)*.68)
 wash('fffbd3',g(s+edge*.68,edge*.55)*sat(L+.18))
def dot(x,y,s,metal=False):
 z=d(x,y)/s
 emboss((z-1)*s,ramp(y/s,(-1,'b55d12'),(-.4,'f7a522'),(.4,'ffdc55'),(1,'ffffe2')) if metal else ramp(y/s,(-1,'f7fffc'),(-.45,'8996ad'),(.1,'50556e'),(.5,'dddfea'),(1,'fffee6')),s*.21,'1b1422')
 if not metal:
  wash('191628',soft((.12-seg(x/s,y/s,(-.39,.39),(.39,-.39)))*33))
 wash('ffffff',g(z-.7,.12)*g(y/s-.59,.55))
def scratch(s,ink='ffe9a5',amt=.8):
 k=s+ns*.005+grain*.002
 m=soft((flecks+.55*ns-1.25)*6)
 wash('572936',g(k-.009,.016)*m*.64)
 wash(ink,g(k,.018)*m*amt)
def crest(x,y,teal=True):
 z=d(x,y)
 bars=ramp(y,(-1,'ff9a26'),(0,'e24927'),(.52,'fc6a30'),(1,'ffd985')) if teal else ramp(y,(-1,'e98b21'),(0,'ffce6a'),(.5,'ffecad'))
 for dy,l in [(.36,2.53),(.02,2.21),(-.32,1.91)]:
  emboss(seg(abs(x),y,(.61,dy),(l,dy+.065))-.166,bars,.095)
 emboss(z-1.04,ramp(y,(-1,'da7011'),(.35,'ffcb2d'),(1,'fff5ae')),.12)
 wash(ramp(y,(-1,'078892'),(.22,'175462'),(1,'1f2f47')) if teal else '932637',soft((.81-z)*75))
 bolt=[(-.37,-.64),(.43,.1),(.087,.1),(.32,.636),(-.074,.636),(-.43,-.075),(-.088,-.075)]
 emboss(poly(x,y,bolt),ramp(y,(-.5,'ffab13'),(.45,'ffed6a')),.067)
def glints(t,z=0):
 return 1.0*g(t+.70+z,.104)+.86*g(t-2.55+z,.17)+.39*g(t-1.34+z,.084)+.35*g(t+2.12+z,.14)
def lacquer(t,V,palette):
 h=.34+.22*cos(t+.6)+.15*sin(V*3.4-.38)+.15*V-.24*g(V,.19)+.11*g(V-.08,.04)+.10*g(t+1.66,.32)+.12*g(t-1.54,.35)+.17*g(t+2.96,.64)+.10*g(t-2.8,.59)
 h+=glints(t)*.15+.065*g(t+.69,.4)
 h=blend(h[...,None],(.50+.14*V-.16*g(V,.16))[...,None],g(abs(t)-pi,.426))[...,0]
 return ramp(h,*list(zip([0,.36,.7,.9,1.15],palette)))
coral=['6b2636','a63135','e75138','ff7653','ffb182']
scarlet=['521a32','972136','dc3534','ff604a','ffa374']
jade=['082736','085052','0a8e80','27bea0','80f8d7']
gold=['873817','bc590d','ed9411','ffcc30','fff173']
cream=['90796b','d5bba0','f8e3be','fff2d8','fffdec']
# Clock face. Custom round-ended figures and inlaid hands.
start('dial')
base(ramp(y,(-1,'deb981'),(-.60,'ffefce'),(.48,'fff9e7'),(1,'d9bda5')))
wash('95634f',.3*g(r-.86,.09))
wash('54202a',.54*g(r-.86,.037))
wash('fff7da',.23*g(x+y*.63+.37,.21))
def nums(s,X,Y,size):
 paths={'1':[(.18,.75),(.5,1),(.5,0)],'2':[(.04,.81),(.14,.95),(.3,1),(.51,.97),(.61,.82),(.58,.64),(.03,.018),(.63,.018)],'3':[(0,.9),(.21,1),(.46,.98),(.59,.83),(.58,.68),(.33,.52),(.55,.43),(.63,.24),(.55,.08),(.33,0),(.1,.03),(0,.1)],'4':[(.5,0),(.5,1),(0,.32),(.68,.32)],'5':[(.57,1),(.09,1),(.035,.56),(.35,.61),(.56,.51),(.62,.28),(.52,.08),(.3,0),(.1,.03),(0,.11)],'7':[(0,1),(.63,1),(.18,0)]}
 def oval(cx,cy,w,h):return [(cx+w*cos(i*pi/8),cy+h*sin(i*pi/8)) for i in range(17)]
 paths['0']=oval(.32,.5,.31,.5)
 paths['6']=[(.48,1),(.23,.83),(.07,.61),(.02,.33)]+oval(.32,.29,-.3,.29)
 paths['8']=oval(.32,.74,.264,.26)+[(.32,.48)]
 paths['9']=[(.64-p,.999-q) for p,q in paths['6']]
 mask=Image.new('L',(W,H)); draw=ImageDraw.Draw(mask);th=round(size*W*.126)
 for i,num in enumerate(s):
  for path in ([oval(.32,.74,.264,.26),oval(.32,.26,.31,.26)] if num=='8' else [paths[num]]):
   pts=[(round((1+X+size*(u-.32+(i-(len(s)-1)*.5)*.92))*W/2),round((1-Y-size*(v-.5))*H/2)) for u,v in path]
   draw.line(pts,fill=255,width=th,joint='curve')
   for xx,yy in pts:
    h=th//2; draw.ellipse((xx-h,yy-h,xx+h,yy+h),fill=255)
 m=np.asarray(mask)/255
 wash('e2ae74',np.roll(m,3,axis=0))
 wash('1e3246',m)
for i in range(12):
 b=i*pi/6
 nums(str(i or 12),.647*sin(b),.647*cos(b),.144)
wash('985133',soft((.009-abs((a*30/pi+.5)%1-.5)*.08)*500)*soft((.026-abs(r-.778))*400)*.87)
for b,L,wd in ((.82,.496,.054),(-.661,.61,.041)):
 X=x*cos(b)+y*sin(b);Y=y*cos(b)-x*sin(b)
 h=seg(X,Y,(0,-.091),(0,L))-wd+.016*Y
 wash('91502f',np.roll(soft(-h*96),8,axis=0)*.35)
 emboss(h,'1d2c42',.016,'341524')
 wash('98b9c8',g(X+.52*wd,.008)*sat((L-Y)*48)*sat(Y*12)*.73)
dot(x,y,.091,True)
wash('ffecd0',.13*soft((y-.22-.29*x)*44)*g(r-.64,.3))
wash('ffffff',g(r-.754,.02)*g(a-2.26,.24)*.79)
def bezel(back):
 h=.41+.31*sin(a+.3)+.14*sin(3*a-.2)+.45*glints(a)
 paint=ramp(h,(0,'812039'),(.43,'db2d26'),(.84,'fc4e39'),(1.1,'ff8f60'))
 if not back:
  wash('70112c',soft((r-.841)*500))
  wash('ffb765',g(r-.862,.014))
 wash(paint,soft((r-(.883 if not back else .86))*340))
 add(72*g(r-.934,.032)*(.66+.45*sin(a+.3)),(1,.7,.53))
 wash('fff4d8',g(r-.941,.011)*sat(h+.22*sin(a*8)))
 wash('641830',g(r-1.005,.031)*.62)
 scratch(r-.95)
bezel(False)
end(.98)
start('rear')
base(lacquer(x*1.85,V,scarlet))
wash('76132b',.73*g(r-.845,.034))
wash('ff9972',g(r-.805,.021)*.6)
for i in range(3):
 m=seg(x,y,(-.28,.35+.116*i),(.28,.35+.116*i))
 wash('ffb784',g(m-.055,.019)*.79)
 wash('6d1426',soft((.041-m)*124))
for s in [-1,1]:dot(x+s*.664,y,.087)
crest(x*5,y*5,False)
for i in [-1,1]:dot(x+i*.225,y+.43,.109,True)
bezel(True)
end()
start('shell')
base(lacquer(t,V,scarlet))
add(29*sin(a*0+2*pi*U))
for l in [.13,.79]:
 wash('60182b',g(V-l,.024)*.94)
 wash('ffb481',g(V-l+.032,.018))
wash('ffefe4',glints(t)*g(V-.68,.146)*.53)
wash('782031',g(V-.5,.27)*sat(g(U-.165,.06)+g(U-.331,.06)+g(U-.65,.027)+g(U-.84,.026))*.74)
end()
# Metal rolled edges
for name in ['bell','foot','brass','pin']:
 start(name)
 h=.46+.16*cos(t+.52)+.22*cos(t*3+.58)+.16*V+.32*glints(t)+.15*g(t+.66,.35)
 if name=='pin':
  h=.56+.192*cos(t+.52)+.096*sin(t*4)+.18*glints(t)+.12*V
  h-=.38*g(V-.74,.079)+.27*g(V-.32,.051)
  h+=.18*g(V-.22,.049)
  h-=.36*g(V,.067)+.19*g(V-.77,.049)+.094*g(V-.529,.27)
 if name=='bell': h+=.22*g(V-.74,.21)-.28*g(V-.12,.045)-.34*g(V,.049)
 if name=='foot':h-=.36*g(V-1,.21)+.33*g(V,.089)
 if name=='brass':
  h=.48+.24*cos(t*2-.4)+.2*cos(4*t)+.49*glints(t,.41)
  h-=.2*g(V,.19)+.2*g(V-1,.19)
 base(ramp(h,*zip([0,.32,.55,.77,1.07],gold)))
 wash('fff7b7',glints(t,.026)*(.82 if name!='pin' else .56))
 wash('fffee3',g(t+.658,.14)*g(V-.75,.208))
 wash('ffffff',glints(t)*.87*g(V-.58,.24)*g(np.sin(120*V+ns*.6),.46))
 for z in {'pin':[.164,.86],'bell':[.063,.86],'foot':[.14,.87],'brass':[]}[name]:
  wash('8c350f',g(V-z+.046,.022)*.66)
  wash('fffccb',g(V-z,.022)*.75)
  scratch(V-z-.009,amt=.56)
 if name=='bell':
  wash('57293a',soft((V-.89)*138))
  wash('fffdea',g(V-.922,.019))
  wash('a0a2b2',soft((V-.938)*99))
 end(1.8)
start('candy')
base(lacquer(x,V,gold))
add(36*g(r-.80,.091))
wash('fffddd',g(r-.84,.041)*sat(y+.3))
wash('fffde7',g(r-.75,.054)*g(a-2.26,.48))
end()
start('steel')
base(ramp(cos(t*2+.73),(-1,'303147'),(-.66,'585d73'),(-.08,'a5b3c7'),(.55,'dad2bd'),(.71,'fff8d6'),(1,'ffffff')))
wash('4c4258',g(abs(y)-1,.29)*.62)
end()
# Coffee, glaze and cream bands
start('cup')
base(lacquer(t,V,coral))
wash(lacquer(t,V,cream),soft((.146-abs(V-.469))*510))
for b in [.323,.615]:
 wash('82252b',g(V-b+.009,.006)*.84)
 wash('ffeaa3',g(V-b,.0065))
wash('622432',g(V,.062)*.86)
wash('ffad71',g(V-.075,.016)*.39)
wash('fff7cc',g(V-.971,.014)*.91)
wash('ffcca7',g(V-.92,.08)*glints(t,.03))
wash('fff8e2',g(V-.846,.10)*g(t+.66,.045)*.64)
wash('fffbe2',g(t+.97,.047)*g(V-.192,.062)*.58)
for k in [.259,.747]:
 m=d((t-pi*.5)*.46,V-k)
 wash('6f1926',g(m,.163)*.8)
scratch(V-.062)
scratch(V-.968)
crest(t/.269,(V-.465)/.13)
end(2.1)
start('grip')
base(lacquer(t,V,coral))
add(-51*g(abs(y)-1,.194))
wash('fff3c6',g(t+.56,.204)*g(V-.82,.128)*.936)
wash('ffcc9d',g(t-.042,.195)*g(V-.762,.216)*.51)
wash('fff3c6',g(t-.66,.18)*g(V-.19,.122)*.39)
end()
start('brew')
base(ramp(y,(-1,'ae5633'),(-.45,'70301f'),(.27,'491e21'),(.9,'2a111c')))
# crescent of crema
m=r+.006*ns+.003*flecks
wash('2b1020',g(m-.685,.089))
wash('e1954d',g(m-.696,.024)*sat(.72-y*.89+ns*.3))
wash('ffd89b',g(m-.692,.008)*sat(.58-x+y+.25*flecks))
wash('f1b57a',g(r-.632,.021)*g(a-2.3,.66)*.64)
wash('ffcb9a',g(y+.16-.27*x,.063)*g(x+.11,.34)*.126)
for i in range(64):
 b=rng.uniform(0,6.28) if i<28 else rng.uniform(1.8,3.14)
 R=rng.uniform(.58,.68) if i>27 else rng.uniform(.635,.69)
 h=rng.uniform(.005,.028)
 m=d(x-R*cos(b),y-R*sin(b))
 wash('ebb572',soft((h-m)*460))
 wash('58221b',soft((.66*h-m)*460))
 wash('ffefc7',g(m-h,.004)*sat((y-R*sin(b))*115))
wash(ramp(r,(.71,'451626'),(.75,'872930'),(.858,'f06b4f'),(.913,'ff9370'),(.969,'f15b3f'))+v(23*cos(a+1.19)),soft((r-.716)*764))
wash('fff5cf',g(r-.947,.021)*(.63+.31*sin(a+.6)+.23*sin(4*a)))
wash('ffffff',g(r-.94,.031)*g(a-2.3,.36))
scratch(r-.963)
end()
start('basecup')
base(ramp(r,(.16,'983437'),(.53,'812337'),(.7,'722633'),(.747,'d1a675'),(.86,'ffebbe'),(.89,'8f4737'),(1,'ae3e35')))
crest(x*5,y*5,False)
end()
# Shaped earthenware, soil, stems and two alternating leaf patterns
start('pot')
h=.66+.23*cos(t+.48)+.13*V-.33*g(V-.663,.065)-.34*g(V,.16)+.11*g(V-.11,.04)
q=np.sin(t*9.0)+ns*.018
h+=(-.21*g(q,.26)+.08*g(abs(q)-.43,.18)+.077*sin(18*t))*soft((.707-V)*100)
base(ramp(h,(.12,'5a2530'),(.44,'a04a31'),(.76,'db7536'),(1,'f6a456'),(1.18,'ffd47d')))
for k in [.065,.721,.952]:
 wash('6d2d2a',g(V-k+.018,.014)*.63)
 wash('ffde8b',g(V-k,.012)*.9)
 scratch(V-k)
wash('ffe499',glints(t)*g(V-.884,.21)*.54)
end(3.7)
start('soil')
base(ramp(r,(0,'26111b'),(.27,'482024'),(.52,'633221'),(.68,'361a1c'),(.735,'29131d'),(.81,'b35329'),(.89,'f7a052'),(1,'ffc481')))
add((ns*9+flecks*7+6*grain)*sat((.75-r)*48))
for i in range(70):
 b=rng.uniform(-pi,pi);R=rng.uniform(.15,.72);k=rng.uniform(.012,.05)
 h=d(x-R*cos(b),y-R*sin(b))
 wash('b5784e',soft((k-h)*263)*.76)
 wash('331720',soft((k-h)*212)*sat((R*sin(b)-y)*160))
wash('ffebad',g(r-.957,.027))
end(3)
for k in ['leaf','leaf2','under']:
 start(k)
 h=.397+.553*V-.218*x+.124*cos(5*x)+.12*g(abs(x)-.73,.29)
 if k=='leaf2':h+=.17
 if k=='under':h-=.22
 veins=sin((V-.21*abs(x)-.045*x*x)*pi*6+.04*ns)
 h+=(-.066*g(veins,.265)+.046*g(veins+.39,.31))*g(x,.84)
 base(ramp(h,(.04,'0d3632'),(.31,'14603d'),(.55,'348943'),(.79,'71b63a'),(1.02,'b2db4e'),(1.34,'ffef87')))
 wash('274726',g(x-.043,.061)*.71)
 wash('e1f36b',g(x,.053)*.83)
 wash('d7f276',g(veins,.113)*.26*g(x,.666))
 wash('ffffb3',g(x+.036,.018)*.8)
 wash('f8f78b',g(abs(x)-.96,.06)*.73)
 wash('fff9ab',g(x+.596,.105)*g(V-.645,.25)*.638)
 wash('103f33',g(V,.266)*.71)
 end(2.75)
start('stem')
base(ramp(cos(t),(-1,'0b4235'),(0,'2f8036'),(1,'99c744')))
add(-43*g(V,.32))
end()
# Desk lamp
for k in ['shade','base']:
 start(k)
 base(lacquer(t,V,jade))
 wash('003242',g(V-.012,.058))
 wash('b8fff6',glints(t)*g(V-.52,.32)*.39)
 wash('ecfff1',g(t+.68+.137*V,.046)*g(V-.48,.19)*.74)
 wash('e0ffd9',g(V-.124,.019)*.43)
 wash('d6ffec',g(t+.693,.031)*g(V-.435,.166)*.756)
 wash('9fffdc',g(t+1.134,.071)*g(V-.433,.28)*.469)
 wash('7fffe0',g(t-1.17,.19)*g(V-.464,.32)*.288)
 if k=='shade':
  wash('043244',g(V-.69,.036)*.65)
  wash('7dffde',g(V-.646,.021)*.63)
  wash('c3fff1',g(V-.92,.041)*sat(cos(t+.66)))
  wash('12323c',g(V-.992,.05)*.57)
  for i in (-1.84,-1.60,-1.36,-1.12,1.12,1.36,1.60,1.84):
   slit=seg(t*.28,V,(i*.28,.735),(i*.28,.833))
   wash('68dfb4',g(slit-.023,.009)*.779)
   wash('04343c',soft((.017-slit)*372))
  b=.066
 else:
  wash('063140',g(V-.976,.184)*.89)
  wash('8aefcc',g(V-.72,.112)*.535)
  wash('ffefac',g(V-.735,.109)*g(t+.081,1.093)*.46)
  b=.542
 wash('2f2021',g(V-b,.049)*.87)
 wash(lacquer(t,V,gold),soft((.029-abs(V-b))*410))
 wash('fff2ad',g(V-b-.013,.009))
 scratch(V-b-.031)
 end(2.1)
start('light')
base(ramp(r,(0,'fffdec'),(.39,'ffffe7'),(.675,'ffe687'),(.83,'ffba4c'),(.909,'e5731e'),(.934,'a55322'),(.949,'ffee85'),(.977,'fffce8'),(1,'ffc146')))
end(.6)
start('bulb')
base(ramp(V,(0,'fff7bf'),(.2,'fffffd'),(.52,'fffede'),(.78,'fff38a'),(1,'ffa121')))
end(.3)
start('joint')
base(lacquer(x*1.6,V,jade))
wash('80e6b9',g(r-.81,.064))
wash('052732',g(r-.985,.137))
dot(x,y,.53,True)
end()
# Sunken pips, one continuous painted light over the six filleted planes
for i in range(12):
 start('die'+str(i))
 X,Y,N=np.array(faces[i%6],dtype='f')
 p=v(x)*X+v(y)*Y+N
 c=np.clip(p,-.727,.727)
 n=p-c;n/=np.linalg.norm(n,axis=-1)[:,:,None]
 nx,ny,nz=n.transpose(2,0,1)
 px,py,pz=(c+.273*n).transpose(2,0,1)
 Ht=.54+.176*nz-.066*nx-.081*ny+.19*pz-.053*px+.037*np.sin(4.1*py+px*2.1)
 rim=1-n@N
 Ht+=.11*g(pz+.83,.066)+.092*rim+.045*g(rim-.15,.094)
 Ht+=.26*g(rim-.117,.081)*sat(nz*1.1+.49)
 palette=scarlet if i>=6 else ['847681','b8a9a2','f9eacb','fff5db','fffef3']
 base(ramp(Ht,*zip([.04,.36,.6,.86,1.11],palette)))
 wash('fffadb',g(rim-.134,.065)*sat(nz+.45)*(.19+.82*g(px+.45,.43)+.6*g(py-.48,.35)))
 wash('ffffff',g(rim-.12,.07)*g(px+py+.46,.21)*.85)
 k=i%6+1
 dots=[(0,0)] if k%2 else []
 if k>=2:dots+=[(-1,1),(1,-1)]
 if k>=4:dots+=[(1,1),(-1,-1)]
 if k==6:dots+=[(1,0),(-1,0)]
 for sx,sy in dots:
  dx,dy=x-sx*.475,y-sy*.475
  m=d(dx,dy)/(.231 if k==1 else .178)
  az=dy/.18-dx*.21/.18
  wash('7d292c' if i>=6 else '967958',g(m-1.08,.188)*sat(az+.33))
  wash('fff8d6',g(m-1.119,.117)*sat(.13-az))
  wash('361535',soft((1.04-m)*24))
  wash(ramp(az,(-1,'fffdf0'),(.03,'fff0ca'),(.73,'d89264'),(1.14,'872320')) if i>=6 else ramp(az,(-1,'436074'),(-.16,'233850'),(.7,'0d1527')),soft((.956-m)*44))
  wash('ffffff',g(m-.799,.093)*sat(-az)*.59)
 end(1.48)
# Solid-colour glass illusion. A curling core, a silver filament and pools of bounced light
for k in ('glass','glass2'):
 start(k)
 lat=pi*y*.5
 A,B,C=sin(t)*cos(lat),-cos(t)*cos(lat),sin(lat)
 green=k=='glass'
 pal=['053439','076858','17b388','61ebba','d8fff2'] if green else ['142252','124691','247fdb','71c7ff','eaedff']
 h=.42+.12*cos(t*3)*cos(lat)-C*.117+.3*g(C+.69,.178)*cos(t*2-.67)**2-.14*g(C+.95,.17)+.12*g(C-.64,.27)
 base(ramp(h,*zip([0,.29,.52,.74,1],pal)))
 # curved folds
 s=sin(2*t-3.1*C+.31-.37*sin(t*2+.3))*cos(lat)
 u=cos(2*t-3.1*C+.31-.37*sin(t*2+.3))*cos(lat)
 wash(pal[0],g(s-.26,.463)*sat(.74+u)*.83)
 wash(pal[3],g(s+.31,.274)*sat(.56+u))
 wash(pal[4],g(s+.09,.088)*sat(.3+u))
 wash(pal[3],g(s+.054,.022)*sat(.28+u))
 wash(pal[3],g(s+.489,.061)*sat(.33+u)*.9)
 wash('fffdd8',g(s-.39,.062)*sat(-u-.12))
 wash(pal[0],g(C+.89,.074)*.73)
 wash(pal[4],g(C+.82,.029)*.75)
 wash('fffebd',g(C+.643,.115)*cos(t-.61)**10)
 wash('ebffff',g(C-.831,.047)*sat(sin(t*2+.21)*2+.49))
 for off in [-.52,2.53]:
  T=arctan2(sin(t-off),cos(t-off))
  q=d((T+.32*(lat-.68))/.31,(lat-.68)/.182)
  wash('bffeff',g(q,1.59)*.72)
  wash('ffffff',soft((.82-q)*8))
  wash('ffffff',g(T-.47,.094)*g(lat-.467,.097))
  wash('ffffff',g(T+.638,.046)*g(lat-.336,.35)*.78)
  wash(pal[4],g(T-1.88,.054)*g(C-.09,.41))
 wash(pal[0],soft((abs(C)-.903)*31)*.78)
 wash(pal[3],g(C-.80,.19)*.26)
 end(.88)
# Striped extruded vinyl
start('wire')
h=.43+.28*cos(y*pi)+.13*sin(y*pi*3)+.096*sin(U*5*pi)+.086*sin(U*21.33)
base(ramp(h,(0,'132450'),(.29,'1254ab'),(.48,'118de1'),(.74,'52ccff'),(1,'e2ffff')))
wash('e6ffff',g(V-.61,.041)*(.64+.35*cos(U*22)))
wash('b4fff9',g(V-.33,.019)*(.52+.31*sin(U*38)))
wash('052859',g(abs(x)-1,.036)*.94)
wash('f1ffff',g(abs(x)-.949,.015))
end(1.64)
# Resin with a milky raised rim
for k in ('pearl','pink'):
 start(k)
 h=.56+.19*y-.066*x+.042*sin(a*7+r*3.4)*r
 if k=='pearl': h-=.37*g(r-.66,.063)
 h+=.23*g(r-.812,.112)-.33*g(r-1,.054)
 base(ramp(h,(0,'7c2245'),(.26,'bd365b'),(.5,'ec6185'),(.78,'ff92a9'),(1,'ffcede')))
 if k=='pearl':
  wash('fff1cc',g(r-.733,.011)*.84)
  wash('fff4ec',g(r-.818,.026)*sat(sin(a+.41)*1.7+.2))
 if k=='pink':
  wash(ramp(r,(.74,'f582a4'),(.816,'af2950'),(1,'cb3962')),soft((r-.795)*94))
 else: wash('ffedde',g(r-.887,.013)*.72)
 if k=='pearl': wash('fffafa',g(r-.87,.054)*g(a-2.11,.28))
 wash('ffefeb',g(r-.838,.039)*g(a+.78,.14))
 m=d(abs(x)-.215,abs(y)-.215)
 wash('ffd8b8',g(m-.154,.027))
 wash('ab224f',g(m-.132,.021))
 wash('691335',soft((.12-m)*164))
 end(1.89)
# Minted star and knurled rim
for key,pal in [('gold',['733319','b25b0e','ec9313','ffca32','fff685']),('silver',['293148','5c6378','a6b2c4','dee2ee','fffdee']),('copper',['72302d','a64826','d97734','ffb064','ffd8a4'])]:
 start(key)
 def alloy(h):
  return ramp(h,*zip([0,.24,.51,.72,1.03],pal))
 base(alloy(.61+.192*y-.089*x+.091*sin(5*x-4*y)+.08*cos(x*6)))
 wash(pal[0],g(r-.73,.033)*.94)
 wash('ffffda',g(r-.675,.018)*.6)
 wash(alloy(.58+.18*sin(a+.49)+.28*sin(a*4)),soft((r-.759)*250))
 wash('ffffd0',g(r-.84,.031)*sat(.62+sin(a*6)))
 wash(pal[1],g(r-1,.047))
 for s in [-1,1]:
  wash('fffef2',g(r-.84,.094)*g(a-2.3*s,.25)*.96)
  for w in [-1,1]:
   dotr=d(x-s*.398,y-w*.398)
   emboss(dotr-.043,pal[3],.021,pal[1])
 star=(abs(x)**.646+abs(y)**.646)**(1/.646)-.576
 emboss(star,alloy(.77+.28*y+.145*np.sign(x*y)),.063,pal[0])
 wash('ffffe8',g(star+.073,.023)*g(a-2.32,.565))
 scratch(r-.818)
 end(2.29)
 start(key+'rim')
 h=.291+.14*cos(t*2-.19)+.127*sin(t*4)+.41*V+.146*cos(t*17)+.13*g(V-.813,.1)-.46*g(V-1,.082)-.28*g(V,.146)
 base(alloy(h))
 wash('fff8d5',g(V-.828,.045)*.746)
 wash(pal[0],g(V-.061,.12)*.67)
 end()
# Shortbread and chocolate. Break up the surface with three scales of crumb.
for k in ('biscuit','crust'):
 start(k)
 rough=noise(91,83)
 h=.796+.078*y-.07*x+.076*ns+.024*flecks+.043*rough-.03*grain-.42*g(r-1,.159)-.21*g(r-1,.053)+.082*g(r-.764,.11)
 if k=='crust':h-=.28
 base(ramp(h,(.08,'6d2519'),(.34,'ad4918'),(.49,'d5751f'),(.74,'f6aa43'),(.9,'ffce74'),(1.12,'fff2af')))
 # Crumbly fault lines
 near=12
 nex=14
 for px,py in rng.uniform(-1.12,1.12,(52,2)):
  z=d(x+.029*ns+.007*rough-px,y+.026*noise(25,18)+.007*rough-py)
  nex=mn(nex,mx(near,z))
  near=mn(z,near)
 wash('984319',g(nex-near,.009)*sat(.4+ns*.7)*.64)
 wash('fff2a2',g(nex-near-.016,.009)*sat(.58+ns*.7)*.39)
 holes=soft((rough+flecks*.62+ns*.36-1.32)*3)
 wash('ffe795',np.roll(holes,4,axis=0)*.77)
 wash('a64814',holes*.59)
 if k=='biscuit':
  for idx,(i,j,q) in enumerate(chips):
   X=(x-i)/q;Y=(y-j)/q
   b=arctan2(Y,X)
   m=d(X,Y)*(1+.075*sin(b*3+idx)+.047*cos(b*5-idx))+.028*flecks
   wash('853714',g(m-1,.19)*.87)
   wash('672719',np.roll(soft((1.04-m)*9),5,axis=0)*.73)
   wash('ffeb97',g(m-1.18,.098)*sat(Y-.38*X))
   h=.55+.16*Y-.16*X-.28*m+.13*cos(b*4+idx)*m+.16*g(m-.67,.1)*sat(Y-X)
   wash(ramp(h,(0,'351728'),(.32,'562021'),(.58,'823622'),(.77,'aa5734'),(1,'f7b374')),soft((.966-m)*22))
   wash('ffbd87',g(m-.629,.08)*g(b-2.2,.6)*.89)
   wash('ffe1bc',g(X+.33,.13)*g(Y-.46,.097))
 end(3.7)
start("eye")
base(ramp(V,(0,"b03a57"),(.23,"781634"),(.67,"54102e"),(1,"8f2547")))
end()
start("clay")
base(ramp(r,(.14,'a65032'),(.68,'843528'),(.781,'b35c3c'),(.91,'d98452'),(1,'9e4731')))
end(3.8)
start('collar')
base(lacquer(t,1-V,jade))
wash('002434',.83*g(V-1,.16)+.64*g(V-.13,.082))
wash('fff2ae',g(V-.148,.032))
wash('ffbb3c',g(V-.097,.055))
wash('99ffda',g(V-.725,.047)*.55)
wash('94f5de',glints(t)*g(V-.49,.217)*.598)
end()
start('rubber')
base(ramp(r,(.35,'114348'),(.54,'092a34'),(.59,'171324'),(.637,'4d4f61'),(.78,'373345'),(.815,'161522'),(.86,'1a343a'),(.966,'107068')))
for s in [-1,1]:dot(x+s*.377,y,.079)
end()
start('fastener')
base(ramp(y,(-1,'d0730a'),(0,'ffba1a'),(.89,'fff68a')))
wash('fff4bc',g(r-.891,.096))
dot(x,y,.449)
end()
atlas.save('paint.jpg',quality=97,subsampling=0,optimize=True)
