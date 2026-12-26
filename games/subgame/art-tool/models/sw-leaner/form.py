"""Leaner's control cage. Construction axes: image right, depth, down. One grid interval is ~2 mm."""
import numpy as np
from math import sin,cos,pi
def sat(t):return max(0.,min(1.,t))
def sm(t):t=sat(t);return t*t*(3-2*t)
def lerp(a,b,u):return a+(b-a)*u
def interp(z,knots):
    x,*cols=np.array(knots).T
    return tuple(np.interp(z,x,c) for c in cols)
def wt(a,b,t):
    return {a:1-sat(t),b:sat(t)}
def key(a,b):return tuple(sorted((a,b)))
class Cage:
    def __init__(self):
        self.v=[];self.w=[];self.f=[];self.tex=[];self.seams=set();self.area=[];self.tag=[];self.part='body'
    def add(self,p,w,front,back,side,amount,fb,rim,head=0,shade=1):
        self.v.append(np.array(p,dtype=float))
        self.w.append({a:b for a,b in w.items() if b>1e-6})
        self.tex.append([*front,*back,*side,amount,fb,rim,head,shade])
        self.tag.append(self.part)
        return len(self.v)-1
    def face(self,*ids):
        self.f.append(ids)
        self.area.append(self.part)
    def seam(self,*ids):
        for a,b in zip(ids,ids[1:]):self.seams.add(key(a,b))
    def cut(self,loop):self.seam(*loop,loop[0])
    def band(self,a,b,seams=(),omit=()):
        assert len(a)==len(b)
        for j in range(len(a)):
            if j in seams:self.seam(a[j],b[j])
            if j in omit:continue
            t=(j+1)%len(a)
            self.face(a[j],b[j],b[t],a[t])
    def weights(self):
        neighbors=[set() for p in self.v]
        for face in self.f:
            for i,j in zip(face,face[1:]+face[:1]):
                neighbors[i].add(j);neighbors[j].add(i)
        for it in range(3):
            ww=[]
            for i,(x,y,h) in enumerate(self.v):
                amt=0.
                if 103<h<334 and self.tag[i] in ('body','sleeve'):amt=.39
                if 390<h<600 and self.tag[i] in ('body','pants'):amt=.35
                if self.tag[i]=='head' and h>118:amt=.11
                if 597<h<702:amt=.15
                mix={}
                for j,k in [(i,1-amt)]+[(j,amt/max(1,len(neighbors[i]))) for j in neighbors[i]]:
                    for n,w in self.w[j].items():mix[n]=mix.get(n,0)+k*w
                best=dict(sorted(mix.items(),key=lambda t:-t[1])[:4])
                ww.append({n:w/sum(best.values()) for n,w in best.items() if w>.00001})
            self.w=ww
def build():
    m=Cage()
    trunk=[]
    # hip to collar, transverse half breadth and ventral/dorsal contours
    rows=[(528,151,90,108),(485,153,100,110),(439,143,108,98),(416,122,115,88),
          (401,119,116,83),(376,115,120,84),(364,129,132,99),(337,130,121,107),
          (283,126,118,115),(222,133,107,125),(163,130,79,114),(134,83,62,83),(126,49,58,53)]
    for i,(h0,r,d,b) in enumerate(rows):
        row=[]
        for j in range(16):
            a=pi*j/8;u=sin(a);v=-cos(a);s=1 if j<8 else -1; k=j if s==1 else 16-j
            n='L' if s==1 else 'R'
            x=r*u; y=(d if v<0 else b)*v; h=h0; rise=0
            if i==9 and k in (3,4,5): row.append(None);continue
            if i==0:
                h+=28*abs(v)**7-8*u*u
                x*=1+.28*v**2
                y*=1-.18*abs(v)**8
            if i in (1,2):
                x*=1+.16*v*v
                y-=7*abs(v)**10
            if 3<=i<=7:
                x*=1+.08*v*v
                h+=(-5 if v>0 else -9)*u+(4 if v<0 else -4)*abs(v)
            if i==6:
                h+=[3,1,-4,3,0,-5,2,-1,1,3,-3,1,-2,6,-1,4][j]
                y+=4*sin(3*a)
            if i==7:
                y+=(4 if j%2 else -6)
            if 8<=i<=10:
                if 2<=k<=6:
                    g=4-abs(k-4)
                    xx,yy,h=[
                      {2:(111,75,263),3:(123,44,286),4:(125,0,296)},
                      {2:(111,91,208)},
                      {2:(96,76,157),3:(117,47,139),4:(129,0,133)}
                    ][i-8][g]
                    if v>0:yy*=1.16
                    if s==1:
                        h-=[0,11,37][i-8]*(1-.18*abs(k-4))
                        if i>=9:yy*=1.1
                    y=yy*(1 if v>0 else -1);x=xx*s
                    if i==10:rise=[.88,.98,.77][abs(k-4)]
                elif k<=1:
                    y-=6*k;h+=(14+4*v)*(i==10)
                else:
                    y+=4;h-=(10+12*u)*(i==10)
            if i in (11,12):
                if i==11:
                    h=132+max(-v,0)*18 - 27*max(u,0)**2-9*max(v,0)
                    y-=4;rise=.52*abs(u)
                else:
                    h=126+max(-v,0)*18-7*max(v,0);y-=10; x*=.884
            if i<=4:w=wt('hips','shirt',.08 if i==4 else 0)
            elif i<=7:w=wt('shirt','spine',[.15,.37,.78][i-5])
            elif i<=10:
                w=wt('spine','chest',sm((330-h)/78))
                if 2<=k<=6:
                    q=[.04,.22,.55][i-8]
                    w=wt('chest','shoulder'+n,q)
            else:w=wt('chest','neck',.16 if i==11 else .78)
            if i==0 or i==1:
                q=sm(abs(x)/103)*(.71 if i==0 else .29);w=wt('hips','leg'+n,q)
            fx=361+x*(.97 if i<3 else .99)
            bx=1328-x*.997
            # wrap behind the armhole edges, stay within fabric
            if 7<=i<=10 and k in (2,3,4,5,6):
                fx=361+s*min(abs(x),[119,117,111,126][i-7])
            fy=h;by=h
            if 3<=i<=5:
                fy=[416+11*max(0,-v)-6*u,403+4*max(0,-v)-4*u,371-6*u+4*abs(v)][i-3]
                by=[412,395,365][i-3]
            if i>=10:
                fy=max(fy,115 if s==1 else 141 if abs(x)>50 else 131)
                by=max(by,116 if s==1 else 144 if abs(x)>50 else 120)
            if i>=11 and abs(x)<52:fy=max(137,fy)
            sidemix=sm((abs(u)-.69)/.33)*(.9 if i<8 else .06)
            if 3<=i<=5:sidemix*=.26
            side=(832+y*.91,h)
            rim=max(rise,abs(u)**4*(1 if i<8 else .24))
            row.append(m.add((x,y,h),w,(fx,fy),(bx,by),side,sidemix,v,rim))
        if i:m.band(trunk[-1],row,(4,12) if i<=8 or i>=11 else (2,6,10,14),[2,3,4,5,10,11,12,13] if i in (9,10) else ())
        trunk.append(row)
    for s in (-1,1):
        m.seam(trunk[8][2*s],trunk[8][3*s],trunk[8][4*s],trunk[8][5*s],trunk[8][6*s])
        m.seam(*(trunk[10][s*k] for k in range(2,7)))
    m.cut(trunk[-1]);m.cut(trunk[0])
    head(m,trunk[-1])
    m.part="body"
    cr=[trunk[0][0]]
    for j in range(1,4):
        y=(j-2)*36;h=574-7*abs(j-2)
        cr.append(m.add((0,y,h),{'hips':1},(360,556),(1327,555),(837+y,h),0,y/38,0,shade=.42))
    cr.append(trunk[0][8]);m.seam(*cr)
    for s,k in [(1,'L'),(-1,'R')]:
        # ring origins at outboard extremity. Index three is front.
        hip=[trunk[0][(4-j)*s] for j in range(5)]+cr[1:4]+[trunk[0][j*s] for j in (8,7,6,5)]
        leg(m,s,k,hip)
        shoulder=[trunk[10][s*j] for j in [4,3,2]]+[trunk[9][s*2]]+[trunk[8][s*j] for j in range(2,7)]+[trunk[9][s*6]]+[trunk[10][s*j] for j in (6,5)]
        arm(m,s,k,shoulder)
    # mass rising behind his left ear
    for i,p in enumerate(m.v):
        x,y,h=p
        if m.tag[i] in ('body','sleeve'):
            dome=sm((x-38)/52)*sm((200-x)/59)*sm((202-h)/82)
            p[2]-=19*dome
            p[1]+=14*dome*sm((y+51)/80)
    m.weights()
    # Flexion behind the knee is distributed through the bag of cloth
    for idx,(x,y,h) in enumerate(m.v):
        side='L' if x>0 else 'R'
        if m.tag[idx] in ('pants','shin') and h<=748:
            influence=sm((y+37)/72)
            alpha=lerp(sm((h-558)/139),sat((h-502)/258),influence)
            hip=m.w[idx].get('hips',0)
            if h<600 and abs(x)<50:
                hip+=.26*sm((50-abs(x))/39)*sm((605-h)/20)
            m.w[idx]={'hips':hip,'leg'+side:(1-hip)*(1-alpha),'shin'+side:(1-hip)*alpha}
    return m
def head(m,neck):
    m.part='head'
    # jaw line up to hair crest. The nose has its own bridge, wings, septum and tip.
    R=[
    (135, 50,[-88,-86,-80,-68,-55,-38,-17,3,19,28,31]),
    (127, 50,[-94,-91,-84,-73,-59,-41,-18,5,21,32,36]),
    (117, 48,[-89,-87,-84,-77,-61,-43,-16,9,23,34,39]),
    (107, 47,[-92,-90,-85,-77,-62,-42,-18,9,27,36,40]),
    (100, 47,[-91,-89,-86,-77,-65,-44,-18,9,28,37,41]),
    (95, 48,[-100,-93,-86,-79,-69,-48,-18,10,29,39,42]),
    (90, 49,[-104,-97,-86,-82,-74,-52,-19,10,30,41,44]),
    (82, 49,[-100,-93,-86,-83,-75,-51,-19,10,31,42,45]),
    (74, 48,[-89,-85,-80,-78,-72,-50,-19,10,32,43,46]),
    (66, 48,[-92,-91,-89,-85,-73,-50,-20,10,32,42,46]),
    (59, 49,[-92,-91,-89,-87,-76,-51,-20,10,31,41,45]),
    (48, 51,[-85,-85,-83,-80,-73,-53,-20,10,30,38,42]),
    (37, 52,[-80,-80,-79,-76,-68,-50,-21,7,23,29,33]),
    (25, 44,[-72,-72,-70,-67,-58,-45,-22,-3,11,15,21]),
    (18, 30,[-57,-58,-57,-54,-49,-40,-26,-13,-6,0,2])]
    prev=None
    for i,(h0,r,ds) in enumerate(R):
        row=[]
        for j in range(20):
            s=1 if j<=10 else -1;k=j if j<=10 else 20-j
            x=[0,.18,.40,.66,.86,.98,.998,.96,.75,.42,0][k]*r
            if k==1 and i in (5,6,7,8):x=[6,8,6,6][i-5]
            if i<3 and k in (1,2,3,4):x*=1.05
            d=ds[k];h=h0
            if i<4 and k in (3,4,5):x-=1.6
            if i<4:
                h-=sm(k/5)*[14,11,7,4][i]
                h-=sm((k-5)/5)*[9,8,6,5][i]
                if i==3 and k in (2,3):h+=4
            if i==1 and k==6:x-=1.2
            if k>=5 and i<=7:
                h=lerp(h,[111,106,101,96,91,86,81,76][i],sm((k-5)/4))
            if i in (5,6): h-=min(k,1)*[2,1][i-5]
            if i==8 and k==3:h-=1
            if i==9 and k in (2,3):h-=2
            if i>=11:
                h+=4.1*sin(j*2.84+i*.72)+(.65*max(0,k-4) if i!=14 else 0)
                if i==12 and j in [5,8,14,16,18]:x+=3;d-=6;h+=5
                if i==13 and j in [2,9,13,17]:x+=6;h-=4
                if i==14 and j in [0,5,11,16]:h-=8;d-=6
            # back of head rising out of the trapezius
            if k>=5 and i<3:h-=2
            if i>11:
                h-=2.2*(i-11); x*=1-.082*(i-12)
                if i==14:d=-28+(d+28)*.8
            fw=450+s*x*5.22-.11*(90-h)
            fh=np.interp(h,[12,37,59,66,74,90,96,107,117,127,135],[23,121,256,308,355,436,476,527,593,643,689])-s*x*.27
            if k>=6:fw=450+s*243
            if k==1 and i in (5,6):fw+=s*11
            sh=np.interp(h,[12,37,59,66,74,90,96,107,117,127,135],[23,148,279,324,376,478,525,571,631,696,740])
            sw=1391+5.87*(d+24)
            if k<3 and i in [5,6,7]:sw=max(940,sw)
            sd=sm((k-2)/3)
            if k>6:sd=1-sm((k-6)/3)
            if k>=7 and i>10:sd*=.45
            bw=1352-s*x*.85
            bh=np.clip(h*.92+6,29,127)
            if i>11:fw=np.clip(fw,245,628);fh=max(74,fh)
            if i>=13:sw=np.clip(sw,1220,1565);sh=max(82,sh)
            if i>=12:bh=max(bh,36)
            fb=(k-6)*.43
            rm=(.88*sm((k-3.8)/1.8)*(1-sm((k-6)/1.7)))
            if i>=11:rm=max(rm,sm((i-11)/2.6))
            w=wt('neck','head',1-(.32 if i==0 else .13 if i==1 else 0)*sm(k/6))
            row.append(m.add((s*x,d,h),w,(fw,fh),(bw,bh),(sw,sh),sd,fb,rm,1))
        if not i:
            # redirect four loops towards the mouth
            for s in (1,-1):
                jj=[0,1,1,2,3,4,5,5,6,7,8]
                for k in range(10):
                    a,b=jj[k:k+2]
                    f=[neck[a*s],row[k*s],row[(k+1)*s]]
                    if a!=b:f.append(neck[b*s])
                    m.face(*f)
                m.seam(neck[5*s],row[6*s])
        else:
            m.band(prev,row,(6,14),[5,6,13,14] if 4<=i<=8 else ())
        if i==3:lower=row
        if i==8:upper=row
        if 3<=i<=8:
            if i==3:ears={s:[] for s in (-1,1)}
            for s in (-1,1):ears[s].append((row[5*s],row[7*s]))
        prev=row
    m.cut(row)
    crown=m.add((0,-26,5),{'head':1},(402,77),(1356,42),(1425,90),.7,0,.91,1)
    for j in range(20):m.face(row[j-1],row[j],crown)
    # fan the concha out of the side of the jaw
    for s in (-1,1):
        rim=[lower[6*s]]+[a[0] for a in ears[s]]+[upper[6*s]]+[a[1] for a in ears[s][::-1]]
        m.cut(rim);inner=[]
        for x,d,h in [(52,-16,111),(53,-23,107),(52,-28,101),(51,-29,96),(52,-28,90),(54,-27,83),(56,-25,78),(59,-18,75),(60,-12,77),(60,-9,83),(59,-8,89),(58,-8,94),(57,-9,99),(55,-11,106)]:
            inner.append(m.add((x*s,d,h),{'head':1},(446+s*(255+6*(x-51)),h*5.4-8),(1350-48*s,85),(1362+(d+28)*5,348+(h-75)*5.3),.85,-.5,.89,1))
        m.band(rim,inner,(0,7));m.seam(*inner[:8])
        cen=m.add((54*s,-18,92),{'head':1},(450+s*282,468),(1350-46*s,85),(1417,443),1,-.6,0,1)
        for j in range(14):m.face(inner[j-1],inner[j],cen)
def leg(m,s,k,prev):
    m.part='pants';leg='leg'+k;shin='shin'+k;foot='foot'+k
    # cloth bellows, binding, turnback, asymmetric gastrocnemius, achilles
    R=[(557,84,-4,79,88,93),(591,91,-10,83,89,82),(630,96,-14,81,80,77),
       (655,97,-14,73,72,67),(675,97,-11,57,61,57),(684,97,-9,47,55,51),
       (700,98,-7,47,55,52),(723,98,-5,46,51,55),(735,98,-4,47,54,56),
       (741,98,-2,42,46,54),(769,100,1,42,40,58),(802,102,4,33,34,44),
       (834,104,3,25,29,35),(859,105,2,28,34,32),(874,105,0,32,47,38)]
    for i,(h0,c,d,w,f,b) in enumerate(R):
        row=[]
        if i==9:m.part='shin'
        for j in range(12):
            a=j*pi/6; u=cos(a);v=-sin(a)
            x=c+w*u; y=d+(f if v<0 else b)*v; h=h0
            if i<5:
                h+=[35,17,0,-3,-2][i]*max(0,-u)**2
                x+=u*(4*sin(3*a+i*.6+s))*(i!=0)
                if i in [0,1]:x=max(x,7)
                if i in [2,3,4]:h+=7*sin(2*a+.9*i+s)
                y+=5*cos(5*a+1.1*i+s)
            if 4<=i<=9:h-=4*u;h+=2*v
            if 9<=i<13:
                x-=(.8+3*max(v,0))*max(-u,0)
                h+=7*u; y-=5*max(-v,0)**7
            if i==13:h-=3*u
            if i==14:h-=11*max(-v,0)
            if i<2:weights=wt('hips',leg,.91 if not i else 1.)
            elif i<10:weights=wt(leg,shin,sm((h-564)/121))
            else:weights=wt(shin,foot,sm((h-812)/67))
            # drawings of legs have subtly different placement in front and back
            cx,ww,cb,bw,ss,sw=interp(h,[(530,78,74,85,80,840,93),(585,88,79,93,80,841,91),(623,94,79,95,77,838,81),(655,92,68,94,70,838,67),(680,95,47,99,49,841,53),(705,95,40,102,42,841,51),(731,96,41,104,44,842,50),(743,96,39,104,40,842,46),(770,97,36,107,39,843,45),(807,101,26,109,29,838,35),(838,105,21,111,23,837,29),(859,105,24,111,26,836,33),(883,107,27,113,27,833,39)])
            fx=358+s*(cx+ww*u*.968)
            bx=1331-s*(cb+bw*u*.95)
            sy=h
            if i==8:sy=733
            if i==9:sy=742
            if 4<i<=7:sy=h0
            amt=sm((abs(u)-.50)/.47)*(.92 if u>0 else .26)
            if h<675:amt*=.36
            if h>=830:amt*=.65
            shade=1-.34*sm((-u-.2)/.8)*sm((820-h)/161)
            rim=sm((u-.49)/.5)
            row.append(m.add((s*x,y,h),weights,(fx,sy),(bx,sy),(ss+v*sw*.9,sy),amt,v,rim,shade=shade))
        m.band(prev,row,(0,6))
        prev=row
    m.part='foot';m.cut(prev)
    # wrap heel down and take a series of sections across the instep
    for i in range(3):
        row=[]
        for j in range(12):
            u=cos(pi*j/6);v=-sin(pi*j/6)
            if i==0:
                x=106+u*33; y=-17+v*59; h=894+v*17
                if v>.42:h+=5
            elif i==1:
                x=111+u*38; y=-50+v*29; h=902+v*20
                if v>.49:h=922
            else:
                u=[1,1,.7,.36,-.03,-.48,-1,-1,-.48,-.03,.36,.7][j]
                v=[1,-1,-1,-1,-1,-1,-1,1,1,1,1,1][j]
                x=115+u*41; y=-89+6*u;h=922 if v>0 else 890+u*4+4*u*u
            fx=358+s*(106-15*(s==1)+(x-105)*.78)
            fh=min(915,max(865,h+(max(0,-y)-10)*.065))
            bx=1331-s*(113+(x-106)*.66)
            sw=min(875,839+y*1.04)
            sideamt=sm((abs(u)-.18)/.84) if i==0 else .78
            row.append(m.add((s*x,y,h),wt(foot,'toe'+k,sm((-y-69)/37)),(fx,fh),(bx,fh),(sw,min(h,914)),sideamt,1 if i==0 and v>0 else -.7,.85*sm((u-.4)/.6),shade=.56 if h>916 else .95))
        m.band(prev,row,(0,6) if i<2 else (0,6))
        prev=row
    # five toes branch from the metatarsal fan
    for j in range(5):
        a=[1+j,2+j,11-j,0 if j==0 else 12-j]
        a=[row[r] for r in a]
        m.cut(a)
        mid=np.mean([m.v[r][0] for r in a])*s
        half=abs(m.v[a[1]][0]-m.v[a[0]][0])/2
        for i in (0,1):
            end=[]
            for q in range(4):
                u=1 if q in (0,3) else -1;v=1 if q>=2 else -1
                x=mid+(2-j)*[1.33,2.35][i]+u*half*[.84,.71][i]
                y=-[99,103,106,109,110][j] if i==0 else -[109,113,119,124,127][j]
                h=921-i*3 if v>0 else 894+6*i+1.6*(4-j)
                fx=[[192,201,213,229,256],[523,513,498,482,462]][s==1][j]+s*u*half*.68
                sy=913+v*4 if i else 904+v*6
                end.append(m.add((s*x,y,h),{'toe'+k:1},(fx,sy),(fx,sy),(736+3*j,min(sy,916)),.06,-1,0,shade=.63 if v>0 else 1))
            m.band(a,end,(2,));a=end
        m.face(*a);m.seam(a[1],a[2],a[3],a[0])
def arm(m,s,k,prev):
    m.part='sleeve';upper='arm'+k;fore='fore'+k;hand='hand'+k;dig='fingers'+k
    # Follow the axillary fold under the pectoral into the biceps.
    rows=[(157,143,307,53,0,85),(174,174,310,52,2,80),(187,222,313,49,3,66),
        (199,259,323,48,6,58),(212,296,337,45,10,49),(218,320,351,41,13,44),
        (224,341,364,39,9,44),(235,363,387,42,6,48),(246,390,410,40,-1,46),
        (255,419,438,33,-9,38),(262,450,462,27,-17,31),(264,474,479,26,-24,28)]
    for i,(c,hi,lo,r,d,w) in enumerate(rows):
        row=[]
        if i==5:m.part='fore'
        for j in range(12):
            u=cos(j*pi/6);v=-sin(j*pi/6)
            x=c+r*u;y=d+v*w;h=(hi+lo)*.5+(hi-lo)*u*.5
            if i<5:
                # high point and anterior plane of the polish, opposite shoulder vaulted
                if i<=2:
                    x-=max(0,u)**2*[32,22,4][i]
                    h-=max(0,u)**1.2*([32,24,11] if s>0 else [1,4,3])[i]
                    x+=max(0,-u)**2*[27,17,7][i]
                    h-=abs(v)**3*[35,25,16][i]
                if s<0:
                    if j in [1,2,3,4] and i<=3:
                        y=-82+.18*(h-188)-.06*(x-167)+[23,3,0,4][i]*(1 if j==1 else .4)
                        if j==4:y+=17
                    if j==0:y-=21
                    if j<=2:x=min(x,[176,188,199,214,233][i])
                else:
                    if i<3:y*=1.10
                    h-=10*max(0,-v)
            if i in [4,5,6]:y+=max(v,0)**3*6
            if i>=6:
                h+=u*2
                x+=v*3
                y+=u*3
            if i<4:weights=wt('shoulder'+k,upper,[.27,.54,.81,.96][i])
            elif i<=8:weights=wt(upper,fore,[.036,.225,.545,.845,1][i-4])
            else:weights=wt(fore,hand,[0,.1,.46][i-9])
            cf,rf,cb,rb,cy,ry=interp(h,[(115,110,24,87,31,865,25),(148,127,27,102,49,867,46),
                 (168,130,40,123,56,856,47),(201,141,42,136,51,851,51),(236,145,42,143,48,851,51),
                 (263,159,43,150,48,857,46),(300,178,46,165,46,861,37),(329,191,36,183,38,861,34),
                 (350,203,37,198,39,858,35),(382,211,41,207,42,851,38),(411,222,33,218,33,843,33),
                 (444,231,27,231,24,835,29),(477,237,24,241,22,822,25)])
            fu=.84*u+.12 if i<4 else .934*u
            fx=358+s*(cf+fu*rf)
            bx=1329-s*(cb+fu*rb)
            if i<3:
                fx=lerp(fx,361+s*min(x*.96,cf+rf*.95),[.92,.67,.16][i])
                bx=lerp(bx,1330-s*min(x*.96,cb+rb*.92),[.94,.74,.36][i])
            fy=h
            if s<0:fy=max(fy,156+max(0,x-128)*.43 if i==0 else 163)
            if s>0:fy=max(115,fy)
            shade=1-.33*sm((-u-.01)/.88)
            sd=sm((u-.15)/.76)*.95 if s<0 else .07
            if i==0:sd*=.54
            side=(cy+v*ry*.76,max(141,h))
            rim=sm((u-.44)/.56)
            row.append(m.add((x*s,y,h),weights,(fx,fy),(bx,fy),side,sd,v,rim,shade=shade))
        m.band(prev,row,(0,6))
        prev=row
    m.cut(prev);m.part='hand'
    # fist held slack. From little finger round the knuckles to the thumb.
    for i in range(2):
        row=[]
        for j in range(12):
            u=cos(j*pi/6);v=-sin(j*pi/6)
            if i==0:
                x=265+25*u; y=-28+v*39; h=501+v*7
            else:
                # twelve vertices around a row of four knuckles
                # two extra supports at the leading and trailing edges
                u=[1,1,1,-.06,-1,-1,-1,-1,-1,0,1,1][j]
                v=[0,-.50,-1,-1,-1,-.50,0,.5,1,1,1,.5][j]
                x=266+19*u-6*v*v;y=-31+47*v;h=534+3*v-5*v*v
                if j in (3,9):y+=6*v
            fx=358+s*(237+u*19+min(v,0)*9)
            bx=1329-s*(243+u*19-max(v,0)*6)
            sw=808+v*(29 if i==0 else 34)
            row.append(m.add((s*x,y,h),wt(hand,dig,.017 if not i else .28),(fx,h),(bx,h),(sw,h),.88 if s<0 and u>.2 else .08,v,.57*max(u,0),shade=.84+u*.15))
        if not i:base=row
        m.band(prev,row,(2,8),[3,4] if i==1 else ())
        prev=row
    # thumb branches from the thenar eminence
    a=[base[3],base[4],base[5],row[5],row[4],row[3]]
    m.cut(a)
    for i in range(2):
        loop=[]
        for j in range(6):
            q=pi*(j+1)/3;u=cos(q);v=-sin(q)
            x=[220,218][i]+u*[13,8][i];y=[-84,-95][i]+v*[14,9][i]
            h=[529,556][i]+(u+v)*[7,3][i]
            fx=358+s*([203,202][i]+u*7)
            loop.append(m.add((s*x,y,h),{hand:1},(fx,[534,552][i]+v*5),(fx,[534,552][i]+v*5),(780,546),0,-1,.13))
        m.band(a,loop,(0,3));a=loop
    m.face(*a);m.seam(*a[:4])
    for j in range(4):
        a=[row[q] for q in [[2,4,5,1],[1,5,6,0],[0,6,7,11],[11,7,8,10]][j]]
        if j==0:
            m.face(row[2],row[3],row[4])
        if j==3:m.face(row[8],row[9],row[10])
        m.cut(a)
        for i in range(3):
            loop=[]
            for b in range(4):
                u=1 if b in [0,3] else -1;v=1 if b>=2 else -1
                curl=1 if s>0 else 1.17
                x=264-[1,9,25][i]*curl+u*[13,10,3][i]-1.5*(j-1)**2
                y=-31+(j-1.5)*[24,23,22][i]+v*[10.6,9.5,7.6][i]
                h=[559,577,589][i]-[3,0,5,10][j]*(.5 if not i else 1)+u*[4,8,7][i]-(s<0)*i*3
                fx=358+s*([245,237,222][i]+u*[6,5,3][i])
                bx=1329-s*([245,237,224][i]+u*[6,5,2][i])
                sw=[781,799,818,834][j]+v*6
                sh=min(600,h+7)
                loop.append(m.add((s*x,y,h),{dig:1},(fx,min(h,594)),(bx,min(h,591)),(sw,sh),.86 if s<0 else 0,(j-1.5)*.5,.26*max(u,0),shade=.81+.19*u))
            m.band(a,loop,(2,));a=loop
        m.face(*a);m.seam(a[1],a[2],a[3],a[0])
