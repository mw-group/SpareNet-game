from movement import *
from collections import defaultdict
def wt(a,b,t):return {a:1-t,b:t}
class Model:
 def __init__(self,name):
  self.name=name;self.V=[];self.W=[];self.F=[];self.tags=[];self.tex=[];self.dims={}
 def add(self,p,w):
  if isinstance(w,str):w={w:1}
  self.W.append({n:q for n,q in w.items() if q>1e-7});self.V.append(np.array(p,float));return len(self.V)-1
 def tri(self,f,tag,uv):
  self.F.append(tuple(f));self.tags.append(tag);self.tex.append(np.array(uv))
 def band(self,tag,dims,rows,vs=None,skip=(),start=0,cols=None):
  self.dims[tag]=dims
  if vs is None:vs=np.linspace(0,1,len(rows))
  for k,(a,b) in enumerate(zip(rows,rows[1:])):
   na,nb=len(a),len(b)
   i=j=0
   while i<na or j<nb:
    x,y=i/na,j/nb;r,s=(i+1)/na,(j+1)/nb
    v,w=vs[k:k+2]
    A,B,C,D=a[(i+start)%na],a[(i+start+1)%na],b[(j+start+1)%nb],b[(j+start)%nb]
    if abs(r-s)<1e-6:
     if (k,(i+start)%na) not in skip:
      if cols is not None:x=y=cols[i];r=s=cols[i+1]
      if norm(self.V[A]-self.V[C])<norm(self.V[B]-self.V[D]):
       self.tri([A,B,C],tag,[(x,v),(r,v),(s,w)]);self.tri([A,C,D],tag,[(x,v),(s,w),(y,w)])
      else:
       self.tri([A,B,D],tag,[(x,v),(r,v),(y,w)]);self.tri([B,C,D],tag,[(r,v),(s,w),(y,w)])
     i+=1;j+=1
    elif r<s:
     self.tri([A,B,D],tag,[(x,v),(r,v),(y,w)]);i+=1
    else:
     self.tri([A,C,D],tag,[(x,v),(s,w),(y,w)]);j+=1
 def cap(self,tag,dims,a,p=None,w=None):
  self.dims[tag]=dims
  n=len(a)
  uv=[(.5+.5*sin(i*2*pi/n),.5-.5*cos(i*2*pi/n)) for i in range(n)]
  if n==4:uv=[(0,0),(1,0),(1,1),(0,1)]
  if p is not None:
   q=self.add(p,w)
   for j in range(n):self.tri([q,a[j-1],a[j]],tag,[(.5,.5),uv[j-1],uv[j]])
  else:
   for j in range(1,n-1):self.tri([a[0],a[j],a[j+1]],tag,[uv[0],uv[j],uv[j+1]])
 def stats(self):return len(self.F),len(self.V)
def circle(n):return np.arange(n)*2*pi/n
def skin(m):
 # hand laid contours of the skirt, doubled over peaks of the bent knees
 rows=[]
 # x, fore, hem fore, kneecap, seat side x,y, rear y
 data=[
 (0,244,220,411,0,180,-128),(94,237,222,438,70,169,-130),(166,335,319,480,119,164,-131),
 (235,469,516,523,163,144,-132),(314,502,564,551,202,122,-156),(365,486,489,530,237,93,-183),
 (432,424,464,488,245,54,-203),(478,342,376,463,259,8,-234),(496,226,221,449,258,-47,-218),
 (488,128,149,422,249,-76,-237),(451,41,38,413,242,-108,-213),(418,-32,-105,405,222,-137,-202),
 (381,-88,-107,397,186,-148,-169),(322,-125,-139,384,152,-153,-133),(242,-141,-139,370,111,-155,-130),
 (152,-164,-120,356,56,-162,-125),(0,-178,-112,359,0,-159,-128)]
 for k in range(9):
  a=[]
  for i in range(32):
   s=1 if i<=16 else -1;j=min(i,32-i)
   x,y,h,z,r,yr,br=data[j];f=sin(j*1.4+s*.97)
   if j>=12:h=br
   if j>=13:y=br
   if j==2:y,h=268,246
   x+=s*8*sin(j*pi/16);z+=s*11*sin(j*pi/16)
   if k<4:
    xx=x*[1.068,1.013,.973,1.01][k]+f*[7,9,18,8][k]*min(1,x/50)
    yy=lerp(h,y,[0,.18,.47,.8][k])+f*([21,2,17,8][k] if j<13 else 3)
    zz=[0,64+25*f,.45*z+34*f,.76*z+29*f][k]
   elif k==4:xx=x;yy=y;zz=z-18
   elif k==5:xx=lerp(x,r,.16);yy=lerp(y,yr,.24);zz=z+17
   elif k==6:xx=lerp(x,r,.47);yy=lerp(y,yr,.61);zz=lerp(z,560,.45)+f*13
   elif k==7:xx=lerp(x,r,.88);yy=lerp(y,yr,.87);zz=550+f*9
   else:xx=r;yy=yr;zz=616-18*cos(j*pi/16)
   if j>=13 and k==4:yy=br-4
   # square returning pleats over the block
   if j>=15 and k<=3:
    if j==15:xx=193+5*f
    yy=69+f*6;zz=[0,79,192,301][k]
   if j==14 and k<=3:
    xx=209+13*f;yy=-155+7*f
   if j>=15 and k==4:zz=305;yy=-216+4*f;xx=187 if j==15 else 0
   if j>=10 and k in [5,6,7]:yy-= [6,31,32][k-5]
   if j>=6 and j<14 and k<=4:
    yy+=13*f;xx+=17*cos(2.81*j-.16*k)*min(1,(14-j)/3)
   if j==8 and k<5:xx+=9
   if j>=12 and k in [6,7]:yy+=26
   if j in (3,4,5,6) and k in [5,6,7]:zz-=[13,31,17][k-5]
   if j in (8,9) and k>=4:xx+=15
   if 2<=j<=6 and k in [4,5]:yy-=15
   if j<=2 and k<=7:yy=min(259,yy)
   if k<=5:w=wt('hips','skirtF' if j<9 else 'skirtB',[1,.93,.77,.57,.39,.23][k])
   else:w=wt('hips','spine',[.05,.42,.87][k-6])
   a.append(m.add([s*xx,yy,zz],w))
  rows.append(a)
 m.band('skirt',(794,232),rows,[0,.065,.23,.415,.575,.67,.81,.93,1],start=16)
 # continuous torso and shawl, open armholes
 T=[rows[-1]]
 for k,(z,r,yf,yb,dip,fold) in enumerate([
 (677,257,251,-171,56,-16),(758,291,316,-154,112,-2),(828,304,364,-139,94,22),
 (934,316,360,-118,143,3),(995,292,327,-83,147,-15),
 (1031,228,312,-36,155,8),(1041,155,297,50,147,14),(1012,103,293,113,99,-5),
 (988,52,291,196,68,0)]):
  a=[];n=32 if k<6 else 24
  for i,t in enumerate(circle(n)):
   u,d=sin(t),cos(t)
   xx=r*u-17*(k+1)/9
   yy=(yf+yb)*.5+(yf-yb)*.5*d
   zz=z-dip*max(0,d)**4+fold*abs(u)**3
   if k in (1,2,3,4,5):zz-=max(0,-d)**4*[71,80,55,43,20][k-1]
   zz+=(-13*u+7*sin(3*t+k*.34))*min(k*.44,1)
   yy+=sin(3*t+.8)*6
   if k==1:yy-=28*max(0,d)**4
   if k in (2,3):yy-=22*max(0,-d)**2
   if n==32 and k in (0,1,2,3,4,5):
    # swept armhole, lower edge undercuts the rounded sleeve
    g=min(i,32-i);widen=np.clip((min(g,16-g)-2)/3,0,1)
    if g>=5 and g<=11 and 1<=k<=4:
     J=g-5;S=1 if u>0 else -1
     px,py,pz=[
       (179-20*cos(J*pi/3),270-43*J,738+15*cos(J*pi/3)),
       (181 if J==0 else 237,318 if J==0 else -6,804),
       (190 if J==0 else 259,327 if J==0 else 2,906),
       (209+73*sin(J*pi/6),282-42*J,983+35*sin(J*pi/6))][k-1]
     xx=S*px-14;yy=py;zz=pz-9*S
    elif k==0:xx*=1-.24*widen
    elif k==5:zz+=widen*10
   if k<2:w=wt('spine','chest',[.39,.81][k])
   elif k>6:w=wt('chest','neck',[.32,.84][k-7])
   elif d<-.3:w=wt('chest','cape1',.57)
   else:w=wt('chest','shoulder'+('L' if u>0 else 'R'),max(0,abs(u)-.45)*.84)
   a.append(m.add([xx,yy,zz],w))
  T.append(a)
 # front and back aligned at shawl crest, start at front
 skip={(k,i) for k in range(2,5) for i in [*range(5,11),*range(21,27)]}
 m.band('trunk',(500,78),T[:3],[0,.52,1],start=16,skip={(1,15),(1,16)})
 m.band('wrap',(606,156),T[2:9],[0,.16,.41,.61,.76,.88,1],{(k-2,i) for k,i in skip}|{(0,15),(0,16)})
 m.band('neck',(180,34),T[8:])
 for s,k in [(-1,'R'),(1,'L')]:
  def point(j,i):return T[j][s*i%32]
  # upper edge from front to rear; down back; lower edge returning
  edge=[point(5,i) for i in range(5,12)]+[point(4,11),point(3,11)]+[point(2,i) for i in range(11,4,-1)]+[point(3,5),point(4,5)]
  # free vertices within armholes removed after mesh construction
  arm(m,k,s,edge)
 head(m,T[-1])
 # The back wrap is pulled through one opening. Split ends grow from the lower two panels.
 loop=[T[k][i] for k,i in [(2,15),(3,15),(3,16),(3,17),(2,17),(1,17),(1,16),(1,15)]]
 C=[]
 for y,r in [(-211,58),(-235,32)]:
  C.append([m.add(vec(5+r*cos(t),y+6*sin(t*2),718+r*sin(t)),wt('cape1','cape2',.16)) for t in circle(8)])
 m.band('knot',(129,52),[loop]+C,skip={(1,5),(1,7)})
 m.cap('endknot',(24,23),C[-1])
 for j,s,tag in [(5,-1,'tie1'),(7,1,'tie2')]:
  root=[C[0][j],C[0][(j+1)%8],C[1][(j+1)%8],C[1][j]]
  a=[root]
  for x,y,z,r in [(s*43+5,-239,610+10*s,31),(s*75+6,-256,455+s*39,19)]:
   a.append(rectangle(m,vec(x,y,z),r*X,-Y*9,wt('cape1','cape2',.82 if z<550 else .56)))
   m.V[a[-1][0]][2]+=12*s;m.V[a[-1][3]][2]+=12*s
  m.band(tag,(66,92),a);m.cap('end'+tag,(12,10),a[-1])

def arm(m,k,s,edge):
 A=pos['arm'+k];E=pos['fore'+k];W=pos['hand'+k]
 d=unit(E-A);f=unit(W-E);axis=unit(d+f)
 # trace round the upper arm from front/outside to the back of the sleeve
 e=np.array([m.V[i] for i in edge]);c0=e.mean(0)
 a=unit(e[0]-c0);b=unit(e[4]-c0)
 def around(c,ax,r,n,w,start,ratio=1,wr=0):
  p=unit(start-ax*(start@ax));q=unit(s*np.cross(ax,p))
  return [m.add(c+(p*cos(t)+q*sin(t)*ratio)*(r+wr*sin(4*t+r))+ax*wr*sin(3*t+.7),w) for t in circle(n)]
 # edge order from high-front to high-back, at +x, going out and then back
 st=unit(s*X*.64+Y*.84)
 rows=[edge]
 for i,(l,r,n) in enumerate([(53,139,14),(124,130,12),(177,105,12),(215,113,12),(260,106,12),(287,95,12),(293,74,12)]):
  ax=unit(lerp(d,axis,max(0,(l-221)/110)))
  C=A+l*d+X*s*(28 if i<3 else 9)
  w=wt('chest','arm'+k,[.17,.46,.72,.85,1,1,1,1][i])
  if i>=4:w=wt('arm'+k,'fore'+k,[.175,.298,.335][i-4])
  if i==0:
   coords=[(256,323,960),(314,300,989),(359,254,982),(383,201,955),(395,141,912),(387,85,880),(346,49,843),(296,39,808),(240,65,760),(208,141,738),(169,222,748),(152,297,788),(173,338,855),(218,345,917)]
   rows.append([m.add([s*x-14,y+18*s,z-10*s],w) for x,y,z in coords])
  else:
   q=around(C,ax,r,n,w,st,1.04,7 if i!=6 else 2)
   j=-2 if s<0 else -3
   rows.append(q[j:]+q[:j])
 m.band('sleeve'+k,(234,143),rows,[0,.24,.45,.56,.68,.83,.93,1])
 rows=[rows[-1]]
 for i,(l,r) in enumerate([(-21,61),(10,62),(56,67),(102,63),(169,52),(243,39),(294,36)]):
  C=E+(l*f if l>0 else l*d)
  if i>4:ax=unit(lerp(ax,rz(23 if s>0 else 7)@Y,.24 if i==5 else .58))
  ax=unit(lerp(axis,f,min(1,max(0,(l+22)/102))))
  w=wt('arm'+k,'fore'+k,[.39,.49,.64,.79,.935,1,1][i])
  if i>=5:w=wt('fore'+k,'hand'+k,[.19,.63][i-5])
  q=around(C,ax,r,12 if i<4 else 10,w,st,.9 if i>3 else 1.04)
  j=-2 if s<0 else -3
  rows.append(q[j:]+q[:j])
 m.band('fore'+k,(170,163),rows,[0,.06,.15,.28,.42,.62,.82,1])
 hand(m,k,s,rows[-1])
def hand(m,k,s,edge):
 L=s>0
 U=rz(23)@rx(-4) if L else rz(7)@ry(3)
 W=pos['hand'+k]
 def pt(x,y,z,r=0):return m.add(W+U@vec(x,y,z),wt('hand'+k,'fingers'+k,r))
 # top across from index to little, underside returning
 rows=[]
 for j,(y,w,h) in enumerate([(9,37,28),(48,54,26),(96,52,21)]):
  a=[]
  for i in range(10):
   q=i if i<5 else 9-i
   u=(q/2-1)
   yy=y+(-7*u*u-4*u if j==2 else 0)
   zz=h*(1-.33*u*u)*(1 if i<5 else -1)+(-3*j if not L else -j)
   if L and i>4:zz=-[23,28,26][j]
   if not L and i>4:zz=-[23,23,21][j]
   a.append(pt(s*u*w,yy,zz,.14 if j==2 else 0))
  rows.append(a)
 # choose an untwisted continuation at the wrist
 a=min([[edge[(i*step+j)%len(edge)] for i in range(10)] for step in [1,-1] for j in range(10)],key=lambda q:sum(norm(m.V[i]-m.V[j]) for i,j in zip(q,rows[0])))
 m.band('hand'+k,(164,83),[a]+rows,[0,.26,.62,1],{(2,9)})
 for i in range(4):
  base=[rows[-1][j] for j in [i,i+1,8-i,9-i]]
  rs=[base];x=(i-1.5)*26;length=[91,101,93,75][i]
  for j in range(4):
   if L:
    y=94+length*[.18,.53,.86,1][j]
    xx=x+[ -25,-7,11,29][i]*[.24,.52,.86,1][j]
    z=-14+[0,2,5,8][j];theta=0
   else:
    xx=x+[-7,-2.5,2.5,7][i]
    y=[108,108,94,77][j]-i*.91;z=[-21,-48,-68,-68][j]+i*1.1;theta=[-56,-95,-138,-181][j]
   a=[]
   for u,h in [(-1,1),(1,1),(1,-1),(-1,-1)]:
    r=[11.6,10.2,9.5,7.2][j]-(i==3)*1
    p=rx(theta)@vec(s*u*r,0,h*r)
    a.append(pt(* (vec(s*xx,y,z)+p),[.62,.96,1,1][j]))
   rs.append(a)
  tag='digit'+k+str(i)
  m.band(tag,(45,67),rs,[0,.24,.57,.85,1])
  m.cap('end'+tag,(10,10),rs[-1])
 # thenar arch and thumb
 rs=[[rows[1][0],rows[2][0],rows[2][9],rows[1][9]]]
 for j in range(3):
  x,y,z=([(-66,74,-7),(-88,95,-12),(-105,118,-14)] if L else [(-70,62,-8),(-73,47,-29),(-64,50,-55)])[j]
  r=([16,13,9] if L else [14,11,8])[j]
  rs.append([pt(s*(x+t*r*.42),y+t*r,z+h*r) if L else pt(-x+h*r,y+t*r,z) for t,h in [(-1,1),(1,1),(1,-1),(-1,-1)]])
 m.band('thumb'+k,(58,59),rs);m.cap('endthumb'+k,(10,10),rs[-1])
def head(m,neck):
 # horizontal sections correspond to chin, sulcus, mouth, nose, lids, brow and hairline in the portrait
 R=rot['head'];P=pos['head']
 def pt(p):return m.add(P+R@np.array(p),'head')
 rows=[]
 # z in reference, side x, halfwidth, rear, cheek plane setback, lateral centre
 for j,(v,tip,w,b,off,c) in enumerate([
 (733,964,130,1362,22,1150),(699,917,174,1370,21,1132),(640,926,201,1421,12,1149),
 (595,901,218,1468,20,1153),(554,910,227,1503,14,1163),(529,840,230,1515,81,1166),
 (496,842,239,1523,79,1169),(435,854,245,1524,44,1166),(383,879,246,1521,50,1160),
 (341,860,252,1505,36,1157),(289,873,265,1494,24,1155),(220,894,265,1457,20,1169),
 (152,890,255,1416,28,1151),(92,939,209,1365,13,1144),(40,1005,146,1288,8,1150),
 (16,1082,87,1231,7,1158)]):
  a=[]
  n=20 if j<=12 else (16 if j<15 else 10)
  ts=np.linspace(-pi,pi,n+1)[:-1] if n!=20 else np.r_[np.linspace(-pi,-pi/2,4,endpoint=False),np.linspace(-pi/2,pi/2,12,endpoint=False),np.linspace(pi/2,pi,4,endpoint=False)]
  for i,t in enumerate(ts):
   d=cos(t);u=sin(t)
   if n==20 and abs(i-10)<=6:
    h=abs(i-10);u=np.sign(u)*[0,.118,.257,.502,.737,.912,1][h];d=sqrt(1-u*u)
    # squared mandible, infraorbital fat, ridge and wings of the nose
    q=[0,.6,1,1.05,1.2,1.3,1][h]
    if j in (5,6):q=[0,.22,.82,1,1.05,1,1][h]
    if j in (7,8):q=[0,.34,.88,1,.79,1,1][h]
    dep=lerp(c,tip+off*q,d**(.68 if j<=3 else .94))
    if j in (7,8,9) and h in (3,4):dep-=[16,-8,13][j-7]
   else:dep=c+(b-c)*(-d) if d<=0 else lerp(c,tip,d)
   z=v-(max(0,-d)*[101,84,67,45,30,16,10,8,6,4,0,0,0,0,0,0][j])
   z-=abs(u)**2*[78,49,23,9,0,0,0,0,0,0,0,0,0,0,0,0][j]
   if j>=10:z+=8*sin(t*3+j)
   a.append(pt(vec(w*u,(1158-dep),(538-z))*.367))
  rows.append(a)
 m.band('throat',(160,38),[neck[12:]+neck[:12],rows[0]])
 m.band('face',(522,297),rows,1-np.array([733,699,640,595,554,529,496,435,383,341,289,220,152,92,40,16])/755,skip={(j,i) for j in range(8,12) for i in [0,19]}|{(10,5),(10,14)})
 m.cap('crown',(60,46),rows[-1],P+R@vec(3,3,195),'head')
 # cloth strip, untidy chignon, two locks that have escaped, torn ribbon
 def hair(tag,coords,axis,n,dims,edge,skip=()):
  rs=[]
  for x,y,z,r,d in coords:
   rs.append([pt(vec(x,y,z)+r*cos(t)*X+sin(t)*d*axis) for t in circle(n)])
  def err(q):
   return sum(norm(m.V[q[i]]-m.V[rs[0][int(round(i*n/len(q)))%n]]) for i in range(len(q)))
  a=min([[edge[(i*step+j)%len(edge)] for i in range(len(edge))] for step in [1,-1] for j in range(len(edge))],key=err)
  m.band(tag,dims,[a]+rs,skip=skip)
  m.cap('end'+tag,(22,20),rs[-1])
  return rs
 edge=[rows[j][19] for j in range(8,13)]+[rows[12][0]]+[rows[j][1] for j in range(12,7,-1)]+[rows[8][0]]
 bun=hair('bun',[(-5,-138,98,48,43),(-4,-155,98,46,40),(0,-180,99,62,59),(6,-208,99,53,55),(9,-226,101,28,32)],Z,9,(140,79),edge,[(2,4),(2,8)])
 for s in [-1,1]:
  h=5 if s<0 else 14
  edge=[rows[10][h],rows[10][h+1],rows[11][h+1],rows[11][h]]
  hair('lock'+str(s),[(s*86,88,77,13,10),(s*97,77,49,12,12),(s*92,74,16,13,10),(s*99,81,-12,12,10),(s*93,104,-58-13*s,10.3,10.3)],Y,5,(53,114),edge)
  j=4 if s<0 else 8
  edge=[bun[1][j],bun[1][(j+1)%9],bun[2][(j+1)%9],bun[2][j]]
  hair('rag'+str(s),[(s*67,-153,74,13,8),(s*80,-166,59,15,10),(s*71,-175,30-s*7,8,7)],Y,4,(39,56),edge)
def tidy(m):
 ids=sorted(set(i for f in m.F for i in f))
 lut={j:i for i,j in enumerate(ids)}
 m.F=[tuple(lut[i] for i in f) for f in m.F]
 m.W=[m.W[i] for i in ids];m.V=[m.V[i] for i in ids]
if __name__=='__main__':
 m=Model('body');skin(m);tidy(m)
 from collections import Counter
 print(m.stats(),Counter(m.tags))
 print(sum(a*b for a,b in m.dims.values()))
def rectangle(m,c,dx,dy,w='root'):
 return [m.add(c+i*dx+j*dy,w) for i,j in [(-1,-1),(1,-1),(1,1),(-1,1)]]
def extras(m):
 # block, shadowed by the spread dress
 rows=[rectangle(m,vec(0,-108,z),X*r,Y*d) for z,r,d in [(0,169,155),(293,160,154)]]
 m.band('seat',(238,77),rows,cols=[0,.34,.5,.84,1]);m.cap('seatTop',(62,50),rows[-1])
def whet(m):
 # one profile: abraded stone rising from the dark mouth of the wood
 rows=[]
 for i,y in enumerate([282,316,480,651,821,960,982]):
  z=bed(y)
  a=[(-144,391),(-146,495),(-110,497),(-110,z-4),(110,z),(110,497),(145,495),(141,391)]
  rows.append([m.add(vec(x,y,z),'root') for x,z in a])
 m.band('bed',(278,235),rows,[0,.05,.28,.527,.77,.965,1],cols=[0,.116,.165,.222,.508,.57,.62,.75,1])
 for k,r in enumerate([rows[-1],rows[0]]):
  tag='nose'+str(k);m.dims[tag]=(112,56)
  uv=[(0,0),(0,.66),(.12,.66),(.12,1),(.88,1),(.88,.66),(1,.66),(1,0)]
  for i,j,h in [(0,1,2),(0,2,5),(0,5,7),(5,6,7),(2,3,4),(2,4,5)]:
   m.tri([r[i],r[j],r[h]],tag,[uv[i],uv[j],uv[h]])
 for i,s in enumerate([1,-1]):
  rows=[rectangle(m,vec(s*x,y,z),24*X,Y*d) for z,x,y,d in [(0,121,836,74),(390,102,807,69)]]
  m.band('foot'+str(i),(98,107),rows)
def tools(knife,box):
 U=rz(7)@ry(3)
 G=pos['handR']+U@vec(0,76,-40)
 rows=[]
 for x,y,r,d,z in [(-96,0,17,16,3),(-70,0,11,13.6,0),(80,0,10.5,13.6,0),(91,0,28,7,0),(234,4,24,6,0),(324,18,6,6,1)]:
  rows.append(rectangle(knife,G+U@vec(x,y,z),U@Y*r,U@Z*d,'handR'))
 knife.band('knife',(100,233),rows,[0,.065,.411,.446,.78,1],cols=[0,.36,.5,.86,1])
 for i,a in enumerate([rows[0],rows[-1]]):knife.cap('knifeTip'+str(i),(11,10),a)
 U=rz(23)@rx(-4)
 rows=[]
 for l,x,y in [(28.6,78,48),(78.6,80,50),(78.6,67,37),(66.5,67,37)]:
  rows.append(rectangle(box,pos['handL']+U@vec(0,103,-l),U@X*x,U@Y*y,'handL'))
 box.band('tin',(155,33),rows,[0,.68,.86,1],cols=[0,.31,.5,.81,1])
 for i,a in enumerate([rows[0],rows[-1]]):box.cap('dust'+str(i),(60,38),a)
def bundle(m):
 rows=[]
 for k,(z,x,y,r,depth) in enumerate([(0,423,-294,103,90),(602,427,-290,133,108),(785,427,-286,157,115),(862,431,-293,172,128),(855,431,-293,147,105)]):
  rows.append([m.add([x+r*sin(t),y+depth*cos(t),z+((sin(t)*20+sin(4*t)*7)*min(k,1) if k!=4 else -13)],'root') for t in circle(8)])
 m.band('basket',(258,222),rows,[0,.647,.9,.964,1])
 m.cap('basketTop',(80,51),rows[-1])
 for i,(x,y,h,dx,d,w) in enumerate([(314,-285,1267,-78,-155,19),(358,-325,1166,-31,-149,18),(393,-266,1358,9,-216,17),(436,-318,1222,40,-182,23),(462,-237,1319,83,-210,16),(490,-307,1210,121,-177,19),(535,-300,1145,132,-119,17)]):
  a=[];q=rz([16,3,-5,18,-22,-18,-30][i])
  for t,l,shift in [(0,.79,0),(.31,1,0),(.83,1,0),(1,.34,14)]:
   p=vec(x+dx*t+shift,y+d*t,842.7+(h-842)*t)
   a.append(rectangle(m,p,q@(X*max(w*l,6.1)),q@Y*7))
  m.band('steel'+str(i),(43,158),a,[0,.31,.83,1],cols=[0,.395,.5,.895,1])
  m.cap('steelTip'+str(i),(11,9),a[-1])
def build():
 body,knife,stone,blades,box=[Model(n) for n in ('body','knife','stone','blades','box')]
 skin(body);extras(body);whet(stone);tools(knife,box);bundle(blades)
 models=[body,knife,stone,blades,box]
 for m in models:tidy(m)
 # Fair only the transition across clavicles, underarms and collar.
 adj=defaultdict(set);rates=defaultdict(float)
 for f,t,uv in zip(body.F,body.tags,body.tex):
  for j,(u,v) in zip(f,uv):
   adj[j].update(set(f)-{j})
   if t=='wrap':rates[j]=.53
   if t.startswith('sleeve') and v<.59:rates[j]=.50
   if t=='neck':rates[j]=.34
   if t.startswith('hand') and v<.35:rates[j]=.22
   if t.startswith('fore') and v<.3:rates[j]=.16
 for k in range(5):
  v=np.array(body.V)
  for j,factor in rates.items():
   body.V[j]=lerp(v[j],v[list(adj[j])].mean(axis=0),factor)
 # The trough is mortised into a second, shorter support at the back
 a=[rectangle(stone,vec(0,335,z),X*r,Y*38) for z,r in [(0,98),(389,89)]]
 stone.band('foot2',(97,89),a)

 print([(m.name,m.stats()) for m in models],sum(len(m.F) for m in models))
 return models
