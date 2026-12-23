"""Material trims. All coordinates are in upper-left image space."""
import numpy as np
def grid(stem,left,top,w,h,n,m,p=6):
 for i in range(n*m):
  tile[stem+str(i)]=(left+w*(i%n)+p,top+h*(i//n)+p,w-2*p,h-2*p)
tile={}
grid('ice',0,0,133,700,3,1)
grid('s',400,0,156,100,4,4)
grid('r',400,400,312,300,2,1)
tile.update(peaks=(6,706,434,157),cap=(452,706,298,157),lip=(762,706,256,72),
            drift=(762,790,256,73),crest=(451,875,214,143),wing=(677,875,150,82),
            brass=(839,875,60,62),flag=(911,875,107,92),wood=(677,969,150,49),
            cut=(839,949,60,69),staff=(911,979,107,39))
# Small orthographic transfers reserved for the six distant models
tile.update(Lwall=(6,875,105,79),Lend=(123,875,55,90),Lgate=(190,875,93,89),
            Lfall=(295,875,78,128),Lb=(385,875,54,75),La=(385,962,54,56),
            Lside=(6,966,27,52),Lpost=(45,966,21,52),Ledge=(78,966,33,52),
            Lsnow=(123,977,55,41),Lbevel=(190,976,93,42))
def uv(t,u,v):
 x,y,w,h=tile[t];return ((x+u*w)/1024,(y+v*h)/1024)

def paint():
 from PIL import Image
 from math import pi
 sheet=np.zeros((1024,1024,3),float)+[129,112,107]
 def samples(name):
  return np.array(Image.open('art/'+name+'.png').convert('RGB'),float)
 def prep(key):
  x,y,w,h=tile[key]
  v,u=np.mgrid[:h,:w]
  return (u+.5)/w,(v+.5)/h
 def put(key,col):
  x,y,w,h=tile[key];sheet[y-6:y+h+6,x-6:x+w+6]=np.pad(np.broadcast_to(col,(h,w,3)),((6,6),(6,6),(0,0)),mode='edge')
 def sample(pic,x,y):
  h,w=pic.shape[:2];x,y=np.broadcast_arrays(np.clip(x,0,w-1.01),np.clip(y,0,h-1.01))
  i,j=x.astype(int),y.astype(int); f=(x-i)[...,None];g=(y-j)[...,None]
  return (pic[j,i]*(1-f)+pic[j,i+1]*f)*(1-g)+(pic[j+1,i]*(1-f)+pic[j+1,i+1]*f)*g
 def blend(a,b,f):return a+(np.array(b)-a)*np.clip(f,0,1)[...,None]
 def tone(u,cs):
  return np.stack([np.interp(u,np.linspace(0,1,len(cs)),c) for c in zip(*cs)],axis=-1)
 def fade(t):
  t=np.clip(t,0,1);return t*t*(3-2*t)
 def noise(u,v,k,a=1):
  x=(u+v*.8)*k;y=(v-u*.45)*k*a
  i=np.floor(x);j=np.floor(y)
  def rand(i,j):return ((np.sin(i*21.182+j*43.53+54.14)*5213)%1-.5)*2
  f=fade(x-i);g=fade(y-j)
  return (rand(i,j)*(1-f)+rand(i+1,j)*f)*(1-g)+(rand(i,j+1)*(1-f)+rand(i+1,j+1)*f)*g
 def edge(d,w=.015):return fade(.5-d/w)
 mast=samples('concept')
 rock=samples('crag')
 stones=samples('stone')
 ice=samples('ice')
 peak=samples('peaks')
 # End stones share the same joint tint and have a real full bevel around the outer corner.
 for i in range(16):
  key='s'+str(i);u,v=prep(key)
  ru=i*.31+u
  w=u+.045*noise(ru,v,2)+.014*noise(ru,v,6)+.007*noise(ru,v,15)
  h=v+.05*noise(ru,v,2.5)+.017*noise(ru,v,7)+.008*noise(ru,v,14)
  w+=.045*np.sin(i*17)*(v-.5);h+=.037*np.sin(i*23)*(u-.5)
  b=sample(stones,384*(i%4+np.clip(w,0,1)),256*(i//4+np.clip(h,0,1)))
  c=sample(rock,(u*.44+.55*(i*53%19)/19)*1250,(v*.30+.69*(7*i%17)/17)*1250)
  c=(c-c.mean((0,1)))
  b=b*.72+b.mean(-1)[...,None]*.28+[-6,-6,-9]+c*.37
  b+=np.array([[0,1,4],[-9,-7,-3],[1,1,0],[10,5,3],[-6,-6,-5],[4,5,6],[-6,-5,-4],[-1,0,2]])[i%8]
  b+=np.clip((.36-u)*36-8*v,-12,9)[...,None]
  # chipped bevels and facets
  d=np.minimum.reduce([u*1.55,(1-u)*1.55,v,1-v,w*1.55,(1-w)*1.55,h,1-h])
  b=blend(b,[70,50,52],fade((.053-d)*19)*.80)
  b=blend(b,[64,48,59],.18*np.exp(-np.maximum(0,d)*7))
  if i in [0,2,5,8,11,13,14]:
   q=(u-(.25+.53*(i*23%11)/11))*(1 if i%2 else -1)
   t=q-.22*v+.047*noise(ru,v,6)+.011*noise(ru,v,14)
   l=fade((.39-v+q*.26)*7)*fade((v-.03)*21)
   b+=((edge(abs(t+.018)-.008)*22-edge(abs(t)-.009)*42)*l)[...,None]
  # Soft mineral flecks and warm deposits, kept in small groups beside chipped edges.
  patches=noise(ru,v,4.7)+.32*noise(ru,v,12)+.2*noise(ru,v,18)
  b+=((fade((patches-.62)*3.1)*fade((.28-d)*5)*fade(d*16))[:,:,None]*[18,12,4])
  fleck=noise(ru-.04,v,20)+noise(ru,v,47)*.26
  b+=((fade((fleck-.48)*3)*fade((patches-.11)*5)*fade(d*16))[:,:,None]*[32,25,15])
  if i in (8,9,10,11):
   b=blend(b,[58,47,67],.82*np.exp(-v*4)+.08)
  if i in (12,13):
   b=blend(b,[55,47,61],.67*v**1.8)
   lichen=fade((noise(ru,v,5.5)+.51*noise(ru,v,18)+.2*noise(ru,v,28)-.46-d*2.0)*2.4)
   b=blend(b,tone(fleck+.4,[[85,76,46],[127,102,57],[192,154,79]]),lichen*.74)
  if i in (5,6,14,15):
   # Small deposits of snow caught in the joints. Blue contact under the roll.
   l=[5,6,10,14,15].index(i);a=[.29,.66,.47,.58,.40][l];w=[.29,.28,.41,.33,.39][l]
   t=(u-a)/w
   d=np.minimum.reduce([np.sqrt((t+xx)**2+((v-yy)*k)**2)-radius for xx,yy,k,radius in [(.3,.129,4.7,.57),(-.4,.14,4.1,.46),(-.04,.133,3.84,.61)]])
   d+=noise(ru,v,7)*.081+.08*t
   d=np.minimum(d,np.hypot((t-.23)*2.,(v-.202)*3.7)-.479)
   d=np.minimum(d,np.hypot((t+.61)*1.27,(v-.076)*6.4)-.452)
   d=np.minimum(d,np.hypot((t-.66)*1.77,(v-.09)*5.8)-.46)
   b=blend(b,[43,34,60],np.exp(-np.maximum(0,d)*2)*.87)
   snow=tone(np.clip(v*2.81+.13*t+noise(ru,v,6)*.122+.086*noise(ru,v,12),0,1),[[245,237,223],[255,250,238],[218,224,246],[150,157,204],[113,111,156]])
   b=blend(b,snow,edge(d,.075))
  if i in [3,7,10,13]:b=b*.86+[0,1,9]
  if i in [0,1,4,8]:b=b*1.04+[5,4,0]
  put(key,b)
 for i in range(2):
  key='r'+str(i);u,v=prep(key)
  px=(.03+.94*u) if i==0 else (.88-.81*u)
  py=(.05+.94*v) if i==0 else (.15+.73*v)
  b=sample(rock,px*1251,py*1251)
  if i:b=b*.85+[0,3,13]
  else:b=b*1.03+[2,2,3]
  b+=((.5-u)*22+noise(u,v,3)*8)[...,None]
  b=blend(b,[51,39,60],.8*np.exp(-v*12)+.62*v**6)
  # Transition from the undercut up to a brightly brushed rock shoulder.
  b+=np.exp(-((v-.22)/.1)**2)[...,None]*[13,9,4]
  # Match the panel returns so a wrapped plane keeps a continuous value.
  match=tone(v,[[69,56,72],[148,126,115],[154,134,127],[134,114,106],[104,83,86]])
  b=blend(b,match,fade((.135-np.minimum(u,1-u))/.135))
  put(key,b)
 for i in range(3):
  key='ice'+str(i);u,v=prep(key)
  b=sample(ice,([0,246,504,764][i]+u*[246,258,260,258][i]),v*1533)
  n=noise(i+u,v*3,6)*.025
  e=np.minimum(u,1-u)
  b=blend(b,[28,65,143],(.37+.24*v)*np.exp(-e*8)+.47*np.exp(-v*26))
  b+=np.exp(-((u-.285-n)/.105)**2)[...,None]*[22,19,8]
  b=blend(b,[157,224,239],.54*v**7)
  b=blend(b,tone(v,[[72,155,197],[48,120,195],[31,92,169],[67,134,204]]),fade((.14-e)*7.15)*.78)
  put(key,b)
 u,v=prep('peaks')
 # Rectify the skyline so the same paint can be draped over a range of ridge profiles.
 skyline=(peak[:,:,0]>100).argmax(axis=0)
 tt=np.interp(u*2170,np.arange(len(skyline)),skyline)+6
 b=sample(peak,u*2170,tt+(720-tt)*v)
 b=blend(b,[194,214,241],.035+.74*v**3)
 for k in [0,740,1626,2172]:
  b=blend(b,tone(v,[[228,231,246],[176,197,236],[185,211,242],[193,215,242]]),fade((.044-abs(u-k/2172))/.044))
 put('peaks',b)
 for key in ['cap','lip','drift']:
  u,v=prep(key);a=u*1.61;t=v if key=='cap' else v*.65
  ink=noise(a,t,3)+noise(a,t,7)*.44+noise(a,t,18)*.21+noise(a,t,38)*.11
  if key=='cap':
   b=tone((.25+.26*v+.16*u-.21*ink),[[255,251,239],[249,246,237],[242,242,244],[226,232,247],[219,224,246]])
  else:
   q=v+(ink*.076+.05*np.sin(u*12))*np.sin(np.pi*v)
   cs=[[246,244,240],[253,249,240],[244,244,245],[221,230,250],[192,205,239],[162,168,217],[140,137,188],[110,102,151]]
   if key=='drift':cs=[[238,240,246],[236,241,249],[221,228,243],[200,215,242],[176,191,232],[147,152,205],[124,117,170],[93,85,137]]
   b=tone(q,cs)
  b+=(noise(a,t,24,4)*1.1+noise(a,t,10,4)*1.7)[...,None]
  put(key,b)
 # The sculpted central shield and gilt mouldings, sampled inside the carved silhouettes.
 u,v=prep('crest')
 top=np.interp(u,[0,.09,.19,.35,.51,.67,.8,.91,1],[242,239,218,205,201,204,217,238,242])
 b=sample(mast,394+(u-.5)*(238-v*27),top+(341-top)*v)
 put('crest',b)
 u,v=prep('wing')
 b=sample(mast,138+139*u,237+101*v)
 mortar=tone(v,[[72,52,63],[115,88,81],[142,112,98],[107,85,86]])
 b=blend(b,mortar,fade((.09-u)*14))
 put('wing',b)
 u,v=prep('brass')
 b=sample(mast,85+67*u,259+76*v)
 put('brass',blend(b,tone(v,[[72,52,63],[115,88,81],[142,112,98],[107,85,86]]),fade((.18-np.minimum(u,1-u))/.138)))
 u,v=prep('wood')
 v1=v+.067*np.sin(9*u+3*v)+.042*noise(u,v*.36,6)
 b=tone(v1,[[62,35,34],[140,75,42],[166,93,51],[113,57,38],[72,33,27]])+((np.sin(v1*31)*8)+np.sin(v1*58)*5+noise(u,v,12)*4)[...,None]
 b=blend(b,[46,26,27],np.clip((abs(u-.5)-.36)*4,0,.6))
 put('wood',b)
 u,v=prep('staff')
 put('staff',tone(v,[[78,40,28],[227,163,78],[158,78,43],[97,47,35],[60,29,26]]))
 u,v=prep('cut')
 b=tone(v+.04*noise(u,v,5),[[54,35,39],[137,89,63],[191,134,82],[114,68,41],[71,40,33]])
 put('cut',b)
 u,v=prep('flag')
 b=tone(u,[[118,29,25],[211,50,27],[239,79,34],[174,30,22],[226,59,32],[249,96,43]])
 b+=(noise(u,v,6)*6+noise(u,v,16)*3-v*22)[...,None]
 a=np.arctan2(v-.48,(u-.43)*1.2)
 d=np.hypot((u-.43)*1.2,v-.48)
 star=.095+.075*np.maximum(0,np.cos(8*a))**2+.117*np.maximum(0,np.cos(4*a))**3
 b=blend(b,[255,196,72],edge(d-star)+edge(abs(np.minimum(v,1-v)-.08)-.022)+edge(abs(u-.92)-.018))
 b=blend(b,[255,236,162],edge(d-.072))
 put('flag',b)
 return np.clip(sheet,0,255).astype(np.uint8)

# orthographic transfer bounds (metres)
transfers={
 'Lwall':('wall-long',0,(-3.05,-3.55,3.05,1)),
 'Lend':('wall-end',0,(-1.65,-4.75,1.65,1)),
 'Lgate':('gate',0,(-3.6,-5.9,3.6,1)),
 'Lfall':('fall',0,(-2.96,-9.38,2.96,.6)),
 'Lb':('rock-b',0,(-2.8,-6.2,2.72,1)),
 'La':('rock-a',0,(-1.34,-2.6,1.79,1)),
 'Lside':('wall-end',90,(-.56,-4.75,.56,1)),
 'Lpost':('gate',90,(-.852,-5.90,.852,1)),
 'Ledge':('wall-long',90,(-.55,-3.55,.55,1)),
 'Lbevel':('gate',180,(-3.6,-5.90,3.6,-5.062))}
