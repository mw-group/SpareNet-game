"""Cage in drawing units. The patches share their boundary vertices."""
from math import *
from collections import Counter
import numpy as np
V=[]; F=[]; W=[]; A=[]; P=[]; seams=set()
def clamp(x):return max(0,min(x,1))
def smooth(x):
    x=clamp(x)
    return x*x*(3-2*x)
def vert(xyz,w='head',a=(0,0,0)):
    V.append(np.array(xyz,dtype=float))
    W.append({w:1} if isinstance(w,str) else w.copy())
    A.append(np.array(a,dtype=float))
    return len(V)-1
def face(tag,*ids):
    assert len(set(ids))==len(ids)
    F.append(list(ids));P.append(tag)
def seam(row):
    for i,j in zip(row,row[1:]):seams.add(tuple(sorted((i,j))))
def bridge(a,b,tag,cut=None,skip=None):
    n=len(a);m=len(b)
    if cut!=None:seam([a[cut%n],b[round(cut*m/n)%m]])
    i=j=0
    while i<n or j<m:
        u=(i+1)*m;v=(j+1)*n
        if not skip or i%n not in skip:
            f=[a[i%n]]
            if u<=v:f.append(a[(i+1)%n])
            if u>=v:f.append(b[(j+1)%m])
            f.append(b[j%m])
            face(tag,*f)
        if u<=v:i+=1
        if v<=u:j+=1
def cap(row,tip,tag):
    for a,b in zip(row,row[1:]+row[:1]):face(tag,a,b,tip)
def grid(rows,tags,holes=(),cut=None):
    for j,(a,b) in enumerate(zip(rows,rows[1:])):
        skip={i%len(a) for x0,x1,z0,z1 in holes if z0<=j<z1 for i in range(x0,x1)}
        bridge(a,b,tags[j] if type(tags)==list else tags,cut,skip)
def rim(rows,h):
    l,r,b,t=h
    return [rows[b][i] for i in range(l,r)]+[rows[j][r] for j in range(b,t)]+[rows[t][i] for i in range(r,l,-1)]+[rows[j][l] for j in range(t,b,-1)]
def rotate(a,n):n%=len(a);return a[n:]+a[:n]
def angles(n):
    return [2*pi*i/n for i in range(n)]
def mixweights(a,b,t):
    return {k:a.get(k,0)*(1-t)+b.get(k,0)*t for k in set(a)|set(b)}
def torso(z):
    t=smooth((z-142)/139)
    return {'hips':1-t,'chest':t}
def branch_weight(i,bone,t):
    W[i]=mixweights(W[i],{bone:1},t)
def signpow(x,y):return copysign(abs(x)**y,x)
# Chest and rump
body=[]
# z,width,front,back
profiles=[(98,147,125,111),(128,163,144,131),(160,171,164,146),(192,172,177,151),(214,168,178,150),(240,153,174,146),(278,140,159,135),(309,132,142,126),(343,127,122,113),(350,109,99,92)]
for j,(z,rx,fr,bk) in enumerate(profiles):
    row=[]
    for i,t in enumerate(angles(32)):
        x=rx*sin(t);y=-(fr if cos(t)>0 else bk)*cos(t)
        zz=z+(1 if j==0 else .35 if j==1 else 0)*((-17+5*abs(sin(t))))
        if j in (6,7,8,9) and 6<=min(i,32-i)<=10:
            x*=1.025
            y-=10
            if j==6:zz+=18-30*abs(cos(t))
            if j==9:zz+=6-14*abs(cos(t))
        row.append(vert((x,y,zz),torso(zz)))
    body.append(row)
ah=(6,10,6,9)
th=(14,18,0,3)
bh=(15,17,4,5)
grid(body,'body',[ah,(-10,-6,6,9),th,bh],8)
seam([row[24] for row in body])
# Tail plume
tail=rim(body,th)
for i in tail: branch_weight(i,'tail',.20)
# perimeter starts at bottom right and moves left
tail=rotate(tail,2)
for k,(y,z,w,h,tilt) in enumerate([(152,128,68,44,.30),(184,125,64,37,.06),(208,130,53,28,-.37),(224,141,34,17,-.5),(231,151,16,9,-.6)]):
    row=[vert((-w*sin(t),y-tilt*h*cos(t),z-h*cos(t)+3*cos(t)*cos(3*t)),mixweights(torso(z),{'tail':1},[.50,.87,1,1,1][k]),(sin(t),-cos(t),k)) for t in angles(14)]
    bridge(tail,row,'tail',0);tail=row
cap(tail,vert((0,235,155),'tail',(0,0,5)),'tail')
# legs and three-toed webbed feet
mid=[body[0][16]]+[vert((0,y,z),torso(z)) for y,z in [(62,77),(0,76),(-65,77)]]+[body[0][0]]
# contour from inside heel round front to outside and back
outline=[(-59,-21),(-60,-52),(-55,-80),(-43,-95),(-26,-97),(-16,-88),(-9,-106),(8,-114),(25,-112),(39,-99),(40,-84),(58,-90),(75,-81),(81,-61),(76,-38),(63,-10),(58,17),(45,40),(17,51),(-19,48),(-46,34),(-57,6)]
for s,side in [(1,'R'),(-1,'L')]:
    bone='leg'+side
    start=[body[0][s*i] for i in range(17)]+mid[1:-1]
    for n,i in enumerate(start[:17]):
        branch_weight(i,bone,.27*sin(n*pi/16))
    # first point inner-front
    start=rotate(start,-2)
    for k,(x,y,z,w,d) in enumerate([(81,-3,71,64,84),(84,-5,64,55,61),(85,-9,53,51,53)]):
        row=[vert((s*(x-w*cos(t)),y-d*sin(t),z+(4 if k else 5)*cos(t)+1.8*sin(5*t)),mixweights(torso(z),{bone:1},[.54,.82,.94][k])) for t in angles(20)]
        if k==1:continue
        bridge(start,row,'leg',0);start=row
    for k,(f,z) in enumerate([(.84,39),(1,21),(.94,7),(.77,0)]):
        row=[]
        for n,(dx,dy) in enumerate(outline):
            t=n*2*pi/22
            xx=dx*f+(1-f)*(-51*cos(t))
            yy=dy*f+(1-f)*(-7-51*sin(t))
            zz=z+([2,0,0,0][k])*(1-sin(t))-[7,3,0,0][k]*(n in [5,10])
            row.append(vert(((85+xx)*s,yy,zz),bone,(xx,yy,zz)))
        row=rotate(row,1)
        bridge(start,row,'feet' if k<3 else 'sole');start=row
    cap(start,vert((s*89,-24,0),bone,(4,-24,0)),'sole')
# arm section axes: front -Y, outer shoulder up/out
for s,side in [(1,'R'),(-1,'L')]:
    arm='arm'+side;fore='fore'+side
    root=rim(body,ah if s==1 else (-10,-6,6,9))
    if s<0:root=rotate(root[::-1],9)
    # start at centre of front
    root=rotate(root,-1)
    if s<0:root=rotate(root,min(range(len(root)),key=lambda n:np.linalg.norm(V[root[n]]-np.array((-137,-60,312)))))
    for ix in root:branch_weight(ix,arm,.21)
    # along ascending part of rim, lower->rear->higher, from front DOWN towards rear
    prev=root
    for k,(x,y,z,w,d,ang,t,a) in enumerate([
        (162,-13,325,40,49,54,0,.55),(187,-17,305,39,47,39,0,.93),
        (201,-24,267,38,44,29,.13,1),(205,-26,243,39,42,23,.43,1),
        (206,-31,219,39,39,19,.77,1),(214,-38,194,34,37,18,1,1),
        (219,-45,178,32,42,19,1,1),(225,-52,158,31,49,19,1,1),
        (232,-59,139,26,50,18,1,1)]):
        rad=radians(ang)
        weights={'chest':1-a,arm:a*(1-t),fore:t}
        row=[]
        for u in angles(14):
            dx=-w*cos(rad)*sin(u)-d*.22*cos(u)
            dy=-d*cos(u)+w*.17*sin(u)
            dz=-w*sin(rad)*sin(u)+d*.11*cos(u)
            if k==0:
                dx+=17*sin(u)
                dz+=4*sin(u)
            if k==1:dx+=6*sin(u)
            row.append(vert((s*(x+dx),y+dy,z+dz),weights,(sin(u),cos(u),k)))
        if k==0:limb=[]
        limb.append(row)
    bridge(root,limb[0],'arm',3)
    thumb=(0,3,5,7)
    grid(limb,'arm',[thumb],3)
    # thumb
    row=rim(limb,thumb)
    # first outside-front top, going towards inside
    for k,(x,y,z,w,d) in enumerate([(182,-84,165,16,17),(175,-96,145,15,15),(175,-101,134,10,10)]):
        new=[]
        for t in angles(8):
            r=t-.32
            new.append(vert((s*(x-w*sin(r)),y-d*.59*cos(r)+w*.56*sin(r),z+d*.79*cos(r)+w*.16*sin(r)),fore))
        bridge(row,new,'thumb',2)
        row=new
    cap(row,vert((s*177,-104,129),fore),'thumb')
    # fingers, split with two shared webs
    last=limb[-1]
    # from front to rear across inner and outer, perimeter 14 
    centers=[vert((s*x,y,z),fore) for x,y,z in [(227,-75,139),(238,-42,133)]]
    webs=[[last[12],last[13],last[0],last[1],last[2],centers[0]],
          [last[10],last[11],last[12],centers[0],last[2],last[3],last[4],centers[1]],
          [last[4],last[5],last[6],last[7],last[8],last[9],last[10],centers[1]]]
    for f,row in enumerate(webs):
        x0,y0,z0=[(226,-94,139),(234,-58,135),(244,-22,132)][f]
        dx,dy,dz=[(-5,-20,-39),(13,-7,-50),(31,16,-31)][f]
        # orient by nearest arc
        tt=[atan2(-s*(V[i][0]-s*x0),-(V[i][1]-y0)) for i in row]
        diff=sum(sin(b-a) for a,b in zip(tt,tt[1:]+tt[:1]))
        phase=np.angle(np.mean([np.exp(1j*(a-copysign(1,diff)*b)) for a,b in zip(tt,angles(len(row)))]))
        for k,(frac,rad) in enumerate([(.38,16),(.78,15),(.94,10)]):
            x=x0+frac*dx-4*frac**3;y=y0+frac*dy-4*frac**3;z=z0+frac*dz
            new=[]
            for t in angles(len(row)):
                r=phase+t*copysign(1,diff)
                new.append(vert((s*(x-rad*1.08*sin(r)),y-rad*cos(r),z+rad*(dx*sin(r)+dy*cos(r))/dz),fore))
            bridge(row,new,'digit'+str(f),0)
            row=new
        cap(row,vert((s*(x-1),y-2,z-4),fore),'digit'+str(f))
# rolled neckerchief
scarf=[]
for k,(z,rx,ry,h) in enumerate([(362,116,107,.0),(362,127,118,.05),(372,132,123,.14),(383,126,120,.27),(392,130,121,.46),(403,124,116,.66),(402,108,98,.76)]):
    row=[]
    for i,t in enumerate(angles(32)):
        fold=sin(2*t+.7*k)*2+sin(4*t+.5*k)*1.3
        row.append(vert(((rx+fold)*sin(t),-(ry+fold)*cos(t),z+3*sin(t+.2)+3*sin(3*t+.52*k)),{'chest':1-h,'head':h},(t,k,fold)))
    scarf.append(row)
bridge(body[-1],scarf[0],'body',8)
seam([body[-1][24],scarf[0][24]])
kh=(0,3,1,5)
grid(scarf,'scarf',[kh],16)
# polar frame of the tilted sailor hat
def mill(x,y,z):
    u,v=-.5,.145
    yy=y*cos(u)-z*sin(u)
    zz=y*sin(u)+z*cos(u)
    return np.array([15+x*cos(v)+zz*sin(v),67+yy,662-x*sin(v)+zz*cos(v)])
# head: arched forehead and fuller cheeks
hr=[]
profile=[(408,105,94,96),(417,126,116,115),(426,155,144,144),(446,176,163,159),(467,192,177,172),(492,202,186,181),(518,207,189,186),(540,207,188,187),(564,203,182,186),(586,196,174,182),(606,187,165,176),(625,176,154,166),(647,160,139,151),(669,143,119,134),(689,123,89,113),(706,102,66,95)]
def depth(x,z):
    rx,f,b=[np.interp(z,[p[0] for p in profile],[p[n] for p in profile]) for n in (1,2,3)]
    return -f*sqrt(max(.001,1-(x/rx)**2))-8*exp(-((abs(x)-91)/62)**2-((z-501)/34)**2)
def hangle(i):
    r=min(i,36-i)
    return copysign(1,18-i)*radians([0,7.6,15.1,23.1,31.5,40.4,51,64,77,90,101,112,123,133,143,153,162,171,180][r])
for j,(z,rx,fr,bk) in enumerate(profile):
    row=[]
    for i in range(36):
        t=hangle(i)
        x=rx*sin(t);y=-(fr if cos(t)>0 else bk)*cos(t)
        if cos(t)>.01:y=depth(x,z)
        # group the back and sides into the angled brim
        k=(j-5)/11 if j>=5 else 0
        pm=mill(123*sin(t),-109*cos(t),0)
        a=clamp((.96-cos(t))*.69)
        ang=2*pi*i/36
        r=np.array([x,y,z],float)
        if j>5:
            # Hermite interpolation from widest point into hat
            q=np.array([202*sin(t),-186*cos(t),492])
            tangent=np.array([30*sin(t),-22*cos(t),220])
            end=pm+np.array([0,0,0])
            v=pm-mill(193*sin(t),-190*cos(t),-55)
            m=q+(end-q)*smooth(k)+tangent*k*(1-k)**2-v*1.85*k*k*(1-k)
            r=r*(1-a)+m*a
            if j>=12:
                k2=(j-11)/5*(1-.86*a)
                r=(1-k2**2)*r+(pm-np.array([0,20,10])*(16-j)*.94)*k2**2
        row.append(vert(r,{'head':[.79,.91,.98,1][min(3,j)],'chest':[.21,.09,.02,0][min(3,j)]}))
    hr.append(row)
bridge(scarf[-1],hr[1],'chin',0)
bill=(-2,2,3,9)
eye=(2,6,6,11)
curl=(-2,2,12,15)
grid(hr,'head',[bill,eye,(-6,-2,6,11),curl,(0,36,0,1)],9)
seam([r[27] for r in hr])
# shaped bill around the open mouth. Half-profile entries from top centre to chin
br=rotate(rim(hr,bill)[::-1],9)
# original first bottom-left ... top right at #10, #12 top centre; forward from center to right
br=rotate(br,br.index(hr[9][0]))
def symmetric(a):
    return a+[(-x,y,z) for x,y,z in a[-2:0:-1]]
# perimeter 20. knots along cheek
boundary=[(0,593),(24,587),(37,569),(49,545),(59,525),(55,503),(45,480),(33,459),(22,449),(11,443),(0,441)]
for i,(x,_,z) in zip(br,symmetric([(x,0,z) for x,z in boundary])):
    V[i]=np.array((x,depth(x,z)-2,z))
# top wedge, corners, curved bottom lip and tongue hollow
rings=[
[(0,-194,584),(19,-195,578),(32,-196,562),(41,-199,541),(53,-199,524),(46,-201,512),(39,-197,490),(32,-195,474),(22,-195,460),(12,-195,453),(0,-194,451)],
[(0,-220,575),(18,-217,569),(30,-214,555),(40,-212,538),(49,-209,521),(42,-208,514),(36,-207,493),(29,-213,476),(21,-221,463),(11,-227,457),(0,-229,455)],
[(0,-253,563),(15,-246,558),(27,-237,547),(37,-227,534),(45,-214,519),(41,-205,509),(35,-211,492),(27,-224,475),(19,-237,469),(10,-243,464),(0,-242,463)],
[(0,-271,539),(15,-263,538),(28,-248,535),(36,-232,529),(44,-215,518),(38,-214,513),(32,-218,498),(25,-230,483),(18,-239,475),(9,-246,470),(0,-244,471)],
[(0,-278,509),(16,-267,517),(28,-246,514),(37,-229,515),(42,-216,519),(37,-206,516),(30,-208,500),(24,-215,490),(17,-224,481),(9,-232,477),(0,-235,476)],
[(0,-266,521),(15,-247,520),(26,-235,520),(34,-219,519),(37,-207,521),(33,-199,516),(28,-199,503),(22,-201,494),(15,-204,488),(8,-206,484),(0,-207,482)],
[(0,-204,530),(10,-203,531),(17,-202,532),(25,-201,529),(30,-198,525),(27,-194,517),(24,-191,506),(16,-192,502),(11,-193,499),(6,-193,498),(0,-193,497)]]
for k,half in enumerate(rings):
    nr=[vert(p,'head',(k,i if i<=10 else 20-i,0)) for i,p in enumerate(symmetric(half))]
    bridge(br,nr,['cere','cere','bill','bill','lip','inside','inside'][k])
    br=nr
cap(br,vert((0,-181,514),'head',(7,6,0)),'inside')
# concentric almond socket and convex eye
for s in [1,-1]:
    edge=rim(hr,eye if s>0 else (-6,-2,6,11))
    if s<0:edge=edge[::-1]
    edge=rotate(edge,edge.index(hr[6][4*s]))
    for k,(rx,rz,dy) in enumerate([(42,43,1),(36,37,4),(27,27,9),(15,15,13)]):
        rr=[]
        for t in angles(12 if k==3 else 18):
            x=(92+rx*sin(t)*(1+.08*cos(t)))*s
            z=565-rz*cos(t)+1.8*sin(t)
            rr.append(vert((x,depth(x,z)-dy,z)))
        bridge(edge,rr,'head')
        edge=rr
    cap(edge,vert((s*92,depth(92,565)-14,565)),'head')
# crest. Off-centre, tapering, swept to one side
row=rim(hr,curl)
row=rotate(row,2)
for k,(x,y,z,w,d,ang) in enumerate([(-8,-126,682,49,28,.12),(2,-150,674,44,22,.49),(12,-164,659,34,18,.86),(9,-172,644,24,15,1.17),(-8,-173,636,13,11,1.5)]):
    nr=[]
    for t in angles(10):
        xx=w*sin(t)*(1-.1*sin(3*t));dd=d*cos(t)*(1+.1*sin(4*t))
        nr.append(vert((x+xx,y+dd*sin(ang),z-dd*cos(ang)+(.14-.48*(k==4))*xx),'head',(sin(t),cos(t),k)))
    bridge(row,nr,'curl',5)
    row=nr
cap(row,vert((-26,-174,637),'head',(-.8,0,5)),'curl')
# Hat roll, pleated crown and pom
row=hr[-1]
for k,(width,depth_,z,rib) in enumerate([(123,109,0,0),(129,114,8,0),(130,115,28,0),(151,139,34,2),(161,149,55,5),(151,139,79,6),(120,112,97,4),(76,69,110,3),(32,30,115,1)]):
    nr=[]
    for i,t in enumerate(angles(18 if k==8 else 36)):
        a=hangle(i)+(t-hangle(i) if i<=18 else t-2*pi-hangle(i))*min(1,k/3)
        if k==8:a=t
        l=cos(9*a+.4+k*.2)
        p=mill((width+rib*l)*sin(a),-(depth_+rib*l)*cos(a),z+rib*.55*l)
        nr.append(vert(p,'head',(sin(a),-cos(a),k)))
    bridge(row,nr,'skull' if k==0 else 'band' if k<3 else 'roll' if k<5 else 'hat',18 if k<5 else None)
    row=nr
for k,(radius,z) in enumerate([(42,139),(36,162),(19,178)]):
    nr=[vert(mill(sin(t)*radius,-cos(t)*radius,z),'head',(sin(t)*radius,-cos(t)*radius,z)) for t in angles(12)]
    bridge(row,nr,'pom',0 if k<2 else None)
    row=nr
cap(row,vert(mill(0,0,182),'head',(0,0,182)),'pom')
def count():
    print(len(V),len({i for f in F for i in f}),sum(len(f)-2 for f in F),Counter(P))
if __name__=='__main__':count()
# twist of scarf and single pennant
row=rotate(rim(scarf,kh),1)
for k,(x,y,z,w,h) in enumerate([(33,-132,379,36,27),(35,-150,378,35,28),(37,-164,377,25,21)]):
    nr=[]
    for t in angles(12):
        r=t-.18
        nr.append(vert((x+w*sin(r),y+3*sin(2*r-.7),z-h*cos(r)+6*sin(r)),{'chest':.71,'head':.29},(sin(r),cos(r),k)))
    bridge(row,nr,'knot',7)
    if k==0:krows=[row]
    krows.append(nr)
    row=nr
cap(row,vert((37,-172,376),{'chest':.71,'head':.29},(0,0,3)),'knot')
# replace two rows on the underside of the knot
F0=len(F)
for i in range(F0-1,F0-37,-1):
    if F[i][0] in krows[1][-1:]+krows[1][:2] and P[i]=='knot':
        F.pop(i);P.pop(i)
row=rim(krows,(-1,2,1,2))
row=rotate(row,2)
# along increasing t: towards right then up, then front
for k,(x,y,z,w,d) in enumerate([(51,-151,342,16,11),(74,-163,326,26,15),(90,-168,312,30,16),(109,-160,298,25,13),(126,-150,280,15,10)]):
    nr=[]
    for t in angles(10):
        q=t-.35
        b=sin(q);h=cos(q)
        nr.append(vert((x+w*b*.76,y+d*h+3*cos(3*q)+6*b,z+w*b*.69),{'chest':1-.16*max(0,1-k*.4),'head':.16*max(0,1-k*.4)},(b,h,k)))
    bridge(row,nr,'pennant',0)
    row=nr
cap(row,vert((137,-136,260),'chest',(0,0,5)),'pennant')
# rear tie - use the waist opening for the cinch, short scalloped ends
row=rim(body,bh)
krows=[row]
for x,y,z in [(21,159,18),(16,180,17)]:
    nr=[vert((x*c,y,227+z*b),torso(227),(c,b,0)) for c,b in [(1,-.75),(0,-1),(-1,-.75),(-1,.75),(0,1),(1,.75)]]
    bridge(row,nr,'bow',0,skip=[2,5] if y==159 else [])
    row=nr;krows.append(row)
cap(row,vert((0,187,227),torso(227)),'bow')
for s,e in [(-1,2),(1,5)]:
    row=rim(krows,(e,e+1,0,1)) if s<0 else [krows[0][0],krows[0][5],krows[1][5],krows[1][0]]
    for k,(x,y,z,w,h) in enumerate([(37,166,228,11,16),(55,166,231,16,23),(70,161,233,15,25),(79,158,232,11,18)]):
        nr=[]
        for t in angles(8):
            tt=t-.78
            nr.append(vert((x*s,y-w*cos(tt),z+h*sin(tt)),torso(227),(k,sin(tt),cos(tt))))
        bridge(row,nr,'ribbon',0);row=nr
    cap(row,vert((83*s,156,232),torso(227),(4,0,0)),'ribbon')
# simplify rear rows and crowded loops around corners of the bill
def redirect(r):
    global F,P,seams
    def m(i):return r.get(i,i)
    fs=[];ps=[]
    for f,p in zip(F,P):
        ff=list(dict.fromkeys(map(m,f)))
        if len(ff)>2:fs.append(ff);ps.append(p)
    F[:]=fs;P[:]=ps
    seams={tuple(sorted((m(i),m(j)))) for i,j in seams if m(i)!=m(j)}
collapse={hr[j][i]:hr[j-1][i] for j in [2,6,8,10,12,14] for i in range(7,30)}
for i,x in enumerate(V):
    if min(abs(x[0]-44),abs(x[0]+44))<2 and -217<x[1]<-210 and x[2]==518:
        for j,y in enumerate(V):
            if i!=j and np.linalg.norm(x-y)<3:collapse[j]=i
redirect(collapse)
# local relaxation along changes of direction and webs
def relax():
    adj={};tag={}
    for f,p in zip(F,P):
        for i,j in zip(f,f[1:]+f[:1]):
            adj.setdefault(i,set()).add(j);adj.setdefault(j,set()).add(i)
            tag.setdefault(i,set()).add(p)
    for n in range(3):
        vc=V.copy()
        for i,near in adj.items():
            tags=tag[i];x,y,z=vc[i]
            a=0.
            if tags&{'arm','thumb'}:a=.29 if z>270 else .18
            if tags&{'digit0','digit1','digit2'} and z>124:a=.205
            if tags&{'leg','feet','sole'} and z>0:a=.2 if z>36 else .105
            if tags&{'cere','bill','lip','inside'}:a=.205 if abs(x)<32 else .265
            if tags&{'pennant','knot'}:a=.21
            if tags&{'curl'}:a=.155
            if tags&{'bow','ribbon'}:a=.125
            if tags=={'head'} and z<468:a=.095
            if tags=={'body'} and z>333:a=.19
            if a:V[i]=vc[i]+a*(np.mean([vc[o] for o in near],axis=0)-vc[i])
relax()
# skinning refinements
tags=[set()for v in V]
for f,p in zip(F,P):
    for i in f:tags[i].add(p)
for i,(x,y,z) in enumerate(V):
    s=1 if x>0 else -1
    side='R' if x>0 else 'L'
    if tags[i]&{'arm','thumb','digit0','digit1','digit2'}:
        q=smooth((370-z)/135)
        V[i][1]-=q*34
        V[i][0]+=s*(smooth((218-z)/56)*smooth((215-abs(x))/50)*19-smooth((abs(x)-221)/50)*3)
        V[i][1]-=smooth((206-z)/60)*smooth((y+58)/45)*20
        # smooth chest, deltoid and elbow rolls
        t=np.interp(z,[90,139,182,215,242,270,295,319,341,375],[0,.05,.16,.24,.325,.395,.465,.44,.335,.17])
        t+=.0031*(200-abs(x))*smooth((z-172)/68)*smooth((365-z)/38)
        W[i]=mixweights(W[i],{'chest':1},t)
        
    if tags[i]&{'body','leg'} and z<175 and abs(x)<180 and not 'tail' in tags[i]:
        sgn=max(0,min(1,.5+x/131))
        a=smooth((155-z)/95)
        w=max(W[i].get('leg'+side,0),a*(.28+.72*smooth(abs(x)/37)))
        W[i]=mixweights(torso(z),{'legR':sgn,'legL':1-sgn},w)
for i,(x,y,z) in enumerate(V):
    if 'feet' in tags[i] or 'sole' in tags[i]:
        # splayed toes, feathered heel and raised toe tips
        a=abs(x)-85
        V[i][1]+=a*.23*smooth((62-z)/36)
        V[i][0]-=copysign(.14*(y+32)*smooth((62-z)/36),x)
        V[i][2]+=smooth((-y-78)/32)*smooth((15-z)/10)*2.8
        if y>10:V[i][1]-=smooth((18-z)/14)*10
    if 'head' in tags[i] and len(tags[i])==1 and z>430:
        # soften silhouette at the nape
        if y>10:V[i][1]-=smooth((y-10)/120)*exp(-((z-516)/53)**2)*6
    if 'body' in tags[i] and 'arm' in tags[i] and z>333:
        V[i][0]*=1.03
# regularise close-spaced curves
def spacing():
    edges={tuple(sorted((a,b))) for f in F for a,b in zip(f,f[1:]+f[:1])}
    for _ in range(16):
        for i,j in sorted(edges):
            d=V[j]-V[i]
            l=np.linalg.norm(d)
            if l<5.90:
                offset=d*(5.91-l)*.44/l
                V[i]-=offset;V[j]+=offset
spacing()
for i,(x,y,z) in enumerate(V):
    s=1 if x>0 else -1
    if tags[i]&{'digit0','digit1','digit2','thumb','arm'} and z<216:
        # fan the fingers, round the thumb pad
        a=smooth((182-z)/80)
        V[i][0]+=s*a*((y+94)*.205-3)
        if 'digit1' in tags[i]:
            V[i][2]-=a*7
        if 'thumb' in tags[i]:
            V[i][0]+=s*2
    if tags[i]&{'feet','sole'}:
        # give the rounded heel and the toe pads a rocker
        px=abs(x)-85
        w=smooth((29-z)/23)
        V[i][0]-=s*w*px*.105
        V[i][1]-=w*max(0,y+11)*.16
        V[i][2]+=w*(smooth((y-8)/24)*4+smooth((abs(px)-44)/28)*4)
        if y<-70:
            V[i][2]+=6*exp(-((z-39)/14)**2)*exp(-((y+90)/24)**2)
    if tags[i]&{'curl'} and z<669 and y<-150:
        V[i][1]+=smooth((675-z)/40)*9
        V[i][2]-=smooth((675-z)/44)*4
    if tags[i]&{'head'} and len(tags[i])==1 and y<-90 and z<614:
        # soften the transition into the bill
        V[i][1]-=smooth((107-abs(x))/60)*exp(-((z-490)/67)**2)*3
    if 'arm' in tags[i] and 'body' not in tags[i]:
        V[i][0]+=s*exp(-((z-337)/20)**2)*exp(-((abs(x)-176)/17)**2)*7
        V[i][2]+=exp(-((z-327)/25)**2)*exp(-((abs(x)-174)/24)**2)*4
    if 'skull' in tags[i] and 'head' in tags[i]:
        V[i][2]-=smooth((x-90)/40)*5
    if tags[i]&{'bill','cere','lip','inside'} and y<-214:
        V[i][2]+=smooth((z-517)/26)*exp(-((y+250)/21)**2)*7
spacing()
# bevel the lip corners
for i,(x,y,z) in enumerate(V):
    if tags[i]=={'lip','bill'} and abs(x)>36:
        V[i][0]-=copysign(1.7,x)
        V[i][1]-=1.9
    if 'curl' in tags[i] and z<646:
        if A[i][2]==4:
            V[i][2]-=2.7
            V[i][1]-=2.7
        if A[i][2]==5:
            V[i][2]-=2.5
            V[i][0]-=4
    if 'body' in tags[i] and abs(x)>120 and z>340:
        V[i][2]+=2
    if 'arm' in tags[i] and abs(x)>148 and z>322:
        V[i][2]+=4*exp(-((abs(x)-161)/25)**2)
    # dimples at foot webbing
    if 'feet' in tags[i] and y<-53:
        u,w,h=A[i]
        gap=max(exp(-((u+15)/6.5)**2),exp(-((u-40)/6.5)**2))
        V[i][1]+=gap*6
        V[i][2]-=gap*4*min(1,z/18)
spacing()
for i,(x,y,z) in enumerate(V):
    if 'curl' in tags[i] and A[i][2]==5:
        V[i]=np.array([-28.,-166.,624.])
    if tags[i]=={'arm'} and z>308:
        a=exp(-((abs(x)-173)/24)**2)*smooth((z-310)/37)
        V[i][2]-=a*8
        V[i][0]-=copysign(a*6,x)

