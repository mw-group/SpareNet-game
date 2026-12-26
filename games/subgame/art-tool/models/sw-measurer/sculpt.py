from gesture import *
def pos(n):return initial[n][0]
def ori(n):return initial[n][1]
def att(n,x,y,z):return pos(n)+ori(n)@v(x,y,z)
def blend(a,b,t):
    if isinstance(a,str):a={a:1}
    if isinstance(b,str):b={b:1}
    d={k:w*(1-t) for k,w in a.items()}
    for k,w in b.items(): d[k]=d.get(k,0)+w*t
    return d
def trig(u):return -sin(u*2*pi),-cos(u*2*pi)
class Clay:
    def __init__(self,name):
        self.name=name
        self.P=[];self.W=[];self.F=[];self.U=[];self.parts=[]
    def add(self,p,w):
        self.P.append(p)
        if isinstance(w,str):w={w:1}
        self.W.append({k:a for k,a in w.items() if a>1e-7})
        return len(self.P)-1
    def face(self,l,uv,region):
        self.F.append(list(l));self.U.append(uv);self.parts.append(region)
    def band(self,a,b,t,z,w,skip=(),tufts=None):
        n=len(a)
        for i in range(n):
            if i in skip:continue
            j=(i+1)%n
            ids=[a[i],a[j],b[j],b[i]]
            uv=[(i/n,t),((i+1)/n,t),((i+1)/n,z),(i/n,z)]
            if tufts and i in tufts:
                dx,dy,dz=tufts[i]
                p=np.mean([self.P[k] for k in ids],axis=0)
                tip=self.add(p+ori('head')@v(dx,dy,dz),'head')
                for k in range(4):
                    self.face([ids[k-1],ids[k],tip],[uv[k-1],uv[k],((i+.54)/n,t*.63+z*.37)],w)
            else:self.face(ids,uv,w)
    def end(self,L,w):
        self.face(L,[(.5+.5*trig(i/len(L))[0],.5+.5*trig(i/len(L))[1]) for i in range(len(L))],w)
    def tidy(self):
        ids=sorted({i for face in self.F for i in face})
        self.P=np.array([self.P[i] for i in ids]);self.W=[self.W[i] for i in ids]
        remap={i:j for j,i in enumerate(ids)}
        self.F=[[remap[i] for i in l] for l in self.F]
        print(self.name,len(ids),sum(len(l)-2 for l in self.F),'tris')
def body():
    m=Clay('body')
    T=[]
    # Transverse sections through coat. Split gussets below hip; armholes above bust.
    for i,(bone,height,width,depth,rear,wt,t) in enumerate([
      ('hips',-35,181,119,142,0,1),('hips',41,183,122,131,0,.89),
      ('spine',-15,150,109,108,.76,.79),('spine',13,144,110,105,1,.735),
      ('spine',68,153,114,98,.06,.63),('chest',-36,172,128,104,.64,.51),
      ('chest',18,182,140,108,1,.4),('chest',83,174,119,106,1,.27),
      ('chest',134,153,95,93,1,.169),('chest',155,111,87,88,1,.107),
      ('chest',188,94,71,80,1,.045),('chest',181,61,60,60,1,0)]):
        L=[]
        for j in range(16):
            x,y=trig(j/16)
            u=abs(x)
            h=height
            if i<3:w=blend('hips','spine',wt)
            elif i<4:w='spine'
            else:w=blend('spine','chest',wt)
            if 5<=i<=9:
                w=blend(w,'shoulder'+('R' if x<0 else 'L'),max(0,(u-.55)*2)*[.23,.44,.62,.61,.25][i-5])
            if y<-.1 and i>=2:
                w=blend(w,'cape1' if i>=5 else 'cape2',.2*abs(y))
            if i<=1:
                w=blend(w,'skirtB' if y<0 else 'skirtF',.28*(1-u))
            if i==0:h-=34*abs(y)**4
            if i>=8:h-=[18,17,19,10][i-8]*max(y,0)**3
            if i==10:h+=21*abs(x)
            if i>7:h-=max(0,-y)*[21,27,39,55][i-8]
            d=(depth if y>0 else rear)*y
            if i in [5,6,7]:d+=max(y,0)*(u*28-7)
            p=att(bone,x*width,d,h)
            if i<=2 and x>0:
                p+=v(10,25,1)*x*(2-i)
                if i==0:p+=v(25,18,37)*x
            if i<=2 and x>0:p+=v(-29,-50,30)*x*(1-i*.32)
            if 5<=i<=8 and x>0:p-=X*max(0,x-.60)*[80,135,110,55][i-5]
            if i==0 and x<0:p+=v(-12,28,-4)*abs(x)
            if i<=2 and y<0:p-=v(0,18,27)*abs(y)*(1-i*.5)
            L.append(m.add(p,w))
        if i:m.band(T[-1],L,prev,t,'coat',[3,4,11,12] if 6<=i<=8 else [])
        T.append(L);prev=t
    neck=T[-1]
    for i,(z,a,b,c) in enumerate([(-47,46,52,44),(-27,44,50,41),(-15,49,61,49)]):
        L=[]
        for j in range(16):
            x,y=trig(j/16)
            h=z-(12*max(y,0)**3 if i==2 else 0)
            p=att('head',a*x,y*(b if y>0 else c),h)
            w=blend('neck','head',[.26,.6,.95][i])
            if i==0:w=blend('neck','chest',.54)
            if i==0:p=mix(p,m.P[neck[j]],.57)
            if i<2:p[2]-=max(0,y)*9
            if y<0:p+=v(0,24,-5)*abs(y)
            if i==2:p[1]+=14*max(0,y)
            L.append(m.add(p,w))
        m.band(neck,L,[1,.63,.26][i],[.63,.26,0][i],'neck')
        neck=L
    head(m,neck)
    bridge=[m.add(v(0,0,245),'hips')]
    for k,s in sides.items():
        def idx(j):return (j if s==-1 else -j)%16
        # Ring begins at inside of wrist/sleeve and continues towards its front.
        opening=[T[5][idx(j)] for j in (3,4,5)]+[T[h][idx(5)] for h in (6,7)]+[T[8][idx(j)] for j in (5,4,3)]+[T[h][idx(3)] for h in (7,6)]
        arm(m,k,s,opening)
        leg(m,k,s,[T[0][idx(j)] for j in range(9)]+bridge)
    return m

def head(m,prev):
    # z, half width, frontal plane, occiput, nose bridge, landmarks on portrait
    rows=[(-18,56,103,66,0,531),(-3,62,106,71,0,503),
        (18,66,103,80,1,439),(26,67,105,83,1,417),(34,68,103,86,1,398),
        (47,71,100,88,6,362),(56,73,99,90,23,337),(72,76,100,93,14,298),
        (87,77,95,96,13,257),(101,78,102,96,4,220),(118,82,99,97,0,177),
        (139,87,95,95,0,128),(163,78,79,80,0,72),(183,55,56,53,0,27),
        (191,31,33,26,0,3)]
    # the spacing of the facial edge loops follows the eye and alar crease
    for i,(z,a,b,c,nose,d) in enumerate(rows):
        L=[]
        for j in range(16):
            k=abs(j-8)
            ang=[0,10,26,46,71,91,120,150,180][k]*pi/180
            side=1 if j>=8 else -1
            x=side*a*sin(ang);y=(b if k<=4 else c)*cos(ang);h=z
            if i<=1:
                h+=max(0,min(1,(k-1)/4))*[24,18][i]
                x*=[.96,.98][i]
            if 2<=i<=6:h+=(6-i)*min(k/6,1)*1.7
            if k in [2,3,4]:
                y+=[5,8,9][k-2]+(6 if i in (6,7) else 0)
                if i==8:y-=4
            if k==1:
                y+=nose*(.38 if i==6 else .19)
                if i in [5,6]:x*=1.19
            if k==0:y+=nose
            if k==5 and 3<=i<=8:
                x+=side*[2,6,10,11,12,5][i-3];y+=7
            if k>=5 and i<5:
                y-=8
                if k>=6:h+=7*(k-5)/3
            if i>=10 or (k>=6 and i>=5):
                x+=sin(j*3+i*.41)*5
                h+=sin(j*1.75+i*.62)*5
                y+=cos(j*2.7+i*.36)*4
            if i>=12:x-=5*(i-12);h+=6*(i-11)
            w=blend('head','neck',(.15 if i<3 else 0)*max(0,1-k/2))
            L.append(m.add(att('head',x,y,h),w))
        tufts={5:{1:(-18,-19,-30),14:(19,-17,-27),0:(-9,-27,-4)},
              8:{2:(-21,-16,-20),13:(23,-10,-26),15:(9,-18,-18)},
              10:{3:(-15,14,-28),12:(18,7,-32),1:(-18,-24,-18),14:(15,-21,-17)},
              11:{4:(-23,16,-30),5:(-28,11,-28),10:(13,12,-17),13:(30,0,-6)},
              12:{3:(-31,9,-9),6:(-29,14,-29),11:(19,11,-15),14:(24,-17,-6),0:(-17,-15,8)},
              13:{2:(-31,2,4),12:(30,6,10),8:(-7,13,2),15:(20,-21,10)},
              14:{5:(-25,8,7),10:(17,19,-2),13:(27,-10,4)}}
        m.band(prev,L,(560 if i==0 else rows[i-1][-1])/560,d/560,'face',tufts=tufts.get(i))
        prev=L
    m.end(L,'crown')
def arm(m,k,s,opening):
    U='arm'+k;F='fore'+k;H='hand'+k;Q='fingers'+k
    A=pos(U);B=pos(F);C=pos(H)
    prev=opening
    axis=unit(B-A)
    for i,(d,r,b,t) in enumerate([(47,81,82,.072),(104,78,78,.158),(138,84,79,.215),
       (164,61,62,.26),(213,73,66,.34),(239,55,50,.4),(251,67,64,.423),(295,65,59,.499),
       (301,43,40,.521),(339,44,39,.58),(422,34,32,.713),(487,26,24,.84),(531,26,20,.90)]):
        a=sat(d/287);q=sat((d-287)/244)
        center=mix(A,B,a)+(C-B)*q
        D=unit(mix(B-A,C-B,smooth((d-213)/129)))
        normal=unit(np.cross(D,Y))*s
        fwd=unit(np.cross(normal,D))*s
        L=[]
        for j in range(10):
            u,l=trig((j-1)/10)
            # position 1 inner, 3.5 anterior, 6 outer
            out=l;front=-u
            size=1+(.08*sin(j*4.4+i*.98) if i<=7 else .018*sin(j*2.3))
            p=center+(out*normal*r+front*b*fwd)*size
            if i<=7:p+=D*(sin(j*2+i*1.15)*9+front*8)
            if i<5:
                fix=sat((-out+.52)*.87)
                p+=v(43*s,34 if s==1 else 0,0)*fix*sat((5-i)/2)
                if i<=2:
                    anchor=m.P[opening[j]]
                    p=mix(p,anchor,([.80,.52,.18][i])*fix)
            if s==1 and i<7:
                if i<4:
                    # Sweep the shoulder towards the camera as the left arm reaches down.
                    ax=unit(v(-.44,.27,-.85))
                    normu=unit(X-ax*ax[0])
                    normv=unit(np.cross(normu,ax))
                    c=[v(194,264,624),v(166,318,573),v(132,346,527),v(111,349,486)][i]
                    su,sl=trig((j-1-[2.5,1.6,.8,.28][i])/10)
                    p=c+(normu*sl-normv*su)*[86,82,77,68][i]
                    if i<2:p=mix(p,m.P[opening[j]],[.55,.14][i])
                if i>=4:p+=v(-15,10,0)
            
            if s<0 and i in (1,2,3,4,5,6):p+=v(-18,-5,0)
            
            w=blend(U,F,smooth((d-222)/126))
            if i==0:w=blend(U,'shoulder'+k,.55)
            if s==1 and i<=2:
                w=blend(U,'shoulder'+k,[.92,.6,.24][i])
                p+=v(5,30,0)*sat(-out+.12)*[.76,1.,.4][i]
            if i>10:w=blend(F,H,.04 if i==11 else .54)
            if i in (5,6,7,8,9,10):
                w=blend(U,F,[.17,.31,.54,.64,.80,.98][i-5])
                if s<0:w=blend(U,F,[.34,.425,.50,.55,.66,.87][i-5])
                if s<0:p-=fwd*max(front,0)*[7,11,12,10,5,1][i-5]
            if i in (1,2,3,4,5) and s==1:
                p+=v(0,6,4)*max(0,-front+.18)
            
            L.append(m.add(p,w))
        m.band(prev,L,0 if i==0 else pt,t,'arm'+k)
        pt=t;prev=L
    # position six is the outside of the hand, 3/4 dorsal
    side=ori(H)@unit(v(.643*s,0,.766))
    front=ori(H)@Y
    D=unit(pos(Q)-C)
    pt=0
    for i,(d,w,h,y,t) in enumerate([(20,34,21,1,.12),(56,41,24,2,.33),(82,40,24,3,.5),(105,39,19,9,.68),(124,36,16,9,.84),(135,31,11,1,1)]):
        L=[]
        for j in range(10):
            u,l=trig((j-1)/10)
            out=np.sign(l)*abs(l)**.78
            fwd=np.sign(-u)*abs(u)**.76
            z=d-(max(0,out)*11+abs(out)*4)*(i/5)
            p=C+D*z+side*out*w+front*(fwd*h+y)
            wt=blend(H,Q,smooth((d-65)/43))
            if s==1:
                p+=side*(sat((d-54)/48)*(37-13*out))
            else:p+=front*(sat((d-51)/54)*19)
            
            if i<=1 and out<-.5:p+=side*(7 if i else 1)
            L.append(m.add(p,wt))
        m.band(prev,L,pt,t,'hand'+k,[0,1] if i in [1,2] else [])
        if not i:loops=[]
        loops.append(L);pt=t;prev=L
    m.end(L,'tip'+k)
    prev=[loops[0][j] for j in [0,1,2]]+[loops[1][2]]+[loops[2][j] for j in (2,1,0)]+[loops[1][0]]
    # thumb turns towards the line
    for i,(d,dx,y,r) in enumerate([(60,-49,-7,15),(88,-47,-15,14),(111,-37,-21,11)]):
        L=[]
        for j in range(8):
            u,l=trig((j-1)/8)
            L.append(m.add(C+(v(-16,0,-10)*[0,.064,1][i] if s<0 else O)+D*(d+l*r*(.8 if i==0 else .2))+side*(dx+l*r*(.42 if i==0 else .85))+front*(y-u*r),blend(H,Q,i*.22)))
        m.band(prev,L,i/3,(i+1)/3,'thumb'+k);prev=L
    m.end(L,'nail'+k)

def leg(m,k,s,prev):
    U='leg'+k;F='shin'+k;H='foot'+k
    A=pos(U);B=pos(F);C=pos(H)
    # Section centres, side and front radii along the break of the knee
    sec=[(128,106,108,.11),(221,105,106,.205),(300,114,105,.28),(307,81,77,.315),
         (348,82,69,.382),(400,77,68,.453),(451,64,61,.503),(520,66,64,.568),
         (567,52,50,.607),(587,61,58,.633),(610,56,51,.664),(705,49,45,.756)]
    shoe=ori(H)
    for i,(d,r,b,t) in enumerate(sec):
        ctr=mix(A,B,sat(d/400))+(C-B)*sat((d-400)/395)
        D=unit(mix(unit(B-A),unit(C-B),smooth((d-280)/241)))
        side=unit(-X+D*D[0])
        if k=="L":
            side=unit(mix(unit(v( .838,-.546,0)),X,smooth((d-325)/225)))
            side=unit(side-D*(side@D))
        forward=unit(np.cross(side,D))*s
        if d>535:
            side=unit(mix(side,shoe@X*s,smooth((d-535)/235)))
            forward=unit(mix(forward,shoe@Y,smooth((d-535)/235)))
        L=[]
        for j in range(10):
            a=(j-1.5*(1-smooth(d/388)))/10
            x,y=trig(a);x=-x
            q=1+(.094*sin(j*4.7+i*.99) if i<=8 else 0)
            p=ctr+(side*x*r+forward*y*b)*q
            if i<3:
                p+=D*((26 if x>0 else -37)*abs(x)+sin(j*2.9)*10)
                p+=side*(14+11*x)
                if k=='L':p-=forward*max(y,0)*20
                if not i:p=mix(p,m.P[prev[j]],.33)
            if 3<=i<=7:
                p+=D*(12*sin(i*.94+j*3.6))
                if i in (4,5,6) and y<0:
                    p-=forward*y*24
            if s<0:
                # compress the return of the bent knee into the fold of the trousers
                if 0<=i<=8:
                    p[2]=max(0,p[2])
                    if i<=4:p[2]+=max(0,-y)*(38 if i<3 else 32)
                    if i in (4,5,6,7,8):
                        p[2]=mix(p[2],[148,105,95,101,101][i-4],sat(-y*1.23))
                        p[2]=mix(p[2],[125,32,0,9,25][i-4],sat((y-.32)*1.75))
                        p[1]=mix(p[1],[237,227,198,151,120][i-4],sat(-y*1.3))
                if i==5:p[1]+=19
            if s>0 and i<4:
                p+=v(22,4,18)
                if i<2:
                    p[1]+=max(y,0)*45
                    p[0]+=max(0,-x)*19
                    p[2]-=max(-y,0)*44
                if i==0:
                    p[1]+=35
                    if j>=7:p[0]-=29
                    if j in (9,0): p+=v(-50,-36,-26)
                if i==2:p[1]-=35
                if i==1:p[1]-=15
                if i==3:p-=v(12,15,6)
            if k=='L' and 6<=i<=10:p[1]+=24
            if k=='R':
                if i in (1,2,3):p[2]+=max(0,-y)*[19,43,21][i-1]
                if i==4:p[2]=mix(p[2],123,sat(-y*1.6))
                if i==5:p[1]+=max(-y,0)*7
                if i in (4,5,6):
                    p[1]+=max(y,0)*[42,50,34][i-4]
                    if i==5:p[2]-=max(y,0)*11
                if i in (3,4):p[2]+=max(y,0)*31
                if i in (1,2):p+=v(-11,16,-19)*max(x,0)
                if i==8 or i==9:p[2]-=7
                if i in (0,1,2):p+=v(-12,-21,-24)*max(0,-y)
                if i==2:p+=v(-17,2,-5)*max(0,x)
                if i==10:p[2]-=10
            
            w=blend(U,F,smooth((d-320)/162))
            if i<3:
                w=blend(w,'skirtF' if y>0 else 'skirtB',[.21,.095,.045][i])
            if i>=10:w=blend(F,H,.28 if i==11 else .03)
            L.append(m.add(p,w))
        m.band(prev,L,0 if not i else pt,t,'leg'+k)
        pt=t;prev=L
    # Broad leather quarter, swept vamp, welt and raised left outsole
    for i,(z,r,front,back,t) in enumerate([(13,48,62,-55,.797),(-13,50,108,-58,.834),(-40,57,177,-64,.889),(-55,61,193,-68,.923),(-72-(30 if s>0 else 0),60,194,-67,1)]):
        L=[]
        for j in range(10):
            x,y=trig(j/10);x=-np.sign(x)*abs(x)**.79;y=np.sign(y)*abs(y)**.60
            mid=(back+front)*.5
            if i in [1,2]:mid=[11,29][i-1]
            yy=mid+(front-mid if y>0 else mid-back)*y
            xx=x*r*(1+.125*y)-max(0,y)*5
            if i in [1,2]:zz=z-max(y,0)*[13,4][i-1]
            else:zz=z
            p=C+shoe@v(s*xx,yy,zz)
            if s<0:p[2]=max(0,p[2])
            L.append(m.add(p,blend(H,'toe'+k,smooth((yy-90)/79))))
        m.band(prev,L,pt,t,'leg'+k)
        pt=t;prev=L
    m.end(L,'sole'+k)

def coil():
    m=Clay('coil')
    prev=None
    # Five bruised crowns in an eight-sided bundle. The turns are laid in the paint.
    for j in range(41):
        i=j%40
        u=i/40
        a=2*pi*u+.22
        x=sin(a);z=cos(a)
        up=unit(v(.09,.67,1));right=unit(v(1,.03,-.10))
        back=unit(np.cross(right,up))
        outer=unit(x*right+z*up)
        center=v(0,-126,560)+right*(x*315)+up*(z*316)+back*(14*sin(3*a)-7*cos(5*a))
        knot=1 if i%8 in [0] else (.65 if i%8 in [1,7] else 0)
        r=64+knot*25+sin(5*a)*4
        if i%8==4:r-=6
        L=[]
        for l in range(8):
            t=2*pi*l/8
            p=center+(outer*cos(t)+back*sin(t))*(r+3*sin(3*t+a))+outer*knot*11
            w=blend('hips','chest',smooth((p[2]-383)/351))
            L.append(m.add(p,w) if j<40 else first[l])
        if j==0:first=L
        else:m.band(prev,L,(j-1)/40,j/40,'coil')
        prev=L
    # The hand-held working length. Both ends terminate inside the curl of the fingers.
    R=pos('gripR');L=pos('gripL')
    for j in range(6):
        t=j/5
        ctr=mix(R,L,t)
        if j==4:ctr+=v(3,-25,-38)
        if j==3:ctr+=v(1,-22,-7)
        ring=[]
        for l in range(6):
            x,y=trig(l/6)
            p=ctr+ori('gripR')@v(0,x*16,y*16)
            if j==5:
                angle=(4+l)*pi/3
                p=ctr+v(22.6*cos(angle),0,23.09401*sin(angle))
            if j==4:
                
                D=unit(v(1,1.05,-.79))
                p=ctr+axes(D,v(-.4,1,.5))@v(0,x*16,y*16)
                
            ring.append(m.add(p,blend('gripR','gripL',t)))
        if j:m.band(old,ring,(j-1)/5,t,'span')
        old=ring
    # Saddle the hank high with hemp ties through the yoke.
    for side,anchors in [('R',[(-129,102,777),(-117,150,796),(-109,211,773)]),
                         ('L',[(141,124,772),(143,158,783),(146,215,759)])]:
        for j,a in enumerate(anchors):
            ring=[]
            for l in range(4):
                x,y=trig((l+.5)/4)
                p=v(*a)+X*x*20+v(0,[0,1,9][j],12)*y
                if j==0:
                    p[1]=([82,84,89,88] if side=='R' else [111,115,105,100])[l]
                if j==2:
                    # The saddle tie is cut on the bias to follow the shoulder.
                    p=v(*([(-121,199,757),(-121,219,751),(-94,221,756),(-94,201,761)] if side=='R'
                        else [(127,199,763),(128,222,756),(147,224,721),(147,199,737)])[l])
                ring.append(m.add(p,'chest'))
            if j:m.band(old,ring,(j-1)/2,j/2,'tie'+side)
            old=ring
    return m

def line(solo=False):
    m=Clay('sw-rope' if solo else 'line')
    # All running parts use an identical hexagonal lay, flat at the ground.
    sec=[(0,1),(900,1),(960,1),(969,1.53),(984,1.87),(1000,1.9),(1018,1.75),(1031,1.45),(1040,1),(1100,1),(2000,1)] if solo else [(300,1),(370,1),(392,1.54),(414,1.55),(440,1),(490,1),(513,1.55),(537,1.55),(560,1),(710,1),(900,1)]
    for j,(y,r) in enumerate(sec):
        ring=[]
        for l in range(6):
            t=l*pi/3
            p=v(cos(t)*22.6*r,y,20*r+sin(t)*23.09401*r)
            if r>1:p+=X*(r-1)*sin(y*.07)*7
            ring.append(m.add(p,'root'))
        t=(y-sec[0][0])/(sec[-1][0]-sec[0][0])
        if j:m.band(old,ring,pt,t,'rope' if solo else 'line')
        pt=t;old=ring
    return m
def relax(m):
    # Redistribute the sections where three flows meet, retaining ridges and trim.
    adj=[set() for _ in m.P]
    for l in m.F:
        for a,b in zip(l,l[1:]+l[:1]):
            adj[a].add(b);adj[b].add(a)
    for it in range(5):
        ps=m.P.copy()
        for i,(p,w) in enumerate(zip(m.P,m.W)):
            bone=max(w,key=w.get)
            if bone.startswith(('foot','toe','hand','fingers')):continue
            if bone=='head' and i>260:continue
            if bone.startswith(('leg','shin')) and p[2]<12:continue
            strength=.30 if it<2 else 0
            if bone.startswith(('head','neck')):strength=.28
            if bone.startswith(('leg','shin')):strength=.245
            if bone.startswith(('arm','shoulder')):strength=.245
            if i<82:strength=.33
            if strength>0:
                ps[i]=mix(p,m.P[list(adj[i])].mean(0),strength)
        m.P=ps
def model():
    allm=[body(),coil(),line(),line(True)]
    for m in allm:m.tidy()
    relax(allm[0])
    return allm
