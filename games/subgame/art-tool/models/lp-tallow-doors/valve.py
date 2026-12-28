from build import *
def model(s):
 def loop(z,r,offset=0):
  return [(r*sin(a),r*cos(a),z) for a in angles(12,offset)]
 # Rolled flange, valve body and gland nut
 profile=[(-.00686,.271),(.017,.298,'brace',1,.78),(.083,.298,'brace',.83,.2),(.101,.278,'brace',.21,.02),(.106,.155,'knob',1,0),(.138,.141,'brace',.8,.02),(.168,.129,'dark',.76,.39),
 (.31,.126,'pipe',.99,.751),(.39,.126,'pipe',.751,.62),(.47,.126,'pipe',.62,.486),(.687,.133,'pipe',.486,.012),
 (.714,.154,'band',.85,.04),(.744,.193,'dark',.85,.17),(.816,.193,'brace',.81,.11),(.844,.17,'band',.67,.16),
 (.861,.132,'dark',.9,.38),(.938,.128,'pipe',.86,.13),(.989,.077,'brace',.76,.08),(1.011,.068,'band',.88,.09),(1.032,.05,'dark',.91,.16),
 (1.113,.051,'gold',.92,.19),(1.14,.083,'brace',.74,.16),(1.163,.083,'dark',.82,.11),(1.197,.083,'red',.88,.021),(1.222,.075,'band',.92,.02),(1.25,.063,'brace',.47,.01)]
 rows=[loop(z,r,-.5 if i>=20 else 0) for i,(z,r,*_) in enumerate(profile)]
 for row,z in [(7,.333),(9,.447)]:
  for i in (-1,1):
   x,d,_=rows[row][i];rows[row][i]=(x,d,z)
 s.cap(rows[0],'dark')
 for k in range(1,len(rows)):
  if k in (5,15,19):continue
  z,r,tile,y,x=profile[k];P,Q=rows[k-1:k+1]
  if k in (6,16,20):P=rows[k-2]
  if tile=='knob':
   for i,j in edges(12):
    s.quad(P[i],P[j],Q[j],Q[i],tile,0,0,1,1)
   continue
  if k in [8,9]:hide=[11,0]
  elif k==23:hide=range(0,12,2)
  else:hide=[]
  if 7<=k<=10:
   heights={.168:.99,.31:.751,.333:.711,.39:.62,.447:.526,.47:.486,.687:.012}
   for i,j in edges(12):
    if i in hide:continue
    f=[P[i],P[j],Q[j],Q[i]]
    s.face(f,[uv(tile,((i+2)%4+du)/4,heights[pt[2]]) for pt,du in zip(f,[0,1,1,0])])
  else:s.join(P,Q,tile,y,x,3 if tile in ['pipe','red'] else 2,skip=hide,off=2)
 s.panel(rows[-1],'bolt',lambda x,d,z:(.5+x/.146,.5+d/.146))
 # continuous pipe from a circular opening on the front of the casting
 p=[rows[key][i] for key,i in [(7,0),(7,1),(8,1),(9,1),(9,0),(9,11),(8,11),(7,11)]]
 R=[p]
 for y,z,r,a in [(.181,.39,.085,0),(.2,.39,.067,0),(.292,.39,.066,.14),(.372,.36,.069,.65),(.426,.26,.068,1.35),(.431,.078,.067,pi/2),(.431,.056,.0776,pi/2),(.431,0,.0776,pi/2)]:
  R.append([(r*sin(u),y-r*cos(u)*sin(a),z-r*cos(u)*cos(a)) for u in angles(8)])
 s.loft(R,[('band',.95,.08),('dark',.76,.22),('pipe',.84,.58),('pipe',.58,.47),('pipe',.47,.29),('pipe',.29,.05),('band',.85,.06),('brace',.78,.1)],rep=2,cap1='dark')
 # Six spokes flow into the toroidal red handwheel. Leave one opening at each junction.
 wheel=[]
 for i in range(24):
  c=i//4
  a=tau*c/6+[-.085,.085,.37,.676][i%4]
  wheel.append([((.298+r)*sin(a),(.298+r)*cos(a),1.18+h) for r,h in [(-.034,-.017),(-.034,.017),(-.021,.032),(.018,.032),(.034,.016),(.034,-.016),(.018,-.032),(-.021,-.032)]])
 for i,j in edges(24):
  # wrap the enamel smoothly from underside to broad highlight
  for l,m in edges(8):
   if not l and i%4==0:continue
   u,v=[.93,.81,.58,.32,.16,.05,.21,.84,.93][l:l+2]
   s.face([wheel[i][l],wheel[j][l],wheel[j][m],wheel[i][m]],[uv('red',x,y) for x,y in [(u,(i%8)/8),(u,(i%8+1)/8),(v,(i%8+1)/8),(v,(i%8)/8)]])
 for m in range(6):
  P=[rows[ri][m*2+k] for ri,k in [(22,0),(22,1),(23,1),(23,0)]]
  a=m*tau/6
  T=[wheel[m*4+j][i] for j,i in [(0,0),(1,0),(1,1),(0,1)]]
  q=[(sin(a)*.167+cos(a)*x,cos(a)*.167-sin(a)*x,1.18+h) for x,h in [(-.016,-.013),(.016,-.013),(.016,.013),(-.016,.013)]]
  s.loft([P,q,T],[('red',.9,.51),('red',.51,.23)],4)
