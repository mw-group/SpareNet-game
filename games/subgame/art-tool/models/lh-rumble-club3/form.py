# Geometry in millimetres. Each loft shares its boundary loops with its neighbours.
import numpy as np
from math import *
P=[]; W=[]; F=[]; UV=[]; Regions=[]; Data=[]
def smooth(x,l,h):
    t=min(1,max(0,(x-l)/(h-l)))
    return t*t*(3-2*t)
def mix(a,b,t):
    if type(a)==str: a={a:1}
    if type(b)==str: b={b:1}
    return {k:v for k in set(a)|set(b) if (v:=a.get(k,0)*(1-t)+b.get(k,0)*t)>1e-6}
def v(p,w):
    P.append(tuple(p))
    W.append({w:1} if type(w)==str else w)
    return len(P)-1
def face(r,poly):
    idx,uv,d=zip(*poly)
    assert len(set(idx))==len(idx)
    F.append(idx);UV.append(uv);Regions.append(r);Data.append(d)
def join(r,a,b,skip=()):
    m=len(a)-1;n=len(b)-1
    i=j=0
    while i<m or j<n:
        di=(i+.5)/m;dj=(j+.5)/n
        x=[a[i]];ii=i;jj=j
        if di<=dj+1e-6 and i<m:
            i+=1;x.append(a[i])
        if dj<=di+1e-6 and j<n:
            j+=1;x.append(b[j])
        x.append(b[jj])
        if ii not in skip: face(r,x)
def line(ids,x,y,width,t,aux=0,closed=True):
    n=len(ids)-int(not closed)
    return [(ids[j%len(ids)],(x+width*j/n,y),(t,j/n,aux)) for j in range(n+1)]
def ang(j,n):return 2*pi*j/n
def mass(z):
    return mix(mix('hips','chest',smooth(z,418,762)),'head',smooth(z,834,1058))
def bell(t): return exp(-t*t)
def prof(a,r):
    return copysign(abs(a)**r,a)
def body():
    # A slightly dropped hem, short gathers on the flanks, camp collar and neck.
    global top,belt,torso
    torso=[]
    for i,(z,rx,ry,cy,dv) in enumerate([
        (542,230,180,-2,0),(540,247,196,-4,9),(552,247,203,-5,17),
        (584,240,206,-8,35),(616,231,204,-9,54),(641,216,196,-10,68),
        (688,208,186,-10,94),(735,202,178,-9,119),
        (796,207,170,-5,150),(856,224,155,-1,183),
        (906,223,139,2,207),(930,195,131,3,225),
        (949,164,126,4,240),(959,139,116,4,253),(963,130,111,3,270)]):
        row=[]
        for j in range(32):
            a=ang(j,32)
            X,Y=sin(a),-cos(a)
            side=abs(X)**3
            fold=side*(8*sin(5*a+.3+i*1.22)+3*cos(4*a-i))*bell((i-4)/2.1)
            h=z+(5*sin(a*3+.4)+6*X**2-5*cos(2*a))*bell(i/3)+fold*1.4
            r=fold*.74
            h+=side*([0]*10+[6,0,0,0,0])[i]
            if i in (10,11,12,13):
                h-=max(0,-Y)**6*[8,10,13,9][i-10]
            x=prof(X,.92)*(rx+r)
            if i==11:
                h-=3
            if i==12:
                h-=9
            if i==13:
                h-=7
            y=cy+prof(Y,.92)*(ry+r)
            w=mass(h)
            if i>=6 and i<=12:
                arm=smooth(abs(x),121,248)*bell((i-8)/3.0)
                w=mix(w,'armR' if x>0 else 'armL',arm*.60)
            row.append(v((x,y,h),w))
        torso.append(row)
        ids=row[8:]+row[:8]
        b=line(ids,8,704-dv,807,i)
        if i:
            skip=[29,30,31,0,1,2,13,14,15,16,17,18] if 8<=i<=11 else []
            join('shirt',last,b,skip)
        last=b
    top=torso[-1];belt=torso[0]
def head():
    # A curved lip line travels from one cheek dimple to the other.
    rings=[]
    for i,(z,rx,front,back,off,dv) in enumerate([
        (0,0,0,0,0,0),(975,163,156,140,0,19),(990,198,192,168,1,39),
        (1011,225,221,190,4,60),(1041,245,239,206,13,78),
        (1065,259,248,216,29,94),(1075,264,244,220,37,101),
        (1084,267,251,222,39,108),(1101,271,253,222,39,119),
        (1128,272,245,219,32,135),(1155,265,233,213,16,151),
        (1178,253,220,204,0,166)]):
        row=[]
        if i==0:row=top
        else:
            for j in range(40):
                a=ang(j,40)
                X,Y=sin(a),-cos(a)
                k=abs(atan2(X,-Y))
                smile=bell((k-.84)/.25)*.53+.53*min(1,(k/.84)**2)*smooth(k,1.7,.92)
                smile+=smooth(k,1.1,2.7)*.45
                d=bell((k-.79)/.099)*bell((i-6)/1.13)
                f=cos(a)**4 if Y<0 else 0
                x=X*(rx-6*d)
                y=Y*((front if Y<0 else back)+6*bell((k-.76)/.34)*bell((i-7)/2.4)-10*d+f*bell((i-9.5)/1.1)*7)
                h=z+off*smile+f*6*bell((i-10)/1.7)
                if i==11:h=z
                if k>2.6:h+=smooth(k,2.6,3.1)*[0,0,0,0,-9,-13,-15,-11,0,10,7,0][i]
                x*=1-.055*abs(X)**3
                if i<=3:
                    h+=abs(X)**3*[0,6,10,9][i]
                row.append(v((x,y,h),mass(h)))
        rings.append(row)
        n=len(row)
        b=line(row[n//2:]+row[:n//2],8,174-dv,1008,i)
        if i:join('face',last,b)
        last=b
    high=rings[-1]
    # left and right eye sockets meet along the bridge. Rear of the skull closes with a fan of transverse loops.
    bridge=[v((0,y,z),'head') for y,z in [(-177,1232),(-115,1277),(-48,1308),(22,1306)]]
    crest=[bridge[-1]]
    for k in range(1,9):
        t=k/8
        crest.append(v((215*prof(t,.92),22+23*t*t,1306-59*t**3),'head'))
    def vertex_pair(p):
        x,y,z=p
        return [v((x,y,z),'head'),v((-x,y,z),'head')]
    pair=[[crest[0]]*2]+[[id,v((-P[id][0],*P[id][1:]),'head')] for id in crest[1:]]
    pair.append(vertex_pair((240,24,1219)))
    pair.append([high[10],high[30]])
    for s in (1,-1):
        outer=[high[(s*j)%40] for j in range(11)]+[pr[s<0] for pr in pair[9::-1]]+bridge[-2::-1]
        cx=121;cy=-94;cz=1271
        # turret, raised lid, socket rim, then the convex golden cornea
        for i,(rad,depth,ruv) in enumerate([(0,0,120),(102,-6,98),(100,25,86),(92,51,77),
                            (82,65,69),(74,63,62),(70,55,58),(66,69,54),
                            (54,84,44),(34,95,28),(0,101,0)]):
            b=[]
            for j in range(24):
                a=ang(j-4,24)
                X,Z=sin(a),-cos(a)
                brow=smooth(Z,.25,1)
                u=rad*X
                t=rad*Z*(1-.11*max(0,-Z)*smooth(i,1,6))-.055*u
                dep=depth+(max(0,-Z)**2)*[0,48,27,10,5,3,3,3,2,0,0][i]+brow*bell((i-2.3)/1.5)*13
                x=cx+.963*u+.255*dep
                y=cy+.27*u-.963*dep
                z=cz+t+brow*[0,15,11.977485657,5,0,0,0,0,0,0,0][i]
                if i==1:
                    f=.175+.29*max(-Z,0)
                    x,y,z=np.array((x,y,z))*(1-f)+np.array(P[outer[j]])*(s,1,1)*f
                if i in (1,2,3):
                    z-=max(0,-X)**2*max(0,Z)*[0,27,25,10][i]
                if i==0:id=outer[j]
                elif i==10 and j:id=b[0][0]
                else:id=v((s*x,y,z),'head')
                rr=ruv*(1+((1/max(abs(X),abs(Z)))-1)*max(0,1-i*.45))
                b.append((id,(128+250*(s<0)+rr*X,304-rr*Z),(i,u,t)))
            if i:
                for j in range(24):
                    k=(j+1)%24
                    face('eye',[last[j],last[k],b[k]]+([b[j]] if i<10 else []))
            last=b
    for l in range(6):
        ids=[]
        for j in range(-10,11):
            k=abs(j)
            id=pair[k][j<0]
            back=high[20-j]
            if l==0 or k==10:ids.append(id);continue
            if l==5:ids.append(back);continue
            a=l*pi/10
            x0,y0,z0=P[id]
            x1,y1,z1=P[back]
            x=x0+(x1-x0)*(1-cos(a))
            y=y0+(y1-y0)*sin(a)
            z=z1+(z0-z1)*cos(a)
            ids.append(v((x,y,z),'head'))
        b=[(id,(658+15*j,184+21.6*l if abs(j)<10 else 238),(0,0,0)) for j,id in zip(range(-10,11),ids)]
        if l:
            for j in range(20):
                face('dome',[last[j],last[j+1]]+([b[j+1]] if j!=19 else [])+([b[j]] if j else []))
        last=b
def arm(s):
    name='R' if s>0 else 'L'
    opening=[torso[i][(s*j)%32] for j,i in ([(5,i) for i in range(9,12)]+[(j,11) for j in range(6,12)]+[(11,i) for i in range(10,6,-1)]+[(j,7) for j in range(10,4,-1)]+[(5,8)])]
    for i,(cx,cz,rx,ry,tilt,dv) in enumerate([(0,0,0,0,0,0),
            (233,840,98,103,.88,31),(254,812,94,99,.61,52),
            (281,764,84,91,.39,83),(293,734,88,95,.36,100),
            (297,724,86,94,.36,107),(298,721,74,80,.36,115),
            (296,729,57,61,.36,122)]):
        row=[]
        if not i:row=opening
        else:
            for j in range(16):
                a=ang(j,16);X=sin(a);Y=-cos(a)
                x=cx+rx*cos(tilt)*X
                z=cz+rx*sin(tilt)*X
                if i==1:
                    z+=-1*max(0,X)**2-27*max(0,-X)**2
                    x-=12*max(0,X)**2
                if i==2:z-=17*max(0,-X)**2
                k=max(0,-X)**2
                x+=k*([0,221,235,249,255,258,266,273][i]-(cx-rx*cos(tilt)))
                z+=k*([0,729,724,710,700,691,684,680][i]-(cz-rx*sin(tilt)-[0,27,17,0,0,0,0,0][i]))
                if i in (1,2): z+=9*(1-max(0,X)**4)*max(0,X)
                y=ry*Y
                w=mix('chest','arm'+name, min(1, [0,.68,.91,1,1,1,1,1][i]-.08*max(0,X)*(i<3)-[0,.17,.23,.11,.05,0,0,0][i]*max(0,-X)))
                w=mix(w,'fore'+name,[0,0,0,.085,.22,.25,.25,.25][i])
                row.append(v((x*s,y,z),w))
        b=line(row,508 if s>0 else 718,(302 if s>0 else 716)+dv,307 if s>0 else 298,i)
        if i:join('sleeve',last,b)
        last=b
    cuff=row
    rows=[]
    for i,(cx,cz,rx,ry,dv) in enumerate([(0,0,0,0,0),(308,671,50,53,23),(316,637,51,57,48),
              (323,606,53,57,78),(329,559,50,56,112),(335,512,45,47,148),(341,475,40,42,171),
              (347,452,45,51,190),(353,428,49,63,210),(356,405,44,65,232),(357,388,33,63,256)]):
        if i==0:row=cuff
        else:
            row=[]
            for j in range(12):
                a=ang(j,12);X=sin(a);Y=-cos(a)
                x=cx+rx*prof(X,.80 if i>7 else 1)
                if i in (1,2):x+=max(0,-X)**2*[0,7,1.8][i]
                y=ry*prof(Y,.86 if i>7 else 1)-max(i-6,0)*1.7
                z=cz+X*max(0,17-3*i)
                if i==10:
                    if j in [2,4,8,10]:z+=5
                    z+=6*abs(Y)
                w=mix(mix('arm'+name,'fore'+name,[0,.40,.55,.74,.91,.994,1,1,1,1,1][i]),'hand'+name,smooth(cz,560,382))
                row.append(v((x*s,y,z),w))
        b=line(row,825,184+266*(s<0)+dv,191,i)
        if i: join('arm',last,b,[9,10] if i==9 else [])
        last=b
        rows.append(row)
    # webbing divides the palm into three fingers, each with a gently curled pad
    for f in range(4):
        if f==3:
            root=[rows[8][j] for j in [9,10,11]]+[rows[9][j] for j in [11,10,9]]
            path=[(306,-59,415,19,-1.10),(294,-72,404,17,-.88),(284,-82,392,22,-.68),(278,-89,379,19,-.51),(275,-93,369,0,-.36)]
        else:
            root=[row[j] for j in [(10,11,0,1,2),(2,3,4,8,9,10),(4,5,6,7,8)][f]]
            y=[-54,-7,40][f]
            a=[4,0,8][f]
            path=[
                [(360,y,379,17,.15),(359,y-1,361,16,-.22),(348,y-3,348,21,-.79),(335,y-5,343,18,-1.24),(324,y-6,341,0,-1.43)],
                [(359,y,376,18,.01),(354,y,357,16,-.51),(340,y,347,22,-1.10),(324,y,345,18,-1.45),(314,y,347,0,-1.74)],
                [(357,y,384,17,-.04),(350,y+1,365,15,-.55),(335,y+1,358,21,-1.28),(320,y+1,360,17,-1.78),(310,y,364,0,-2.06)]
            ][f]
        x0=718+f*77; y0=848+89*(s<0)
        last=line(root,x0,y0,67,0,f)
        for l,(cx,cy,cz,r,bend) in enumerate(path,1):
            n=[0,6,6,8,7,7][l]
            if r:
                loop=[]
                for j in range(n):
                    a=ang(j,n)+[-pi*.7,0,pi*.67,-pi*.5][f]
                    X,Y=sin(a),-cos(a)
                    if f==3:
                        # thumb rotates at its base, the web is continuous with the palm
                        X,Y=-cos(a),-sin(a)
                    x=cx+r*X*cos(bend)
                    z=cz+r*X*sin(bend)
                    yy=cy+r*Y
                    if f==3:
                        ph=ang(j,n)-pi/3
                        U=sin(ph);V=cos(ph)
                        x=cx+r*(.72*U-.75*cos(bend)*V)
                        yy=cy+r*(-.72*U-.66*cos(bend)*V)
                        z=cz-r*sin(bend)*V
                    loop.append(v((x*s,yy,z),'hand'+name))
                b=line(loop,x0,y0+l*16,67,l,f)
                join('finger',last,b)
            else:
                id=v((cx*s,cy,cz),'hand'+name)
                for j in range(n):
                    face('finger',[last[j],last[j+1],(id,(x0+67*(j+.5)/n,y0+79),(l,(j+.5)/n,f))])
            last=b

def pants():
    hips=[belt]
    for i,(z,rx,ry,cy) in enumerate([(505,236,183,3),(466,234,172,5),(431,228,137,6)]):
        row=[]
        for j in range(32):
            a=ang(j,32);X=sin(a);Y=-cos(a)
            x=prof(X,.85)*rx
            y=prof(Y,.95)*ry+cy
            # lift the inseam to make a saddle
            h=z- (i==2)*(1-abs(X))**4*12
            w=mix(mass(h),'legR' if x>0 else 'legL',smooth(h,566,331)*smooth(abs(x),0,108))
            row.append(v((x,y,h),w))
        hips.append(row)
    mid=v((0,4,383),'hips')
    for s in (1,-1):
        name='R' if s>0 else 'L'
        x0=8+355*(s<0)
        for i,(row,t) in enumerate(zip(hips,[0,16,30,43])):
            ids=[row[(s*j)%32] for j in range(17)]
            b=line(ids,x0+20,714+t,305,i,closed=False)
            if i:join('pants',last,b)
            last=b
        last=[(mid,(x0,767),(3.5,-1/16,0))]+last+[(mid,(x0+345,767),(3.5,17/16,0))]
        for i,(cx,z,rx,ry,cy,tilt,dv) in enumerate([
            (116,375,108,119,2,-4,68),(120,319,98,102,1,-1,88),
            (124,275,91,90,-1,9,105),(124,254,90,89,-1,13,115),
            (125,232,92,95,0,12,125),(126,207,87,86,1,1,137),
            (127,171,83,82,2,-4,154),(127,163,94,90,2,-4,160),
            (127,151,96,92,2,-3,167),(128,125,95,90,2,-2,181),
            (128,116,90,85,2,-1,187),(128,117,61,61,2,0,196)]):
            row=[]
            for j in range(16):
                a=ang(j-4,16)
                X=sin(a);Y=-cos(a)
                x=cx+rx*prof(X,.95)
                y=cy+ry*prof(Y,.98)
                h=z+tilt*(sin(3*a+.7)-.45*Y)
                if i==0:h-=max(0,-X)**4*11
                w=mix(mix('leg'+name,'shin'+name,smooth(h,367,146)),'hips',smooth(h,274,530)*(.65+.35*smooth(x,118,0)))
                row.append(v((s*x,y,h),w))
            b=line(row,x0,714+dv,345,i+4)
            join('pants',last,b)
            last=b
        shoes(s,row,x0,name)
def shoes(s,ankle,x0,name):
    # From the sock, over the laced vamp, down to the welt and sole
    for i,(rx,ry,cy,z,pitch,dv) in enumerate([(0,0,0,0,0,0),
        (65,71,0,96,5,9),(78,96,-7,91,3,18),
        (84,121,-31,77,1,32),(89,145,-51,59,-6,50),
        (91,151,-54,41,-2,63),(91,152,-55,28,-1,71),
        (95,155,-55,20,0,76),(95,155,-55,10,0,82),
        (92,152,-55,0,0,88)]):
        if not i:row=ankle
        else:
            row=[]
            for j in range(16):
                a=ang(j-4,16)
                X,Y=sin(a),-cos(a)
                y=cy+ry*prof(Y,.78)
                x=128+rx*prof(X,.84)*(1+Y*(-.062))-y*.077
                h=z-Y*pitch
                if i==2:h+=7*max(0,-Y)**4
                if i>=6:h+=max(0,-Y)**6*4
                row.append(v((s*x,y,h),'shin'+name))
        b=line(row,x0,920+dv,345,i)
        if i:join('shoe',last,b)
        last=b
    id=v((130*s,-53,0),'shin'+name)
    for j in range(16):
        face('shoe',[last[j],last[j+1],(id,(x0+345*(j+.5)/16,1016),(10,0,0))])
def build():
    body();head();arm(1);arm(-1);pants()
    relax();crown();smooth_weights();spacing()
    # Discard the unused grid points inside the shoulder openings.
    used=sorted(set(k for face in F for k in face))
    remap={k:i for i,k in enumerate(used)}
    P[:]=[P[k] for k in used]
    W[:]=[W[k] for k in used]
    F[:]=[tuple(remap[k] for k in ids) for ids in F]
    print('Counts',len(P),sum(len(f)-2 for f in F))
    from collections import Counter
    print(Counter(r for r,f in zip(Regions,F) for _ in range(len(f)-2)))
    print('Min, max',np.min(P,axis=0),np.max(P,axis=0))
    edges=Counter(tuple(sorted((a,b))) for f in F for a,b in zip(f,f[1:]+f[:1]))
    print('topology',Counter(edges.values()))
    assert all(n==2 for n in edges.values())
def relax():
    near=[set() for _ in P]
    fac=[0]*len(P)
    for r,f,d in zip(Regions,F,Data):
        for k,l in zip(f,f[1:]+f[:1]):
            near[k].add(l);near[l].add(k)
        for k,attr in zip(f,d):
            i=attr[0]
            a=0
            if r=='sleeve' and i<4:a=[.35,.45,.36,.11][i]*smooth(P[k][2],745,823)
            if r=='dome':a=.22
            if r=='eye' and i<3:a=[.33,.34,.19][i]
            if r=='face' and i in (0,1,2):a=.12
            if r=='pants' and 2<=i<=5:a=.27
            if r=='finger' and i<4:a=.16 if i==0 else .075
            if r=='arm' and i>6:a=.14
            if r=='sleeve' and i==1 and P[k][2]>875:a=.54
            if r=='arm' and i in (1,2,3):a=.12
            fac[k]=max(fac[k],a)
    for it in range(2):
        q=np.array(P)
        for j,t in enumerate(fac):
            if t and q[j,2]<1369:
                P[j]=tuple(q[j]+t*(q[list(near[j])].mean(0)-q[j]))
def crown():
    # Five raised markings are inset in the existing skin
    for group,index in [('dome',658+15*j) for j in (-6,-2,2,6)]+[('face',8)]:
        if group=='dome':
            center=next(k for f,uv,r in zip(F,UV,Regions) if r==group for k,(u,w) in zip(f,uv) if u==index and abs(w-248.8)<.1)
        else:
            center=next(k for f,uv,r,d in zip(F,UV,Regions,Data) if r==group for k,(u,w),q in zip(f,uv,d) if u==index and q[0]==8)
        around={};values={};kill=[]
        for n,(f,r,uv,d) in enumerate(zip(F,Regions,UV,Data)):
            if center not in f:continue
            kill.append(n)
            for k,t in enumerate(f):
                l=f[(k+1)%4]
                if center not in (t,l):around[t]=l
                u,w=uv[k]
                if group=='face' and u<500:u+=1008
                values[t]=np.array([u,w,*d[k]])
        for n in kill[::-1]:
            for arr in [F,Regions,UV,Data]:arr.pop(n)
        q=[next(iter(around))]
        for _ in range(7):q.append(around[q[-1]])
        a=np.array([P[t] for t in q]);origin=np.array(P[center])
        normal=np.cross(a[2]-a[6],a[4]-a[0])
        normal/=np.linalg.norm(normal)
        if normal[1]<0:normal*=-1
        last=q
        for i,(radius,height) in enumerate([(1,3),(.88,14),(.51,21)]):
            loop=[]
            for t in q:
                vec=np.array(P[t])-origin
                d=np.linalg.norm(vec)
                vec=vec-vec.dot(normal)*normal
                w=min(d*.91,27 if group=="dome" else 28)*radius
                id=v(origin+vec*w/np.linalg.norm(vec)+normal*height,'head')
                loop.append(id)
                values[id]=values[center]+(values[t]-values[center])*radius*.72
            for j in range(8):
                corners=[last[j-1],last[j],loop[j],loop[j-1]]
                insert(group,corners,values)
            last=loop
        P[center]=tuple(origin+normal*23)
        for j in range(8):
            insert(group,[last[j-1],last[j],center],values)
def insert(group,corners,values):
    delta=1008 if np.mean([values[t][0] for t in corners])>1016 else 0
    face(group,[(t,(values[t][0]-delta,values[t][1]),tuple(values[t][2:])) for t in corners])
def smooth_weights():
    # diffuse gradients across seams in the shirt, sleeve, seat and elbow
    near=[set() for _ in P]
    for f in F:
        for a,b in zip(f,f[1:]+f[:1]):
            near[a].add(b); near[b].add(a)
    for i in range(3):
        old=W.copy()
        for k,p in enumerate(P):
            if len(near[k])==0 or p[2]>1050 or p[2]<136:continue
            force=.63 if p[2]>701 else .46
            if abs(p[0])>285:force=.27
            w={j:sum(old[l].get(j,0.) for l in near[k])/len(near[k]) for j in set.union(*[set(old[l]) for l in near[k]])}
            w=mix(old[k],w,force)
            w=dict(sorted(w.items(),key=lambda x:-x[1])[:4])
            W[k]={j:a/sum(w.values()) for j,a in w.items()}
    # The pitching shoulder turns almost completely over in the follow-through.
    # Use a diagonal falloff at the armhole to spread the twist into the yoke.
    for j,(x,y,z) in enumerate(P):
        if not (x<-67 and 674<z<932.36): continue
        w=W[j]
        k=smooth(z,674,731)*smooth(z,932.36,856.36)*.82934*smooth(x,-67,-109)*smooth(x,-335,-260)
        a=smooth(-x-.02816*y+.1322*(z-770)-.1345*abs(y),136.58,327.58)
        delta=k*(a*(w.get('armL',0)+w.get('chest',0))-w.get('armL',0))
        w['armL']=w.get('armL',0)+delta
        w['chest']=w.get('chest',0)-delta
        w=dict(sorted(w.items(),key=lambda x:-x[1])[:4])
        W[j]={q:b/sum(w.values()) for q,b in w.items() if b>0}
    # Keep the yoke clear of the top of the sleeve as the arm rises.
    for j,(x,y,z) in enumerate(P):
        if x>=-139 or z<820:continue
        k=smooth(z,820,877)*smooth(-x,139,186)*smooth(-x,331,258)
        change=k*(.01365636*(z-884)/54+.04630038*(x+230)/66-.01424376*y/80-.00902741*abs(y)/80-.00692629)
        w=W[j]
        change=max(-w.get('armL',0),min(change,w.get('chest',0)))
        if abs(change)>1.e-6:
            w['armL']=w.get('armL',0)+change
            w['chest']=w.get('chest',0)-change
            w=dict(sorted(w.items(),key=lambda x:-x[1])[:4])
            W[j]={q:b/sum(w.values()) for q,b in w.items() if b>0}
def spacing():
    # Keep even the tightest return curves above 8 mm.
    E=np.array(sorted(set(tuple(sorted([j,k])) for f in F for j in f for k in f if j<k)))
    p=np.array(P)
    for it in range(20):
        d=p[E[:,1]]-p[E[:,0]]
        r=np.sqrt((d*d).sum(1))
        assert np.all(r>0)
        change=d*(np.maximum(8.16/r-1,0)*.47)[:,None]
        np.add.at(p,E[:,0],-change)
        np.add.at(p,E[:,1],change)
    P[:]=[tuple(a) for a in p]
