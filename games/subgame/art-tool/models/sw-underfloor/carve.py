"""Section drawings and painted-surface coordinates. X across the paper, H down.
Each pair of half loops shares both rolls, including the bifurcations."""
import numpy as np
from math import sin,cos,pi,sqrt
from collections import Counter
K=2.1/985
DECK=.0205  # soles just clear of the central board in the rest pose
def pt(x,h,y=0):
    return np.array([(x-342)*K, y*.001, (1007-h)*K+DECK])
def blend(a,b,t):
    return {a:1-t,b:t}
def ler(a,b,t):return a*(1-t)+b*t
def clamp(t):return min(max(t,0.),1.)
def ramp(t): return clamp(t)**2*(3-2*clamp(t))
sides={'R':-1,'L':1}
# Artwork coordinates of the front, rear, light-catching roll, and brush phase.
def art(x,y,light=85,phase=None,x2=None,y2=None,shade=0):
    return np.array([x,y,1529-x if x2 is None else x2,y if y2 is None else y2,light,y if phase==None else phase,shade,0.,0.])
class Skin:
    def __init__(self):
        self.V=[];self.F=[];self.W=[];self.uv=[];self.st=[];self.panel=[];self.reg=[]
    def add(self,p,w,name):
        self.V.append(np.array(p));self.reg.append(name)
        total=sum(w.values())
        self.W.append({k:float(v/total) for k,v in w.items() if v>1e-6})
        return len(self.V)-1
    def pair(self,p,f,b,w,data,closed=False):
        a=self.add(p+[0,-f/1000,0],w,self.name)
        c=a if closed else self.add(p+[0,b/1000,0],w,self.name)
        if closed:assert f==b==0
        return (a,c,data)
    def begin(self,name,x,y,width,height):
        self.name=name
        self.tr=np.array([width,height])
        self.off=np.array([x,y])
        self.flip=np.array([x+width+10,y])
    def row(self,R,v,us=None,vs=None):
        if us is None:us=np.linspace(0,1,len(R))
        if vs is None:vs=[v]*len(R)
        return [(pair,np.array([u,w])) for pair,u,w in zip(R,us,vs)]
    def tri(self,a,b,c):
        for side in [0,1]:
            idx,st,uv=[],[],[]
            for pair,t in [a,b,c]:
                idx.append(pair[side])
                st.append([*pair[2],(self.V[pair[1]][1]-self.V[pair[0]][1])*500])
                uv.append(t*self.tr+(self.flip if side else self.off))
            self.F.append(idx);self.st.append(st);self.uv.append(uv);self.panel.append((self.name,side))
    def join(self,A,B):
        # Zipper along the common sections. Bias diagonals towards shortest in 3D.
        i=j=0
        while i<len(A)-1 or j<len(B)-1:
            def cost(p,q):
                u,v=p[0],q[0]
                if u[0]==u[1] and v[0]==v[1]:return 55
                return np.linalg.norm(self.V[u[0]]-self.V[v[0]])+.9*abs(p[1][0]-q[1][0])
            ca=cost(A[i+1],B[j]) if i<len(A)-1 else 100
            cb=cost(A[i],B[j+1]) if j<len(B)-1 else 100
            if ca<cb:self.tri(A[i],A[i+1],B[j]);i+=1
            else:self.tri(A[i],B[j+1],B[j]);j+=1
    def finalize(self):
        ed={}
        for i,f in enumerate(self.F):
            for a,b in zip(f,f[1:]+f[:1]):ed.setdefault(tuple(sorted([a,b])),[]).append((i,1 if a<b else -1))
        fail=[(e,v) for e,v in ed.items() if len(v)!=2]
        assert not fail,fail[:7]
        nb=[[] for f in self.F]
        for (a,x),(b,y) in ed.values():nb[a].append((b,-x*y));nb[b].append((a,-x*y))
        inv={};self.V=np.array(self.V); self.F=np.array(self.F);self.uv=np.array(self.uv);self.st=np.array(self.st)
        for i in range(len(self.F)):
            if i in inv:continue
            inv[i]=1;ls=[i]
            for j in ls:
                for k,z in nb[j]:
                    if k not in inv:ls.append(k);inv[k]=z*inv[j]
                    else:assert inv[k]==z*inv[j]
            a,b,c=self.V[self.F[ls]].transpose((1,0,2))
            vol=sum((np.cross(a,b)*c).sum(1)*[inv[t] for t in ls])/6
            print(len(ls),'faces, displacement %.2f L'%(1000*abs(vol)))
            for j in ls:
                if inv[j]*vol<0:
                    for x in (self.F,self.uv,self.st):x[j]=x[j,::-1].copy()
        print(len(self.V),len(self.F),Counter(self.reg))
        return self
# The dipped shoulder line and knot at the left flank are asymmetric in depth too.
def trunk(m):
    m.begin('smock',6,6,201,271)
    # h, edges, paint heights, diagonal hem bias, anterior/posterior depth
    rows=[
      (128,324,373,95,0,37,40),
      (151,243,452,125,-26,45,49),
      (173,222,477,161,-30,57,57),
      (216,228,472,205,-23,62,65),
      (263,235,458,263,-16,58,58),
      (302,250,447,302,-10,48,51),
      (331,250,454,331,-16,49,49),
      (359,242,457,359,-12,47,49),
      (394,235,470,394,-7,55,55),
      (426,239,464,426,0,59,59),
      (459,234,451,459,0,56,58),
      (514,225,452,514,0,54,57)]
    R=[];prev=None
    for i,(h,l,r,y,dy,f,b) in enumerate(rows):
        if i==9:continue
        arr=[]; n=6 if i==0 else 8
        for j in range(n+1):
            u=j/n; d=2*u-1; x=ler(l,r,u);hh=h+dy*d
            if i==0:hh+=2*d
            if i==1:hh-=8*abs(d)
            if i==2:hh-=6*abs(d)
            if i==4:hh+=5*abs(d)
            e=j in (0,n)
            joint=1<i<4 and e
            closed=(e and not joint) or (i==len(rows)-1 and j==4)
            a=max(0,1-d*d)**.42
            if joint:a=.73
            fd=f*a;bd=b*a
            datax=x; datay=y+dy*d
            if i==0:datax=ler(332,369,u);datay=94+d*3
            if i==1:
                datay=[139,137,134,127,120,113,104,98,91][j]
            if i==2:datay=157-27*d
            if i==4:datay=y-17*d
            if i in [6,7,8,9] and j in (6,7):
                # lift the diagonal gathering fold over the saved packet
                fd=[60,56,69,65][i-6]-(6 if j==6 else 0)
                bd*=.91
            if i==8 and j<5:fd+=6
            if i==9 and j in (1,2,5):fd-=6
            if i in [10,11]:
                if j in (2,6):fd+=9;bd+=8
                if j==4:fd*=.62;bd*=.55
            if i==11 and j==4:hh+=14
            if closed:fd=bd=0
            if i==0:w=blend('chest','neck',.75)
            elif i<5:
                q=clamp((abs(d)-.34)*1.28)*[0,1,.96,.77,.27][i]
                w=blend('chest','shoulder'+('R' if d<0 else 'L'),q)
            elif i<8:w=blend('chest','spine',(.4,.78,1)[i-5])
            else:w=blend('spine','hips',(.35,.80,1,1)[i-8])
            if i==11 and j!=4:w=blend('hips','leg'+('R' if d<0 else 'L'),.31)
            light=(1-abs(d))*(r-l)*K*500 if i>=4 else 95
            if i==1 and abs(d)>.5:light=10
            if i==1 and e:light=1
            if i==0:light=(1-abs(d))*65
            if i==1 and abs(d)>=.49:light=0
            xx=x if not e or i<4 else x+(-1 if j else 1)*3
            if i==1 and j==0:datax+=6
            if i==1 and j==n:datax-=7
            if i>3:datax=xx
            data=art(datax,datay,light,hh+50*d,shade= -12 if i in (6,9) and j in (3,4) else 0)
            arr.append(m.pair(pt(x,hh,0),fd,bd,w,data,closed))
        R.append(arr)
        v=[0,.11,.18,.275,.38,.47,.55,.62,.71,.79,.87,1][i]
        uv=m.row(arr,v)
        if prev:m.join(prev,uv)
        prev=uv
    return R
def crown(m,T):
    m.begin('face',765,289,251,103)
    m.flip=np.array([765,403]);prev=None
    # profiles from swept forelock to chin. Narrower cross sections over nose.
    rows=[
    (22,38,211,111,[0,0,0,0],0),
    (26,82,229,172,[0,33,40,41],33),
    (34,124,260,231,[0,29,44,54,47,48],55),
    (47,164,302,288,[0,15,31,39,36,49,57],68),
    (56,132,343,257,[0,23,42,50,39,53,63],69),
    (65,161,380,286,[0,20,38,55,49,55,69],64),
    (71,112,407,227,[0,28,46,42,45,56],56),
    (79,120,439,230,[0,25,36,42,48,45],54),
    (87,88,470,187,[0,24,36,42,46],45),
    (96,54,499,125,[0,25,40,49],42),
    (105,37,534,82,[0,27,42,46],36)]
    for i,(h,width,sy,sw,dp,b) in enumerate(rows):
        n=len(dp)-1;arr=[]
        for j in range(-n,n+1):
            d=j/n;a=abs(d);s=1 if j>0 else -1
            # cheek and eye planes, hair mass pulled out into dry broad tips
            fr={6:[0,.105,.24,.41,.62,.82,1],5:[0,.16,.37,.59,.8,1],4:[0,.21,.49,.78,1],3:[0,.32,.69,1]}[n][abs(j)]
            x=349+s*width*fr*.50
            z=h;cx=457+s*sw*fr;cy=sy
            if i==0:z+=a*3;cy=198+a*17
            if i==1:cy+=a*11
            if a==1:
                x+=(1 if j>0 else -1)*([0,1,-2,1,5,17,8,14,3,0,0][i] if s<0 else [0,1,7,12,1,-2,4,-2,3,0,0][i])
                if 2<=i<=7:z+=[4,-2,1,10,1,13][i-2] if s<0 else [-4,-2,0,2,1,-1][i-2]
                if 2<=i<=7:cy-=8
            if i in (8,9,10):z-=a*a*(2+i-8)*1.8;cy-=a**2*(10+(i-8)*13)
            edge=a==1 or i==0
            fd=dp[n-abs(j)]
            bd=b*(1-a*a)**.65 if not edge else 0
            if i==10:bd*=.94
            if a==1:fd=0
            if not edge and i==5 and abs(j)==1:fd=55
            light=min((z-22)*2.24,(1-a)*width*1.37) if i<8 else (1-a)*width
            data=art(cx,cy,light,2*x+z,x2=1322-s*sw*fr,y2=cy-9)
            if a==1 and i in (2,3,4,5,6,7):
                data[6]=-13
            arr.append(m.pair(pt(x,z,(-9+6*sin(i*1.3)) if a==1 and 1<i<8 else 0),fd,bd,{'head':1},data,edge))
        uv=m.row(arr,i*.085)
        if prev:m.join(prev,uv)
        prev=uv
    for j,p in enumerate(T):
        d=(j-3)/3
        p=list(p);p[2]=art(456+88*d,625,p[2][4],141,1322-89*d,627,-12);T[j]=tuple(p)
    m.join(prev,m.row(T,1))
def legs(m,R,k):
    s=sides[k]; l=s>0
    m.begin('leg'+k,427+149*int(l),6,65,271)
    prev=m.row(R[4:] if l else R[:5][::-1],0)
    # width, section, centre, warp and cut edges at hem
    L=[(551,287,42,55),(595,280,35,53),(634,280,32,48),(647,279,35,51),
       (664,277,39,54),(693,277,37,57),(704,278,19,33),(758,272,15,29),
       (773,270,21,38),(816,267,18,34),(856,271,13,23),(923,272,10,20),
       (958,271,15,28),(977,267,17,45),(993,262,26,59),(1003,259,28,63)]
    B=[(559,398,59,52),(598,398,64,53),(646,382,40,50),(659,375,30,48),
       (685,377,34,53),(707,376,30,49),(731,380,32,49),(744,376,18,35),
       (812,371,14,27),(828,372,19,36),(864,368,16,29),(922,368,10,20),
       (957,366,14,28),(977,371,17,44),(993,377,26,59),(1003,379,28,63)]
    for i,(h,x,r,depth) in enumerate(B if l else L):
        if i==3:continue
        arr=[]
        for j in range(5):
            d=(j-2)*.5;z=h; xx=x+d*r*s
            if not l and i==5:z+=[-3,-14,-11,-16,3][j]
            if l and i==6:z+=[10,-5,7,-11,-4][j]
            if l and i==2 and j==4:xx+=33;z+=14
            if l and i==1 and j==4:z+=10
            if i==0 and j==0:xx+=s*5
            little=i==15
            if little:z=1007 if abs(d)<1 else 1002
            if i<12:w=blend('leg'+k,'shin'+k,ramp((z-570)/111))
            else:w=blend('shin'+k,'foot'+k,ramp((z-933)/46))
            if i==0:w=blend('hips','leg'+k,.80)
            C=abs(d)==1 or little
            base=0 if C else depth*(1-d*d)**.51
            y=0 if i<12 else [0,-7,-8,-12][i-12]
            if i==14:
                y=-3
                z=1002-4*abs(d)
            if i==15:
                y=15-32*d;z=1007 if abs(d)<1 else 1004
            pix=x+d*s*(r-2.3)
            py=min(z,1003)
            if l and i==2 and j==4:pix=442;py=650
            if l and i==1 and j==4:pix=455;py=594
            if l and i==2 and j==3:pix=394;py=624
            if l and i==4 and j>=3:pix=389+(j-3)*12;py=686
            if i==11 and abs(d)<1:xx=x+d*s*12
            if i==15:pix=x+d*s*22;py=1003
            if not l and i==5 and j==4:pix=248;py=684
            if not l and j==0 and i<6:pix=min(pix,307)
            if not l and i==6:pix=277-d*14
            if not l and i==7:pix=271-d*11
            if l and i==6 and j==0:pix=402;py=725
            if i>=12:
                pix=x+s*d*[10,13,19,21][i-12];py=[953,978,995,1002][i-12]
            data=art(pix,py,(1-d)*r*2.2,h+80*s,x2=1529-pix+(1 if l else -1),y2=py,shade=-8 if i in (6,7) else 0)
            arr.append(m.pair(pt(xx,z,y),base,base,w,data,C))
        u=m.row(arr,(i+1)/16)
        m.join(prev,u);prev=u
# Common landmarks for the model and control skeleton
def shoulder(k):return pt(486,140.5741753) if k=='L' else pt(217,195.5742606)
def wrist(k):
    return pt(611,591) if k=='L' else pt(85,644)
def elbow(k):
    a=shoulder(k);w=wrist(k)
    return a+(w-a)*.499+np.array([sides[k]*.039,.009,.010])
def arms(m,R,k):
    s=sides[k];l=int(s>0);e=-1 if l else 0
    m.begin('sleeve'+k,725+149*l,6,65,271)
    prev=m.row([R[i][e] for i in (4,3,2,1)],0)
    # inside and outside contours, paint V and source edges
    L=[(213,267,203,146,267,214,146,203,59),(192,274,184,173,267,216,173,184,59),
      (181,274,164,196,262,211,199,166,51),(169,285,166,229,266,207,227,172,46),
      (157,311,142,249,286,207,250,148,55),(139,334,132,276,302,194,278,136,50),
      (132,365,152,303,318,184,298,141,53),(131,378,150,319,310,179,293,146,40),
      (127,417,139,364,338,159,321,144,34),(108,438,126,395,354,154,346,133,39),
      (100,478,118,435,376,151,366,119,38),(81,528,105,494,414,132,401,110,35),
      (72,573,95,543,429,127,418,106,29),(66,644,104,645,473,119,464,89,32)]
    B=[(497,246,501,76,236,468,80,498,58),(507,247,534,89,230,477,91,526,62),
       (513,248,524,154,228,476,151,518,57),(514,248,525,195,229,473,198,509,48),
       (510,265,530,230,240,470,223,520,47),(493,303,542,251,263,477,248,522,53),
       (489,331,547,269,287,484,263,529,55),(502,356,548,302,307,500,282,533,49),
       (514,362,541,310,304,505,290,526,37),(526,407,558,357,332,514,320,531,32),
       (533,428,575,380,351,517,338,540,41),(552,472,588,431,390,533,372,552,36),
       (571,519,605,487,412,543,399,559,31),(592,591,630,591,475,556,471,582,30)]
    # spatial coords for the low shoulder are recorded as innerH, outerH, outerX
    for i,t in enumerate(B if l else L):
        if l:ix,ih,ox,oh,sy,px,ey,qx,D=t
        else:
            ix,ih,ox,oh,sy,px,ey,qx,D=t
            # radii follow the foreshortening of the two raised elbows
            ix,ih,ox,oh=[(224,271,210,154),(206,282,184,174),(191,292,163,197),
              (183,306,166,234),(183,333,144,254),(176,359,128,283),(160,379,117,326),
              (156,385,119,345),(144,418,108,397),(145,451,98,425),(125,498,86,480),
              (113,547,77,531),(104,562,78,548),(104,644,66,644)][i]
        if l:
            ix,ih,ox,oh=[(466,252,491,85),(470,259,521,98),(472,267,529,144),
                (476,275,521,197),(479,285,532,216),(480,297,540,248),(480,318,550,270),
                (488,348,556,305),(501,357,545,323),(519,407,560,362),
                (526,426,572,382),(552,472,588,431),(571,519,605,487),(592,591,630,591)][i]
        if i==5: continue
        arr=[]
        for j in range(5):
            u=j/4;d=2*u-1
            x=ler(ix,ox,u);h=ler(ih,oh,u)
            if 4<=i<=7:h+=sin(j*2+i)*3
            if i<4:h-=6*(1-d*d)
            z=ler(sy,ey,u)
            f=D*(1-d*d)**.53
            if i<=3:w=blend('shoulder'+k,'arm'+k,[.16,.36,.68,.90][i]+u*u*[.14,.12,.06,.025][i])
            elif i<12:w=blend('arm'+k,'fore'+k,ramp((h-(325 if l else 373))/100))
            else:w=blend('fore'+k,'hand'+k,0 if i==12 else .38)
            data=art(ler(px,qx,u),z,(1-d)*D,h+140*l,shade=-8 if i in (3,7) else 0)
            if i>=12:
                data[7]=u;data[8]=float(i==13)
            seam=(-20+7*cos(i)) if j==4 and i<7 else (-10 if j==4 and i<12 else 0)
            arr.append(m.pair(pt(x,h,7*sin(pi*i/13)+seam),f,f,w,data,abs(d)==1))
        v=[.08,.151,.222,.286,.35,.418,.48,.53,.61,.685,.765,.84,.885,1][i]
        uv=m.row(arr,v)
        m.join(prev,uv);prev=uv
    return arr
def build():
    m=Skin()
    T=trunk(m);crown(m,T[0].copy())
    for k in sides:
        legs(m,T[-1],k);H=arms(m,T,k)
        if 'hands' in globals():hands(m,H,k)
    return m
# Palm and finger rays. +x goes towards the small finger, +h to the tips.
# The five channels are separated in the painting even where the webs meet.
digits=[
 [(-83,148,53,139,554),(-104,185,45,146,577),(-132,240,39,159,605),(-158,282,44,172,626),(-182,313,39,180,638)],
 [(-53,218,57,107,587),(-51,268,39,111,613),(-69,322,43,117,646),(-86,382,33,131,683),(-102,439,41,142,711)],
 [(-3,232,54,82,592),(0,286,40,82,620),(6,339,43,82,657),(0,411,34,91,702),(-7,477,42,96,737)],
 [(46,229,48,62,589),(54,275,34,62,615),(69,326,39,57,649),(77,391,32,57,689),(80,444,38,59,721)],
 [(91,207,43,52,581),(102,254,31,51,606),(118,304,33,43,632),(131,342,28,40,657),(138,393,32,40,687)]]
def hands(m,H,k):
    s=sides[k];W=wrist(k)
    H=[(a,b,art(119-30*j/4,473-9*j/4,c[4],c[5])) for j,(a,b,c) in enumerate(H)]
    m.begin('hand'+k,6+379*int(s>0),289,179,218)
    def add(u,v,d,cx,cy,wt,closed,dy=0,paint=None):
        a=art(cx,cy,85,3*u+v,shade=0) if paint is None else paint
        return m.pair(W+np.array([s*u,dy,-v])*.001,d,d*.84,wt,a,closed)
    def palm(t):return blend('fore'+k,'hand'+k,1-t)
    prev=m.row(H,0,np.linspace(.28,.82,len(H)))
    for i,(h,l,r,dep,cy,cx,qx) in enumerate([(47,-48,52,36,495,118,81),(98,-72,70,39,525,129,73),(153,-105,91,35,556,149,62)]):
        n=[4,5,7][i];arr=[]
        for j in range(n+1):
            d=j/n;z=h+10*sin(pi*d)
            if i==2:z+=5*(1-d)
            D=(1-(2*d-1)**2)**.53*dep
            arr.append(add(ler(l,r,d),z,D,ler(cx,qx,d),cy,palm(.08 if i==0 else 0),j in (0,n)))
        uv=m.row(arr,[.087,.175,.27][i],np.linspace([.23,.19,0][i],[.84,.89,.97][i],len(arr)))
        m.join(prev,uv);prev=uv
    base=[];uc=[0,.2,.41,.62,.82,1.]
    ws=[-110,-82,-28,23,70,111]
    for j in range(11):
        d=j//2
        if j%2:
            x,h,r,cx,cy=digits[d][0]
            if not d:h+=38;x-=10;cy+=11
            data=art(cx,cy,85,h);data[6]=5
            w=blend('hand'+k,('thumb' if d==0 else 'fingA' if d==1 else 'fingB')+k,.34)
            a=add(x,h,24 if d!=4 else 19,cx,cy,w,False,paint=data)
        else:
            h=[171,217,248,255,246,197][d]
            a=add(ws[d],h,0,[152,128,95,73,56,56][d],[560,583,612,613,602,574][d],palm(0),True)
        base.append(a)
    vv=[.31,.34,.40,.408,.46,.43,.473,.425,.452,.39,.36]
    uv=m.row(base,0,np.interp(np.arange(11),np.arange(0,11,2),uc),vv)
    m.join(prev,uv)
    for d,chain in enumerate(digits):
        prev=uv[2*d:2*d+3]
        for i in range(1,5):
            x,h,wd,cx,cy=chain[i]
            if d==0 and i==1:h+=28;x-=17;cy+=12
            dx=x-chain[max(i-1,0)][0];dh=h-chain[i-1][1]
            roll=-dx/dh*.83
            arr=[]
            stage=('thumb' if d==0 else 'fingA' if d==1 else 'fingB')
            if d==0:w=blend('hand'+k,'thumb'+k,.82 if i==1 else 1)
            else:w=blend(stage+k,stage+'2'+k,[0,0,.06,.15,1][i])
            n=[0,2,2,2,2][i]
            for j in range(n+1):
                a=j/n*2-1
                dep=(1-a*a)**.44*[0,14,17,12,0][i]
                if i==4: dep=8*(1-a*a)
                ph=h+roll*a*wd/2-(2*abs(a) if i==4 else 0)
                paint=art(cx-a*wd*.165,cy+a*wd*.16*roll,85,h)
                paint[7]=a;paint[8]=i+1
                move=[0,-2,0,4,8][i]
                if d==0:move=9*i
                arr.append(add(x+a*wd/2,ph,dep,cx,cy,w,abs(a)==1,move,paint))
            Y=[[.491,.65,.81,.966],[.54,.66,.81,.978]][int(d!=0)][i-1]
            A=uc[d]+.038;B=uc[d+1]-.038
            nxt=m.row(arr,Y,np.linspace(A,B,len(arr)))
            m.join(prev,nxt);prev=nxt
            if i==4:
                # Blunt chisel end, crossed along the centre ridge
                aa,bb,cc=arr
                for ii,z in enumerate([aa,cc]):
                    a0,b0,c0=z[0],bb[0],bb[1]
                    m.F.append([a0,b0,c0]);m.panel.append((m.name,0))
                    a1=prev[0 if ii==0 else 2][1]*m.tr+m.off
                    b1=prev[1][1]*m.tr+m.off
                    m.uv.append([a1,b1,b1+[0,4.6]])
                    m.st.append([[*z[2],0],[*bb[2],8],[*bb[2],8]])

def planks():
    m=Skin()
    for i,(x,width,length,top,n,tx0,tx1,tw) in enumerate([
        (-.405,.45,1.20,-.01,'left',3,478,225),
        (0,.34,1.30,.02,'board',493,768,183),
        (.405,.45,1.20,-.01,'right',784,1251,225)]):
        # Matching worn hollows in the right joint. The undamaged edges are 10 mm apart.
        # Each paired row goes across the grain.
        rows=[(-length/2,0),(length/2,0)] if i==0 else [(-length/2,0),(-.266,0),(-.182,.015),(.204,.015),(.268,0),(length/2,0)]
        # extra row points on the uncarved edge are unnecessary
        I=[];a=[0,362,660][i];bottom=a+tw+41
        for j,(y,cut) in enumerate(rows):
            if i==2 and cut:cut=.019
            pair=[]
            for sign in [-1,1]:
                if 0<j<len(rows)-1 and ((sign==-1)==(i==1)):continue
                p=np.array([x+sign*(width/2-cut),y,top]);v=y/length+.5
                ti=m.add(p,{n:1},n);bi=m.add(p-[0,0,.04],{n:1},n)
                u=(sign+1)/2;tx=ler(tx0,tx1,u);ty=2+1249*v
                t=np.array([a+19+u*tw-sign*cut*tw/width,537+462*v])
                b=np.array([bottom+u*[92,66,92][i]-sign*cut*180,526+482*v])
                outside=t+np.array([sign*13, -14 if v==0 else 14 if v==1 else 0])
                I.append(((ti,t,[tx,ty,1.]),(bi,b,[tx,ty,.48]),(bi,outside,[tx-13*sign,ty,.27]),sign,j))
        def tri(a,b,c):
            m.F.append([a[0],b[0],c[0]]);m.uv.append([a[1],b[1],c[1]]);m.st.append([a[2],b[2],c[2]]);m.panel.append((n,0))
        A=[p for p in I if p[3]<0];B=[p for p in I if p[3]>0]
        for side in (0,1):
            j=k=0
            while j<len(A)-1 or k<len(B)-1:
                if k==len(B)-1 or (j<len(A)-1 and A[j][4]+A[j+1][4]<=B[k][4]+B[k+1][4]):
                    tri(A[j][side],B[k][side],A[j+1][side]);j+=1
                else:tri(A[j][side],B[k][side],B[k+1][side]);k+=1
        boundary=A+B[::-1]
        for a,b in zip(boundary,boundary[1:]+boundary[:1]):
            tri(a[0],b[0],a[2]);tri(a[2],b[0],b[2])
    return m.finalize()
