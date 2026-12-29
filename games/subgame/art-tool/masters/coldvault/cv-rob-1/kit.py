# pressed field harness
def frame(c,u,v,w,h,b,r=7):
 c=Vector(c);u=norm(u);v=norm(v)
 pts=[]
 for sx,sy in [(1,1),(-1,1),(-1,-1),(1,-1)]:
  for f,g in ([(1,0),(0,1)] if sx*sy>0 else [(0,1),(1,0)]):
   pts.append(c+u*(sx*(w*.5-f*4))+v*(sy*(h*.5-g*4)))
 ribbon('metal',pts,u.cross(v),b,r,r,closed=True,k=6)
def tab(tag,fn,b,w,h,n=8,m=4,rev=False,t=7):
 # turned edge, narrow perimeter, rounded corners
 rows=[]
 for j in range(m+3):
  row=[]
  for i in range(n+3):
   u=clamp((i-1)/n);v=clamp((j-1)/m)
   dx=i==0 or i==n+2;dy=j==0 or j==m+2
   a=w*(u-.5);c=h*(v-.5)
   if (v==0 or v==1) and (u==0 or u==1):
    a-=sign(a)*3;c-=sign(c)*2
   d=-t if dx or dy else 0
   row.append(fn(a,c,d))
  rows.append(row)
 grid(tag,rows,b,rev,size=(w+2*t,h+2*t))
def plateY(x,z,fb):
 return fb*(mix(145,166,S(1145,1280,z))-S(1330,1410,z)*24-20*(x/108)**2)-(5 if fb<0 else 4)
for fb in [-1,1]:
 def pl(x,z,d):return (x,plateY(x,z,fb)+fb*d,z)
 # articulated canvas and piping
 mid=1264 if fb==-1 else 1258
 h=251 if fb==-1 else 277
 tab('plate',lambda x,y,d:pl(x,mid+y,d-2*G(abs(x)-101,4)-2*G(abs(y)-h/2+4,4)),body,218,h,18,18,fb>0,36)
 for row in range(5 if fb<0 else 6):
  z0=mid-h/2+35+row*44
  rows=[]
  for z,d in [(-14,0),(-14,6),(-12,9),(11,9),(13,7),(13,0)]:
   strip=[]
   for i in range(17):
    x=(i-8)*12
    zz=z0+z+1.4*sin(.034*x+row*2)
    strip.append(pl(x,zz,d+2*sin(pi*x/48)**2))
   rows.append(strip)
  grid('web',rows,body,fb>0,size=(196,45))
count('vest')
for s in [1,-1]:
 # adjusters over both shoulders
 sling=[(78,-155,1350),(80,-148,1370),(86,-136,1398),(91,-117,1412),(98,-98,1427),(103,-85,1447),(106,-61,1456),(108,-25,1465),(108,12,1466),(105,47,1463),(100,75,1451),(96,93,1436),(90,110,1411),(86,127,1401),(81,139,1381),(77,145,1359)]
 ribbon('canvas',[(s*x,y,z) for x,y,z in sling],(1,0,0),body,52,17)
 for fb in [-1,1]:
  u=(s,0,-.17);v=(.2*s,-fb*.51,.87)
  c=(s*87,fb*(138 if fb<0 else 130),1407)
  frame(c,u,v,58,38,body,9)
  ribbon('metal',[(s*x,c[1]+fb*9,1407-(x-87)*.19) for x in [60,114]],v,body,8,9,k=6)
  ribbon('web',[(s*80,c[1]+fb*4,1380),(s*87,c[1]+fb*4,1405),(s*95,c[1]-fb*14,1420),(s*102,c[1]-fb*46,1436)],u,body,36,8)
 # side strap with brass slides
 cir=[]
 for i in range(19):
  a=-1.08+i*.12
  cir.append((s*(182*cos(a)),128*sin(a)-1,1183+4*sin(a*2)))
 ribbon('canvas',cir,(0,0,1),body,52,17)
 for fb in [-1,1]:
  frame((s*157,fb*83,1184),(s*.75,-fb*.66,0),(0,0,1),40,57,body,8)
  ribbon('web',[(s*189*cos(a),fb*137*sin(a),1184) for a in [.25,.39,.55,.66]],(0,0,1),body,42,9)
 # hip flaps
 def pocket(x,z,d):
  a=1.26+x/145
  H=1035+z+x*.09
  rx,ry,cy=interp(block,H)
  return (s*(rx+23+d)*sin(a),cy-(ry+23+d)*cos(a),H)
 tab('welt',pocket,body,128,47,9,3,s<0,14)
 ribbon('welt',[pocket(x,26,1) for x in range(-70,71,20)],(0,0,1),body,10,10)
 # cuffs and lapel roll
 for i in range(3):
  stud((s*(355-7*i),3+7*i,1010+i*20),(.44*s,.88,-.1),8,arm)
 ribbon('welt',[(s*x,y,z) for x,y,z in [(103,-117,1258),(120,-118,1322),(130,-113,1368),(141,-96,1390),(118,-110,1386),(126,-100,1405),(102,-90,1434),(76,-47,1462)]],(s,0,0),body,[15,31,34,28,28,32,34,24],12)
ribbon('welt',[(x,-119+(x-122)*.52,1305+.19*(x-122)) for x in (104,126,148,168)],(0,0,1),body,14,9)
# vest points, a single belt exposed behind the skirt
tab('belt',lambda x,z,d:(x,-133+11*(x/76)**2-d,998+z),body,145,36,8,2,False,8)
frame((0,-140,998),(1,0,0),(0,0,1),49,35,body,7)
ribbon('metal',[(23,-147,998),(-4,-147,998)],(0,0,1),body,6,6,k=6)
for s in [-1,1]:
 def waist(x,z,d):
  j=z/126+.5
  a=x+39
  return (s*a,-137+14*(a/75)**2-d,994+j*140+max(0,37-abs(a)*1.25)*S(.45,0,j))
 tab('waist',waist,body,74,126,6,7,s<0,14)
for z in [1049,1086,1123]:stud((6,-138,z),(0,-1,0),7.5,body)
stud((-87,-116,1049),(-.39,-1,0),10,body)
count('kit')
collar=[cape[-1]]
for z,r in [(1486,84),(1506,84),(1515,78),(1528,74)]:
 collar.append([(r*sin(a),-r*1.11*cos(a),z-10*cos(a)) for a in [i*pi/20 for i in range(40)]])
grid('collar',collar,neck,False,True)
