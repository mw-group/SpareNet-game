from cut import *
def coat(m):
 # Paired front & back pattern halves meet at the armhole and share the side seam.
 levels=[(285,232,180,174),(316,232,181,176),(395,230,181,178),(490,229,179,177),
 (546,228,181,176),(608,226,178,174),(704,223,173,170),(792,221,167,161),
 (863,218,155,144),(926,214,145,132),(992,209,143,133),(1064,204,142,131),
 (1116,201,135,128),(1163,201,138,124),(1226,203,142,123),(1276,205,147,126),(1320,211,148,126)]
 F=[];B=[]
 for i,(z,w,f,b) in enumerate(levels):
  for front,A in [(True,F),(False,B)]:
   g=1 if front else -1;a={}
   for j in range(-8,9):
    if not front and i>=8 and abs(j)==8:a[j]=F[-1][j];continue
    d=abs(j);s=1 if j>=0 else -1;k='R' if s>0 else 'L'
    if i<8 and d==0 and not front:continue
    t=j*pi/16;u=sin(t);l=cos(t)
    x=w*ss(u,.98);y=g*(f if front else b)*l**(.54 if front and i<8 else .78)
    zz=z
    # Hard bias bends, riding diagonally through the pattern.
    kink=sin(4*t+z*.003+g*.74)+.45*cos(7*t-.004*z)
    amt=[4,4,4,4,3,6,6,4,5,4,4,4,6,6,4,4,4][i]
    zz+=5*sin(3*t+g)+5*sin(t-.4)
    zz+=u*[6,7,18,37,49,45,27,-14,-21,-24,0,36,39,34,17,-2,-15][i]*g
    if i<3:zz+=(4*sin(t*4+1.2*g)+4*u*u)*(1-i*.41)
    x+=u*(amt*kink+4*cos(3*t+z*.003))
    y+=l*g*(amt*kink+[1,0,-2,-4,6,2,-3,-4,4,-1,0,-7,5,0,-2,3,0][i])
    dr=smooth((930-z)/421)
    if i<8:
     # Deep side vents with a close overlap in profile.
     if d==8:
      y=g*(8+dr*18);x-=s*(3+dr*3)
     elif d==7:y+=g*(-11+dr*1)
     if d<=3 and not front:
      x-=s*[0,17,11,6][d] * (.63+.37*dr)
      if not front:y-=6*dr
    if i>=8 and not front and j<0:
     y+=17*exp(-((x+124)/61)**2-((zz-901)/86)**2)
    if i<8 and not front:y-=12*smooth((817-z)/320)*abs(u)**1.2
    if i<8 and front and d<=6:
     y+=(12+19*sin(i*.415))*smooth((8-d)/4)
    if 9<=i<=15:
     x*=1-(.016+.044*abs(u)**4)*smooth((i-8)/2)*smooth((16-i)/1.5)
     y*=1-(.077+.073*max(0,l))*smooth((i-8)/2)*smooth((17-i)/2)
    if i in [13,14,15]:
     x-=s*(10 if i==15 else 4)*abs(u)**6
    if i==16:
     y*=1-.142*max(0,l) if front else 1
     zz+=25*abs(u)**3
     if d>=7:
      ang=(-4+(8-d)*g)*pi/8
      x,y,zz=line(s,100,65*sin(ang),65*cos(ang))
      x-=s*16;zz+=3
    if not front and i<=7 and s<0:
     y+=exp(-((zz-603)/118)**2)*l**4*20
    if i<=11:
     leg='leg'+k;shin='shin'+k
     if front:
      # Cut on the bias across the knees. The centre belongs to both thighs.
      t1=smooth(abs(x)/(246-153*smooth((z-395)/375)))
      side=blend(leg,shin,.23*smooth((521-z)/220))
      mid=blend('skirtF',blend('legR','legL',.5),.085)
      ww=blend(mid,side,.76*t1 if x else 0)
      if i>=8:ww=blend(ww,'hips',[.27,.53,.76,.93][i-8])
     else:
      ww=blend(leg,shin,.97*smooth((690-z)/275))
      ww=blend('skirtB',ww,.99*smooth((918-z)/403))
      if i<=7 and s<0:
       ww=blend(ww,'skirtB',.73*smooth((z-403)/359)*l)
      ww=blend(ww,'hips',smooth((z-977)/105))
     if d==8 and i>=8:ww=blend(blend('leg'+k,'skirtB',.4),'hips',smooth((z-836)/184))
    else:
     ww=blend('hips','spine',smooth((zz-1052)/139))
     ww=blend(ww,'chest',smooth((zz-1150)/172))
     if 12<=i<=16:
      ww=blend(ww,'shoulder'+k,.12*smooth((d-3)/4)*smooth((i-11)/3))
     if i==16 and d>=7:ww=blend('shoulder'+k,'arm'+k,.50 if d==8 else .55)
    if (i==15 and ((d==8 and front) or (j==-7 and not front))):x*=.954
    a[j]=m.pt(vec(x,y,zz),ww)
   if i<8 and not front:
    for s in [-1,1]:
     x,y,zz=m.p[a[s]]
     a[0,s]=m.pt(vec(s*(6+dr*7),y-2,zz+3),m.w[a[s]])
   else:
    for s in [-1,1]:a[0,s]=a[0]
   A.append(a)
   if i:
    for s in [-1,1]:
     def half(r):
      h=[r[0,s]]+[r[j*s] for j in range(1,9)]
      return h if s>0 else h[::-1]
     v0=(levels[i-1][0]-285)/1035;v=(z-285)/1035
     m.strip('front' if front else 'back',half(A[-2]),half(a),v0,v,False,0 if s<0 else .5,.5 if s<0 else 1)
 # Folded returns behind the three vents. Each leaf hinges on a continuous edge.
 for name,s in sides:
  for back in (0,1,2):
   key=['fly','storm','vent'][back]+name;buf=[]
   A=F if back==0 else B
   for i in range(8):
    q=A[i][8*s if back<2 else (0,s)]
    x,y,z=m.p[q];row=[q]
    scale=.58+.42*smooth((8-i)/5)
    for ii in range(2):
     if back==2:
      P=vec(x-s*scale*[2,37][ii],y+scale*[53,71][ii],z+6+ii*4) if s>0 else vec(x+scale*[2,10][ii],y+scale*[12,22][ii],z+7+ii*4)
      # Lap both returns at the hem, tapering out below the knees.
      if ii==1:
       if s>0:P-=vec(30,3,5)*smooth((540-z)/185)
       else:P+=vec(8,0,-3)*smooth((371-z)/68)
     else:P=vec(x-s*scale*([14,18][ii] if not back else [33,39][ii]),y+(-1 if not back else 1)*scale*([15,36][ii] if not back else [-8,-27][ii]),z+9-ii*3)
     row.append(m.pt(P,m.w[q]))
    if i:m.strip(key,buf[-1],row,(i-1)/8,i/8)
    buf.append(row)
   apex=A[8][8*s if back<2 else (0,s)]
   for j in range(2):m.face(key,[row[j],row[j+1],apex],[(j*.5,.875),((j+1)*.5,.875),(0,1)])
 # Sleeve and saddle share a full curved armscye.
 across={}
 for k,s in sides:
  ring=[F[-1][7*s]]
  for j in range(1,14):
   t=(j-3)*pi/8;u=sin(t)
   ring.append(m.pt(line(s,101,66*u,68*cos(t)),blend('shoulder'+k,'arm'+k,.48+.28*smooth((u+1)/2))))
  ring+=[B[-1][s*7],B[-1][s*8]]
  across[s]=ring
  prev=ring
  for i,(d,w,v) in enumerate([(135,64,.16),(159,62,.27),(188,60,.41),(217,58,.58),(243,60,.76),(266,57,1)]):
   row=[]
   for j in range(16):
    t=(j-3)*pi/8;u=sin(t);l=cos(t)
    dd=d+[6,8,10,8,7,5,5][i]*sin(2*t+.7*s+.21*i)-max(l,0)**2*[2,5,13,24,29,40,40][i]
    width=w+[3,3,3,3,2,1,1][i]*(sin(4*t+.6*i+s)+.57*cos(3*t-i*.47))
    p=line(s,dd,u*width,l*width)
    ww=blend('shoulder'+k,'arm'+k,min(1,.80+.17*u+.081*i))
    if i>=4:ww='arm'+k
    if i<5:ww=blend(ww,'shoulder'+k,(.13 if s<0 else .095)*smooth((5-i)/3))
    row.append(m.pt(p,ww))
   m.strip('sleeve'+k,prev,row,vt if i else 0,v,True)
   prev=row;vt=v
 base=[F[-1][0]]
 for s in (1,-1):
  h=[F[-1][s*j] for j in range(1,7)]+across[s][:-1]+[B[-1][s*j] for j in range(6,0,-1)]
  base+=h+[B[-1][0]] if s>0 else h[::-1]
 assert len(base)==56
 prev=base
 # Swept shoulder cape. A slight underturn on the outside edge.
 # Radial sections start at the front, passing over each shoulder.
 for i in range(7):
  row=[]
  for j in range(56):
   h=min(j,56-j);s=1 if j<=28 else -1;k='R' if s>0 else 'L'
   d=min(h,28-h);g=1 if h<=14 else -1
   t=d*pi/28;u=sin(t);l=cos(t)
   x=[0,27,53,80,105,131,158,183,207,230,254,279,300,316,322][d]
   y=[168,168,167,165,161,156,149,139,128,119,110,97,77,44,0][d]
   z=[1443,1438,1425,1407,1397,1399,1411,1430,1447,1458,1464,1463,1459,1450,1444][d]
   if g<0:z-=l*6;y+=l*2
   A=vec(s*x,g*y,z)
   C=vec(s*149*ss(u,.82),g*(163 if g>0 else 154)*l**.81,1551-32*max(0,l)**2)
   a=[0,0,.082,.291,.55,.80,1][i]
   P=mix(A,C,a)
   P+=vec(s*u*18,g*l*10,17-13*l**2)*sin(pi*a)
   if i==0:P+=vec(-s*u*17,-g*l*18,-6+u**4*11)
   P+=vec(s*u*2*sin(5*t),g*l*2*sin(j*.43),2*sin(.44*j+.25*i))
   w=blend('chest','shoulder'+k,smooth((d-2)/10)*[.72,.72,.69,.63,.44,.26,.10][i])
   w=blend(w,'arm'+k,smooth((d-5)/9)*[.76,.76,.70,.49,.29,.11,.024][i])
   if i>=4:w=blend(w,'neck',[.08,.20,.38][i-4])
   row.append(m.pt(P,w))
  vs=[0,.17,.225,.30,.49,.69,.86,1]
  m.strip('yoke',prev[14:]+prev[:14],row[14:]+row[:14],vs[i],vs[i+1],True)
  prev=row
 for i,(w,f,b,z) in enumerate([(121,154,144,1573),(122,151,142,1555),(109,111,107,1514),(66,71,71,1503)]):
  a=[]
  for j in range(32):
   t=pi*j/16;u=sin(t);l=cos(t)
   p=vec(w*ss(u,.72),(f if l>0 else b)*ss(l,.72),z-([36,41,19,10][i])*max(0,l)**2)
   if i<2:
    p[2]-=4*abs(u)**6
    # Let the shoulder rise up under the curve of the crown.
    # At the cheek the edge must still dip under the chin.
    n=smooth((.42-l)/.42)
    p[2]+=n*(13 if i==0 else 7)
    p[0]*=1.-(.048 if i==0 else .023)*n*abs(u)**3
    p[0]*=1+.057*smooth((l-.12)/.45)
   a.append(m.pt(p,blend('chest','neck',[.5,.51,.39,.18][i])))
  m.strip('neck',prev[14 if i==0 else 8:]+prev[:14 if i==0 else 8],a[8:]+a[:8],i/4,(i+1)/4,True)
  prev=a
