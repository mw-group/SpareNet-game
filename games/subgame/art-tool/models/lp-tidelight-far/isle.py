from forms import *
def crown(m,p,x,y,z,rx,ry,h,n,seed):
 # asymmetric wind sheared crowns, lobe boundaries continue over the shoulder
 def row(v,r,t):
  res=[]
  for i in range(n):
   a=T*i/n+seed
   wave=.086*sin(a*4+seed)+.141*cos(5*a-seed)+.061*sin(2*a)
   b=a+.044*t*sin(3*a+v*5)
   k=r*(1+t*wave)
   res.append((x-rx*k*sin(b)+.139*(v+.33)*rx,y+ry*k*cos(b)+.062*rx*v,
      z+h*(v+t*(.097*cos(a*4)+.057*sin(a*3+seed)+.10*sin(a)))))
  return res
 L=[row(v,r,t) for v,r,t in [(-.84,.54,.61),(-.49,.914,.91),(-.03,1,1),(.53,.831,.84),(.86,.346,.35)]]
 # anchor the lower ring to the bough
 q=round((-seed/T*n))%n
 A=[(i/5,.006) for i in range(5)]
 k=round((atan2(x-p[0][0],p[0][1]-y)-seed)*n/T)%n
 L=[a[k:]+a[:k] for a in L]
 m.sew(p,L[0],[round(i*n/5) for i in range(5)],'leaf',A,[(i/n,.113) for i in range(n)])
 m.loft(L,'leaf',[.113,.27,.49,.77,.968])
 tip=(x+.144*rx,y+.072*rx,z+h)
 for i in range(n):
  m.face([L[-1][i],L[-1][(i+1)%n],tip],'leaf',[(i/n,.968),((i+1)/n,.968),((i+.5)/n,.999)])
def tree(m,small):
 if small:
  D=[(1.278,.812,.567,.404),(1.221,.819,.925,.208),(1.072,.853,1.45,.156),(1.196,.90,1.945,.193)]
  branches=[[(.841,1.022,2.298,.125),(.547,1.111,2.752,.126)],[(1.62,.948,2.025,.144),(1.938,.941,2.158,.134)]]
  foliage=[(.472,1.11,3.212,.756,.711,.496,12,.17),(2.012,.918,2.665,.764,.667,.44,12,1.62)]
 else:
  D=[(-.599,-.291,.61,.564),(-.571,-.27,1.038,.279),(-.456,-.254,1.761,.219),(-.245,-.305,2.457,.178),(-.324,-.336,3.033,.26)]
  branches=[[(-.843,-.357,3.084,.19),(-1.338,-.379,3.145,.142)],[(.083,-.303,3.454,.17),(.388,-.299,4.132,.159)]]
  foliage=[(-1.445,-.435,3.746,.951,.849,.494,14,.85),(.489,-.283,4.8,1.285,1.148,.7095,16,.427)]
 L=[circ(8,r,z,x,y) for x,y,z,r in D]
 x,y,z,r=D[0]
 L[0]=[(x+(u-x)*(1+.29*sin(3*i)),y+(v-y)*(1+.29*sin(3*i)),w+.055*cos(i*3)) for i,(u,v,w) in enumerate(L[0])]
 m.loft(L,'bark',[.03]+[.21+.55*i/(len(D)-2) for i in range(len(D)-1)])
 for j,(B,F) in enumerate(zip(branches,foliage)):
  s=L[-1][4*j:4*j+5]
  if j:s.append(L[-1][0])
  Lb=[circ(5,r,z,x,y,phase=(T*(-.145) if j==0 else T*.355)) for x,y,z,r in B]
  for k,(cx,cy,cz,r) in enumerate(B):
   angle=(1.09 if (small==bool(j)) else .484)*(-1 if j==0 else 1)*(.43 if k else 1.)
   Lb[k]=[(cx+(a-cx)*cos(angle),b,c-(a-cx)*sin(angle)) for a,b,c in Lb[k]]
  m.loft([s]+Lb,'bark',[.59,.716,.99])
  crown(m,Lb[-1],*F)
 return L[0]
def model():
 m=Shape('soft')
 n=22
 def island(r,h,k):
  P=[]
  for i in range(n):
   a=T*i/n
   f=1+.028*sin(5*a)+.025*sin(a*9+.4)+.012*cos(3*a)
   t=r*f*(1+k*.043*cos(7*a))
   P.append((-t*sin(a),t*.886*cos(a),h+.063*sin(a*4+.86)+.038*cos(7*a)))
  return P
 L=[island(r,h,k) for r,h,k in [(2.87,-1.224,0),(4.018,-.967,0),(4.318,-.601,0),(3.96,-.275,0),(3.159,.002,1),(2.695,.369,1)]]
 for j,a,b in [(0,-4.308,4.304),(1,-3.806,3.793)]:
  A=[p[j] for p in L[2]]
  L=[ [tuple(v*(b/max(A) if v>0 else a/min(A)) if i==j else v for i,v in enumerate(p)) for p in ll] for ll in L]
 m.fan(L[0],(0,0,-1.503),'sand')
 m.loft(L[:5],'sand',[.01,.18,.43,.68,.977],repeat=2)
 m.band(L[4],L[5],'moss',.23,.957,repeat=2)
 openings=[tree(m,False),tree(m,True)]
 # Faceted outcrops set into the edge of the turf
 for j,(x,y,rx,ry,h) in enumerate([(-1.81,.465,.607,.492,.997),(1.648,-.698,.568,.496,1.021),(-.809,-1.464,.513,.378,.745)]):
  P=[]
  for r,z,ox in [(1,.42,0),(.919,.42+(h-.42)*.764,.041),(.57,h,.088)]:
   Lr=circ(7,r*rx,z,x+ox,y,phase=j*3,ry=ry*r)
   P.append([(a+.071*cos(i*16),b+.06*sin(i*17),v+.037*sin(i*4+.26)) for i,(a,b,v) in enumerate(Lr)])
  openings.append(P[0])
  m.loft(P,'rock',[.18,.522,.89])
  m.face(P[-1],'rock',[(u,.795+.179*v) for u,v in arcuv(7)])
 fill(m,[L[-1]]+openings,'grass',lambda a,b,z:(.5+a/6.4,.5+b/5.6))
 return m
