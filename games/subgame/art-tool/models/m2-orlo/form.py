"""Orlo. Surface drawn in connected transverse loops, in millimetres.
Every appendage grows from a boundary in the parent surface."""
import bpy,bmesh,math,numpy as np
from math import pi,cos,sin,sqrt,exp,atan2
from mathutils import Vector
import rig
V=[];W=[];F=[];T=[];UV=[];boxes={}
def S(x,a,b):
    t=max(0,min(1,(x-a)/(b-a)))
    return t*t*(3-2*t)
def mix(a,b,t):
    return {a:1-t,b:t}
def add(p,w):
    V.append(np.array(p,dtype=float));W.append({w:1} if isinstance(w,str) else w)
    return len(V)-1
def tri(name,v,tex):
    F.append(v);UV.append(tex);T.append(name)
def tube(name,w,h,rows,skip=lambda r,u:False):
    boxes[name]=(w,h)
    # closed loops joined with monotone advancing fronts; seam at the back
    for k,((v,ra),(t,rb)) in enumerate(zip(rows,rows[1:])):
        n=len(ra);m=len(rb)
        if m==1:
            for j in range(n):
                tri(name,[ra[j],ra[(j+1)%n],rb[0]],[(j/n,v),((j+1)/n,v),(.5,t)])
            continue
        a=b=0
        while a<n or b<m:
            da=(a+1)*m;db=(b+1)*n
            q=[ra[a%n],ra[(a+1)%n],rb[(b+1)%m],rb[b%m]]
            uv=[(a/n,v),((a+1)/n,v),((b+1)/m,t),(b/m,t)]
            faces=[[0,1,3]] if da<db else [[0,2,3]]
            if da==db:
                def dist(i,j):return np.linalg.norm(V[q[i]]-V[q[j]])
                faces=([[0,1,2],[0,2,3]] if dist(0,2)<dist(1,3) else [[0,1,3],[1,2,3]])
            if not skip(k,a-n//2):
                for f in faces:tri(name,[q[i] for i in f],[uv[i] for i in f])
            a+=int(da<=db);b+=int(db<=da)
def ring(n,f,w):
    row=[]
    for j in range(-n//2,n//2):
        p=f(j*2*pi/n,j)
        row.append(add(p,w(p) if callable(w) else w))
    return row
def patch(rows,left,right,top,bot,s=1):
    def pt(x,y):return rows[y][(s*x+len(rows[y])//2)%len(rows[y])]
    return ([pt(i,top) for i in range(left,right)]+[pt(right,k) for k in range(top,bot)]+
            [pt(i,bot) for i in range(right,left,-1)]+[pt(left,k) for k in range(bot,top,-1)])
def rotate(p,i):return p[i:]+p[:i]
def hp(x,y,d):return [x*.77,(y-1220)*.77,1890-d*.77]
def HV(x,y,d):return add(hp(x,y,d),'head')
def head():
    # Portrait space: relief of brow, eye recess, lower lid, alar wings and tip, muzzle, mandible.
    profile=[
    (186,1.00, [950,952,957,965,980,1002,1030,1066,1110,1162,1225,1290,1350,1392,1408]),
    (250,1.02, [916,920,923,934,952,979,1010,1050,1101,1155,1225,1290,1354,1399,1414]),
    (318,1,    [918,930,946,957,965,982,1009,1040,1092,1150,1223,1287,1345,1390,1407]),
    (388,1,    [906,938,950,951,966,981,1001,1036,1080,1149,1222,1290,1352,1391,1413]),
    (436,1,    [862,928,952,958,959,966,991,1031,1084,1147,1223,1288,1342,1383,1400]),
    (482,1,    [822,855,929,947,952,970,1001,1038,1090,1147,1220,1281,1337,1375,1392]),
    (516,.965, [801,816,895,939,959,982,1014,1054,1095,1143,1216,1271,1324,1362,1373]),
    (550,.924, [811,840,918,942,971,999,1032,1073,1109,1155,1210,1264,1301,1330,1341]),
    (580,.884, [882,893,918,946,983,1012,1044,1081,1114,1153,1200,1246,1280,1305,1313]),
    (608,.816, [888,899,915,944,982,1015,1051,1089,1121,1155,1196,1236,1267,1286,1294]),
    (640,.73,  [884,891,910,939,981,1016,1054,1090,1121,1153,1190,1221,1240,1254,1260]),
    (678,.607, [894,899,923,950,982,1014,1048,1086,1120,1153,1182,1201,1219,1232,1237]),
    (715,.51,  [941,945,962,991,1020,1043,1064,1093,1123,1151,1178,1199,1214,1224,1228])]
    H=[];xcurve=[0,39,69,105,142,168,184,197,211,217,214,196,153,84,0]
    for k,(z,r,yr) in enumerate(profile):
        def point(a,j):
            i=abs(j)
            x=xcurve[i]*r
            d=z+np.interp(i,[0,3,6,8,11,14],[0,9,54,105,162,196])*max(0,1-k/10)
            if 7<=i<=11 and k<=3:
                d+=((0,-12,1,14,8) if k==0 else (-12,8,12,14,2) if k==1 else (23,8,-6,-8,0) if k==3 else (9,6,0,0,0))[i-7]
                if k==3 and i<9:x-=10
            if k in (4,5,6):d-=13*S(i,0,2)*(1-S(i,3,6))
            if k==7:d+=7*(1-S(i,0,2))
            if k==10 and i<=2:d+=i*6
            if k==12:d-=21*S(i,3,11)
            if i in [9,10,11] and 3<k<8:x-=12
            if i==1 and k==7:x=31
            if i==7 and k<4:
                x-=[7,9,10,5][k]
                d+=7 if k==3 else 0
            nape=S(i,11,13)*S(k,1,4)*S(k,11,7)
            wave=sin(1.96*i+k*.46)
            return hp((x+nape*(12+9*wave)*(14-i)/2)*(-1 if j<0 else 1),yr[i]+((-10,5,9,-17)[k] if i==7 and k<=3 else 0)+nape*(20+9*wave),d+nape*(3+6*wave))
        H.append(ring(28,point,'head'))
    for side in [-1,1]:
        for k,x,y,d in [(1,194,1048,325),(2,202,1035,394),(3,212,1046,448),(4,216,1043,492),(5,201,1011,521)]:
            V[H[k][14+7*side]]=np.array(hp(side*x,y,d))
        # Round under the ear, following the hairline to the occiput.
        for k,x,y,d in [(3,201,1080,469),(4,208,1084,499),(5,207,1090,534)]:
            V[H[k][14+8*side]]=np.array(hp(side*x,y,d))
        for k,x,y,d in [(2,210,1301,450),(3,203,1297,503),(4,196,1308,540),
                        (5,195,1305,567),(6,180,1295,593),(7,168,1289,610)]:
            V[H[k][14+11*side]]=np.array(hp(side*x,y,d))
        for k,dx,dy,dz in [(3,13,18,-3),(4,11,13,6),(5,2,6,8),(6,-5,-4,9),(7,-6,4,-2),(8,1,-3,-11)]:
            V[H[k][14+12*side]]+=.77*np.array([side*dx,dy,dz])
    def cut(k,j):
        a=abs(j+.5)
        return ((k<3 and 7<a<11) or (3<=k<8 and 8<a<11) or
                (k==7 and a<2) or (10<=k and a<2))
    tube('face',686,356,[(t,R) for t,R in zip([0,.123,.256,.391,.483,.575,.644,.718,.77,.827,.884,.944,1],H)],cut)
    # Round the bridge of the nose into the tip. Split only its meridian edges.
    for j in range(-2,3):
        a,b=H[6][j+14],H[7][j+14]
        pt=(V[a]+V[b])/2
        pt[1]-=[5,5,1][abs(j)]
        mid=add(pt,'head')
        for i in [k for k,f in enumerate(F) if a in f and b in f]:
            old=F[i];uv=UV[i]
            A,B=old.index(a),old.index(b)
            uv0=[(x+y)*.5 for x,y in zip(uv[A],uv[B])]
            tri('face',[mid if v==a else v for v in old],[uv0 if k==A else z for k,z in enumerate(uv)])
            old[B]=mid;uv[B]=uv0
    # cap band and soft turned crown
    cap=[(0,H[0])]
    for v,n,rx,ry,cy,z,tilt in [(.06,24,236,248,1190,165,104),(.33,24,235,245,1207,95,109),
                 (.405,24,249,266,1212,78,106),(.57,24,248,262,1224,35,92),
                 (.76,20,209,228,1230,9,63),(.90,14,140,160,1236,2,39)]:
        # Flatten the little patch beneath the flame to carry its
        # silhouette cleanly across the turned edge of the cap.
        push={.06:6,.33:17,.405:3,.57:6}.get(v,0)
        cap.append((v,ring(n,lambda a,j:hp(rx*sin(a),cy-ry*cos(a)-push*S(abs(a),.53,.18),z+tilt*(1-cos(a))),'head')))
    cap.append((1,[HV(0,1240,22)]));tube('cap',452,181,cap)
    # Devote more samples to the central cap panel and badge.
    for k,name in enumerate(T):
        if name=='cap':
            def focus(u,v):
                d=u-.5
                return [.5+np.sign(d)*np.interp(abs(d),[0,.0416667,.0833333,.25,.50],[0,.120,.165,.33,.5]),v]
            UV[k]=[focus(*uv) for uv in UV[k]]
    for s in [-1,1]:
        # ears: oval rim rising backwards; inner concha represented in paint
        p=patch(H,8,11,3,8,s)
        rows=[(0,rotate(p,1))]
        for v,cx,cy,cz,rx,ry,rz,n in [(.34,246,1186,561,36,72,78,12),(.63,266,1151,551,53,71,88,10),(.87,249,1118,551,43,47,65,8)]:
            def ear(a,j):
                r=-sin(a)-.24*cos(a)
                return hp(s*(cx+rx*r),cy+ry*r,cz+rz*cos(a))
            rows.append((v,ring(n,ear,'head')))
        rows.append((1,[HV(244*s,1114,551)]))
        first=len(F)
        tube('ear'+str(s),108,108,rows)
        # A continuous radial chart over the ear, including the concha.
        for k in range(first,len(F)):
            def disc(uv):
                u,v=uv;r=.5*np.interp(v,[0,.34,.63,.87,1],[1,.85,.71,.47,0])
                a=2*pi*(u-.5)
                return [.5-r*sin(a),.5+r*cos(a)]
            UV[k]=[disc(c) for c in UV[k]]
        # Grow a single low-relief curl from the hairline. The lower edge
        # rolls back under itself just above the pinna. Its front end
        # continues into the sideburn in the cheek grid.
        border=patch(H,7,11,0,3,s)
        locks=[(0,border)]
        sections=[
          (.23,[(204,1066,285),(220,1104,303),(231,1164,330),(233,1229,351),
                (216,1284,369),(217,1305,407),(224,1310,454),(220,1280,484),
                (236,1222,461),(235,1149,465),(214,1088,456),(221,1061,436),
                (214,1054,391),(202,1058,330)]),
          (.48,[(216,1082,319),(233,1135,348),(248,1190,362),(245,1256,366),
                (230,1293,384),(235,1294,432),(248,1272,479),(256,1233,479),
                (248,1128,468),(227,1098,437),(211,1066,399),(211,1069,355)]),
          (.76,[(236,1111,358),(253,1172,381),(262,1232,385),(245,1285,392),
                (263,1281,439),(276,1244,475),(254,1146,452),(231,1097,402)]),
          (.92,[(252,1156,392),(269,1221,402),(263,1254,404),
                (280,1248,449),(272,1180,445)])]
        for f,section in sections:
            locks.append((f,[HV(s*x,y,d) for x,y,d in section]))
        locks.append((1,[HV(s*282,1208,423)]))
        first=len(F)
        tube('wave'+str(s),132,122,locks)
        # A continuous chart over the crest, avoiding a pole at its tip.
        for k in range(first,len(F)):
            def lockuv(uv):
                u,v=uv
                t=(u-.125)*2*pi
                r=.5*(1-np.interp(v,[0,.23,.48,.76,.92,1],[0,.21,.41,.62,.79,1]))
                return [.5+r*sin(t),.5-r*cos(t)]
            UV[k]=[lockuv(c) for c in UV[k]]
        # The six paths run from the underside of the nose, over the
        # upper lip, then turn down outside the corners of the smile.
        rows=[(0,patch(H,0,2,7,8,s))]
        for v,pts in [
            (.14,[(30,817,568),(48,833,551),(62,873,548),(63,898,573),(45,885,587),(28,857,594)]),
            (.32,[(67,824,577),(84,844,553),(95,886,557),(80,910,580),(59,890,602),(50,854,604)]),
            (.51,[(98,840,606),(114,859,582),(120,901,585),(101,921,604),(77,901,623),(72,866,620)]),
            (.68,[(112,856,645),(133,877,627),(133,912,631),(111,928,640),(89,908,647),(89,872,650)]),
            (.83,[(113,866,682),(129,880,687),(130,906,684),(110,924,686),(95,904,680),(95,879,685)]),
            (.94,[(106,880,728),(116,897,732),(104,916,725),(94,901,719)])]:
            rows.append((v,[HV(s*x,y,d) for x,y,d in pts]))
        rows.append((1,[HV(113*s,905,759+s*5)]))
        tube('mou'+str(s),89,92,[(v,rotate(r,len(r)//2)) for v,r in rows])
    p=patch(H,-2,2,10,12)
    beard=[(0,rotate(p,8))]
    for v,cx,cy,z,rx,ry,n in [(.15,1,895,708,50,38,10),(.35,0,901,758,58,44,10),(.53,2,915,806,45,38,8),
            (.70,13,930,869,30,26,8),(.83,5,928,918,21,21,6),(.95,-11,912,971,13,14,6)]:
        beard.append((v,ring(n,lambda a,j:hp(cx+rx*sin(a),cy-ry*cos(a),z-cos(a)*min(26,ry*.65)),'head')))
    beard.append((1,[HV(7,939,1011)]))
    tube('beard',103,148,beard)
    return H[-1]
def sculpt(arm):
    used=sorted(set(x for f in F for x in f));remap={x:i for i,x in enumerate(used)}
    me=bpy.data.meshes.new('body')
    me.from_pydata([V[k]*.001 for k in used],[],[[remap[j] for j in f] for f in F])
    a=me.attributes.new('cloth','INT','FACE')
    a.data.foreach_set('value',np.array([list(boxes).index(t) for t in T],'i'))
    uv=me.uv_layers.new()
    uv.data.foreach_set('uv',np.array(UV,dtype='f').ravel())
    me.update()
    bm=bmesh.new();bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    print('boundaries',sum(e.is_boundary for e in bm.edges),'nonmanifold',sum(not e.is_manifold for e in bm.edges))
    bm.to_mesh(me);bm.free()
    for p in me.polygons:p.use_smooth=True
    me.update()
    obj=bpy.data.objects.new('body',me);bpy.context.collection.objects.link(obj)
    for b in arm.data.bones:obj.vertex_groups.new(name=b.name)
    for i,k in enumerate(used):
        for b,w in W[k].items():
            if w>.0001:obj.vertex_groups[b].add([i],float(w),'REPLACE')
    rig.bind(obj,arm)
    from collections import Counter
    print('triangles',len(F), Counter(T),'texel area',sum(w*h for w,h in boxes.values()))
    return obj
def body(neck):
    nape=ring(14,lambda a,j:[56*sin(a),-68-73*cos(a),1306+7*cos(a)],mix('neck','head',.65))
    collar=ring(16,lambda a,j:[70*sin(a),-33-76*cos(a),1247-21*cos(a)],mix('chest','neck',.58))
    tube('neck',124,65,[(0,neck),(.56,nape),(1,collar)])
    cape=[collar]
    def capew(p):
        x,y,z=p;side='R' if x>=0 else 'L'
        # The upper edge rolls onto the arm sooner than the free hem.
        # The latter can slide instead of folding into the upper arm.
        amt=S(abs(x),20,332)*(.68+.32*S(z,1260,1075))
        amt*=1-.129*S(z,1145,1069)*S(abs(x),151,285)
        amt+=.088*exp(-((z-1204)/45)**2)*S(abs(x),114,200)
        # At the back, let the full width of the scallop rise together.
        follow=S(y,82,145)*S(z,1180,1035)
        amt=amt*(1-follow)+follow*.70*min(1,abs(x)/295)
        return mix('chest','arm'+side,amt*.91)
    for k,(rx,ry,cy,z) in enumerate([(91,99,-29,1277),(123,104,0,1235),(196,124,11,1201),(242,144,14,1149),(306,166,6,1070),(283,150,6,1076),(116,102,7,1060)]):
        def point(a,j):
            f=abs(j)
            d=[15,-9,4,-24,-29,-9,10,-19,-11,-47,-69,-72,-55][f]
            if k<2:d=-29*cos(a)-10*exp(-(f/1.8)**2)
            if k in [2,3]:d=(-14*cos(a)+d*.21)
            if k==6:d=-35*S(f,7,12)
            fl=1+(.026*cos(a*8+.3)+.011*sin(a*5))*S(k,1,4)
            return rx*sin(a)*fl,cy-ry*cos(a)*fl,z+d
        cape.append(ring(24,point,capew))
    tube('mantle',428,166,list(zip([0,.071,.183,.36,.55,.88,.944,1],cape)),lambda k,j:k==6 and 4<abs(j+.5)<8)
    # ease the hem across the two visible scallops on each quadrant
    for j in [0,1,2,3,9,10]:
        for side in (-1,1):
            a=cape[5][(12+j*side)%24];b=cape[5][(12+(j+1)*side)%24]
            pt=(V[a]+V[b])/2
            pt[:2]*=1.029
            pt[2]-=[8,7,8,4,4,3,4,3,6,4,4][j]
            mid=add(pt,capew(pt))
            for i in [k for k,f in enumerate(F) if a in f and b in f]:
                old=F[i];uv=UV[i]
                A,B=old.index(a),old.index(b)
                uv0=[(x+y)*.5 for x,y in zip(uv[A],uv[B])]
                tri('mantle',[mid if v==a else v for v in old],[uv0 if k==A else z for k,z in enumerate(uv)])
                old[B]=mid;uv[B]=uv0
    coat=[cape[-1]]
    def coatw(p):
        x,y,z=p
        if z>825:return mix('spine','chest',S(z,836,1040))
        spine=S(z,710,856)
        r=S(x,-94,94);l=1-r
        legs=S(z,770,553);knee=S(z,506,283)
        return dict(spine=spine,hips=(1-spine)*(1-legs),legL=legs*l*(1-knee),legR=legs*r*(1-knee),shinR=legs*r*knee,shinL=legs*l*knee)
    for k,(rx,ry,cy,z) in enumerate([(113,101,9,982),(102,89,21,800),(113,98,13,700),(134,111,7,541),(157,124,2,386),(196,148,0,224),(178,128,0,233)]):
        def point(a,j):
            # curved flare and deep return of the vent
            f=S(k,1,5);sc=1+f*.035*cos(a*8+.31)+.016*sin(a*6+.5*k)
            x=rx*sin(a)*sc
            y=cy-ry*cos(a)*sc
            d=f*(5*cos(7*a)+10*cos(a)-6)
            if j==0:x=13*(1-f);y+=f*52;d+=f*15
            if abs(j)==1:x=(1 if j>0 else -1)*(28+14*f)+13*(1-f);y-=f*10
            return (x,y,z+d)
        coat.append(ring(20,point,coatw))
    tube('coat',422,357,list(zip([0,.09,.307,.418,.604,.787,.966,1],coat)))
    # two legs branch at the underside of the turned hem
    bridge=add((0,-2,266),{'shinL':.5,'shinR':.5})
    for s in [-1,1]:
        leg([coat[-1][(10+s*j)%20] for j in range(10,-1,-1)]+[bridge],s)
        sleeve(rotate(patch(cape,4,8,6,7,s),5),s)
def leg(start,s):
    side='R' if s==1 else 'L'
    # counterclockwise from rear, positive x points outward
    rows=[(0,rotate(start[::-1],-2))]
    for v,rx,ry,cy,z in [(.103,49,55,1,221),(.17,49,51,1,195),(.21,63,68,2,194),
                        (.39,62,67,3,132),(.438,48,54,0,135),(.52,52,67,-11,104),
                        (.64,69,132,-67,83),(.76,75,145,-73,46),(.845,78,148,-74,30),(.944,76,146,-74,1)]:
        def foot(a,j):
            f=S(v,.51,.85)
            toe=cos(a)
            # round square last, welt and incised arch
            yy=cy-ry*toe*(1+f*.22*sin(a)**2)
            xx=86+rx*sin(a)*(1+f*(.26*toe**2+.115*toe-.105))+f*(11*toe+10)
            zz=z
            if v==.39 or v==.438:zz+=12*toe-8*sin(a)**2
            if v==.64:zz+=9*cos(2*a)-7*toe
            if v>.8:zz+=(7 if toe>.87 else -1 if v>.89 else 1)
            return [s*xx,yy,zz]
        rows.append((v,ring(6 if v==.103 else 10,foot,mix('shin'+side,'foot'+side,S(z,178,69)))))
    rows.append((1,[add((s*92,-55,0),'foot'+side)]))
    tube('boot'+side,151,174,rows)
def sleeve(start,s):
    side='R' if s==1 else 'L'
    A='arm'+side;B='fore'+side;D='hand'+side
    rows=[(0,start)]
    for t,rx,ry in [(178,50,53),(211,49,50),(235,57,56),(256,49,53),(303,52,52),(364,67,65),(396,68,67),(402,37,38)]:
        def pt(a,j):
            u=rx*sin(a)*(1+.04*cos(3*a+t*.07))
            return [s*(164.5+.505*t+.863*u),-max(t-224,0)*.062-ry*cos(a),1142-.862*t+.505*u]
        rows.append(((t-98)/304,ring(10,pt,mix(A,B,S(t,152,294)))))
    tube('sleeve'+side,146,176,rows)
    wrist=rows[-1][1]
    # palm loop. lateral axis across the back of the hand, from thumb to little finger
    hand=[wrist]
    def local(t,u,v):
        angle=.53*S(t,-38,56)
        u,v=u*cos(angle)+v*sin(angle),v*cos(angle)-u*sin(angle)
        return [s*(380+.5*t+.865*u),-14-.05*t+v,775-.865*t+.50*u]
    # order from back toward inner side
    for t,r,w in [(0,29,35),(46,36,52),(89,29,53)]:
        def pt(a,j):
            return local(t-8*cos(a),r*sin(a)+.08*t,-w*cos(a))
        hand.append(ring(10,pt,mix(B,D,S(t,-36,42))))
    # reposition base of fingers as four continuous knuckles
    end=hand[-1]
    for j,(u,y) in enumerate([(0,51),(-14,37),(-17,13),(-18,-13),(-16,-36),(0,-52),(18,-36),(20,-13),(19,13),(16,37)]):
        V[end[j]]=np.array(local(94-y*.16,u+8,y))
    tube('palm'+side,110,82,list(zip([0,.23,.608,1],hand)),lambda k,j:k==1 and -2<j+.5<0)
    thumb=[(0,rotate(patch(hand,-2,0,1,2),5))]
    for v,t,u,y,r in [(.32,55,-35,-57,18),(.64,85,-45,-65,18),(.89,108,-51,-61,16)]:
        thumb.append((v,ring(6,lambda a,j:local(t-6*cos(a),u+r*sin(a),y-r*cos(a)),D)))
    thumb.append((1,[add(local(119,-54,-55),D)]))
    tube('thumb'+side,44,51,thumb)
    # four curled fingers. webs share a transverse edge
    for k in range(4):
        ids=[[0,1,9],[9,1,2,8],[8,2,3,7],[7,3,4,5,6]][k]
        row=[end[i] for i in ids]
        if k==0:row=rotate(row,0)
        yy=[39,13,-13,-39][k];size=[.75,.95,1,.89][k]
        t0=94-yy*.16
        fingers=[(0,row)]
        for v,t,dx,r in [(.39,44,-.75,14),(.86,82,-13,13)]:
            def finger(a,j):
                return local(t0+size*t+sin(a+.78)*r*.31,8+dx+r*sin(a+.78),yy*(1+.092*v)-r*cos(a+.78))
            fingers.append((v,ring(4,finger,D)))
        fingers.append((1,[add(local(t0+size*91,-16,yy*1.085),D)]))
        tube('finger'+side+str(k),31,48,fingers)
def lamp():
    # Measure along the centre line of the old pole, including its slight lean.
    def P(x,y,z):return (339+x,-131+.0197*z+y,z)
    shaft=[]
    def bend(x,z,r,theta,n=6):
        # Transport the section around the curved brass arm.
        t=math.radians(theta)
        return ring(n,lambda a,j:P(x+r*sin(a)*cos(t),-r*cos(a),z-r*sin(a)*sin(t)),'root')
    for z,r in [(0,32),(26,32),(54,19),(1710,19)]:
        shaft.append((z/2240,bend(0,z,r,0)))
    # More sections along the visible sweep of the hook.
    for v,x,z,r,theta in [(.88,0,1986,17,0),(.897,5,2015,16,20),(.913,21,2040,16,44),
            (.929,46,2057,16,66),(.945,74,2064,16,90),(.96,101,2062,16,108),
            (.974,124,2054,16,124),(.987,139,2042,16,149),(1,144,2023,17,180)]:
        shaft.append((v,bend(x,z,r,theta,4)))
    base=shaft[0][1]
    for j in range(1,5):
        tri('sole',[base[0],base[j],base[j+1]],[(.5+.5*sin(i*pi/3),.5+.5*cos(i*pi/3)) for i in [0,j,j+1]])
    boxes['sole']=(22,22)
    tube('pole',52,484,shaft)
    # The lantern hangs directly from the last section of the crook.
    # The eaves return to a softly bowed chamber over the burner.
    rows=[(0,shaft[-1][1])]
    for v,z,r,n in [(.091,2016,44,8),(.207,1993,86,10),(.271,1967,110,12),(.33,1950,108,12),
                    (.39,1954,66,8),(.57,1889,75,8),(.735,1824,61,8),(.795,1820,81,8),
                    (.854,1801,79,8),(.94,1775,40,6)]:
        rows.append((v,bend(144,z,r,180,n)))
    rows.append((1,[add(P(144,0,1763),'root')]))
    tube('lantern',120,130,rows)
