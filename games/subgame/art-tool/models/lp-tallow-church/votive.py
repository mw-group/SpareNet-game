from core import *
def flame(m,x,y,z,h=.105,lean=.009,n=5):
 m.part='hard-light'
 for i,(r,t,d) in enumerate([(.009,0,0),(.02,.28,-.16),(.014,.54,.13),(.006,.83,.75),(0,1,1.3)]):
  row=loop(n,r,z+t*h,x+d*lean,y+.005*t*t,ys=1.05)
  if i==0:m.cap(row,'fire',rect=(.3,.8,.7,.99))
  else:
   for j in range(n):
    k=(j+1)%n
    def uv(a):return .5+.47*sin(tau*a/n)
    m.face([prev[j],prev[k],row[k],row[j]],'fire',[(uv(j),1-v),(uv(k),1-v),(uv(k),1-t),(uv(j),1-t)])
  prev=row;v=t
 m.part='soft'
def stick(m,x,y,z,r,top,i,n=8,lit=True,big=False,wick=True):
 # Start wide, swell below a runnel, then roll the lip over into the well.
 m.part='soft'
 a0=i*1.632+.13 if not big else 1.665
 h=top-z
 def ring(rr,t,amt=0,tip=0):
  points=[]
  for j in range(n):
   a=a0+tau*j/n
   w=(.043*sin(3*a+1)+.07*sin(5*a-2)+.026*cos(a*4))
   u=j/(n/2)%1
   depths=[(.094,.37),(.283,.59),(.482,.966),(.68,.39),(.88,.55)]
   dist,depth=min([(min(abs(u-p),1-abs(u-p)),s) for p,s in depths])
   peak=math.exp(-(dist/.045)**2)
   thick=rr+.035*sin(a*3+i)+.019*sin(a*6-1)+peak*amt
   lift=(w+.07*cos(a-i))*t
   if tip:lift-=depth*peak*tip
   points.append((x+r*(sin(a)*thick+.065*t*sin(i+1.1)),y+r*(-cos(a)*thick+.048*t*cos(i+1)),z+t*h+lift*r))
  return points
 foot=ring(1.13 if not big else 1.10,0)
 body=ring(.97,.12)
 m.band(body,foot,'wax',.78,1,2 if big or i%3==2 else 1)
 if big:
  prev=body;v=.78
  for rr,t,a,w in [(.942,.449,.217,.44),(.922,.817,.214,.145),(1,.972,.068,0)]:
   row=ring(rr,t,a,w)
   q=(1-t)*.88
   m.band(row,prev,'wax',q,v,2)
   prev=row;v=q
  lip=prev
 else:
  lip=ring(.988,.907,.13)
  m.band(lip,body,'wax',.04,.78,1 if i%3!=2 else 2)
  v=.04
 rim=ring(.872,1,.045)
 m.band(rim,lip,'wax',0,v,2 if big or i%3==2 else 1)
 well=ring(.61,.96)
 inner=loop(n,r*.17,z+h*.928,x,y,a0)
 for a,b,t,u in ([(rim,well,.48,.375),(well,inner,.375,.075)] if big else [(rim,inner,.48,.075)]):
  for j in range(n):
   k=(j+1)%n
   def radial(j,v):return (.5+v*sin(a0+j*tau/n),.5-v*cos(a0+j*tau/n))
   m.face([a[j],a[k],b[k],b[j]],'basin',[radial(j,t),radial(k,t),radial(k,u),radial(j,u)])
 if lit or not wick:
  cap=loop(n,.006,top+(.009 if lit else .018),x,y,a0)
  m.band(cap,inner,'iron',.21,.77,1,.291,.356)
  m.cap(cap,'iron',rect=(.21,.2,.25,.5))
 elif wick and not lit:
  # The burnt end grows from the center of the pool.
  wr=max(.0055,.059*r);wh=max(.016,r*.297)
  wz=z+h*.928
  base=loop(5,wr,wz,x,y)
  m.cap(inner,'basin',[base],rect=(.41,.41,.59,.59))
  if big:m.part='hard'
  end=loop(5,wr,wz+wh*.68,x+wr*.22,y)
  peak=loop(5,wr*.8,wz+wh,x+wr,y+wr*.3)
  m.band(end,base,'iron',.2,.89,1,.31,.386)
  m.band(peak,end,'oak',.01,.44,1,.62,.7)
  m.cap(peak,'oak',rect=(.22,0,.27,.08))
 else:m.cap(inner,'basin',rect=(.405,.405,.595,.595))
 if lit:flame(m,x,y,top+.013,lean=[.009,-.008,.004,.01,-.009][i%5])
 return foot
def puddle(m,x,y,r,ry,z,low,high,holes,n=23):
 m.part='soft'
 prev=None
 for R,t,v in [(.91,low,1),(1,z-.009,.78),(.985,high,.5),(.94,z,.17)]:
  row=[]
  for k in range(n):
   a=tau*k/n
   sz=R*(1+.025*cos(3*a+1)+.035*sin(5*a+.4)-.063*cos(4*a)+.018*cos(8*a))
   row.append((x+sin(a)*sz*r,y-cos(a)*sz*ry,t+min(.007,(high-low)*.1)*sin(a*6)))
  if prev is None:m.cap(row,'under')
  else:m.band(row,prev,'drop',v,last,2,0,1,True)
  prev=row;last=v
 m.cap(row,'pool',holes,fn=lambda p:(.5+(p[0]-.676)/.581,.5-(p[1]+.663)/.55))
def cluster(m):
 holes=[]
 for i,(x,y,top,r) in enumerate([(.7,-.7,.4,.066),(.514,-.778,.22,.054),(.814,-.506,.3,.052),(.6,-.53,.14,.043),(.823,-.837,.18,.039)]):
  holes.append(stick(m,x,y,.038,r,top,i))
 puddle(m,.676,-.663,.307,.284,.038,-.028,.041,holes)
def fringe(m,holes):
 # Blend the root of each hanging drop into the undulating rim.
 m.part='soft'
 n=16
 shift=-.067
 def fluted(radius,height,narrow=0):
  return [(radius*sin(a),-radius*cos(a),height) for a in [tau*(j+narrow*(-1)**j)/n+shift for j in range(n)]]
 foot=fluted(.296,.836,.22)
 p=fluted(.33,.802,.238)
 rim=[(a,b,c+.01*sin(j*2.34)) for j,(a,b,c) in enumerate(fluted(.334,.838,.107))]
 top=fluted(.286,.851)
 m.band(top,rim,'drop',.014,.214,4,flip=True)
 m.cap(top,'dish',holes,fn=lambda p:(.5+p[0]/.6,.5-p[1]/.6))
 for i,L in enumerate([.24,.368,.153,.311,None,.347,.13,.296]):
  k=i*2;j=k+1;h=(j+1)%n
  a=(k+.5)*tau/n+shift
  old=[foot[k],foot[j],p[j],p[k]]
  m.face([p[j],p[h],foot[h],foot[j]],'drop',[(.21,.14),(.27,.9),(.65,.9),(.65,.14)])
  m.face([rim[j],rim[h],p[h],p[j]],'drop',[(.055,.19),(.055,.8),(.35,.88),(.35,.21)])
  m.face([rim[k],rim[j],p[j],p[k]],'drop',[(.087,.038),(.087,.992),(.247,.966),(.247,.013)])
  if not L:
   m.face(old,'drop',[(.67,.3),(.67,.7),(.34,.7),(.34,.3)])
   continue
  w=.027*(1+.16*cos(2*i))
  prev=old;v=.247
  for mult,t,u in [(.94,.17,.34),(.65,.61,.606),(1.146,.855,.802),(.541,1,.984)]:
   row=[]
   for side,d in [(-1,-1),(1,-1),(1,1),(-1,1)]:
    R=.314+w*mult*d*.72+.003*t
    dx=w*mult*side*.86+.014*sin(i*2+.25)*t
    row.append((R*sin(a)+dx*cos(a),-R*cos(a)+dx*sin(a),lerp(.803,.838-L,t)))
   for k in range(4):
    j=(k+1)%4
    f,g=[(.9,.08),(.08,.23),(.957,.037),(.76,.93)][k]
    m.face([prev[k],prev[j],row[j],row[k]],'drop',[(v,f),(v,g),(u,g),(u,f)])
   prev=row;v=u
  m.cap(prev,'drop',rect=(.88,.12,.99,.86))
 return foot
def chalice(m):
 m.part='hard'
 n=8
 profile=[(.4375,0),(.4375,.076,'steps',.22,.99),(.405,.118,'steps',0,.22),(.35,.125,'slab',.06,.58),(.33,.183,'brick',.23,.92),(.262,.21,'brick',0,.23),(.139,.296,'brass',.1,.98),(.1,.327,'steps',.1,.39),(.085,.54,'arch',.3,.94,4),(.127,.624,'brick',.15,.82),(.185,.66,'brass',.01,.78),(.265,.758,'brick',.0,.29),(.265,.79,'brass',.0,.55)]
 # top and base share an octagonal section
 bot,top=m.turn(n,0,0,profile,2,0,1.051)
 m.cap(bot)
 holes=[]
 for i,(x,y,r,h) in enumerate([(0,.018,.087,1.119),(-.161,-.026,.061,1.04),(.165,-.027,.057,.999),(.016,-.171,.049,.941)]):
  holes.append(stick(m,x,y,.851,r,h,i,n=6,lit=False,wick=False))
 foot=fringe(m,holes)
 # annular shoulder from the stone rim to the cast wax
 m.part='hard'
 
 # zipper 8:16
 for j in range(n):
  p,q=top[j],top[(j+1)%n];u,v,w=[foot[k%16] for k in (2*j,2*j+1,2*j+2)]
  m.face([p,u,v],'brass',[(.42,.48),(.42,.08),(.52,.08)])
  m.face([p,v,q],'brass',[(.42,.48),(.52,.08),(.62,.48)])
  m.face([v,w,q],'brass',[(.52,.08),(.62,.08),(.62,.48)])
def great(m):
 m.part='hard'
 n=12
 bot,top=m.turn(n,0,0,[(1.3,0),(1.3,.134,'steps',.23,1),(1.222,.187,'steps',0,.23),(1.098,.198,'slab',.35,.87),(1.08,.337,'brick',.24,.97),(1.006,.38,'brick',0,.24),(.914,.392,'slab',.2,.7),(.884,.477,'steps',.26,1),(.828,.524,'brick',0,.26),(.787,.541,'under',.23,.63),(.792,.595,'brass',.03,.91),(.704,.634,'brass',.07,.5),(.671,.816,'bell',.04,.96),(.762,.863,'brass',.32,.97),(.76,.917,'brass',0,.25)],2)
 m.cap(bot)
 foot=stick(m,0,0,.917,.596,2.448,0,n=30,lit=False,big=True)

 # Sculpt three irregular streams into the open rim. The sides and reverse of
 # each cascade share their edges with the surrounding metal.
 profile=[(.76,.917),(.762,.863),(.671,.816),(.704,.634),(.792,.595),(.787,.541),(.828,.524),(.884,.477)]
 rings=[loop(n,r,z) for r,z in profile]
 streams={2:5,5:7,9:5}
 copy={}
 for idx,count in streams.items():
  for j in range(count+1):
   w=[.81,.66,.39,.45,.65,.59,.5,.31][j]
   for u in (0,1):
    orig=rings[j][idx+u]
    p=loop(n,*profile[j])[idx+1-u]
    pos=tuple(lerp(a,b,(1-w)*.5) for a,b in zip(orig,p))
    copy[pt(orig)]=pt(pos)
    rings[j][idx+u]=pos
 for _,p,_ in m.faces:
  for i,q in enumerate(p):p[i]=copy.get(q,q)
 rim=[]
 m.part='soft'
 for idx in range(n):
  rim.append(rings[0][idx])
  if idx not in streams:continue
  count=streams[idx]
  vertices=set(pt(q) for row in rings[:count+1] for q in (row[idx],row[idx+1]))
  m.faces[:]=[f for f in m.faces if not all(p in vertices for p in f[1])]
  prev=None
  for j,row in enumerate(rings[:count+1]):
   rad=[.787,.826,.818,.827,.868,.887,.919,.89][j]
   z=[.962,.913,.827,.661,.597,.578,.535,.50][j]
   ang=tau*(idx+.5)/n
   span=[.19,.128,.082,.091,.141,.13,.106,.09][j]
   inner=[]
   if j<count:
    for u in (-1,-.52,0,.52,1):
     r=rad-.053*u*u+(-.012 if idx==5 and j>=6 else 0)
     a=ang+span*u+.035*sin(j+idx)
     inner.append((r*sin(a),-r*cos(a),z-.02*u*u+.012*sin(idx+u)))
   line=[row[idx],*inner,row[idx+1]]
   if j==0:rim.extend(inner)
   if 0<j<count:
    m.band(line,prev,'drop',.11+.73*j/(count-1),.11+.73*(j-1)/(count-1),1,.008,.984,True,False)
   if j==count:
    for ii in range(6):
     m.face([line[int(ii>=3)],prev[ii],prev[ii+1]],'drop',[(.99,.13 if ii<3 else .86),(.84,ii/6),(.84,(ii+1)/6)])
    m.face([line[0],line[1],prev[3]],'drop',[(.99,.13),(.99,.86),(.84,.5)])
   prev=line
 m.cap(rim,'dish',[foot])
