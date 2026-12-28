"""Retopology in millimetres. Each loop carries the landmarks of the three painted elevations.
0 is anterior, positive angles turn toward the character's right (+X)."""
import math
from math import pi,sin,cos,sqrt
import numpy as np
V=[]; W=[]; F=[]
def sat(x):return max(0,min(1,x))
def mix(a,b,t):return a+(b-a)*t
def lin(t,*pairs):
 return float(np.interp(t,pairs[::2],pairs[1::2]))
def bone(a,b=None,t=0):
 if not b:return {a:1.}
 t=sat(t)
 return {k:v for k,v in [(a,1-t),(b,t)] if v>.00001}
def side(b):return 'R' if b>0 else 'L'
def add(p,w):
 V.append(tuple(p)); W.append(w)
 return len(V)-1
def ink(x,y,bx=None,by=None,b=0,sx=0,sy=0,sw=0,k=1):
 return np.array([x,y,bx if bx!=None else x,by if by!=None else y,b,sx,sy,sw,k,0,0,0],float)
def pt(i,d):return (i,d)
def setk(a,k):
 d=a[1].copy();d[8]=k
 return a[0],d
def mark(a,u,v):return (a[0],(u,v),a[1])
def tri(a,b,c,mat=0):
 F.append(([a[0],b[0],c[0]], [a[1],b[1],c[1]], [a[2],b[2],c[2]], mat))
def quad(a,b,c,d,flip=None,mat=0):
 if flip==None:
  dist=lambda r,s:sum((x-y)**2 for x,y in zip(V[r[0]],V[s[0]]))
  flip=dist(b,d)<dist(a,c)
 if flip:tri(a,b,d,mat);tri(b,c,d,mat)
 else:tri(a,b,c,mat);tri(c,d,a,mat)
# Rectangular strips, including transitions between different loop densities.
def strip(A,B,rect,cut=None,rotate=False,offset=0):
 x,y,w,h=rect
 na,nb=len(A),len(B)
 def p(r,i,lo):
  j=(i+round(offset*len(r)))%len(r)
  u=i/len(r)
  return mark(r[j],x+w*(lo if rotate else u),y+h*(u if rotate else lo))
 i=j=0
 while i<na or j<nb:
  u=(i+1)*nb-(j+1)*na
  skip=cut and cut((i+round(offset*na))%na)
  a=p(A,i,0);c=p(B,j,1)
  if abs(u)<.501*min(na,nb):
   if not skip:quad(a,p(A,i+1,0),p(B,j+1,1),c)
   i+=1;j+=1
  elif u<0:
   if not skip:tri(a,p(A,i+1,0),c)
   i+=1
  else:
   if not skip:tri(a,p(B,j+1,1),c)
   j+=1
def cap(A,C,rect):
 x,y,w,h=rect
 def p(i):
  u=i*2*pi/len(A)
  return mark(A[i%len(A)],x+w*(.5+.5*sin(u)),y+h*(.5-.5*cos(u)))
 for j in range(len(A)):tri(p(j),p(j+1),mark(C,x+w*.5,y+h*.5))
def part(msg):print(msg,len(V),'verts',len(F),'tris')
def head():
 # facial relief, from flowing forelock through the plane of the nose to the chin.
 # section = concept y, absolute x of silhouettes, y at each corresponding contour, back extent
 rows=[
 (98,[0,15,29,43,57,70,79,85],[-145,-144,-139,-132,-118,-100,-71,-36],63),
 (114,[0,16,35,54,73,91,108,117],[-179,-186,-185,-169,-153,-146,-105,-44],99),
 (128,[0,15,35,54,75,96,115,122],[-169,-180,-177,-162,-150,-145,-99,-34],112),
 (137,[0,14,31,51,74,97,113,120],[-166,-173,-170,-158,-139,-137,-99,-32],119),
 (147,[0,14,27,47,72,95,112,125],[-168,-166,-159,-148,-134,-139,-105,-28],116),
 (159,[0,13,26,46,73,93,117,142],[-178,-159,-138,-122,-126,-147,-102,-35],108),
 (170,[0,14,27,47,78,96,123,144],[-193,-163,-152,-151,-152,-133,-102,-33],109),
 (181,[0,16,28,46,67,89,116,133],[-211,-189,-162,-144,-142,-103,-76,-23],118),
 (187,[0,15,26,42,62,80,100,116],[-200,-187,-158,-149,-136,-92,-69,-13],129),
 (195,[0,14,25,38,58,73,93,111],[-173,-169,-163,-153,-126,-93,-58,2],137),
 (202,[0,14,26,38,54,70,91,118],[-149,-152,-160,-152,-124,-89,-57,3],142),
 (208,[0,14,26,36,49,66,95,122],[-167,-166,-156,-142,-114,-95,-63,2],140),
 (218,[0,13,23,32,46,63,93,113],[-173,-169,-157,-127,-102,-89,-58,8],125),
 (225,[0,12,22,31,45,62,83,98],[-159,-155,-139,-106,-94,-86,-44,2],83)]
 A=[];uvs=[102,129,153,168,184,204,222,241,251,263,274,283,296,306]
 for j,(y,xs,ds,back) in enumerate(rows):
  R=[]
  for i in range(24):
   g=i if i<=12 else i-24; a=abs(g);b=1 if g>=0 else -1
   x=xs[min(7,a)]
   dep=ds[min(7,a)]
   if a>7:
    t=(a-7)*pi/10
    ripple=sin(10*t+.25*y+b*.7)
    x=(x+5*ripple)*cos(t)
    dep+=(back-dep)*sin(t)+sin(t)*3*ripple
   if a>=5 and a<=7:
    x+=2.2*sin(.18*y+g)
    dep+=3*cos(.19*y+g)
   z=1576+(159-y)*2.16
   if j in [0,1,2]:
    z+=6*sin(g*.63+j*.6)
   if a>4:z+=min(1,(a-4)*.44)*(sin(.86*g+y*.08)*5-4)
   if a<5 and y>=195:z+=sat((a-1)*.35)*sat((y-195)/22)*11
   if a<4 and j in [4,6]:z+=(1 if j==4 else -1)*(-3 if a==2 else 2)
   if a==0 and j==7:z-=3
   xx=x*b+(2*sin(y*.1) if j<3 else 0)
   if i==12:xx=0
   # cheeks and lower lip follow the jaw while curls stay anchored to the skull
   jw=lin(y,194,0,200,.12,208,.81,218,.92,225,.80)*lin(a,1,1,2,.86,3,.58,4,.18,5,0)
   w=bone('head','jaw',jw)
   if a>4:
    blend=lin(a,4,0,5,.49,6,.61,8,1)*lin(y,117,0,159,.22,208,.56,225,.76)
    w={'chest':blend*.24,'neck':blend*.76,'head':1-blend}
   if a<=4 and y>=195:
    mild=lin(y,195,0,202,.02,218,.072,225,.14)
    w={k:v*(1-mild) for k,v in w.items()}
    w['neck']=mild
   idx=add((xx,dep,z),w)
   # separate registration of the two flanks of the asymmetrical hairstyle
   center=311.2 if y<190 else 311.6
   wide=lin(y,98,40,114,52,128,53,137,52,147,55,159,62,170,62,181,57,187,53,195,46,202,47,208,49,218,48,225,42)
   xf=center+b*(x/2.35 if a<5 else mix(xs[4]/2.35,wide,sat((a-4)/3)) )
   if a==5:xf=center+b*(xs[4]/2.35+6)
   if a==6:xf=center+b*(wide-5)
   if a==7:xf=center+b*(wide-2)
   if a>7:xf=center+b*(wide-2)
   xr=1233-b*cos((max(7,a)-7)*pi/10)*lin(y,98,37,117,50,140,54,156,61,171,60,185,55,202,51,212,44,218,33,225,29)
   sy=min(y,213) if a>=5 and y>210 else y
   sx=lin(a,4,732,5,738,6,749,7,766,8,789,9,804,10,810) if y>122 else 760+dep*.39
   sw=lin(a,5,0,6,.76,7,1,8,.89,9,.23,10,0)
   # Avoid the face in the profile image
   sx=max(736,sx) if y>132 else sx
   if a==12:xr=1233
   d=ink(xf,y,xr,min(y,221),int(a>=8),sx,sy,sw*lin(y,98,0,114,.55,126,1,208,1,225,0),1)
   if a>4 and j>=9:d[8]=lin(j,9,1,12,.95,13,.71)
   if a<4 and j==13:d[8]=.88
   R.append(pt(idx,d))
  if j:
   def cut(t):return j in (5,6) and t in (2,3,20,21)
   strip(A[-1],R,(6,uvs[j-1],644,uvs[j]-uvs[j-1]),cut,offset=.5)
  A.append(R)
 # socket rim, luminous lenticular patches inset directly in the face
 for b in [1,-1]:
  loop=[(3,4),(4,4),(4,5),(4,6),(3,6),(2,6),(2,5),(2,4)]
  pos=lambda i,j:(328+b*644*i/24,uvs[j])
  B=[mark(A[j][b*i],*pos(i,j)) for i,j in loop]
  L=[]
  for i in range(8):
   phi=pi*i/4;u=sin(phi); v=-cos(phi)
   x=b*(44+12.8*u)
   k=add((x,-144+4*u+2*abs(v),1576-v*13),bone('head'))
   d=ink(311.2+b*(17.9+5.35*u),158.4+5.35*v)
   d[9:]=[u,v,1]
   L.append(mark(pt(k,d),pos(3,5)[0]+b*13*u,pos(3,5)[1]+8.7*v))
  d=ink(311.2+b*17.9,158.4);d[11]=1
  C=mark(pt(add((44*b,-150,1576),bone('head')),d),*pos(3,5))
  for i in range(8):
   quad(B[i-1],B[i],L[i],L[i-1])
   def hot(j):
    u=sin(j*pi/4);v=-cos(j*pi/4)
    return mark((L[j][0],L[j][2]),612+32*b+21*u,518+21*v)
   tri(hot(i-1),hot(i),mark((C[0],C[2]),612+32*b,518),1)
 # narrow, wavy candle, rolled rim and dark hollow
 last=A[0];uy=102
 for y,z,r,n,cx,vy in [(82,1744,60,12,-5,78),(60,1789,51,12,-7,47),(37,1837,52,12,-8,15),(31,1843,45,12,-8,6)]:
  R=[]
  for i in range(n):
   a=2*pi*i/n
   rad=r+2*sin(a*3+1.3)+1.6*sin(a*5+y*.1)
   h=lin(y,32,1,82,.45)*(7*sin(a+.1)-5*cos(a*2-.3))
   idx=add((cx+sin(a)*rad,-27-cos(a)*rad,z+h),bone('head'))
   R.append(pt(idx,ink(308+sin(a)*(r*.422),max(35,y-h*.39),1233-sin(a)*r*.422,max(36,y-h*.39),sat(.5-cos(a)*1.8),k=1.04 if y<40 else 1)))
  strip(R,last,(6,vy,644,uy-vy),offset=.5)
  last=R;uy=vy
 A0=[pt(v,ink(321,41,k=1.13)) for v,d in last]
 for j,(n,cx,cy,z,r,k,vy) in enumerate([(8,-8,-26,1832,29,.87,18),(6,-8,-26,1834,8.6,.46,32),(4,-7,-25,1857,7,.25,51),(4,-1,-24,1870,6.4,.3,69),(4,12,-24,1874,6.2,.4,86)]):
  R=[]
  for i in range(n):
   a=2*pi*i/n;theta=[0,0,.16,.72,1.3][j]
   xx=cx+r*sin(a)*cos(theta);zz=z-r*sin(a)*sin(theta)
   R.append(pt(add((xx,cy-r*cos(a),zz),bone('head')),ink(312,360,k=k) if j>=1 else ink(327,37,k=k)))
  strip(A0,R,(554,340 if j==0 else 340+lasty,118,vy-(0 if j==0 else lasty)))
  lasty=vy;A0=R
 cap(R,pt(add((22,-24,1880.970597),bone('head')),ink(341,461,k=.72)),(554,438,34,34))
 return A[-1]
def torso(H):
 T=[]
 # paint y, z, x radius, front/back radii, chart row
 spec=[(231,1406,92,82,91,336),(240,1401,148,103,113,351),
       (254,1377,221,118,117,369),(290,1324,210,142,126,407),
       (333,1240,184,152,128,451),(365,1167,161,142,119,485),
       (389,1109,167,145,131,507),(407,1077,149,131,115,524),
       (413,1065,155,139,122,535),(432,1024,161,145,129,555),(438,1014,158,141,126,562)]
 prev=H;yu=319
 for j,(y,z,rx,rf,rb,v) in enumerate(spec):
  R=[]
  for i in range(16):
   g=i if i<=8 else i-16;a=abs(g);b=1 if g>=0 else -1
   t=g*pi/8;x=rx*sin(t)
   dep=-cos(t)*(rf if a<4 else rb)
   h=z
   if j==0:
    dep-=11
    if a<3:h-=7
   if j==1 and a<2:h-=11
   if j==1 and a==4:h+=6
   if j==1 and a>6:h-=16
   if j>=2 and j<=4 and 3<=a<=5:
    x=b*[[199,223,199],[199,227,199],[161,165,161]][j-2][a-3]
    dep=(a-4)*[68,90,66][j-2]
    h+=[[9,17,9],[0,0,0],[11,10,11]][j-2][a-3]
   if j in [5,6]:
    q=sin(t*7+1.83*j)
    h+=7*q; dep-=cos(t)*q*8
   if j<2:
    w=bone('chest','neck',[.61,.22][j])
   elif j<=4:
    w=bone('chest','arm'+side(b),lin(abs(x),135,0,161,.22,225,.495))
   elif j<=7:w=bone('chest','spine',lin(z,1077,.78,1167,.2))
   else:w=bone('spine','hips',lin(z,1014,.34,1065,.08))
   idx=add((x,dep,h),w)
   width=[48,69,89,81,71,64,67,60,61,62,62][j]
   xf=312+sin(t)*width;yf=y
   bw=sat(.5-cos(t)*1.95)
   xr=1227-sin(t)*width;yr=y
   if 2<=j<=4 and a in (3,4,5):
    ssh=[[(76,257),(82,246),(76,257)],[(75,290),(83,290),(75,290)],[(65,330),(66,332),(65,330)]][j-2][a-3]
    xf=311+b*ssh[0];xr=1228-b*ssh[0]; yf=yr=ssh[1]
    if j==4:yr=350
   k=1 if j else .77
   if 3<=a<=5 and 4<=j<=6:k*=.78 if a==4 else .94
   if a==4 and j>=7:k*=.84
   sw=.77 if a==4 and j==2 else 0
   R.append(pt(idx,ink(xf,yf,xr,yr,bw,780 if j>=2 else 765,245 if j<=2 else 275,sw,k)))
  strip(prev,R,(6,yu,534,v-yu),lambda i:j in (3,4) and i in (3,4,11,12),offset=.5)
  prev=R;yu=v
  T.append(R)
 return T
def sleeve(T,b):
 # Shoulder loops shared with the trunk. Rolled cuffs then exposed tallow.
 K=side(b)
 R=[T[j][i*b] for i,j in [(3,3),(3,2),(4,2),(5,2),(5,3),(5,4),(4,4),(3,4)]]
 xa=665;ya=6 if b>0 else 173
 # length along humerus, radii, lateral shift, shoulder-to-wrist paint landmarks, rolled folds
 rows=[(69,75,77,0,96,291,32,43),(147,71,67,0,106,318,28,87),
       (201,70,71,1,117,335,30,117),(235,76,76,1,122,345,34,139),
       (301,66,71,1,133,366,30,176),
       (333,66,68,-2,138,377,31,196),(353,59,63,-2,141,384,28,209),
       (360,77,76,0,144,389,33,217),(387,83,81,2,151,399,34,235),
       (413,72,71,0,158,408,33,252),(423,46,48,1,161,414,20,266),
       (465,43,42,0,169,431,17.5,289),(520,33,34,-1,188,456,14,318),
       (570,27,27,0,200,472,12,353)]
 xu=0
 for j,(l,rx,ry,off,px,py,pw,v) in enumerate(rows):
  Q=[]
  for i in range(8):
   t=i*pi/4
   u=sin(t);c=cos(t)
   shift=(sin(2*t+j*1.36)*9.5+u*6) if j in [2,3,4,5,6] else 3*u if j in (8,9,10,11) else 0
   dl=l+shift
   bulge=sin(t*3-j*1.35)*4 if 1<j<10 else 0
   width=(rx+bulge)*u+off
   x=227.9+dl*.606+width*.794
   z=1328.9-dl*.792+width*.608
   dep=-max(0,dl-300)*.117-c*(ry+bulge)
   if j==0:
    x+=7-19*min(0,u)
    z+=6*min(0,u)
   if j==1:x+=max(0,-u*14)
   if j==0 and u>0:z+=u*12
   if l<201:
    w=bone('chest','arm'+K,lin(x,120,.045,335,.965)+.1*j)
   elif l<520:w=bone('arm'+K,'fore'+K,lin(l,206,0,272,.24,301,.49,334,.78,386,1))
   else:w=bone('fore'+K,'hand'+K,lin(l,510,0,570,.44))
   idx=add((x*b,dep,z),w)
   # arm inclinations and cuffs registered in the front and back paintings
   cx=311.5+1.8*b
   dx=px+.70*pw*u;dy=py-.515*pw*u
   if j>=10:
    dx=px+.68*pw*u;dy=py-.51*pw*u
   xf=cx+dx*b
   xr=1227-b*(dx+(0 if b>0 else -1))
   k=1-.095*max(0,-u)
   if i in (5,6,7) and j<3:k*=.72+.08*j
   if j==10:k*=.8
   if j==11:k*=1.07
   if j<2 and i==5:xr-=b*5
   sw=lin(u,-1,.1,-.7,.02,0,0,.707,.27,1,1)
   sy=lin(py,291,271,318,310,335,334,366,360,384,377,389,382,408,404,414,416,431,433,456,457,472,470)
   sx=lin(py,291,782,334,778,384,778,414,773,472,772)-c*pw*.85
   Q.append(pt(idx,ink(xf,dy,xr,dy,sat(.5-c),sx,sy,sw,k)))
  strip(R,Q,(xa+xu,ya,v-xu,155),rotate=True,offset=.75)
  xu=v;R=Q
 return R
def hands(R,b):
 K=side(b)
 xa=686 if b>0 else 858
 def hv(l,u,y,w=1):
  return add((b*(573.32+.607*l+.795*u),-31.59+y-.112*l,877.46-.794*l+.607*u),bone('fore'+K,'hand'+K,w))
 def shade(u,l,f,k):
  px=201+.266*l+.32*u
  py=472+.35*l-.215*u
  return ink(312+b*px,py,1227-b*px,py,f,771,472,0,k)
 H=[];yp=812
 for j,(l,r,h,vy) in enumerate([(28,33,26,831),(61,48,27,855),(82,50,23,871),(100,48,18,891)]):
  A=[]
  for i in range(8 if j<3 else 10):
   if j<3:
    t=i*pi/4;u=sin(t);c=cos(t)
    ll=l+u*5
    xx=r*u
    yy=-h*c
    if j==1 and i in (1,2,3):xx+=5
    if j==2 and i in (1,2,3):xx-=5
   else:
    u=[0,.5,1,1,.5,0,-.5,-1,-1,-.5][i]
    c=1 if i in (8,9,0,1,2) else -1
    xx=u*(r-2);yy=-h*c*(1-.32*u*u)
    ll=l-8*u*u+5*u
   k=(1-.18*abs(u))*(.9 if j==3 else 1)
   A.append(pt(hv(ll,xx,yy,.82 if j==0 else 1),shade(xx,ll,sat(.5-c),k)))
  strip(R,A,(xa,yp,160,vy-yp),lambda i:j==2 and i in (1,2),offset=.5)
  H.append(A);R=A;yp=vy
 # Each digit branches from a shared knuckle, curling slightly towards the palm
 for j in range(5):
  if j<4:
   front=[-2,-1,0,1,2];back=[7,6,5,4,3]
   A=[R[front[j]],R[front[j+1]],R[back[j+1]],R[back[j]]]
   u0=-36+24*j
   end=[(156,-61),(184,-31),(191,9),(173,49)][j]
   base=[88,99,101,98][j]
   rad=[10.3,11.6,12,11][j]
  else:
   A=[H[2][1],H[1][1],H[1][2],H[1][3],H[2][3],H[2][2]]
   u0=55;end=(120,87);base=66;rad=12.5
  ex=xa+j*34.5;ey=904
  A=[pt(v,ink(481,448,k=.78)) for v,d in A]
  for n,(t,k,vy) in enumerate([(.25,.98,934),(.63,.89,973),(.92,.68,996)]):
   Q=[]
   l=mix(base,end[0],t);u=mix(u0,end[1],t)
   R0=rad*k
   for r in range(4):
    du=[-1,1,1,-1][r]*R0*.89
    yy=[-1,-1,1,1][r]*R0
    y=yy-(16+abs(j-2)*4)*t**2+3*sin(t*pi)
    ll=l-(end[1]-u0)/(end[0]-base)*du*.64
    if j==4:
     ll=l-du*.7;y-=6;yy*=.95
    # Finger lights painted in broad sweeps sampled from warm wax
    xp=480+21*t
    yp=443+21*t
    d=ink(xp+du*.17,yp-du*.15,k=(.94+.12*sin(t*pi))*(.93 if yy>0 else 1.08))
    Q.append(pt(hv(ll,u+du,y),d))
   strip(A,Q,(ex,ey,22,vy-ey))
   ey=vy;A=Q
  C=pt(hv(*end,-(18+abs(j-2)*4) if j<4 else -29),ink(483,449,k=.89))
  cap(A,C,(ex,1007,22,11))
def skirt(A):
 # fold locations registered to the apron painting, front fastened to back
 hem=[708,681,684,702,697,681,685,694,
      675,685,682,696,691,680,698,672,
      690,704,694,680,678,696,680,681,
      673,684,676,700,685,694,668,673]
 # amplitude around the fluted hem, in mm
 folds=[16,-10,4,-16,12,1,-12,13,0,-10,8,-15,12,-9,10,-19,
        5,16,-10,2,-14,11,-14,12,0,-8,14,-10,12,-9,-1,-13]
 uy=574
 for j,(z,r,rf,rb,y,vy) in enumerate([(967,177,160,146,463,606),(842,203,185,172,530,672),
       (730,216,195,188,590,733),(600,243,213,204,650,795),(539,251,221,216,690,838),
       (543,234,201,194,696,860)]):
  if j==2:continue
  R=[]
  for i in range(32):
   a=i if i<=16 else i-32
   t=i*pi/16
   u=sin(t);c=cos(t)
   am=[.42,.74,.86,.94,1,.96][j]
   wave=folds[i]*am*1.18
   x=(r+wave)*u
   dep=-( (rf if c>0 else rb)+wave )*c
   if 1<=i<=3 and j<=2:dep-=[10,20,4][j]
   dz=(687-.82*hem[i]-.09*(hem[i-1]+hem[(i+1)%32]))*[0,.12,.3,.65,1,1][j]*1.86
   if j==5:dz+=3
   h=z+dz
   wleg=lin(h,490,1,565,.99,660,.83,832,.39,967,.06)
   wr=lin(x,-95,0,-44,.15,44,.85,95,1)
   w={'hips':1-wleg,'legL':wleg*(1-wr),'legR':wleg*wr}
   # reduce hem tracking at the centre, in the lee of a step
   if j==0:w={'hips':.85,'spine':.15}
   # Carry the train with the spine when the thighs double back under it
   if j>=1 and c<0:
    lift=lin(c,-1,.356,-.66,.32,-.4,.17,-.2,0)*lin(j,1,.64,3,1,5,1)
    w={name:weight*(1-lift) for name,weight in w.items()}
    w['spine']=lift
   idx=add((x,dep,h),w)
   width=[71,85,95,109,112,112][j]
   srcy=y if j<3 else (y+.22*(hem[i]-687) if j==3 else hem[i]-5 if j==4 else hem[i]+1)
   sw=lin(abs(c),0,1,.38,.42,.62,0)*lin(y,438,0,465,.82,530,1,650,.87,690,0)
   sx=lin(y,438,1224,465,1227,530,1230,650,1233,690,1231)-c*width*.91
   d=ink(311+width*u,srcy,1225-width*u*1.015,srcy,sat(.5-c*1.86),sx,min(659,srcy),sw,k=(1+wave*.0063)*(1-.09*sw) if j<5 else .88)
   if j>=3:
    d[9:]=[0,(.2,1,1.2)[j-3],-1]
   R.append(pt(idx,d))
  if j==0:
   for _,d in A:d[5:7]=[1227,438]
  if j==5:final=A
  drops=[3,7,12,18,22,25,28]
  strip(A,R,(6,uy,666,vy-uy),lambda i:j==5 and i in drops,offset=.5)
  uy=vy;A=R
 for m,i in enumerate(drops):
  base=[final[i],final[i+1],A[i+1],A[i]]
  center=np.mean([V[v] for v,d in base],axis=0)
  z=min(V[v][2] for v,d in base)-9
  height=[62,41,52,42,57,48,66][m]
  t=(i+.5)*pi/16
  x,y=center[:2]
  ex=6+55*m;ey=874
  dropw={k:sum(W[v].get(k,0) for v,d in base)/4 for k in set().union(*(W[v] for v,d in base))}
  B=[pt(v,ink(248,700)) for v,d in base]
  for j,(r,dz,vy) in enumerate([(9,0,895),(13,height-23,927),(11,height-9,941)]):
   Q=[]
   for n in range(4):
    u= -1 if n in (0,3) else 1
    c=1 if n<2 else -1
    idx=add((x+r*(cos(t+.24)*u+sin(t+.24)*c)+sin(t)*j*2,y+r*(sin(t+.24)*u-cos(t+.24)*c)-cos(t)*j*2,z-dz),dropw)
    Q.append(pt(idx,ink(250+u*4,[691,700,708][j],k=.83 if c<0 else 1)))
   strip(B,Q,(ex,ey,43,vy-ey));ey=vy;B=Q
  cap(B,pt(add((x+4*sin(t),y-4*cos(t),z-height),dropw),ink(250,711,k=.98)),(ex,953,41,34))
 # underside of hem returns to the tops of the trousers
 B=[]
 for i in range(16):
  u=sin(i*pi/8);c=cos(i*pi/8); x=201*u
  w=W[A[2*i][0]].copy()
  if 'spine' in w:
   share=w['spine']*.18;w['spine']-=share;w['hips']+=share
  idx=add((x,-159*c,599-14*abs(u)),w)
  B.append(pt(idx,ink(277,761,k=.66)))
 inner=[pt(v,ink(275,743,k=.7)) for v,d in A]
 strip(inner,B,(6,999,666,19))
 return B
def legs(B):
 middle=pt(add((0,0,603),{'legL':.48,'legR':.48,'hips':.04}),ink(269,742,k=.49))
 for b in (1,-1):
  K=side(b)
  A=[B[2*b],B[3*b],B[4*b],B[5*b],B[6*b],B[7*b],B[8],middle,B[0],B[b]]
  A=[pt(v,ink(312+b*43,734,1225-b*43,734,.5,765,735,.2,.32)) for v,d in A]
  xa=686 if b>0 else 858;uy=340
  spec=[ # z, x radius, toe, heel, y, v
  (526,76,98,64,694,379),(480,71,93,57,721,410),(442,66,78,57,739,433),
  (379,71,78,70,767,470),(290,57,58,66,807,519),(258,68,68,71,824,542),
  (225,51,54,58,844,562),(217,59,63,66,850,573),(193,55,59,60,860,590),
  (136,51,66,57,894,624),(106,62,83,65,913,645),
  (85,68,158,70,929,675),(72,79,202,75,942,706),
  (48,82,213,78,958,732),(29,83,213,79,968,749),
  (11,85,216,80,974,768),(0,82,213,76,979,782)]
  for j,(z,r,f,h,y,vy) in enumerate(spec):
   if j in (8,15): continue
   R=[]
   for i in range(10):
    t=i*pi/5
    u=sin(t);c=cos(t)
    if j>=11:
     # superelliptic toe box, widened outside the ball of the foot
     c=math.copysign(abs(c)**.72,c)
     u=math.copysign(abs(u)**.78,u)
    rx=r*u*(1 if j<11 else 1.03+.11*c)
    x=(116+rx+max(0,f-99)*.084*max(0,c))*b
    dep=(h-f)*.5-c*(h+f)*.5
    dz=0
    if j==5:dz=7*sin(t*2+b*1.44)
    if j==10:dz=-7*c+5*sin(t*2)
    if j==11:dz=7*c
    if j==12:dz=3*c
    if j==14:dz=-3*c
    if j==16:dz=max(0,c-.55)*14
    if z>=290:w=bone('leg'+K,'shin'+K,lin(z,378,1,442,.81,480,.50,526,.24,579,0))
    else:w=bone('shin'+K,'foot'+K,lin(z,48,1,72,.92,106,.48,136,.13,193,0)+max(0,c)*lin(z,40,0,78,.25,105,.1,136,0))
    idx=add((x,dep,z+dz),w)
    # boots take the laces from the front, lateral leather and welt from profile
    ctr=312+b*lin(y,720,43,775,44,845,42,913,42,961,50)
    xf=ctr+b*u*lin(y,710,26,769,27,809,23,825,28,843,21,900,20,919,23,945,30,965,33)
    xr=1225-b*(abs(ctr-312)+u*lin(y,724,27,810,24,825,27,850,21,908,20,960,34))
    sx=lin(y,767,766,844,768,910,766,940,751,980,771)+dep*.43
    if j>=11:sx=lin(y,929,718,942,682,958,674,974,673)*(1+c)*.5+lin(y,929,802,959,805)*(1-c)*.5
    sw=lin(abs(c),0,.98,.31,.94,.82,.08,1,0)
    k=lin(j,0,.55,1,.76,2,.95,3,1,13,1,16,.83)
    R.append(pt(idx,ink(xf,max(729,y),xr,max(729,y),sat(.5-c*1.5),sx,max(729,y),sw,k)))
   strip(A,R,(xa,uy,160,vy-uy),offset=.5)
   A=R;uy=vy
  A=[pt(v,ink(258,974,k=.69)) for v,d in A]
  cap(A,pt(add((b*116,-61,1),bone('foot'+K)),ink(258,973,k=.58)),(405 if b>0 else 545,876,125,110))
def build():
 H=head();part('Face, hair & taper')
 T=torso(H);part('Shirt')
 for b in (1,-1):
  R=sleeve(T,b);hands(R,b)
 part('Hands and arms')
 B=skirt(T[-1]);part('Apron')
 legs(B);part('Boots')
 # The source toes extended 16.45 mm below zero. Preserve full height with a longer taper.
 for i,(x,y,z) in enumerate(V):V[i]=(x,y,z+max(0,z-1720)*16.447593/160.970597)

if __name__=='__main__':build()
