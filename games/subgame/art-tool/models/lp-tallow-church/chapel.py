from core import *
from joinery import stripe
from votive import stick
def masonry(m,tomb):
 # Octagonal plan. The same course lines continue around the engaged corner piers.
 if tomb:
  w,h,H=.75,.997,.907
  W,D=.585,.849
 else:
  w,h,H=1,.646,1.11
  W,D=.89,.559
 c=.082
 def course(u,v,z,cut):return box(u,v,z,cut)
 A=course(w-.022,h-.022,0,.074)
 m.cap(A)
 B=A
 for x,y,z,q,tex,t,b in [(w,h,.039,.09,'steps',.68,.99),(w,h,.111,.09,'steps',.21,.68),(w-.053,h-.053,.154,.068,'brick',.019,.211),(W+.06,D+.061,.161,c,'slab',.23,.84),(W+.055,D+.056,.185,c,'steps',.21,.67)]:
  A=B;B=course(x,y,z,q)
  for j in range(8):
   k=(j+1)%8
   stripe(m,[B[j],B[k]],[A[j],A[k]],tex,t,b,.1 if j%2 else 0,.185 if j%2 else 1)
 def arcade(outset,z):
  ring=box(W+outset,D+outset,z,c)
  p=[];keys=[]
  for j in range(8):
   s=np.array(ring[j])
   e=np.array(ring[(j+1)%8])
   if j%2:
    p.append(s);keys.append(('brick',.236,.388));continue
   n=(3 if j%4==2 else 2) if tomb else (2 if j%4==2 else 3)
   normal=np.array([sin(j*pi/4),-cos(j*pi/4),0])
   d=.045/np.linalg.norm(e-s)
   p.extend([s,lerp(s,e,d)])
   keys.extend([('steps',.22,.26),('brick',.36,.39)])
   for l in range(n):
    a,b=[lerp(2*d,1-2*d,x) for x in (l/n,(l+1)/n)]
    if not tomb and n==3:a,b=[2*d,.252,.748,.999-2*d][l:l+2]
    key='under' if not tomb and n==3 and l==1 else 'arch'
    p.append(lerp(s,e,a)-normal*.021);keys.append((key,0,1))
   p.extend([lerp(s,e,1-2*d)-normal*.021,lerp(s,e,1-d)])
   keys.extend([('brick',.26,.293),('steps',.55,.61)])
  return list(map(tuple,p)),keys
 # exposed horizontal bedding planes
 p1,_=arcade(.031,.185)
 m.cap(B,'brick',[p1],rect=(.02,.28,.96,.8))
 for amount,z,style in [(0,.226,'sill'),(-.006,H-.229,'inlay'),(.027,H-.19,'architrave')]:
  p2,styles=arcade(amount,z)
  for j,(tex,u,v) in enumerate(styles):
   k=(j+1)%len(styles)
   t,b=(0,1) if tex=='arch' else (.276,.959)
   if style=='inlay' and tex in ('steps','brick'):
    tex,u,v,t,b='pilaster',0,1,0,1
   if style=='sill':tex,t,b='brick',.018,.304
   if style=='architrave':tex,t,b='steps',.43,.984
   stripe(m,[p2[j],p2[k]],[p1[j],p1[k]],tex,t,b,u,v)
  p1=p2
 B=course(W+.059,D+.051,H-.19,.077)
 m.cap(B,'under',[p1])
 for x,y,z,q,tex,t,b in [(W+.065,D+.058,H-.146,.073,'brick',.025,.257),(w-.04,h-.044,H-.127,.081,'under',.32,.62),(w,h,H-.091,.1,'steps',.548,.864),(w,h,H-.033,.1,'cornice',.243,.741),(w-.03,h-.032,H,.079,'cornice',.017,.243)]:
  A=B;B=course(x,y,z,q)
  for j in range(8):
   k=(j+1)%8
   stripe(m,[B[j],B[k]],[A[j],A[k]],tex,t,b,.37 if j%2 else 0,.45 if j%2 else 1)
 return B
def tomb(m):
 cap=masonry(m,True)
 # Reliquary lid leaves a shelf behind it for the two votive lights.
 base=box(.54,.707,.907,.074,0,-.144)
 mid=box(.538,.7,.96,.068,0,-.144)
 top=box(.489,.673,.99,.048,0,-.144)
 for j in range(8):
  k=(j+1)%8
  stripe(m,[mid[j],mid[k]],[base[j],base[k]],'steps',.233,.779,.05,.145 if j%2 else .867)
  stripe(m,[top[j],top[k]],[mid[j],mid[k]],'brick',.009,.227,.15,.225 if j%2 else .935)
 # The raised ridge follows the silhouette of the painted gilding.
 line=[(.501,.071),(.536,.126),(.58,.147),(.551,.182),(.539,.21),(.539,.324),(.671,.324),(.719,.283),(.747,.33),(.808,.356),(.748,.39),(.725,.435),(.683,.405),(.64,.396),(.54,.393),(.543,.69),(.557,.751),(.592,.795),(.551,.815),(.501,.894)]
 line+=[(1.002-u,v) for u,v in line[-2:0:-1]]
 def level(shrink,z):
  return [(.978*(lerp(u,.5,shrink)-.5),-.144+1.346*(.5-lerp(v,.37,shrink*.24)),z) for u,v in line]
 def coord(p):return (.5+p[0]/.978,.5-(p[1]+.144)/1.346)
 lo=level(0,.99);hi=level(.015,1.024)
 m.cap(top,'lid',[lo],fn=coord)
 for j in range(len(lo)):
  k=(j+1)%len(lo)
  stripe(m,[hi[j],hi[k]],[lo[j],lo[k]],'brass',.125,.389,.14,.287)
 m.cap(hi,'lid',fn=coord)
 # Votive pair and irregular pool
 holes=[]
 for i,(x,y,r,h) in enumerate([(.42,.66,.038,1.108),(.27,.75,.037,1.017)]):
  holes.append(stick(m,x,y,.941,r,h,i,n=10))
 m.part='soft'
 def puddle(q,z):
  return [(.331+.146*q*sin(a)*(1+.035*sin(5*a)),.705-.098*q*cos(a)*(1+.03*sin(7*a))-.04*sin(a),z) for a in [tau*i/24 for i in range(24)]]
 low=puddle(1,.907);med=puddle(1.015,.93);rim=puddle(.955,.941)
 m.band(med,low,'drop',.54,.97,3,flip=True);m.band(rim,med,'drop',.03,.54,3,flip=True)
 m.cap(rim,'wax',holes,rect=(.34,.15,.416,.807))
 m.part='hard'
 m.cap(cap,'slab',[base,low])
def missal(m):
 # Rich calfskin binding, with an open, shallowly arched page block.
 x=.017;y=-.122
 A=box(.284,.194,1.127,.015,x,y)
 B=box(.287,.196,1.145,.015,x,y)
 m.band(B,A,'walnut',.14,.8,2)
 xs=[-.267,-.241,-.163,-.059,0,.067,.169,.245,.267]
 hs=[.021,.035,.052,.045,.022,.05,.054,.037,.025]
 a=[(x+u,y-.174,1.145) for u in xs];b=[(x+u,y+.174,1.145) for u in xs]
 t=[(x+u,y-.174,1.145+h) for u,h in zip(xs,hs)];s=[(x+u,y+.174,1.145+h) for u,h in zip(xs,hs)]
 m.cap(B,'oak',[a+b[::-1]],rect=(0,.06,.92,.39))
 for i in range(len(xs)-1):
  j=i+1
  stripe(m,[s[i],s[j]],[t[i],t[j]],'book',0,1,.5+xs[i]/.534,.5+xs[j]/.534)
  for p,q in [(t,a),(s,b)]:stripe(m,[p[i],p[j]],[q[i],q[j]],'drop',.25,.88,.13,.53)
 for j in (0,-1):
  stripe(m,[s[j],t[j]],[b[j],a[j]],'drop',.25,.88,.1,.54)
 return A
def altar(m):
 cap=masonry(m,False)
 m.part='hard'
 holders=[]
 for i,x in enumerate([-.7,.72]):
  foot,rim=m.turn(10,x,0,[(.101,1.11),(.099,1.13,'brass',.07,.94),(.058,1.148,'brass',.373,.692),(.033,1.173,'brass',.284,.51),(.03,1.224,'brass',.2,.64),(.051,1.239,'brass',.02,.213),(.043,1.261,'brass',.43,.904),(.084,1.291,'brass',.36,.743),(.084,1.31,'brass',.014,.36)],2)
  holders.append(foot)
  plug=stick(m,x,0,1.31,.046,1.61-i*.06,i,n=10)
  m.part='hard'
  m.cap(rim,'brass',[plug],rect=(.02,.2,.62,.7))
 # Lay a runner across the stone. Cut the footprint into the top and the rim.
 width=.363;length=.614
 front=[];back=[]
 for sign in (-1,1):
  i=0 if sign==-1 else 4
  row=[cap[i],(sign*width,sign*length,1.11),(-sign*width,sign*length,1.11),cap[i+1]]
  # Junction at both top bevels
  a,b=cap[i],cap[i+1]
  for f in m.faces[:]:
   if (pt(a) in f[1] and pt(b) in f[1]):
    e=next(v for v in f[1] if v not in [pt(a),pt(b)])
    m.faces.remove(f)
    for j in range(3):
     m.face([row[j],row[j+1],e],'cornice',[((row[j][0]+.891)/1.782,.017),((row[j+1][0]+.891)/1.782,.017),((e[0]+.9)/1.8,.243)])
    break
  # Roll the edge and continue down to the pendant point.
  coords=[-1,-.75,-.50,-.25,0,.25,.50,.75,1]
  def fall(z,d,r,fold=0,height=0):
   return [(u*width*r,sign*(d+fold*cos(3*pi*u+.35)),z+height*abs(u)) for u in coords]
  hem=fall(1.127,length,1)
  shoulder=fall(1.111,.668,1)
  turn=fall(1.057,.683,1,.003)
  mid=fall(.535,.665,.983,.014,.068)
  end=fall(.237,.675,1.003,.011,.192)
  # The table fabric has a straight underside at its junction.
  inner=[(u*width,sign*length,1.11) for u in (-1,1)]
  inside=[[(x,y-sign*.016,z) for x,y,z in l] for l in [turn,mid,end]]
  low=[(x,y-sign*.011,z-.007) for x,y,z in shoulder]
  # bottom corner of cloth joins the edge of the table in a straight segment
  m.cap(inner+low[::-1],'ruby',axes=(0,1))
  for A,B,key,v,w in [(hem,shoulder,'ruby',.12,.24),(shoulder,turn,'ruby',.24,.67),(turn,mid,'cope',0,.61),(mid,end,'cope',.61,1),(low,inside[0],'ruby',.64,.89),(inside[0],inside[1],'ruby',.91,.11),(inside[1],inside[2],'ruby',.11,.9),(end,inside[-1],'ruby',.69,.82)]:
   m.band(A,B,key,v,w,closed=False)
  for j in (0,-1):
   path=[inner[j],hem[j],shoulder[j],turn[j],mid[j],end[j],inside[-1][j],inside[1][j],inside[0][j],low[j]]
   m.cap(path,'ruby',axes=(1,2),rect=(.13,.15,.22,.9))
  if sign<0:front=hem
  else:back=hem
 for s in (-1,1):
  p=[(s*width,-length,1.11),(s*width,length,1.11)]
  q=cap[1:5] if s>0 else [cap[0],cap[7],cap[6],cap[5]]
  m.cap([p[0]]+q+[p[1]],'marble',[holders[int(s>0)]])
  stripe(m,[(s*width,-length,1.127),(s*width,length,1.127)],p,'ruby',.31,.53)
 m.cap(front+back[::-1],'ruby',[missal(m)])
