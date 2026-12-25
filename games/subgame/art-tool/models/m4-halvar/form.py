"""Control cages in drawing units, with a shared vertex at every join.
The coordinates are lateral offset, profile station, and drop from the crown."""
import bpy,bmesh,math,numpy as np
from math import sin,cos,pi,sqrt
from collections import Counter
V=[];F=[];W=[];U=[];T=[];charts={}
def add(x,y,t,w):
    V.append((x,y,t));W.append(w)
    return len(V)-1

def face(c,ii,uv):
    if len(ii)==4:
        a,b,d,e=[np.array(V[i]) for i in ii]
        # favour a short diagonal
        split=[[0,1,2],[0,2,3]] if np.linalg.norm(a-d)<np.linalg.norm(b-e) else [[0,1,3],[1,2,3]]
        for tr in split:face(c,[ii[j] for j in tr],[uv[j] for j in tr])
        return
    if len(set(ii))!=3:return
    charts.setdefault(c,len(charts));T.append(c);F.append(ii);U.append(uv)

def join(c,A,B,ua,ub,skip=lambda i,j:False):
    # bands of different resolution. The first and last vertices are shared meridians.
    i=j=0;n=len(A)-1;m=len(B)-1
    while i<n or j<m:
        a=(i+1)*m;b=(j+1)*n
        fs=[A[i]];us=[ua[i]]
        go=not skip(i,j)
        if a<=b:i+=1;fs.append(A[i]);us.append(ua[i])
        if a>=b:fs.append(B[j+1]);us.append(ub[j+1])
        fs.append(B[j]);us.append(ub[j])
        if a>=b:j+=1
        if go:face(c,fs,us)

def patch(c,ring,uv):
    for i in range(1,len(ring)-1):
        face(c,[ring[0],ring[i],ring[i+1]],[uv[0],uv[i],uv[i+1]])

def lin(a,b,n):return np.linspace(a,b,n+1)
def strip(x0,x1,v,n):return [(x,v) for x in lin(x0,x1,n)]
def close(r):return r+[r[0]]
def weight(names,amounts):
    return {x:y for x,y in zip(names,amounts) if y>0}
def mixw(w1,w2,f):
    return weight(set(w1)|set(w2),[(1-f)*w1.get(k,0)+f*w2.get(k,0) for k in set(w1)|set(w2)])
def ramp(x,a,b):
    t=min(1,max(0,(x-a)/(b-a)))
    return t*t*(3-2*t)
def shared(half,fn):
    r={1:[fn(1,i,v) for i,v in enumerate(half)]}
    r[-1]=[r[1][0]]+[fn(-1,i,v) for i,v in enumerate(half[1:-1],1)]+[r[1][-1]]
    return r
def radial(c,rings,us):
    for ri in range(1,len(rings)):
        join(c,close(rings[ri-1]),close(rings[ri]),close(us[ri-1]),close(us[ri]))
    patch(c,rings[-1],us[-1])

# Face planes. The brim, brow, eye sockets, moustache, beard, ear flap and
# nape run round one continuous set of loops. Keep generous area for the eyes.
hu=np.array([0,19,40,64,86,107,132,158,193,237,278,322,367,408,451])
hv=[6,22,46,79,105,117,129,149,171,187,202,220,235,250,265,281,301,324,344,362]
def huv(s,i,j):return (457+s*hu[i],hv[j])
def head():
    rows=[]
    # fitted cap
    for j,(rx,yf,yb,t,drop) in enumerate([(32,723,795,12,5),(70,681,835,22,12),(91,655,855,41,19),(99,641,866,70,18),(103,645,870,94,18),(104,654,871,100,20),(106,662,875,106,27)]):
        row=[]
        for i in range(15):
            a=pi*i/14
            x=rx*sin(a)
            y=(yf+yb)/2-(yb-yf)/2*cos(a)
            h=t+drop*sin(a)**2
            if j>=2 and i<=5:
                x=rx*[0,.155,.31,.465,.623,.789][i]
                y=yf+(yb-yf)*[0,.004,.018,.042,.078,.139][i]
                h=t+drop*[0,0,.02,.09,.23,.53][i]
            if j>=3 and i==6:
                x=rx*.90;y=yf+(yb-yf)*.29;h=t+drop*.9
            row.append((x,y,h))
        rows.append(row)
    # side brim turns into brass-hinged ear flaps
    rows[4][5:10]=[(83,675,105),(91,701,112),(99,731,108),(106,762,94),(101,797,112)]
    rows[5][5:10]=[(81,680,111),(94,706,118),(103,732,118),(112,762,102),(108,801,120)]
    rows[6][5:10]=[(78,689,116),(96,711,126),(107,735,126),(118,761,112),(115,805,127)]
    rows.extend([
    [(0,657,122),(14,656,120),(29,657,119),(46,661,120),(61,670,124),(77,689,130),(94,711,137),(107,734,138),(123,759,125),(124,806,139),(105,834,135),(87,855,128),(62,868,127),(32,874,126),(0,876,126)],
    [(0,652,140),(13,658,141),(30,657,141),(46,663,142),(60,675,143),(78,692,149),(93,714,154),(104,738,150),(129,756,142),(133,805,150),(116,831,149),(92,856,143),(66,873,141),(34,880,140),(0,882,140)],
    [(0,644,149),(13,650,154),(29,654,164),(46,661,159),(62,669,159),(77,684,163),(89,711,165),(105,737,161),(142,751,154),(147,797,161),(127,829,161),(95,860,156),(67,877,154),(35,885,153),(0,887,153)],
    [(0,637,171),(14,645,170),(29,649,174),(46,656,172),(64,663,174),(80,682,173),(91,712,174),(108,736,174),(152,750,170),(156,788,175),(138,826,174),(96,862,166),(67,881,166),(35,887,165),(0,888,165)],
    [(0,637,187),(14,637,184),(31,632,183),(48,636,188),(66,651,192),(84,669,180),(93,712,186),(108,737,188),(151,752,190),(151,788,196),(138,825,191),(95,858,181),(66,875,182),(35,883,180),(0,885,181)],
    [(0,625,198),(14,620,194),(34,614,196),(54,619,204),(75,633,206),(95,651,186),(96,711,200),(110,739,201),(133,758,205),(135,792,205),(117,828,194),(91,854,184),(65,871,186),(33,878,185),(0,880,186)],
    [(0,628,210),(17,630,207),(35,625,210),(55,626,217),(76,642,220),(94,661,203),(102,704,212),(107,740,212),(109,762,203),(104,793,196),(100,827,183),(91,855,190),(66,876,192),(36,885,191),(0,885,191)],
    [(0,626,219),(17,631,216),(36,641,218),(57,646,226),(78,659,225),(94,678,219),(106,706,219),(110,740,219),(104,769,211),(101,800,207),(108,834,196),(96,865,206),(70,884,206),(38,893,205),(0,895,205)],
    [(0,614,235),(19,616,232),(40,625,230),(62,633,234),(81,649,235),(101,673,230),(115,703,227),(114,741,226),(111,767,219),(109,800,219),(109,837,211),(96,866,220),(72,887,218),(40,897,218),(0,901,216)],
    [(0,587,261),(22,589,256),(47,602,252),(65,619,249),(88,636,250),(103,663,244),(118,696,239),(115,739,232),(112,770,227),(112,804,225),(108,838,220),(91,863,227),(71,878,230),(36,887,226),(0,889,225)],
    [(0,573,284),(22,577,281),(43,587,276),(67,605,268),(86,625,264),(101,651,262),(113,685,254),(111,730,245),(108,768,236),(104,803,231),(100,833,229),(85,855,234),(65,869,235),(35,877,232),(0,878,230)],
    [(0,579,304),(18,583,301),(39,592,293),(60,606,284),(77,626,277),(92,650,274),(102,688,264),(102,724,254),(97,763,245),(95,800,239),(93,831,235),(78,851,241),(60,861,242),(32,866,240),(0,868,240)],
    [(0,598,323),(15,599,313),(35,603,302),(56,618,293),(72,636,284),(83,657,280),(95,688,272),(96,720,261),(91,760,255),(90,799,249),(85,827,245),(72,845,249),(55,855,249),(30,859,248),(0,861,247)]])
    for j in range(8,14):
        base=j-8
        rows[j][6]=(85+base*2,706,[153,164,175,186,199,211][base])
        rows[j][7]=(105,735,[147,160,173,186,199,216][base])
        rows[j][8]=(120,761,[153,165,176,187,199,212][base])
        if j in range(9,13):
            p=rows[j][9]
            rows[j][9]=(p[0],p[1]-17,p[2])
    edge=[(6,8),(7,8),(8,8)]+[(8,i) for i in range(9,14)]+[(7,13),(6,13)]+[(6,i) for i in range(12,8,-1)]
    for k,(i,j) in enumerate(edge):
        a=(k-1)*pi/7
        rows[j][i]=(99+12*sin(a),737+31*sin(a),182-33*cos(a))
    for j in range(15,20):
        for i in range(6):
            x,y,t=rows[j][i]
            rows[j][i]=(x,y+[7,11,16,14,6][j-15]*(1-i/6),t-(j-15)*max(0,1.6-i))
    assert len(rows)==len(hv)
    R=[]
    for j,row in enumerate(rows):
        a=ramp(j,14,21)
        if j==0:
            row=[(32*sin(pi*k/10),759-36*cos(pi*k/10),12+4*sin(pi*k/10)**2) for k in range(11)]
        R.append(shared(row,lambda s,i,p:add(s*p[0],p[1],p[2],{'head':1-.53*a,'neck':.53*a})))
    top=add(0,759,10,{'head':1})
    for s in [1,-1]:
        topuv=[(159.5+s*21*sin(i*pi/10),486-24*cos(i*pi/10)) for i in range(11)]
        for i in range(10):face('crown',[top,R[0][s][i],R[0][s][i+1]],[(159.5,486),topuv[i],topuv[i+1]])
        join('head',R[0][s],R[1][s],strip(457,457+s*451,hv[0],10),[huv(s,i,1) for i in range(15)])
        for j in range(2,len(R)):
            join('head',R[j-1][s],R[j][s],[huv(s,i,j-1) for i in range(15)],[huv(s,i,j) for i in range(15)],lambda i,k:(9<j<=12 and i<2) or (8<j<=13 and i in (6,7)))
        ear(s,R)
    nose(R)
    return R[-1]

def nose(R):
    path=[(i,9) for i in range(-2,3)]+[(2,10),(2,11)]+[(i,12) for i in range(2,-3,-1)]+[(-2,11),(-2,10)]
    root=[R[j][1 if i>=0 else -1][abs(i)] for i,j in path]
    def luv(x,z):return (457+1.35*x,211+.995*(z-171))
    rings=[root];uvs=[[huv(1 if i>=0 else -1,abs(i),j) for i,j in path]]
    for rx,rt,yp in [(24,20,636),(19.5,16,621)]:
        a=np.arange(len(path))*pi/7-2*pi/7
        pts=[(rx*sin(u),171-rt*cos(u)) for u in a]
        rings.append([add(x,yp+.15*abs(x),t,{'head':1}) for x,t in pts])
        uvs.append([luv(x,t) for x,t in pts])
    ang=np.arange(10)*pi/5-2*pi/7
    pts=[(10.5*sin(u),171-9.8*cos(u)) for u in ang]
    rings.append([add(x,612.8+.07*abs(x),t,{'head':1}) for x,t in pts])
    uvs.append([luv(x,t) for x,t in pts])
    rings.append([add(0,609.7,171,{'head':1})]);uvs.append([luv(0,171)])
    radial('head',rings,uvs)

def ear(s,R):
    path=[(6,8),(7,8),(8,8)]+[(8,i) for i in range(9,14)]+[(7,13),(6,13)]+[(6,i) for i in range(12,8,-1)]
    # set back the root behind the tragus, just ahead of the flap
    root=[R[j][s][i] for i,j in path]
    rings=[root];uvs=[];c='ear'+str(s)
    A=np.arange(len(root))*2*pi/len(root)-pi/7
    for idx,(radius,yoff) in enumerate([(46,None),(36,12),(27,21),(20,17)]):
        uvs.append([(970+radius*sin(a),(54 if s>0 else 158)-radius*cos(a)) for a in A])
        if idx:
            r=radius/36
            rings.append([add(s*(104+15*sin(a)*r+.80*yoff),733+19*sin(a)*r-.66*yoff,182-24*r*cos(a),{'head':1}) for a in A])
    rings.append([add(s*112,727,182,{'head':1})])
    uvs.append([(970,54 if s>0 else 158)])
    radial(c,rings,uvs)

# Fur ruff, shallow cape seam, belt and the flared skirt.
# width, front and back stations, drop at chest, side, back
coatrows=[
(113,600,877,333,266,254),
(131,591,893,342,263,257),
(144,593,902,351,269,265),
(151,602,905,357,286,277),
(141,616,894,364,308,298),
(143,611,890,376,329,324),
(141,591,892,404,376,378),
(131,576,889,437,428,431),
(143,561,880,465,464,460),
(136,570,872,492,491,488),
(142,565,877,498,496,492),
(143,560,879,529,529,527),
(140,567,873,536,536,535),
(154,566,897,598,596,600),
(175,559,913,696,679,688),
(186,551,925,711,692,699),
(188,554,925,730,717,721),
(178,568,914,745,735,738)]
cv=np.array([392,401,412,427,444,462,495,530,556,577,584,614,620,678,746,759,780,794])
def trunkweight(t):
    if t<344:return mixw({'chest':1},{'neck':.70,'head':.30},ramp(t,356,207))
    if t<551:return mixw({'chest':1},{'spine':1},ramp(t,417,559))
    return mixw({'spine':1},{'hips':1},ramp(t,551,630))
def trunk(r):
    C=[]
    def shaper(j,s,i):
        rx,yf,yb,tf,tm,tb=coatrows[j]
        a=i*pi/10;co=cos(a);si=sin(a)
        q=.84 if j>=12 else .93
        x=rx*si**q
        y=(yf+yb)/2-(yb-yf)/2*np.sign(co)*abs(co)**q
        t=tm+(tf-tm)*max(0,co)**(2 if j<5 else 1)+(tb-tm)*max(0,-co)
        if j<=4 and i<4:t-=[0,6,4,2][i]
        if i==4 and j<5:y-=6
        if i==4 and 4<=j<=7:y-=9
        if i==6 and 4<=j<=7:y+=14
        if i==5 and j==4:t-=12
        if i==5 and j==7:t-=7
        if j==7 and i in [4,6]:x+=8
        if j>=13:
            if i==1 and s<0:t-=6
            x+=2*sin(i*3.23+s)
            if i==0:x=0
            if i==10:x=0
        w=trunkweight(t)
        if j<5:w=mixw(w,{'head':.38,'neck':.62},.62*ramp(j,4,0))
        if 4<=j<=7 and i in (4,5,6):
            w=mixw(w,{'arm'+('R' if s>0 else 'L'):1},(.115,.265,.29,.15)[j-4]+.025*(i==5))
        if j>=13 and i not in (0,10):
            sd='R' if s>0 else 'L'
            w=mixw(w,{'leg'+sd:1},ramp(t,588,748)*min(.72,abs(x)/145))
        return add(s*x,y,t,w)
    for j in range(len(cv)):C.append(shared(range(11),lambda s,i,_:shaper(j,s,i)))
    for s in [1,-1]:
        for j,row in enumerate(C):
            prev=C[j-1][s] if j else r[s]
            join('coat',prev,row[s],strip(313,313+s*307,cv[j-1] if j else 371,len(prev)-1),strip(313,313+s*307,cv[j],10),lambda i,k:5<=j<=7 and i in (4,5))
        arm(C,s)
    cross=add(0,744,711,{'hips':.74,'legL':.13,'legR':.13})
    for s in [1,-1]:leg(s,C[-1][s]+[cross])

av=[404,430,454,482,502,522,535,553,582,598,615,646,665,703,738,772,795]
# centre x,t, lateral and fore/aft radii, profile offset
armrows=[(167,368,57,67,0),(190,397,52,61,-1),(208,431,47,53,0),(222,467,43,52,0),
         (237,480,47,55,-3),(247,499,44,51,-5),
         (253,508,54,61,-5),(263,516,57,64,-7),(281,541,56,61,-9),
         (284,555,45,50,-10),(289,564,40,45,-10),(300,579,43,49,-13),
         (306,589,37,45,-16),(323,612,40,49,-22),(331,643,38,42,-27),
         (330,668,28,33,-27),(324,683,15,17,-24)]
def arm(C,s):
    sd='R' if s>0 else 'L'
    path=[(4,4),(5,4),(6,4),(6,5),(6,6),(6,7),(5,7),(4,7),(4,6),(4,5)]
    base=[C[j][s][i] for i,j in path]
    rings=[base]
    # k=1 is the outer seam, k=6 the underarm
    for j,(xc,t,rx,ry,dy) in enumerate(armrows):
        if j==4:continue
        xc+=[13,21,26,31,32,33,36,37,36,35,34,33,32,32,32,32,32][j]
        rx+=[12,15,14,14,12,9,5,4,4,3,4,4,4,4,4,4,2][j]
        ry+=[0,3,7,6,6,6,3,2,2,2,3,3,4,5,5,5,2][j]
        t-=[13,5,3,0,0,1,2,2,1,1,1,1,0,0,0,0,0][j]
        new=[]
        for k in range(10):
            a=(k-1)*pi/5;ca=cos(a);sa=sin(a)
            beta=.6 if j<12 else [.56,.42,.14,-.11,-.26][j-12]
            x=xc+ca*rx*cos(beta);z=t-ca*rx*sin(beta)
            y=760+dy+sa*ry
            if j<3:
                z-=ramp(j,3,0)*11*ca
                if k in (5,6,7):
                    x-=max(0,2-j)*4
                    z-=max(0,2-j)*6
            if k in (5,6,7):x+=max(0,18-j*1.8)*(-ca)
            if j<3:
                pull=max(0,ca)**1.25
                z+=pull*[17,8,1][j]
                x-=pull*[29,12,3][j]
                y+=sa*[6,3,0][j]
            if j in (3,4):z+=4*sin(a+.4)*(-1 if j==3 else 1)
            if j>=6 and j<=9:z+=3*cos(a*2.1+.1*j)
            elbow=[0,.028,.158,.387,.54,.738,.866,.948,1][min(8,j)]
            w=weight(['arm'+sd,'fore'+sd],[1-elbow,elbow])
            w=mixw(w,{'hand'+sd:1},ramp(j,8,13))
            if j<3:w=mixw(w,{'chest':1},[.44,.19,.04][j]+max(0,-ca)*[.18,.08,.02][j]+max(0,ca)*[.24,.14,.035][j])
            new.append(add(x*s,y,z,w))
        rings.append(new)
    c='arm'+sd
    va=av[:4]+av[5:]
    for j in range(1,len(rings)):
        # cut at the underside. Includes a window for a grown thumb.
        def roll(r):return close(r[6:]+r[:6])
        x0=632 if s<0 else 830
        join(c,roll(rings[j-1]),roll(rings[j]),strip(x0,x0+187,va[j-2] if j>1 else 371,10),strip(x0,x0+187,va[j-1],10),lambda i,k:13<=j<=14 and 1<=i<=2)
    e=add(s*349,738,689,{'hand'+sd:1})
    last=roll(rings[-1])
    cy=466 if s<0 else 508
    tipuv=[(466.5+13*sin(i*pi/5),cy-13*cos(i*pi/5)) for i in range(11)]
    for i in range(10):face('tip'+sd,[e,last[i],last[i+1]],[(466.5,cy),tipuv[i],tipuv[i+1]])
    path=[(13,7),(13,8),(13,9),(14,9),(15,9),(15,8),(15,7),(14,7)]
    root=[rings[j-1][k] for j,k in path]
    c='thumb'+sd
    rs=[root];us=[]
    A=np.arange(8)*pi/4-pi/4
    for j,(r,x,y,t,rad) in enumerate([(36,0,0,0,0),(26,307,680,611,21),(17,297,666,630,18),(9,293,666,641,11)]):
        us.append([(970+r*1.22*sin(a),(252 if s>0 else 330)-r*.85*cos(a)) for a in A])
        if j:rs.append([add(s*(x+32+rad*(.94*sin(a)-.18*cos(a))),y+rad*(-.34*sin(a)-[0,.41,.75,.92][j]*cos(a)),t-rad*[0,.88,.57,.18][j]*cos(a),{'hand'+sd:1}) for a in A])
    radial(c,rs,us)

lv=np.array([816,821,837,850,858,866,885,892,901,914,922,936,950,965,982,989,1015])
legrows=[(720,66,60,669,835),(746,66,60,678,827),(776,68,55,685,819),
(790,69,58,690,817),(799,70,52,696,813),(803,72,66,680,830),
(828,72,70,674,837),(849,72,67,679,835),(855,72,55,691,822),
(880,74,54,680,824),(904,76,60,651,830),(912,78,62,611,832),
(932,79,68,596,833),(956,80,71,589,835),(971,80,72,590,835),
(978,80,76,586,840),(1004,80,76,586,840)]
def leg(s,base):
    sd='R' if s>0 else 'L'
    c='leg'+sd
    prev=base
    x0=6 if s<0 else 402
    for j,(t,xc,rx,yf,yb) in enumerate(legrows):
        if j in (3,10):continue
        ring=[]
        for i in range(12):
            a=(i-2)*pi/6;co=cos(a);si=sin(a)
            q=.69 if j>=12 else .93
            y=(yb+yf)/2-(yb-yf)/2*np.sign(co)*abs(co)**q
            x=xc+rx*np.sign(si)*abs(si)**q
            z=t
            if j==0:z-=12*max(0,-si)
            if j>=8:
                x+=(758-y)*.106*ramp(j,8,13)
                if j==10:z-=10*co
                if j in (11,12):z-=7*max(co,0)
            if j in [5,6,7,8]:z+=3*cos(a*3-.3)
            w=mixw({'leg'+sd:1},{'shin'+sd:1},ramp(t,728,824))
            if j==0:w=mixw(w,{'hips':1},.2)
            w=mixw(w,{'foot'+sd:1},ramp(z,856,958))
            ring.append(add(x*s,y,z,w))
        join(c,close(prev),close(ring),strip(x0,x0+384,lv[j-(2 if j in (4,11) else 1)] if j else 810,12),strip(x0,x0+384,lv[j],12))
        prev=ring
    patch('sole'+sd,ring,[((850 if s<0 else 965)+50*sin((i-2)*pi/6),914-99*cos((i-2)*pi/6)) for i in range(12)])

def build():
    trunk(head())
    active=sorted(set(sum(F,[])));ids={v:j for j,v in enumerate(active)}
    xyz=np.array(V)[active]
    print('control verts',len(active),'triangles',len(F),Counter(T))
    mesh=bpy.data.meshes.new('body')
    mesh.from_pydata(((xyz-[0,760,1004])*[1,1,-1]*1.81/994).tolist(),[],[[ids[k] for k in f] for f in F])
    mesh.update()
    uvs=mesh.uv_layers.new(name='UVMap')
    uvs.data.foreach_set('uv',np.ascontiguousarray((np.array(U)-[0,1024])/[1024,-1024],dtype='f').ravel())
    mesh.attributes.new('cloth','INT','FACE').data.foreach_set('value',np.array([charts[c] for c in T],'i'))
    bm=bmesh.new();bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
    print('volume',bm.calc_volume(),'nonmanifold',sum(not e.is_manifold for e in bm.edges),'min edge',min(e.calc_length() for e in bm.edges))
    assert bm.calc_volume(signed=True)>0 and all(e.is_manifold for e in bm.edges)
    assert min(e.calc_length() for e in bm.edges)>.010
    bm.to_mesh(mesh);bm.free()
    ob=bpy.data.objects.new('body',mesh)
    bpy.context.scene.collection.objects.link(ob)
    for j,v in enumerate(active):
        for g,w in W[v].items():
            if w>.0001:(ob.vertex_groups.get(g) or ob.vertex_groups.new(name=g)).add([j],w,'REPLACE')
    for f in mesh.polygons:f.use_smooth=True
    return ob
