"""Hand laid rings in mm. Each extension uses the border of a window in the parent surface."""
from math import sin,cos,pi,sqrt,exp,radians,atan2
from itertools import count
import numpy as np
V=[]; W=[]; F={}; charts={}; attrs={}
def blend(a,b,t):
    return {k:w for k,w in [(a,1-t),(b,t)] if w>.0001}
def pt(p,w):
    V.append(tuple(p));W.append({w:1} if type(w)==str else w)
    return len(V)-1
def chart(name,wh):
    charts[name]=wh
def face(inds,uv,lab,kind):
    F[len(F) if not F else next(fid)]=(inds,uv,lab,kind)
fid=count(1)
def tube(name,rows,wh,kind=None,offset=0,cut=(),ts=None,us=None,tip=None):
    n=len(rows[0]); assert all(len(row)==n for row in rows),name
    if ts is None:
        h=[0]
        for l,r in zip(rows,rows[1:]):
            h.append(h[-1]+max(5,sum(mathdist(V[j],V[k]) for j,k in zip(l,r))/n))
        if tip!=None:h.append(h[-1]+sum(mathdist(V[j],V[tip]) for j in rows[-1])/n)
        ts=[x/h[-1] for x in h]
    if us is None:us=np.linspace(0,1,n+1)
    cut=(0,)+tuple(cut)+(n,)
    for q,(start,end) in enumerate(zip(cut,cut[1:])):
        lab=name+str(q)
        chart(lab, (round(wh[0]*(us[end]-us[start])),wh[1]))
        for k in range(start,end):
            i=(k+offset)%n;j=(i+1)%n
            u,v=[float((x-us[start])/(us[end]-us[start])) for x in us[k:k+2]]
            for m,(l,r) in enumerate(zip(rows,rows[1:])):
                key=(name,i,m);f=[l[i],l[j],r[j],r[i]]
                uv=[(u,ts[m]),(v,ts[m]),(v,ts[m+1]),(u,ts[m+1])]
                F[key]=f,uv,lab,(kind or name)
            if tip!=None:
                F[name,i,len(rows)-1]=[rows[-1][i],rows[-1][j],tip],[(u,ts[-2]),(v,ts[-2]),(.5,1)],lab,kind or name
def mathdist(a,b):return sqrt(sum((x-y)**2 for x,y in zip(a,b)))
def opening(name,rows,i,j,w,h):
    n=len(rows[0])
    for l in range(h):
        for k in range(w):del F[name,(i+k)%n,j+l]
    return [rows[j][(i+k)%n] for k in range(w)]+[rows[j+l][(i+w)%n] for l in range(h)]+[rows[j+h][(i+w-k)%n] for k in range(w)]+[rows[j+h-l][i%n] for l in range(h)]
def match(src,dst):
    return min([l[i:]+l[:i] for l in (src,src[::-1]) for i in range(len(src))],key=lambda p:sum(mathdist(V[i],V[j])**2 for i,j in zip(p,dst)))
def branch(name,base,rs,wh,tip=None,kind=None,**kw):
    tube(name,[match(base,rs[0])]+rs,wh,kind,tip=tip,**kw)
def polar(n):return [2*pi*i/n for i in range(n)]
def side(s):return 'R' if s==1 else 'L'
def smooth(t):return 0 if t<0 else 1 if t>1 else t*t*(3-2*t)
def dist(x,w):return exp(-(x/w)**2)
def stat(lab):
    vv=set(v for f,_,_,_ in F.values() for v in f)
    print(lab,len(vv),'verts',sum(len(f)-2 for f,_,_,_ in F.values()),'triangles',sum(a*b for a,b in charts.values()))
def torso():
    # Hem, full belly, high waist, chest, shoulders.
    rows=[]
    for i,(z,xr,front,back) in enumerate([
        (117,167,129,109),(154,192,178,148),(193,205,207,173),(241,212,227,192),
        (278,209,231,197),(298,203,228,193),(337,192,219,182),(374,181,204,169),
        (408,177,184,153),(447,171,161,145),(481,154,135,131),(499,130,115,119)]):
        row=[]
        for t in polar(24):
            s,c=sin(t),cos(t)
            r=(front+back)*.5
            u=smooth((c-.4)*3)
            x=s*xr*(1+.026*u)
            y=(back-front)*.5-c*r-(4*cos(12*t)+3*cos(7*t))*u*dist(z-190,94)
            zz=z+((1-abs(c))*26 if i==0 else 0)+s*s*8*dist(z-288,46)
            wt=blend('hips','chest',smooth((z-192)/211))
            if z<193 and abs(x)>5:
                wt=blend('hips','leg'+side(1 if x>0 else -1),smooth((220-z)/140)*smooth(abs(x)/96)*.71)
            if i==0:
                zz=116+abs(s)*11+14*max(c,0)**9
                y+=30*max(c,0)**9
            if i==10 and abs(s)>.8: zz-=7
            if i in (7,8,9) and abs(s)>.8:
                x*=.933
            row.append(pt((x,y,zz),wt))
        rows.append(row)
    tube('bib',rows,(649,216),offset=-6,cut=(12,),us=[0,.036,.074,.115,.165,.219,.274,.329,.383,.433,.474,.512,.548]+list(np.linspace(.548,1,13))[1:])
    # The two leg openings share the short crotch seam.
    mid=[pt((0,y,z),'hips') for y,z in [(62,102),(-9,94),(-76,101)]]
    for s in [-1,1]:
        leg='leg'+side(s)
        base=[rows[0][s*k] for k in range(13)]+mid
        rings=[]
        for j,(z,x,y,rx,ry,sw) in enumerate([
            (108,109,-6,71,84,.47),(80,111,-10,61,68,.69),(65,112,-27,68,85,.87),
            (48,113,-47,79,108,1),(26,113,-49,83,114,1),
            (0,113,-47,73,104,1)]):
            row=[]
            for k,t in enumerate(polar(16)):
                toe= (k in [1,15])*(j>=3)
                yy=y-ry*cos(t)+toe*11
                xx=x+rx*sin(t)-.085*yy
                zz=z-7*toe*(j in [3,4])+ (7*sin(t)**2 if j==2 else 0)
                toe=max(0,cos(t))
                adj=[.15,.26,.325,.28,.10,0][j]
                row.append(pt((s*xx,yy,zz),blend('hips',leg,sw-adj*toe)))
            rings.append(row)
        branch(leg,base,rings,(184,108),kind='foot',offset=4,cut=(8,))
        lab='sole'+side(s);chart(lab,(49,64))
        v=pt((113*s,-47,0),leg)
        for i in range(16):
            tri=[rings[-1][i-1],rings[-1][i],v]
            face(tri,[(.5+(V[k][0]*s-118)/165,.5+(V[k][1]+47)/230) for k in tri],lab,'sole')
    # Tail from rump.
    base=opening('bib',rows,10,0,4,3)
    rs=[]
    for y,z,rx,rz,w in [(205,177,81,69,.45),(248,151,72,61,.79),(331,105,55,47,1),(407,89,36,31,1),(427,94,21,21,1)]:
        rs.append([pt((rx*sin(t),y+rz*cos(t)*.31,z+rz*cos(t)),blend('hips','tail',w)) for t in polar(len(base))])
    branch('tail',base,rs,(184,128),pt((0,436,98),'tail'),offset=4,cut=(7,))
    stat('body')
    for s in [-1,1]:arm(s,rows)
    stat('arms')
    return rows

def arm(s,tor):
    suf=side(s);arm='arm'+suf;fore='fore'+suf
    base=opening('bib',tor,4 if s==1 else -7,7,3,3)
    rs=[]
    # u points up the outward side of the arm, v turns around wrist from front to back
    def hand(u,v,d):
        return (s*(305+u*.935-v*.15+d*.30),-76+v*.98+u*.12-d*.10,215+u*.30+v*.04-d*.95)
    for k,(x,y,z,r,depth,angle,w) in enumerate([(198,-21,439,60,64,1.07,.44),(228,-25,407,59,65,.75,.84),(248,-26,371,58,61,.56,.10),(266,-40,332,60,60,.47,.48),(281,-53,295,57,56,.36,.87),(291,-65,264,54,56,.31,1),(300,-72,235,61,60,.31,1)]):
        row=[]
        for t in polar(12):
            u,v=r*sin(t),-depth*cos(t)
            pos=(s*(x+cos(angle)*u-.12*v),y+v+.1*u,z+sin(angle)*u+.025*v)
            if k<2:
                ox,oy,oz=pos
                pos=(ox+s*max(0,-sin(t))*(13 if k==0 else 9),oy,oz-14*abs(sin(t))**2*(1 if sin(t)>0 else .0))
            influence=blend(arm,fore,w)
            a=[.148,.43,.697,.859,.925,.98,1][k]
            if k<4:
                a-=max(0,-sin(t))*[.064,.076,.052,.025][k]
                a+=cos(t)*[.173,.22,.184,.106][k]*smooth((.18+cos(t))*2.1)
                adjust=max(0,-sin(t+.1))**3
                pos=(pos[0]+s*adjust*[1,1,14,10][k],pos[1],pos[2])
            influence={key:val*a for key,val in influence.items()} if k>=2 else {arm:a}
            if a<1:influence['chest']=1-a
            row.append(pt(pos,influence))
        rs.append(row)
    # A single palm splits into three curled digits.
    coords=[(0,-41),(21,-40),(48,-32),(60,0),(48,32),(21,40),(0,43),(-21,40),(-48,32),(-60,0),(-48,-32),(-21,-40)]
    palm=[pt(hand(u,v,18+5*(abs(u)>40)),fore) for u,v in coords];rs.append(palm)
    rs=[match(base,rs[0])]+rs
    tube(arm,rs,(194,142),'arm',offset=9)
    thumb=opening(arm,rs,11,5,2,2)
    rt=[]
    for d,v,u,r in [(-35,-74,6,25),(-23,-92,9,25),(-16,-103,11,17)]:
        rt.append([pt(hand(u+r*sin(t),v+.58*r*cos(t),d+.80*r*cos(t)),fore) for t in polar(8)])
    branch('thumb'+suf,thumb,rt,(83,35),pt(hand(12,-112,-9),fore),'digit',cut=(4,))
    mids=[pt(hand(u,0,28),fore) for u in [-21,21]]
    pads=[[palm[i] for i in (7,8,9,10,11)]+mids[:1],[palm[11],palm[0],palm[1],mids[1],palm[5],palm[6],palm[7],mids[0]],[palm[i] for i in (1,2,3,4,5)]+mids[1:]]
    for f,pad in zip([-1,0,1],pads):
        rr=[]
        for d,u,v,r,ry in [(37,42,1,21,31),(53,44,0,20,25),(65,44,-4,14,17)]:
            rr.append([pt(hand(u*f+r*sin(t),v-ry*cos(t),d-abs(f)*(d-28)*.26),fore) for t in polar(len(pad))])
        branch('paw'+suf+str(f),pad,rr,(64,29),pt(hand(f*43,-7,72-11*abs(f)),fore),'digit',cut=(len(pad)//2,))
def shawl(torso):
    rows=[torso[-1]]
    for i,(z,rx,ry) in enumerate([(488,166,158),(502,181,177),(522,177,172),(531,170,168),(549,173,162),(563,153,146),(561,124,123)]):
        row=[]
        for t in polar(24):
            s,c=sin(t),cos(t)
            dip=18*max(c,0)**6
            y=-ry*c-9
            dz=4*sin(3*t+i*.57)+6*s*c-2*dist(s,.5)
            if i in [2,3,4]:dz+=5*sin(t*2+.4)
            row.append(pt((s*rx,y,z-dip+dz+9*s*s*max(0,1-i/3)),blend('chest','head',.03+i*.048)))
        rows.append(row)
    tube('scarf',rows,(476,85),offset=12)
    border=opening('scarf',rows,-1,1,2,4)
    knot=[]
    for y,r in [(-189,39),(-220,36),(-232,24)]:
        knot.append([pt((14+r*sin(t),y+4*sin(2*t),497+r*.88*cos(t)),blend('chest','head',.035)) for t in polar(12)])
    knot=[match(border,knot[0])]+knot
    tube('knot',knot,(115,46),offset=2,cut=(6,),tip=pt((15,-236,496),blend('chest','head',.035)))
    fringe=opening('knot',knot,2,1,3,1)
    rr=[]
    for x,y,z,r,d in [(60,-213,476,31,20),(83,-222,451,39,19),(107,-226,424,34,16),(143,-228,405,19,12),]:
        rr.append([pt((x+.65*r*sin(t),y-d*cos(t)+3*cos(3*t),z+.76*r*sin(t)),'chest') for t in polar(8)])
    branch('tie',fringe,rr,(89,77),pt((174,-224,390),'chest'),cut=(4,))
    stat('scarf')
    return rows[-1]
# Face centred on the whisker break, a tight line of rings over the nose and lips.
def head(neck):
    angles=[0,5.6,11.5,17.5,24,31,38,46,55,65,75,85,96,107,118,129,140,150,160,170,180]
    angles=angles+[-v for v in angles[19:0:-1]]
    rows=[]
    for j,(z,rx,front,back) in enumerate([
        (581,144,162,135),(603,179,200,163),(626,215,221,187),
        (652,241,231,207),(674,259,238,218),(694,270,241,227),
        (716,270,242,231),(732,265,241,233),(747,258,240,235),
        (766,249,238,234),(784,239,236,232),(809,226,228,227),
        (836,214,216,218),(863,203,198,208),(890,191,178,191),(919,174,152,174),(942,150,125,151)]):
        row=[]
        for ang in angles:
            t=radians(ang);s=sin(t);c=cos(t);u=abs(s)
            x=rx*s*(1-.045*dist(z-640,69)*dist(abs(s)-.83,.37))
            y=-c*(front if c>0 else back)
            # flatten front, draw eyes forward and separate rounded pads with a central valley
            if c>0:
                y-=c*s*s*69*dist(z-780,161)
                y+=24*dist(z-674,95)*dist(abs(x)-181,61)
                ax=abs(x)
                y-=28*dist(ax-112,46)*dist(z-785,50)
                y-=15*dist(ax-173,56)*dist(z-699,53)
                y-=21*dist(ax,106)*dist(z-613,39)
                y+=12*dist(ax,47)*dist(z-644,35)
                bulge=dist(ax-55, 60)*dist(z-705,41)
                y-=54*bulge+18*dist(ax,102)*dist(z-722,45)
                y-= (6,15,26,18,0)[j-6]*dist(ax,46) if j in range(6,11) else 0
                if j==7:y-=25*dist(ax,29)
                if j==8:y-=24*dist(ax,37)
                if j==9:y-=15*dist(ax,43)
            # progressively cant cranium into the seat of the hat
            k=smooth((z-771)/175)
            dz=k*(.234*x-.308*y-12)
            x-=k*17
            y+=k*26
            row.append(pt((x,y,z+dz),blend('chest','head',[.415,.65,.87][j] if j<3 else 1)))
        rows.append(row)
    tube('face',rows,(1150,381),offset=-11,cut=(22,),
         us=list(np.linspace(0,.634,23))+list(np.linspace(.634,1,19))[1:],
         ts=[0,.066,.129,.197,.26,.326,.387,.44,.494,.546,.59,.656,.732,.805,.883,.951,1])
    bridge('chin',neck,rows[0],(461,35),'face')
    stat('face')
    for s in (1,-1):
        # rounded cupped ears
        edge=opening('face',rows,10 if s==1 else -13,10,3,3)
        ear=[]
        for x,y,z,r,tilt in [(247,-12,841,48,.40),(260,-34,843,51,.76),(264,-63,843,53,.98),
                               (270,-78,843,43,.98),(269,-80,842,33,.98),(261,-69,842,20,.98)]:
            ear.append([pt((s*(x+r*sin(tilt)*sin(t)-r*.18*cos(t)),y+r*cos(tilt)*sin(t),z+r*1.072*cos(t)+r*.11*sin(t)),'head') for t in polar(12)])
        branch('ear'+side(s),edge,ear,(156,69),pt((256*s,-66,842),'head'),'ear',cut=(6,))
        # Two upward turning waves of coarse fur.
        for k,(j,y,z,l) in enumerate([(4,-24,683,1),(7,-26,741,.85)]):
            edge=opening('face',rows,10 if s==1 else -12,j,2,2)
            rr=[]
            for x,dy,dz,r in [(275,0,1,24),(291,1,2,17),(305,3,13,11)]:
                rr.append([pt((s*(x-(1-l)*72-5*cos(t)),y+dy+r*1.48*sin(t),z+(dz+r*cos(t))*l),'head') for t in polar(8)])
            branch('ruff'+side(s)+str(k),edge,rr,(81,40),pt(((313-(1-l)*72)*s,y+6,z+26*l),'head'),'ruff',cut=(4,))
    stat('ears')
    return rows

def bridge(name,low,high,wh,kind):
    # change angular sampling with a zipper strip at tight ridges
    chart(name,wh)
    a,b=len(low),len(high)
    i=j=0
    while i<a or j<b:
        r=(i+1)*b-(j+1)*a
        inds=[low[(i+a//2)%a]];uv=[(i/a,0)]
        if r<=0:
            i+=1;inds.append(low[(i+a//2)%a]);uv.append((i/a,0))
        if r>=0:
            inds.append(high[(j+b//2+1)%b]);uv.append(((j+1)/b,1))
        inds.append(high[(j+b//2)%b]);uv.append((j/b,1))
        if r>=0:j+=1
        face(inds,uv,name,kind)
def locks(head):
    for k in range(2):
        edge=opening('face',head,-2 if not k else 0,14,2,2)
        rings=[]
        path=[(-32,-164,957,25,19,.38),(-16,-193,943,38,24,.75),(8,-205,919,32,22,1.14),(20,-219,892,22,17,1.46),(17,-223,872,13,12,1.7)] if not k else [(13,-151,963,21,15,.38),(45,-173,949,27,19,.79),(79,-177,941,22,16,1.26),(105,-169,942,15,11,1.41)]
        for i,(x,y,z,r,d,tilt) in enumerate(path):
            angle= (.45 if k==0 else 1.39)*min(1,i*.6)
            rings.append([pt((x+r*sin(t)*cos(angle),y-d*cos(t)*sin(tilt)+r*.21*sin(t),z+r*sin(t)*sin(angle)+d*cos(t)*cos(tilt)),'head') for t in polar(8)])
        branch('curl'+str(k),edge,rings,(96,62),pt((7,-224,857) if k==0 else (126,-157,949),'head'),'curl',cut=(4,))
def cap(hr):
    def local(x,y,z):
        return (-47+.968*x+.066*y-.238*z,63+.956*y+.294*z,920+.247*x-.285*y+.921*z)
    rings=[]
    for i,(h,rx,ry,a) in enumerate([(24,155,155,0),(34,161,164,0),(59,162,168,0),(63,180,183,2),
                                  (83,196,197,5),(113,197,195,8),(142,174,172,10),(161,132,132,7),(169,67,67,5)]):
        row=[]
        for t in polar(32):
            groove=(.5+.5*cos(8*t))**2
            twist=.04*sin(h*.035)
            w=a*(.36-groove)
            row.append(pt(local((rx+w)*sin(t+twist)+5*sin(t*2),-(ry+w)*cos(t+twist),h+1.12*w+3*cos(3*t)),'head'))
        rings.append(row)
    bridge('seat',hr[-1],rings[0],(428,24),'seat')
    tube('brim',rings[:3],(470,25),offset=16)
    tube('bonnet',rings[2:],(547,146),offset=16,cut=(16,))
    puff=[]
    for j,(h,r) in enumerate([(174,46),(195,54),(218,43),(234,28)]):
        puff.append([pt(local(r*sin(t)+3*sin(4*t+j),-r*cos(t)+2*cos(6*t),h+3*sin(t*5+j)),'head') for t in polar(12)])
    bridge('tuft',rings[-1],puff[0],(125,17),'gather')
    tube('pom',puff,(143,53),cut=(6,),tip=pt(local(0,0,241),'head'))
def build():
    trunk=torso()
    cranium=head(shawl(trunk))
    locks(cranium)
    cap(cranium)
    stat('complete')
    relax()
    for j,(x,y,z) in enumerate(V):
        if not any(n.startswith(('arm','fore')) for n in W[j]):continue
        h=smooth((394-z)/136)
        wide=smooth((abs(x)-248)/92)
        t=smooth((y+114)/116)
        dx=(10+18*wide+6*t)*h-5*smooth((197-z)/52)
        dy=-(11+19*t)*h
        paw=smooth((246-z)/59)
        dy+=paw*(5+13*smooth((-y-62)/85))+15*smooth((-y-120)/60)
        dx-=paw*(3+9*smooth((-y-76)/77))
        dx-=.18*(abs(x)-305)*smooth((226-z)/47)
        V[j]=(x-dx*(1 if x>0 else -1),y+dy,z-9*h)
    # Keep useful spacing even at curls and tucked-in corners.
    edges=sorted({tuple(sorted((i,j))) for f,*_ in F.values() for i,j in zip(f,f[1:]+f[:1])})
    for passno in range(5):
        for i,j in edges:
            d=mathdist(V[i],V[j])
            if d<8.4:
                delta=(np.array(V[i])-V[j])*(8.41/d-1)*.5
                V[i]=tuple(V[i]+delta)
                V[j]=tuple(V[j]-delta)


def relax():
    from collections import defaultdict
    nbr=defaultdict(set)
    for f,*_ in F.values():
        for j,k in zip(f, f[1:]+f[:1]):
            nbr[j].add(k);nbr[k].add(j)
    for step in range(3):
        old=np.array(V)
        for i,adj in nbr.items():
            x,y,z=V[i]
            w=0
            if 148<z<270 and abs(x)<109 and y>135:w=.37
            if 70<z<192 and abs(x)>27 and abs(x)<216 and y<135:w=.38
            if 345<z<492 and abs(x)>98 and y<89 and y>-140:
                w=.34 if z<477 else .14
                if step==0 and abs(x)>178 and z>445:z-=3
            if 190<z<345 and abs(x)>230:w=.09
            if 269<z<420 and 165<abs(x)<290 and -123<y<-5 and i>600:w=max(.21,w)
            if z>773 and z<907 and abs(x)>184 and -58<y<100:w=.24
            if z>654 and z<794 and abs(x)>230 and y<34 and y>-83:w=.12
            if z>930 and y<-70 and y>-156 and abs(x)<78:w=.14
            V[i]=tuple(np.array([x,y,z])*(1-w)+np.mean(old[list(adj)],axis=0)*w)

if __name__=='__main__':build()
