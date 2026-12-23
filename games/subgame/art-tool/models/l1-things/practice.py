from forms import *
from pillar import transition
def dummy(m):
 # The two sleeve loops grow directly out of windows in the torso grid.
 outline=[(-.4,.062,.058),(.584,.066,.062),(.64,.194,.145),(.706,.277,.207),(.785,.234,.166),(.826,.25,.182),(.915,.244,.181),(1.003,.263,.198),(1.124,.271,.202),(1.235,.228,.176),(1.282,.119,.103),(1.322,.113,.105),(1.366,.157,.15),(1.459,.204,.192),(1.573,.202,.19),(1.633,.183,.177),(1.612,.304,.27),(1.654,.317,.278),(1.688,.187,.183),(1.737,.18,.173),(1.804,.149,.155),(1.836,.095,.11)]
 rs=[]
 for k,(z,r,s) in enumerate(outline):
  row=[]
  for i,(x,y,h) in enumerate(circle(12,z,r,s)):
   a=i*tau/12
   if 2<=k<=4:
    h+=.037*sin(i*2.62)*sin(k*.6);x+=.016*sin(3*a);y+=.011*sin(5*a)
   if 5<=k<=9:
    h+=.058*x+.011*sin(2*a);x+=.009*sin(a*2);y+=.012*cos(a*3)
   if k>=10:
    h+=.078*x+.006*sin(a*3)
    if k in [16,17]:h+=.033*sin(3*a+.1)+.015*cos(a*4);x+=.018*cos(4*a);y+=.012*cos(3*a)
    x-=.016+max(0,k-18)*.015
    y+=.004
    if k>=20:h+=.011*sin(3*a)
   row.append((x,y,h))
  rs.append(row)
 for j,(a,b) in enumerate(zip(rs,rs[1:])):
  skip=[11,0,5,6] if j in (7,8) else []
  style=[timber(),('hay',1,.76),('hay',.76,.32),('hay',.32,.02),('sack',.99,.83),('badge',.995,.765),('sack',.82,.64),('sack',.64,.43),('sack',.43,.19),('sack',.19,.01),('cord',1,0),('sack',.97,.82),('face',1,.64),('face',.64,.19),('face',.19,0),('hay',.94,.7),('hay',.52,.17),('hay',.23,.6),('badge',.23,0),('hay',.78,.24),('hay',.24,.08)][j]
  for i in range(12):
   if i in skip:continue
   f,v,w,r,u,t,sw=opts(style)
   if j in [12,13,14] and i>=6:f='sack';u=.06;t=.58
   if j in [12,13,14] and i<6:
    l=[0,.052,.178,.5,.822,.948,1]
    m.quad(section(a,b,i),f,v,w,l[i],l[i+1])
   elif j in [15,16,17]:m.quad(section(a,b,i),'hay',v,w,(i%3)/3,(i%3+1)/3,True)
   else:m.quad(section(a,b,i),f,v,w,(i%6)/6,(i%6+1)/6,sw)
 m.disk(rs[-1],('hay',.56,.13))
 for s,q in [(-1,0),(1,6)]:
  row=[rs[j][(q+i)%12] for i,j in [(-1,7),(0,7),(1,7),(1,8),(1,9),(0,9),(-1,9),(-1,8)]]
  rows=[row]
  for j,(r,d) in enumerate([(.327,.139),(.433,.119),(.503,.089),(.539,.086),(.6,.11),(.631,.064)]):
   path=[]
   count=6 if j==5 else 8
   for i in range(count):
    a=i*tau/count-tau/8
    x=s*r+s*(.02*cos(i*2.3) if j in [4,5] else 0)
    z=1.136+.053*x-.044*(r-.31)-d*cos(a)+.009*sin(3*a)
    path.append((x,s*d*sin(a)+.017*sin(r*16),z))
   rows.append(path)
  m.strips(rows[:-1],[('sack',.087,.31),('sack',.31,.62),('sack',.62,.84),'cord',('hay',.77,.33)])
  transition(m,rows[-2],rows[-1],'hay',.33,.02)
  m.disk(rows[-1],'hay',axes=(1,2))
