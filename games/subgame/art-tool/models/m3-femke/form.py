"""Hand lofted control cages. Coordinates in metres except portrait landmarks."""
import bpy,bmesh,numpy as np
from math import *
from mathutils import Vector
from collections import Counter
P=[]; F=[]; WG=[]; UV=[]; T=[]; box={}
def vert(p,w):
    P.append(tuple(p));WG.append({w:1} if type(w)==str else w);return len(P)-1
def grid(name,x,y,w,h):box[name]=(x,y,w,h)
def add(name,idx,uv):
    assert len(set(idx))==3
    F.append(tuple(idx));UV.append(uv);T.append(name)
def quad(name,idx,uv):
    a,b,c,d=[Vector(P[i]) for i in idx]
    order=[(0,1,2),(2,3,0)] if (a-c).length<=(b-d).length else [(0,1,3),(1,2,3)]
    for k in order:add(name,[idx[i] for i in k],[uv[i] for i in k])
def circle(n):return np.arange(n)*2*pi/n
def mirror(a):return a[:]+a[-2:0:-1]
def wrap(name,a,b,y0,y1,skip=(),shift=.5,ua=None,ub=None):
    # start the unwrap opposite the face
    def row(q,u):
        n=len(q);k=round(n*shift)
        return (q+q+[q[0]])[k:k+n+1],np.linspace(0,1,n+1) if u is None else u
    x,s=row(a,ua);y,t=row(b,ub)
    i=j=0
    while i<len(a) or j<len(b):
        v=s[i+1] if i<len(a) else 10;u=t[j+1] if j<len(b) else 10
        if abs(v-u)<1.e-6:
            if (i+round(len(a)*shift))%len(a) not in skip:
                quad(name,[x[i],x[i+1],y[j+1],y[j]],[(s[i],y0),(v,y0),(u,y1),(t[j],y1)])
            i+=1;j+=1
        elif v+s[i]<u+t[j]:
            add(name,[x[i],x[i+1],y[j]],[(s[i],y0),(v,y0),(t[j],y1)]);i+=1
        else:
            add(name,[x[i],y[j+1],y[j]],[(s[i],y0),(u,y1),(t[j],y1)]);j+=1
def cap(name,q,v,y0,y1,shift=.5):
    n=len(q);k=round(n*shift)
    for i in range(n):add(name,[q[(i+k)%n],q[(i+k+1)%n],v],[(i/n,y0),((i+1)/n,y0),((i+.5)/n,y1)])
def smooth(t,a,b):
    x=max(0,min(1,(t-a)/(b-a)));return x*x*(3-2*x)
def mesh():
    global net_sections
    keep=sorted(set(j for f in F for j in f))
    remap={v:i for i,v in enumerate(keep)}
    net_sections=[[remap.get(k,-1) for k in ring] for ring in net_sections]
    print('Faces',len(F),'Vertices',len(keep),Counter(T))
    me=bpy.data.meshes.new('body');me.from_pydata([P[i] for i in keep],[],[[remap[x] for x in f] for f in F])
    o=bpy.data.objects.new('body',me);bpy.context.collection.objects.link(o)
    uv=me.uv_layers.new(name='Paint')
    keys=list(box)
    lab=me.attributes.new('cloth','INT','FACE')
    for i,tag in enumerate(T):
        x,y,w,h=box[tag];lab.data[i].value=keys.index(tag)
        for j,(a,b) in enumerate(UV[i]):
            uv.data[i*3+j].uv=((x+a*w)/1024,1-(y+b*h)/1024)
    bm=bmesh.new();bm.from_mesh(me)
    print('open',Counter([keys[e.link_faces[0][bm.faces.layers.int["cloth"]]] for e in bm.edges if not e.is_manifold]))
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(me);bm.free()
    me.update()
    for p in me.polygons:p.use_smooth=True
    vg={}
    for i in keep:
        for key,v in WG[i].items():
            if v<.0001:continue
            if key not in vg:vg[key]=o.vertex_groups.new(name=key)
            vg[key].add([remap[i]],v,'REPLACE')
    return o
K=.000586
def hv(x,d,y):
    return vert([x*K,(d-1266)*K,1.185+(688-y)*K],'head')
def portrait(neck):
    # Rings pass under jaw, around mouth, alae, orbits and temples. Angles varied
    # by latitude so cheek and hair masses can turn independently.
    grid('portrait',6,6,610,338)
    rings=[neck];vv=[1]
    def level(v,y,X,D,side,H=None):
        front=[(x,d,y if H==None else H[i]) for i,(x,d) in enumerate(zip(X,D))]
        q=front+side
        ring=[hv(*p) for p in q]+[hv(-x,d,z) for x,d,z in q[-2:0:-1]]
        rings.append(ring);vv.append(v)
    level(.943,711,[0,52,93,118,132],[1129,1138,1162,1201,1250],[(141,1309,706),(124,1376,700),(79,1410,692),(0,1423,688)])
    level(.826,658,[0,63,130,184,219,233,226],[984,992,1015,1042,1101,1174,1250],[(274,1328,645),(297,1416,640),(234,1520,636),(136,1570,637),(0,1591,653)],[651,650,642,627,613,600,602])
    X=[0,48,85,132,179,219,241,249]
    level(.74,578,X,[963,966,981,1011,1047,1092,1144,1199],
          [(242,1274,602),(270,1350,583),(332,1389,576),(350,1474,563),(281,1548,562),(161,1585,591),(0,1600,616)],
          [608,604,591,579,562,554,562,571])
    level(.645,529,X,[955,960,981,1007,1029,1074,1133,1195],
          [(246,1284,512),(272,1356,509),(348,1395,520),(381,1450,503),(326,1547,489),(177,1593,487),(0,1611,468)],
          [533,532,526,526,524,522,520,511])
    level(.575,484,[0,37,72,118,171,215,238,247],[977,990,1003,1006,1018,1067,1129,1189],
          [(259,1256,407),(305,1344,422),(375,1366,459),(388,1424,439),(352,1508,428),(177,1560,403),(0,1570,388)],
          [485,476,474,473,468,463,455,427])
    level(.51,446,[0,33,66,107,158,207,232,241],[940,949,982,1013,1023,1054,1101,1160],
          [(295,1195,395),(365,1262,391),(393,1327,388),(373,1407,383),(311,1507,367),(173,1566,362),(0,1580,354)],
          [445,441,445,446,442,436,428,400])
    level(.455,404,[0,34,65,106,160,206,224,234],[968,989,1022,1034,1055,1084,1118,1156],
          [(291,1180,349),(357,1248,332),(397,1338,325),(397,1411,318),(332,1487,314),(167,1549,312),(0,1560,310)],[404,404,404,404,404,401,390,369])
    level(.38,356,[0,40,80,122,168,199,220,234],[1013,1020,1016,1023,1061,1094,1120,1148],
          [(284,1172,295),(356,1232,276),(399,1306,276),(380,1398,276),(307,1470,274),(170,1536,271),(0,1555,270)],
          [352,355,356,352,352,350,345,332])
    level(.279,277,[0,45,92,134,174,202,220,242],[1006,1005,1014,1032,1050,1065,1082,1126],
          [(296,1145,234),(348,1208,213),(363,1293,215),(352,1371,225),(292,1453,233),(158,1516,239),(0,1534,242)],
          [278,274,264,258,265,266,270,261])
    level(.185,187,[0,53,103,153,192,215,240,267],[1035,1038,1032,1041,1037,1044,1060,1088],
          [(289,1118,165),(319,1177,157),(339,1250,161),(322,1343,175),(264,1425,189),(146,1492,205),(0,1513,210)],
          [177,170,176,207,216,213,204,183])
    level(.1,111,[0,65,132,184,222],[1028,1019,1016,1033,1058],
          [(247,1091,132),(268,1148,142),(281,1227,145),(267,1319,159),(228,1408,166),(136,1464,176),(0,1486,178)],
          [112,108,107,112,121])
    # compress hair below the hat line, preserving the rounded volume
    for j in range(6,12):
        for k in rings[j]:
            x,y,z=P[k]
            roof=1.503-(y-.018)*.432+x*.078
            P[k]=x,y,min(z,roof-(12-j)*.016-.013)
    for j,(a,b) in enumerate(zip(rings,rings[1:])):
        skip=[]
        if j in (3,4):skip=[7,8,19,20,13,14]
        if j==1:
            data=[(0,1032,682),(65,1037,677),(127,1056,670),(168,1104,656),
                  (183,1176,644),(187,1253,638),(228,1350,673),(231,1445,668),
                  (139,1525,677),(0,1553,681)]
            mid=[hv(*p) for p in data]+[hv(-x,d,h) for x,d,h in data[-2:0:-1]]
            wrap('portrait',a,mid,vv[1],.884)
            wrap('portrait',mid,b,.884,vv[2])
            continue
        # add short loops around lips and nose without propagating through hair
        if j in (3,5,6):
            rows={3:([0,43,82,128],[962,973,994,1014],[574,572,559,547]),
                  5:([0,34,68],[951,959,986],[466,463,463]),
                  6:([0,34,66],[944,958,993],[423,422,426])}
            xx,dd,hh=rows[j];m=len(xx)-1
            path=[hv(xx[abs(k)]*(1 if k>=0 else -1),dd[abs(k)],hh[abs(k)]) for k in range(-m,m+1)]
            step=len(a);u=lambda i:.5+i/step
            skip.extend([i%step for i in range(-m-1,m+1)])
            vm=(vv[j]+vv[j+1])*.5
            for low,high,y0,y1 in [(a,path,vv[j],vm),(path,b,vm,vv[j+1])]:
                for k in range(-m,m):
                    l=k if low==a else k+m;r=k if high==b else k+m
                    quad('portrait',[low[l],low[l+1],high[r+1],high[r]],[(u(k),y0),(u(k+1),y0),(u(k+1),y1),(u(k),y1)])
            for e in [-1,1]:
                k=e*m;i=k+e;r=path[k+m]
                for z0,y0 in [(a,vv[j]),(b,vv[j+1])]:
                    add('portrait',[z0[k],z0[i],r],[(u(k),y0),(u(i),y0),(u(k),vm)])
                add('portrait',[a[i],b[i],r],[(u(i),vv[j]),(u(i),vv[j+1]),(u(k),vm)])
        wrap('portrait',a,b,vv[j],vv[j+1],skip)
    for s in (-1,1):
        # grow the ear out of the gap in the surface
        key='ear'+str(s);grid(key,626+(s+1)*49,6,88,91)
        q=[rings[j][s*i] for j,i in [(4,7),(5,7),(5,8),(5,9),(4,9),(3,9),(3,8),(3,7)]]
        for l,(v,pts) in enumerate([
           (.74,[(268,1198,507),(285,1216,448),(327,1269,432),(354,1312,456),(355,1328,505),(336,1316,556),(298,1273,583),(264,1226,562)]),
           (.38,[(276,1214,501),(292,1229,469),(316,1256,451),(335,1288,471),(336,1293,503),(314,1279,537),(292,1249,556),(268,1227,535)])]):
            b=[hv(s*x,d,y) for x,d,y in pts];wrap(key,q,b,1 if l==0 else .74,v,shift=0);q=b
        cap(key,q,hv(278*s,1278,502),.38,0,0)
    # Knot at nape, continuous with the swept-back hair.
    q=[rings[i][j] for i,j in [(5,14),(5,13),(4,13),(3,13),(3,14),(3,15),(4,15),(5,15)]]
    grid('bun',822,6,196,91)
    prev=0
    for k,(d,h,r,v) in enumerate([(1630,548,182,.227),(1708,556,202,.475),(1785,556,167,.716),(1838,550,99,.876)]):
        p=[]
        for t in circle(10):
            a=t+k*.143;l=r*(1+.066*sin(4*t-.5*k))
            p.append(hv(l*sin(a),d+(18 if k==0 else 3)*cos(a),h-.84*l*cos(a)+8))
        wrap('bun',q,p,prev,v);q=p;prev=v
    cap('bun',q,hv(-16,1823,565),prev,1)
    return rings[-1]
def hat(q):
    global ribbon_anchor,hat_scale
    grid('hat',6,354,610,215)
    # raised in front, one side curling up
    def point(t,r,h):
        a=sin(t);c=cos(t); edge=smooth(r,.152,.36)
        wav=(.017*sin(3*t+.94)+.008*cos(5*t-.3)+.012*sin(t-.8)-.032*max(c,0)**3)*edge
        return [r*a*1.09,.018-r*c*.9+h*.39,1.509+r*c*.39+h*.92+.078*a*r+wav]
    start=len(P)
    prev=0
    for j,(r,h,v,n) in enumerate([(.156,0,.0,24),(.351,-.021,.204,28),(.354,-.004,.23,28),(.234,.011,.366,20),(.16,.023,.48,20),(.16,.083,.58,20),(.145,.121,.69,16),(.107,.15,.809,12),(.056,.164,.907,8)]):
        p=[vert(point(t,r,h),'head') for t in circle(n)]
        if j==5:ribbon_anchor=[q[11],q[10],q[9],p[9],p[10],p[11]]
        wrap('hat' if j else 'portrait',q,p,prev if j else .1,v,[9,10] if j==5 else []);prev=v;q=p
    cap('hat',q,vert(point(0,0,.169),'head'),prev,1)
    scale=(1.67-1.5)/(max(z for x,y,z in P[start:])-1.5)
    hat_scale=scale
    for i in range(start,len(P)):
        x,y,z=P[i];P[i]=x,y,1.5+(z-1.5)*scale
def neckbase():
    return [vert((.072*sin(t),-.008-.069*cos(t),1.145),'neck') for t in circle(16)]
def crosses(o,labels=False):
    from mathutils.bvhtree import BVHTree
    me=o.data
    polys=[list(p.vertices) for p in me.polygons]
    pts=[v.co for v in me.vertices]
    tree=BVHTree.FromPolygons(pts,polys,all_triangles=True)
    hits=Counter()
    for i,j in tree.overlap(tree):
        if i>=j or set(polys[i])&set(polys[j]):continue
        hits[(T[i],T[j])]+=1
        if labels and hits[(T[i],T[j])]<4:print('hit',T[i],T[j],polys[i],polys[j],np.round(np.mean([pts[v][:] for v in polys[i]],0),3))
    if hits: print('crossings',hits)
    return hits
def spine(z):
    a=smooth(z,.664,.801);b=smooth(z,.752,.978);c=smooth(z,1.047,1.184)
    return {'hips':1-a,'spine':a*(1-b),'chest':a*b*(1-c),'neck':c}
def lower(x,z):
    t=smooth(z,.78,.56)*.82;k=smooth(z,.473,.228)
    w=spine(z)
    w={b:q*(1-t) for b,q in w.items()}
    for a,s in [('R',1),('L',-1)]:
        h=smooth(x*s,-.136,.136)
        w['leg'+a]=h*t*(1-k);w['shin'+a]=h*t*k
    return w
def dress(neck):
    grid('dress',6,579,610,193);grid('skirt',6,782,610,236)
    # selvedge, sash and rolled collar are built into the bodice
    seq=[(.688,.184,.163,-.005,1),(.756,.165,.149,-.006,.86),
        (.77,.173,.159,-.008,.814),(.844,.171,.157,-.014,.666),
        (.862,.157,.149,-.015,.625),(.915,.179,.179,-.022,.512),
        (.982,.201,.187,-.023,.38),(1.068,.194,.149,-.01,.22),
        (1.077,.194,.166,-.014,.168),(1.109,.102,.095,-.009,.073)]
    levels=[];v0=0
    for j,(z0,w,d,cy,v) in enumerate(seq+[(1,0,0,0,0)]):
        a=[]
        if j==10:a=neck
        else:
            for i,t in enumerate(circle(16)):
                z=z0;x=w*sin(t);y=cy-d*cos(t)
                if 1<=j<=4:z+=.011*sin(t+.8)
                f=max(cos(t),0)
                if j in (5,6,7):
                    z+=(-.016,-.01,-.045)[j-5]*f**5
                    if min(abs(i-4),abs(i-12))==1:
                        x*=.859 if j==5 else .95
                        y=cy+copysign([.062,.102,.068][j-5],-cos(t))
                    if j==5 and i in [4,12]:x*=.82;z+=.025
                    if j==7 and i in [4,12]:z+=.020
                if j==7:y-=.033*f**3;z-=.060*max(0,-cos(t))**2
                if j==8:
                    z+=.023*abs(sin(t))-.062*f**5-.059*max(0,-cos(t))**2
                    y-=.030*f**3
                    y+=.022*max(0,-cos(t))**2
                if j==9:z-=.041*f**6
                a.append(vert((x,y,z),lower(x,z) if j<2 else spine(z)))
        if levels:
            if j==1:wrap('skirt',a,levels[-1],0,.124)
            else:wrap('dress',levels[-1],a,v0/.86,v/.86,[3,4,11,12] if j in (6,7) else [])
        levels.append(a);v0=v
    for s in [-1,1]:
        hole=[levels[j][i*s] for j,i in [(6,3),(7,3),(7,4),(7,5),(6,5),(5,5),(5,4),(5,3)]]
        arm(s,hole)
    # scalloped bias-cut skirt
    q=levels[0];v0=.124
    for j,(n,z,r,d,amp,h,v) in enumerate([(20,.595,.238,.202,.007,.002,.302),(28,.426,.303,.239,.018,.009,.581),(32,.267,.359,.28,.032,.018,.851),(32,.244,.362,.28,.032,.019,.90),(16,.316,.164,.096,.0,.0,1)]):
        b=[]
        for i,t in enumerate(circle(n)):
            pleat=cos(8*t+.5+.45*sin(3*t))*.9+.26*sin(5*t+.3)+.14*sin(t)
            l=amp*pleat
            x=(r+l)*sin(t)
            y=(.012 if j<4 else -.012)-(d+l)*cos(t)
            Z=z-h*(pleat*.55+.5*cos(3*t+.54)-.22*sin(t))
            b.append(vert((x,y,Z),lower(x,Z)))
        wrap('skirt',q,b,v0,v);q=b;v0=v
    # two continuous legs inside the shaded opening
    middle=vert((0,-.009,.329),lower(0,.329))
    for s in [-1,1]:
        leg(s,[q[s*i] for i in range(9)]+[middle])
def leg(s,q):
    name='leg'+str(s);grid(name,626+(s+1)*101,489,190,177)
    f='R' if s>0 else 'L'
    v0=0
    # high instep, rolled vamp and broad turned-out toe
    for j,(z,w,front,back,v) in enumerate([
        (.248,.073,.079,.064,.118),(.168,.058,.058,.06,.241),
        (.14,.063,.087,.071,.328),(.128,.074,.16,.079,.478),(.095,.088,.213,.086,.606),
        (.05,.091,.224,.091,.72),(.033,.095,.228,.094,.773),(.004,.094,.228,.094,.871)]):
        p=[]
        for t in circle(10):
            c=cos(t);a=sin(t)
            if j>=3:c=copysign(abs(c)**.81,c);a=copysign(abs(a)**.79,a)
            y=(back-front)*.5-c*(back+front)*.5
            x=.095+a*w*(1+.09*c)+max(-y,0)*.161
            Z=z
            if j in (2,3):Z-=max(0,c)**3*.019
            if j==7:Z=.0 if c>=.18 or c<-.57 else .01
            wgt=smooth(Z,.185,.085)
            p.append(vert((s*x,y,Z),{'foot'+f:wgt,'shin'+f:1-wgt}))
        wrap(name,q,p,v0,v);q=p;v0=v
    cap(name,q,vert((s*.105,-.061,.004),'foot'+f),v0,1)
def arm(s,q):
    side='R' if s>0 else 'L'
    name='arm'+str(s);grid(name,626+(s+1)*101,107,190,267)
    # u=0 front, u=.25 toward outside of elbow
    def place(t,r,b,n,ang):
        ct=cos(ang);st=sin(ang)
        # ease in for the swept-back shoulder seam
        r+=.037*smooth(t,.045,.171)*smooth(t,.467,.276)+.020*smooth(t,.328,.477)
        x=.175+.562*t+ct*r
        z=1.051-.827*t+st*r
        y=b-.015*max(t-.213,0)/.195
        if t<.213:
            x+=.043*smooth(-r,-.027,.063)*smooth(.254-t,0,.098)
        else:
            f=smooth(t,.31,.498)
            z+=f*.008
        reach=t+.175*r
        shoulder=smooth(reach,-.072,.127)
        elbow=smooth(t,.131,.317);hand=smooth(t,.365,.456)
        return vert((s*x,y,z),{'chest':1-shoulder,'arm'+side:shoulder*(1-elbow),'fore'+side:elbow*(1-hand),'hand'+side:hand})
    v0=0
    for i,(t,r,d,v,ang,n) in enumerate([
        (.076,.097,.111,.105,.684,10),(.132,.106,.114,.21,.73,10),(.169,.091,.095,.307,.63,10),
        (.179,.092,.103,.336,.61,10),(.2,.096,.1,.386,.6,10),(.228,.081,.091,.459,.6,10),
        (.235,.067,.066,.502,.6,10),(.278,.061,.067,.582,.599,10),(.352,.05,.053,.715,.59,8),
        (.409,.042,.048,.816,.56,8),(.451,.048,.063,.912,.49,8),(.49,.038,.065,1,.31,8)]):
        b=[]
        for a in circle(n):
            l=1+.047*sin(5*a+.4)*sin(min(1,t/.175)*pi) if i<3 else 1
            b.append(place(t+.003*sin(a*3+.1),l*r*sin(a),-d*cos(a),n,ang))
        wrap(name,q,b,v0,v,[7,0] if i==10 else [],shift=.75)
        if i==10:thumb(s,[q[7],q[0],q[1],b[1],b[0],b[7]])
        q=b;v0=v
    fingers(s,q)
    wrist=Vector((s*.404,-.015,.713))
    from mathutils import Quaternion
    rot=Quaternion(Vector((s*.562,-.07,-.827)),s*.55)
    for k in range(q[0]-85,len(P)):
        if 'hand'+side not in WG[k]:continue
        pt=Vector(P[k]);amount=smooth((pt-wrist).dot(Vector((s*.562,-.07,-.827))),-.055,.067)
        P[k]=tuple(pt.lerp(wrist+rot@(pt-wrist),amount))
def thumb(s,q):
    name='thumb'+str(s);side='R' if s>0 else 'L'
    grid(name,626+(s+1)*101+156,384,34,95)
    v0=0
    for i,(x,y,z,r,v) in enumerate([(.439,-.095,.659,.025,.47),(.419,-.117,.628,.018,.86)]):
        a=[vert(((x-r*cos(t))*s,y-.68*r*sin(t),z+.8*r*sin(t)),'hand'+side) for t in circle(6)]
        wrap(name,q,a,v0,v);q=a;v0=v
    cap(name,q,vert((.414*s,-.119,.616),'hand'+side),v0,1)
def fingers(s,q):
    side='R' if s>0 else 'L'
    # bridge from knuckles into four separate tapered and gently curled fingers
    pt=[(0,-1),(.89,-.55),(1,0),(.8,.55),(0,1),(-.76,.55),(-1,0),(-.8,-.55)]
    # split palm into four cells, sharing webbing
    for i in range(4):
        name='f'+str(s)+'_'+str(i)
        grid(name,626+(s+1)*101+39*i,384,29,95)
        path=[q[i],q[i+1],q[7-i],q[(8-i)%8]]
        if i==0:path=path[:3]
        if i==3:path=path[:2]+path[3:]
        v0=0
        z0=.643+(.010 if i==3 else 0)
        x0=.47-.005*abs(i-1.4)
        y0=-.070+i*.035
        l=[.087,.096,.084,.069][i]
        bend=[.008,.012,.016,.02][i]
        for j,(dx,dy,dz,rad,v) in enumerate([(.014,.0,.45,.017,.46),(.008-bend,.001,.88,.014,.856)]):
            r=rad*(.875 if i==3 else 1)
            b=[vert((s*(x0+dx+r*cos(t)),y0+dy+r*.94*sin(t),z0-l*dz+r*cos(t)*(.012 if j==0 else -.38)),'hand'+side) for t in circle(5)-.7]
            wrap(name,path,b,v0,v);path=b;v0=v
        cap(name,path,vert((s*(x0+.003-bend),y0+.001,z0-l-.001),'hand'+side),v0,1)
def refine(obj):
    me=obj.data
    n=len(obj.vertex_groups)
    m=np.zeros((len(me.vertices),n))
    for v in me.vertices:
        for g in v.groups:m[v.index,g.group]=g.weight
    p=np.array([v.co[:] for v in me.vertices])
    x,y,z=p.T;x=abs(x)
    ids=np.array([e.vertices[:] for e in me.edges])
    a,b=ids.T
    l=np.linalg.norm(p[a]-p[b],axis=1)
    d=1/(l+.016)
    norm=np.bincount(a,d,len(m))+np.bincount(b,d,len(m))
    shoulder=np.clip((x-.08)/.064,0,1)*np.clip((.336-x)/.106,0,1)*np.clip((z-.745)/.159,0,1)*np.clip((1.16-z)/.065,0,1)
    for j in range(6):
        delta=np.zeros_like(m);diff=m[b]-m[a]
        r=d*(1 if j<3 else np.clip(2-8*l/np.maximum(abs(diff).max(1),.001),0,1))
        np.add.at(delta,a,r[:,None]*diff)
        np.add.at(delta,b,-r[:,None]*diff)
        m+=delta*(shoulder*.76/norm)[:,None]
    for v,w in zip(me.vertices,m):
        for k in [g.group for g in v.groups]:obj.vertex_groups[k].remove([v.index])
        for k in np.argsort(-w)[:4]:
            if w[k]>.003:obj.vertex_groups[int(k)].add([v.index],w[k],'REPLACE')
def tackle():
    global net_sections
    # A single folded net, cabled edges gathered at the shoulder. The raised
    # floats grow from the cord so the underside of each is cut away.
    grid('net',626,676,201,342)
    path=[ # centre of lining, half-width and slope
      (-.122,-.226,.417,.071,-.59),
      (-.098,-.212,.484,.081,-.58),
      (-.099,-.179,.608,.083,-.59),
      (-.110,-.144,.75,.09,-.592),
      (-.104,-.155,.826,.078,-.55),
      (-.111,-.183,.914,.08,-.55),
      (-.12,-.193,.991,.077,-.50),
      (-.148,-.149,1.071,.066,-.35),
      (-.163,-.057,1.122,.063,.0),
      (-.163,.052,1.116,.063,0),
      (-.144,.133,1.063,.066,.32),
      (-.11,.139,.96,.069,.53),
      (-.11,.122,.86,.073,.59),
      (-.126,.11,.746,.079,.63),
      (-.141,.155,.645,.084,.52),
      (-.148,.192,.537,.082,.45),
      (-.169,.218,.456,.057,.29)]
    section=[(-1,.017),(-.85,.034),(-.64,.032),(-.48,.054),(-.29,.034),(.045,.043),(.51,.037),(.86,.035),(1,.014),(.74,.002),(0,0),(-.71,.002)]
    length=np.linalg.norm(np.diff(np.array(path)[:,:3],axis=0),axis=1).cumsum()
    vs=np.r_[.018,.018+.964*length/length[-1]]
    rings=[];axes=[]
    def weights(x,z):
        w=lower(x,z) if z<.78 else spine(min(1.05,z))
        return w
    for j,(x,y,z,w,sl) in enumerate(path):
        p=Vector((x,y,z))
        t=(Vector(path[min(len(path)-1,j+1)][:3])-Vector(path[max(0,j-1)][:3])).normalized()
        X=Vector((1,sl,0));X=(X-X.dot(t)*t).normalized()
        Y=X.cross(t).normalized()
        axes.append((X,Y,t))
        q=[]
        for i,(r,h) in enumerate(section):
            fall=max(0,1-min(j,16-j)/2)
            dz=(r*.029+.008*sin(r*7.7))*fall
            l=p+(r*w)*X+h*(.79 if j in (8,9) else 1)*Y+Vector((0,0,dz))
            if j in (8,9):l.z+=.011*r-.019-.008*max(-r,0)**2
            if j==7:l.z+=.018*r
            if j==10:l.z+=.013*r
            wgt=weights(l.x,l.z)
            if j in (7,10):
                wgt={'chest':.86,'armL':.103-.095*r,'neck':.037+.095*r}
                if wgt['neck']<0:
                    wgt['armL']+=wgt['neck'];wgt['neck']=0
            if j in (8,9):
                # Follow the shoulder seam under the hanging fold.
                wgt={'chest':.72,'armL':.23-.13*r,'neck':.05+.13*r}
                if wgt['neck']<0:
                    wgt['armL']+=wgt['neck'];wgt['neck']=0
            q.append(vert(l,wgt))
        if j:wrap('net',rings[-1],q,vs[j-1],vs[j],[2,3] if j in [1,2,5,6,15,16] else [],shift=0)
        rings.append(q)
    net_sections=rings
    for j in [0,16]:
        m=Vector(path[j][:3])+axes[j][1]*.018+Vector((0,0,-.043))
        c=vert(m,weights(m.x,m.z))
        for i in range(12):
            # The two triangles beneath the last buoy share a UV edge
            # with the lining and the other cap triangles.
            add('net',[rings[j][i],rings[j][(i+1)%12],c],[(i/12,vs[j]),((i+1)/12,vs[j]),((.25 if i in (1,2,3,4) else (i+.5)/12),j/16)])
    for k,j in enumerate([1,5,15]):
        name='float'+str(k);grid(name,837+(k%2)*95,676+int(k/2)*72,86,62)
        q=[rings[j+a][b] for a,b in [(-1,3),(-1,2),(0,2),(1,2),(1,3),(1,4),(0,4),(-1,4)]]
        X,Y,t=axes[j];p=Vector(P[rings[j][3]])
        v0=0
        for i,(r,h,v) in enumerate([(.024,.006,.162),(.039,.017,.31),(.039,.048,.59),(.028,.063,.812)]):
            b=[]
            for a in circle(6 if i in (0,3) else 7):
                if i in (1,2):a-=pi/7
                b1=sin(a);b2=cos(a)
                l=p-X*(r*b1*.93)-t*(r*1.27*b2)+Y*h
                b.append(vert(l,weights(l.x,l.z)))
            wrap(name,q,b,v0,v);q=b;v0=v
        cap(name,q,vert(p+Y*.071,weights(p.x,p.z)),v0,1)
def extras():
    # Shuttle and coiled thread
    grid('shuttle',932,748,86,114)
    for i,(x,y,z,w,v) in enumerate([(.127,-.136,.817,.027,1),(.14,-.148,.88,.033,.694),(.17,-.151,.97,.012,.121)]):
        b=[]
        for t in circle(6)+pi/6:
            dx=sin(t)*w;dy=-cos(t)*.014
            b.append(vert((x+dx,y+dy+.28*dx,z-.32*dx),spine(z)))
        v*=.912
        if i:wrap('shuttle',q,b,v0,v)
        else:base=b
        q=b;v0=v
    cap('shuttle',q,vert((.175,-.152,.99),'chest'),v0,0)
    cap('shuttle',base,vert((.125,-.136,.81),spine(.81)),.912,1)
    # sash falls below left of cinch
    grid('ends',837,820,85,107)
    for i,(x,y,z,w,v) in enumerate([(.093,-.183,.839,.035,0),(.098,-.181,.799,.055,.148),(.104,-.154,.749,.034,.29),(.118,-.162,.63,.047,.691),(.14,-.199,.516,.062,1)]):
        b=[]
        for t in circle(6):
            dx=sin(t)*w
            b.append(vert((x+dx,y-(.019 if i==1 else .012)*cos(t)+.37*dx,z-.34*dx+.008*sin(3*t)),lower(x,z)))
        v=.046+.898*v
        if i:wrap('ends',q,b,v0,v)
        else:cap('ends',b,vert((x,y,z+.008),spine(z)),v,0)
        q=b;v0=v
    cap('ends',b,vert((x,y,z-.006),lower(x,z)),v,1)
    # bow with its two ribbon ends lying along the back of the brim
    grid('bow',837,937,181,81)
    grid('knot',932,872,86,55)
    paths=[(-.157,.297,.053,.035),(-.114,.229,.074,.053),(-.076,.211,.079,.054),(-.032,.207,.065,.038),(.032,.207,.065,.038),(.081,.212,.084,.06),(.119,.229,.079,.054),(.152,.293,.052,.034)]
    for i,(x,y,z,h) in enumerate(paths):
        b=[]
        for t in circle(6):
            d=z+h*cos(t)+.02*smooth(x,.045,.139)
            l=y+sin(t)*(.032 if i in [1,3,4,6] else .024)
            b.append(vert((x,.018+l*.9+d*.39,1.5+hat_scale*(.009-.39*l+.92*d+.067*x)), 'head'))
        v=.05+.9*i/7
        if i==4:wrap('knot',ribbon_anchor,[q[4],q[3],b[3],b[4],b[5],q[5]],0,1,shift=0)
        if i:wrap('bow',q,b,v0,v,[3,4] if i==4 else [])
        else:cap('bow',b,vert(np.mean([P[k] for k in b],0)+[-.014,.014,-.02],'head'),v,0)
        q=b;v0=v
    cap('bow',q,vert(np.mean([P[k] for k in b],0)+[.014,.014,-.02],'head'),v0,1)
def audit(o):
    import collections
    from mathutils.bvhtree import BVHTree
    me=o.data
    pol=[list(p.vertices) for p in me.polygons]
    pts=[v.co for v in me.vertices]
    tree=BVHTree.FromPolygons(pts,pol,all_triangles=True)
    hit=collections.defaultdict(set)
    for i,j in tree.overlap(tree):
        if i>=j or set(pol[i])&set(pol[j]):continue
        if T[i] in ['dress','hat','arm-1','arm1','skirt']:
            hit[T[i],T[j]].update(pol[j])
    for k,a in hit.items():
        z=min(min(pol[i]) for i,t in enumerate(T) if t==k[1])
        print('audit',k,z,sorted(x-z for x in a))
def gaps(o):
    from mathutils.bvhtree import BVHTree
    me=o.data
    pol=[list(p.vertices) for p in me.polygons];pts=[v.co for v in me.vertices]
    ids={k:sorted(set(v for i,p in enumerate(pol) if T[i]==k for v in p)) for k in box}
    for tag,base,n in [('bow',['hat'],6),('net',['dress','arm-1','skirt','portrait'],12),('shuttle',['dress','ends'],6),('ends',['dress','skirt'],6)]:
        tree=BVHTree.FromPolygons(pts,[p for i,p in enumerate(pol) if T[i] in base],all_triangles=True)
        ds=np.array([tree.find_nearest(pts[k])[3] for k in ids[tag]])
        print(tag,'min',ds.min())
        if tag=='net':
            print('shoulder distances',np.rint([[tree.find_nearest(pts[k])[3]*1000 for k in net_sections[j]] for j in range(7,11)]))
def tailor(obj,arm):
    """Pin straps by checking barycentric samples against animated dress."""
    from mathutils.bvhtree import BVHTree
    import rig
    me=obj.data;d=bpy.context.evaluated_depsgraph_get()
    loops=[tuple(p.vertices) for p in me.polygons]
    def vs():return np.array([v.co[:] for v in obj.evaluated_get(d).data.vertices])
    start=vs()
    info=[]
    for name,frame in [(None,1),('idle',20),('talk',5),('talk',46),('wave',8)]:
        rig.action(arm,name,frame);p=vs()
        mats=np.array([(arm.pose.bones[g.name].matrix@arm.data.bones[g.name].matrix_local.inverted()).to_3x3() for g in obj.vertex_groups])
        mm=np.array([sum((mats[g.group]*g.weight for g in v.groups)) for v in me.vertices])
        info.append([p,mm])
    rig.action(arm,None,1)
    for kind,base in [(['net','float0','float1','float2'],['dress','arm-1','skirt','portrait','leg-1']),(['shuttle'],['dress']),(['ends'],['skirt','dress','shuttle'])]:
        sel=np.array([v for t,v in zip(T,loops) if t in kind]);ref=[v for t,v in zip(T,loops) if t in base]
        ids=np.unique(sel);adj={i:set() for i in ids}
        for tri in sel:
            for i in tri:adj[i].update(tri)
        qs=[];moves=np.zeros_like(start)
        # Reject any inner wall of the fold lying inside the cloth
        for p,m in info:
            tree=BVHTree.FromPolygons(p,ref,all_triangles=True)
            qs.append((p,m,tree))
        probes=np.array([[1,0,0],[0,1,0],[0,0,1],[.5,0,.5],[.5,.5,0],[0,.5,.5],[1/3]*3,[.75,.25,0],[.25,.75,0],[0,.25,.75],[0,.75,.25],[.75,0,.25],[.25,0,.75]])
        tris=np.repeat(sel,len(probes),0);bc=np.tile(probes,(len(sel),1))
        limit=.0062 if kind[0]=='net' else .005
        for iteration in range(13):
            dx=np.zeros_like(moves);peak=np.zeros(len(dx))
            for p,m,tree in qs:
                pts=p[tris]+np.einsum('...ij,...j->...i',m[tris],moves[tris])
                centers=(pts*bc[:,:,None]).sum(1)
                for k,a in enumerate(centers):
                    h,n,face,dist=tree.find_nearest(a,.018)
                    if h is None:continue
                    if (Vector(a)-h).dot(n)<-.02*dist:dist=-min(.006,dist)
                    if dist>=limit:continue
                    norm=bc[k]@bc[k]
                    for idx,w in zip(tris[k],bc[k]):
                        amt=(limit-dist)*w/norm
                        if peak[idx]<amt:
                            dx[idx]=m[idx].T@np.array(n)*amt;peak[idx]=amt
            if max(peak)<.00024:break
            if kind[0]=='net':
                # Move the outer cords together with the lining.
                for ring in net_sections:
                    for i,k in enumerate([11,10,9]):
                        outer=[v for v in ring[3*i:3*i+3] if v>=0]
                        dx[outer]+=.87*dx[ring[k]]
            moves+=.7*dx
            if iteration<9:
                smooth=moves.copy()
                for k in ids:smooth[k]=moves[list(adj[k])].mean(0)
                moves=moves*.54+smooth*.46
        for k in ids:me.vertices[int(k)].co=Vector(start[k]+moves[k])
        for p,m in info:p+=np.einsum('nij,nj->ni',m,moves)
        print('drape',kind[0],np.linalg.norm(moves,axis=1).max())
    # Set a lower bound on short edges around folded hems, knots and webbing.
    e=np.array([ed.vertices[:] for ed in me.edges])
    p=np.array([v.co[:] for v in me.vertices])
    for j in range(6):
        delta=p[e[:,1]]-p[e[:,0]]
        length=np.linalg.norm(delta,axis=1)
        for k in np.where(length<.0103)[0]:
            a,b=e[k]
            fix=.5*(.0104/length[k]-1)*delta[k]
            p[a]-=fix
            p[b]+=fix
    for v in me.vertices:v.co=Vector(p[v.index])
    print('smallest edge in mm',length.min()*1000)
    me.update()
