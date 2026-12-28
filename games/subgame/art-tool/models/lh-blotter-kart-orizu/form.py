"""Orizu. Dimensions here are in mm. One index per control point,
with split normals and parametric coordinates per loop."""
import numpy as np, math
from math import pi,sin,cos,sqrt,atan2
P=[]; W=[]; faces=[]; charts={}; tags={}
def v(p,w=0):
    P.append(np.array(p,float))
    W.append({w:1} if type(w)==int else w)
    return len(P)-1
def chart(name,dims,tag=None):
    charts[name]=dims;tags[name]=tag or name
    return name
def face(ix,name,uv,grp=None):
    faces.append((list(ix),name,list(uv),grp or name))
def patch(rows,name,vs=None,us=None,skip=lambda i,j:False,closed=True,grp=None):
    n=len(rows[0]); m=n if closed else n-1
    vs=vs if vs!=None else np.linspace(0,1,len(rows))
    us=us if us!=None else np.linspace(0,1,m+1)
    for j,(a,b) in enumerate(zip(rows,rows[1:])):
        for i in range(m):
            if skip(i,j):continue
            k=(i+1)%n
            uv=[(us[i],vs[j]),(us[i+1],vs[j]),(us[i+1],vs[j+1]),(us[i],vs[j+1])]
            ids=[a[i],a[k],b[k],b[i]]
            if ids[2]==ids[3]:
                tip=(us[i]+us[i+1])/2
                if name=='head' and i in (0,1):tip=us[1]
                if name=='head' and i in (22,23):tip=us[23]
                ids.pop();uv[2]=(tip,vs[j+1]);uv.pop()
            if ids[0]==ids[1]:
                ids.pop(0);uv[1]=((us[i]+us[i+1])/2,vs[j]);uv.pop(0)
            face(ids,name,uv,grp)
def cap(row,pt,w=0):
    return [v(pt,w)]*len(row)
def hole(rr,i,j,width,height):
    return ([rr[j][(i+k)%len(rr[j])] for k in range(width)] +
            [rr[j+k][(i+width)%len(rr[j])] for k in range(height)] +
            [rr[j+height][(i+width-k)%len(rr[j])] for k in range(width)] +
            [rr[j+height-k][i%len(rr[j])] for k in range(height)])
def sp(x,e):
    return math.copysign(abs(x)**e,x)
def unit(a):
    return np.array(a)/np.linalg.norm(a)
def oval(n,z,y,rx,ry,w,e=1):
    return [v((rx*sp(sin(t),e),y-ry*sp(cos(t),e),z),w) for t in np.arange(n)*2*pi/n-pi]
def torso():
    rows=[]
    # body, raised hem, sash, chest, collar and bent neck
    for j,(z,y,xr,yr,h) in enumerate([
            (562,255,130,116,0),(588,256,168,153,0),(638,251,180,177,0),
            (650,251,184,178,0),(720,250,188,182,0),(763,243,196,190,0),
            (824,236,202,193,0),(894,231,193,177,0),(935,226,161,157,0),
            (962,226,112,126,.12),(976,223,112,117,.21),(1013,218,99,103,.45),
            (1021,217,73,79,.55),(1065,204,70,71,.8),(1102,193,80,77,.98)]):
        row=oval(16,z,y,xr,yr,{1:1-h,2:h},.9 if j<9 else 1)
        for i,k in enumerate(row):
            if j in (9,10,11,12):
                P[k][2]+= (P[k][1]-220)*.11
            if j in (5,6,7,8):
                # offset seam toward front of shoulder
                if i in (3,4,5,11,12,13):P[k][1]-=22
                if i in (3,4,5,11,12,13):
                    w=.12 if i in (4,12) else .043
                    W[k]={1:1-w,3 if i<=5 else 4:w}
        if j<3:
            for k in row:W[k]={1:.27+j*.345,0:.73-j*.345}
        rows.append(row)
    patch([cap(rows[0],(0,255,547),{1:.09,0:.91})]+rows[:10],chart('robe',(240,122)),
           skip=lambda i,j:i in [3,4,11,12,15,0] and 6<=j<9)
    patch(rows[9:],chart('neck',(161,61)),[0,.13,.40,.52,.78,1],skip=lambda i,j:i in (0,1) and j==1)
    tail(hole(rows,15,5,2,3))
    scarf(hole(rows,0,10,2,1))
    for sign in [-1,1]:
        base=hole(rows,11 if sign==1 else 3,5,2,3)
        # loop 10, start at low back corner, head toward the front
        base=base[2:]+base[:2] if sign==1 else list(reversed(base[1:]+base[:1]))
        # reorder using cyclic samples around the socket
        base=sorted(base,key=lambda k:atan2(-(P[k][1]-215),-(P[k][2]-856))%(2*pi))
        base=base[-1:]+base[:-1] if P[base[0]][1]<180 else base
        print('shoulder',sign,[P[k][1:].round(0).tolist() for k in base])
        arm(sign,base)
    head(rows[-1])
def arm(s,base):
    b=4 if s==1 else 3
    rings=[base]
    # sweep around the elbow in plan, open out into a wide hanging cuff
    for j,(x,y,z,angle,rad,high,low,w) in enumerate([
            (230,201,868,25,69,78,79,.43),(273,169,849,43,73,74,80,.77),
            (302,114,820,62,76,78,83,.97),(317,56,796,84,86,83,96,1),
            (312,8,796,107,86,83,99,1),(296,-34,800,122,88,85,106,1),
            (271,-68,804,133,91,81,121,1),(255,-87,808,137,94,81,128,1),
            (247,-96,810,137,91,77,125,1),(244,-101,812,133,73,62,74,1),
            (226,-113,822,114,41,43,44,1)]):
        a=math.radians(angle)
        row=[]
        for i in range(10):
            t=i*2*pi/10
            u=-sin(t)*rad
            zz=-cos(t)*(high if cos(t)<0 else low)
            if j>4:zz+=4*sin(t*3)
            row.append(v((s*(x+sin(a)*u),y+cos(a)*u,z+zz),{1:1-w,b:w}))
        rings.append(row)
    patch(rings,chart('sleeve'+str(s),(153,144),'sleeve'),[0,.116,.223,.37,.49,.59,.686,.783,.838,.865,.94,1])
    hand(s,rings[-1],b)
def hand(s,base,b):
    # axis bends over the wheel, thumb on the inner side
    rr=[base]
    def local(x,n,t):
        return np.array((s*x,-200+n*.8-t*.6,820+n*.6+t*.8))
    for j,(x,n,t0,ang,w,h) in enumerate([
        (219,45,-10,22,39,50),(217,29,-2,9,40,56),
        (219,9,2,3,40,63),(211,-26,4,25,36,66),
        (187,-54,6,56,31,64),(152,-62,5,78,29,62),
        (118,-55,4,105,23,49)]):
        a=math.radians(ang)
        row=[]
        for i in range(10):
            t=i*pi/5
            u=-sp(sin(t),.80)*w
            z1=-sp(cos(t),.82)*h
            row.append(v(local(x+cos(a)*u,n-sin(a)*u,t0+z1),b))
        rr.append(row)
    patch(rr+[cap(rr[-1],local(108,-46,3),b)],chart('hand'+str(s) ,(111,78),'hand'),skip=lambda i,j:i in (2,3) and j in (1,2))
    thumb=hole(rr,2,1,2,2)
    rows=[thumb]
    for x,n,t0,r in [(174,52,21,28),(158,54,21,20),(143,52,13,15)]:
        rows.append([v(local(x,n+r*cos(t),t0+r*sin(t)),b) for t in np.arange(8)*pi/4-pi/4])
    patch(rows+[cap(thumb,local(136,44,11),b)],chart('thumb'+str(s),(52,36),'thumb'))
def head(neck):
    # join sixteen neck loops to twenty-four on lower jaw
    jaw=oval(24,1114,158,128,118,2,.96)
    name=chart('chin',(140,26))
    for k in range(8):
        a,b,c=[neck[(2*k+i)%16] for i in range(3)]
        d,e,f,g=[jaw[(3*k+i)%24] for i in range(4)]
        def chinface(ids,uv):face(ids,name,[((k+u)/8,t) for u,t in uv],'head')
        chinface([a,b,e,d],[(0,0),(.5,0),(1/3,1),(0,1)])
        chinface([b,f,e],[(.5,0),(2/3,1),(1/3,1)])
        chinface([b,c,g,f],[(.5,0),(1,0),(1,1),(2/3,1)])
    rr=[jaw]
    for z,y,xr,yr,e in [
            (1146,151,193,174,.94),(1191,141,255,212,.9),(1247,138,293,237,.91),
            (1290,136,289,235,.91),(1348,136,267,218,.91),
            (1404,139,230,193,.92),(1446,145,178,151,.94),
            (1472,148,112,100,.97),(1481,149,62,59,1)]:
        row=oval(24,z,y,xr,yr,2,e)
        for i,k in enumerate(row):
            t=(i-12)*pi/12
            P[k][2]+=max(0,(1310-z)/3)*(.45-.45*cos(t))
            P[k][0]*=.898-.045*max(-cos(t),0)-.056*abs(sin(t))**4*max(0,min(1,cos(t)*6))
            P[k][1]=119+(P[k][1]-138)*(.937 if cos(t)>0 else .86)
            if z in (1247,1290):P[k][2]+=abs(sin(t))**4*7
            if 1191<=z<=1404:
                P[k][1]-=max(0,1-abs(t)/.78)*6
        rr.append(row)
    rr.append(cap(rr[-1],(0,129,1486),2))
    def skip(i,j):
        return (i in (11,12) and j in (2,3)) or (i in (23,0) and j in (5,6,7,8))
    patch(rr,chart('head',(625,238)),[0,.105,.22,.34,.423,.535,.644,.75,.848,.912,1],skip=skip)
    bill=hole(rr,11,2,2,2)
    # lower corners, chin, ridge of the beak and forehead
    # Diamond-shaped hinge and split, raised upper bill
    for k in (0,2,4,6):
        P[bill[k]][0]*=.81
        P[bill[k]][2]+=24 if k in (0,2) else -23
    rs=[bill]
    for ring in [[(46,-110,1197),(0,-109,1163),(76,-131,1258),(53,-133,1273),(0,-128,1312)],
                 [(51,-138,1195),(0,-151,1155),(77,-153,1253),(57,-154,1271),(0,-164,1307)]]:
        (x1,y1,z1),low,(x2,y2,z2),(x3,y3,z3),top=ring
        a=[(-x1,y1,z1),low,(x1,y1,z1),(x2,y2,z2),(x3,y3,z3),top,(-x3,y3,z3),(-x2,y2,z2)]
        rs.append([v(p,2) for p in a])
    patch(rs,chart('hinge',(108,35)))
    r=rs[-1]
    top=[r[3:8]]
    for y,w,h,z in [(-192,59,50,1243),(-256,33,32,1240),(-310,13,18,1238)]:
        top.append([v((x*w,y,z+t*h),2) for x,t in [(1,0),(.76,.45),(0,1),(-.76,.45),(-1,0)]])
    patch(top+[cap(top[-1],(0,-324,1245),2)],chart('bill',(96,85)))
    low=[r[:4]+[r[-1]]]
    for y,w,h,z in [(-177,49,42,1212),(-210,32,30,1197),(-235,16,18,1181)]:
        low.append([v((x*w,y,z+t*h),2) for x,t in [(-.72,-.54),(0,-1),(.72,-.54),(1,0),(-1,0)]])
    patch(low+[cap(low[-1],(0,-247,1175),2)],chart('mouth',(68,49)))
    for i in range(2):
        root=hole(rr,23,7-2*i,2,2)
        crest(root,i)
def crest(root,i):
    # start on left-looking side of rear face (+X); bottom edge across to -X.
    rows=[root]
    sections=[
        [(6,337,1481,78,31),(31,398,1500,89,38),(70,458,1523,76,31),(131,523,1544,43,16),(188,570,1547.05859375,16,13)],
        [(-13,389,1392,105,45),(-44,471,1410,110,42),(-76,535,1408,88,30),(-142,593,1396,58,22),(-154,650,1360,16,13)]][i]
    for x,y,z,w,h in sections[:3]+sections[4:]:
        rows.append([v((x+ux*w,y-uz*h*.34,z+uz*h),2) for ux,uz in
           [(.68,-.56),(0,-1),(-.68,-.56),(-1,0),(-.68,.57),(0,1),(.68,.57),(1,0)]])
    patch(rows+[cap(rows[-1],(x,y+10,z),2)],chart('crest'+str(i),(122,115),'crest'))
def tail(root):
    rows=[root]
    for y,z,width,height,w in [(483,867,74,72,.13),(568,965,70,53,.3),(653,1060,60,44,.36),(796,1190,42,38,.38),(944,1355,18,20,.38)]:
        rows.append([v((width*ux,y-uz*height*.73,z+uz*height*.69),{1:1-w,0:w}) for ux,uz in
            [(.82,-.54),(0,-1),(-.82,-.54),(-1,-.1),(-.96,.34),(-.7,.68),(0,1),(.7,.68),(.96,.34),(1,-.1)]])
    patch(rows+[cap(root,(0,958,1370),{1:.62,0:.38})],chart('tail',(160,185)),[0,.17,.33,.51,.74,.98,1])
def scarf(root):
    # Scarf cinches behind collar then forks into fluttering ribbons.
    rows=[root]
    for x,y,z,w,h in [(-80,366,1017,41,23),(-88,397,1022,54,36),(-90,425,1029,56,39)]:
        rows.append([v((x+w*u,y,z+h*r),{1:.87,2:.13}) for u,r in [(1,-.62),(0,-1),(-1,-.62),(-1,.62),(0,1),(1,.62)]])
    patch(rows,chart('knot',(70,44)))
    a,b,c,d,e,f=rows[-1]
    for j,base in enumerate([[a,b,e,f],[b,c,d,e]]):
        rr=[base]
        for x,y,z,w,h in ([
             (-66,480,1072,25,29),(-146,538,1117,47,38),(-208,595,1154,42,32),(-301,622,1188,10,8)] if j==0 else [
             (-166,467,1001,28,29),(-232,509,986,44,48),(-298,533,981,41,38),(-365,561,1009,8,8)]):
            rr.append([v((x+w*u,y+w*u*.65,z+h*r),{1:.87,2:.13}) for u,r in [(.7,-.84),(-1,-.43),(-.77,.79),(1,.48)]])
        patch(rr+[cap(base,(x-5,y+5,z+3),{1:.87,2:.13})],chart('ribbon'+str(j),(83,86),'ribbon'))
def steering():
    def wp(x,r,h,t=0):
        z=cos(t)*r
        return np.array([x+sin(t)*r,-200-.6*z+.8*h,820+.8*z+.6*h])
    # Rim with three welded spoke sockets
    n=18
    rr=[]
    for i in range(n):
        row=[]
        for j in range(6):
            phi=j*pi/3
            row.append(v(wp(0,146-23*cos(phi),24*sin(phi),2*pi*i/n)))
        rr.append(row)
    pos=[3,9,15]
    patch(rr+rr[:1],chart('rim',(56,203)),skip=lambda i,j:i in (0,5) and (j in pos or j+1 in pos))
    hubs=[]
    # rings around hub. sectors of 120 degrees
    for r,h in [(38,-24),(49,-19),(49,16),(40,26)]:
        hubs.append([v(wp(0,r,h,(i+1)*pi/6)) for i in range(12)])
    patch(hubs+[cap(hubs[-1],wp(0,0,32))],
        chart('hub',(76,42)),skip=lambda i,j:j==1 and i%4 in (0,1))
    for k,ii in enumerate(pos):
        # hub socket six vertices. rim socket eight vertices
        ix=4*k
        a=hole(hubs,ix,1,2,1)
        b=hole(rr,5,ii-1,2,2)
        t=ii*pi/9
        def at(j):return np.dot(P[j]-wp(0,0,0),[cos(t),.6*sin(t),-.8*sin(t)])
        def dep(j):return np.dot(P[j]-wp(0,0,0),[0,.8,.6])
        for row in [a,b]:
            row.sort(key=lambda j:(atan2(dep(j),at(j))+pi*.15)%(2*pi))
        # hub [++,0+, -+, --,0-,+-] vs rim [+0,++,0+,-+,-0,--,0-,+-]
        a=[a[0],a[0],a[1],a[2],a[2],a[3],a[4],a[5]]
        name=chart('post'+str(k),(44,27),'post')
        for m in range(8):
            h=(m+1)%8
            ids=[a[m],a[h],b[h],b[m]]
            uu=[0,0,.24,.395,.395,.63,.76,.88,1]
            uv=[(uu[m],0),(uu[m+1],0),((m+1)/8,1),(m/8,1)]
            if ids[0]==ids[1]:del ids[0];del uv[0]
            face(ids,name,uv)
    global shaft
    shaft=[]
    for y,z,r in [(-318,731,31),(-230,797,27)]:
        shaft.append([v((r*sin(t),y-.56*r*cos(t),z+.83*r*cos(t))) for t in np.arange(8)*pi/4])
    patch(shaft,chart('shaft',(53,39)))
    a=shaft[-1]
    b=hubs[0]
    for i in range(4):
        ai,aj,ak=[a[(2*i+k)%8] for k in range(3)]
        bi,bj,bk,bl=[b[(3*i+k-1)%12] for k in range(4)]
        for ix in [[ai,aj,bj,bi],[aj,bk,bj],[aj,ak,bl,bk]]:
            face(ix,chart('grommet',(20,20)),[(.5+P[k][0]/84,.5+(.8*(P[k][2]-820)-.6*(P[k][1]+200))/84) for k in ix])

def cart():
    # section through folded paper hull, cockpit, and up the backrest
    rr=[]
    for j,(y,x,base,lip,h) in enumerate([
        (-1018,39,407,452,458),(-870,174,391,479,525),(-706,312,375,532,606),
        (-456,389,374,608,706),(-397,398,374,637,726),(-334,392,374,630,714),
        (-188,385,374,587,605),(-74,381,374,563,543),(198,375,374,581,539),
        (456,372,374,636,547),(516,373,374,680,620),(602,381,374,774,762),
        (634,389,380,797,801),(745,397,400,814,820),(770,386,409,800,809)]):
        ww=min(343,x*.91)
        if j==1:ww=158
        if j in (12,13,14):ww=343+(j-11)*5
        d=min(16,x*.23,(lip-base)*.24)
        row=[]
        for k,(u,z) in enumerate([(x,lip-d),(x-d,lip),((.51 if j==0 else .78)*x,lip+(h-lip)*.29),((.28 if j==0 else .65)*x,h if 7<=j<=11 else lip+(h-lip)*.42),(0,h)]):
            row.append((u,z))
        full=[(-u,z) for u,z in row[:-1]]+list(reversed(row))
        # extra side edge permits a folded-in wing root
        side=[(ww+(x-ww)*.4,base+min(47,(lip-base)*.45)),(ww,base+d),(ww-d,base)]
        full+=side+[(-u,z) for u,z in reversed(side)]
        r=[v((x1,y,z)) for x1,z in full]
        rr.append(r)
    # UV bands around the hull
    for j,k,tag,dims in [(0,6,'hood',(231,211)),(6,12,'seat',(182,211)),(12,14,'deck',(209,58))]:
        patch([r[:9] for r in rr[j:k+1]],chart(tag,dims),closed=False,
              skip=lambda i,k:tag=='hood' and i in (3,4) and k in (4,5),
              us=[0,.035,.138,.206,.5,.794,.862,.965,1],
              vs=([0,.156,.38,.65,.736,.827,1] if j==0 else None))
    root=hole(rr,3,4,2,2)
    patch([root[1:]+root[:1],shaft[0]],chart('dash',(107,56)))
    for sign in [1,-1]:
        patch([[r[i%15] for i in (range(8,12) if sign==1 else range(0,-4,-1))] for r in rr],
            chart('sill'+str(sign),(262,56),'sill'),us=[0,.52,.87,1],closed=False,
            skip=lambda i,j:i==1 and 2<=j<10)
        wing(sign,rr)
    # underside fore and aft exposed returns. Centre open to the chassis.
    for ja,jb in [(0,2),(10,14)]:
        patch([[r[11],r[12]] for r in rr[ja:jb+1]],chart('bottom'+str(ja),(113,53),'bottom'),closed=False)
    # cap folded paper prow
    r=rr[0]
    cen=v((0,-1035,435))
    for i in range(len(r)):
        ix=[r[i],r[(i+1)%len(r)],cen]
        face(ix,chart('nose',(26,20)),[(.5+P[k][0]/82,(P[k][2]-402)/60) for k in ix])
    # envelope back panel. raised crown under seal
    r=rr[-1]
    cen=v((0,796,609))
    for i in range(len(r)):
        ix=[r[i],r[(i+1)%len(r)],cen]
        face(ix,chart('envelope',(280,156)),[(.5+P[k][0]/790,(P[k][2]-405)/410) for k in ix])
    chassis(rr)
def wing(s,rr):
    # quad fan from horizontal seam into raised side folds
    start=[[r[i] for i in ([10,9] if s==1 else [13,14])] for r in rr[2:11]]
    # each row = longitudinal from front to back
    rows=[[a for a,b in start[::2]]]
    outer=[]
    for t in [0,.09,.23,.90,.972,1,1.035,1.105,1.76,1.93,2]:
        row=[]
        for i,r in enumerate(start):
            if i%2: continue
            # interpolate triangular corner fold on side
            a=[0,.119,.21,.30,.435,.55,.715,.89,1][i]
            q=min(t,2-t)
            y0=-698+1295*a
            z0=384+6*a
            y1=-304+1240*a
            z1=599+258*a
            y=y0*(1-q)+y1*q
            z=z0*(1-q)+z1*q
            x0=414+44*a
            x1=501+73*a
            x=x0*(1-q)+x1*q
            if t<1:
                x+= [3,16,23,19,15][[0,.09,.23,.90,.972].index(t)]*(1-.7*a)
            elif t>1:
                x-=15+min(1,(t-1)*8)*12
                x=max(x,392+6*a+(q*.55)*60)
                if t>1.9:z+=27
                if t>=1.93:x=max(x,abs(P[r[1]][0])+12)
            else:x-=4
            row.append(v((s*x,y,z)))
        rows.append(row)
    rows.append([b for a,b in start[::2]])
    for j,k,name,dims,vs in [(0,6,'wing',(386,132),[0,.055,.14,.28,.87,.96,1]),
                   (6,12,'lining',(291,91),[0,.068,.16,.73,.85,.92,1])]:
        patch(rows[j:k+1],chart(name+str(s),dims,name),vs=vs,us=[0,.21,.435,.715,1],closed=False,
              skip=lambda i,l:name=='lining' and i==3 and l==2)
    feather=[[rows[9][3],rows[9][4],rows[8][4],rows[8][3]]]
    for x,y,z,h,l in [(434,815,742,32,154),(455,878,829,32,124),(502,975,923,26,89),(519,1077,1031-53*s,9,13)]:
        feather.append([v((s*(x+u*h),y+k*l,z-k*l*.30)) for u,k in [(-.6,-1),(-.6,.56),(.4,1),(.45,-.47)]])
    for k,(x,y,z) in zip(feather[1],[(413,529,708),(421,838,618),(473,968,744),(458,637,813)]):P[k]=np.array((x*s,y,z),float)
    patch(feather+[cap(feather[-1],(526*s,1088,1038-53*s))],chart('fan'+str(s),(132,121),'fan'))
    for i in range(4):
        for k,u in [(0,0),(-1,1)]:
            a,b=rows[k][i:i+2]
            c=start[2*i+1][abs(k)]
            name=('wing' if k==0 else 'lining')+str(s)
            for j,(ix,n,uv,g) in enumerate(faces):
                if n!=name or a not in ix or b not in ix:continue
                a,b=ix[:2] if u==0 else ix[2:]
                (ua,va),(ub,vb)=uv[:2] if u==0 else uv[2:]
                ix.insert(1+2*u,c);uv.insert(1+2*u,((ua+ub)*.5,u))
                break
    for end in [0,-1]:
        rt=[r[end] for r in rows]
        # back edge grows a second white fold
        if end==-1: second(s,rt)
        else:
            ids=[rt[i] for i in range(13)]
            name=chart('fore'+str(s),(42,110),'fore')
            for i in range(6):
                a,b,c,d=ids[i],ids[i+1],ids[11-i],ids[12-i]
                if b==c:face([a,b,d],name,[(0,i/6),(.5,1),(1,i/6)])
                else:face([a,b,c,d],name,[(0,i/6),(0,(i+1)/6),(1,(i+1)/6),(1,i/6)])
def second(s,rt):
    # endplate turns inward to light paper fold
    name=chart('return'+str(s),(49,116),'return')
    for i in range(6):
        a,b,c,d=rt[i],rt[i+1],rt[11-i],rt[12-i]
        if b==c:face([a,b,d],name,[(0,i/6),(.5,1),(1,i/6)])
        else:face([a,b,c,d],name,[(0,i/6),(0,(i+1)/6),(1,(i+1)/6),(1,i/6)])
def chassis(rr):
    # one continuous frame, rounded silver caps on the graphite skid
    root=[r[11:13] for r in rr[2:11]]
    rows=[]
    for j,(y,x,lo,hi) in enumerate([(-860,480,262,336),(-849,501,244,354),(-823,510,235,365),
                    (-765,510,235,365),(-740,479,237,363),(-708,432,229.98046875,362),
                    (517,432,229.98046875,362),(710,432,229.98046875,362),(739,480,237,363),(765,510,235,365),
                    (823,510,235,365),(850,501,244,354),(860,480,262,336)]):
        d=min(25,(hi-lo)/3)
        row=[(x-d,hi),(x,hi-d),(x,lo+d),(x-d,lo)]
        rows.append([v((a,y,z)) for a,z in row+[(-a,b) for a,b in reversed(row)]])
    # segmented side/under panel
    for s in range(2):
        patch([[r[(4*s+i)%8] for i in range(4)] for r in rows],chart('base'+str(s),(100,270),'base'),
              vs=[0,.024,.06,.108,.144,.18,.71,.82,.856,.892,.94,.976,1],us=[0,.22,.78,1],closed=False)
    patch([[r[3],r[4]] for r in rows],chart('floor',(98,160),'floor'),closed=False)
    for side in range(2):
        start=rows[:6] if not side else rows[6:][::-1]
        patch([[r[-1],r[0]] for r in start],chart('top'+str(side),(160,46),'top'),closed=False)
        r=start[0]
        face(r,chart('bumper'+str(side),(221,35),'bumper'),[(.5+P[k][0]/960,(P[k][2]-262)/74) for k in r])
        i=-1 if side else 0
        outer=start[-1]
        face([outer[7],outer[0],root[i][0],root[i][1]],chart('lip'+str(side),(122,12),'lip'),[(0,0),(1,0),(.91,1),(.09,1)])
    for i in [0,1]:
        r=[a[i] for a in root]
        a=rows[5][-i];b=rows[6][-i]
        name=chart('step'+str(i),(166,21),'lip')
        for j in range(len(r)-1):
            u=j/8; d=(j+1)/8
            face([a if j<4 else b,r[j],r[j+1]],name,[(j>=4,0),(u,1),(d,1)])
        face([a,b,r[4]],name,[(0,0),(1,0),(.5,1)])
def design():
    torso();steering();cart()
    print('mesh' ,len(P),sum(len(f[0])-2 for f in faces),'tris',sum(a*b for a,b in charts.values()))
