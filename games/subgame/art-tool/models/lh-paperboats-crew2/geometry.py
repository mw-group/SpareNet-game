# All cross sections in mm. Ring 0 at the crown, angles run towards the right.
P=[];W=[];F=[];UV=[];tags=[];regions=[]
def vertex(p,w):
    if isinstance(w,str): w={w:1}
    W.append([w.get(k,0) for k in names])
    assert abs(sum(W[-1])-1)<1.e-5
    P.append(np.array(p,dtype=float))
    return len(P)-1
def face(ids,uv,kind):
    F.append(tuple(ids)); UV.append(list(uv)); tags.append(kind)
def section(name):
    print(name,len(P),sum(len(f)-2 for f in F))
    regions.append((name,len(P)))
def circ(n):return [i*2*pi/n for i in range(n)]
def stitch(a,b,func,kind,skip=()):
    # Join rings, including changes of resolution toward the poles
    i=j=0;n=len(a);m=len(b)
    while i<n or j<m:
        ids=[a[i%n]];uv=[func(0,i/n)]
        d=(i+1)*m-(j+1)*n
        k=i
        if d<=0:
            i+=1;ids.append(a[i%n]);uv.append(func(0,i/n))
        if d>=0:
            j+=1;ids.append(b[j%m]);uv.append(func(1,j/m))
        prev=j-int(d>=0);ids.append(b[prev%m]);uv.append(func(1,prev/m))
        if k not in skip: face(ids,uv,kind)
def tube(rings,ts,box,kind):
    x,y,dx,dy=box
    for h,(a,b) in enumerate(zip(rings,rings[1:])):
        def tx(row,f):return x+dx*ts[h+row],y+dy*f
        stitch(a,b,tx,kind)
def patch(rows,i0,i1):
    return ([rows[0][k%len(rows[0])] for k in range(i0,i1)]+
      [r[i1%len(r)] for r in rows[:-1]]+
      [rows[-1][k%len(rows[-1])] for k in range(i1,i0,-1)]+
      [r[i0%len(r)] for r in rows[:0:-1]])
def V(x):return np.array(x,float)
def unit(v):return v/np.linalg.norm(v)
def sortloop(ids,c,u,v):
    # Clock zero follows u, positive sine along v
    fs=[math.atan2(np.dot(P[i]-c,v),np.dot(P[i]-c,u))%(2*pi) for i in ids]
    i=np.argmin([min(t,2*pi-t) for t in fs])
    k=1 if (fs[(i+1)%len(fs)]-fs[i])%(2*pi)<pi else -1
    return [ids[(i+k*j)%len(ids)] for j in range(len(ids))]
def superpow(x,p=.88):return math.copysign(abs(x)**p,x)
def headwt(h):return {'body':1-h,'head':h}
# Head. Full loops around each orbit, common midline down to chin.
hr=[];uvh={}
for j,(y,rx,rz,cz,h,rad) in enumerate([(-763,154,145,490,1,151),(-701,166,156,490,.98,178),(-644,156,150,485,.85,193),(-605,134,123,475,.60,200)]):
    row=[]
    for a in circ(24):
        x=rx*sin(a)*(1-.035*cos(a))
        z=cz+rz*cos(a)
        if j==2:z-=3*cos(a)
        if j==0:z-=1*cos(a)
        e=vertex([x,y,z],headwt([.80,.57,.39,.26][j]))
        row.append(e);uvh[e]=(208+rad*sin(a),208-rad*cos(a))
    hr.append(row)
for j in range(3):
    stitch(hr[j],hr[j+1],lambda r,t:uvh[hr[j+r][round(t*24)%24]],'face',[[23,0],[1,22],[]][j])
def front(x,z,delta=0):
    q=1-(x/166)**2-((z-490)/157)**2
    y=-699-154*max(.04,q)**.5-delta
    e=vertex((x,y,z),headwt(.93))
    uvh[e]=(208+151*x/154,208-151*(z-490)/145)
    return e
chin={};midline=[front(0,z,d) for z,d in [(390,4),(427,-2),(466,6),(510,0),(568,0)]]
for s in [1,-1]:
    bound=[hr[0][s*k] for k in range(13)]+midline
    oldrow=bound
    for l in range(3):
        row=[]
        for k,e in enumerate(bound):
            a=(k-2)*pi/9
            x=77+50*superpow(sin(a),.93)
            z=508+58*superpow(cos(a),.94)
            if l==0:
                x=.57*abs(P[e][0])+.43*x
                z=.57*P[e][2]+.43*z
                delta=5*math.exp(-((z-454)/38)**2)
            elif l==1:delta=-1
            else:
                x=77+.63*(x-77);z=508+.63*(z-508);delta=14
            row.append(front(x*s,z,delta))
        if l==0:
            for k in range(7,14):
                x,y,z=(P[oldrow[k]]+P[row[k]])*.5
                chin[k]=front(x,z,2.3)
                if k!=13:
                    W[chin[k]][1]=.135
                    W[chin[k]][2]=.865
        for k in range(18):
            quads=[[oldrow[k-1],oldrow[k],row[k],row[k-1]]]
            if l==0 and 8<=k<=13:
                quads=[[oldrow[k-1],oldrow[k],chin[k],chin[k-1]],[chin[k-1],chin[k],row[k],row[k-1]]]
            elif l==0 and k==7:
                quads=[[oldrow[k-1],oldrow[k],chin[k]],[oldrow[k-1],chin[k],row[k],row[k-1]]]
            elif l==0 and k==14:
                quads=[[oldrow[k-1],oldrow[k],chin[k-1]],[oldrow[k],row[k],row[k-1],chin[k-1]]]
            for ids in quads:face(ids,[uvh[i] for i in ids],'face')
        oldrow=row
    pole=front(s*77,508,22)
    for k in range(18):
        ids=[oldrow[k-1],oldrow[k],pole]
        face(ids,[uvh[i] for i in ids],'face')
section('brow and cheeks')
# Crown curl from forehead patch. Sweeps up and to viewer left.
# The lock rises off the hairline in a single, curving front.
lock=[[23,0,1,25,24,47]]
for j,(y,cs) in enumerate([
    (-769,[(-58,629),(-28,622),(9,621),(43,630),(54,650),(40,665),(8,671),(-23,665),(-48,661),(-62,645)]),
    (-797,[(-64,626),(-32,609),(5,610),(39,623),(53,645),(34,665),(6,675),(-24,669),(-48,659),(-73,659)]),
    (-815,[(-62,626),(-35,609),(0,610),(31,624),(41,642),(27,656),(3,660),(-20,654),(-47,649),(-73,669)]),
    (-829,[(-54,631),(-34,615),(-6,615),(22,628),(28,641),(18,647),(1,647),(-17,641),(-39,650),(-64,657)])]):
    row=[]
    for k,(x,z) in enumerate(cs):
        yy=y+(0 if j else [5,2,2,5,11,19,22,20,16,11][k])
        row.append(vertex((x,yy-[6,16,17,16][j],z+[15,-3,-13,-14][j]-max(0,k-3)*1.3+max(0,k-7)*7-(max(k-3,0) if j==0 else 0)),headwt([.78,.915,.93,.94][j])))
    lock.append(row)
tube(lock,[0,.23,.53,.80,1],(584,421,140,146),'curl')
def curluv(e):
    x,y,z=P[e];return (52+x*.65,40-(z-623)*.65)
curlmiddle=vertex((-20,-853,614),'head')
for i in range(10):
    ids=[lock[-1][i-1],lock[-1][i],curlmiddle]
    face(ids,[curluv(e) for e in ids],'curltip')
section('cowlick')
for s in [1,-1]:
    root=patch(hr[1:3],1,2) if s==1 else patch(hr[1:3],-2,-1)
    ant=[sortloop(root,V([s*60,-672,625]),V([s,0,0]),V([0,1,0]))]
    curve=[(63,-677,643,11,15),(69,-685,684,9,11),(80,-696,725,9,21),(99,-709,760,11,39),(122,-721,779,15,65),(144,-729,786,23,86),(165,-731,783,28,108),(182,-731,774,25,127),(193,-729,763,15,141)]
    for jA,(x,y,z,r,a) in enumerate(curve):
        z+=1.40557*min(1,(z-643)/119)
        t=math.radians(a)
        u=V([s*cos(t),0,-sin(t)])
        ant.append([vertex(V((s*x,y,z))+u*r*cos(f)+V([0,1,0])*r*sin(f),headwt(min(.97,.51+jA*.15))) for f in circ(6)])
    tube(ant,[0,.06,.21,.4,.56,.68,.77,.86,.94,1],(348,421 if s==1 else 498,224,65),'ant')
    cap=vertex((s*196,-729,757),headwt(.97))
    cuv=[((365 if s==1 else 391)+8*cos(a),25+8*sin(a)) for a in circ(6)]
    for k in range(6):
        face([ant[-1][k-1],ant[-1][k],cap],[cuv[k-1],cuv[k],(365 if s==1 else 391,25)],'cap')
section('antennae')
# Puffy collar, thorax and tapered abdomen
rings=[hr[-1]]; dist=[0]
for j,(y,r,rz,z,h,flute,n,step) in enumerate([
    (-589,148,145,468,.48,4,24,19),
    (-578,175,169,460,.36,10,24,43),
    (-549,196,185,454,.22,13,24,73),
    (-512,188,183,450,.09,9,24,101),
    (-503,179,169,449,.045,2,24,115),
    (-480,202,198,446,0,0,24,144),
    (-430,223,218,442,0,0,24,185),
    (-370,228,225,440,0,0,24,227),
    (-301,220,217,438,0,0,24,271),
    (-236,199,195,437,0,0,24,315),
    (-175,165,160,436,0,0,24,357),
    (-129,121,117,435,0,0,24,392),
    (-101,79,78,435,0,0,12,412),
    (-86,37,37,435,0,0,12,423),
    (-65,29,29,434,0,0,8,428),
    (9,9,9,429,0,0,6,436)]):
    row=[]
    for i,a in enumerate(circ(n)):
        f=flute*(-1)**(i+1)
        dr=f*.67
        yy=y+f*.48+max(0,min(1,(y+560)/60,(-80-y)/90))*cos(a)*6
        if j<5:yy+=cos(a)*7
        x=(r+dr)*sin(a)
        zz=z+(rz+dr)*cos(a)
        w=headwt(h*.41)
        if j in [2,3] and 4<=min(i,n-i)<=6:
            yy-=[9,19][j-2];x*=[.958,.89][j-2]
        if j in [5,6] and min(i,n-i)==7:x*=.90;zz-=12

        if 4<=j<=6 and 4<=min(i,n-i)<=6:
            amt=[.025,.13,.17][j-4]
            yy=[-483,-448,-411][j-4]
            x=math.copysign([170,187,200][j-4]-[13,1,2][min(i,n-i)-4],x)
            zz=[520,466,415][min(i,n-i)-4]
            w={'body':1-amt,'oar'+('R' if x>0 else 'L'):amt}
        if 6<=j<=8 and min(i,n-i) in [1,2]:
            amt=.15 if j==7 else .06
            w={'body':1-amt,'wing'+('R' if x>0 else 'L'):amt}
        row.append(vertex((x,yy,zz),w))
    rings.append(row);dist.append(step)
for j,(a,b) in enumerate(zip(rings,rings[1:])):
    def rot(l):return l[len(l)//2:]+l[:len(l)//2]
    skip=[]
    if j in [5,6]:skip.extend([16,17,6,7])
    if j in [7,8]:skip.extend([13,10])
    stitch(rot(a),rot(b),lambda r,f:(8+1008*f,580+dist[j+r]),'body',skip)
face(rings[-1],[(49+9*cos(t),389+8*sin(t)) for t in circ(6)],'sting')
section('torso')
for s in (1,-1):
    # Wing hinges grow between dorsal loops
    wing='wing'+('R' if s==1 else 'L')
    root=patch(rings[7:10],1,2) if s==1 else patch(rings[7:10],-2,-1)
    u=unit(V([-.46*s,.92,.145]));v=unit(np.cross(V([s*.8,.43,.36]),u))*s
    plume=[sortloop(root,V([s*84,-370,644]),u,v)]
    for j,(x,y,z,r,h,w) in enumerate([
        (114,-371,668,27,14,.69),(157,-356,684,61,22,.97),
        (216,-325,707,91,26,1),(284,-295,732,104,27,1),
        (348,-264,751,96,24,1),(394,-238,765,73,20,1),
        (424,-214,771,38,14,1),(434,-203,772,17,11,1)]):
        plume.append([vertex(V([s*x,y,z])+u*r*superpow(cos(a))+v*(h*superpow(sin(a),.70)-r*.09*cos(a)**2),{wing:w,'body':1-w}) for a in circ(8)])
    tube(plume,[0,.093,.20,.37,.54,.71,.85,.95,1],(420,8 if s==1 else 215,304,194),'wing')
    face(plume[-1],[((20 if s==1 else 76)+8*cos(a),395+7*sin(a)) for a in circ(8)],'wingtip')
section('wings')
for s in (1,-1):
    oar='oar'+('R' if s==1 else 'L')
    root=patch(rings[5:8],4,6) if s==1 else patch(rings[5:8],-6,-4)
    # From the inside of each fist right down the shaft to the green blade
    ax=unit(V([s*.885,.025,-.459]))
    u=unit(V([-s*.025,.999,.014]))
    v=unit(np.cross(ax,u))*s
    pivot=V([s*300,-460,460])
    grip=[sortloop(root,V([s*188,-457,495]),u,v)]
    for j,(x,y,z,r,h,t,w) in enumerate([
        (222,-450,470,29,30,.11,.277),
        (244,-458,465,30,30,.26,.49),
        (266,-459,464,39,39,.35,.66),
        (285,-460,464,49,49,.43,.81),
        (309,-460,455,50,49,.48,.947),
        (333,-459,443,39,38,.48,1),
        (340,-459,439,22,22,.48,1)]):
        axis=V([s*sin(t),0,cos(t)])
        grip.append([vertex(V([s*x,y,z])+u*r*superpow(cos(a),.8)+axis*h*superpow(sin(a),.78),{oar:w,'body':1-w}) for a in circ(8)])
    tube(grip,[0,.18,.31,.44,.60,.78,.92,1],(8 if s==1 else 178,420,158,148),'fist')
    shaft=[grip[-1]]
    for d,r in [(62,20),(694,20),(712,23)]:
        shaft.append([vertex(pivot+ax*d+r*(u*cos(a)+v*sin(a)),oar) for a in circ(8)])
    tube(shaft,[0,.025,.973,1],(736,400 if s==1 else 479,280,67),'shaft')
    leaf=[shaft[-1]]
    for d,w,h,bend in [(756,58,16,1),(820,96,19,3),(893,120,20,5),(961,118,19,3),(1036,95,16,2),(1101,55,13,0),(1144,17,9.20273,0)]:
        leaf.append([vertex(pivot+ax*d+u*w*superpow(cos(a),1.22)+v*(bend+h*superpow(sin(a),.69)-.098*w*cos(a)**2),oar) for a in circ(8)])
    tube(leaf,[0,.102,.25,.419,.576,.75,.9,1],(736,8 if s==1 else 204,280,184),'leaf')
    face(leaf[-1],[((371 if s==1 else 397)+8*cos(a),388+8*sin(a)) for a in circ(8)],'leaftip')
section('oars')
P=np.array(P);W=np.array(W)
print('bounds',P.min(axis=0),P.max(axis=0))

# Strip unused vertices at the two arm openings
used=sorted(set(i for q in F for i in q))
lookup={i:j for j,i in enumerate(used)}
F=[[lookup[i] for i in q] for q in F]
P=P[used];W=W[used]
