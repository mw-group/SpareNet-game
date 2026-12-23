"""Generate the shared painted material swatches. All computations are in sRGB."""
from PIL import Image,ImageDraw,ImageFilter
import numpy as np
from numpy import pi, sin,cos,exp,sqrt,abs,arctan2,maximum as mx,minimum as mn
from layout import boxes
rng=np.random.default_rng(73)
atlas=Image.new('RGB',(1024,1024))
def rgb(s):
 return np.array(bytes_to_rgb(s) if isinstance(s,str) else s,dtype=np.float32)
def bytes_to_rgb(h): return tuple(bytes.fromhex(h))
def sat(x):return np.clip(x,0.,1.)
def g(x):return exp(-x*x)
def lerp(a,b,x):return rgb(a)+(rgb(b)-rgb(a))*np.asarray(sat(x))[...,None]
def noise(w,h):
 return np.asarray(Image.fromarray(rng.standard_normal((int(max(2,w)),int(max(2,h)))).astype('f').T).resize((W,H),Image.Resampling.BICUBIC))
def field(k,col):
 global W,H,x,y,img,key,X,Y,fleck,brush
 key=k
 _,_,w,h=boxes[k]; W,H=w-12,h-12
 Y,X=np.indices((H,W),dtype='f')+.5; x=X/W;y=Y/H
 img=np.zeros((H,W,3),'f')+rgb(col)
 # soft layers of broken gouache
 fleck=noise(W,H)*1.7+noise(W/2.6,H/2.9)*1.8
 brush=noise(W/5,H/6)*2.3+noise(W/10,H/11)*2.7+noise(W/22,H/21)*3.9
def wash(c,t):
 global img
 img=lerp(img,c,t)
def light(v,c=(1,.84,.58)):
 global img
 img+=np.asarray(v)[...,None]*rgb(c)
def save(amt=1):
 global img
 light(fleck+brush*amt,(1,.94,.84))
 a=np.pad(np.uint8(img.clip(0,255)),((6,6),(6,6),(0,0)),mode='edge')
 atlas.paste(Image.fromarray(a),boxes[key][:2])
def ramp(a,stops):
 global img
 img[:]=rgb(stops[0][1])
 for (p,c),(q,d) in zip(stops,stops[1:]): wash(d,(a-p)/(q-p))
def mask(pts,width=0,blur=0):
 a=Image.new('L',(W*3,H*3)); d=ImageDraw.Draw(a)
 pts=[(round(3*i),round(3*j)) for i,j in pts]
 if width: d.line(pts,fill=255,width=max(1,int(width*3)),joint='curve')
 else: d.polygon(pts,fill=255)
 if blur:a=a.filter(ImageFilter.GaussianBlur(3*blur))
 return np.asarray(a.resize((W,H),Image.Resampling.LANCZOS),dtype='f')/255
def shape(p,c,w=0,t=1,b=0):wash(c,mask(p,w,b)*t)
def line(p,c,w=1,t=1,b=0):shape(p,c,w,t,b)
def off(p,dx=0,dy=0):return [(a+dx,b+dy) for a,b in p]
def coal(cx,cy,r,aspect):
 global Y
 old=Y
 Y=cy+(Y-cy)/aspect
 gem(cx,cy,r)
 Y=old
def gem(cx,cy,r,typ=0):
 a=(X-cx)/r;b=(Y-cy)/r
 d=sqrt(a*a+b*b)
 wash('34182a',.74*g((sqrt((a-.09)**2+(b-.24)**2)-.6)/.68))
 wash('fff1b9',.67*g((d-1.04)*9)*sat(b+.4))
 dark,mid,hi=[('2e1c22','614039','bf8870'),('2b2229','61717a','d0dbd7'),('72391e','cb7640','ffda81'),('651424','bc2e1d','ff9160')][typ]
 wash(lerp(dark,mid,sat(.6-.57*b-.3*a)*sat((1-d)*6)),(1-d)*r+1)
 wash(hi,.8*g((d-.73)*6)*sat(-b-a)*1.4);wash('fffce2',g((a+.31)*5)*g((b+.36)*6))
def seam(p,scale=1,c='512724',lit='ffcb82'):
 s=scale
 line(off(p,0,2*s),lit,2*s,.72,.36*s);line(p,c,2.9*s,.88,.45*s);line(p,c,1*s,.76)
def stitch(p,step=6):
 pts=np.array(p); ds=np.r_[0,np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))]
 u=np.arange(0,ds[-1]-step*.5,step)
 for a in u:
  q=[(np.interp(d,ds,pts[:,0]),np.interp(d,ds,pts[:,1])) for d in [a,a+.53*step]]
  line(off(q,0,1),'592328',1.6,.6);line(q,'ffde94',1.25,.96)
def mail(cx,cy,s,seal=False,wings=False,aspect=1):
 def pts(p): return [(cx+i*s,cy+j*s*aspect) for i,j in p]
 if wings:
  for sign in [-1,1]:
   for i in [2,1,0]:
    p=pts([(sign*a,b+6*i) for a,b in [(15,-7),(27,-10),(44-4*i,-19+i*2),(43-4*i,-12+i*2),(38-4*i,-7+i),(30-4*i,-3+i),(18,1)]])
    shape(off(p,0,s*2),'321c22',t=.8,b=1.1)
    shape(p,lerp('ffefb6','d78642',((Y-cy)/s+9-i*6)/8))
    line(p[:3],'fff4c7',max(1,1.7*s))
 p=pts([(-20,-13),(20,-13),(20,12),(18,14),(-18,14),(-20,12)])
 shape(off(p,0,s*2.3),'381824',t=.8,b=2*s)
 shape(p,lerp('ffedb3','db914b',((Y-cy)/s+8)/20))
 line(p+[p[0]],'8a4730',1.2*s)
 for a in [-1,1]:
  line(pts([(19*a,12),(4*a,0)]),'a5522e',s,.85)
  line(pts([(18*a,12),(3*a,0)]),'ffdb90',s)
 q=pts([(-19.3,-12.5),(19.3,-12.5),(1.6,2),(-1.6,2)])
 shape(off(q,0,2*s),'673125',t=.8,b=1.2*s)
 shape(q,lerp('fff9d8','ffd089',((Y-cy)/s+12)/16))
 line(q[1:]+[q[0]],'fff1c5',1.15*s)
 if seal:
  gem(cx,cy+s,4.9*s,3)
  d=sqrt((X-cx)**2+(Y-cy-s)**2)/s
  wash('ff8f4c',.72*g((d-3)*2))
  shape(pts([(-1.9,.7),(0,2.5),(1.9,.7),(1.3,-.4),(0,.2),(-1.2,-.4)]),'ffbc76')
def grain(t=1,knots=()):
 q=Y+1.52*sin(X/36+Y*.11)+1.12*cos(X/19-Y/21)+.56*cos(X/10+Y/9)+brush*.047
 for a,b in knots:
  u=(X-W*a)/23;v=(Y-H*b)/8;d=sqrt(u*u+v*v)
  q-=4.9*v*g(d*.66)
  light(-34*g((d-.63)*6)-52*g(d*3)+23*g((d-.87)*8))
 light(t*(6*sin(q*.71)+4*cos(q*.37+sin(X/58))+4*sin(q*1.61+sin(X/17))+noise(W/58,H/3)*5))
 for i in range(int(W*H/940)):
  dx=rng.uniform(-30,W);dy=rng.uniform(0,H);l=rng.uniform(28,130)
  z=(X-dx)/l
  light((g((q-dy-1)/.8)*14-g((q-dy)/.9)*26)*g(z*2)*t)
def timber(key,dark=False):
 field(key,'713622')
 ramp(y,[(0,'bf6e3b'),(.05,'edaa61'),(.13,'bd6731'),(.5,'9b4c2a'),(.85,'7b3524'),(.96,'692b25'),(1,'48232a')])
 grain(1,[(.31,.57),(.88,.28)])
 if dark:wash('351929',.32)
 light(10*cos(6*x)-26*g(x*17)-23*g((1-x)*19))
def iron(d):
 return lerp(lerp('2a242e','4b5159',.52+.52*cos(5*d-1.5)), 'afc8c4', .75*g((d-.13)*10)+.31*g((d-.84)*22))
def band(a,b,vert=True,stud=True):
 v=X if vert else Y;d=(v-a)/b
 wash('2b1724',.76*g((d-.5)*1.35))
 wash(iron(d),mn(d,1-d)*b+.5)
 if stud:
  for p in [.24,.76]:
   gem(a+.5*b if vert else p*W,p*H if vert else a+.5*b,min(5,b*.23),1)
for name in ['rail','beam','pole','twig']:
 timber(name,name=='twig')
 if name=='rail':
  for p in [.052,.947]:
   gem(p*W,H*.48,6,1)
   light(-11*g((x-p)*13))
 if name=='beam':
  band(17,24);band(W-45,24)
  for i in [0,1]:
   p=[(i*W+(1-2*i)*a,b) for a,b in [(47,35),(64,24),(80,35),(64,46),(47,35)]]
   seam(p);gem(*p[1][:1],35,4,2)
 if name=='pole':
  for num in [4,13,22]:
   for pos in [num,W-1-num]:
    light(-22*g((X-pos-2.5)*.43)+16*g((X-pos+1)*.52))
  band(41,27);band(W-69,24)
  for center in [90,W-90]:
   for v in [20,60]:
    p=[(center+a,v+b) for a,b in [(0,17),(-11,0),(0,-17),(11,0),(0,17)]]
    seam(p);shape([(center+a,v+b) for a,b in [(0,10),(-6,0),(0,-10),(6,0)]],'e09951')
  wash('412334',.7*g((1-x)*7))
  # The hitch at the top of each flagstaff
  for p in [10.5,16.5,22.5]:
   wash('2a1520',.71*g((X-p-2)*.31))
   wash(lerp('fcbb6c','6c3022',.5+.38*sin((X-p)*.59)-.19*sin(Y*.85+.6*X)),sat(3.44-abs(X-p)))
 save()
field('rope','733322')
q=(X/13+sin(y*2.2-1.25)*.69)%1
ramp(y,[(0,'7b3b29'),(.18,'ffcf7a'),(.46,'df934c'),(.82,'a8542b'),(1,'67312a')])
light(-58*g((q-.12)*8)+23*g((q-.34)*8)+7*sin(q*19));save()
field('iron','382733')
wash(iron(y+sin(x*8)*.022),1);light(noise(9,31)*3.5+13*sin(x*13));save()
field('wall','502b29')
q=(x*5)%1; d=mn(q,1-q)
ramp(y,[(0,'261929'),(.24,'8d4429'),(.38,'b36332'),(.77,'89402a'),(.95,'542124'),(1,'2b1c26')])
light(15*cos(q*3)+5*sin(q*19+sin(9*y))+4*cos(q*39-7*y)+noise(53,4)*6-44*g(d*19)+22*g((q-.072)*22))
for pos in [0,H-25]:band(pos,25,False,False)
for a in [0,W-23]:band(a,23,True,False)
for a in [12,W-12]:
 for b in [13,H/2,H-13]:gem(a,b,6,1)
for i in range(3):
 cx=W/2;cy=H/2
 p=[(cx+a,cy+b) for a,b in [(0,-37),(35,0),(0,37),(-35,0),(0,-37)]]
 if i==0:
  shape(off(p,0,3),'321924',t=.85,b=3);shape(p,'572622');line(p,'db8546',2)
 if i==1:
  p=[(cx+.85*(a-cx),cy+.85*(b-cy)) for a,b in p]
  shape(p,'22605a'); line(p,'102e35',3)
  for s in [1,-1]:
   line([(cx+s*39,cy),(cx+s*75,cy)],'532626',3)
   line([(cx+s*49,cy-1),(cx+s*70,cy-1)],'e68e48',1.5)
   gem(cx+s*80,cy,4,1)
 if i==2:
  shape([(cx+sin(j*pi/4)*(20 if j%2==0 else 6),cy+cos(j*pi/4)*(20 if j%2==0 else 6)) for j in range(8)],'ffdb84')
  gem(cx,cy,5,2)
save()
field('stone','685165')
ramp(y,[(0,'8b7376'),(.17,'ceb5a0'),(.5,'a38c81'),(.85,'6e5e68'),(1,'504359')])
light(noise(7,4)*8+noise(16,7)*5-22*g(y*7)+16*g((y-.23)*13))
for cx,cy,width in [(-1,22,76),(75,22,68),(143,22,90),(-53,72,82),(29,72,84),(113,72,75),(188,72,89)]:
 p=[(cx+i*width,cy+j) for i,j in [(0,-14),(.05,-21),(.43,-23),(.93,-20),(.99,-14),(.98,11),(.94,19),(.1,21),(.01,14),(0,-14)]]
 line(off(p,2,2),'e3c9a3',6,.8,1.4);line(p,'4a3546',5,.86,1.4);line(p,'564050',2)
save(1.5)
field('snow','c9d3e5')
ramp(y,[(0,'fff9ea'),(.26,'fcfaf7'),(.46,'f3f3fa'),(.72,'cdd8ee'),(.94,'a0acd6'),(1,'878cb8')])
light(4*cos(6*x-2)+3*sin(13*x+sin(y*6)),(.97,.79,.4));save(.48)
field('leather','6b2d20')
ramp(y,[(0,'311929'),(.12,'9a4a28'),(.22,'c3753f'),(.54,'994723'),(.91,'6f3022'),(1,'46202a')])
for b in [8,H-8]:stitch([(0,b),(W,b)],8)
save()
field('dial','2d2933')
u=2*x-1;v=2*y-1;r=sqrt(u*u+v*v);a=arctan2(u,-v)
ramp(r,[(0,'ffdf9e'),(.58,'ffefc6'),(.74,'de9151'),(.755,'451d26'),(.8,'211f2a'),(.83,'b8b4a2'),(.88,'646c73'),(.93,'47404c'),(.97,'27232d'),(1,'73757a')])
light(-(u+v)*17)
wash('146158',sat((r-.52)*80)*sat((.68-r)*80)*sat((2.2-abs(a))*44))
wash('ac301e',sat((r-.52)*80)*sat((.68-r)*80)*sat((a-.67)*44)*sat((2.2-a)*44))
for t in np.linspace(-2.22,2.22,13):
 line([(W/2+sin(t)*j,H/2-cos(t)*j) for j in (37,54)],'45212a',3)
for i in [1,-1]:gem(W/2+32*i,H*.76,4,1)
p=[(64,101),(79,77),(100,37),(110,35),(103,60),(86,90),(72,110)]
shape(off(p,2,3),'6c3126',t=.6,b=2);shape(p,'55202a');shape([(80,80),(108,37),(85,87)],'f34322');gem(W/2,H/2,12,1)
save(.62)
field('knob','e08423')
# Light and broad sky reflection across the round handle
ramp(y,[(0,'fff3a0'),(.22,'ffce36'),(.47,'f4920c'),(.66,'d05d0b'),(.86,'a03c0f'),(1,'f79523')])
light(23*cos((x-.36)*2*pi)+14*cos((x-.34)*6*pi))
wash('ffffd3',g((x-.395)*11)*g((y-.29)*7)*1.7+.59*g((x-.76)*32)*g((y-.45)*4)+g((y-.83-.07*cos(6*x))*23)*.44)
save(.58)
field('gold','e89624')
ramp(y,[(0,'93320f'),(.23,'f79510'),(.35,'ffe05c'),(.42,'ffffb6'),(.54,'ffbd21'),(.68,'da6903'),(.84,'a23a0f'),(1,'963211')])
for p in [.13,.8,.88]:
 light(-95*g((x-p)*68)+52*g((x-p+.019)*68))
light(-38*g(x*11)-44*g((x-1)*13)); save(.5)
for k in ['base','body','face']:
 field(k,'f0efef')
 ramp(y,[(0,'998395'),(.09,'c1b8cc'),(.26,'f5ece1'),(.44,'fff9f2'),(.65,'ecebf4'),(.88,'b5c6e4'),(1,'959bc7')])
 sun=cos((x-.4)*pi*2)
 wash('98a6cf',sat(.25-.25*sun)*(.6+.4*sin(y*pi)))
 light(7*sin(4*pi*x+y*3)+sun*6,(1,.83,.53))
 if k=='base':
  wash('65537b',.89*g((x-.38)*11)*g(y*3))
  for a in [.375,.237]:
   p=[(a*W,-8),(.367*W,H*.15)]
   line(off(p,1,3),'4b2631',18,.8,3)
   line(p,'793423',14)
   line(off(p,-4),'d99756',2.4)
   stitch(off(p,4))
  for b in [.27,.53]:
   coal(W*.515,b*H,6.4,1.56)
 if k=='body':
  for b in [.29,.715]:coal(W*.528,H*b,6,2.5)
  wash('973030',.47*g((x-.617)*22)*g((y-.45)*1.77))
  for j in [-1,1]:
   wash('59394d',.5*g((x-(.5+j*.207))*36)*g((y-.44)*6))
  # shoulder belt traced continuously round to the back
  for dx in [0,-W]:
   p=[(dx+W*(.6-.225*t+.009*sin(6*t)),H*t) for t in np.linspace(-.12,1.1,36)] if dx==0 else [(W*(.9+.337*t)+d,H*t) for t in np.linspace(-.12,1.1,36) for d in [dx]]
   for q in ([p] if dx==0 else [p,off(p,W)]):
    line(off(q,3,5),'51344e',17,.82,4)
    line(q,'542027',14);line(off(q,-1),'974528',10);line(off(q,-5),'dc8643',2.8,.95)
    stitch(off(q,3),9)
  wash('653247',.38*g(y*8))
 if k=='face':
  # ember cheeks, coal beads and a dimple beneath the carrot
  for h in [-1,1]:
   dx=x-(.5+h*.104);dy=y-.555
   wash('ff8053',.69*g(dx*21)*g(dy*7))
   wash('f77752',.48*g(dx*32)*g(dy*9))
   for i in [-1,0,1]:
    light(38*g((dx+i*.014)*195)*g((dy+.01-.02*cos(i*3))*76))
   ux=W*(.5+h*.064);vy=H*(.363-.011*h)
   coal(ux,vy,6.25,3.03)
   wash('221928',.86*g((X-ux)/5.5)*g((Y-vy)/14))
   wash('fff2d5',sat(2.2-sqrt((X-ux+1.5)**2+((Y-vy+7)*.37)**2)))
   line([(ux-5,vy-29),(ux-1,vy-33),(ux+5,vy-31)],'603233',2.6,.8,1)
  for i in range(-2,3):coal(W*.5+i*8.8,H*.82-i*i*7.2,2.9,2.35)
  wash('bc5439',.63*g((x-.503)*34)*g((y-.564)*10))
 save(.63)
field('hat','214838')
ramp(y,[(0,'46795f'),(.24,'448069'),(.58,'28584d'),(.83,'193839'),(.94,'101f2a'),(1,'31202a')])
light(12*cos((x-.36)*2*pi)+5*cos(x*36+y*6)+3*sin(x*81+y*2)-21*g((y-.83)*14))
seam([(0,H-15),(W,H-15)],1,'1a2428','82ab6d')
mail(W*.5,H*.503,.74,wings=True,aspect=2.64)
wash('9b3123',sat(3.5-sqrt((X-W*.5)**2+((Y-H*.53)*.41)**2)))
save(1.28)
field('scarf','8e251f')
q=y+.05*sin(4*pi*x+.28)+.033*cos(x*23)
ramp(q,[(0,'711929'),(.22,'e44b29'),(.41,'ae261e'),(.525,'721529'),(.59,'d63920'),(.73,'ff5830'),(.98,'951f25'),(1,'501128')])
light(11*sin(65*x+q*3)+8*cos((x-.4)*pi*2))
for i in range(25):
 p=i/25
 light(7*g(((x-p)*25-.3*y)*6))
save()
field('tail','c13020')
light(27*cos(x*11-3*y)+8*sin(31*x)+13*sin(y*7)-34*g((x-.97)*17)+16*g((x-.11)*17)-24*g(y*5))
wash('631427',.64*g(y*6))
for a,b in [(.68,.707),(.76,.9)]:
 wash(lerp('ffcf60','c47123',x+sin(x*17)/3),sat((y-a)*120)*sat((b-y)*120))
for i in range(5):
 p=[((i+.5)*W/5,H*.826+d) for d in (-7,7)]
 line(p,'ffeb9e',2)
light(-24*(sin(34*x)**4)*sat((y-.87)*13));save()
field('bag','612725')
light(30*sin(x*pi)*sin(y*pi)+8*cos(6*x))
for a in [6,W-6]:seam([(a,0),(a,H)],1.4)
stitch([(9,22),(10,102),(17,109),(101,109),(108,102),(109,22)],7)
p=[(1,-4),(W-1,-4),(W-3,47),(W-12,59),(W/2,71),(11,58),(3,47)]
shape(off(p,1,9),'2b121d',t=.89,b=5)
shape(p,lerp('cd7438','763019',y*1.7+.2*x))
seam(p,1.5);stitch([(9,8),(10,47),(17,54),(58,64),(102,53),(108,47),(109,7)])
p=[(49,47),(69,47),(67,90),(59,97),(51,90),(49,47)]
shape(p,'803620');seam(p);gem(59,58,9,2)
line([(45,74),(73,74)],'36202a',11);line([(45,73),(73,73)],'939998',7);line([(45,70),(73,70)],'f1cf91',2)
save()
field('letter','d29451')
mail(W/2,H/2,3.44,True)
save(.64)
field('nose','e96418')
ramp(x,[(0,'9e331c'),(.28,'ef6011'),(.48,'ff9634'),(.58,'ffad3d'),(.83,'c64612'),(1,'8a281d')])
light(-56*g((y-.97)*9)+26*g((y-.11)*7))
for a,b in [(.3,.74),(.73,.54),(.4,.28),(.64,.85)]:
 light(-52*g((y-b+.058*(x-a))*66)*g((x-a)*7)+33*g((y-b+.058*(x-a)-.023)*60)*g((x-a)*7))
save(.6)
field('straw','d3872b')
u=x-.5;v=y-.5;r=sqrt(u*u+v*v);a=arctan2(u,-v)
q=(a*5/2/pi+.5)%1-.5
light(31*cos(q*7)+17*sin(q*82)+13*cos(q*145)-29*u-39*v-29*g((r-.18)*14)+18*cos(q*6))
wash('78361a',.61*g((q-.1)*83)+.49*g((q+.095)*86)+.5*g((q+.047)*115))
wash('ffe196',.92*g((q-.08)*92)+.68*g((q+.075)*104))
wash('ffd980',.8*g(q*16));wash('973e25',g((abs(q)-.173)*42))
for i in range(5):
 t=i*2*pi/5
 for rr in [.21,.24]:
  line([(W*(.5+sin(t)*rr+cos(t)*d),H*(.5-cos(t)*rr+sin(t)*d)) for d in [-.112,.112]],'863224',4)
  line([(W*(.5+sin(t)*rr+cos(t)*d),H*(.5-cos(t)*rr+sin(t)*d)-1) for d in [-.112,.112]],'ffcd68',1.5)
gem(W*.5,H*.5,19,3)
shape([((.5+sin(j*pi/5)*(.11 if j%2==0 else .05))*W,(.5-cos(j*pi/5)*(.11 if j%2==0 else .05))*H) for j in range(10)],'ffe495')
save()
field('sack','2f5a48')
ramp(y,[(0,'18262f'),(.065,'65936a'),(.126,'336351'),(.2,'14292e'),(.32,'416c4c'),(.48,'548060'),(.74,'2f5f4c'),(.91,'183937'),(1,'14262b')])
q=x+.012*sin(y*9+2)+.009*cos(6*pi*x+y*6)
light(12*cos((x-.36)*pi*2)+(.84+.16*noise(14,12))*(18*sin(q*20*pi)+9*cos(q*40*pi)+8*sin(q*64*pi))*sat(.4+1.6*abs(y-.6)))
light(-33*g((sin(10*pi*q))/.26)*g((y-.28)*7)-25*g((sin(10*pi*q))/.27)*g((y-.09)*18))
light(28*g((y-.071)*44)-24*g((y-.18)*32))
for u in [.25,.75]:
 p=[(u*W+a,H*b) for a,b in [(3,.29),(0,.47),(2,.86),(-4,1)]]
 seam(p,1,'15252b','8ca577');stitch(off(p,4),8)
for cx in [0,W/2,W]:mail(cx,H*.63,1.23,wings=True,aspect=1.15)
r=Y-35-2*sin(x*19)
wash('21151e',.87*g((r-4)*.083))
wash(lerp('fdb650','762d1c',.4+.37*sin(r/4)-.25*sin(x*235+r*.28)),(7.5-abs(r)))
save(1.24)
def twine(p,s):
 line(off(p,2,2),'47151f',10*s,.87,1.6*s);line(p,'83391c',8.7*s);line(off(p,-1,-1),'ebaa58',5.6*s)
 stitch(off(p,-2,-1.5),5.7*s)
for k in ['parcel','gift']:
 field(k,'dea662' if k=='parcel' else 'ad2d20')
 # top panel and folded sides
 for a,b in [(0,85),(97,180)]:
  p=[(4,a+3),(W-4,a+3),(W-4,b-3),(4,b-3),(4,a+3)]
  light((g((Y-a-5)*.095)*37-g((Y-b+2)*.073)*65+g(X/8)*15-g((X-W+2)/8)*41-26*g((X-W*.92)/29)+12*cos(x*5)*sin(y*6)+21*g((X-W*.967)*.36))*sat(Y-a)*sat(b-Y))
  for j in [0,1]:
   c=W*j;d=(1-j*2)*W
   q=[(c,a+3),(c+d*.29,(a+b)*.5),(c,b-3)]
   if a:
    shape(q,'7c351f',t=.185,b=1.5)
    line(off(q,2,1),'fff0bf',3,.47,1)
    line(q,'62221d',2.5,.74,.9)
   else:line(q,'773220',1,.48,1)
  twine([(W*.5,a-1),(W*.5,b+1)],1.14)
 twine([(0,42),(W,42)],1.12)
 for s in [1,-1]:
  twine([(W/2+s*i,42+j) for i,j in [(0,0),(12,-11),(23,-13),(26,-9),(21,-4),(0,0),(12,14),(24,17)]],.84)
 gem(W*.5,42,8,3)
 save(1.25)
colors=['ac2e20','e39a21','256354','efd199']
for i,k in enumerate(['red','yellow','green','cream','rust','honey']):
 field(k,colors[i%4])
 sail=i>3
 u=x+.035*sin(y*6);light(21*cos(u*7-1)+12*sin(u*16+2*y)-25*g((y-.51)*5)*g((x-.08)*3)-26*g(u*9)+22*g((u-.085)*19)-20*g((u-1)*9)+12*cos(3*y))
 light(-32*g(y*16)-21*g((y-1)*13))
 if sail:
  light(18*g((y-.28-.23*x)*4)-13*g((y-.76+.19*x)*5)+7*sin(10*y+5*x))
  for b in [9,H-10]:
   seam([(0,b),(W,b)],1.3,'743220','ffe398');stitch([(1,b+4),(W,b+4)])
  for aa in [.15,.21,.87]:
   wash('ffdf99',sat((.017-abs(x-aa))*W)*.95)
  for j in range(3):
   a=W*.56;b=H*(.28+.22*j)
   p=[(a,b-15),(a+13,b),(a,b+15),(a-13,b)]
   shape(p,'fde5aa');shape([(a+(m-a)*.5,b+(n-b)*.5) for m,n in p],colors[i%4])
 else:
  q=[(7,2),(W*.5,H-18),(W-7,2)]
  line(q,'632120',5,.6);line(q,'ffdb86' if i!=3 else 'c74624',3)
  seam([(0,18),(W,18)],1.3);stitch([(2,13),(W-2,13)])
  for j in [.13,.87]:gem(j*W,8,4,1)
  a=W/2;b=H*.375
  shape([(a+sin(t*pi/4)*(15 if t%2==0 else 5),b+cos(t*pi/4)*(23 if t%2==0 else 7)) for t in range(8)],'ffe7ac' if i!=3 else 'b93421')
 save()
field('slot','585960')
wash(iron(.2+x*.64),1)
for i in [-1,1]:
 for j in [-1,1]:gem(W*(.5+i*.395),H*(.5+j*.38),6,1)
p=[(W*.28,H*.13),(W*.72,H*.13),(W*.72,H*.87),(W*.28,H*.87),(W*.28,H*.13)]
shape(p,'201722');seam(p,2,'2c1e24','9aa5ab')
for i in range(7):
 for a in [.19,.81]:line([(a*W-3,29+i*14),(a*W+4,29+i*14)],'201822',2)
save()
timber('deck')
for h in range(1,4):
 seam([(0,H*h*.25),(W,H*h*.25)],1.5)
wash('401928',.69*g((x-.71)*4.91)*g((y-.5)*2.42)+.51*g((x-.288)*6)*g((y-.6)*2.92))
for i in range(4):
 for a in [.075,.925]:gem(a*W,(i+.51)*H/4,4,1)
save()
atlas.save('tmp/highpass.jpg',quality=97,subsampling=0,optimize=True)
Image.open('tmp/highpass.jpg').resize((512,512),Image.Resampling.LANCZOS).save('tmp/half.png')
