"""Hand-laid control loops in millimetres. A chart records both UVs and local coordinates for the paint pass."""
import numpy as np
from math import pi,cos,sin,sqrt
from collections import Counter,defaultdict
A=np.array
V=[]; W=[]; F=[]; patches=[]
def norm(a):
    a=A(a,float)
    return a/max(np.linalg.norm(a),1.e-8)
def blend(b,c,t):
    if not isinstance(b,dict):b={b:1}
    if not isinstance(c,dict):c={c:1}
    return {k:v for k in b.keys()|c.keys() if (v:=b.get(k,0)*(1-t)+c.get(k,0)*t)>.00001}
def point(p,b):
    V.append(A(p,float))
    W.append({b:1} if isinstance(b,str) else b)
    return len(V)-1
def patch(name,wh,sharp=0):
    patches.append(dict(name=name,wh=wh,sharp=sharp,f=[]))
    return patches[-1]
def face(p,ids,uv,st=None):
    if st is None:st=uv
    if len(ids)==3:tt=[[0,1,2]]
    elif len(ids)==4:
        a,b,c,d=[V[i] for i in ids]
        tt=[[0,1,2],[0,2,3]] if np.linalg.norm(c-a)<=np.linalg.norm(d-b) else [[1,2,3],[1,3,0]]
    else:tt=[[0,i,i+1] for i in range(1,len(ids)-1)]
    for t in tt:
        p['f'].append(len(F))
        F.append([tuple(ids[i] for i in t),A(uv)[t],A(st)[t],len(patches)-1])
def grid(name,rows,wh,closed=True,skip=None,sharp=0,ts=None,us=None):
    p=patch(name,wh,sharp)
    n=len(rows[0]);m=n if closed else n-1
    if ts is None:
        ts=[0]
        for a,b in zip(rows,rows[1:]):
            ts.append(ts[-1]+max(14,np.mean([np.linalg.norm(V[j]-V[i]) for i,j in zip(a,b) if i!=None and j!=None])))
    ts=A(ts)/ts[-1]
    if us is None:us=np.arange(m+1)/m
    for r,(a,b) in enumerate(zip(rows,rows[1:])):
        for i in range(m):
            j=(i+1)%n
            ids=[a[i],a[j],b[j],b[i]]
            if None in ids or (skip and skip(i,r)):continue
            st=[[i,r],[i+1,r],[i+1,r+1],[i,r+1]]
            face(p,ids,[(us[x],ts[y]) for x,y in st],st)
    return rows
def cap(name,r,wh,fan=False):
    p=patch(name,wh,1)
    x=A([V[i] for i in r]); d=x-x.mean(0)
    uv=d@np.linalg.svd(d,full_matrices=False)[2][:2].T
    uv=(uv-uv.min(0))/np.ptp(uv,0).clip(.001)
    if not fan:face(p,r,uv)
    else:
        k=point(x.mean(0),W[r[0]])
        for j in range(len(r)):face(p,[r[j-1],r[j],k],[uv[j-1],uv[j],uv.mean(0)])
def loop(c,u,v,n,w,offs=0,expo=1):
    def spow(a):return np.sign(a)*abs(a)**expo
    return [point(A(c)+A(u)*spow(cos((i-offs)*2*pi/n))+A(v)*spow(sin((i-offs)*2*pi/n)),w(i) if callable(w) else w) for i in range(n)]
def section(c,axis,rad,b,n=8,across=(1,0,0),expo=1):
    v=norm(np.cross(axis,across));u=norm(np.cross(v,axis))
    if np.isscalar(rad):rad=(rad,rad)
    return loop(c,u*rad[0],v*rad[1],n,b,expo=expo)
def build_rider():
    # Continuous catsuit, from the seat up to the coaming of the helmet.
    torso=[]
    for t,(width,y,z,dy,dz,sp) in enumerate([
        (208,282,932,69,-63,0),(212,348,963,121,-57,0),(194,354,1035,144,1,.09),
        (171,315,1087,124,40,.31),(146,249,1124,93,65,.61),(144,202,1154,76,86,.82),
        (171,125,1216,79,105,1),(204,53,1278,86,111,1),(204,-11,1317,82,100,1),
        (127,-58,1352,61,73,1),(87,-64,1361,46,65,1),(83,-86,1384,48,64,1),
        (66,-108,1419,50,45,1)]):
        row=[]
        for i in range(12):
            a=i*pi/6; f=-cos(a);x=width*sin(a)
            p=(x,y+dy*f,z+dz*f)
            if t==0:
                xx,yy,zz=[(0,220,983),(106,217,1002),(177,238,989),(208,276,935),(183,312,883),(103,338,869),(0,348,863.59)][min(i,12-i)]
                p=(xx if i<=6 else -xx,yy,zz)
            bone=blend('hips','spine',sp)
            if t<=2 and abs(p[0])>40:
                bone=blend(bone,'thigh'+('R' if p[0]>0 else 'L'),[.59,.25,.05][t])
            if t in (6,7,8) and i%6 in (2,3,4):
                shape=[[(149,6,1195),(158,56,1219),(149,123,1270)],
                       [(149,-62,1245),(173,-15,1320),(150,94,1351)],
                       [(149,-91,1312),(157,-50,1374),(149,24,1402)]]
                xx,y1,z1=shape[t-6][min(i,12-i)-2]
                p=(xx*np.sign(x),y1,z1)
            if 6<=t<=9 and i%6 in (2,3,4):
                bone=blend(bone,'arm'+('R' if x>0 else 'L'),[.18,.31,.34,.16][t-6])
            if t in (11,12):bone=blend(bone,'head',.18 if t==11 else .56)
            row.append(None if t==7 and i in (3,9) else point(p,bone))
        if t==1:
            for i in (5,6,7):V[row[i]][2]+=15
        torso.append(row)
    extra=[]
    for i,(a,b) in enumerate(zip(torso[1],torso[2])):
        mid=(V[a]+V[b])*.5
        mid[1]+=max(0,-cos(i*pi/6))*13
        mid[0]*=1.017
        extra.append(point(mid,blend(W[a],W[b],.5)))
    grid('body',torso[:2]+[extra]+torso[2:],(277,239),skip=lambda i,t:5<=i<7 and 6<=t<10)
    make_pack(torso)
    crotch=point((0,253,909),'hips')
    for sg,side in [(1,'R'),(-1,'L')]:
        th='thigh'+side;sh='shin'+side
        leg=[[torso[0][sg*i] for i in range(7)]+[crotch]]
        # Local top of the leg moves around the patella, then down the instep.
        for t,(cx,y,z,rad,depth,angle,w) in enumerate([
            (169,149,925,97,85,6,0),(202,45,893,87,80,9,0),
            (222,-13,874,84,81,16,.05),(240,-53,865,89,95,35,.21),
            (250,-74,853,89,105,70,.49),(249,-55,822,84,100,107,.77),
            (244,-13,781,71,72,121,.95),(239,13,747,75,76,124,1),
            (235,38,720,80,76,125,1),(225,94,649,71,67,125,1),
            (214,159,551,55,58,118,1),(209,194,498,54,67,100,1),
            (211,150,472,64,120,90,1),(211,144,428,69,133,90,1),
            (211,144,410,70,135,90,1),(211,144,393,65,130,90,1)]):
            a=angle*pi/180
            row=loop((sg*cx,y,z),(0,-sin(a)*depth,cos(a)*depth),(sg*rad,0,0),8,blend(th,sh,w),1,.78 if t>10 else 1)
            for i,k in enumerate(row):
                if t>=12:
                    if i in (0,1,2):
                        V[k][0]+=sg*15; V[k][2]-=12 if t==12 else 0
                    if i in (4,5,6):V[k][0]-=sg*7
                    if t>=14 and i==1:V[k][2]+=6
                if t in (2,3,4,5,6):
                    if i==5:V[k][1:]=[(27,833),(18,822),(16,809),(21,793),(45,774)][t-2]
                    if i in (4,6):V[k][1:]=[(16,841),(5,828),(-8,813),(6,787),(29,768)][t-2]
            leg.append(row)
        grid('leg',leg,(146,357))
        cap('sole',leg[-1],(71,35))
        arm='arm'+side;fore='fore'+side
        def hh(t,i):return torso[t][sg*i]
        shoulder=[hh(6,3),hh(6,2),hh(7,2),hh(8,2),hh(8,3),hh(8,4),hh(7,4),hh(6,4)]
        sleeve=[shoulder]
        for t,(x,y,z,r,ff,aa) in enumerate([
            (209,-28,1306,95,0,.68),(235,-48,1274,94,0,.94),
            (267,-80,1233,79,0,1),(288,-94,1206,69,0,1),
            (326,-129,1158,63,.04,1),(355,-155,1119,62,.21,1),
            (372,-193,1076,62,.79,1),(365,-224,1063,61,.91,1),
            (362,-243,1054,65,1,1),(356,-273,1043,64,1,1),
            (339,-354,1014,48,1,1),(337,-367,1010,49,1,1),(335,-377,1007,45,1,1)
        ]):
            k=min(1,max(0,(t-3)/5))
            # ring 0 armpit, 2 front, 4 deltoid, 6 back
            u=norm([-(.69+.31*k),-.44*(1-k)+.14*k,-.58*(1-k)])
            v=norm([-.06*(1-k),-.79+.40*k,.62+.30*k])
            v=norm(v-u*np.dot(v,u))
            bone=blend(blend('spine',arm,aa),fore,ff)
            row=loop((sg*x,y,z),u*[sg,1,1]*r,v*[sg,1,1]*r,8,bone)
            if t<2:
                custom=[[(176,14,1199),(181,-52,1216),(189,-103,1282),(202,-97,1354),(218,-40,1396),(208,30,1384),(194,76,1324),(184,74,1253)],
                        [(187,-17,1179),(201,-89,1203),(219,-128,1276),(251,-106,1342),(274,-51,1371),(271,8,1351),(249,50,1280),(209,39,1220)]]
                for k,(xx,yy,zz) in zip(row,custom[t]):V[k]=A([xx*sg,yy,zz],float)
            if t==2:
                for i,mul in enumerate((1,1,1.04,1.10,1.12,1.06,1,1)):
                    c=A([sg*x,y,z]);V[row[i]]=c+(V[row[i]]-c)*mul
            sleeve.append(row)
        grid('arm',sleeve,(131,221))
        glove=[sleeve[-1]]
        for j,(x,y,z,rx,ry,a) in enumerate([(334,-411,1020,56,33,20),(331,-445,1015,60,33,42),(329,-464,980,58,28,83),(328,-461,949,55,27,116),(328,-434,930,51,21,149)]):
            a=radians(a)
            row=loop((sg*x,y,z),(-sg*rx,0,0),(0,-sin(a)*ry,cos(a)*ry),8,fore,0,.62)
            for i in (5,6,7):
                V[row[i]][1:]=[(-396,996),(-426,997),(-439,984),(-433,962),(-415,946)][j]
                V[row[i]][1]+=(V[row[i]][0]*sg-330)*.15
                V[row[i]][2]-=(V[row[i]][0]*sg-330)*.075
                if i!=6:V[row[i]][2]+=3
            if j<3:
                V[row[0]][0]-=sg*4
                V[row[0]][2]-=7
            glove.append(row)
        grid('glove',glove,(100,83),skip=lambda i,t:i in (1,2) and t>=1)
        # Individual knuckle arcs on a connected, folded glove
        tab=[]
        for j,r in enumerate(glove[1:]):
            row=[]
            for k in range(9):
                if k%4==0:row.append(r[1+k//4]);continue
                a=r[1+k//4];b=r[2+k//4]
                co=V[a]+(V[b]-V[a])*((k%4)/4)
                co+=A([(0,-1,6),(0,-6,5),(0,-7,0),(0,-5,-4),(0,0,-5)][j])*(1 if k%2 else .23)
                row.append(point(co,fore))
            tab.append(row)
        grid('fingers',tab,(65,77),False)
        for j in [0,-1]:
            for i in range(2):
                r=tab[j][4*i:4*i+5]
                # thin web along the glove seam
                p=patch('web',(19,9))
                uv=[(0,0),(.25,1),(.5,.3),(.75,1),(1,0)]
                for tr in [(0,1,2),(2,3,4),(0,2,4)]:
                    face(p,[r[k] for k in tr],[uv[k] for k in tr])
        cap('palm',glove[-1],(39,21))
    return torso[-1]
def radians(a):return pi*a/180
def helmet(neck):
    rows=[]
    # front edge, back edge, breadth, brow/chin height, side height, rear height
    for t,(front,back,rx,zf,zs,zb) in enumerate([
        (-297,-45,93,1454,1451,1463),(-365,-25,119,1430,1456,1472),
        (-389,-14,137,1450,1482,1491),(-394,-9,145,1484,1543,1519),
        (-397,-11,150,1649,1621,1609),(-369,-22,148,1673,1654,1640),
        (-335,-45,137,1699,1684,1672),(-290,-82,109,1722,1711,1701),
        (-244,-125,68,1733,1729,1723)]):
        row=[]
        for i in range(20):
            a=i*pi/10; c=cos(a); u=min(i,20-i)
            y=(front+back)/2-(back-front)/2*c
            x=rx*sin(a); z=zs+abs(c)*((zf if c>0 else zb)-zs)
            if t==3 and u<=4:
                x,y,z=[(0,-394,1484),(49,-380,1491),(90,-348,1507),(120,-296,1533),(140,-238,1564)][u]
                if i>10:x=-x
            if t==4 and u<=4:
                x,y,z=[(0,-397,1651),(54,-386,1648),(98,-351,1641),(128,-300,1630),(144,-238,1612)][u]
                if i>10:x=-x
            if u==5 and t in (3,4):y=-178
            row.append(point((x,y,z),blend('head','spine',.16 if t==0 else 0)))
        rows.append(row)
    for t in range(4,9):
        x=[16,20,22,24,25][t-4]
        for i in [9,11]:
            V[rows[t][i]][0]=x*(10-i)
            V[rows[t][i]][1]=V[rows[t][10]][1]-3
        if t>=6:
            for i in [1,-1]:
                V[rows[t][i]][0]=i*23
                V[rows[t][i]][1]=V[rows[t][0]][1]+3
    grid('lid',rows,(300,123),skip=lambda i,t:(t==3 and (i>=16 or i<4)) or (t>=4 and i in (9,10)) or (t>=6 and i in (19,0)))
    V[rows[-1][10]][1]=-130
    tp=[point((j*26,-187,1734),'head') for j in [-1,1]]
    p=patch('crown',(51,51))
    for i in range(20):
        if i in (0,1,10,11):continue
        ids=[rows[-1][i-1],rows[-1][i],tp[int(i<10)]]
        face(p,ids,[(.5+V[j][0]/138,.5+(V[j][1]+185)/130) for j in ids])
    def zipper(name,r1,r2,wh):
        a,b=len(r1),len(r2); i=j=0
        p=patch(name,wh)
        while i<a or j<b:
            nxt=(i+1)/a<=(j+1)/b
            face(p,[r1[i%a],r2[j%b],r1[(i+1)%a] if nxt else r2[(j+1)%b]],[(i/a,0),(j/b,1),((i+1)/a,0) if nxt else (j/b+1/b,1)])
            if nxt:i+=1
            else:j+=1
    zipper('collar',neck,rows[0],(161,26))
    # Sculpt using the landmarks of the face painting. Contours based on nose, cheeks and fringe.
    facegrid=[]
    for j,(width,yy,z,d,photo) in enumerate([
        (63,-324,1486,33,1110),(84,-351,1509,63,961),
        (96,-350,1523,74,890),(103,-354,1536,84,822),
        (108,-352,1553,86,735),(112,-349,1573,83,640),
        (114,-355,1595,87,531),(115,-368,1615,96,410),
        (116,-368,1637,100,290)]):
        row=[]
        for i in range(-5,6):
            u=abs(i);f=[0,.146,.36,.57,.79,1][u]
            x=f*width*np.sign(i)
            y=yy+d*[0,.022,.080,.207,.478,1][u]
            if j in (2,3,4) and u<2:
                y-=([6,2],[17,11],[9,3])[j-2][u]
            if j in (5,6) and u==2:y+=4
            if j==6 and i<=0:y-=12
            if j==7 and i<=1:y-=9
            if u==4 and j>=3:y-=7
            row.append(point((x,y,z+(f**3)*(max(0,4-j)*5-max(0,j-6)*10)),'head'))
        facegrid.append(row)
    # Two additional rows turn the swept fringe out from the forehead.
    # They taper back into the existing temple edges so the liner stays welded.
    def lock(row_a,row_b,which):
        ids=[]
        for i in range(1,10):
            pt=V[row_a[i]]*.5+V[row_b[i]]*.5
            if which==0:
                pt[2]=[1587,1586,1589,1592,1587,1588,1589,1589,1587][i-1]
                pt[1]=[-349,-346,-348,-355,-363,-356,-349,-345,-342][i-1]
            else:
                pt[2]=[1609,1607,1605,1603,1603,1605,1606,1606,1604][i-1]
                pt[1]=[-353,-379,-382,-379,-383,-373,-365,-357,-345][i-1]
            ids.append(point(pt,'head'))
        return ids
    # Keep original geometry either side, redistribute the arcs at the hairline.
    lower=lock(facegrid[5],facegrid[6],0)
    upper=lock(facegrid[6],facegrid[7],1)
    for i,k in enumerate(facegrid[6][1:10]):
        V[k][2]=.5*(V[lower[i]][2]+V[upper[i]][2])
        V[k][1]=[-352,-371,-368,-365,-377,-362,-354,-347,-344][i]
    ulist=[0,.104,.204,.312,.43,.50,.57,.688,.796,.896,1]
    levels=[0,149,220,288,375,470,579,700,820]
    grid('face',facegrid,(173,157),False,skip=lambda i,t:t in (5,6),ts=levels,us=ulist)
    p=patches[-1]
    face_uv={k:(u0,l/820) for l,row in zip(levels,facegrid) for k,u0 in zip(row,ulist)}
    for row,l in [(lower,536),(upper,627)]:
        face_uv.update({k:(u0,l/820) for k,u0 in zip(row,ulist[1:-1])})
    for k in [facegrid[6][i] for i in [1,2,3,4,5,6,7,8,9]]:
        i=facegrid[6].index(k)
        face_uv[k]=(ulist[i],[583,571,585,569,580,578,591,582,579][i-1]/820)
    for i in [5,6]:
        a,b=facegrid[i],facegrid[i+1]; c=lower if i==5 else upper
        for r,q in [(a[1:-1],c),(c,b[1:-1])]:
            for j in range(8):
                ids=[r[j],r[j+1],q[j+1],q[j]]
                face(p,ids,[face_uv[k] for k in ids])
        for ids in [[a[0],a[1],c[0]],[a[0],c[0],b[0]],[b[0],c[0],b[1]],[a[-2],a[-1],c[-1]],[c[-1],a[-1],b[-1]],[c[-1],b[-1],b[-2]]]:
            face(p,ids,[face_uv[k] for k in ids])
    perimeter=facegrid[0]+[r[-1] for r in facegrid[1:-1]]+facegrid[-1][::-1]+[r[0] for r in facegrid[-2:0:-1]]
    outer=rows[3][-4:]+rows[3][:5]+rows[4][:5][::-1]+rows[4][-4:][::-1]
    inner=[]
    for i,k in enumerate(outer):
        x,y,z=V[k]
        inner.append(point((x*.902,y+16,z+(-7 if i>=9 else 6)),'head'))
    grid('visor',[outer,inner],(240,17))
    # cheek pads around the port with correspondence along curved edges
    p=patch('liner',(231,35))
    perimeter=perimeter[-3:]+perimeter[:-3]
    a=A([0,.8,4,6,8,10,12,15,17,19,21,23,24.5,26,27.5,29,31,33,36])/36
    b=np.arange(37)/36
    i=j=0
    while i<18 or j<36:
        nxt=(a[i+1] if i<18 else 2)<=(b[j+1] if j<36 else 2)
        face(p,[inner[i%18],perimeter[j%36],inner[(i+1)%18] if nxt else perimeter[(j+1)%36]],[(a[i],0),(b[j],1),(a[i+1],0) if nxt else (b[j+1],1)])
        if nxt:i+=1
        else:j+=1
    # form the fin out of the helmet itself
    rail=[]
    for j,(a,b,dy,dz) in enumerate([(rows[6][-1],rows[6][1],-12,18),(rows[7][-1],rows[7][1],-7,26),(rows[8][-1],rows[8][1],-4,19),(tp[0],tp[1],0,18.9296875),
                    (rows[8][11],rows[8][9],6,26),(rows[7][11],rows[7][9],19,35),(rows[6][11],rows[6][9],25,18),(rows[5][11],rows[5][9],20,8),(rows[4][11],rows[4][9],10,1)]):
        rail.append([a,point(V[a]*[.76,1,1]+[0,dy,dz],'head'),point(V[b]*[.76,1,1]+[0,dy,dz],'head'),b])
    grid('crest',rail,(42,160),False,sharp=.45)
    for i,r in enumerate([rail[0],rail[-1]]):
        cap('crestcap',[rows[4][10] if i else rows[6][0]]+r,(21,12),False)
def make_pack(torso):
    idx=[(9,7),(9,6),(9,5),(8,5),(7,5),(6,5),(5,5),(5,6),(5,7),(6,7),(7,7),(8,7)]
    rows=[[torso[t][i] for t,i in idx]]
    # curved corner transitions on back
    for w,dep in [(.93,9),(1,31),(.987,67),(.865,85)]:
        row=[]
        for i,(x,d) in enumerate([(-78,-142),(0,-148),(78,-142),(103,-103),(109,12),(102,109),(76,135),(0,139),(-76,135),(-102,109),(-109,12),(-103,-103)]):
            base=0 if i not in (0,1,2,6,7,8) else -13
            row.append(point((x*w,136+.79*d*w+.61*(dep+base),1373-.61*d*w+.79*(dep+base)),'spine'))
        rows.append(row)
    grid('packrim',rows,(233,47),sharp=.32)
    mid=point((0,197,1442),'spine')
    p=patch('pack',(97,119),.19)
    for i,k in enumerate(row):
        ids=[row[i-1],k,mid]
        face(p,ids,[(.5+V[j][0]/196,.5+(.79*(V[j][1]-136)-.61*(V[j][2]-1373))/260) for j in ids])
def build():
    neck=build_rider()
    helmet(neck)
    print('rider',len(V),len(F))
def closed(name,rows,wh,capwh=None,sharp=.4,fan=False):
    grid(name,rows,wh,sharp=sharp)
    if capwh:
        cap(name+'end',rows[0],capwh,fan)
        cap(name+'end',rows[-1],capwh,fan)
    return rows
def chassis():
    # motor, tank, saddle and tail unit all share a continuous spine
    rows=[]
    for i,(y,x,top,knee,bot) in enumerate([
        (-472,65,923,844,765),(-396,117,970,853,711),(-268,147,1009,794,519),
        (-185,141,1014,785,389),(-110,137,1012,790,366),(55,106,970,800,358),
        (128,83,914,785,382),(191,81,877,784,562),(248,92,866,805,697),
        (360,105,862,813,760),(498,114,906,846,807),(561,109,957,868,828),
        (599,104,982,890,839),(736,104,1036,937,899),(936,84,1074,1008,979),
        (966,69,1066,1021,1006)]):
        r=[]
        for j,(xx,z) in enumerate([(0,top),(.76,top-(top-knee)*.1),(1,top-(top-knee)*.31),(.96,knee),
           (.99,knee-(knee-bot)*.68),(.76,bot),(0,bot),(-.76,bot),(-.99,knee-(knee-bot)*.68),
           (-.96,knee),(-1,top-(top-knee)*.31),(-.76,top-(top-knee)*.1)]):
            if 2<=i<=6 and j in [4,8]:xx*=.99
            r.append(point((xx*x,y,z),'frame'))
        rows.append(r)
    grid('core',rows,(247,408),sharp=.4,skip=lambda i,t:t==2 and i in (3,8))
    cap('grille',rows[0],(32,31),True)
    cap('brakeLight',rows[-1],(52,21),True)
    for sg in (-1,1):
        # swept sculpted side panel with a rolled shoulder and lower return
        outline=[(-570,862,190),(-541,894,191),(-321,925,187),(-157,903,180),(-105,789,175),
                 (5,666,169),(-61,583,193),(-261,381,183),(-293,394,179),(-352,564,203)]
        shell=[]
        for scale,dx in [(.91,-32),(1,-12),(.958,5),(.84,14)]:
            row=[]
            for y,z,x in outline:
                row.append(point((sg*((max(x-22,157)) if dx==-32 else x+dx),-288+(y+288)*scale,704+(z-704)*scale),'frame'))
            shell.append(row)
        grid('flankedge',shell,(288,19),sharp=.62)
        for k,name,wh in [(0,'flankback',(84,79)),(-1,'flank',(179,152))]:
            row=shell[k];p=patch(name,wh,.62)
            if k==0:
                # Return the panel into the engine casting at a recessed rectangular socket
                def plane(j):return ((V[j][1]+601)/635,(V[j][2]-361)/574)
                inner=[point((sg*164,yy,zz),'frame') for yy,zz in [(-311,785),(-214,771),(-193,607),(-285,595)]]
                for m,(a,b) in enumerate([(0,3),(3,5),(5,8),(8,10)]):
                    first=inner[m];last=inner[(m+1)%4]
                    for h in range(a,b):
                        ids=[row[h],row[(h+1)%10],first if h<a+1 else last]
                        face(p,ids,[plane(j) for j in ids])
                    ids=[first,row[a+1],last]
                    face(p,ids,[plane(j) for j in ids])
                outer=[rows[h][i*sg] for h,i in [(2,3),(3,3),(3,4),(2,4)]]
                grid('intake',[inner,outer],(76,11),sharp=.85)
                continue
            mid=point((sg*232,-334,627),'frame')
            for i in range(len(row)):
                seq=[row[i-1],row[i],mid]
                face(p,seq,[((V[l][1]+601)/635,(V[l][2]-361)/574) for l in seq])
        # tapered swing arm, axle boss & integral footrests
        swing=[]
        for y,z,d,h in [(118,504,23,43),(194,452,23,103),(393,413,24,39),(673,331,20,34),(708,328,17,27)]:
            swing.append(loop((sg*109 if y>150 else sg*92,y,z),(sg*d,0,0),(0,0,h),6,'frame',expo=.58))
        grid('swing',swing,(60,137),sharp=.46)
        cap('swingend',swing[-1],(21,14))
        peg=[section((sg*x,208,380),(sg,0,0),r,'frame',6,(0,1,0)) for x,r in [(126,14),(272,14)]]
        grid('peg',peg,(39,31));cap('pegend',peg[-1],(14,14))
    # bent two-into-one side pipe and brushed metal silencer
    exhaust=[]
    bends=[(67,-147,352,26),(87,-111,319,26),(155,59,326,34),(180,231,334,34),
           (212,460,392,36),(219,535,416,56),(220,829,503,68),(220,908,527,65),
           (220,943,537,54),(220,961,542,48),(220,962,542,34),(220,922,531,32)]
    for i,(x,y,z,r) in enumerate(bends):
        a=A(bends[min(9,i+1)][:3])-A(bends[max(0,min(8,i-1))][:3])
        exhaust.append(section((x,y,z),(.12,.35,-.89) if i==0 else a,r,'frame',8))
    grid('exhaust',exhaust,(89,293),sharp=.36)
    cap('pipeend',exhaust[-1],(26,26))
    # plate carrier
    rail=[loop((0,814,951),(18,0,0),(0,12,8),4,'frame',.5),
          loop((0,915,788),(18,0,0),(0,11,7),4,'frame',.5),
          loop((0,952.831,735.82),(18,0,0),(0,10.53,5.62),4,'frame',.5)]
    grid('rack',rail,(24,59),sharp=.95)
    plate=[loop((0,y,z),(108,0,0),(0,-66,110),4,'frame',.5) for y,z in [(992,654),(1007,662)]]
    grid('plateedge',plate,(76,10))
    cap('plateback',plate[0],(28,30));cap('plate',plate[-1],(53,61))
def steering():
    # headlamp nacelle
    nose=[]
    for y,x,zt,zb in [(-474,114,1050,773),(-539,140,1117,765),(-662,157,1108,760),(-763,149,1059,789),
                      (-885,123,1005,851),(-938,96,990,890),(-950,82,987,907)]:
        r=[]
        for xx,v in [(0,1),(.75,.96),(1,.63),(.92,.25),(.56,0),(-.56,0),(-.92,.25),(-1,.63),(-.75,.96)]:
            if v==0:xx=np.sign(xx)*(.91 if y>=-662 else (.74 if y>=-763 else .56))
            r.append(point((xx*x,y,zb+v*(zt-zb)),'fork'))
        nose.append(r)
    grid('nose',nose,(197,145),sharp=.54)
    cap('dash',nose[0],(75,54),True)
    lamp=[nose[-1]]
    for y,k in [(-944,.80),(-958,.72)]:
        lamp.append([point((V[j][0]*k,y,951+(V[j][2]-951)*k),'fork') for j in nose[-1]])
    grid('rim',lamp,(98,11))
    cap('headLight',lamp[-1],(59,26),True)
    # double curvature of the windshield
    glass=[]
    for y,z,w,d in [(-562,1107,108,21),(-572,1177,124,26),(-646,1261,108,23),(-662,1274,94,22)]:
        glass.append([point((w*x,y+d*k,z-abs(x)**3*14),'fork') for x,k in [(-1,.12),(-.77,-.66),(0,-1),(.77,-.66),(1,.12),(.92,.87),(0,.24),(-.92,.87)]])
    grid('glass',glass,(154,67),sharp=.38)
    cap('glassedge',glass[-1],(55,12),True)
    for sg in (-1,1):
        # gold inverted stanchions
        shaft=[]
        for z,r in [(781,30),(677,33),(649,38),(632,27),(392,24),(373,35),(329,36),(301.862483,28)]:
            y=-740+(z-330)*.433
            shaft.append(section((sg*(91 if z>740 else 101),y,z),(0,.433,1),r,'fork',7))
        grid('fork',shaft,(60,193),sharp=.36)
        cap('drop',shaft[-1],(22,20))
        bar=[]
        for x,y,z,r in [(56,-471,978,17),(82,-438,978,17),(180,-441,980,19),(254,-427,984,17),(285,-420,981,18),(409,-401,971,17)]:
            bar.append(loop((sg*x,-473.85,z),(-sg*r,0,0),(0,0,sg*r),6,'fork') if x==56 else section((sg*x,y,z),(sg,.77 if x==82 else .17,0),r,'fork',6,(0,1,0)))
        grid('bar',bar,(38,82),sharp=.36);cap('barend',bar[-1],(18,18))
        stalk=[section((sg*x,y,z),(.4*sg,0,1),r,'fork',5) for x,y,z,r in [(227,-435,994,10),(283,-466,1083,10),(379,-458,1129,11)]]
        grid('stalk',stalk,(22,54))
        mirror=[]
        for y,s in [(-489,.56),(-473,1),(-444,.94),(-435,.78)]:
            mirror.append([point((sg*(410+dx*s),y,1158+dz*s),'fork') for dx,dz in [(-60,-33),(-71,15),(-53,28),(55,43),(68,28),(56,-20),(15,-33)]])
        grid('mirror',mirror,(88,25),sharp=.42)
        cap('mirrorgloss',mirror[0],(36,20));cap('silver',mirror[-1],(35,22),True)
    mud=[]
    for y,z,w in [(-1030,618,58),(-955,678,65),(-849,721,69),(-740,738,72),(-634,726,70),(-538,687,62)]:
        mud.append([point((w*u,y,z+k),'fork') for u,k in [(-1,-18),(-.74,-2),(0,3),(.74,-2),(1,-18),(.87,-32),(0,-30),(-.87,-32)]])
    closed('mud',mud,(78,126),(32,12),.45,True)

def allparts():
    build();chassis();steering()
    print('all',len(V),len(F),len(patches),sum(a['wh'][0]*a['wh'][1] for a in patches))
def orient():
    ed=defaultdict(list)
    for j,(tri,*_) in enumerate(F):
        for a,b in zip(tri,tri[1:]+tri[:1]):
            ed[tuple(sorted((a,b)))].append((j,a<b))
    print('edges',Counter(map(len,ed.values())))
    neigh=defaultdict(list)
    for group in ed.values():
        if len(group)==2:
            (i,a),(j,b)=group
            neigh[i].append((j,a==b));neigh[j].append((i,a==b))
    seen=set();shells=0
    for i in range(len(F)):
        if i in seen:continue
        flip={i:False};q=[i]
        for j in q:
            for k,reversed in neigh[j]:
                if k not in flip:
                    q.append(k)
                    flip[k]=flip[j]^reversed
        seen.update(q);shells+=1
        ind=A([F[k][0][::-1] if flip[k] else F[k][0] for k in q])
        x=A(V)[ind];x-=x.mean((0,1))
        inward=(x[:,0]*np.cross(x[:,1],x[:,2])).sum()<0
        for k in q:
            if inward^flip[k]:
                abc,uv,st,l=F[k]
                F[k]=[abc[::-1],uv[::-1],st[::-1],l]
    return shells

def arrange():
    def attempt(sc,mode):
        gap=10
        spaces=[(0,0,1024,1024)]
        def key(p):
            w,h=p['wh'];return (w*h,max(w,h),w+h)[mode%3]
        for p in sorted(patches,key=key,reverse=True):
            w,h=[int(v*sc)+gap for v in p['wh']]
            opts=[]
            for x,y,dx,dy in spaces:
                for j,(a,b) in enumerate([(w,h),(h,w)]):
                    if a>dx or b>dy:continue
                    score=(min(dx-a,dy-b),max(dx-a,dy-b)) if mode<3 else (dx*dy-a*b,min(dx-a,dy-b))
                    opts.append((score,x,y,a,b,j))
            if not opts:return False
            _,x,y,a,b,j=min(opts)
            p['box']=(x+gap*.5,y+gap*.5,a-gap,b-gap,j)
            nxt=[]
            for u,v,r,s in spaces:
                if x>=u+r or y>=v+s or x+a<=u or y+b<=v:nxt.append((u,v,r,s));continue
                if x>u:nxt.append((u,v,x-u,s))
                if y>v:nxt.append((u,v,r,y-v))
                if x+a<u+r:nxt.append((x+a,v,u+r-x-a,s))
                if y+b<v+s:nxt.append((u,y+b,r,v+s-y-b))
            spaces=[t for t in set(nxt) if not any(u<=t[0] and v<=t[1] and u+r>=t[0]+t[2] and v+s>=t[1]+t[3] and t!=(u,v,r,s) for u,v,r,s in nxt)]
        return True
    for i in range(108,60,-1):
        if any(attempt(.01*i,j) for j in (1,0,2,3)):break
    print('UV scale',i)
    for p in patches:
        x,y,w,h,j=p['box']
        for k in p['f']:
            uv=F[k][1]
            if j:uv=uv[:,::-1]
            F[k][1]=(uv*[w,h]+[x,y])
def attribs():
    P=A(V); T=A([f[0] for f in F])
    x=P[T]
    e=np.roll(x,-1,axis=1)-x
    e=e/np.linalg.norm(e,axis=-1,keepdims=True).clip(.000001)
    angle=np.arccos((-e*np.roll(e,1,axis=1)).sum(-1).clip(-1,1))
    n=np.cross(e[:,0],e[:,1])
    n/=np.linalg.norm(n,axis=1,keepdims=True).clip(1e-8)
    N=np.zeros_like(P)
    np.add.at(N,T,angle[:,:,None]*n[:,None,:])
    N/=np.linalg.norm(N,axis=1,keepdims=True).clip(1.e-7)
    return P,T,N,n
