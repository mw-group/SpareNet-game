import numpy as np
from numpy import sin as sn,cos as co,exp,sqrt as rt,maximum as mx,minimum as mn
def col(h):return np.array(list(bytes.fromhex(h)),float) if isinstance(h,str) else h
def sat(x):return np.clip(x,0,1)
def blend(a,b,t):
 a=col(a);b=col(b)
 return a+(b-a)*np.asarray(sat(t)).reshape(-1,1)
def halo(x,s):return exp(-(x/s)**2)
def oval(x,y,a,b):return (x/a)**2+(y/b)**2
def poly(x,y,*pts):
 inside=np.zeros_like(x,bool)
 for (a,b),(c,d) in zip(pts,pts[1:]+pts[:1]):
  if b!=d:inside^=((y>b)!=(y>d))&(x<(c-a)*(y-b)/(d-b)+a)
 return inside
def ramp(t,*tones):
 s=sat(t)*(len(tones)-1)
 palette=np.array([col(c) for c in tones])
 return blend(palette[s.astype(int)],palette[mn(s.astype(int)+1,len(tones)-1)],s%1)
def ridge(d,w=.006):return abs(d)<w
def band(x,a,b):return (x>a)&(x<b)
def paint(key,tag,u,v,pos,no,flat,oc):
 rgb=np.zeros_like(pos)
 def lay(c,mask=1):
  rgb[:]=blend(rgb,c,mask)
 def add(c,w):rgb[:]+=np.asarray(w).reshape(-1,1)*np.asarray(c)
 def line(dist,w,c):lay(c,abs(dist)<w)
 def seam(d,mask=1,size=.005):
  lay('241e34',mask*(.67*halo(d,size)+.22*halo(d+size*2,size*3)))
  lay('ffffed',.88*mask*halo(d-size*1.9,size*.84))
 def piping(d,mask=1,w=.012):
  lay(ink,mask*(abs(d)<w*1.52));lay(gold,mask*(abs(d)<w))
  lay('fff4a3',mask*(abs(d+.42*w)<w*.26))
 x,y,z=pos.T
 a=abs(x)
 no=no/np.maximum(.01,np.linalg.norm(no,axis=1)[:,None])
 nx,ny,nz=no.T
 X,Y,Z=flat.T
 back=abs(u-.5); b=mn(u,1-u)
 # Broad sky fill, warm key, cool reflected floor and narrow opposing edge lights
 l=.545+.31*nz-.107*nx-.09*ny+.05*Z-.38*oc
 rim=mx(0,.75*abs(nx)+.47*nz+.41*ny)**8
 high=mx(0,-.44*nx-.42*ny+.791*nz)**15
 highlight=mx(0,-.39*nx+.56*ny+.73*nz)**16
 under=mx(0,-nz)**4
 l+=.07*rim+.032*under
 cream=ramp(l,'49405a','847787','d1bdac','fff5df','fffefa')
 white=ramp(l+.025,'33334b','64617a','b4a69d','f7ecdc','fffffb')
 navy=ramp(l,'090c1e','12162e','202945','414d68','8b9cbb')
 ink=ramp(l,'04081b','0d1120','18223a','293148','444865')
 steel=ramp(l,'11152a','262633','69667a','c4cddd','f5fdff')
 seagreen=ramp(l,'07182e','023e53','017e85','15c9c1','8dfff1')
 shiny=mx(high,highlight)
 teal=ramp(l+.085*shiny,'041732','003d55','007e87','05bbb7','72fff4')
 gold=ramp(l+.08,'7c2e18','bb5413','fc9e03','ffda38','fff6ab')
 lay(cream)
 if tag=='face':
  # Paint the face in physical space. Eyes curve over the cheek plane.
  p=x*940;q=(z-1.564)*941
  d=abs(p)
  edge=(d/(78+mn(q,0)*.51))**2+((q-4)/77)**2
  lay(ramp(.95-.48*edge-.13*halo(q-52,20)-.075*nx,'8b3741','c85644','f59361','ffc18b','ffdfaf'))
  lay('ef5639',.48*exp(-oval(d-42,q+13,19,9)))
  lay('fff1cd',.48*exp(-oval(d-21,q+14,13,7)))
  lay('ed7845',.31*exp(-oval(d-31,q-18,27,16)))
  lay('562539',.8*sat((edge-.78)*4))
  lay('17152b',edge>1)
  # side locks and hair line
  hair=(q>35+.009*(p-30)**2)|(d>68-.25*q+sn(q*.1)*2)
  hair|=poly(p,q,(-72,64),(15,73),(-25,44),(-48,31),(-44,41),(-72,24))
  lay(ramp(.23+.45*halo(d-61,7)+.09*sn(p*.58+q*.3),'0e0b22','27203a','4a4664'),hair)
  # expressive upper lids, iris rings, tear ducts and two catchlights
  t=(d-32)/22
  aperture=abs(t)<1
  curve=10+3.7*t+10.2*(1-t*t)
  low=9+2.9*t-12*(1-t*t)
  eye=aperture&(q<curve)&(q>low)
  lay('842633',halo(q-curve-7,1.45)*aperture*.68)
  lay('6b2630',aperture*halo(q-low,1.56))
  lay(ramp(.96-.62*halo(q-curve,6),'a86a72','e6d4da','fffced'),eye)
  iris=oval(d-31.8,q-10.2,12.4,14.6)
  lay('240f23',eye&(iris<=1.08))
  lay(ramp(.87-(q+1)/19,'391426','943316','ff9412','ffed75'),eye&(iris<.79))
  lay('240d20',eye&(oval(d-31.8,q-12,6,9)<1))
  lay('ffec75',eye&(iris<.69)&(iris>.43)&(q<5))
  lay('fffdfa',eye&(oval(d-31.7+np.sign(p)*4.7,q-14,3.7,3.7)<1))
  lay('fffdcc',eye&(oval(d-37,q-6,1.5,1.9)<1))
  lay('241020',aperture&(q>curve-1.7)&(q<curve+2.8+1.8*t))
  lay('240d20',poly(d,q,(41,20),(52,20),(61,24),(53,12),(46,7)))
  lay('281123',poly(d,q,(48,15),(59,17),(51,11)))
  lay('391226',poly(d,q,(9,28),(35,38),(46,38),(55,33),(44,35),(27,31),(13,24)))
  lay('ffe5af',aperture*halo(q-low+3,1.4)*.76)
  # nose, smile, bottom lip
  lay('dc5634',.82*exp(-oval(p,q+12,7,3)))
  lay('fff8d9',.99*exp(-oval(p+1,q+8,3.8,3.6)))
  lay('93301f',.79*exp(-oval(p-3,q+13,2,1.15)))
  lip=q+27-.010*p*p-.068*p
  lay('fa6a58',halo(lip+2,4)*halo(p,16)*.82)
  lay('922731',band(p,-19,20)&(abs(lip)<1.36+2*halo(p,13)))
  lay('fff0d8',(lip>-.6)&(lip<1.23)&(d<14))
  lay('80202b',exp(-oval(d-19,lip-1,2,2.4)))
  lay('fff0c7',halo(lip+6,1.3)*halo(p,7))
  return rgb
 if tag=='lock':
  s1=.41+.24*co((u-.25)*6.28)+.07*sn(u*30+v*1.4)+.12*halo(v-.41-.07*sn(u*12),.085)-.25*v
  return ramp(s1,'0e0b1e','18132e','2e2948','494467','9c94ae')
 if tag.startswith('helmet'):
  lay(cream)
  if tag=='helmet':
   # pinstripe along raised crown, sweep over temple and vents
   curve=.271+.048*sn(4.4*v)-.105*v
   w=.046*sat((v-.043)*3.9)
   lay(ink,(abs(b-curve)<w+.005)&(v>.043))
   lay(teal,(abs(b-curve)<w)&(v>.043))
   line2=.31+.036*sn(5*v)-.077*v
   lay(seagreen,(abs(b-line2)<.023*sat(1-v*1.25))&(v>.08))
   lay('fffbf1',(abs(b-curve+w)<.005)&(v>.15))
   lay(ink,b>.402+.019*sn(v*5))
   lay(teal,b>.432+.018*sn(v*5))
   lay(ramp(.43+.38*sat(l)+.13*co(b*80),'9d3a09','e16f01','ffb104','ffdb4e','fff8be'),(b<.063)&(v<.832)&(v>.036))
   seam(b-.065,(v<.83)&(v>.04),.004)
   lay('fffbc1',(b<.01)&(v<.83)&(v>.08))
   vent=(b-.10-.028*v)
   lay(ink,(abs(vent)<.013*sn((v-.52)*9))&band(v,.52,.865))
   lay(ink,v>.923)
   line(v-.921,.005,'fffdfa')
   lay(navy,(v>.965))
   # visor pivot
   hinge=oval(v-.785,b-.235,.043,.032)
   lay(ink,hinge<1);lay(steel,hinge<.67);lay(ink,hinge<.29)
   lay('e9faff',hinge<.092)
   lay('fffdf3',sat(shiny*.56+halo(v-.595-.16*b,.024)*(b<.22)*.5)*(b>.065))
   lay('ffd532',(.128<v)&(v<.85)&band(b,.061,.067))
   lay('fffef0',.56*halo(b-.168-.025*sn(6*v),.007)*band(v,.27,.68))
  # continuous rear graphic across nape and shell
  yy=sat((y+.153)/.072)
  g=abs(z-1.593)-a*.41
  wings=blend(cream,teal,(g<.001)&(a>.029))
  wings=blend(wings,cream,abs(z-1.593-.042*a)<.004)
  wings=blend(wings,ink,(z<1.5+.12*a))
  c=a-.0035-.124*(z-1.571)
  wings=blend(wings,ink,(c<.003)&(z>1.563))
  wings=blend(wings,ramp(.78-.335*a/.017,'8d3e14','ffa000','ffcf24','fffce0'),(c<.001)&(z>1.569))
  lay(wings,yy)
 elif tag.startswith('suit') or tag=='tail' or tag=='tailend':
  if tag=='suit':
   uv=mn(u,1-u)
   d=abs(uv-.25)
   # fitted waist and dark side gusset with gold piping
   p=.063+.012*co(v*11)-.032*halo(v-.48,.145)
   lay(ink,d<p);lay(navy,d<p-.008)
   piping(d-p-.012,1,.007)
   seam(d-p-.028,1,.003)
   seam(uv,1,.005)
   lay('f8e9cb',(uv<.003))
   seam(v-.19+.021*co(u*12.57),1,.008)
   lay(navy,band(v,.158,.183))
   lay(gold,band(v,.158,.183)&(back<.061))
   seam(v-.147,1,.005)
   # fold highlights
   for t in (.266,.342,.71):
    f=v-t-.025*sn(12*u)-.014*sn(32*u+t*20)
    add([-56,-53,-47],halo(f,.023)*halo(d-.105,.043))
    add([43,47,51],halo(f+.021,.015)*halo(d-.105,.044))
   # back yoke converges into small gold chevron
   seam(v-.725+back*.41,back<.165,.004)
   f=v-.614-.61*back
   lay(teal,(abs(f)<(.033-.225*back))&(back<.144))
   lay(gold,(abs(f+.058)<.017-.19*back)&(back<.092))
   lay('07263c',v>.825)
   layer=v>.843
   lay(seagreen,layer)
   for dv in (.881,.942,.991):
    f=v-dv+.017*co(u*12.57+dv*46)
    add([-23,-72,-67],halo(f,.014)*layer);add([52,73,68],halo(f-.022,.012)*layer)
  elif tag=='tail':
   lay(seagreen)
   w=mn(u,.999-u)*2
   for dd in (.18,.51,.79):
    f=w-dd+.052*sn(v*7+3*dd)
    add([-23,-52,-49],halo(f,.066));add([38,72,62],halo(f-.105,.070))
   seam(w-.065,1,.009)
   seam(w-.939,1,.009)
   # flying swallow, head to the left
   p=(v-.74)/.49;q=(w-.51)/.83
   logo=poly(p,q,(-.49,-.06),(-.39,-.11),(-.29,-.1),(-.12,-.32),(.11,-.45),(.28,-.476),(.02,-.285),(-.055,-.13),(.08,-.09),(.53,-.25),(.242,-.014),(.49,.084),(.102,.043),(-.02,.105),(.11,.275),(.31,.34),(.11,.352),(-.063,.303),(-.26,.161),(-.342,.023))
   lay(ramp(.61-.93*q,'ca5c00','ffb30d','ffea65','fff8b7'),logo)
  else:lay('094758')
 elif tag=='arm' or tag=='leg':
  arm=tag=='arm'
  b0=mn(abs(u-(.066 if arm else .24)),1-abs(u-(.066 if arm else .24)))
  b1=abs(b0-.5)
  if arm:
   seam(b0-.25,1,.005)
   joint=.614;st=.739;end=.958
   lay(navy,abs(v-joint)<.088+.043*co(2*pi*b1))
   guard=oval((b0+.012*sn(v*14)),v-.148,.318,.128)
  else:
   seam(b0-.25,1,.006)
   p=.031+.049*halo(v-.286,.17)
   lay(navy,(b0<p)&(v<.395));piping(b0-p-.012,v<.396,.009)
   joint=.466;st=.655;end=.941
   lay(navy,abs(v-joint)<.094+.023*co(2*pi*b0))
   guard=oval((b0-.012*sn(v*23)),v-.457,.269,.097)
  for i in range(4):
   f=v-joint+.054-.029*i+.017*co(u*13+2*i)
   m=halo(b1,.165)
   add([-26,-28,-21],halo(f,.009)*m);add([22,27,29],halo(f+.012,.009)*m)
  for i in (0,1,2):
   f=v-joint+(.137+i*.039)+.022*co(u*11+6*i)
   m=halo(b1-.135,.14)
   add([-67,-68,-64],halo(f,.015)*m);add([55,48,38],halo(f+.015,.013)*m)
  if not arm:
   lay(ink,(b1<.084)&band(v,.55,.895))
   seam(b0-.121,band(v,.564,.643))
  lay(ink,guard<1.25);lay(gold,guard<1.104);lay(ink,guard<.999);lay(teal,guard<.86)
  add([0,64,55],sat(1-guard*1.5))
  add([117,130,110],halo(guard-.716,.046)*(v<joint if not arm else v<.158))
  spec=oval(b0-.068,v-(.111 if arm else .435),.071,.017 if arm else .011)
  lay('dcffff',sat(1.4-spec))
  lay('f4ffff',.46*shiny*(guard<.85))
  if arm:
   f=v-st+.023*co(2*pi*b0)
   lay(ink,f>-.009)
   lay(teal,(f>.01)&(v<end))
   piping(f-.011,1,.006)
   seam(b0-.20,band(v,.77,end),.008)
   lay('61fff4',band(v,.777,end)&band(b0,.172,.183))
   seam(v-.914,1,.006)
   lay(gold,band(v,.932,.949))
   lay(navy,v>.97)
  else:
   k=v-.65-.015*co(b0*6.28)
   lay(ink,k>-.012);lay(cream,k>.001)
   piping(k-.018,1,.005)
   d=abs(u-.125)
   d=mn(d,1-d)
   seam(d-.15-.05*co(12*v),band(v,.682,.922),.009)
   seam(v-.875-.018*co(d*14),1,.006)
   lay(navy,band(v,.846,.90)&(d>.32))
   piping(v-.859,d>.315,.006)
   lay(teal,(v>.888)&(d>.29))
   seam(v-.947+.023*co(d*8),d<.22,.006)
   lay(ink,v>.956);lay(navy,band(v,.963,.986))
 elif tag.startswith('hand') or tag in ('palm','wrist'):
  lay(navy)
  if tag in ('hand','palm'):
   e=(u*6)%1
   mask=u<.667
   t=v if tag=='hand' else .4*(v-1)
   lay(ramp(.29+.39*sn(e*pi)+.13*nz-.11*oc-.17*halo(t-.40,.047)-.14*halo(t-.81,.033),'070c20','171d33','354464','586886','95b9ce'),mask)
   lay('070d1b',mask&((e<.056)|(e>.944)))
   lay('acccda',mask*halo(e-.34,.18)*halo(t-.251,.064))
   lay('a1bbce',mask*halo(e-.39,.27)*halo(t-.593,.043)*.53)
  if tag=='wrist':lay(teal,band(v,.16,.49))
 elif tag=='legend':lay(ink)
 else:return enamel(key,tag,u,v,pos,no,flat,oc,l,shiny,teal,navy,ink,cream,steel,gold)
 add([7,12,18],rim)
 if tag=='helmet':
  # pin light and gold lacquer on the raised ridge
  add([72,49,24],halo(v-.55,.016)*halo(b-.03,.03))
 if tag=='suit':
  lay('fcfbef',band(back,.014,.082)*halo(v-.578-back*.61,.007)*.86)
  seam(v-.314-.067*sn(2*pi*u+1.57),halo(back-.033,.069),.008)
 if tag=='arm':
  add([24,49,46],halo(v-.174,.01)*halo(b0-.14,.045))
 if tag=='leg':
  # fitted boot panel, inset ankle patch
  disc=oval(b0-.038,v-.84,.052,.019)
  lay(ink,disc<1)
  lay(steel,disc<.66)
  lay('39405a',disc<.29)
  lay('ffffff',disc<.083)
  seam(b0-.172,band(v,.704,.829),.005)
 return rgb
def enamel(key,tag,u,v,pos,no,flat,oc,l,shiny,teal,navy,ink,cream,steel,gold):
 rgb=np.zeros_like(pos)
 def lay(c,mask=1):rgb[:]=blend(rgb,c,mask)
 def add(c,w):rgb[:]+=np.asarray(w).reshape(-1,1)*np.asarray(c)
 def edge(f,mask=1,sz=.006):
  lay('101327',mask*halo(f,sz)*.88);lay('eeffff',mask*halo(f-sz*1.6,sz*.87)*.88)
 x,y,z=pos.T
 a=abs(x)
 nx,ny,nz=no.T
 X,Y,Z=flat.T
 b=mn(u,1-u)
 def chrome(q):
  return ramp(q,'1c1c2f','514957','c9a287','473d4a','171e36','93a1bd','effbff','ffffff','959fb9','e6eaff')
 light=l+.052*Z-.045*Y+.04*shiny
 sea=ramp(light,'001835','003a51','006975','02babb','4bf9ea')
 lay(sea)
 if tag=='chassis':
  # Aluminium crankcase and vent slots
  engine=(v<.54)&(z<.736)
  lay(ramp(.54+.22*Z+.21*nz-.44*oc,'040920','0c1322','273149','576378','8793a1'),engine)
  m=engine&band(z,.37,.71)&(y<.102)&(z>.436+.32*y)
  t=(z-.031-.38*y)%.051
  lay('0c1220',m&(t<.019));lay(steel,.78*m*halo(t-.024,.004))
  radial=rt(oval(y-.015,z-.535,.145,.15))
  c1=(radial<1)&engine
  lay(ink,c1)
  lay(ramp(.55+.18*sn(np.arctan2(z-.535,y-.015)*2)-.45*oc,'080a19','363344','96a2b3'),c1&(radial<.914))
  lay(navy,c1&(radial<.79))
  lay(ink,c1&(radial<.67))
  lay(steel,band(radial,.712,.735)&engine)
  lay('1e2537',engine&(z<.398))
  edge(z-.405-.075*y,engine,.009)
  # Tank, petrol cap, seat, tail
  lay(ink,band(v,.43,.679))
  lay(navy,band(v,.448,.67)&(b<.254))
  edge(b-.175,band(v,.453,.626))
  add([16,20,26],band(v,.44,.633)&(b<.186)&(sn(v*540+u*540)>.4))
  edge(v-.44,b<.23)
  lay('687285',band(v,.474,.658)&band(b,.14,.149)&(sn(440*v)>.18))
  lay('0e1329',band(v,.643,.68))
  lay('dffefe',halo(b-.134,.006)*halo(v-.78,.083)*.97)
  lay(gold,(v<.43)&(b<.042))
  lay('fffada',(v<.43)&(b<.028))
  cap=oval(a,y+.18,.054,.053)
  lay(ink,(cap<1)&(z>1));lay(steel,(cap<.74)&(z>1));lay(navy,(cap<.33)&(z>1))
  add([98,112,126],halo(b-.113+.032*co(v*14),.009)*halo(v-.21,.15))
  lay(ink,(v>.54)&(b>.303))
  edge(b-.301,v>.535)
  lay(gold,(v>.676)&band(b,.197,.23))
  lay('fffcdc',(v>.71)&band(b,.185,.199))
  add([100,108,113],halo(b-.094,.008)*(v>.682))
  edge(v-.988,b<.33,.004)
 elif tag=='wing':
  # sweeping ivory swallow repeated on fairings
  f=z-.81+.35*(y+.552)
  c=light+.24*(z-.65)+.13*halo(f,.094)-.13*halo(f+.114,.07)
  lay(ramp(c,'05162a','013148','00747a','02c4bb','71fcec'))
  add([19,64,73],halo(z-.893+(y+.299)**2,.027))
  lay('ffe281',band(z-.875+(y+.298)**2,-.007,.003)&(y<-.24))
  add([10,92,88],halo(z-.525-.36*(y+.192),.027))
  pts=[(-.562,.844),(-.306,.825),(-.095,.741),(-.298,.763),(-.352,.763),(-.26,.687),(-.088,.606),(-.301,.64),(-.451,.766),(-.343,.731)]
  lay('05465a',poly(y,z+.009,*pts))
  lay(ramp(l*.51+.48,'635d68','c9bfaa','fff7e5','fffefb'),poly(y,z,*pts))
  lay('caffff',poly(y,z,(-.41,.79),(-.203,.736),(-.33,.758)))
  lay('62f8e5',poly(y,z,(-.275,.405),(-.26,.514),(-.215,.55),(-.107,.566),(-.22,.536)))
 elif tag=='flank':
  lay(navy,v<.21);lay(teal,band(v,.214,.24))
  lay('06485a',band(v,.225,.234));lay('3cfef0',v>.24)
 elif tag=='front':
  # front lamp housing
  lay(ramp(light+.04,'051630','07374c','00737e','00b0ac','54ffee'))
  lay(navy,b>.384)
  edge(b-.386)
  f=b-.238+.022*sn(v*3)
  add([8,74,82],halo(f,.035))
  add([124,133,138],halo(f,.007)*(v>.17))
  add([169,153,120],halo(b-.091-.032*v,.009)*halo(v-.71,.215))
  lay('fcfff3',poly(x,y,(-.06,-.81),(0,-.846),(.06,-.81),(0,-.867))&(z>1))
  lay(gold,poly(x,y,(-.036,-.788),(0,-.8),(.036,-.788),(0,-.828))&(z>1))
  lay('141632',v>.979)
  edge(v-.983)
  lay(ink,(v<.124)|(b>.43))
 elif tag in ['headlamp','rear']:
  # LED lens
  lamp=tag=='headlamp'
  val=mx(abs(2*v-1),abs(2*u-1))
  lay(ramp(1-val,'305cef','94edff','f4ffff','fffde6') if lamp else ramp(1-val,'ad0032','ff1114','ff4d28','fff591'))
  lay('f5ffff' if lamp else 'ff1f23',val<.72)
  lay('fffde6' if lamp else 'ff9f57',band(v,.46,.78)&(val<.79))
  lay('fffef5' if lamp else 'fffcd6',band(v,.59,.73)&(val<.66))
  lay('dbfcff' if lamp else 'ff462d',band(v,.16,.225))
 elif tag in ['headlampedge','rearedge']:lay('93edff' if tag[0]=='h' else 'ff3037')
 elif tag=='bezel':lay('142040');lay('586c8e',band(v,.27,.58))
 elif tag=='screen':
  d=abs(u-.25)
  if tag=='screen':d=mn(d,abs(u-.75))
  lay(ramp(.41+.48*v-.15*d+.08*sn(12*u),'234585','417baf','72b6eb','c6f6ff','f7ffff'))
  lay('f3ffff',halo(d-.137,.012)*.83)
  lay('f3ffff',halo(v-.918,.018)*.87)
  lay(ink,v<.126)
  edge(v-.145,1,.012)
  lay('366a99',halo(v-.976,.015))
  lay('2e568e',sat((d-.19)*14)*.64)
  lay('e9ffff',halo(v-.953-.38*d,.012))
 elif tag=='screenend':lay('ccfdff')
 elif tag=='fork' or tag=='forkend':
  t=.5+.23*sn(2*pi*u+1.8)+.19*sn(4*pi*u-1.26)+.105*co(2*pi*u)
  tube=ramp(.45+.26*sn(2*pi*u+.54)+.085*co(4*pi*u),'11142a','404967','8a9cb3','d5e6ec','f9fffb')
  lay(tube)
  lay('f7ffff',.85*halo(u-.052,.049))
  lay('485473',.66*halo(u-.135,.052))
  lay(ramp(t,'a54a0a','e99617','ffcc36','fffac0','ffbd19'),v>.544)
  lay(ink,(v<.168)|band(v,.53,.559))
  lay('fff8b2',halo(u-.45,.027)*(v>.58))
  lay(gold,band(v,.131,.149))
  lay(steel,band(v,.159,.179))
  lay(gold,band(v,.562,.594))
  # hub bore
  r=oval(y+.741,z-.332,.026,.026)
  lay('b2c2d3',r<1);lay('30354b',r<.55);lay('10121d',r<.19)
  if tag=='forkend':lay(ink)
 elif tag=='exhaust':
  t=.5+.25*sn(2*pi*u)+.184*co(4*pi*u+1.9)+.076*co(6*pi*u+2.7)
  lay(chrome(t))
  manifold=v<.051
  lay(navy,manifold)
  lay('0b1022',manifold&(z>.41))
  g=(z-.43*y)%.04
  lay('444d62',manifold&band(g,.006,.026)&(z>.41))
  lay('6d7690',manifold&band(g,.017,.024)&(z>.41))
  lay(ink,manifold&(b>.242))
  edge(v-.065)
  add([24,26,36],halo(u-.16,.026))
  lay(ink,band(v,.533,.555)|(v>.907))
  lay(steel,band(v,.545,.559)|band(v,.879,.897))
  lay('ecfafa',band(v,.863,.871)|band(v,.915,.923))
  lay('494454',band(v,.888,.899))
  lay(steel,band(v,.941,.968))
  lay(ink,poly(v,u,(.57,.977),(.64,.014),(.693,.058),(.609,.939))&(b<.07))
  lay('080f1c',v>.971)
 elif tag=='swing':
  lay(ink)
  lay(steel,band(b,.036,.219)|band(b,.301,.47))
  lay(navy,band(b,.057,.17)|band(b,.336,.436))
  r=oval(y-.70,z-.33,.031,.031)
  lay('aba7ac',r<1);lay('202538',r<.57);lay('c4cde2',r<.29)
 elif tag in ('stem','peg','bar','barend','plate'):
  lay(ink)
  if tag=='bar':
   lay(steel,band(v,.492,.618)|(v>.928))
   lay(navy,band(v,.65,.91)&(sn(v*190)>0))
   lay(gold,band(v,.58,.61))
  if tag=='plate':
   lay(steel,band(v,.634,.97)&(a<.064))
   lay('fff2cd',band(v,.683,.94)&(a<.057))
   lay('0b2253',poly(x,v,(-.048,.73),(.048,.73),(0,.909)))
   lay('fffcee',poly(x,v,(-.046,.766),(.046,.766),(0,.814)))
 elif tag=='mirror':
  lay(sea)
  d=abs(u-.5)
  lay(ink,d<.234)
  lay(ramp(.38+.44*nz,'6589ab','bce7fd','fdf6df'),(d<.173)&band(v,.115,.91))
  lay('fffde0',halo(b-.166,.013)*.84)
 elif tag=='mud':
  lay(cream)
  lay(ink,u>.61)
  lay(gold,band(v,.123,.177));lay(teal,band(v,.182,.224))
  edge(v-.224)
 elif tag in ('flankend','chassisend','frontend','mirrorend'):lay(sea*.76)
 else:lay(ink)
 return rgb
