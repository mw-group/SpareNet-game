from forms import *
def drop(m,x,y,z,r):
 # Wind stretches the spray thrown by a rising crest
 a,b=circ(5,r,z-.23*r,x-.09*r,y),circ(5,.76*r,z+.53*r,x+.29*r,y)
 m.band(a,b,'spray',.24,.76)
 for P,k,t in [(a,-1,0),(b,1,1)]:
  Q=(x+k*r*.74,y+.19*r,z+k*1.14*r)
  for j in range(5):
   m.face([P[j-1],P[j],Q],'spray',[(j/5,.24+.52*t),((j+1)/5,.24+.52*t),((j+.48)/5,t)])
def model():
 m=Shape('soft')
 n=84
 V=[0,.068,.133,.196,.255,.321,.383,.424,.462,.51,.534,.558,.589,.69,.844,.946]
 L=[]
 def ring(i):
  u=i/n
  base=-14.27+29.90*u
  f=T*(5*u-.24)+.21*sin(23*u)+.077*cos(45*u)
  wave=(cos(f)*.5+.5)**1.36
  tiny=.096*sin(79*u)+.074*cos(138*u+.21)+.058*sin(196*u)
  H=.77+wave*(1.04+.18*cos(12*u))+.129*sin(18*u)+tiny
  off=.109*sin(29*u)+.054*sin(79*u)
  shove=(.775*wave+.087*cos(40*u))*min(1,i/4,(n-i)/4)
  rr=.988+.027*cos(24*u)+.028*sin(71*u)
  e=.033*cos(48*u)
  # front skirt flows into a forward-rolling lip and reclines to the far side
  prof=[
   (1.761,-1.914,0),(.452,-1.711,.02),(-.267,-1.139,.04),
   (-.526,-.567+.072*sin(f),.053),(-.381,-.222+.183*wave,.09),
   (.001,.179+.281*wave,.09),(-.173,H*.692-.179,.28),
   (-.604+off,H-.465,.68),(-.927+off,H-.315,.93),(-.777+off,H-.046,1.10),
   (-.337+off,H+.134,1.136),(.206+off,H+.024,.914),
   (1.074,H*.822-.06,.61),(2.342,.37*H-.055,.29),
   (3.056,-.767,.09),(2.734,-1.582,.02)]
  scale=[.338,.709,.91,.984][min(i,n-i)] if min(i,n-i)<4 else 1
  points=[]
  tip=max(0,1-min(i,n-i)/3.5)**2
  for j,(y,z,k) in enumerate(prof):
   a=T*j/16-.246
   y=y*(1-tip)+(1.109-1.893*sin(a))*tip
   z=z*(1-tip)+(-.256-1.53*cos(a))*tip
   points.append((base+shove*k*scale,1+(y-1)*scale*rr,-.331+(z+.331+e)*scale))
  return points
 L=[ring(i) for i in range(n+1)]
 for i in range(n):
  U=i%(n//2)/(n//2)
  p,q=L[i:i+2];d=1/(n//2)
  for j in range(len(V)):
   k=(j+1)%len(V)
   m.face([p[j],q[j],q[k],p[k]],'wave',rect(U,U+d,V[j],V[k] if k else 1))
 for j in [0,-1]:
  p=L[j]
  tip=((-14.472 if j==0 else 15.821),1.078,-.456)
  for i,a in enumerate(p):
   b=p[(i+1)%len(p)]
   u=0 if j==0 else 1
   def cap(t):
    return V[t] if t<=9 else (1.017-V[t] if t<len(V) else 0.)
   m.face([a,b,tip],'wave',[(u,cap(i)),(u,cap(i+1)),(u*.944+.028,.197)])
 # bursts of foam, kept distinct from the rolling lip
 for i in [3,20,37,54,70]:
  a,b,c=L[i][9]
  drop(m,a-.376,b-.311,c+.33,.187)
  a,b,c=L[i+4][9]
  drop(m,a+.35,b-.257,c+.333,.131)
  a,b,c=L[i+6][9]
  drop(m,a+.161,b-.24,c+.296,.094)
 # surf reaches the same tidal datum and banks as the existing wave
 for j,a,b in [(0,-14.4719,15.8212),(1,-1.03583,3.20584),(2,-2.00342,2.1305)]:
  vals=[p[j] for p in m.v]
  r=(b-a)/(max(vals)-min(vals))
  m.v=[tuple(a+(z-min(vals))*r if k==j else z for k,z in enumerate(p)) for p in m.v]
 return m
