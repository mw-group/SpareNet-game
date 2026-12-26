"""Measured lofts in mm. X across the painting, D towards the viewer, H up."""
import numpy as np
from math import pi, sin,cos,radians,sqrt
def V(*a):return np.array(a,float)
O=V(0,0,0);X,D,Z=np.eye(3);I=np.eye(3)
def norm(a):return np.linalg.norm(a)
def unit(a):return a/max(1e-9,norm(a))
def mix(a,b,t):return (1-t)*a+t*b
def pitch(a):
    c,s=cos(radians(a)),sin(radians(a))
    return np.array([[1,0,0],[0,c,s],[0,-s,c]])
def tilt(a):
    c,s=cos(radians(a)),sin(radians(a))
    return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def yaw(a):return pitch(a)[[1,2,0]][:,[1,2,0]]
def W(a,b,t):return {a:1-t,b:t}
sides={'L':1,'R':-1}
slabC=V(-6,54,1807)
slabR=yaw(-3)@pitch(-2)@tilt(1.1)
def block(x,d,z):return slabC+slabR@V(x,d,z)
def grip(s):return 408+22*s
def wrist(s):return block(591*s,grip(s),-170)
def shoulder(s):return V(389*s,34+9*s,1478-12*s)
def elbow(s):return V((663+12*s)*s,151+27*s,1170-24*s)
def hip(s):return V(215*s,-118,902)
def knee(s):return V(397*s,136+19*s,507)
def ankle(s):return V(333*s,-32+34*s,124)
charts={'rock':(6,6,400,400),'edge':(416,6,602,42),'sole':(416,58,156,156),'hair':(416,224,156,182),'face':(582,58,222,222),'torso':(6,416,484,286)}
for k,i in zip(sides,range(2)):
    charts['hand'+k]=(814,58+i*116,204,106)
    charts['foot'+k]=(582+223*i,290,213,116)
    charts['arm'+k]=(500+264*i,416,254,286)
    charts['leg'+k]=(6+511*i,712,501,306)

class Mesh:
    def __init__(self):
        self.v=[];self.w=[];self.f=[];self.uv=[];self.zone=[]
    def pt(self,p,w):
        self.v.append(p);self.w.append({n:q for n,q in w.items() if q>1e-7})
        return len(self.v)-1
    def face(self,name,idx,uv):
        a,b,w,h=charts[name]
        if len(idx)==4:
            x,y,z,t=[self.v[i] for i in idx]
            if norm(t-y)<norm(z-x):
                idx=idx[1:]+idx[:1];uv=uv[1:]+uv[:1]
        for j in range(1,len(idx)-1):
            tri=[0,j,j+1]
            self.f.append([idx[i] for i in tri])
            self.zone.append(name)
            self.uv.append([V(a,b)+V(w,h)*uv[i] for i in tri])
    def band(self,name,ring,other,lo,hi,skip=(),seam=0):
        N=len(ring)
        for j in range(N):
            l=(j+1)%N
            if j in skip:continue
            u=(j-seam)%N/N;v=u+1/N
            self.face(name,[ring[j],ring[l],other[l],other[j]],[(u,lo),(v,lo),(v,hi),(u,hi)])
    def finish(self):
        # radial half-edge traversal, orient in reflected Blender frame
        from collections import defaultdict
        inc=defaultdict(list)
        for j,f in enumerate(self.f):
            for a,b in zip(f,f[1:]+f[:1]):inc[tuple(sorted([a,b]))].append((j,a<b))
        bad=[(e,ns) for e,ns in inc.items() if len(ns)!=2]
        assert not bad,bad[:10]
        visit=[0];rev={0:False}
        for j in visit:
            f=self.f[j]
            for a,b in zip(f,f[1:]+f[:1]):
                for n,d in inc[tuple(sorted([a,b]))]:
                    if n!=j:
                        q=rev[j]^(d==(a<b))
                        if n in rev:assert q==rev[n]
                        else:rev[n]=q;visit.append(n)
        assert len(visit)==len(self.f)
        ids,refs=np.unique(self.f,return_inverse=True)
        self.v=np.asarray(self.v)[ids]
        self.w=[self.w[i] for i in ids]
        self.f=refs.reshape(-1,3);self.uv=np.array(self.uv)
        s=np.array([rev[i] for i in range(len(rev))])
        if np.linalg.det(self.v[self.f]).dot(np.where(s,-1,1))>0:s=~s
        self.f[s]=self.f[s,::-1];self.uv[s]=self.uv[s,::-1]
        self.zone=np.array(self.zone)
        return self

def stone():
    m=Mesh()
    rim=[(-620,515),(-588,587),(-502,620),(-275,620),(-236,594),(-144,620),(328,620),(562,613),(620,548),(620,-332),(603,-368),(620,-431),(616,-563),(533,-620),(90,-616),(-444,-620),(-538,-578),(-620,-471),(-620,-78),(-608,-34)]
    prev=None
    for h,(size,ht) in enumerate([(.948,-75),(1,-50),(1,39),(.954,75)]):
        r=[]
        for j,(a,b) in enumerate(rim):
            t=sin(21*j+4*h)
            x,y=a*size,b*size
            if h in (0,3):
                x+=t*10;y+=cos(8*j)*11
                if j in (2,7,13,16):y-=np.sign(y)*(19 if h==0 else 54)
            z=ht if h in (0,3) else ht+t*13
            if h==2 and j in (1,4,10,16):z-=36
            r.append(m.pt(block(x,y,z),{'slab':1}))
        if prev:
            # wrap by perimeter
            lens=np.r_[0,np.cumsum(np.linalg.norm(np.diff(np.array(rim+[rim[0]]),axis=0),axis=1))]
            for j in range(20):
                l=(j+1)%20;u,v=lens[j:j+2]/lens[-1];lo,hi=[1,.8,.28,0][h-1:h+1]
                m.face('edge',[prev[j],prev[l],r[l],r[j]],[(u,lo),(v,lo),(v,hi),(u,hi)])
        if h in (0,3):
            a=m.pt(block(0,0,ht),{'slab':1})
            coords=(np.array([m.v[j]-slabC for j in r])@slabR)[:,:2]
            uv=(coords-coords.min(0))/np.ptp(coords,axis=0)
            for j in range(20):m.face('rock' if h else 'sole',[a,r[j-1],r[j]],[(.5,.5),uv[j-1],uv[j]])
        prev=r
    return m.finish()

def trunk(m):
    rings=[]
    # height at flank, width, depth centre, forward & rear reach, fore and aft pitch
    specs=[(763,452,-83,384,393,-112,18),(861,475,-70,445,420,-147,56),
    (927,481,-45,484,433,-140,88),(998,467,-19,496,430,-113,103),
    (1092,451,1,478,419,-68,124),(1194,459,25,412,411,-44,121),
    (1395,467,46,342,396,-181,95),(1584,436,77,284,392,-310,44),
    (1662,369,151,213,397,-366,42),(1620,278,249,148,319,-307,95),
    (1490,183,356,61,128,-175,208)]
    for i,(h,w,d,p,b,fh,bh) in enumerate(specs):
        r=[]
        for j in range(20):
            u=j*pi/10;a=sin(u);q=cos(u);s=1 if a>=0 else -1
            x=w*a;y=d+q*(p if q>0 else b);z=h+abs(q)*(fh if q>0 else bh)
            if i<=2:
                z+=s*(13*a*a-16*q)+17*sin(u*3+.6)
                if q<0:y+=28*abs(q)**10
            if i in (7,8,9) and q>0:
                z+=max(0,1-q)*(-28 if i==7 else -6)
            if i==4:x*=1-.115*abs(a)**3
            if i in (5,6,7):
                x*=1-[.23,.16,.055][i-5]*abs(a)**3
                if q>0:y-=abs(a)**3*[95,125,90][i-5]
            if i==10:z-=12*abs(a)
            if i>=6:z-=6*s*abs(a)
            if i==8:
                x*=1-.078*abs(a)**3
                z+=min(32,max(0,abs(a)-.54)*83)
            if i==7:
                if j in (3,4,5,6,7,13,14,15,16,17):
                    z+={3:57,4:131,5:123,6:94,7:50}[min(j,20-j)]
                    y+={3:0,4:59,5:-28,6:-17,7:-16}[min(j,20-j)]
            if i==9 and q<0:z=min(z+9,1710)
            if i==10 and q<0:z+=12
            if i==0:wt={'hips':1}
            if i==0 and .12<abs(a) and q>0:
                wt=W('hips','leg'+('L' if s>0 else 'R'),.225*abs(a)**.45)
            elif i==0:wt={'hips':1}
            elif i<5:wt=W('hips','spine',[0,.09,.27,.52,.86][i])
            elif i<7:wt=W('spine','chest',.5 if i==5 else .98)
            else:wt=W('chest','neck',[.04,.13,.32,.78][i-7]*max(0,.45+.6*q))
            if i in (5,6,7,8,9) and abs(a)>.54:
                amt=[.07,.51,.28,.19,.08][i-5]*abs(a)**2
                wt={n:f*(1-amt) for n,f in wt.items()};wt['shoulder'+('L' if s>0 else 'R')]=amt
            r.append(m.pt(V(x,y,z),wt))
        rows=[1,.91,.84,.75,.64,.51,.36,.24,.15,.07,0]
        if i:m.band('torso',rings[-1],r,rows[i-1],rows[i],(3,4,5,6,13,14,15,16) if i in (6,7) else (),10)
        rings.append(r)
    return rings

def legs(m,T):
    mid=[m.pt(V(0,y,z),{'hips':1}) for y,z in [(-307,633),(-82,603),(133,606)]]
    for k,s in sides.items():
        leg,shin,foot=['%s%s'%(a,k) for a in ('leg','shin','foot')]
        r=[T[0][j*s] for j in range(11)]+mid
        # from seat and inner gusset down to cuff, malleoli, heel, instep and toes
        specs=[(670,284,-7,249,303,392),(608,324,42,242,297,352),
         (541,369,103,205,269,275),(492,396,126,194,245,222),
         (424,389,93,207,230,230),(361,379,54,180,185,207),(328,363,24,187,182,187),
         (283,354,9,176,155,181),(265,352,6,138,136,142),(195,341,-9,117,110,131),
         (157,331,-26,102,103,108),(121,333,-29,104,124,115),
         (84,333,24,122,237,196),(55,334,68,132,261,247),(18,332,67,137,264,248),(0,332,66,129,249,236)]
        times=[1,.89,.78,.67,.58,.46,.37,.29,.217,.183,.118,.05,0]
        for i,(h,x,y,rw,fr,ba) in enumerate(specs):
            prev=r;r=[]
            for j in range(14):
                a=(j-2.1)*pi/7;l=sin(a);q=cos(a)
                xx=x+rw*l;yy=y+q*(fr if q>0 else ba)+s*min(34,12+i*2.5)
                z=h
                if i<2:
                    xx-=min(0,l)*6
                    z+=min(0,l)*[99,68][i]+min(0,q)*5
                    z+=21*max(l,0)
                if 1<=i<=8:
                    z+=s*min(22,i*4)+[22,17,-8,-23,12,-4,-5,19][i-1]*l+10*cos(3*a+.3*i+s)
                    xx+=12*sin(3*a+i+s)
                    if i in (7,8):z+=12*sin(8*a+s)+8*l
                    if i==8:z=max(z,213)
                if i>=10:
                    # flare toes and rotate the bare foot out over its ball
                    t=max(0,q)
                    xx+=l*(12*t-27*max(-q,0))
                    if i>=12:
                        xx+=31*sin(a*2)*t
                        yy+=18*max(0,-l)*t
                        if i==12:z+=13-26*t+8*l*t
                        if i==13:z+=9-14*t
                    xx+=(yy+32-s*34)*(.45-.084*s)*min(1,(i-9)/3)
                # Distribute changes in flexion across the entire soft trouser mass.
                wa=[.62-.12*l,.38-.09*l,.22,.12,.05,0,0,0,0,0,0,0,0,0,0,0][i]
                wb=[.10,.19,.32,.43,.57,.69,.78,.85,.87,.9,.94,1,1,1,1,1][i]
                wc=[0]*7+[.04,.1,.24,.41,.63,.91,1,1,1]
                wt={'hips':wa,leg:(1-wa)*(1-wb),shin:(1-wa)*wb*(1-wc[i]),foot:(1-wa)*wb*wc[i]}
                r.append(m.pt(V(xx*s,yy,z),wt))
            if i<12:m.band('leg'+k,prev,r,times[i],times[i+1],seam=12)
            else:m.band('foot'+k,prev,r,[0,.32,.58,.7][i-12],[.32,.58,.7,.795][i-12],seam=12)
        # sole fan in a separate strip below last instep ring
        ctr=m.pt(V(354*s,44+34*s,0),{foot:1})
        for j in range(14):
            # triangle fan with independent UV disk in remaining space
            F=[ctr,r[j-1],r[j]]
            uv=[(.5,.94)]+[(.5+.47*sin(t*pi/7),.94+.048*cos(t*pi/7)) for t in (j-1,j)]
            m.face('foot'+k,F,uv)

def arms(m,T):
    for k,s in sides.items():
        U,F,H=['%s%s'%(a,k) for a in ('arm','fore','hand')]
        r=[T[5][j*s] for j in range(3,8)]+[T[6][7*s]]+[T[7][j*s] for j in range(7,2,-1)]+[T[6][3*s]]
        mirror=V(s,1,1)
        A,E,P=shoulder(s)*mirror,elbow(s)*mirror,wrist(s)*mirror
        a,b=unit(E-A),unit(P-E)
        axis=unit(np.cross(a,b))
        # rolling sections perpendicular to the bend. Keep the compression side short.
        first=mix(A,E,.43);last=mix(E,P,.49)
        B=E+45*unit(a-b)
        def roundel(t):
            return mix(mix(first,B,t),mix(B,last,t),t),unit(mix(B-first,last-B,t))
        path=[(mix(A,E,.17),unit(a+X*.6)),(mix(A,E,.32),a)]+[roundel(t) for t in [0,.16,.32,.5,.68,.84,1]]+[(mix(E,P,t),unit(b+Z*(.1 if t<.85 else .6))) for t in [.67,.83]]+[(P,Z)]
        lengths=[0,.09,.16,.23,.32,.406,.5,.594,.68,.755,.84,.92,1]
        armrings=[r]
        for i,(c,tangent) in enumerate(path):
            prev=r;r=[]
            perp=unit(np.cross(tangent,axis));ax=np.cross(perp,tangent)
            for j in range(12):
                ang=radians(143-(j-2)*30)
                q=cos(ang);t=sin(ang)
                width=[183,174,161,143,136,130,134,137,134,115,94,82][i]
                depth=[192,172,164,144,137,139,143,137,132,112,91,76][i]
                depth+=min(0,t)*[24,38,43,44,42,46,39,24,16,6,0,0][i]
                p=c+ax*q*width+perp*t*depth
                if i<2:
                    start=m.v[prev[j]]*mirror
                    p=mix(start,p,[.56,.69][i] if j in (0,1,2,3,4) else [.81,.94][i])
                    p+=V(18,0,22)*max(q,0)
                    if j in (7,8,9):p[2]+=55*(2-i)
                if i==0 and j in (6,7,8,9):
                    p[2]=min(1716,p[2]+[94,51,54,30][j-6])
                if i>=9:
                    ang=radians(180-30*(j-2))
                    p2=c+slabR@(V(cos(ang)*width*s,depth*sin(ang),0))*mirror
                    p=mix(p,p2,[.23,.55,1][i-9])
                if i<2:wt=W('shoulder'+k,U,[.19,.39][i])
                elif i<9:
                    wf=[.07,.16,.31,.5,.69,.86,.963][i-2]
                    sh=[.43,.26,.12,.05,0,0,0][i-2]
                    wt={'shoulder'+k:sh,U:1-sh-wf,F:wf}
                else:wt=W(F,H,[.07,.32,.82][i-9])
                if i<2 and j in (6,7,8,9,10,11):
                    b=[.44,.17][i]
                    wt={n:q*(1-b) for n,q in wt.items()};wt['chest']=b
                r.append(m.pt(p*mirror,wt))
            m.band('arm'+k,prev,r,lengths[i],lengths[i+1],seam=1)
            armrings.append(r)
        for j in range(12):
            # Re-space the short arc with a quadratic along the inside crease
            t=sin(radians(143-(j-2)*30))
            q=cos(radians(143-(j-2)*30))
            blend=np.clip((-t-.1)*2.2,0,1)
            idx=[rr[j] for rr in armrings]
            R=[m.v[l] for l in idx]
            if blend:
                L,Rt=2,11
                mid=E*mirror+mirror*(axis*q*136+unit(a-b)*t*84)
                for l in range(L+1,Rt):
                    f=(l-L)/(Rt-L)
                    Q=mix(mix(R[L],mid,f),mix(mid,R[Rt],f),f)
                    m.v[idx[l]]=mix(R[l],Q,blend)
            if j in (0,1,2,3,4,11):
                for l in (1,2):
                    m.v[idx[l]]=mix(m.v[idx[0]],m.v[idx[3]],l/3)+mirror*V(9 if j not in (0,1,11) else -6,-3,2)
        hand(m,k,s,r)

def hand(m,k,s,r):
    name='hand'+k
    def pt(x,d,z):return m.pt(block(s*x,d+grip(s),z),{name:1})
    # cross-section of cupped palm, four metacarpals
    for i,(a,b,w,z) in enumerate([(529,692,100,-119),(618,704,115,-71),(631,697,117,-18)]):
        prev=r;r=[]
        for j in range(12):
            l=(j-2) if j<=4 else (8-j) if 6<=j<=10 else (2.33 if j==5 else -2.33)
            x=[a if j<=4 else b if j<=10 else a][0]
            if j in (5,11):x=(a+b)*.5
            elif j<=4:x+=l*l*[6,4,1][i]
            else:x-=l*l*3
            r.append(pt(x,w*l/2.33,z-4*l))
        m.band(name,prev,r,[1,.8,.64][i],[.8,.64,.49][i],seam=0)
    for j in (5,11):
        # cap ends of the web
        m.face(name,[(r[(j+a)%12]) for a in (-1,0,1)],[((j-1)/12,.49),(j/12,.49),((j+1)/12,.465)])
    for j in range(4):
        cur=[r[j],r[j+1],r[9-j],r[10-j]]
        for h,(x,z,dx,dz) in enumerate([(657,42,29,0),(644,95,22,20),(596,103,3,21),(562,94,-5,15)]):
            old=cur;cur=[]
            for l in range(4):
                sign=-1 if l<2 else 1
                d=(j-1.5)*53+(1 if l in (1,2) else -1)*[23,23,22,19][h]
                cur.append(pt(x+dx*sign+[1,-6,-1,9][j]*h/3,d,z+dz*sign+[0,2,-1,-2][j]+([-5,3,1,-9][j] if h<2 else 0)))
            for l in range(4):
                u=j*.262+.053*l
                v=.385-[0,.105,.196,.272][h];v2=.385-[.105,.196,.272,.33][h]
                m.face(name,[old[l],old[(l+1)%4],cur[(l+1)%4],cur[l]],[(u,v),(u+.053,v),(u+.053,v2),(u,v2)])
        u=j*.262
        m.face(name,cur,[(u,.055),(u+.053,.055),(u+.053,0),(u,0)])

def head(m,r):
    # thrust of the neck, angle of jaw, squared off cheek and uneven hair
    for i,(x,y,z,w,hh) in enumerate([(-1,439,1494,164,182),(-9,505,1497,168,207),(-14,567,1500,179,210)]):
        prev=r;r=[]
        for j in range(20):
            a=j*pi/10;u=sin(a);t=cos(a)
            xx=x+w*u*(1-.075*t);yy=y+t*[41,26,16][i];zz=z-hh*t
            if i>0:
                if j in (5,15):xx+=np.sign(xx)*(17 if i==2 else 9)
                if j in (6,13,14,7,9,16):
                    xx+=np.sign(xx)*[0,15,24 if j%2 else 9][i]
                    zz+=(-1 if j in (6,14,16) else 1)*(13 if i==1 else 22)
                if j==12:xx-=36;zz-=14
                if j in (7,14,15,6):
                    yy-=12
                if i==2 and j in (5,6,14,15):zz-=20
            r.append(m.pt(V(xx,yy,zz),W('neck','head',[.47,.9,1][i])))
        m.band('hair',prev,r,1-.8*i/3,1-.8*(i+1)/3,seam=0)
    # orthographic portrait landmarks. Each row carries sculpted relief in depth
    grid=[];tex=[]
    for i,(v,hw,offset,row) in enumerate([
        (45,114,-15,[609,622,641,638,637,626,622,619,593]),
        (160,181,-15,[591,638,682,687,685,677,669,653,598]),
        (275,181,-5,[617,650,697,702,704,699,696,650,611]),
        (370,164,0,[593,657,678,701,716,707,687,653,608]),
        (432,166,0,[578,645,657,687,727,678,667,646,594]),
        (490,159,-4,[581,652,681,704,758,714,709,675,591]),
        (558,153,-2,[584,635,678,728,780,740,701,669,585]),
        (612,148,0,[593,645,683,708,728,712,698,662,601]),
        (693,139,0,[619,658,689,711,717,716,695,665,602]),
        (777,116,-3,[622,650,682,703,719,702,679,646,623]),
        (843,74,-4,[623,647,659,668,675,668,655,639,626])]):
        loop=[];uv=[]
        for j in range(9):
            u=[-1,-.79,-.48,-.249,0,.242,.48,.79,1][j]
            if i<3:u=(j-4)*.25
            sx=offset+u*hw;sz=1499+(437-v)*.477
            if i==0:sz-=abs(u)*22+sin(4*j)*7
            if i==10:sz+=abs(u)*14
            if j in (0,8) and i in (1,2,3):sx+=u*(22 if (j+i)%3==2 else -7)
            if j==0 and i==2:sz-=49;sy=16
            if i in (1,2,3) and j in (0,8):
                if j==8:sz-=[0,27,40,14][i]
                if j==0 and i==1:sx-=12
            if j in (0,8) and i in (4,5,6):
                sx+=np.sign(sx)*[10,8,6][i-4]
                row[j]+=12
            if j in (0,8) and i==7:row[j]-=12
            if i==6 and j==4:row[j]-=8
            loop.append(m.pt(V(sx-10,row[j],sz),{'head':1}))
            span=[221,359,385,344,347,352,341,299,278,240,149][i]
            tx=463+u*span+offset*1.5
            if i in (3,4,5,6,7,8):
                tx=463+np.sign(u)*[0,79,139,223,span][abs(j-4)]
            uv.append(((j)/8,i/10))
        grid.append(loop);tex.append(uv)
        if i:
            for j in range(8):
                m.face('face',[grid[y][x] for y,x in [(i-1,j),(i-1,j+1),(i,j+1),(i,j)]],[(j/8,(i-1)/10),((j+1)/8,(i-1)/10),((j+1)/8,i/10),(j/8,i/10)])
    edge=grid[-1][4:]+[grid[i][-1] for i in range(9,0,-1)]+grid[0][::-1]+[grid[i][0] for i in range(1,10)]+grid[-1][:4]
    # bridge rings in circumference order, reserve a UV strip
    for j in range(20):
        lo,hi=round(1.8*j),round(1.8*(j+1))
        n=(j+1)%20
        if hi-lo==2:
            m.face('hair',[r[j],edge[lo],edge[lo+1]],[(j/20,.2),(lo/36,0),((lo+1)/36,0)])
            m.face('hair',[r[j],r[n],edge[hi%36],edge[lo+1]],[(j/20,.2),((j+1)/20,.2),(hi/36,0),((lo+1)/36,0)])
        else:m.face('hair',[r[j],r[n],edge[hi%36],edge[lo]],[(j/20,.2),((j+1)/20,.2),(hi/36,0),(lo/36,0)])

def body():
    m=Mesh();T=trunk(m);legs(m,T);arms(m,T);head(m,T[-1])
    return m.finish()

if __name__=='__main__':
    for m in (body(),stone()):print(len(m.v),len(m.f),np.min(m.v,0),np.max(m.v,0))
