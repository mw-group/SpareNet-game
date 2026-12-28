# Draw in mm.  +depth faces the viewer.  A single atlas chart can span
# several bands of the same continuous cage. Each quad carries brush space (u,v).
P=[]; W=[]; F=[]; tex=[]; part=[]
def point(x,d,z,w='head'):
    P.append((x,d,z)); W.append({w:1} if isinstance(w,str) else w)
    return len(P)-1
def face(vs,key,uv):
    F.append(list(vs));tex.append(list(uv));part.append(key)
def band(key,a,b,j,k=None,start=0,end=None,skip=(),u0=0):
    n=len(a)
    end=n if end is None else end
    k=j+1 if k==None else k
    for i in range(start,end):
        if i in skip:continue
        u=i-u0
        face([a[i%n],a[(i+1)%n],b[(i+1)%len(b)],b[i%len(b)]],key,[(u,j),(u+1,j),(u+1,k),(u,k)])
def halfband(key,a,b,j,k):
    # b has half the count of a
    for i in range(-len(b)//2,len(b)//2):
        l=i*2
        vs=[a[l],a[l+1],a[(l+2)%len(a)],b[(i+1)%len(b)],b[i]]
        co=[(l,j),(l+1,j),(l+2,j),(l+2,k),(l,k)]
        for indices in [[0,1,4],[1,3,4],[1,2,3]]:
            face([vs[h] for h in indices],key,[co[h] for h in indices])
def tip(key,ring,p,j,k,offset=0,step=1):
    for i in range(offset,len(ring)+offset):
        face([ring[i%len(ring)],ring[(i+1)%len(ring)],p],key,[(step*i,j),(step*(i+1),j),(step*(i+.5),k)])
def polar(key,rings,fracs,center,phase=0):
    n=len(rings[0])
    def uv(i,t):
        a=phase+2*pi*i/n
        return (sin(a)*t,cos(a)*t)
    for j,(r,t) in enumerate(zip(rings,fracs)):
        for i in range(n):
            l=(i+1)%n
            if j==len(rings)-1: face([r[i],r[l],center],key,[uv(i,t),uv(l,t),(0,0)])
            else:
                s=rings[j+1];q=fracs[j+1]
                face([r[i],r[l],s[l],s[i]],key,[uv(i,t),uv(l,t),uv(l,q),uv(i,q)])
def ring(n,fun):
    return [point(*fun(i*2*pi/n,i)) for i in range(n)]
def blend(a,b,w):
    return {a:1-w,b:w}
def mirror(points):
    return [point(*v) for v in points]+[point(-x,d,z) for x,d,z in points[-2:0:-1]]
# Portrait. Rows turn from the cheek over the hooked side locks and round
# the nape. The front quiff rises from a centre part, scoops, then turns up.
front=[
[(0,160,922),(36,157,922),(77,150,924),(114,139,925),(144,120,927),(164,93,929),(177,62,932),(182,30,934),(183,0,934)],
[(0,240,936),(50,237,936),(104,226,937),(153,210,940),(191,186,942),(213,154,946),(232,113,955),(249,63,955),(256,0,956)],
[(0,286,959),(58,282,959),(119,271,960),(173,251,964),(215,225,970),(248,185,978),(270,137,989),(293,79,982),(303,0,981)],
[(0,313,996),(54,311,996),(119,301,997),(181,281,997),(231,248,1004),(264,206,1012),(284,148,1020),(311,90,1015),(343,12,1012)],
[(0,330,1046),(45,329,1046),(114,320,1046),(182,302,1046),(237,270,1046),(272,219,1049),(292,159,1053),(315,98,1053),(367,30,1057)],
[(0,337,1084),(31,336,1084),(111,331,1084),(181,312,1084),(237,282,1084),(273,229,1084),(291,167,1084),(309,120,1084),(364,33,1091)],
[(0,338,1112),(33,337,1112),(111,332,1112),(181,314,1112),(238,283,1112),(269,236,1112),(285,173,1110),(324,147,1102),(363,63,1107)],
[(0,338,1141),(31,337,1141),(110,330,1141),(181,313,1141),(235,283,1141),(264,233,1141),(275,186,1135),(343,170,1120),(386,74,1139)],
[(0,336,1192),(53,334,1192),(113,328,1192),(174,311,1192),(220,285,1186),(250,245,1179),(263,207,1168),(351,185,1161),(395,78,1187)],
[(0,330,1262),(56,329,1262),(108,322,1254),(154,310,1240),(190,292,1221),(208,269,1210),(254,226,1205),(336,185,1216),(378,77,1231)],
[(0,316,1363),(50,315,1368),(82,316,1319),(126,310,1282),(170,297,1251),(203,272,1236),(244,245,1241),(309,185,1240),(350,98,1256)],
[(0,326,1372),(47,337,1378),(83,350,1320),(129,346,1276),(177,328,1249),(221,304,1233),(260,282,1236),(304,226,1247),(335,131,1266)],
[(0,323,1417),(52,337,1417),(101,354,1360),(154,362,1325),(205,341,1290),(249,303,1278),(287,272,1288),(320,214,1304),(339,136,1290)],
[(0,312,1446),(56,330,1442),(114,323,1415),(167,312,1370),(218,291,1335),(258,255,1315),(290,225,1328),(310,176,1333),(329,118,1307)],
[(0,277,1459),(63,275,1453),(123,278,1431),(182,268,1400),(232,231,1374),(270,197,1345),(299,174,1324),(321,141,1316),(326,94,1322)]]
# Side and back profile columns finish at the shaped hem of the kerchief.
side=[
(182,-41,932),(257,-48,950),(311,-51,974),(352,-54,1018),(377,-43,1070),
(373,-36,1097),(379,-30,1118),(386,-17,1142),(393,-14,1187),(382,-19,1222),(368,-24,1249),(361,-26,1263),(354,-26,1277),(348,-26,1291),(344,-26,1305)]
# Shape back hair as swept rope-like coils leading into the chignon
B=[]
for j,f in enumerate(front):
    t=[0,.08,.17,.245,.33,.44,.53,.60,.67,.73,.79,.84,.89,.94,1.][j]
    row=f+[side[j]]
    for i in range(10,17):
        a=pi*(16-i)/14
        z0=932-12*cos(a)
        top=[1250,1190,1126,1170,1222,1251,1263][i-10]
        z=z0+(top-z0)*t
        # rounded undercut and a second crest
        rad=np.interp(t,[0,.08,.17,.245,.33,.44,.53,.60,.67,.73,.79,.84,.89,.94,1.],[.50,.685,.78,.872,.917,.976,.988,.972,.955,.932,.94,.957,.962,.949,.917])
        if i<12: rad=rad*.73+.27*side[j][0]/387
        rad+=.023*sin(a*12+5*t)*sin(pi*t)
        x=381*sin(a)*rad
        d=-22-330*cos(a)*rad
        if i==10: z=.5*z+.5*side[j][2]
        if i==11: z=.82*z+.18*side[j][2]
        row.append((x,d,z))
    B.append(mirror(row))
# replace an elliptical opening in the back with a swept bun
def window(rows,left,right,lo,hi):
    return ([rows[hi][i] for i in range(left,right)]+
            [rows[j][right] for j in range(hi,lo,-1)]+
            [rows[lo][i] for i in range(right,left,-1)]+
            [rows[j][left] for j in range(lo,hi)])
for j in range(14):
    if j==13:continue
    k=j+2 if j==12 else j+1
    band('face',B[j],B[k],j,k,start=-8,end=8,skip=[-1,0] if j in [5,6] else [])
    band('hair',B[j],B[k],j,k,start=8,end=24,skip=range(14,18) if 2<=j<8 else [],u0=16)
hole=window(B,14,18,2,8)
# Sweep the silver coil through progressively smaller rings.
# Stitch in angular order to carry the spiral over the back of the bun.
bun=[]
for i,ix in enumerate(hole):
    a=(i-2)*pi/10
    P[ix]=(-98*sin(a),-320-24*cos(a),1063+84*cos(a))
bun.append(hole[2:]+hole[:2])
for n,dep,rx,rz in [(16,350,116,104),(16,383,120,110),(12,413,107,99),(10,439,82,75),(6,455,48,44)]:
    bun.append(ring(n,lambda a,i:(-rx*sin(a),-dep-6*cos(a),1063+rz*cos(a))))
bun.append([point(0,-463,1063)])
def coil(a,b,ra,rb):
    i=k=0
    n=len(a);m=len(b)
    def pt(i,t,r):return r*sin(i*2*pi/t),r*cos(i*2*pi/t)
    while i<n or k<m:
        vs=[a[i%n]];cs=[pt(i,n,ra)]
        x=(i+.5)/n;y=(k+.5)/m
        if x<=y or m==1:
            i+=1;vs.append(a[i%n]);cs.append(pt(i,n,ra))
        if x>=y and m>1:
            k+=1;vs.append(b[k%m]);cs.append(pt(k,m,rb))
        vs.append(b[(k-1)%m] if x>=y and m>1 else b[k%m])
        cs.append(pt(k-1 if x>=y and m>1 else k,m,rb))
        face(vs,'bun',cs)
        if m==1 and i==n:break
rr=[1,.91,.795,.637,.465,.252,0]
for i in range(6):coil(bun[i],bun[i+1],rr[i],rr[i+1])
# button nose
nose=[window(B,-1,1,5,7)]
for dep,rx,rz in [(357,26,21),(366,18,14)]:
    nose.append(ring(8,lambda a,i:(rx*sin(a-pi/4),dep,1110+rz*cos(a-pi/4))))
polar('nose',nose,[1,.62,.38],point(0,369,1109),-pi/4)
# fitted band and soft crown. Spherical arc from the hand cut hem
R=[B[-1]]
for l in range(2):
    r=[]
    for i,id in enumerate(R[0]):
        x,d,z=P[id]
        a=math.atan2(x,d+12)
        front_amt=max(0,cos(a))
        add=21 if l==0 else 29
        r.append(point(x+add*sin(a),d+add*cos(a),z+(-7 if l==0 else 9)+19*front_amt**.55))
    R.append(r)
for j in range(1,7):
    t=j/7
    def crown(a,i):
        x,d,z=P[R[2][i]]
        phi=math.atan2(x,d+12)
        phi+=(math.atan2(sin(a-phi),cos(a-phi)))*t
        theta0=math.acos((z-1230)/359.35546875)
        theta=(1-t)*theta0
        rad0=math.hypot(x,d+12)/sin(theta0)
        rad=(388-13*cos(phi)**2)
        rad=(rad+(rad0-rad)*(1-t)**2)*sin(theta)
        return (rad*sin(phi),-12+rad*cos(phi),1230+359.35546875*cos(theta))
    r=ring(32,crown)
    if j>=5:r=r[::2]
    R.append(r)
for j in range(6):band('scarf',R[j],R[j+1],j,start=-16,end=16)
halfband('scarf',R[6],R[7],6,7)
for i in range(-8,8):
    face([R[7][i],R[7][i+1],R[8][i+1],R[8][i]],'scarf',[(i*2,7),(i*2+2,7),(i*2+2,8),(i*2,8)])
tip('scarf',R[-1],point(0,-12,1589.35546875),8,9,-8,2)
print('Head budget',len(P))
# continuous dress, bodice and neck
# hem rolls back in to a gathered petticoat. Trim sits on the turn
D=[]
profile=[
 (222,274,211,15,10),(206,291,226,22,12),(223,296,230,22,12),
 (302,283,229,17,7),(437,250,217,14,1),(589,192,178,7,0),
 (604,191,178,0,0),(646,190,178,0,0),
 (693,204,191,0,0),(754,217,192,0,0),(821,210,177,0,0),(862,179,150,0,0),
 (879,130,124,0,0),(904,92,93,0,0)]
for j,(z,rx,ry,g,curve) in enumerate(profile):
    def skirt(a,i):
        i=min(i,24-i)
        front=max(0,cos(a))
        fold=cos(a*12)*.5
        # soften gathers near apron
        f=g*(fold*(1-.8*front**6)+.24*cos(a*6))
        x=(rx+f)*sin(a)
        d=(ry+f)*cos(a)+ (5 if j<11 else 0)
        h=z-fold*curve
        if j<=7:
            leg=['legL','legR']
            bias=np.clip(.5+.5*x/115,0,1)
            leg_pct=[.80,.82,.82,.61,.31,.04,0,0][j]+front**2*[-.124,-.095,-.073,.065,.122,.015,0,0][j]
            # let the back folds hang from the seat when the thighs rise
            leg_pct-=(max(0,-cos(a))**6)*[.118,.149,.131,.072,.032,0,0,0][j]
            chest=[0,0,0,0,.19,.7,.81,.94][j]
            w={'hips':1-chest-leg_pct,'chest':chest,leg[0]:leg_pct*(1-bias),leg[1]:leg_pct*bias}
        else:
            if j in [8,9,10,11] and 5<=i<=7:
                x=[199,212,203,184][j-8] - (7 if i!=6 else 0)
                x*=1 if a<pi else -1
                d=(6-i)*[51,78,74,47][j-8]
                h+=[7,0,-7,-4][j-8] if i!=6 else 0
            t=np.interp(i,[0,4,5,6,7,8,12],[0,.06,.25,.21,.137,.025,0])
            if j==12:t*=.12
            w=blend('chest','armR' if a<pi else 'armL',t) if j<=12 else blend('chest','head',.48)
            if j==12:h-=17*cos(a)**8
        return x,d,h,w
    D.append(ring(24,skirt))
for j in range(len(D)-1):
    band('dress',D[j],D[j+1],j,start=-12,end=12,skip=[5,6,-6,-7] if 8<=j<=10 else [])
# fan transition 24 -> 32 around neck
def join(key,a,b,j,k):
    i=l=0
    n,m=len(a),len(b)
    while i<n or l<m:
        old=i,l
        if (i+1)*m < (l+1)*n: i+=1
        elif (l+1)*n < (i+1)*m: l+=1
        else: i+=1;l+=1
        ia,ib=old
        vs=[a[ia%n]];coords=[(ia/n,j)]
        if i!=ia:vs.append(a[i%n]);coords.append((i/n,j))
        if l!=ib:vs.append(b[l%m]);coords.append((l/m,k))
        vs.append(b[ib%m]); coords.append((ib/m,k))
        face(vs,key,coords)
join('neck',D[-1],B[0],0,1)
print('dress budget',len(P))
# bell sleeves. The first ring of the sleeve grows directly from the armhole
for s in [1,-1]:
    armname='armR' if s==1 else 'armL'
    def seam(i,j):return D[j][s*i]
    armroot=[seam(6,11)]+[seam(5,j) for j in [11,10,9,8]]+[seam(6,8)]+[seam(7,j) for j in [8,9,10,11]]
    sleeve=[armroot]
    for j,(cx,cy,cz,rx,rd,angle,wt) in enumerate([
        (239,2,776,85,81,50,.39),(285,6,732,86,83,41,.68),
        (330,11,657,90,84,37,.98),(360,16,608,97,90,36,1),
        (379,18,580,86,79,36,1),(386,20,569,65,64,36,1),
        (394,20,560,73,70,36,1),(413,21,537,72,69,36,1),(418,23,529,55,51,36,1),
        (437,26,504,53,61,36,1),(464,29,471,45,60,34,1),
        (491,28,442,34,48,33,1),(502,30,430,23,36,32,1)]):
        def armsection(a,i):
            co=cos(a)
            ang=radians(angle)
            puff=[0,0,2,5,7,4,0,0,0,0,0,0,0][j]*cos(5*a)
            x=cx+(rx+puff)*cos(ang)*co
            d=cy+(rd+puff)*sin(a)
            z=cz+(rx+puff)*sin(ang)*co
            if j==0: z-=7+4*co; x+=14-6*co
            if j>=9:
                z+=5*sin(a)*max(0,j-10)
                # rounded arc from the middle finger to the outer edge
                z+=max(0,j-10)*(5.4*sin(a)**2-1.0)
                x-=max(0,j-10)*1.4*sin(a)**2
                x-=3*sin(a)*max(0,j-10)
            wgt=wt
            if j<=2:
                wgt+=[.13,.12,.018][j]*max(0,sin(a))
                if i==4:
                    wgt+=[-.035,-.018,0][j]
                    if j==0:x+=10; d-=2
                if i==5 and j==0:x+=14;d-=3
            t=min(1,max(0,(j-1)/7))
            x-=23*t
            z-=20*t+max(0,(t-.6)*26)
            d+=24*t
            wgt-=[0,.039,.261,.304,.286,.245,.218,.196,.168,.127,.091,.070,.063][j]
            return x*s,d,z,blend('chest',armname,wgt)
        sleeve.append(ring(10,armsection))
    for j in range(13):
        band(('sleeve' if j<8 else 'hand')+str(s),sleeve[j],sleeve[j+1],j,start=-5,end=5,skip=[3,4] if j==9 else [])
    tip('hand'+str(s),sleeve[-1],point(486*s,54,392,blend("chest",armname,.95)),13,14,-5)
    th=[window(sleeve,3,5,9,10)]
    for cx,cy,cz,r in [(406,82,454,24),(409,92,436,18)]:
        th.append(ring(6,lambda a,i: (s*(cx-23+r*(.86*cos(a)+.42*sin(a))),cy+24+r*(.47*cos(a)-.65*sin(a)),cz-30+6*cos(a)-13*sin(a),blend("chest",armname,.913))))
    for j in range(2):band('thumb'+str(s),th[j],th[j+1],j)
    tip('thumb'+str(s),th[-1],point(389*s,122,397,blend("chest",armname,.92)),2,3)
print('sleeves',len(P))
# The underside bridges to both stocking openings, without an interior cap.
mid=point(0,0,272,'hips')
for s in [1,-1]:
    name='legR' if s==1 else 'legL'
    foot=[]
    for j,(z,cx,cy,rx,rd,wt) in enumerate([(256,120,0,82,92,.96),(182,124,0,78,84,1),(137,126,0,70,69,1),(141,127,5,88,92,1),(122,128,16,94,113,1),(101,129,34,99,134,1),(69,130,36,98,142,1),(31,130,35,102,146,1),(9,130,35,99,141,1),(0,130,33,57,72,1)]):
        def shoe(a,i):
            toe=max(0,cos(a))
            shape=1+.09*sin(2*a)**2 if j>=5 else 1
            x=cx+rx*sin(a)*shape + (toe*7 if j>=5 else 0)
            y=cy+rd*cos(a)*shape
            h=z-toe*[0,0,28,29,25,16,0,0,0,0,0][j]
            # Roll the outsole up at the heel and toe. The planted footprint
            # rolls gently into the ground, the front and side leather follow the bevel.
            if j>=5:
                rise=11+16*abs(cos(a))**2+8*toe**3
                h+=rise*[0,.23,.56,.91,.29][j-5]+(1 if j==9 else 0)+(3 if j>=8 and cos(a)<-.2 else 0)
            return (s*x,y,h,blend('hips',name,wt))
        foot.append(ring(12,shoe))
    outer=[D[0][s*i] for i in range(13)]+[mid]
    # Match the stocking to the right or left half of the hem opening.
    inn=foot[0]
    key='lining'+str(s)
    order=[-2,-1,0,1,2,2,3,4,4,5,6,7,8,9,10]
    for i in range(14):
        f=[outer[i],outer[(i+1)%14]]
        co=[(i/14,0),((i+1)/14,0)]
        for l in range(order[i+1],order[i]-1,-1):
            f.append(inn[l]);co.append(((l+2)/12,1))
        face(f,key,co)
    for j in range(len(foot)-1):band('foot'+str(s),foot[j],foot[j+1],j,start=-6,end=6)
    polar('sole'+str(s),[foot[-1]],[1],point(s*130,21,0,name))
# Round off the silhouette of the two swept locks. Each midpoint is shared.
for s in [1,-1]:
    for col,xyz in [(1,(59,314,1443)),(3,(169,338,1368))]:
        ends={B[12][col*s],B[14][col*s]}
        mid=point(s*xyz[0],xyz[1],xyz[2])
        for k in range(len(F)):
            if not ends.issubset(F[k]):continue
            q=F[k]
            h=next(i for i in range(4) if {q[i-1],q[i]}==ends)
            q=q[h:]+q[:h];uv=tex[k][h:]+tex[k][:h]
            F[k]=[mid,q[0],q[1]];tex[k]=[(col*s,13),uv[0],uv[1]]
            face([mid]+q[1:],'face',[(col*s,13)]+uv[1:])
# remove unused control points
ids=sorted({v for f in F for v in f})
index={v:i for i,v in enumerate(ids)}
P=np.array([P[v] for v in ids],float)
W=[W[v] for v in ids]
for i,(x,d,z) in enumerate(P):
    if z>=920:
        P[i,0]*=1-.046*np.clip(1-abs(z-1070)/340,0,1)*np.clip((abs(x)-156)/185,0,1)
F=[[index[v] for v in f] for f in F]
print('TOTAL',len(P),len(F),sum(len(f)-2 for f in F))
import bmesh
from mathutils.bvhtree import BVHTree
def intersections(coords,tris,detail=False):
    bvh=BVHTree.FromPolygons(coords,tris,all_triangles=True)
    hits=[(i,j) for i,j in bvh.overlap(bvh) if i<j and not set(tris[i]).intersection(tris[j])]
    if detail:
        print('collisions',len(hits))
        for i,j in hits[:12]:print(i,j, np.round(coords[tris[i]]*1000).astype(int).tolist(),np.round(coords[tris[j]]*1000).astype(int).tolist())
    return len(hits)
body.data=bpy.data.meshes.new('Oto')
me=body.data
me.from_pydata(P*[.001,-.001,.001],[],F)
me.update()
for b in arm.data.bones:body.vertex_groups.new(name=b.name)
for g in body.vertex_groups:
    for i,w in enumerate(W):
        if w.get(g.name,0)>1e-6:g.add([i],w[g.name],'REPLACE')
assert set(g.name for g in body.vertex_groups)==set(b.name for b in arm.data.bones)
# atlas in upper left pixel coordinates
chart={
'face':(6,6,494,320,-8,8,[0,9,21,43,76,106,125,145,177,211,244,256,286,306,320]),
'hair':(514,6,327,216,-8,8,[0,16,33,49,67,90,111,127,141,154,168,181,194,206,216]),
'bun':(854,6,164,164,-1,1,[-1,1]),
'nose':(854,182,62,62,-1,1,[-1,1]),
'scarf':(6,338,1012,201,-16,16,[0,8,16,44,74,103,132,159,183,201]),
'dress':(6,551,691,301,-12,12,[0,12,23,56,110,166,174,192,212,233,257,273,290,301]),
'neck':(854,256,164,70,0,1,[0,1])}
for s in [-1,1]:
    j=(s+1)//2
    for key,info in {
    'lining':(514,235+j*52,323,39,0,1,[0,1]),
    'sleeve':(709+j*160,551,148,210,-5,5,[0,37,65,111,149,170,184,193,210]),
    'hand':(709+j*160,773,148,116,-5,5,[-8,-7,-6,-5,-4,-3,-2,-1,0,10,39,68,94,108,116]),
    'thumb':(709+j*160,901,141,98,0,6,[0,40,78,98]),
    'foot':(6+j*240,864,228,154,-6,6,[0,25,52,61,78,97,119,137,148,154]),
    'sole':(486+j*111,864,99,154,-1,1,[-1,1])}.items():
        chart[key+str(s)]=info
# The bounding rectangles also include the empty portions of curved charts.
# Check the gutters in pixels at the original atlas resolution.
for key1,(x,y,w,h,*_) in chart.items():
    assert x>=6 and y>=6 and x+w<=1018 and y+h<=1018
    for key2,(u,v,i,j,*_) in chart.items():
        if key1!=key2:assert max(u-x-w,x-u-i,v-y-h,y-v-j)>=12,(key1,key2)
def uv_at(key,u,v):
    x,y,w,h,a,b,steps=chart[key]
    return (x+w*(u-a)/(b-a),y+h*(1-(v+1)*.5 if steps[0]==-1 else 1-steps[int(v)]/steps[-1]))
layer=me.uv_layers.new(name='Oto')
for poly,key,coords in zip(me.polygons,part,tex):
    for li,co in zip(poly.loop_indices,coords):
        x,y=uv_at(key,*co)
        layer.data[li].uv=(x/1024,1-y/1024)
bm=bmesh.new();bm.from_mesh(me)
bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
print('manifold',all(v.is_manifold for v in bm.verts),'open edges',sum(not e.is_manifold for e in bm.edges),'minimum edge',min(e.calc_length() for e in bm.edges),'volume',bm.calc_volume(signed=True))
bmesh.ops.triangulate(bm,faces=bm.faces[:],quad_method='BEAUTY')
assert all(v.is_manifold for v in bm.verts)
assert all(e.calc_length()>=.008 for e in bm.edges)
assert len(bm.faces)<=3200 and bm.calc_volume(signed=True)>0
bm.to_mesh(me);bm.free();me.update()
for p in me.polygons:p.use_smooth=True
T=[list(p.vertices) for p in me.polygons]
assert intersections(P*.001,T,True)==0
if 'check' in args:script('verify')
