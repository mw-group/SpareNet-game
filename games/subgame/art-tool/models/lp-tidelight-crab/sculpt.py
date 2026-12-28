"""Hand-built ring topology. Coordinates in the original armature's bind space."""
from math import sin,cos,pi,radians
import numpy as np
from mathutils import Vector
from collections import Counter
tau=2*pi
xyz=[]; weights=[]; faces=[]; uv=[]; tags=[]; fields=[]


def vert(p,w=None):
    xyz.append(tuple(p))
    weights.append(w or {'body':1.})
    return len(xyz)-1


def blend(bone,v):
    return {bone:v,'body':1-v} if v<1 else {bone:1}


def poly(tag,ids,coords,pars=None):
    if len(ids)>3:
        # Use the shorter diagonal in a twisted quad
        a,b,c,d=[Vector(xyz[i]) for i in ids]
        seq=[[0,1,2],[0,2,3]] if (a-c).length<=(b-d).length else [[0,1,3],[1,2,3]]
        for s in seq:
            poly(tag,[ids[i] for i in s],[coords[i] for i in s],None if pars is None else [pars[i] for i in s])
    else:
        tags.append(tag)
        faces.append(tuple(ids)); uv.append(coords); fields.append(pars or coords)
# Join two parametric loops, interpolating extra or fewer sides without poles


def links(n,m):
    a=b=0
    while a<n or b<m:
        olda,oldb=a,b
        if n==1: b+=1
        elif m==1: a+=1
        else:
            d=(a+1)/n-(b+1)/m
            if d<.5/max(n,m)-1e-8:a+=1
            if d>-.5/max(n,m)+1e-8:b+=1
        q=[(0,olda)]
        if a!=olda:q.append((0,a))
        if b!=oldb:q.append((1,b))
        q.append((1,oldb))
        yield q
        if (n==1 and b>=m) or (m==1 and a>=n):break


def tube(name,rings,ts,box,widths=None,seam=0):
    x,y,w,h=box
    for j in range(len(rings)-1):
        n,m=map(len,rings[j:j+2])
        for inds in links(n,m):
            ids=[]; us=[]; ps=[]
            for k,i in inds:
                r=rings[j+k]
                idx=i/len(r)
                ids.append(r[(i+round(seam*len(r)))%len(r)])
                if len(r)==1: idx=.5
                s=ts[j+k]
                span=1 if widths is None else widths[j+k]
                us.append((x+w*(.5+span*(idx-.5)),y+h*s))
                ps.append((idx+seam,s))
            poly(name,ids,us,ps)

# Dome, scalloped outer lip, lower carapace and abdomen
deg=[0,9,18,28,38,48,57,68,79,90,101,112,123,136,150,165,180]
deg=deg+[360-a for a in deg[-2:0:-1]]
shell=[[vert((0,.008,.786))]]
# normalized profile and height
for j,(r,z,N) in enumerate([(.29,.76,16),(.63,.687,16),(.935,.563,32),(1,.519,32),(.902,.468,32),(.85,.326,32),(.675,.19,32),(.42,.122,8)]):
    row=[]
    for k in range(N):
        i=k*32//N
        a=radians(deg[i]); f=cos(a);side=sin(a)
        scallop=cos(pi*i)
        dz=([0,.023,.066,.063,.033,.014,0,0][j])*f
        dz-=scallop*[0,.002,.015,.022,.013,0,0,0][j]
        rr=r+scallop*[0,0,.014,.022,.004,0,0,0][j]
        x=.653*rr*side
        y=.466*rr*f
        if j in (4,5,6):
            y+=f*[.006,.046,.051][j-4]
            x+=side*[0,.015,.04][j-4]
        if j==6: y*=1.12
        row.append(vert((x,y,z+dz)))
    shell.append(row)
shell.append([vert((0,0,.092))])


def ix(j,i):return shell[j][(i*len(shell[j])//32)%len(shell[j])]
levels=[0,.208,.445,.717,.852,1]


def topuv(j,i):
    a=radians(deg[i%32])
    f=levels[j]
    t=1+.18*(sin(2*a)**2)*f
    return (272+262*f*sin(a)*t,212-202*f*cos(a)*t)


def signed(i):return (i+16)%32-16
for j in range(9):
    n,m=map(len,shell[j:j+2])
    for q in links(n,m):
        corners=[(j+k,i*32//len(shell[j+k])) for k,i in q]
        lo=min(i for k,i in corners if k not in [0,9]);hi=max(i for k,i in corners if k not in [0,9])
        angle=abs(signed((lo+hi)*.5))
        if j==1 and 0<angle<4: continue
        if j==5 and 5<angle<8: continue
        if j==6 and 6<angle<12: continue
        co=[]; par=[]
        for k,i in corners:
            if j<=4:
                co.append(topuv(k,i)); par.append((sin(radians(deg[i%32]))*levels[k],cos(radians(deg[i%32]))*levels[k]))
            else:
                u= (i+16 if hi<=16 else i-16)/32 if k!=9 else .5
                v=[0,.282,.574,.823,1][k-5]
                co.append((9+1006*u,432+255*v));par.append((u,v))
        poly('dome' if j<=4 else 'belly',[ix(k,i) for k,i in corners],co,par)


def mirror(p,s):
    x,y,z=p
    return (x*s,y,z)


def eye(s,slot):
    # Shared vertices at the root of both stalks
    root=[ix(j,i*s) for j,i in [(2,2),(2,4),(1,4),(1,2),(1,0),(2,0)]]
    # adjust inner hole: two three-sided notches in the crown meet on centreline
    for i in root:
        weights[i]=blend('eyes',.047)
    stalk=[]; ball=[]
    for j,(cx,cy,cz,rx,ry,n,w) in enumerate([
        (.155,.194,.775,.061,.055,6,.20),(.178,.206,.863,.053,.052,6,.75),
        (.198,.214,.887,.098,.098,8,.94),(.205,.214,.948,.140,.138,10,1),
        (.207,.214,1.035,.143,.142,10,1),(.207,.215,1.112,.092,.091,8,1),
        ]):
        row=[]
        for i in range(n):
            a=tau*i/n+(.48 if j<2 else (.185 if j==5 else 0))
            dx=rx*sin(a);dy=ry*cos(a)
            p=(cx+dx,cy+dy,cz-(.20*dx if j<2 else 0))
            row.append(vert(mirror(p,s),blend('eyes',w)))
        if j<=1:stalk.append(row)
        if j>=1:ball.append(row)
    ball.append([vert(mirror((.207,.216,1.14211619),s),{'eyes':1})])
    tube('stalk'+str(slot),[root]+stalk,[0,.24,1],(749+139*slot,702,125,80),[1,.85,.7],.5)
    tube('eye'+str(slot),ball,[0,.105,.287,.515,.79,1],(8,702+163*slot,293,151),[.5,.78,.98,1,.80,.48],.5)
# Five-sided curved legs with a single flowing knee, tapered dactyl


def leg(s,slot,k):
    joint='legs'+('R' if s>0 else 'L')+str(k%2)
    i=6+2*k
    root=[ix(j,s*t) for j,t in [(6,i),(6,i+1),(6,i+2),(7,i+2),(7,i+1),(7,i)]]
    for a in root:
        d=weights[a]
        d[joint]=.085
        d['body']=1-sum(v for b,v in d.items() if b!='body')
    rings=[root]
    # the first tangent points out from the body, cross sections roll over the knee
    paths=[
        [(.554,.263,.226),(.658,.326,.246),(.745,.354,.214),(.813,.36,.151),(.869,.36,0)],
        [(.638,.002,.272),(.828,.002,.321),(.921,-.011,.28),(.993,-.022,.192),(1.044,-.046,.029)],
        [(.54,-.245,.26),(.717,-.31,.306),(.79,-.369,.27),(.853,-.432,.166),(.893,-.507,0)]]
    path=[Vector(p) for p in paths[k]]
    for q in range(4):
        direction=(path[q+1]-path[max(q-1,0)]).normalized()
        if q==1:direction.z=-.035;direction.normalize()
        side=Vector((-direction.y,direction.x,0)).normalized()
        up=direction.cross(side).normalized()
        rr=[.069,.084,.081,.062][q]*(.903 if k==0 else 1)
        row=[]
        for l in range(5):
            a=tau*(l-.82)/5
            p=path[q]+rr*(up*cos(a)-side*sin(a)*.98)
            row.append(vert(mirror(p,s),blend(joint,[.43,.88,1,1][q])))
        rings.append(row)
    rings.append([vert(mirror(path[-1],s),{joint:1})])
    if k==1:
        # Take some support from the adjacent walking bone at the distal end,
        # compensating for the roll of the body without changing the clips.
        for ring,w in zip(rings[1:],[.03,.099,.155,.223,.306]):
            for v in ring:
                weights[v][joint]-=w
                weights[v][joint[:-1]+'0']=w
    idx=slot*3+k
    tube('leg'+str(idx),rings,[0,.166,.414,.54,.715,1],(315+119*idx,797,105,218),[1,.9,1,.98,.81,.6],.5)


def claw(s,slot):
    joint='claw'+('R' if s>0 else 'L')
    # cross-sections of the whole crescent, placed at outside/inside contours
    rows=[
        (.638,.782,.677,.797,.039,6),
        (.669,.645,.762,.728,.102,8),
        (.788,.537,.829,.738,.144,8),
        (.968,.519,.871,.77,.176,8),
        (1.118,.619,.876,.832,.19,8),
        (1.185,.796,.868,.88,.18,8),
        (1.129,.964,.835,.906,.151,8),
        (.999,1.07,.806,.932,.123,8),
        (.836,1.107,.746,.957,.09,6),
        (.688,1.059,.682,.959,.051,6)]
    def cp(x,z,d=0):
        return mirror((x,.312+.36*(.94-x)+d+.071*(z-.707),z),s)
    def v(p):return vert(p,{joint:1})
    rr=[[v(cp(.642,.833))]]
    for j,(x,z,u,t,r,n) in enumerate(rows):
        row=[]
        for i in range(n):
            a=i*tau/n
            f=(1-cos(a))*.5
            X=x*(1-f)+u*f
            Z=z*(1-f)+t*f
            # asymmetric palm
            P=cp(X,Z,r*sin(a))
            row.append(v(P))
        rr.append(row)
    rr.append([v(cp(.62,.966))])
    start=len(faces)
    tube('claw'+str(slot),rr,[0,.041,.151,.253,.392,.53,.653,.769,.863,.933,.979,1],(550+239*slot,9,225,409),[.37,.44,.72,.9,1,1,.98,.9,.76,.61,.43,.32],.75)
    opening=set()
    for row in rr[3:5]:
        opening.update([row[0],row[1],row[-1]])
    for fi in reversed(range(start,len(faces))):
        if all(i in opening for i in faces[fi]):
            for l in (tags,uv,faces,fields):l.pop(fi)
    # Chela joins the forelimb on the underside
    end=[rr[3][1],rr[3][0],rr[3][-1],rr[4][-1],rr[4][0],rr[4][1]]
    root=[ix(j,i*s) for j,i in [(5,5),(5,6),(5,7),(5,8),(6,8),(6,7),(6,6),(6,5)]]
    for i in root:
        weights[i]=blend(joint,.072)
    arm=[root]
    for cx,cy,cz,rad,t,w in [(.636,.183,.416,.084,.08,.30),(.755,.242,.449,.094,.67,.78)]:
        ring=[]
        for i in range(6):
            a=(i-1)*tau/6
            p=(cx-rad*(cos(a)*sin(t)-sin(a)*.32),cy-rad*sin(a),cz+rad*cos(a)*cos(t))
            ring.append(vert(mirror(p,s),blend(joint,w)))
        arm.append(ring)
    arm.append(end)
    tube('arm'+str(slot),arm,[0,.34,.703,1],(315+217*slot,702,203,80),[1,.94,.83,.92],.5)
for slot,s in enumerate([1,-1]):
    eye(s,slot)
    claw(s,slot)
    for k in range(3):leg(s,slot,k)
print('cage',len(xyz),len(faces),Counter(tags))

# Round the arch over the shoulders and open out the crease at the nape.
for s in [1,-1]:
    for j,i,dx,dy,dz in [(1,4,.059,-.006,-.003),(1,6,.05,-.018,-.005),(1,8,.03,0,-.003),(1,2,.012,-.017,.002),(2,4,.012,.001,.003),
                        (5,6,.011,0,.015),(5,7,.015,0,.022),(5,8,.022,0,.024),
                        (6,6,.007,.003,-.006),(6,7,.014,.001,-.005)]:
        a=ix(j,i*s)
        xyz[a]=tuple(Vector(xyz[a])+Vector((s*dx,dy,dz)))
