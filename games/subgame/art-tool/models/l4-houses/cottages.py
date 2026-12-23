def chalet(B):
 w=2.75+.70*B; d=2.35+.30*B
 ridge=7.05+.5*B;R=w+.75;D=d+.70
 chimney=(-1.215-.315*B,.92+.12*B)
 def H(x):return ridge-.58-(ridge-.58-4.13)*abs(x)/R-.095*sin(pi*abs(x)/R)
 # lower corners turn through broad, slightly bellied dressed quoins
 def plinth(z,flare):
  p=[]
  for i in range(4):
   a,b=(w,d) if i%2==0 else (d,w)
   p.extend([loc(i,-a+.43,b,z),loc(i,a-.43,b,z),loc(i,a-.125,b+flare,z),loc(i,a+flare,b-.125,z)])
  return p
 P=plinth(-1.005,.055);Q=plinth(0,.065);L=plinth(2.3,.025)
 band(P,Q,lambda i:None if i==4 and B else 'stone',(0,.05,.9,.95))
 if B:
  stove=oven()
  lower=[P[4],P[5],Q[5],stove[1][-1],stove[0][-1],stove[0][0],stove[1][0],Q[4]]
  poly(lower,'stone',boxproj(lower,(1,2)))
  for s in [-1,1]:
   el=4 if s<0 else 5
   idx=0 if s<0 else -1
   pp=[Q[el]]+[a[idx] for a in stove[1:]]+[loc(1,.16,w,1.837),loc(1,.16,w,2.3),L[el]]
   poly(pp,'plaster',lambda p:(abs(p[1]-.16)/(d-.27),p[2]/2.3),s>0)
 for i in range(4):
  a,b=(w,d) if i%2==0 else (d,w)
  for j in range(3):
   k=4*i+1+j
   face([Q[k],Q[(k+1)%16],L[(k+1)%16],L[k]],'stack',(j/3,.0,(j+1)/3,1))
  for s in [-1,1]:
   holes=[]
   if i==0:
    if s<0:
     u=-1.08-.28*B
     holes.append(fen(i,u,b,1.10,1.53,2.08,'honey' if B else 'door',.175))
    else:holes.append(fen(i,1.13+.30*B,b,1.365,1.91,.99,'berry' if B else 'pine'))
   if not (B and i==1):wall(i,min(0,(a-.43)*s),max(0,(a-.43)*s),b,0,2.3,'plaster',holes,(.01 if s<0 else .99,0,.96 if s<0 else .01,1))
 a=w+.07;b=d+.08
 def shoulder(w,d,c,z):
  p=[]
  for i in range(4):
   r,h=(w,d) if i%2==0 else (d,w)
   p.extend([loc(i,-r+c,h,z),loc(i,r-c,h,z),loc(i,r-.08,h+.025,z),loc(i,r+.025,h-.08,z)])
  return p
 E=shoulder(a,b,.26,2.52)
 loft([L,shoulder(a+.04,b+.04,.26,2.35),E],['dark','wood'])
 T=up(E,4.47)
 for i in range(4):
  r,h=(a,b) if i%2==0 else (b,a)
  for j in range(3):
   k=4*i+1+j
   face([E[k],E[(k+1)%16],T[(k+1)%16],T[k]],'carve' if j==1 else 'wood',[(0,0),(0,1),(1,1),(1,0)])
  if i==2:
   span=min(1.53,r-.27)
   wall(2,-span,span,h,2.52,4.47,'log',[fen(2,0,h,3.55,1.79,1.04,'gold' if not B else 'pine')])
   for s in [-1,1]:
    lo,hi=sorted([span*s,(r-.26)*s])
    wall(2,lo,hi,h,2.52,4.47,'log',uv=(.98,0,.4,1))
  else:
   for s in [-1,1]:
    lo,hi=sorted([0,s*(r-.26)])
    holes=[fen(0,s*(1.30+.33*B),h,3.55,1.79,1.03,('pine' if B else 'berry') if s<0 else 'gold')] if i==0 else []
    wall(i,lo,hi,h,2.52,4.47,'log',holes,(.04,0,.95,1) if s>0 else (.96,0,.02,1))
 # Roof timber follows the same ridge curve on both faces
 X=[-1,-.86,-.68,-.52,-.36,-.24,-.069,0,.069,.24,.36,.52,.68,.86,1]
 Y=[-1,-.85,-.56,-.24,.08,.28,.5,.67,.85,1]
 cx,cy=chimney
 X[3]=(cx-.455)/R;X[5]=(cx+.455)/R;X[4]=cx/R
 if X[5]-X[3]<.02:raise ValueError
 Y[4]=(cy-.48)/D;Y[5]=cy/D;Y[6]=(cy+.48)/D
 def grid(p,q,r,h):
  x=X[p];y=Y[q];corner=abs(x*y)==1
  return (x*(r-.182*corner),y*(h-.176*corner))
 perimeter=[(j,0) for j in range(len(X)-1)]+[(len(X)-1,k) for k in range(len(Y)-1)]+[(j,len(Y)-1) for j in range(len(X)-1,0,-1)]+[(0,k) for k in range(len(Y)-1,0,-1)]
 # close sides and gable triangles to eave
 def inner(j,k):
  x=X[j]*(a-.26) if k in [0,len(Y)-1] else X[j]*a
  y=Y[k]*b
  return (x,y,H(x))
 inside=[inner(j,k) for j,k in perimeter]
 for i in range(4):
  r,h=(a,b) if i%2==0 else (b,a)
  if i%2==0:
   top=[inner(j,0 if i==0 else len(Y)-1) for j in range(len(X))]
   if i:top=top[::-1]
   for s in [0,1]:
    t=top[s*7:s*7+8]
    belt=[loc(i,(-1+s)*(a-.26),b,4.47),loc(i,s*(a-.26),b,4.47)]+t[::-1]
    poly(belt,'log',lambda q:((1-abs(q[0])/(a-.26))*.96,.98*(q[2]-4.47)/(ridge-5.05)))
  else:
   top=[inner(len(X)-1 if i==1 else 0,k) for k in range(1,len(Y)-1)]
   if i==3:top=top[::-1]
   q=[T[(4*i+t)%16] for t in [-3,-2,-1,0,1,2,3,4,5]]
   ex=1 if i==1 else -1
   start=inner(len(X)-1 if i==1 else 0,0 if i==1 else len(Y)-1)
   end=inner(len(X)-1 if i==1 else 0,len(Y)-1 if i==1 else 0)
   # fill the corner returns; a ruled, convex fan to each eave
   face([q[0],q[1],start],'wood',[(0,0),(.5,0),(0,1)])
   face([q[6],q[7],end],'wood',[(0,0),(.5,0),(.5,1)])
   q=q[1:7]
   face([q[0],q[1],start],'wood',[(0,0),(.5,0),(0,1)])
   face([q[1],q[2],top[0],start],'dark')
   face([q[3],q[4],end,top[-1]],'dark')
   face([q[4],q[5],end],'wood',[(0,0),(.5,0),(.5,1)])
   poly(q[2:4]+top[::-1],'dark',lambda v:(.5+.46*ex*v[1]/b,.4+(v[2]-4.47)*4))
 # pitched wood soffit, plum shingles, deep drooping snow
 def snowz(x,y):
  return ridge-(ridge-4.82)*(sqrt(x*x+.11)-sqrt(.11))/(sqrt(R*R+.11)-sqrt(.11))-.15*sin(pi*abs(x)/R)+.017*(y/D)**2+(.037*sin(2.2*y+2*x)+.028*cos(3.1*x-1.4*y))*min(1,abs(x))
 def outer(j,k,stage):
  x,y=grid(j,k,R,D)
  t=(x*1.06+y*.97)
  drop=.16*(.5+.5*cos(4.2*t+.9*sin(3*t)))**2+.05*(.5+.5*sin(6.2*t))**4
  droop=.081*cos(2*t)+.03*sin(7*t)
  if stage<3:
   z=H(x)+[0,.145,.29][stage]+droop*.55
   step=[-.03,.018,.025][stage]
  else:
   lo=H(x)+.268+droop-drop*1.82
   hi=snowz(x,y)+min(1,abs(x)*1.1)*.103*sin(3*t)
   f=[0,.075,.414,.79,1][stage-3];z=lerp(lo,hi,f)
   if stage==3:z=H(x)+.227+droop*.52+.061*cos(4*t)-drop*.28
   if stage==4:z-=.033+(.09 if j in [0,len(X)-1] else .045)*(.5+.5*sin(5*t))
   step=[.063,.168,.226,.149,-.116][stage-3]+.035*sin(3*t)+.021*sin(5*t)
  return (x+step*X[j]*.8,y+step*Y[k]*.67,z)
 last=inside
 for m in [0,1,3,4,5,6,7]:
  p=[outer(j,k,m) for j,k in perimeter]
  t=['dark','carve','shingle','shingle','lip','lip','lip','lip'][m]
  for l,(j,k) in enumerate(perimeter):
   e=(l+1)%len(p)
   u=.02+(l%3)*.32;v=.02+(l//2%2)*.47
   uv=[(0,0,.74,1),(.03,0,.9,1),(u,.14,u+.31,.60),(u,.60,u+.31,.98),(u,.01,u+.31,.21),(u,.21,u+.31,.50),(u,.50,u+.31,.78),(u,.78,u+.31,1)][m]
   face([last[l],last[e],p[e],p[l]],t if m<4 or (j<len(X)//2 or k==0) else 'shadelip',uv)
  last=p
 def toppt(j,k):
  if (j,k) in perimeter:return outer(j,k,7)
  x,y=grid(j,k,R,D)
  return (x,y,snowz(x,y))
 def tri(x):return abs((x%2)-1)
 for j in range(len(X)-1):
  for k in range(len(Y)-1):
   if 3<=j<5 and 4<=k<6:continue
   p=[toppt(j,k),toppt(j+1,k),toppt(j+1,k+1),toppt(j,k+1)]
   uu=tri(j/2);vv=tri(k/2);ss=tri((j+1)/2);tt=tri((k+1)/2)
   face(p,'snow' if j<7 else 'snowblue',(uu,vv,ss,tt))
 foot=[toppt(j,k) for j,k in [(3,4),(4,4),(5,4),(5,5),(5,6),(4,6),(3,6),(3,5)]]
 def pot(w,z):
  p=rect(w,w+.025,z,.10,cx,cy);return p[-1:]+p[:-1]
 toe=[(x,y,snowz(x,y)+.044) for x,y,z in pot(.429,0)]
 rim=ridge+.78
 loft([foot,toe,pot(.344,rim-.24),pot(.465,rim-.19),pot(.47,rim-.05),pot(.41,rim),pot(.29,rim),pot(.235,rim-.27)],['shadelip',('stack',lambda i:((i%2)*.22,0,(i%2)*.22+(.74 if i%2 else .2),1)),'dark','ruby','edge','wood','coal'],'coal')
 # Gable painting seated beneath twin curved fascia
 if B:
  fen(0,0,b+.01,5.24,2.42,1.30,'bread',.085)
 else:
  p=[loc(0,-1.66,b+.044,4.562),loc(0,1.66,b+.044,4.562),loc(0,0,b+.044,5.978)]
  face(p,'sun',[(.04,0),(.96,0),(.5,.82)])
 for i in [0,2]:
  beam(loc(i,-a+.24,b+.112,4.465),loc(i,a-.24,b+.112,4.465),.19,.18,'wood',6)
  plate(i,0,D+.026,ridge-.53,.229,'flower',8,.159,'wood')
 balcony(B,w,d)
 slab(-1.08-.28*B,-d-.40,-.12,1.7,.8,.24,'stack','stone',.13)
 if not B:
  for j in range(3):
   for k in range(4-j):
    yy=-.145+.159*j+k*.322
    beam((w+.012,yy,.16+.279*j),(w+.57+.035*sin(k+j),yy,.16+.279*j),.268,.254,'wood',6,'end')
 else:
  slab(1.43,-d-.312,.769,1.50,.52,.117,'wood','edge',.053,'dark')
  for x in [.98,1.43,1.88]:
   loft([ring(x,-2.979,.131,6,.886,0,1.14),ring(x,-2.979,.137,6,.996,0,1.13),ring(x,-2.979,.083,6,1.07,0,1.12)],['brass','brass'],'bone')
def balcony(B,w,d):
 A=w-.05;D=d+1.12

 # sculpted taper corbels
 for s in [-1,1]:
  x=s*(w-.25)
  profile=[(d+.015,1.37),(d+.14,1.39),(d+.23,1.67),(d+.42,1.96),(d+.73,2.15),(d+1.04,2.21),(d+1.08,2.34),(d+.015,2.34)]
  p=[(x-.105,-a,z) for a,z in profile];q=[(x+.105,-a,z) for a,z in profile]
  band(p,q,'carve',rev=True);cap(p,'wood',False,(1,2));cap(q,'wood',True,(1,2))
 # Continuous wraparound balcony. Deck, shaped rail, carved panels and their
 # draped snow are rings of the same loft. The only separate parts are brackets.
 x=A-.088; y=-D+.017
 path=[(-x,-d-.08,-1,0),(-x,y+.15,-1,0),(-x+.125,y,-.16,-1)]
 for j in range(3):
  q=lerp(-x+.125,x-.125,j/3)
  if j:path.append((q+.081,y,0,-1))
  u=lerp(-x+.125,x-.125,(j+1)/3)
  if j<2:path.append((u-.081,y,0,-1))
 path.extend([(x-.125,y,.16,-1),(x,y+.15,1,0),(x,-d-.08,1,0)])
 # rounded snow lip with a little weight on each post
 def level(w,z,bump=0):
  return [(a+b*w,h+c*w,z+bump*(.5+.5*cos(j*1.4))) for j,(a,h,b,c) in enumerate(path)]
 levels=[level(.104,2.34),level(.12,2.461),level(.081,2.50),level(.074,3.285),level(.117,3.311),level(.122,3.389),level(.154,3.427,.026),level(.073,3.482,.049),level(-.064,3.471,.042),level(-.137,3.407,.03),level(-.102,3.335),level(-.07,3.29),level(-.07,2.5)]
 for i,t in enumerate(['wood','edge','rail','wood','edge','lip','lip','lip','lip','lip','carve','rail']):
  for j in range(len(path)-1):
   mat=t
   if t=='rail':
    if j in (0,8):uv=(0,0,.401,1)
    elif j%2:mat='wood';uv=[(0,0),(0,1),(1,1),(1,0)]
    else:uv=(0,0,1,1)
   elif t=='lip':
    v=[.045,.397,.801,.993,.62,.046]
    uv=(0,v[i-5],.9,v[i-4])
   else:uv=(0,0,1,1)
   face([levels[i][j],levels[i][j+1],levels[i+1][j+1],levels[i+1][j]],mat,uv)
 cap(levels[0],'log',True);cap(levels[-1],'log')
 q=[levels[0][0],levels[-1][0],levels[-1][-1],levels[0][-1]]
 face(q,'dark')
 for j in [0,-1]:
  p=[a[j] for a in levels]
  cap(p,'wood',j==-1,(0,2))
def oven():
 # The kiln backs up to the wall. The seam at x=3.45 is also the
 # boundary of the opening in the house, including over the below-grade skirt.
 x=4.3;y=.16
 def arc(r,z,v,noise=0):
  a=acos(-.85/r)
  return [(3.45,y-v,z)]+[(x+r*cos((i-4)*a/4),y+r*sin((i-4)*a/4),z+noise*cos(4*i)) for i in range(1,8)]+[(3.45,y+v,z)]
 p=[arc(1.23,-.6,.835),arc(1.23,0,.835),arc(1.205,.348,.785),arc(1.157,1.42,.765),arc(1.045,1.49,.623),arc(1.103,1.598,.641,.062),arc(.959,1.837,.434,.036)]
 for j in [2,3]:
  p[j][1]=(x-.603,-1.031,p[j][1][2]);p[j][2]=(x+.603,-1.031,p[j][2][2])
 for j,(a,b) in enumerate(zip(p,p[1:])):
  for i in range(8):
   if j==2 and i==1:
    wall(0,x-.603,x+.603,1.031,.348,1.42,'stone',[fen(0,x,1.031,.904,1.055,.859,'oven',.179)],(.12,.02,.62,.61))
   elif j<4:
    face([a[i],a[i+1],b[i+1],b[i]],'stone',((i%4)*.25,[0,.2,.4,.8][j],(i%4+1)*.25,[.2,.4,.8,1][j]))
   else:
    face([a[i],a[i+1],b[i+1],b[i]],'lip',(0,.02 if j==4 else .43,.63,.43 if j==4 else .86))
 f=ring(x,.29,.343,10,2.10)
 # ten-sided inner flue to nine panel drifts
 for j in range(9):
  i=(j+6)%10
  if j<8:face([p[-1][j],p[-1][j+1],f[(i+1)%10],f[i]],'snow')
  else:
   face([p[-1][-1],p[-1][0],f[5]],'snow',[(0,0),(1,0),(.5,1)])
   face([p[-1][-1],f[5],f[4]],'snow',[(0,0),(.52,1),(0,1)])
   face([p[-1][0],f[6],f[5]],'snow',[(1,0),(1,1),(.5,1)])
 loft([f,ring(x,.29,.245,10,3.12),ring(x,.29,.32,10,3.18),ring(x,.29,.31,10,3.35),ring(x,.29,.19,10,3.35),ring(x,.29,.18,10,3.18)],[('stack',lambda i:((i%4)*.24,0,(i%4+1)*.24,1)),'wood','ruby','edge','coal'],'coal')
 slab(x,-1.271,.39,1.14,.258,.115,'stack','rock',.069,'rock')
 return p
