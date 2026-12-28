from core import *
def stripe(m,a,b,key,start,stop,u=.0,v=1):
 m.face([*a,*reversed(b)],key,[(u,start),(v,start),(v,stop),(u,stop)])
def pew(m):
 # Continuous seat, book rail and sloping back profile. Tenons terminate at the cheeks.
 back=[(-.232,.422),(-.249,.45),(-.244,.478),(-.222,.493),(.14,.486),(.182,.521),(.26,.92),(.243,.939),(.245,.982),(.264,1.003),(.312,1.003),(.331,.985),(.332,.947),(.313,.924),(.224,.47),(.197,.423),(-.045,.408),(-.056,.197),(-.075,.176),(-.127,.176),(-.142,.197),(-.142,.405),(-.215,.407)]
 finish=[('oak',.88,.74),('oak',.74,.31),('oak',.28,.015),('walnut',.964,.02),('walnut',.96,.83),('tracery',1,0),('walnut',.85,.46),('oak',.88,.14),('oak',.14,.01),('oak',.12,.6),('oak',.02,.18),('oak',.18,.81),('walnut',.46,.91),('tracery',0,1),('walnut',.85,1),('walnut',.64,.92),('walnut',.03,.83),('oak',.84,.96),('walnut',.7,.68),('oak',.98,.84),('walnut',.84,.06),('walnut',.65,.93),('oak',1,.91)]
 def section(i):
  return [(i*.178,y,z) for y,z in back]
 for i in range(-5,5,2):
  for j,(key,t,b) in enumerate(finish):
   k=(j+1)%len(back);v=section(i);w=section(i+2)
   a,d=(0,1) if key=='tracery' else ((i+5)/10,(i+7)/10)
   stripe(m,[v[j],w[j]],[v[k],w[k]],key,t,b,a,d)
 # ogee cheek, rolled arm and two feet
 shape=[(-.293,0),(-.299,.057),(-.274,.103),(-.254,.139),(-.251,.265),(-.278,.411),(-.299,.54),(-.275,.616),(-.222,.654),(-.162,.656),(-.064,.68),(.025,.723),(.101,.797),(.158,.89),(.212,1.018),(.242,1.067),(.30,1.097),(.355,1.081),(.398,1.03),(.376,.914),(.33,.69),(.307,.434),(.31,.178),(.333,.114),(.355,.071),(.355,0),(.151,0),(.117,.043),(.076,.066),(-.031,.078),(-.086,.054),(-.114,0)]
 for side in [-1,1]:
  def outline(x,q):return [(side*x,.04+(y-.04)*q,.53+(z-.53)*q) for y,z in shape]
  a=outline(.89,.987);b=outline(.906,1);c=outline(.958,1);d=outline(.98,.936);e=outline(.98,.876)
  m.cap(a,'walnut',[section(5*side)],axes=(1,2),fn=lambda p:(.05+p[2]*.81,.53-p[1]*1.1))
  for f,g,key,t,h in [(a,c,'oak',.28,.85),(c,d,'oak',.02,.23),(d,e,'walnut',.48,.96)]:
   m.band(f,g,key,t,h,4)
  # Extend the grain above the flame tablet into the finial.
  def crest(p):
   x,y,z=p
   return (.5+(y-.017)*1.61,max(.011,.10-.08*z,.99-z*1.35))
  m.cap(e,'crest',axes=(1,2),fn=lambda p:(min(.998,max(.002,crest(p)[0])),crest(p)[1]))
def stone(m):
 # The leaning tablet has a chiselled outer rim and a sunken field.
 line=[(-.408,0),(-.434,.265),(-.446,.49),(-.467,.58),(-.453,.61),(-.466,.647),(-.41,.782),(-.354,.858),(-.267,.925),(-.095,.979),(-.012,1),(.105,.972),(.2,.948),(.252,.911),(.312,.897),(.408,.796),(.464,.681),(.47,.6),(.428,.522),(.413,.269),(.397,0)]
 def outline(y,s,h,base=0):
  return [(x*s-z*.044,y+z*.071,.142+base+z*h) for x,z in line]
 a=outline(-.128,.734,.907,.102);b=outline(-.167,.822,.997,.058)
 c=outline(-.159,.917,1.082,.013);d=outline(-.119,1,1.15)
 e=outline(.091,.99,1.135);f=outline(.135,.889,1.072,.022);g=outline(.135,.805,.993,.053)
 for row,lower,key,lo,hi in [(a,b,'under',.03,.99),(b,c,'shale',.12,.35),(c,d,'brick',.014,.31),(d,e,'shale',.34,.65),(e,f,'brick',.04,.27),(f,g,'steps',.48,.61)]:
  m.band(row,lower,key,lo,hi,4,closed=False)
 m.cap(a,'grave',axes=(0,2))
 m.cap(g,'shale',axes=(0,2),rect=(.024,.01,.972,.99))
 # Close the rebates at the sill, except for the actual socket.
 plugs=[]
 for u,v in [(a,b),(b,c),(c,d),(e,f),(f,g)]:
  stripe(m,[u[0],u[-1]],[v[0],v[-1]],'steps',.81,.21)
 plugs=[d[0],d[-1],e[-1],e[0]]
 top=box(.548,.248,.142,.099)
 bevel=box(.595,.299,.099,.13)
 foot=box(.592,.299,-.012,.127)
 m.cap(top,'slab',[plugs])
 m.band(top,bevel,'brick',.015,.23,2)
 for i in range(8):
  j=(i+1)%8
  if i not in (1,3,7):
   stripe(m,[bevel[i],bevel[j]],[foot[i],foot[j]],'steps',.22,.95)
   continue
  # Moss cushions growing out of individual corner facets
  m.part='soft'
  A,B=bevel[i],bevel[j]
  cx,cy,sx,sy=[(.621,.214,.178,.13),(-.57,-.276,.188,.205),(.521,-.294,.153,.163)][[3,7,1].index(i)]
  angle=atan2(A[0]-B[0],B[1]-A[1])
  n=16
  def sweep(r,z,k):
   Q=[]
   for j in range(n+1):
    t=j/n
    a=angle+pi*.92*(t-.5)
    w=r*(1+.07*sin(t*25+i)+.08*sin(t*12+i*.38))
    Q.append((cx+cos(a)*sx*w,cy+sin(a)*sy*w,z+.012*cos(17*t+i)+.009*cos(26*t)-k*(2*t-1)**6))
   return Q
  a=sweep(.41,.1,.032);b=sweep(.77,.073,.024);c=sweep(1,.012,.011);d=sweep(.94,-.039,.0)
  m.cap([A,*a,B],'fern',rect=(.22,.25,.74,.73))
  for u,v,lo,hi in [(a,b,.28,.59),(b,c,.59,.825),(c,d,.825,.978)]:
   m.band(u,v,'fern',lo,hi,2,.075,.95,closed=False)
  for x,y,t in [(A,foot[i],0),(B,foot[(i+1)%8],-1)]:
   m.face([x,a[t],b[t]],'fern',[(.28,.18),(.61,.28),(.58,.59)])
   m.face([x,b[t],c[t],y],'fern',[(.28,.18),(.58,.59),(.61,.825),(.2,.958)])
   m.face([y,c[t],d[t]],'fern',[(.2,.958),(.61,.825),(.61,.978)])
  m.cap([foot[i],*d,foot[(i+1)%8]],'under')
  m.part='hard'
 m.cap(foot)
