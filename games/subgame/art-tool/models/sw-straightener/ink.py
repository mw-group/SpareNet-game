"""Texture painter. Grayscale gouache washes, cut nibs and dry, directionally dragged edges."""
from tailor import *
def noise(x,y,w,h,seed=0):
 h,w=max(.1,h),max(.1,w)
 a=x/w+32;b=y/h+50
 i=np.floor(a).astype(int);j=np.floor(b).astype(int)
 v=np.random.default_rng(seed).normal(size=(277,281))
 f,g=a-i,b-j
 return lerp(lerp(v[j%277,i%281],v[j%277,(i+1)%281],f),lerp(v[(j+1)%277,i%281],v[(j+1)%277,(i+1)%281],f),g)
def sample(pic,x,y):
 x=np.clip(x,0,pic.shape[1]-1.001);y=np.clip(y,0,pic.shape[0]-1.001)
 i=x.astype(int);j=y.astype(int)
 return lerp(lerp(pic[j,i],pic[j,i+1],x-i),lerp(pic[j+1,i],pic[j+1,i+1],x-i),y-j)
sat=lambda a:np.clip(a,0,1)
def band(x,r):return sat(r+.5-abs(x))
def gauss(x,r):return np.exp(-.5*(x/r)**2)
class Paint:
 def __init__(q,size=2):
  q.size=size;q.im=np.zeros((1024*size,1024*size))+116
 def tile(q,x,y,w,h,pad=4):
  s=q.size;lo=int(max(0,x-pad)*s);hi=int(min(x+w+pad,1024)*s)
  bot=int(max(0,y-pad)*s);top=int(min(y+h+pad,1024)*s)
  yy,xx=(np.mgrid[bot:top,lo:hi]+.5)/s
  q.c=q.im[bot:top,lo:hi];q.x=xx;q.y=yy;q.c[:]=24
  q.fiber=noise(xx+.055*yy,yy,1.2,13,101)
  q.grain=noise(xx,yy,.71,.71,102)
  q.wash=noise(xx,yy,14,31,53)
  q.rag=noise(xx,yy,2,4,13)*.52+q.grain*.31
  q.tooth=noise(xx,yy,4,16,119)+.47*q.rag+.29*q.fiber
  return xx-x,yy-y
 def put(q,mask,value,alpha=1):
  q.c[:]=lerp(q.c,value,sat(mask*alpha))
 def stroke(q,a,b,w,col,alpha=1,dry=.15,end=None):
  X,Y=q.x,q.y
  x,y=a;dx,dy=b[0]-x,b[1]-y
  t=((X-x)*dx+(Y-y)*dy)/(dx*dx+dy*dy)
  d=abs((X-x)*dy-(Y-y)*dx)/sqrt(dx*dx+dy*dy)
  v=w if end is None else lerp(w,end,sat(t))
  q.put(sat(.5+v*.5-d+dry*q.rag)*sat(1+np.minimum(t,1-t)*48+dry*q.fiber),col,alpha)
 def rim(q,d,t,on=1,w=3.6,seed=123):
  # Lift pigment off the projecting ridge. Discontinuous drag, variable load, no edge on a seam.
  a=noise(q.x*.23+seed,t,8,17,seed)+.31*q.fiber+.15*q.grain
  m=sat(.5+(a+.56)*1.54)*sat(w*.5-d+.6+q.rag*.96)*sat(on+np.minimum(on,1-on)*.6*q.rag)
  q.put(sat(w-d+1+q.rag)*on,99+7*q.tooth,.31)
  q.put(m,237+6*q.rag,.96)
 def fabric(q,u,v,value,d=0):
  wash=noise(u+d*v,v,12,24,21)
  rag=noise(u+.07*v,v,3,9,29)
  q.c[:]=value+5*wash+2.5*q.wash+3.3*rag+q.fiber*2+q.grain*2
  # Broad ends and broken edges of a flat brush
  rng=np.random.default_rng(37+int(q.x.min()))
  for _ in range(int(q.c.size/q.size**2/1380)):
   x=rng.uniform(q.x.min(),q.x.max());y=rng.uniform(q.y.min()-30,q.y.max())
   k=rng.uniform(18,90);w=rng.uniform(5,23)
   q.stroke((x,y),(x+k*rng.uniform(-.24,.17),y+k),w,9 if rng.random()<.59 else 86,rng.uniform(.047,.19),2.5,end=w*rng.uniform(.05,.75))
 def button(q,u,v,r=3.1):
  z=np.hypot(u,v)
  q.put(band(np.hypot(u-.7,v-1.3),r+1.2),9,.89)
  q.put(band(z,r),170-17*u-10*v+7*q.rag)
  q.put(band(z-r+1,.35),215,.65)
  q.put(band(z,.66),62)
 def front(q):
  x,y=q.tile(224,6,444,272);u=x-222;v=q.y
  a=abs(u);j=a/18.5
  val=np.interp(j,[0,.3,1.6,2.7,3,4.2,5,6,7,8,10,11,12],[27,36,43,38,34,22,15,27,24,37,44,27,20])
  val+=np.sign(-u)*7*np.sin(j*.97)+13*gauss(v-44,27)-8*gauss(v-251,22)
  q.fabric(u,v,val,.02)
  q.put(gauss(a-(54+.085*(v-160)),6),10,.67)
  q.put(gauss(a-133,10),17,.56)
  q.put(gauss(213-a,16),8,.56)
  for s in [-1,1]:
   for l in [0,1]:
    ox=446+s*(16+16*l)
    q.stroke((ox,42),(446+s*(54+l*7),106-18*l),8,89,.32,1,1)
    q.stroke((446+s*(84+43*l),78),(446+s*(59+83*l),156),13,12,.56,2,1)
    q.stroke((446+s*(36+6*l),250),(446+s*(52+7*l),165+26*l),4,76,.33,1,1)
   q.stroke((446+6*s,101),(446+45*s,88),3,74,.31,.9,1)
   q.stroke((446+61*s,112),(446+42*s,146),6,9,.63,1,.8)
  # yoke and standing collar, closure
  yoke=38+7*(1-np.cos(j*1.27))
  q.put(band(v-yoke,1.15),15,.75)
  q.put(band(v-yoke+2,.65),103,.55)
  q.put(v<28,23+q.wash*4+5*q.fiber+7*np.cos(j*2.4))
  q.put(band(v-26,1.4),9);q.put(band(v-24,.6),83,.77)
  q.put(band(v-7.4,.95),159+13*q.fiber)
  q.put(band(1.45-u,1.65),10,.97)
  q.put(band(u+1.5,.7),98+14*q.fiber,.86)
  q.put(band(u+4,.41)*(np.sin(v*1.64)>.1),103,.74)
  for by in np.arange(37,277,21):q.button(u,v-by)
  q.rim(abs(v-38.4),u,(a>46)&(a<172),4.4)
  q.rim(abs(a-101),v,((v>=94)&(v<126))|((v>188)&(v<218)),4.8,8)
  q.rim(abs(a-118),v,((v>133)&(v<174))|((v>251)&(v<274)),4.5,47)
  q.put(band(v-274,2),9,.43)
  q.put(band(v-272,.62),89,.42)
  # chisel the last few folds into the broad back
  for s in [-1,1]:
   q.stroke((446+s*160,46),(446+s*191,105),9,87,.3,2,.8)
   q.stroke((446+s*158,254),(446+s*199,163),8,10,.56,1,1.5)
   q.stroke((446+s*158,48),(446+s*186,174),3,86,.25,1,.6)
  q.rim(abs(v-40),u,gauss(a-69,19)+gauss(a-153,16),3.75,74)
  # chain across front collar, and handless dial
  q.stroke((416,8),(466,18),1.5,172,.94);q.stroke((502,8),(466,18),1.5,169,.92)
  q.button(u-20,v-18,2.65)
  a=(u-34)*.88;b=(v-72)*1.14;r=np.hypot(a,b);ang=np.arctan2(a,b)
  q.put(band(np.hypot(a-1,b-2),14),8,.92)
  q.put(band(r,13.1),147-3*a-3*b+q.rag*13)
  q.put(band(r-11.3,1),43)
  q.put(band(r-10,.4),205,.78)
  q.put(band(r-8.37,1.4)*sat(9*(np.cos(ang*12)-.87)),41)
  q.put(band(r,1.4),50)
 def tails(q):
  for s,x0 in [(-1,224),(1,451)]:
   x,y=q.tile(x0,288,217,374)
   t=y/372;j=x/18.08;wave=x+.6*q.rag
   val=np.interp(j,[0,.5,1,1.4,2.2,3,4,5,6,6.85,7.6,8.3,9.1,9.85,10.5,11.7,12],[33,41,31,49,44,26,35,18,36,26,17,43,35,52,27,39,24])
   q.fabric(x,y,val-4*s*np.cos(.8*j)+9*(t-.2)-9*gauss(y,24))
   for l,c in enumerate([19,53,91,135,157,190,215]):
    k=(l*19)%9-4
    d=wave-c-k*t
    q.put(gauss(d,1+3*t),10,.64)
    q.put(gauss(d-5,3.0),84+8*q.wash,.40)
    q.stroke((x0+c+6,304),(x0+c+k+16,626),5,15,.35,1.7,1)
   q.put(band(x-1.3,.87),10,.94);q.put(band(x-3.1,.63),97,.64)
   q.put(band(x-5.4,.51)*(np.sin(y*1.68)>0),118,.43)
   q.put(band(x-214,1),16,.88)
   q.put(band(y-355,1),18,.88);q.put(band(y-357,.66),108,.53)
   q.put(band(y-363,.44)*(np.cos(x*1.37)>.2),115,.56)
   q.put(sat((y+q.rag*3-350)/21),91+q.fiber*9,.43)
   for j in range(3):q.button(s*x,y-(10+21*j),3.27)
   q.rim(abs(x-74),y,smooth((75-y+4*q.rag)/31)+.5*gauss(y-139,9)+.25*gauss(y-325,14),3.65,43+s)
   q.rim(abs(x-145),y,.95*gauss(y-52,36)+.48*gauss(y-164,10)+.22*gauss(y-309,9),3.7,57+s)
   q.rim(abs(x-108),y,.96*gauss(y-22,17),4,17+s)
   q.rim(abs(y-366),x,(gauss(x-34,10)+gauss(x-156,17))*.82,2.8,25+s)
   # worn, brushed-out corners at the outside of each stiff pleat
   for k in [84,149]:
    q.stroke((x0+k+3,474),(x0+k-2,640),6,72,.36,1.1,2)
    q.stroke((x0+k+6,585),(x0+k+2,640),4,117,.36,2,1)
   q.put(band(y-1,2),9,.47)
   q.put(band(y-4,.57),79,.29)
   # lining
   x,y=q.tile(x0,670,217,135)
   q.c[:]=17+5*q.wash+q.grain*1.7+6*np.cos(x*.16)-y*.041
 def limbs(q):
  for x0,s in [(678,-1),(854,1)]:
   x,y=q.tile(x0,682,164,333);v=q.y
   val=np.interp(x,[0,12,27,41,58,69,82,103,119,140,158,164],[17,21,32,41,34,52,64,39,45,24,17,17])
   val+=11*gauss(v-714,36)-11*gauss(v-852,21)+4*gauss(v-874,13)-8*gauss(v-951,16)
   q.fabric(x,y,val-5*s)
   for i in range(3):
    q.stroke((x0+25+14*i,715),(x0+48+15*i,804-i*17),12,93,.26,2,1)
    q.stroke((x0+135-11*i,728),(x0+139-13*i,827),10,12,.59,2,2)
   # joint folds
   for v0,di,w in [(826,15,6),(849,-16,10),(858,12,9),(879,-14,6),(950,-23,6)]:
    for a in [1,-1]:
     p=(x0+76+a*10,v0);b=(x0+76+a*69,v0+di)
     q.stroke(p,b,w,9,.81,1.3,1.4)
     q.stroke((p[0],p[1]-w*.56),(b[0],b[1]-3),w*.46,95,.54,1,1)
   q.put(band(v-706,.83),17,.94);q.put(band(v-708,.65),104,.54)
   q.put((v>954)&(v<=967),14+.18*(v-955)+q.rag*4)
   q.put((v>967)&(v<1005),37+q.wash*9+17*np.cos(x/14)+q.grain*3,.67)
   for line in (967,998,1004):
    q.put(band(v-line,1.3),10)
    q.put(band(v-line-1.27,.7),109+9*q.wash,.83)
   q.put(v>1007,17+q.grain*3)
   for h in [977,990]:q.button(x-115,v-h,3.3)
   q.rim(abs(v-714),x,(x>54)&(x<111),2.5)
   q.rim(abs(v-692),x,(gauss(x-67,9)+gauss(x-99,9))*.69,2.9,37+s)
   q.rim(abs(x-69),v,.66*gauss(v-724,4)+.78*gauss(v-812,11)+.98*gauss(v-893,13),4.4,41+s)
   q.rim(abs(x-95),v,.65*gauss(v-749,9)+.8*gauss(v-856,11)+.86*gauss(v-924,15),4.1,27+s)
   q.rim(abs(x-80),v,gauss(v-716,2.8),4.4,5)
   q.rim(abs(x-56),v,.83*gauss(v-770,11)+.97*gauss(v-916,12),4.5,14+s)
   q.rim(abs(x-111),v,.93*gauss(v-808,16)+.89*gauss(v-954,8),4.2,32+s)
   q.rim(abs(v-968),x,(x>50)&(x<95),2.7,66)
   x,y=q.tile(x0,274,164,396);v=q.y
   q.fabric(x,y,np.interp(x,[0,9,26,41,65,76,82,98,115,139,164],[17,21,35,42,32,45,48,34,26,36,17])-12*gauss(y,100)+3*s)
   q.put(gauss(x-92,6),18,.51)
   for j,w in enumerate([6,9,11,7,8,5]):
    v0=[437,457,466,475,570,591][j]
    for a in [1,-1]:
     p=(x0+70+a*8,v0)
     b=(x0+66+a*66,v0+(1-2*(j%2))*a*16)
     q.stroke(p,b,w,9,.8,1,1.1);q.stroke((p[0],p[1]-w*.56),(b[0],b[1]-2),w*.5,96,.49,.9,.5)
   q.put(v>599,30+q.wash*5-q.fiber*3+15*gauss(x-47,20)+10*gauss(x-94,13))
   for line in (602,609,635,649,658):
    q.put(band(v-line,1),12)
    q.put(band(v-line-1.6,.63),94,.68)
   q.put(v>662,13+q.grain*2)
   q.put(band(x-116,1.4)*(v>600),11)
   q.rim(abs(x-70),v,((v>423)&(v<459))|((v>489)&(v<525))|((v>552)&(v<572)),4.7,89+s)
   q.rim(abs(x-94),v,((v>460)&(v<487))|((v>520)&(v<552))|((v>581)&(v<601)),4,84+s)
   q.rim(abs(v-602),x,(x>33)&(x<105),2.8,11)
   q.rim(abs(x-102),v,gauss(v-564,14)+gauss(v-631,8),4,64+s)
   q.rim(abs(x-67),v,gauss(v-617,9),3.8,48+s)
   q.rim(abs(v-653),x,gauss(x-38,10),1.7,142+s)
   for a in (-1,1):
    q.stroke((x0+42+a*18,613),(x0+42+a*14,645),3,7,.8,.6,2)
    q.stroke((x0+42+a*20,613),(x0+42+a*16,644),1.7,117,.62,.5,.9)
    q.stroke((x0+41+a*2,646),(x0+40+a*26,641),2.1,83,.8,.5,.7)
   q.put(band(x-39,10)*gauss(v-625,17),84+q.fiber*8,.31)
   q.put(band(v-661,.6)*(np.sin(.81*x)>.2),92,.75)
   q.put(band(v-667,.8),70,.73)
 def hands(q):
  for x0 in [224,451]:
   x,y=q.tile(x0,815,217,79);u=(x/217*12+9)%12
   q.c[:]=np.interp(u,[0,2.4,3.2,4,5,6,7,8,9.8,10,12],[115,151,198,207,177,215,166,134,104,87,115])-63*gauss(y,14)+q.wash*10+q.fiber*6+q.grain*4
   for j in [129,151,171,192]:
    q.stroke((x0+j-6,840),(x0+j,888),3,79,.72,.8,1)
    q.stroke((x0+j-9,841),(x0+j-6,888),3,243,.68,1,2)
   for j in range(5):
    x,y=q.tile(x0+j*45,904,36,97)
    q.c[:]=np.interp(x,[0,5,12,19,24,30,36],[202,226,162,106,121,167,202])+q.fiber*6+q.wash*8+q.grain*5
    q.put(gauss(y-1,5),99,.45)
    for line in [39,73]:
     q.put(band(y-line-x*.1+q.rag,1.2),69,.52)
     q.put(band(y-line+3-x*.1,.71),240,.79)
    q.put((y>81)&(x<9),232,.77)
    q.put(band(x-4,3)*gauss(y-87,7),244,.71)
    q.put(band(y-82,.65)*(x<10),89,.83)
    q.tile(x0+j*45+11,1010,12,8);q.c[:]=157
 def rules(q):
  for stone in (False,True):
   x0,w,h=(117,97,588) if stone else (6,101,1009)
   x,y=q.tile(x0,6,w,h)
   u=x/w;t=h-y
   q.c[:]=np.interp(u,[-.05,0,.06,.26,.35,.39,.46,.5,.6,.84,.85,.89,.95,.99],[245,247,187,146,151,90,74,149,161,183,193,212,241,243])
   if stone:
    q.c[:]+=32
    q.put(((u>.35)&(u<.5))|(u>.85),117)
    for i in range(7):
     q.put(band(t-(.266+.39*i)*588/2.9,8.7)*((u>.349)&(u<.503)),61)
   else:
    q.c[:]-=45
    q.put((u<.027)|(u>.887)|band(u-.835,-.489).astype(bool),240)
    q.put(band(u*w-5.2,.78),52)
   q.c[:]+=q.wash*7+q.fiber*4+q.grain*4+noise(x,y,3,4,63)*5
   for j in [0,1]:
    t0=(u-.5*j)*w
    for edge in [0,1]:
     spacing=(17 if stone else 14.5) if not edge else (19.8 if stone else 15.73)
     index=np.floor((t+spacing/2)/spacing)
     length=np.where(index%5==0,15.6,np.where(index%2==0,9,5.5))
     d=t0 if edge==0 else .35*w-t0
     line=abs(t-index*spacing)
     q.put((d>=0)*sat(length-d+q.rag*.4)*sat(np.where(index%5==0,2.15,1.4)-line+q.rag*.31),31 if edge else 47,.93)
     q.put((d>=0)*sat(length-d)*band(line-2,.6),227,.5)
    q.put(band(t0-17.5,.5),69,.63)
    q.put(band(t0-18.6,.5),239,.61)
   q.put((y<4)|(t<4),49,.67)
   # End ferrules and the engraved zero. One is half a division late.
   for center in [w*.175,w*.675]:
    u0=x-center
    for end in [y,t]:
     r=np.hypot(u0,(end-24)*(.92 if stone else 1.045))
     q.put((abs(u0)<16)*band(end-24,14),109+10*q.fiber+7*q.wash,.79 if stone else .56)
     q.put(band(r,11),57+q.wash*9)
     q.put(band(r,9.4),173+q.fiber*6)
     q.put(band(r,7.1),135+q.tooth*8)
     q.put(band(r-5.9,.7)*(np.sin(np.arctan2(u0,end-24)*8)>.25),52)
     q.put(band(r,1.3),33)
     for z0 in [7,39]:
      q.put(band(end-z0,.9)*(abs(u0)<15),48)
      q.put(band(end-z0-1.7,.67)*(abs(u0)<15),213)
    if stone:
     for v0 in (86,190,264,414,491):
      q.stroke((x0+center-12,v0-10),(x0+center+10,v0+19),6,129,.43,2,1)
      q.stroke((x0+center-13,v0-5),(x0+center+3,v0+15),2,245,.63,2,1)
   if stone:
    for edge in [w*.36,w*.865]:
     q.put(gauss(x-edge,1.8),239+5*q.tooth,.83)
   for i in range(2):
    q.tile(165 if not stone else 118,603+13*i,40,4,3);q.c[:]=163 if i==1 else 89
  x,y=q.tile(118,630,95,122)
  q.c[:]=np.interp(x,[0,16,31,47,63,79,95],[114,114,235,243,165,97,114])+q.rag*5
  q.put(y<61,213+20*np.cos(x*.15)+6*q.fiber);q.put((y>61)&(y<69),98);q.put((y>88)&(x>46),88,.54)
  q.tile(118,844,93,108);q.c[:]=16
  q.tile(118,967,91,24);q.c[:]=26
  q.tile(173,1004,31,14);q.c[:]=159
 def face(q,pic):
  # Front and profile registers follow every sculpted brow/nose/jaw section
  x,y=q.tile(678,16,340,248)
  j=(x-170)*28/340;u=abs(j)
  py=(q.y-245)/.275+858
  wide=np.interp(py,[l[0] for l in hc[::-1]],[l[1] for l in hc[::-1]])
  px=397+np.sign(j)*wide*np.interp(u,np.arange(11),[0,.089,.193,.29,.47,.674,.832,.94,1,1.12,1.25])
  fade=smooth((u-5.35)/2.4)
  px+=1.2*np.sin(py*.013)
  front=sample(pic,px,np.clip(py,30,840))
  # stay inside the pigment at the edge of the skull
  xt=np.interp(py,[0,50,110,210,340,530,710,840],[18,85,148,216,167,153,131,40])
  fade=np.maximum(fade,smooth((abs(px-397)-xt+10)/25))
  sx=np.interp(u,[0,3,4,5,6,7,8,9,10,11,12,13,14],[906,920,948,987,1020,1070,1140,1204,1267,1318,1360,1399,1422])
  sy=py-smooth((u-6)/6)*smooth((py-530)/290)*88
  sx=np.maximum(sx,np.interp(sy,[0,50,100,150,220],[1340,1220,1080,1044,975])+6)
  sx=np.minimum(sx,np.interp(sy,[10,40,92,183,295,393,440,500,562,603,676,750,848],[1341,1320,1375,1407,1432,1430,1407,1340,1326,1304,1276,1256,1230])-10)
  side=sample(pic,sx,sy)
  v=lerp(front,side,fade)
  # ink shadow on the far plane of the face, reserve on opposite cheek and forehead
  lit=smooth((.48-j+.18*q.wash)/1.2)
  k=(1-fade*.67)*smooth((py-120)/96)
  v=v*(1+k*(lit*.415-.275))+k*(lit*14-6)
  v=np.where(v<106,v*.82,v)
  q.c[:]=v+q.grain*2+q.wash*2
  q.put(smooth((105-py)/71),40+q.wash*6+q.fiber*6,.95)
  # crowning locks lose their edge in the light
  for side in [-1,1]:
   for z0,w0 in [(0,4),(18,3),(40,4),(56,6)]:
    q.stroke((848+side*z0,18+z0*.26),(848+side*(z0-10),52+z0*.24),w0,104 if side<0 else 81,.59,1.5,1)
  q.put(smooth((py-815)/40),63+q.fiber*4+q.wash*7,.93)
  q.put(smooth((py-854)/15),40+q.wash*8,.86)
  q.put((q.y>255),29+q.rag*3)
  q.rim(abs(u-8.7)*12,py,((py<213)&(py>154)),4.7,22)
  q.rim(abs(py-77+7*u)*.27,x,(u<6)&(j<0),3.,65)
  q.tile(119,768,89,61);q.c[:]=54+10*q.wash+11*q.fiber
 def paint(q,pic):
  q.front();q.tails();q.limbs();q.hands();q.rules();q.face(pic)
  c=q.im.reshape(1024,q.size,1024,q.size).mean((1,3))
  a=sat((c-5)/66)
  return np.clip(np.stack([c*1.01+2*a,c,c*.975-1.2*a],-1),4,255).astype('uint8')
if __name__=='__main__':
 from PIL import Image
 pic=np.asarray(Image.open('portrait.png').convert('L'),float)
 Image.fromarray(Paint().paint(pic)).save('tmp/ink.jpg',quality=98,subsampling=0)
