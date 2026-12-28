"""Hand-laid rings, branches and lofts in millimetres. All part borders share indices."""
from math import *
import numpy as np
import bpy, bmesh
from collections import Counter
import __main__ as main
P=[]; W=[]; F=[]; UV=[]; parts=[]; charts={}
def V(x,y,z,w):
    P.append((x,y,z)); W.append(w if isinstance(w,dict) else {w:1.})
    return len(P)-1
def blend(a,b,t):
    t=max(0,min(1,t))
    return {k:v for k,v in [(a,1-t),(b,t)] if v>.00001}
def face(v,uv,part):
    F.append(tuple(v)); UV.append(uv); parts.append(part)
def tube(name,rows,box,start=0,vs=None,skip=None,tip=None,uvx=None):
    x,y,w,h=box; charts[name]=box
    n=len(rows[0]); nr=len(rows)
    if vs is None: vs=np.linspace(0,1,nr+(tip!=None))
    assert len(vs)==nr+(tip!=None), (name,nr,len(vs))
    def pt(i,j):
        return (x+w*(i/n if uvx==None else uvx(i/n)),y+h*vs[j])
    for j in range(nr-1):
        l,r=rows[j:j+2]
        assert len(r)==n,(name,j,len(r),n)
        for i in range(n):
            a=(i+start)%n;b=(a+1)%n
            if skip and skip(j,a):continue
            face([l[a],l[b],r[b],r[a]],[pt(i,j),pt(i+1,j),pt(i+1,j+1),pt(i,j+1)],name)
    if tip!=None:
        for i in range(n):
            face([rows[-1][(i+start)%n],rows[-1][(i+1+start)%n],tip],
                 [pt(i,nr-1),pt(i+1,nr-1),pt(i+.5,nr)],name)
def rim(rows,a,b,j,k,s=1):
    n=len(rows[j])
    return [rows[j][i*s%n] for i in range(a,b)]+[rows[l][b*s%n] for l in range(j,k)]+[rows[k][i*s%n] for i in range(b,a,-1)]+[rows[l][a*s%n] for l in range(k,j,-1)]
def rotate(r,i,d=1):
    return [r[(i+j*d)%len(r)] for j in range(len(r))]
def circ(n):
    for i in range(n):
        a=i*2*pi/n
        yield i,sin(a),cos(a)
def softbox(x,p=.82):
    return copysign(abs(x)**p,x)
def gauss(a,b=0):
    return exp(-a*a-b*b)
def trunk():
    global hip, body
    hip=[]
    for j,(z,rx,ry,cy) in enumerate([(426,224,142,5),(474,221,149,3),(502,214,146,0),(521,207,138,-2)]):
        r=[]
        for i,u,c in circ(24):
            dz=(-31*c**8+9*abs(u)) if j==0 else 0
            z1=z+dz
            w=blend('hips','leg'+('R' if u>0 else 'L'),(.48 if j==0 else .15 if j==1 else 0)*min(1,abs(u)*2.9))
            r.append(V(rx*u,cy-ry*c,z1,w))
        hip.append(r)
    tube('hips',hip,(6,591,486,79),-6,[0,.43,.75,1],lambda j,i:i in (11,12))
    body=[hip[-1]]
    for j,(z,rx,ry,cy) in enumerate([
        (525,221,151,-3),(541,231,160,-6),(565,233,163,-8),(590,220,159,-7),
        (646,209,151,-5),(714,196,145,-3),(764,213,149,-6),(826,227,152,-6),
        (886,227,142,-3),(930,201,122,0),(945,171,112,0),(961,139,101,0),
        (971,117,93,-1),(977,99,84,-1),(990,91,86,-4)],1):
        r=[]
        for i,u,c in circ(24):
            a=i*2*pi/24; front=max(0,c)
            x=rx*u;y=cy-ry*c;zz=z
            if j<6:
                zz+=(-13*front**4 +4*sin(a*3+.5))*min(1,j/2.2)+6*sin(a*4-.5)*(j in (3,4))
                x+=sin(a*3+.45)*(3 if j==3 else 1)
                y+=4*c*sin(a*5)*(j in (3,4))
            if 6<=j<=10:
                if abs(u)>.96: x*=.96
                if j==8:zz-=32*front**6
                if j==6: zz+=10*c*c
                if j==10:zz+=9*abs(u)
            if 9<=j<=14:
                # the shell rolls back at the lapels, then returns into the neck
                cols=min(i,24-i)
                shift=([64,42,16,0] if j==9 else [96,65,31,12] if j==10 else [94,61,23,11] if j==11 else [87,54,31,5] if j==12 else [69,48,24,4] if j==13 else [43,25,12,2])
                if cols<4:zz-=shift[cols]
                if j==10:y-=27*front**6
                if j==10 and cols==3:zz-=3
                if j==11:
                    x*=1.03;y-=front*(39 if cols==0 else 35 if cols==1 else 31 if cols==2 else 21 if cols==3 else 13)
                    zz-=8
                if j==12:
                    y-=front*(23 if cols<=2 else 12)
                if j==13:y-=front*9
            w=blend('hips','chest',(zz-523)/164)
            if j>=13:w=blend('chest','head',[.08,.31,.75][j-13])
            if 6<=j<=10 and abs(u)>.85:
                w=blend('chest','arm'+('R' if u>0 else 'L'),(.12+.19*(j-6)/4)+.22*(abs(u)-.865)/.135)
            r.append(V(x,y,zz,w))
        body.append(r)
    tube('shirt',body,(6,352,610,227),-6,[0,.035,.075,.131,.186,.289,.427,.535,.657,.77,.842,.891,.934,.955,.97,1],lambda j,i:6<=j<10 and (4<=i<8 or 16<=i<20))
    # Tail grows out of the seat
    rr=[rotate(rim(hip,11,13,0,3),1)]
    for y,cz,rx,rz,w in [(159,469,47,44,.26),(181,465,69,65,.68),(214,463,79,77,.97),(244,466,74,71,1),(270,471,54,52,1),(284,474,31,30,1)]:
        rr.append([V(-u*rx*(1+.028*sin(i*4.1)),y,cz-rz*c+sin(i*2.35)*4,blend('hips','tail',w)) for i,u,c in circ(16)])
    tube('tail',rr[1:],(504,591,112,79),vs=[.142,.31,.465,.61,.75,.89,1],tip=V(0,292,476,'tail'))
    zipper('tail',rr[0],rr[1],0,.142)
def legs(s):
    sign='R' if s==1 else 'L'
    thigh='leg'+sign; shin='shin'+sign
    if s==1:
        global gusset
        gusset=[V(0,y,z,'hips') for y,z in [(74,383),(0,378),(-72,382)]]
    base=rotate([hip[0][s*i%24] for i in range(13)]+gusset,2)
    rr=[base]
    for j,(z,cx,rx,ry,cy,t) in enumerate([
        (367,118,102,131,5,0),(324,122,95,116,3,.025),(281,124,90,102,-3,.2),
        (255,125,94,100,-6,.47),(234,125,89,91,-3,.67),(211,126,94,94,-1,.9),
        (181,127,88,90,0,1),(165,127,80,82,0,1),(161,127,94,94,0,1),
        (148,127,95,94,0,1),(120,127,91,90,0,1),(115,127,78,79,0,1)],1):
        row=[]
        for i,u,c in circ(16):
            a=2*pi*i/16
            dz= (u*12+sin(3*a+s)*8)*(1 if j in (3,4) else .44 if j==5 else .35 if j in (1,2,6) else .13)
            r=4*sin(3*a+s)*(j in (3,5,6))
            px=127+(cx-127)+u*(rx+r);py=cy-c*(ry+r)
            if j==1 and u<0:px+=4*u
            row.append(V(px*s,py,z+dz,blend(thigh,shin,t)))
        rr.append(row)
    off=6 if s==1 else 297
    tube('pant'+sign,rr,(off,682,279,164),8,[0,.18,.31,.44,.53,.60,.69,.77,.81,.845,.89,.965,1])
    rr=[rr[-1]]
    for j,(z,rx,ry,cy) in enumerate([(106,72,77,-2),(95,78,96,-15),(86,85,117,-33),(67,91,135,-49),
            (48,94,146,-55),(36,95,147,-54),(28,99,150,-54),(10,98,149,-54),(0,92,144,-54),(0,63,96,-54)]):
        row=[]
        for i,u,c in circ(16):
            xx=rx*softbox(u,.8)*(1+.095*c)
            yy=cy-ry*softbox(c,.86)
            row.append(V(s*(130+xx-yy*.06),yy+(xx*.06),z+(4*u*u if j in [1,2,3] else 0),shin))
        rr.append(row)
    tube('shoe'+sign,rr,(off,858,279,160),-4,[0,.053,.15,.284,.41,.50,.58,.622,.70,.75,.855,1],tip=V(133*s,-54,0,shin))
def arms(s):
    L='R' if s==1 else 'L'
    b='arm'+L; e='fore'+L; h='hand'+L
    boxx=628+(201 if s==-1 else 0)
    rr=[rotate(rim(body,4,8,6,10,s),14,-1)]
    for i,u,c in circ(16):
        # Shape the armhole on the bias.
        P[rr[0][i]]=(s*(201+u*23-10*c*c),-72*c,858+u*77)
        W[rr[0][i]]=blend('chest',b,.34+.094*u)
    for j,(x,y,z,rx,ry,tilt,t) in enumerate([
        (252,0,846,80,80,1.02,0),(269,0,801,83,86,.71,0),(283,0,767,87,93,.50,.015),
        (296,0,740,90,98,.47,.09),(300,0,728,89,96,.46,.17),
        (299,0,727,63,64,.46,.18),(294,0,696,60,65,.34,.37),
        (301,0,660,60,64,.24,.66),(316,-1,608,59,64,.21,.94),
        (332,-3,542,54,57,.19,1),(343,-7,484,52,58,.19,-.21),
        (349,-9,455,58,68,.15,-.6),(352,-11,418,62,75,.07,-.96),
        (353,-10,387,58,72,0,-1)],1):
        row=[]
        for i,u,c in circ(16):
            xx=x+u*rx*cos(tilt); zz=z+u*rx*sin(tilt)
            if j==1:zz+=3*u
            if j in (2,3,4,5): xx+=7
            if j>=11: xx+=c*6
            if j==14: zz+=7*c*c
            w=blend(b,e,t) if t>=0 else blend(e,h,-t)
            if j==1:w=blend('chest',b,.70+.1*u)
            if j==2:w=blend('chest',b,.91+.04*u)
            row.append(V(s*xx,y-c*ry,zz,w))
        rr.append(row)
    tube('arm'+L,rr,(boxx,352,189,252),8,[0,.085,.17,.263,.324,.358,.405,.47,.54,.636,.749,.832,.897,.951,1],
         lambda j,i: 11<=j<13 and 13<=i<15)
    # A rotated palm with a short opposing thumb
    r=[rotate(rim(rr,13,15,11,13),1)]
    for x,y,z,a,d in [(312,-101,426,20,22),(312,-110,400,25,26),(313,-114,380,23,22),(320,-112,365,15,16)]:
        r.append([V((x+(-c*.75+u*.66)*a)*s,y+(-c*.66-u*.75)*d,z+c*(14 if z==426 else 7),blend(e,h,.94 if z==426 else 1)) for i,u,c in circ(8)])
    def box(k):
        return (628+(201 if s==-1 else 0)+(k%2)*101,616+129*(k//2),88,117)
    tube('thumb'+L,r,box(0),4,tip=V(332*s,-108,355,h))
    palm=rr[-1]
    p1=V(348*s,-37,381,h); p2=V(348*s,17,379,h)
    rims=[[palm[i] for i in [14,15,0,1,2,3]]+[p1,palm[13]],
          [p1,palm[3],palm[4],palm[5],p2,palm[11],palm[12],palm[13]],
          [p2]+[palm[i] for i in range(5,12)]]
    for k,(r,y,z) in enumerate(zip(rims,[-56,-8,39],[305,299,309])):
        f=[rotate(r,2) if k==0 else r]
        for j,(x,zz,rx,ry,tilt) in enumerate([(359,364,46,22,.028),(352,z+28,40,22,-.23),(338,z+12,30,21,-.64),(326,z+7,18,15,-.92)]):
            f.append([V(s*(x-k*4+u*rx*cos(tilt)),y-ry*c,zz+u*rx*sin(tilt),h) for i,u,c in circ(8)])
        tube('digit'+str(k)+L,f,box(k+1),4,tip=V(s*(314-k*4),y,z+10,h))
def build():
    trunk()
    for s in [1,-1]:legs(s); arms(s)
    head()
    relax()
    spacing()
    assign()
def assign():
    m=bpy.data.meshes.new('soft')
    m.from_pydata(np.array(P)*.001,[],F)
    m.update()
    uv=m.uv_layers.new(name='Paint')
    for f,coords in zip(m.polygons,UV):
        f.use_smooth=True
        for l,(x,y) in zip(f.loop_indices,coords):uv.data[l].uv=(x/1024,1-y/1024)
    bm=bmesh.new();bm.from_mesh(m)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    print('MESH',len(P),'vertices',sum(len(f)-2 for f in F),'tris',Counter(parts),'nonmanifold',sum(not e.is_manifold for e in bm.edges),'volume',bm.calc_volume(signed=True))
    from mathutils.bvhtree import BVHTree
    tree=BVHTree.FromBMesh(bm)
    bugs=[]
    bm.faces.ensure_lookup_table()
    for a,b in tree.overlap(tree):
        if a<b and not set(F[a]).intersection(F[b]): bugs.append((parts[a],parts[b],a,b))
    print('Intersections',len(bugs),Counter((a,b) for a,b,i,j in bugs),bugs[:10])
    assert not bugs and all(e.is_manifold for e in bm.edges)
    bm.to_mesh(m);bm.free()
    m.update()
    if "raw" not in main.args:
        import bind
        bind.fit(m,W)
    obj=main.old
    obj.data=m
    obj.vertex_groups.clear()
    groups={b.name:obj.vertex_groups.new(name=b.name) for b in main.rig.data.bones}
    for i,w in enumerate(W):
        for g,weight in w.items():groups[g].add([i],weight,'REPLACE')
    if 'paint' in main.args or 'all' in main.args:
        import finish
        finish.finish(obj)
    else:
        main.row(obj,[0,-64,180,90,34],'tmp/form.png',2000,800,1)
def zipper(name,one,two,v0,v1):
    x,y,w,h=charts[name]
    i=j=0;n=len(one);m=len(two)
    while i<n or j<m:
        a,b=(i+1)*m,(j+1)*n
        q=[one[i%n]];u=[i/n];v=[v0]
        if a<=b:i+=1;q.append(one[i%n]);u.append(i/n);v.append(v0)
        if b<=a:q.append(two[(j+1)%m]);u.append((j+1)/m);v.append(v1)
        q.append(two[j%m]);u.append(j/m);v.append(v1)
        if b<=a:j+=1
        face(q,[(x+w*U,y+h*V) for U,V in zip(u,v)],name)
def head():
    global skull
    skull=[body[-1]]
    prof=[(988,108,119,-14),(1003,146,150,-17),(1029,182,171,-16),
       (1063,211,180,-14),(1087,225,187,-12),(1108,232,192,-9),
       (1130,232,196,-6),(1152,225,198,-3),(1173,217,197,0),
       (1198,209,192,4),(1227,202,188,5),(1257,191,178,7),
       (1285,177,160,7),(1311,157,139,9),(1332,136,115,10),
       (1347,120,92,11),(1359,113,68,11)]
    for j,(z,rx,ry,cy) in enumerate(prof,1):
        r=[]
        for i,u,c in circ(32):
            a=i*2*pi/32
            xx=u*rx; yy=cy-ry*c; zz=z
            if j<=4:zz-=(12 if j<4 else 7)*max(0,c)**2
            if c>0:
                # the broad paired muzzle, brow bone, sockets and domed lids
                ax=abs(xx)
                yy-=43*gauss((ax-32)/61,(z-1122)/48)+12*gauss(ax/33,(z-1163)/69)
                yy-=17*gauss((ax-126)/57,(z-1130)/42)
                yy+=12*gauss((ax-85)/63,(z-1200)/54)
                yy-=38*gauss((ax-88)/42,(z-1213)/49)
                yy-=8*gauss((ax-93)/65,(z-1281)/23)
                if j in [5,6,7]: zz+=14*gauss((ax-102)/34)
                if j in [6,7,8,9] and min(i,32-i)==1:xx*=.85
                if j in (3,4):zz+=(23 if j==3 else 10)*gauss(ax/45)
                if j==5:zz+=5*gauss(ax/33)
                if j in [3,4,5] and min(i,32-i)==1:xx*=.8
                if j in [9,10,11,12,13]:
                    shift=[0,0,4,9,8,0,0,0,0]
                    xx+=copysign(shift[min(i,32-i)],xx)
            k=min(abs(i-8),abs(i-24))
            if k<=3 and 3<=j<=10:
                d={3:0,4:10,5:27,6:12,7:43,8:13,9:35,10:0}[j]
                f=[1,.68 if c>0 else .40,.27 if c>0 else .04,0][k]
                xx+=copysign(d*f,xx);zz+=f*d*.77; yy-=d*f*.55
            if j in (13,14) and abs(xx)<70 and c>0:zz+=11*(1-abs(xx)/100)
            if c>0:yy-=22*gauss((z-1267)/58)*c+4*gauss((z-1153)/27)*c
            # A reflected sweep in the cheek and softened jaw under the teeth.
            if 1<=j<=3:
                yy-=max(0,c)**4*[0,12,12,7][j]
                zz+=(1-max(0,c))*[0,5,3,0][j]
                if j==1:
                    zz+=9*max(0,-c)+9*max(c,0)**4
                    yy+=max(c,0)**4*11
                if j==2:yy+=7*max(c,0)**4;zz+=3*max(c,0)**4
                if j==3:zz-=6*max(c,0)**4
            if 3<=j<=12:
                # the side tufts comb back toward the ears
                q=gauss((j-7)/4)*max(0,(abs(u)-.64)/.36)
                xx*=1-.039*q
                yy+=q*29
            if j>=15:zz+=((j-14)**2)*(1-abs(u)*1.8)
            if j==17:xx*=.99;zz-=6*abs(u)
            r.append(V(xx,yy,zz,blend('chest','head',.9 if j==1 else 1)))
        skull.append(r)
    def holes(j,i):
        j+=1
        return (i in (31,0) and (3<=j<5 or 7<=j<9)) or (13<=j<15 and -2<=(i+16)%32-16<2) or (15<=j<17 and i in (31,0))
    # Allocate more linear resolution around eyes, cheeks and temples.
    def bias(t):return min(t,.5)*1.23+max(t-.5,0)*.77
    tube('face',skull[1:],(6,6,708,334),-8,
         [.054,.098,.157,.222,.289,.35,.414,.482,.546,.61,.684,.75,.807,.862,.911,.96,1],
         holes,uvx=bias)
    # bridge the neck with the same biased distribution
    zipper('face',rotate(skull[0],-6),rotate(skull[1],-8),0,.054)
    for n in range(len(UV)-1,-1,-1):
        if min(y for x,y in UV[n])>6.1:break
        UV[n]=[(6+708*bias((x-6)/708),y) for x,y in UV[n]]
    # Soft triangular nose and the two central incisors
    r=[rotate(rim(skull,-1,1,7,9),1)]
    for z,y,rx,rz in [(1155,-257,41,22),(1155,-265,37,21),(1156,-271,24,16)]:
        r.append([V(u*rx*(1-.53*c),y+6*c,z-rz*c,'head') for i,u,c in circ(8)])
    tube('nose',r,(588,875,111,64),4,tip=V(0,-275,1157,'head'))
    r=[rotate(rim(skull,-1,1,3,5),5,-1)]
    for z,y,rx,ry in [(1072,-225,31,15),(1053,-223,31,14),(1043,-219,27,12)]:
        r.append([V(softbox(u,.54)*rx,y-softbox(c,.54)*ry,z+u*u*4,'head') for i,u,c in circ(8)])
    tube('teeth',r,(588,951,111,67),4,tip=V(0,-218,1040,'head'))
    # Two swept forelocks lofted directly from the crown
    for k in [0,1]:
        r=[rotate(rim(skull,-2 if not k else -1,2 if not k else 1,13 if not k else 15,15 if not k else 17),2 if not k else 1)]
        dat=([(7,-154,1339,53,30,-.21),(5,-178,1355,37,31,-.79),(-37,-191,1355,26,29,-1.48),(-75,-172,1347,25,23,-1.66),(-98,-155,1349,18,16,-1.39)] if k==0 else
             [(13,-83,1363,43,32,.12),(17,-95,1386,36,29,-.38),(-3,-110,1398,21,26,-1.14),(-26,-117,1403,14,18,-1.54)])
        for x,y,z,rx,ry,theta in dat:
            if k:
                r.append([V(x+u*rx*cos(theta),y-ry*c,z-u*rx*sin(theta)-9*c,'head') for i,u,c in circ(len(r[0]))])
            else:
                angle=[.13,.69,1.50,1.89,2.11][len(r)-1]
                r.append([V(x+u*rx*cos(angle),y-u*rx*sin(angle)-c*7,z-ry*c+u*8,'head') for i,u,c in circ(12)])
        tip=V(-118,-133,1369,'head') if k==0 else V(-50,-119,1400,'head')
        tube('lock'+str(k),r,(711+160*k,875,147,143),len(r[0])//2,tip=tip)
    bridge=V(0,10,1372,'head')
    for s in [-1,1]:
        ear(s,rotate([skull[-1][s*i%32] for i in range(17)]+[bridge],4))
def ear(s,r):
    L='R' if s>0 else 'L'
    earbone='ear'+L
    if s==-1:
        path=[(94,5,1372,48,41,.08),(106,4,1403,55,41,.22),(120,3,1438,66,45,.22),
           (131,2,1492,78,51,.18),(140,1,1558,86,55,.1),(145,-1,1620,86,54,.03),
           (145,-5,1679,79,49,-.05),(141,-10,1728,65,41,-.10),(137,-16,1760,49,33,-.14),
           (133,-22,1778,30,23,-.16)]
        tip=(130,-28,1000*main.reference_height)
    else:
        path=[(95,7,1372,48,42,.11),(106,6,1404,55,41,.35),(120,13,1431,63,45,.41),
            (137,20,1469,68,48,.60),(159,29,1492,67,50,1.04),(186,41,1501,67,53,1.55),
            (213,56,1493,66,56,2.03),(234,69,1476,66,56,2.40),(253,80,1450,62,55,2.62),
            (266,88,1422,51,45,2.7),(271,92,1403,32,28,2.72)]
        tip=(274,95,1390)
    rows=[]
    for j,(x,y,z,rx,ry,theta) in enumerate(path):
        ring=[]
        if s>0:rx*=1-.27*gauss((j-5)/2.4)
        for i,u,c in circ(14):
            # Fold the rim back around the pink ear well
            roll=(.13 if s<0 else .44)*min(1,(j+.4)/3.5)
            concave=(.78 if s<0 else .71)*min(1,(j+.2)*.45,(len(path)-j)*.45)
            if s>0:concave*=max(0,(6-j)/3) if j>3 else 1
            dx=rx*u*cos(theta)
            dy=-ry*c+ry*concave*max(0,c)**6
            xx=x+dx*cos(roll)-dy*sin(roll)
            yy=y+dy*cos(roll)+dx*sin(roll)
            ring.append(V(s*xx,yy,z-rx*u*sin(theta),blend('head',earbone,[.25,.66,.92,1][min(j,3)])))
        rows.append(ring)
    tube('ear'+L,rows,(726+152*(s>0),6,140,334),7,np.linspace(.081,1,len(rows)+1),tip=V(tip[0]*s,tip[1],tip[2],earbone))
    zipper('ear'+L,rotate(r,9),rotate(rows[0],7),0,.081)

def relax():
    # Smooth the armpits and shoulder crowns; round the rim at the cheek
    # with a second row of vertices where the fur sweeps into a point.
    ns=[set() for p in P]
    for f in F:
        for a,b in zip(f,f[1:]+f[:1]):
            ns[a].add(b);ns[b].add(a)
    initial=np.array(P)
    for i,(x,y,z) in enumerate(P):
        w=0
        if 721<z<960 and abs(x)>145:w=.39
        if 374<z<453 and abs(x)>260:w=.30
        if 410<z<474 and abs(x)<54 and y<110:w=.17
        if 1353<z<1401 and abs(x)<116:w=.27
        if 998<z<1280 and abs(x)>174:w=.23
        if w and ns[i]:
            P[i]=tuple(initial[i]*(1-w)+initial[list(ns[i])].mean(axis=0)*w)
    cuts={}
    for s in [1,-1]:
        for j in [5,7,9]:
            for k in range(6,11):
                for op in ([-1,1] if j!=5 else [1,-1]):
                    n=skull[j][k*s%32];o=skull[j+op][k*s%32]
                    a,b=np.array(P[n]),np.array(P[o])
                    scale=[0,.54,1,.33,0][k-6]
                    v=a*.48+b*.52
                    v[0]-=s*scale*(4.1 if op==1 else -4.2)
                    v[2]-=scale*(5.4 if op==1 else 5.9)
                    cuts[frozenset((n,o))]=V(*v,'head')
    for f in range(len(F)):
        if parts[f]!='face':continue
        inds=[];uvs=[];loc=[]
        l=F[f]
        for k,(a,b) in enumerate(zip(l,l[1:]+l[:1])):
            inds.append(a);uvs.append(UV[f][k])
            q=cuts.get(frozenset((a,b)))
            if q!=None:
                loc.append(len(inds));inds.append(q)
                uvs.append(tuple(np.mean([UV[f][k],UV[f][(k+1)%len(l)]],0)))
        if not loc:continue
        k=loc[0];j=loc[1] if len(loc)>1 else (k+2)%len(inds)
        a,b=sorted((k,j))
        F[f]=tuple(inds[a:b+1]);UV[f]=uvs[a:b+1]
        face(inds[b:]+inds[:a+1],uvs[b:]+uvs[:a+1],'face')

def spacing():
    # Maintain minimum edge length through the roundovers on the soles, etc.
    E=np.array(sorted({tuple(sorted((i,j))) for f in F for i,j in zip(f,f[1:]+f[:1])}))
    p=np.array(P)
    for _ in range(10):
        vec=p[E[:,1]]-p[E[:,0]]
        d=np.linalg.norm(vec,axis=1);tiny=d<8.42
        if not np.any(tiny):break
        offset=vec[tiny]*(.5*(8.43/d[tiny]-1))[:,None]
        np.add.at(p,E[tiny,0],-offset);np.add.at(p,E[tiny,1],offset)
    P[:]=p.tolist()
