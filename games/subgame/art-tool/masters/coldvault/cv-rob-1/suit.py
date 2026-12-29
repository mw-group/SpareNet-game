# trouser block, outside press line, flex creases and deep stacking above shoe
trousers=[(93,160,17,61,67),(122,160,14,63,68),(157,160,17,69,68),(203,157,20,64,62),(280,151,20,63,67),(364,143,14,68,75),(447,136,3,66,67),(515,130,-9,69,72),(553,124,-12,70,73),(613,121,-14,76,83),(715,113,-7,85,96),(782,106,-1,92,107),(837,99,1,99,116)]
bottom={}
for s in [1,-1]:
 rows=[]
 for j,z in enumerate([100,106,122,133,145,157,172,186,205,227,264,314,390,443,468,490,512,530,548,567,590,616,645,685,724,760,785,804,824]):
  x,y,rx,ry=interp(trousers,z)
  row=[]
  for i in range(28):
   a=(i-7)*tau/28;sn=sin(a);cs=cos(a)
   t=a-.1+(.10*sin(z*.017+s)*S(800,300,z))
   w=4*sin(5*t+.011*z)+2*sin(9*t-z*.009+s)+2*cos(3*t-.023*z)
   # folds around instep and knees swept on bias
   h=z+cs*max(0,32-(z-100)*.45)+sn*8*G(z-130,65)
   w+=G(z-161,54)*(10*sin(z*.127+2.6*sn+s*.6+1.4*cos(2*t))+4*cos(6*a+z*.099))
   h+=G(z-163,57)*10*sin(t*2+z*.039)+G(z-530,86)*15*sin(t+s+z*.025)
   w+=G(z-524,80)*(7*sin(.098*z+sn*3+s+cos(2*a))+5*cos(4*a-.069*z))*(1-.6*cs)
   w+=G(z-775,60)*(6*cos(z*.093+2*sn+1.6*cos(t*2)+s*.6))
   w=w*(1-.7*S(775,827,z))+8.2*G(sin(t),.164)
   w*=.68+.32*S(115,215,z)
   w=max(w,-3) if z<152 else w
   xx=x+(rx+w)*sn; yy=y-(ry+w)*cs
   if z<195: yy+=S(200,120,z)*(7-5*cs)
   if j==0:xx-=5*sn;yy+=5*cs
   if z>=785:
    if i<=4 or i>=24:
     d=i if i<=4 else i-28
     xx=mix(xx,0,S(784,824,z));yy=mix(yy,-27*d,S(784,824,z))
     h=mix(h,806+2*d*d,S(784,824,z))
    else:
     a2=(i-4)*pi/20
     xx=mix(xx,199*sin(a2),S(784,824,z));yy=mix(yy,-110*cos(a2)-8*sin(2*a2),S(784,824,z));h=mix(h,838-11*sin(a2),S(784,824,z))
   row.append((s*xx,yy,h))
  rows.append(row)
 # fold the lower trouser facing inwards to meet the shoe
 hem=[]
 for i,(x,y,z) in enumerate(rows[0]):
  a=(i-7)*tau/28
  hem.append((x-s*20*sin(a),y+21*cos(a),z+9))
 rows=[hem]+rows
 r=grid('trousers',rows,leg,s<0,True,(482,754),meta=s)
 bottom[s]=r[-1][4:25]
count('trousers')
# hips and jacket, open quarters, edge returns at the welt
block=[(835,195,114,0),(874,194,120,2),(930,189,127,3),(987,179,122,1),(1050,168,110,0),(1110,162,104,0),(1184,171,113,-1),(1257,188,127,-4),(1312,194,134,-4),(1380,202,122,0),(1410,207,100,0),(1448,175,76,0)]
def coat(i,z):
 a=tau*i/40;d=min(i,40-i);s=1 if i<=20 else -1
 rx,ry,cy=interp(block,z)
 f=S(833,851,z)
 # front opening: two turned edges
 if d<=6:
  opening=mix(.585,.286,S(845,1090,z))
  A=[0,.48*opening,opening-.06,opening,opening+.06,(opening+1.04)*.5,1.04][d]
  a=mix(d*tau/40,A,f)*s
 sn=sin(a);cs=cos(a)
 win=S(835,858,z)*(1-S(1050,1118,z))
 fold=win*([0,0,0,13,14,15,15][d] if d<=6 else 15)
 fold*=S(842,853,z)
 if d==3 and z<888:fold*=S(842,887,z)
 # tapered front rounded corners
 w=3.4*sin(9*a+.009*z)+2*sin(17*a+.014*z)+2.4*cos(13*a-.02*z)
 w+=G(z-1112,70)*5*sin(z*.078+sn*4+cos(a*3))
 w+=G(z-1254,113)*3*cos(9*a+z*.035)
 w*=.18+.82*S(2,6,d)
 if z>=1280 and 6<=d<=14:
  a2=(d-10)*pi/8
  return (s*(158-18*abs(sin(a2))+S(1280,1400,z)*29),cy+sin(a2)*ry*.735,z+max(0,z-1360)*.38*cos(a2))
 return ((rx+w+fold)*sn,cy-(ry+w+fold)*power(cs,.88),z+3*sin(5*a+z*.015)+S(875,851,z)*S(830,849,z)*(3 if d==3 else -4))
rows=[bottom[1]+bottom[-1][-2:0:-1]]
zlist=[842,849,855,864,883,911,938,960,979,988,1006,1027,1056,1086,1103,1118,1134,1153,1178,1206,1231,1256,1280,1300,1323,1347,1370,1390,1407]
for z in zlist:rows.append([coat(i,z) for i in range(40)])
j0=zlist.index(1280)+1
# front and back smoothly taper to the collar, cut into armscye
for j in range(j0,len(rows)):
 for s in [1,-1]:
  for d in list(range(6))+list(range(15,21)):
   x,y,z=rows[j][s*d]
   y*=1+S(1350,1410,z)*.075
   x+=s*(7 if d in [5,15] else 0)
   rows[j][s*d]=(x,y,z)
torso=grid('coat',rows,lambda x,y,z:leg(x,y,z) if z<975 else body(x,y,z),False,True,(1120,623),lambda i,j:j>=j0 and (6<=i<14 or 26<=i<34))
r=rows[-1]
cape=[r]
for j in range(1,6):
 p=[]
 for i in range(40):
  x,y,z=r[i];a=tau*i/40;t=j/5
  p.append((mix(x,77*sin(a),t),mix(y,-80*cos(a),t),mix(z,1462-8*cos(a),t)+17*sin(pi*t)))
 cape.append(p)
grid('yoke',cape,body,False,True,(802,102))
for s in [1,-1]:
 hole=[torso[j0][s*i%40] for i in range(6,14)]+[torso[j][s*14%40] for j in range(j0,len(rows)-1)]+[torso[-1][s*i%40] for i in range(14,6,-1)]+[torso[j][s*6%40] for j in range(len(rows)-1,j0,-1)]
 garment=[hole]
 for j,(x,y,z,rx,ry,tilt) in enumerate([(202,2,1351,80,91,.73),(209,3,1348,82,90,.65),(214,4,1341,80,88,.58),(221,6,1324,77,85,.49),(226,9,1308,74,84,.45),(235,13,1282,69,80,.4),(242,17,1254,67,76,.39),(247,19,1237,66,72,.39),(252,21,1220,68,72,.4),(255,21,1206,66,72,.4),(257,21,1190,66,71,.4),(261,19,1175,66,70,.4),(266,15,1161,68,68,.4),(273,11,1146,65,68,.41),(279,5,1130,65,67,.42),(285,-1,1116,64,65,.42),(292,-7,1102,62,64,.42),(299,-13,1085,60,62,.42),(309,-20,1065,58,61,.42),(322,-30,1036,55,58,.42),(333,-39,1011,53,55,.42),(342,-46,989,51,54,.42),(344,-48,984,51,54,.42),(344,-48,984,44,46,.42),(343,-48,991,42,44,.42)]):
  row=[]
  for i in range(28):
   a=(i-4)*tau/28;cs=cos(a);sn=sin(a)
   w=(3*cos(5*a+.022*z)+2*sin(8*a-.019*z+s)+2*cos(3*a+.054*z))*S(989,1080,z)
   w+=G(z-1171,71)*(7*sin(z*.119+2*cs+1.4*sin(3*a+s))+4*sin(5*a-.108*z))
   w+=G(z-1285,63)*5*sin(.078*z+3*sn+1.8*cos(2*a)+s)
   zz=-(rx+w)*cs*sin(tilt)+sn*ry*.24*S(1222,1100,z)*-1
   zz+=G(z-1173,102)*7*sin(2*a+.052*z+s)
   pt=(s*(x-(rx+w)*cs*cos(tilt)),y+(ry+w)*sn,z+zz)
   if j<3:
    org=V[hole[i]]
    pt=tuple(mix(c,k,[.54,.69,.85][j]) for c,k in zip(org,pt))
   row.append(pt)
  garment.append(row)
 grid('sleeve',garment,arm,s<0,True,(433,513),meta=s)
 cuff=[]
 for x,y,z,rx,ry in [(343,-46,994,41,43),(350,-52,971,41,43),(351,-53,967,40,42),(351,-53,967,33,34)]:
  cuff.append([(s*(x-rx*.92*cos(a)),y+ry*sin(a),z-rx*.41*cos(a)-ry*.26*sin(a)) for a in [i*tau/20 for i in range(20)]])
 grid('cuff',cuff,arm,s<0,True)
count('coat')
# glove-free hands, connect the finger webs to the palm
for s in [1,-1]:
 suffix=side(s)
 palm=[]
 for j,(z,x,y,rx,ry) in enumerate([(986,345,-48,29,33),(955,357,-59,28,33),(935,361,-65,26,34),(918,362,-71,26,41),(897,364,-77,25,46),(877,368,-76,21,48),(862,369,-75,18,48)]):
  row=[]
  for i in range(24):
   a=(i-1)*tau/24;sn=sin(a);cs=cos(a)
   px=x+rx*power(sn,.65)+cs*3
   py=y-ry*power(cs,.85)
   pz=z-cs*(8 if j<3 else 3)
   if j>=3:px-=S(0,.85,cs)*S(0,-.8,sn)*7
   if j==6:
    d=i if i<=10 else 22-i
    t=clamp((d-1)/8)
    py=-122+94*t
    px=369+6*cos(t*pi)+(14 if i<=10 else -14)*(1-.16*cos(8*t*pi))
    if i in [0,22,10,12]:px=369+6*cos(t*pi)+(8 if i<=10 else -8)
    if i in [23,11]:px=369+6*cos(t*pi)
    pz=z-6*sin(pi*t)+5*t
   row.append((s*px,py,pz))
  palm.append(row)
 pr=grid('skin',palm,lambda x,y,z:blend('arm2'+suffix,'hand'+suffix,S(983,938,z)),s>0,True,(222,126),lambda i,j:19<=i<23 and 3<=j<5)
 for f in range(5):
  t=f==4
  if not t:
   a=1+2*f
   start=[pr[-1][a+i] for i in range(3)]+[pr[-1][11] if f==3 else vertex((s*(375-3.25*(f+1)),-122+23.5*(f+1),857+2*f),'hand'+suffix)]+[pr[-1][22-a-i] for i in [2,1,0]]+[pr[-1][23] if f==0 else vertex((s*(375-3.25*f),-122+23.5*f,857+2*(f-1)),'hand'+suffix)]
   if f==0:start=start[:7]+[pr[-1][22],pr[-1][23],pr[-1][0]]
   if f==3:start=start[:3]+[pr[-1][10],pr[-1][11],pr[-1][12]]+start[4:]
   x,y,z=375-3.8*f,-110+23.5*f,[854,849,850,860][f]
   rad=[11.6,11.9,11,10][f];length=[84,90,84,71][f]
   path=[(x,y,z),(x-4,y-1,z-length*.38),(x-8,y-2,z-length*.53),(x-18,y-4,z-length*.76),(x-34,y-7,z-length)]
   bone='index' if f==0 else 'fingers'
  else:
   start=[pr[3][i] for i in range(19,24)]+[pr[4][23]]+[pr[5][i] for i in range(23,18,-1)]+[pr[4][19]]
   path=[(340,-102,897),(332,-116,884),(320,-132,863),(320,-138,846),(328,-141,823)]
   rad=15;bone='thumb'
  def finger(x,y,z):
   k=blend(bone+'1'+suffix,bone+'2'+suffix,S(path[2][2]+11,path[2][2]-11,z))
   return blend('hand'+suffix,k,S(path[0][2]+11,path[1][2]+5,z))
  ph=[start]
  for u,diam in [(0,1.06),(.19,.94),(.34,.925),(.46,1),(.54,.98),(.64,.875),(.76,.86),(.85,.81),(.93,.70),(.98,.48),(1,0)]:
   idx=min(3,int(4*u));pt=Vector(path[idx]).lerp(Vector(path[idx+1]),4*u-idx)
   if t:
    X=norm((1,-.32,-.34+.67*u));Y=norm((.04,.81,-.78+.62*u))
    diam*=1.36-.44*S(0,.52,u)
   else:
    k=.1+.57*S(.28,.92,u);X=Vector((cos(k),0,-sin(k)));Y=Vector((0,1,0))
   row=[]
   for i in range(len(start)):
    a=i*tau/len(start)-pi/4
    if t:a=i*tau/len(start)+3.06
    p=pt+rad*diam*(X*cos(a)+Y*sin(a)*.90)
    row.append((s*p.x,p.y,p.z))
   if t and u<.3:
    row=[tuple(mix(a,b,.51+u) for a,b in zip(V[v],point)) for point,v in zip(row,start)]
   ph.append(row)
  grid('thumb' if t else 'digit',ph,finger,s>0,True,(73,92),meta=f)
  if s==1 and f==2:
   mid=Vector(path[0]).lerp(Vector(path[1]),.62)
   grid('gold',[[mid+Vector((r*cos(i*tau/14),r*sin(i*tau/14),dz-.11*r*cos(i*tau/14))) for i in range(14)] for dz,r in [(-5,10),(-4,13),(4,13),(5,10)]],finger,False,True)
count('hands')
# oxford: welt with lifted toe, instep and heel
for s in [1,-1]:
 def shoe(x,y,z):return (s*(165+x-y*.128),y,z)
 shape=[(-200,0),(-191,41),(-162,55),(-120,58),(-80,55),(-37,47),(0,49),(44,49),(76,44),(91,27),(96,0)]
 shoeRows=[]
 for j,(z,scale,fy,by) in enumerate([(4,.947,-197,94),(8,1,-200,96),(19,1,-200,96),(21,.96,-198,94),(24,1,-201,96),(30,1,-201,96),(33,.92,-195,90),(43,.93,-195,91),(56,.90,-192,90),(68,.82,-182,89),(79,.75,-150,87),(89,.74,-109,84),(107,.81,-85,80),(128,.82,-59,70),(149,.74,-37,63)]):
  row=[]
  for i in range(36):
   a=tau*i/36
   y=fy+(by-fy)*(.5-.5*cos(a))
   rx=interp(shape,(y-fy)/(by-fy)*296-200)[0]
   x=rx*scale*sign(sin(a)) if i%18 else 0
   h=z+S(-126,-200,y)*max(0,13-z*.14)
   h+=G(y+33,47)*max(0,14-z*.28)-4*S(-40,5,y)*S(29,8,z)
   h+=S(-60,-130,y)*S(49,80,z)*(-9)
   if j>8:h+=3*sin(a*5)*G(y+80,45)
   row.append(shoe(x,y,h))
  shoeRows.append(row)
 grid('sole',shoeRows[:7],leg,s<0,True,(720,56))
 grid('leather',shoeRows[6:],leg,s<0,True,(636,151))
 grid('tread',[[shoe(0,-45,9)]*36,shoeRows[0]],leg,s<0,True,(428,90))
 for i in range(4):
  y=-113+14*i;z=90+i*11
  for d in [-1,1]:
   pts=[shoe(d*(22-44*t),y+11*t,z+8*t+6*sin(t*pi)+d*2) for t in [0,.25,.5,.75,1]]
   ribbon('lace',pts,(0,1,1),leg,6.5,6,k=5)
count('shoes')
