"""Hand lofted cage. Measurements in mm. Panels share their actual boundary
vertices (including the lead gauntlets, the hair curtain and the folded skirt)."""
import bpy, bmesh
from rig import *

def blend(a,b,t):return {a:1-t,b:t}
def edge(i,j):return (min(i,j),max(i,j))
def section(t):
    a=t*pi/8
    return sin(a),cos(a)
def box(t):
    u,w=section(t)
    return np.clip(u*1.24,-1,1),np.clip(w*1.24,-1,1)

class Skin:
    def __init__(self):
        self.P=[];self.weights=[];self.uvp=[];self.faces=[];self.seams=set();self.kind=[]
    def vertex(self,p,w,attr=(0,0,0)):
        self.P.append(v(*p)*.001)
        self.weights.append({n:x for n,x in w.items() if x>0})
        self.uvp.append(attr)
        return len(self.P)-1
    def face(self,g,*vs):
        self.faces.append(vs); self.kind.append(g)
    def cut(self,ring):
        for a,b in zip(ring,ring[1:]+ring[:1]):self.seams.add(edge(a,b))
    def join(self,g,a,b,seam=(),skip=()):
        assert len(a)==len(b)
        for i in range(len(a)):
            j=(i+1)%len(b)
            if i not in skip:self.face(g,a[i],a[j],b[j],b[i])
            if i in seam:self.seams.add(edge(a[i],b[i]))
    def cap(self,g,a):
        self.cut(a);self.face(g,*a)
    def finish(self,name):
        me=bpy.data.meshes.new(name);me.from_pydata(self.P,[],self.faces)
        ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob)
        ob.select_set(True);bpy.context.view_layer.objects.active=ob
        for n in bones:ob.vertex_groups.new(name=n)
        for i,w in enumerate(self.weights):
            for n,x in w.items():ob.vertex_groups[n].add([i],x/sum(w.values()),'REPLACE')
        for i,k in enumerate(('u','v','s')):
            me.attributes.new(k,'FLOAT','POINT').data.foreach_set('value',np.array(self.uvp,'f')[:,i].copy())
        me.attributes.new('panel','INT','FACE').data.foreach_set('value',np.array(self.kind,'i'))
        bm=bmesh.new();bm.from_mesh(me)
        for e in bm.edges:e.seam=edge(*(p.index for p in e.verts)) in self.seams
        if name=='body':self.orig={a.index:a for a in bm.verts if a.link_faces}
        bmesh.ops.delete(bm,geom=[a for a in bm.verts if not a.link_faces],context='VERTS')
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
        if name=='body':
            # Fair only the rim of the two sockets and the groin.
            wt=bm.verts.layers.deform.active
            for step in range(3):
                update=[]
                for a in bm.verts:
                    x,y,z=a.co;x=abs(x)
                    if not ((.23<x<.64 and .93<z<1.55 and y<.01) or
                            (.54<z<.71 and x<.36 and -.025<y<.46)):continue
                    other=[e.other_vert(a) for e in a.link_edges]
                    q=sum((b.co for b in other),a.co*0)/len(other)
                    weights={}
                    for b,f in [(a,.68)]+[(b,.32/len(other)) for b in other]:
                        for k,val in b[wt].items():weights[k]=weights.get(k,0)+val*f
                    best=sorted(weights.items(),key=lambda a:-a[1])[:4]
                    update.append((a,a.co.lerp(q,.25 if x>.3 else .14),best))
                for a,p,w in update:
                    a.co=p;a[wt].clear()
                    for k,val in w:a[wt][k]=val/sum(x[1] for x in w)
        if name=='body':
            # Fair on the original full cage so weights outside the seat are invariant.
            seat(bm,self)
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
        for f in bm.faces:f.smooth=True
        bm.to_mesh(me);bm.free();me.update()
        me.uv_layers.new()
        return ob

def body():
    m=Skin();T=[]
    # Girdle to crown. Right/left sides of each section share a centreline.
    # Half breadth, y and height at flank, ventral and dorsal extremities
    ribs=[
       (402,234,674, -45,666, 527,687),
       (446,236,671, -101,658, 600,661),
       (430,224,825, -107,815, 588,878),
       (395,196,904, -128,828, 533,1042),
       (420,110,1014, -173,826, 416,1242),
       (452,-25,1112, -234,804, 211,1408),
       (506,-192,1177, -349,771, -17,1526),
       (520,-360,1205, -471,766,-251,1570),
       (492,-537,1214, -594,830,-475,1577),
       (392,-670,1229, -675,954,-649,1482),
       (293,-744,1212, -717,1000,-787,1384),
       (231,-832,1168, -767,966,-939,1323),
       (247,-941,1135, -796,925,-1093,1273)]
    for i,(width,cy,cz,by,bz,ty,tz) in enumerate(ribs):
        a=[]
        for j in range(24):
            t=j*pi/12;u=cos(t);d=sin(t);h=abs(d);k='L' if u>0 else 'R'
            x=width*u;y=mix(cy,ty if d>0 else by,h);z=mix(cz,tz if d>0 else bz,h)
            if i<=1:
                # irregular points of the two hanging panels
                drop=[0,38,4,103,70,315,233,378,82,165,26,8,
                      36,19,77,142,68,304,404,241,310,116,0,33][j]
                if abs(u)>.46:drop*=.09
                if d<0:
                    y-=h**2*95
                    if i==0:y+=h**3*6
                z+=abs(u)**2*(90 if i==0 else 72)
                tuck=smooth((abs(u)-.16)/.34)
                z=mix(z,735 if i==0 else 754,tuck)
                x=mix(x,(397 if i==0 else 432)*u,tuck)
                y=mix(y,226+d*(261 if i==0 else 309),tuck)
                if i==1:
                    z-=drop
                    y+=d*(.24*drop+24*sin(j*4))
                    x+=14*sin(j*2)
                else:
                    z-=drop*.88-8
                    y+=d*.227*drop
            if i==2:z+=8+21*sin(2*t+.7)+12*cos(t*7)
            if i==3:z+=38+17*sin(2*t+.95)
            if 4<=i<=10:
                if d<0:
                    z-=max(0,sin(2*t)**2)*[7,22,55,59,36,11,2][i-4]
                    z+=h**20*24
                else:
                    z-=h**24*18
                    z+=sin(2*t)**2*23
            if i<3:
                r=smooth((740-z)/246) if d<0 else 0
                f=smooth((abs(u)-.09)/.53)*[.45,.38,.21][i]
                w={'hips':(1-r)*(1-f),'leg'+k:f,'rags':r*(1-f)}
            elif i<=6:w=blend('hips','spine',[.32,.73,.96,1][i-3]) if i<=4 else blend('spine','chest',.42 if i==5 else .87)
            elif i<=9:w={'chest':1}
            else:w=blend('neck','head',[.10,.53,1][i-10])
            if 5<=i<=9:
                q=smooth((abs(x)-212)/285)*[.35,.65,.81,.7,.51][i-5]
                w={**{n:f*(1-q) for n,f in w.items()},'shoulder'+k:q}
            a.append(m.vertex((x,y,z),w,(u,d,i)))
        if i:
            m.join(3 if i<=3 else 1,T[-1],a,(0,12) if not 6<=i<=9 else (),
                   [22,23,0,1,10,11,12,13] if 6<=i<=9 else [])
        if i in [0,3,11]:m.cut(a)
        T.append(a)
    # saddle inside the cloth, downward into the thighs
    a=[]
    for j in range(24):
        t=j*pi/12;u=cos(t);d=sin(t)
        x=366*u; y=230+209*d;z=710-103*abs(d)**5
        a.append(m.vertex((x,y,z),blend('hips','leg'+('L' if u>0 else 'R'),.54*smooth(abs(u)*1.9)),(u,d,0)))
    m.join(3,a,T[0],(0,12));m.cut(a)
    bridge=[m.vertex((0,y,z),{'hips':1}) for y,z in [(125,596),(222,581),(332,599)]]
    for k,s in sides.items():
        def ix(j):return (j if s==1 else 12-j)%24
        opening=[a[ix(j)] for j in range(6,-7,-1)]+bridge
        m.cut(opening)
        legs(m,k,s,opening)
        hole=[T[5][ix(j)] for j in range(-2,3)]+[T[i][ix(2)] for i in (6,7,8)]
        hole+=[T[9][ix(j)] for j in range(2,-3,-1)]+[T[i][ix(-2)] for i in (8,7,6)]
        m.cut(hole);arms(m,k,s,hole)
    m.ribs=T
    hair(m,T[-1])
    return m

def legs(m,k,s,a):
    # centre and radii, then drop on outer quad and rear of thigh
    for i,(x,y,z,rx,fr,bk,tilt,slope) in enumerate([
      (236,178,616,162,173,184,34,4),
      (302,96,582,188,193,209,47,12),
      (358,15,531,185,185,202,48,12),
      (398,-26,479,162,164,179,30,19),
      (425,-43,438,150,161,179,4,15),
      (422,-13,374,140,142,162,-8,28),
      (402,60,312,144,155,175,-11,30),
      (376,135,258,151,144,174,-15,22),
      (358,202,193,125,127,144,-1,4),
      (355,238,145,116,147,142,0,0),
      (361,205,112,143,207,185,0,14),
      (377,128,92,173,255,273,0,12),
      (388,103,67,196,277,290,0,8),
      (389,100,28,202,287,294,0,1),
      (388,100,0,189,279,283,0,0)]):
        b=[]
        for j in range(16):
            u,d=section(j-2)
            if i<3:
                w=blend('hips','leg'+k,[.63,.81,.98][i]*mix(1,[.6,.69,.89][i],max(0,-u)**3))
            elif i<8:w=blend('leg'+k,'shin'+k,[.16,.46,.72,.91,1][i-3])
            else:w=blend('shin'+k,'foot'+k,[.32,.68,.91,1,1,1,1][i-8])
            if i>=11:
                u,d=mix(v(u,d),v(*box(j-2)),.47)
                w=blend('foot'+k,'toe'+k,smooth((-d-.25)/.51))
            xx=x+u*rx;yy=y+d*(bk if d>=0 else fr);zz=z+tilt*u+slope*d
            if i<=2:
                zz+=max(0,-u)**4*[33,24,12][i]
                yy+=max(0,-u)**2*(3-i)*15
            if i in (2,3,4,5):
                xx-=max(-u,0)**2*[1,6,8,2][i-2]
                zz+=[10,5,-3,-4][i-2]*max(-u,0)
                yy-=max(0,-d)**6*([0,9,20,10][i-2])
            if i>=10:
                xx+=(-d*42-u*d*32)*min(1,(i-9)/3)
                yy+=max(-d,0)*u*36
                zz-=max(-d,0)**3*([20,19,8,2,0][i-10])
            b.append(m.vertex((s*xx,yy,zz),w,(u,d,i)))
        m.join(4 if i<10 else 5,a,b,(2,10))
        if i==9:m.cut(b)
        a=b
    m.cap(5,a)

def arms(m,k,s,a):
    arm,fore,hand='arm'+k,'fore'+k,'hand'+k
    # Deltoid and elbow described by independent inside and outside silhouettes.
    for i,(xo,zo,xi,zi,y,bk,fr) in enumerate([
       (547,1492,422,976,-366,324,332),
       (664,1439,490,941,-391,297,317),
       (745,1353,530,903,-387,248,289),
       (785,1252,552,859,-357,219,245),
       (840,1162,590,813,-313,212,231),
       (913,1067,640,781,-286,198,210),
       (974,980,672,746,-284,176,185),
       (1032,877,685,711,-312,186,198),
       (1063,768,698,659,-361,220,229),
       (1084,641,720,585,-437,212,211),
       (1080,520,747,495,-503,171,179),
       (1086,433,762,420,-536,155,169),
       (1071,360,774,365,-551,153,151)]):
        b=[]
        for j in range(16):
            u,d=section(j-2)
            x=mix(xi,xo,(u+1)/2);z=mix(zi,zo,(u+1)/2);yy=y+d*(bk if d>0 else fr)
            if 2<i<12:
                x+=max(-u,0)**2*[16,26,31,32,23,13,8,4,0][i-3]
            if i<5:
                # bulb of the shoulder, tuck into the armpit
                x+=max(0,u)**2*[8,23,28,25,8][i]
                yy-=max(0,-d)**4*[17,19,11,4,6][i]
            if 3<=i<11:
                x+=13*sin((j-1)*pi*3/8+i*.6)
                yy+=9*cos(j*pi/2-i*.4)
                z+=max(0,d)**4*(24 if i in [6,7] else 9)
            if i<4:w=blend('shoulder'+k,arm,[.18,.49,.79,.98][i])
            elif i<10:w=blend(arm,fore,[.02,.13,.37,.68,.92,1][i-4])
            else:w=blend(fore,hand,[.18,.56,1][i-10])
            b.append(m.vertex((s*x,yy,z),w,(u,d,i)))
        m.join(6,a,b,(6,14))
        a=b
    m.cut(a)
    # Five sections, alternating shear planes, broad knuckle lobes and big
    # spalls. Wrist and casting use the same edge. The base actually plants.
    for i,(w,h,z) in enumerate([(180,175,354),(208,199,313),(213,213,191),(211,219,62),(183,186,0)]):
        b=[]
        for j in range(16):
            # Deliberate asymmetry in the negative space of each hand.
            p=j*2.66+s*14
            a0=radians(10*s+3)
            u,d=box(j-2)
            chop=(j+(0 if s==1 else 4))%16
            scale=1+.038*sin(p+i*.96)+.022*sin(j*1.3+s*3)
            if j%4==0:scale-=.066
            if chop in (0,1,15):scale-=[.03,.02,.06,.13,.12][i]
            if chop in (4,5):scale-=[.01,.055,.024,0,-.01][i]
            if chop in (11,12):scale+= [.05,.08,.04,-.09,-.13][i]
            if j==8:scale-=[.07,.09,.015,.05,.015][i]
            # Vary the imprint of the die, keep four blunt strikes along front.
            if j in (9,11):scale+=[.02,.043,.04,.025,0][i]
            xx=w*u*scale; yy=h*d*scale
            xx+=sin(p+.7*i)*[2,12,18,21,13][i]-6*i
            yy+=cos(p*.61+i)*[2,7,16,13,9][i]-2*i
            zz=z+[9,22,30,23,0][i]*cos(p*.73+i)
            if i==0:
                xx*=1.015;yy*=1.02
                zz+=max(0,cos(2.2*j+s))*23
            if i==1 and chop in (8,9,0):zz-=34
            if i==3 and chop in (3,4,11):zz+=42
            if i==4 and j in (3,7,12,14):zz+=12
            if j in (6,7,8):
                xx+=[-3,8,3,-9,-23][i]*(1 if s<0 else .5)
                if j==7 and i==1:zz-=31
            if j in (11,12,13) and s==1:xx+=[0,0,2,7,31][i]
            if j in (8,9) and i==3:zz+=28
            if j in (9,10,11) and i==2:yy-=12
            x=s*921+cos(a0)*s*xx-sin(a0)*yy
            y=-551+sin(a0)*s*xx+cos(a0)*yy
            b.append(m.vertex((x,y,zz),{hand:1},(u,d,i)))
        m.join(7,a,b,(0,4,8,12))
        if i==0:m.cut(b)
        a=b
    m.cap(7,a)

def hair(m,a):
    lengths=[589,481,718,565,665,755,766,767,592,433,624,515,
             578,654,535,670,495,632,601,496,640,697,533,662]
    for i,(w,y,front,back,z) in enumerate([
        (259,-976,182,192,1101),(261,-992,206,203,1004),
        (259,-1005,205,203,924),(246,-1002,202,205,843),
        (239,-999,179,194,789),(228,-986,167,178,713),
        (198,-971,141,150,650)]):
        b=[]
        for j in range(24):
            t=j*pi/12;u=cos(t);d=sin(t)
            xx=u*w;yy=y-d*(front if d>0 else back);zz=z
            if d<0:
                zz-=max(0,-d)**2*[215,167,133,94,44,0,0][i]+[13,30,24,12,0,0,0][i]*abs(u)
                yy-=25*(-d)**.5
            if d>0:
                zz+=max(0,d)**2*[89,44,17,1,0,0,0][i]
                if j in (5,6,7):
                    yy+=([5,28,16,9,18,35,33] if j==6 else [-7,-1,-8,-4,4,6,8])[i]
                    if j==6:yy-=[0,0,18,56,9,0,0][i]
                    else:xx*=.82
            sway=sin(t*5+.5+i*.38)
            xx+=8*sway-9; yy+=9*cos(t*6+i*.5)
            if i>=4:
                f=[.10,.42,1][i-4]
                zz=mix(zz,min(lengths[j],682 if d<0 else 757),f)
                xx+=f*(17*sin(3*j)+9)
                yy-=f*(j%2)*22*d
            h='hair1' if u>=0 else 'hair2'
            wt=blend('head',h,smooth((990-zz)/237))
            if j in (5,6,7):wt=blend('head','jaw',smooth((925-zz)/135))
            b.append(m.vertex((xx,yy,zz),wt,(u,d,13+i)))
        m.join(2,a,b,(0,12))
        a=b
    # recessed underside returns to the throat
    b=[]
    for j,id in enumerate(a):
        x,y,z=m.P[id]*1000
        a0=j*pi/12
        b.append(m.vertex((127*cos(a0),-984-86*sin(a0),766-13*abs(cos(a0))),m.weights[id],(0,0,20)))
    m.cut(a);m.join(8,a,b,(0,12));m.cap(8,b)

# The back is cut away where the lowest casting goes into it. Body and
# lead meet at a single identically skinned loop, including in the clips.
# Each column runs across a swollen outer fold, crest and depth of the socket.
seat_profile=np.array([
    (   -290.7,     -640,     1362,   -281.52,     -583,     1506, -257.5908, -554.695,     1405),
    (     -219,     -697,     1414,   -223.56,     -641,     1520, -204.5574, -607.765,     1419),
    (     -112,     -697,     1399,   -123.28,     -647,     1497, -112.8012, -613.255,     1396),
    (        0,     -691,     1389,    -11.04,     -637,     1497,  -10.1016, -604.105,     1396),
    (      111,     -694,     1409,    107.64,     -642,     1496,   98.4906,  -608.68,     1395),
    (      233,     -694,     1416,     220.8,     -633,     1515,   202.032, -600.445,     1414),
    (    300.6,     -638,     1368,   280.692,     -565,     1510, 256.83318, -538.225,     1409),
    (384.055276,     -500,     1500, 351.10328,     -519,     1510, 321.259501, -496.135,     1408),
    (403.630909,     -310,     1501, 368.74244,     -323,     1539, 337.399333, -316.795,     1430),
    (400.83439,     -102,     1467, 354.46312,     -107,     1523, 324.333755, -119.155,     1411),
    (      365,      206,     1468,    332.12,      123,     1510,  303.8898,   91.295,     1412),
    (      237,      272,     1492,    224.48,      190,     1547,  205.3992,    152.6,     1449),
    (      119,      309,     1516,    114.08,      222,     1562,  104.3832,   181.88,     1464),
    (        0,      328,     1542,       4.6,      235,     1583,     4.209,  193.775,     1485),
    (     -129,      302,     1517,   -115.92,      218,     1578, -106.0668,   178.22,     1480),
    (     -252,      277,     1498,   -230.92,      200,     1549, -211.2918,   161.75,     1451),
    (     -363,      199,     1476,    -331.2,      124,     1518,  -303.048,    92.21,     1420),
    (-399.902217,     -106,     1469, -353.62316,     -110,     1514, -323.565191,   -121.9,     1411),
    (-406.427428,     -322,     1507, -365.3826,     -320,     1502, -334.325079,  -314.05,     1401),
    (-375.665719,     -503,     1480, -340.1838,     -516,     1474, -311.268177,  -493.39,     1378)],float).reshape(20,3,3)

def seat(bm,skin):
    T=skin.ribs
    uv=[bm.verts.layers.float[n] for n in ('u','v','s')]
    wt=bm.verts.layers.deform.active
    panel=bm.faces.layers.int['panel']
    def rib(i,j):return skin.orig[T[i][j]]
    loop=[rib(9,j) for j in range(9,2,-1)]+[rib(i,3) for i in (8,7,6)]
    loop+=[rib(5,j) for j in range(3,10)]+[rib(i,9) for i in (6,7,8)]
    removed=[rib(i,j) for i in (6,7,8) for j in range(4,9)]
    bmesh.ops.delete(bm,geom=removed,context='VERTS')
    def seam(a,b):
        bm.edges.get((a,b)).seam=True
    def ring(a):
        for i,b in enumerate(a):seam(a[i-1],b)
    def vertex(j,k,source):
        a=bm.verts.new(seat_profile[j,k]*.001)
        for l,t in zip(uv,(0.,0.,k)):a[l]=t
        if k==1:
            groups=sorted(source[wt].items(),key=lambda item:-item[1])[:3]
            for b,value in groups:a[wt][b]=.2*value/sum(v for _,v in groups)
        a[wt][list(bones).index('lead')]=.8 if k==1 else 1.
        return a
    for j,a in enumerate(loop):a.co=seat_profile[j,0]*.001
    # At the outer corners the skin rolls out onto the high plane of the
    # shoulder. Keep the original weights and edge flow of these vertices.
    for a in bm.verts:
        x,y,z=a.co
        if .415<abs(x)<.46 and -.52<y<-.09 and 1.36<z<1.44:
            a.co.z+=.099 if y<-.24 else .067
        if .518<abs(x)<.61 and -.56<y<-.19 and z>1.42:
            a.co.z+=.034
    ring(loop)
    for k in (1,2):
        inner=[vertex(j,k,a) for j,a in enumerate(loop)]
        for j in range(20):
            f=bm.faces.new((loop[j-1],loop[j],inner[j],inner[j-1]))
            f[panel]=14
            if j in (0,6,10,16):seam(loop[j],inner[j])
        loop=inner

# Actual outlines of the five split castings, from the bottom up. The
# changes of pitch and yaw make each exposed fracture a different wedge.
outlines=np.array([
[(-395,-620),(-172,-706),(149,-705),(379,-656),(443,-571),(461,-226),
 (411,  26),(306, 165),(-79, 205),(-397,148),(-445,-133),(-439,-542)],
[(-786,-696),(-491,-818),(65,-813),(421,-788),(563,-631),(578,-265),
 (548,  24),(474, 158),(-55, 273),(-637,338),(-828,194),(-799,-331)],
[(-528,-698),(-157,-745),(201,-808),(685,-861),(771,-695),(724,-234),
 (808, 209),(632, 313),(137, 260),(-479,158),(-575,39),(-603,-454)],
[(-618,-480),(-364,-656),(94,-660),(375,-596),(491,-425),(456,-149),
 (418, 182),(308, 268),(-73, 242),(-534,109),(-630,-81),(-591,-341)],
[(-413,-592),(-234,-683),(99,-632),(445,-589),(591,-495),(647,-295),
 (656,  68),(552, 203),(31, 159),(-331,207),(-466,73),(-451,-369)]],float)
strata=np.array([(1556,.018,.048),(1686,.060,.095),(1793,.01,.135),
                 (1869,.069,.155),(1943,.158,.208)])
def plane(i,x,y):
    h,roll,pitch=strata[i]
    return h+roll*x+pitch*(y+250)

# Broken returns around the seat. Deep diagonal bites at the two projecting
# ends, shallower chips where the first metal has grown into the back.
undercut={
 1:[(-316,-562,1539),(-144,-598,1548),(121,-599,1549),(269,-551,1553),
    (306,-483,1558),(311,-235,1575),(296,-39,1579),(293,100,1589),
    (-65,76,1599),(-287,89,1581),(-293,-144,1560),(-288,-454,1551)],
 2:[(-592,-663,1481),(-321,-748,1504),(62,-761,1509),(422,-757,1489),
    (594,-663,1496),(619,-266,1531),(557,62,1565),(423,197,1581),
    (-19,263,1614),(-465,216,1567),(-592,29,1543),(-636,-370,1529)],
 3:[(-608,-663,1530),(-330,-763,1551),(89,-789,1560),(465,-767,1575),
    (614,-672,1591),(677,-252,1604),(559,100,1614),(437,229,1643),
    (-28,291,1651),(-466,240,1622),(-607,0,1590),(-635,-366,1557)],
 4:[(-443,-626,1558),(-267,-685,1560),(97,-693,1571),(361,-674,1587),
    (448,-586,1600),(447,-240,1616),(429,42,1628),(369,97,1652),
    (-39,113,1666),(-320,113,1630),(-482,14,1606),(-428,-410,1588)],
 5:[(-731,-652,1551),(-496,-827,1553),(62,-762,1583),(363,-735,1593),
    (524,-626,1611),(509,-260,1629),(488,-25,1657),(443,149,1664),
    (-45,264,1676),(-589,261,1629),(-738,158,1610),(-805,-346,1583)],
}


def slabs(m):
    w={'lead':1}
    a=[m.vertex(p,w,(p[0]/420,(p[1]+250)/430,0)) for p in seat_profile[:,2]]
    # Ring stations 0..3 = shared cleft, lower cut, upper cut, broken arris.
    # The two sides of each cleft recede to one edge. No internal caps.
    for i,outline in enumerate(outlines):
        center=outline.mean(0)
        # Valley is common to adjacent slabs even where one projects far out.
        for k in range(1,5 if i<4 else 4):
            b=[]
            for j,(x,y) in enumerate(outline):
                if 4*i+k in undercut:
                    x,y,z=undercut[4*i+k][j]
                    pt=v(x,y)
                else:
                    p=13.2*j+i*4.96
                    dr=sin(3.19*p);chip=(j+5*i)%12
                    extent=1
                    if k==1:extent=.94+.052*dr-(.115 if chip in (3,10) else 0)
                    if k==2:extent=1-.047*cos(1.3*p)-(.098 if chip==6 else 0)
                    if k==3:extent=.952-.042*cos(1.3*p)-(.135 if chip in (0,7) else 0)
                    pt=mix(center,outline[j],extent)
                    pt+=v(14*sin(5*p+k),17*cos(4*p-k))
                    if k==4:
                        pt=.73*mix(outline[j],outlines[i+1,j],.50)+.27*v(0,-236)
                    x,y=pt
                    top=plane(i,x,y);base=plane(i-1,x,y)
                    if k==1:z=base+(top-base)*(.11+.135*(1+sin(2*p))+.17*(chip==11))
                    if k==2:z=top-(top-base)*(.115+.072*cos(p)+.145*(chip in (2,5,10)))
                    if k==3:z=top-(0 if i==4 else 4)+3*dr
                    if i==2 and k==2 and j in (3,4,6):z+=7
                    if k==1:z=max(base+8,z-6-10*sin(1.61*p))
                    if k==2:z=max(z-6-7*sin(2.4*p),base+.58*(top-base))
                    if k==3:z-=(6+4*dr) if i<4 else (4+10*dr)
                    if k==4:z=top
                    if (i,j)==(3,3) and k==3:x-=42;y+=31
                    if k==3:
                        prev=m.P[a[j]]*1000
                        if length(v(x,y,z)-prev)<16:
                            pt=prev[:2]-(pt-center)*.068
                            x,y=pt
                u,d=(pt-center)/np.ptp(outline,axis=0)*2
                b.append(m.vertex((x,y,z),w,(u,d,4*i+k)))
            if not i and k==1:
                ids=[0,2,4,6,7,8,9,10,13,16,17,19,20]
                for j,(p,q) in enumerate(zip(ids,ids[1:])):
                    m.face(10,b[j],b[(j+1)%12],*[a[n%20] for n in range(q,p-1,-1)])
                    if j in (0,3,7,9):m.seams.add(edge(b[j],a[p]))
            else:
                m.join(10,a,b,(0,3,7,9))
            a=b
    m.cap(12,a)

# A common haul over the crown, fanning to two different bearing points
# behind. The turns under the chest then come back into a single hitch.
# Each station is x,y,z (mm), influence of the lead bone and spine bone.
wrap=np.array([
[(341,-811,1275,0,0),(295,-853,1667,1,0),(286,-858,1710,1,0),
 (212,-697,1867,1,0),(179,-632,1908,1,0),(-69,-39,2027,1,0),
 (-141,217,2025,1,0),(-162,230,1963,1,0),(-214,314,1689,1,0),
 (-288,312,1393,.32,.53),(-337,297,1301,0,.92),(-393,226,1201,0,.86),
 (-464,116,1098,0,.74),(-471,-37,982,0,.58),(-413,-152,916,0,.35),
 (-344,-277,809,0,.13),(-275,-371,763,0,.1),(-161,-478,755,0,.08),
 (-24,-587,811,0,.03),(112,-666,906,0,0),(218,-729,1013,0,0),
 (272,-770,1092,0,0),(339,-811,1177,0,0)],
[(387,-777,1275,0,0),(370,-859,1666,1,0),(367,-865,1708,1,0),
 (314,-691,1891,1,0),(295,-648,1927,1,0),(113,-21,2039,1,0),
 (69,124,2055,1,0),(56,178,2035,1,0),(27,284,1878,1,0),
 (-41,327,1606,.92,.08),(-126,356,1437,.31,.67),(-222,367,1332,0,.92),
 (-309,340,1251,0,.91),(-432,209,1112,0,.78),(-450,77,992,0,.65),
 (-399,-79,904,0,.42),(-327,-219,813,0,.22),(-251,-310,767,0,.12),
 (-124,-418,747,0,.06),(15,-531,780,0,.06),(146,-624,843,0,0),
 (254,-683,969,0,0),(315,-724,1067,0,0),(385,-777,1177,0,0)]],dtype=object)

def rope(m,c,weights,knot=False):
    # The section at the start is repeated only in UV. Parallel transport
    # with distributed residual twist closes the pentagonal strands.
    prev=np.roll(c,1,axis=0)
    lengths=np.linalg.norm(c-prev,axis=1)
    s=(c-prev)/lengths[:,None]
    T=[unit(d) for d in s+np.roll(s,-1,axis=0)]
    dist=np.cumsum(lengths)-lengths[0]
    frames=[]
    across=X
    for tangent in T+[T[0]]:
        normal=unit(np.cross(tangent,across))
        across=unit(np.cross(normal,tangent))
        frames.append((across,normal))
    e=frames[-1][0]
    twist=np.arctan2(e@frames[0][1],e@frames[0][0])
    for i,p in enumerate(c):
        x,y=frames[i];b=[]
        for j in range(5):
            ang=2*pi*j/5
            phase=ang-twist*dist[i]/sum(lengths)
            if knot:
                # A folded bight in front of the chest. Two visible turns
                # are painted side by side on the swollen part of the hitch.
                r=20+(27 if i in (1,2) else 16 if i in (0,3) else 1)
                q=p+20*cos(phase)*x+20*sin(phase)*y
                q[2]=p[2]+(q[2]-p[2])*r/20
            else:q=p+20*(cos(phase)*x+sin(phase)*y)
            b.append(m.vertex(q,weights[i],(cos(ang),sin(ang),dist[i]*.001)))
        if i:m.join(13,a,b,(0,))
        else:first=b
        if i in (0,5,10,16,20):m.cut(b)
        a=b
    m.join(13,a,first,(0,))

def lashing(m):
    for stations in wrap:
        q=np.array(stations,float)
        weights=[{'lead':a,'spine':b,'chest':1-a-b} for a,b in q[:,3:]]
        rope(m,q[:,:3],weights)


    # The collar turn gathers the two strands. Elliptical eye and inclined
    # crossing; short wrapped ends are depicted with the painted lay.
    cx=v(363,-794,1226)
    lateral=unit(v(46,34,0));normal=np.cross(lateral,Z)
    c=[]
    for i in range(9):
        a=i*2*pi/9
        c.append(cx+74*cos(a)*lateral+49*sin(a)*normal+(21*cos(a)+8*sin(a*2))*Z)
    rope(m,np.array(c),[{'chest':1}]*9,True)

def burden():
    m=Skin()
    slabs(m)
    lashing(m)
    return m

def unwrap(objects):
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.unwrap(method='ANGLE_BASED',margin=.001)
    bpy.ops.uv.select_all(action='SELECT')
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True,margin_method='FRACTION',margin=.00428,shape_method='CONVEX')
    bpy.ops.object.mode_set(mode='OBJECT')
    for ob in objects:
        bm=bmesh.new();bm.from_mesh(ob.data)
        bmesh.ops.triangulate(bm,faces=bm.faces[:],quad_method='BEAUTY',ngon_method='BEAUTY')
        bm.to_mesh(ob.data);bm.free();ob.data.update()

def data(ob):
    me=ob.data
    P=np.array([p.co[:] for p in me.vertices])
    N=np.array([p.normal[:] for p in me.vertices])
    F=np.array([f.vertices[:] for f in me.polygons])
    A=np.array([[x.value for x in me.attributes[n].data] for n in ('u','v','s')]).T
    G=np.array([x.value for x in me.attributes['panel'].data])
    UV=np.array([u.uv[:] for u in me.uv_layers[0].data]).reshape(-1,3,2)
    W=np.zeros((len(P),len(bones)))
    for p in me.vertices:
        for g in p.groups:W[p.index,g.group]=g.weight
    return P,N,F,A,G,UV,W
