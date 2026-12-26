"""Sculpt the deposited lead into the original rings. Coordinates in mm here.
All pre-existing vertices keep their skin weights, including the shoulder opening.
"""
from controls import *
def interp(m,ia,ib,f,p):
    w=mix(m.ws[ia],m.ws[ib],f)
    return m.add(p,dict(zip(names,w)))
def shoulders(m,T):
    # The highest point is just inboard of the path of the hammer. The collar
    # crosses the neck on the bias and the other shoulder falls away.
    def at(i,j,xyz):m.ps[T[i][j]]=v(*xyz)*.001
    for i,row in enumerate([
        [(-180,-127,1290),(-175,-136,1294),(-103,-169,1290),(-8,-185,1300),(98,-177,1308),(175,-148,1314),(191,-134,1307)],
        [(-190,-112,1378),(-168,-125,1382),(-103,-160,1390),(-6,-176,1400),(98,-175,1418),(181,-158,1424),(210,-131,1415)],
        [(-182,-86,1447),(-157,-107,1459),(-92,-147,1487),(-8,-149,1517),(97,-189,1560),(158,-202,1584),(219,-135,1515)],
        [(-145,-58,1496),(-123,-76,1514),(-78,-93,1555),(0,-144,1650),(92,-161,1735),(171,-166,1724),(187,-126,1576)],
        [(-106,-4,1542),(-95,-44,1578),(-63,-74,1617),(8,-98,1711),(71,-84,1787),(138,-104,1800),(182,-62,1762)]
    ],7):
        for j,xyz in enumerate(row,-3):at(i,j,xyz)
    for i,row in [(8,[(197,117,1399)]),(9,[(204,109,1471)]),
                  (10,[(178,11,1521),(149,85,1508),(133,90,1516)]),
                  (11,[(131,20,1573),(108,55,1544),(86,90,1536),(52,116,1530),(0,127,1527)])]:
        for j,xyz in enumerate(row,5 if i<10 else 4):at(i,j,xyz)
    for j,p in enumerate([(-120,30,1545),(-112,71,1546),(-90,101,1544),(-54,119,1533)],4):
        at(11,-j,p)
    # Four streams. Recurve the valleys across the spine. Profile sections at
    # the lower end of each stream roll tightly back into the original shirt.
    widths=[[-176,-111,-34,82,174],[-177,-126,-58,53,156],
            [-171,-127,-52,62,153],[-168,-117,-39,77,154],[-171,-101,-20,85,164],
            [-176,-96,-8,99,172],[-181,-99,-13,91,176],
            [-175,-103,-8,98,175],[-168,-103,-6,98,181],[-157,-92,-8,107,182],[-123,-78,0,89,177]]
    # Sheet under the runs, continuous at the turn onto the flanks.
    for r in range(7):
        for j,x in enumerate(widths[r],-2):
            p=m.ps[T[r][j]]
            depth=[163,177,156,154,160,167,181][r]
            p[:2]=[x*.001,-depth*.001*(1-.0000072*x*x)]
            if r==5:p[2]+=.034
            if r==6:p[2]+=.024
    return T

# Height of the thickest part of each wave, and rounded lower ends.
tips=[6,3,1,5]
relief=[.051,.070,.088,.072]
knots=[0,.10,.21,.28,.34,.39,.54,.63,.75,.855,.927,1]
def channels(m,T):
    rows=[]
    for i in range(12):
        row=[]
        for j in range(-2,2):
            a,b=T[i][j],T[i][j+1]
            row.append(a)
            if i==0 or i==11:continue
            for f in [.20,.50,.80]:
                p=mix(m.ps[a],m.ps[b],f)
                run=j+2; above=i-tips[run]
                if above>=0:
                    u=f-.5
                    peak=1-3.8*u*u
                    h=relief[run]*peak
                    dy=h*[.52,1,.93,.83,.94,.68,.8,.77,.71,.52][min(9,above)]
                    if i>=8:dy*=mix(1,.37,smooth((i-8)/2))
                    if not above:p[2]-=.032*peak+.006*sin(8*f+run)
                    if above==1:p[2]-=(.018 if run==1 else .041)*peak
                    if above>1:p[2]+=.006*sin(f*3+i+run)
                    p[0]+=.007*sin(i*1.7+run)*peak
                    p[1]-=dy
                row.append(interp(m,a,b,f,p))
        rows.append(row+[T[i][2]])
    # Chart is continuous across both flanks. Top and bottom fan into existing loops.
    us=np.r_[np.array([0,.20,.50,.80])[None,:]+np.arange(4)[:,None]].ravel()
    us=np.r_[us,4]
    for i in range(11):
        a,b=rows[i:i+2]
        def pos(r,j):return ((10+(us[j] if len(rows[r])>5 else j))/16,knots[r])
        for n in range(4):
            if i in (0,10):
                l,h=(i,i+1) if i==0 else (i+1,i)
                for j in range(4):
                    t=n*4+j
                    m.poly([rows[l][n+int(j>=2)],rows[h][t],rows[h][t+1]],[pos(l,n+int(j>=2)),pos(h,t),pos(h,t+1)])
                m.poly([rows[l][n],rows[l][n+1],rows[h][4*n+2]],[pos(l,n),pos(l,n+1),pos(h,4*n+2)])
            else:
                for j in range(4*n,4*n+4):
                    m.poly([a[j],a[j+1],b[j+1],b[j]],[pos(i,j),pos(i,j+1),pos(i+1,j+1),pos(i+1,j)])
def collar(m,a):
    m.collar=a
    for j,p in enumerate([(3,-29,1667),(49,-20,1680),(95,-4,1662),(103,26,1628),(83,60,1577),(79,92,1561),(61,119,1550),(33,138,1539),(0,144,1536),(-33,138,1539),(-61,119,1550),(-79,92,1562),(-86,60,1567),(-79,28,1571),(-69,-5,1587),(-52,-19,1641)]):
        m.ps[a[j]]=v(*p)*.001
def crown(p,h,s,i):
    x,y,z=p
    # Preserve the planes between the mouth and mask. Slip the temples and
    # nape backwards into the long slope over the shoulder blade.
    p=v(x*.91-.007,(y-.111)*.925+.143,1.774-(1.8-z)*.859)
    if i==12:return p+v(0,.012,0)
    turn=smooth((h-3.5)/5)
    r=smooth(i/11)
    p[0]+=(.015 if s==1 else -.002)*turn*(1-r)
    p[1]+=(.004-.018*turn)*(1-r)
    crest=1.684+.009*sin((h-4)*pi/6)*s
    z0=mix(1.585 if s<0 else 1.599,crest,turn)
    z1=1.768-.004*turn
    p[2]=mix(p[2],mix(z0,z1,i/11),smooth((h-3)/4))
    if h>5:
        p[1]=mix(p[1],-.006+.01164*i,smooth((h-5)/3))
        p[0]+=min(1,(h-5)*.5)*s*(1-r)*.012
        p[1]-=.021*smooth((i-6)/5)*smooth((h-6)/3)
    return p
def foot(m,prev,ring,s,v0,v1):
    # Overhanging lip of the puddle, tapering back onto the old wooden sole.
    scale=1.13 if s>0 else .59
    base=v(.182*s,.047,0)
    rings=[prev]
    for j,h in enumerate([.053,.016]):
        row=[]
        for n,(a,b) in enumerate(zip(prev,ring)):
            r=m.ps[b]-base;r[2]=0
            d=[.062,.033,.068,.039,.081,.06,.032,.038,.039,.055][n] if s>0 else [.043,.029,.063,.068,.028,.073,.045,.055,.067,.036][n]
            offset=unit(r)*d*scale
            offset[0]*=1.16;offset[1]*=.60
            p=base+r+offset*(1 if j else .87)
            p[2]=h+.012*max(0,unit(r)[1])+(.011 if not j else .007)*cos(4.2*n+3*s)
            if not j:p[1]=min(.223,p[1])
            if j:p[1]=min(.231,p[1])
            row.append(interp(m,a,b,.52 if not j else .94,p))
        rings.append(row)
    rings.append(ring)
    lines=[v0,.946,.964,v1]
    for a,b,l,h in zip(rings,rings[1:],lines,lines[1:]):
        m.band(a,b,l,h,seam=9)
def new_arm(m,A,D,B,R,opening,heights):
    # A few extra biased cross sections describe the thick rolled-back rims.
    # Form shoulder and elbow from the old joint loops before adding in-betweens.
    p0=[(220,-2,1307),(237,78,1315),(257,127,1361),(287,133,1436),(311,77,1452),
        (342,7,1482),(341,-105,1516),(293,-173,1471),(242,-149,1384),(224,-85,1324)]
    for j,p in enumerate(p0):m.ps[R[0][j]]=v(*p)*.001
    # distance down the arm, inner, outer, sagittal, crest sway in mm
    sections=[
        (1,128,102,146,135,1),
        (1.5,157,107,138,135,1),
        (3,185,103,120,112,1),
        (4,227,109,133,120,2),
        (5,259,106,127,120,2),
        (6,281,97,108,100,2),
        (6.5,301,94,105,96,2),
        (7,323,90,106,91,0),
        (8,366,93,118,103,3),
        (9,403,99,117,102,3),
        (9.5,424,91,101,89,3),
        (10,470,81,100,90,4),
        (10.5,508,80,103,91,4),
        (11,536,67,77,70,4),
        (11.5,564,65,75,69,0),
        (12,603,59,62,62,0)]
    prev=R[0];hv=heights[1]
    for i,d,a,b,c,t in sections:
        ring=[]
        # Balance the projected area of each section against its counterpart.
        # The root of each pour is slightly thinner than its rounded lip.
        radial={1:.865,1.5:.92,3:.98,4:.962,5:.951,6:.838,6.5:.87,
                7:.886,8:.93,9:1.,9.5:1.01,10:1.034,10.5:.995,11:.97,11.5:1.,12:1.085}[i]
        for j in range(10):
            th=pi*j/5;u=-cos(th);l=sin(th)
            vol=1+.047*cos(3*th+1.4*t)+.028*sin(5*th+t)
            skew=[0,-23*cos(th-1)-13*sin(2*th-1.8),15*sin(th+.2)-15*cos(3*th),20*cos(th-1)+9*sin(2*th+.8),-21*cos(th-.4)-13*cos(2*th)][t]
            dc=d+skew*(.53 if i in (1,1.5,3,4,5,6,9,9.5,10,10.5,11) else .66)
            w=u*(a if u<0 else b)
            y=c*l*(1-max(0,l)**2*.24*smooth((d-153)/130)*smooth((492-d)/128))
            p=A+.001*(dc*D+radial*vol*(w*B+y*Y))
            p-=Y*(.041+.008*sin(3*th+2*t))*smooth((411-d)/180)*smooth((.36-l)/.91)
            p-=Y*.012*smooth((410-d)/143)*smooth((d-58)/65)
            p+=.009*B*max(u,0)*smooth((323-d)/120)
            if i<=4:p+=v(.026,0,.008)*max(-u,0)**1.5
            if int(i)==i:
                ix=R[int(i)][j];m.ps[ix]=p
            elif i==1.5:ix=interp(m,R[1][j],R[3][j],.51,p)
            else:ix=interp(m,R[int(i)][j],R[int(i)+1][j],.5,p)
            ring.append(ix)
        hi=np.interp(i,[0,1,3,4,5,6,7,8,9,10,11,12],[.088,.158,.235,.284,.34,.385,.456,.51,.58,.66,.738,.811])
        m.band(prev,ring,hv,hi)
        prev=ring;hv=hi
    m.band(opening,R[0],0,heights[1])
    m.shoulderPatch=(opening,R[0])
def sculpt_edges(m,T):
    # Insert control points into the contour, continuing the UV and weight
    # fields of the two incident faces. Original joint loops are untouched.
    def put(a,b,delta,f=.5):
        vnew=interp(m,a,b,f,mix(m.ps[a],m.ps[b],f)+.001*v(*delta))
        count=0
        for i in range(len(m.faces)):
            ids=m.faces[i]
            if a not in ids or b not in ids:continue
            count+=1
            j=ids.index(a);l=ids.index(b);c=3-j-l
            key,uv=m.charts[i]
            x=tuple(mix(np.array(uv[j]),np.array(uv[l]),f))
            m.faces[i]=[a,vnew,ids[c]]
            m.charts[i]=(key,[uv[j],x,uv[c]])
            m.faces.append([vnew,b,ids[c]])
            m.charts.append((key,[x,uv[l],uv[c]]))
        assert count==2
        return vnew
    a,b=m.shoulderPatch
    put(T[11][3],T[10][3],(14,-10,15))
    put(T[11][2],T[10][2],(14,-11,14))
    put(T[11][2],T[11][3],(6,7,12))
    put(T[11][3],T[11][4],(15,9,0))
    put(a[7],b[7],(15,-17,18))
    put(a[8],b[8],(7,-20,0))
    put(a[5],b[5],(-1,7,9))
    put(T[11][0],T[11][1],(0,0,12))
    put(T[10][0],T[11][0],(0,-8,5))
    put(T[11][-1],T[11][0],(-4,0,14))

    bridge=put(T[11][1],m.collar[1],(6,11,27),.41)
    put(T[11][2],m.collar[2],(6,18,23),.38)
    put(T[11][3],m.collar[3],(15,23,30))
    put(T[9][1],T[10][1],(0,-20,16))
    put(T[11][1],T[11][2],(0,1,6))
    put(bridge,m.collar[1],(5,8,8),.48)
