def sword(m):
    G,Q=rest['gripR'];D,A,B=Q.T
    G=G*1000
    # A broad plain crossguard and a lenticular diamond bevel on the blade
    rings=[(-171,12,12),(-163,22,19),(-147,23,19),(-138,14,14),(-125,14,14),(43,14,14),(48,21,18),(49,98,18),(58,104,19),(69,99,17),(72,30,13),(115,28,11),(630,22,9),(842,17,8),(922,6,6)]
    chart('blade',79,332);chart('hilt',180,80)
    for i,(d,w,r) in enumerate(rings):
        a=[]
        for j,t in ring(8):
            x,y=cos(t),sin(t)
            if 6<=i<=9:x=coss(t,.19);y=sins(t,.4)
            if i>=10:x=coss(t,.6);y=sins(t,1.5)
            a.append(m.pt(G+D*(d+(-5*x*x if i in (7,8,9) else 0))+A*w*x+B*r*y,'gripR'))
        if not i:m.cap('pommel',a,True,21,21)
        elif i<=10:m.strip('hilt',prev,a,(i-1)/10,i/10)
        else:
            times=[0,.064,.653,.9,1]
            m.strip('blade',prev,a,times[i-11],times[i-10])
        prev=a
    m.cap('point',a,False,13,13)
sword(models['sword'])

def pauldron(m):
    U,line=limb('L',-1)
    key=chart('plate',209,128)
    plate_rows=[]
    for i,(d,r,half) in enumerate([(-51,73,.56),(-41,97,.85),(-29,117,1.04),(13,132,1.25),(51,135,1.36),(95,130,1.39),(123,135,1.44),(136,138,1.46),(138,125,1.42)]):
        a=[]
        for j in range(13):
            t=(j-6)/6*half*(.80 if j<6 else .84)
            x=sin(t);up=cos(t)
            dd=d+x*x*(31-9*i)+6*x+6*up**4+13*cos(5*t)*max(0,i-4)/4
            dent=14*math.exp(-.62*((j-4)**2+(i-4)**2))
            rr=r+9-dent+3*sin(t*3+1.35*i)+3*x
            p=line(dd)+U*rr*up+Y*(rr*.97*x)
            p[0]-=max(0,7-i*2)*up+max(0,4-i)*abs(x)
            if i<2:p[2]-=[19,8][i]
            if i==0:
                p[0]+=4
                p[1]*=.85
            if i==1:p[0]+=2
            if i>=4:p[0]-=smooth((i-3)/4)*7
            if i>=3 and x>0:p[1]+=12*x**3
            w=lerp('shoulderL','armL',.25+.705*smooth((dd+70)/168))
            if x>0:
                w=lerp(w,'shoulderL',.26*x**3)
                p[1]+=x**4*10
            if x<0:
                w=lerp(w,lerp('shoulderL','armL',.35+.4*smooth((dd+55)/202)),abs(x)**3)
                p[1]+=x*12
            a.append(m.pt(p,w))
        if i:m.strip(key,prev,a,(i-1)/8,i/8,open=True)
        else:
            # Underturned top edge drops behind the outside of the metal.
            import mathutils.geometry as geo
            flank=[f for f,k in zip(m.f,m.group) if k=='mantle']
            tree=BVHTree.FromPolygons(m.p,flank,all_triangles=True)
            fold=[]
            for b in a:
                dest,normal,ix,dist=tree.find_nearest(m.p[b]+v(2,0,-24))
                near=np.array(dest)
                f=flank[ix]
                bary=geo.barycentric_transform(dest,*[Vector(m.p[h]) for h in f],Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1)))
                base=blend(*[(max(0,factor),m.w[h]) for h,factor in zip(f,bary)])
                fold.append(m.pt(near+unit(m.p[b]-near)*5,base))
                m.w[b]=lerp(m.w[b],base,.74)
            m.strip(chart('lip',89,21),fold,a,0,1,open=True)
        plate_rows.append(a)
        prev=a
    # Turn both side edges under to meet the mantle. The first corner also
    # belongs to the saddle, so the rim has no open notch above the shoulder.
    for j,direction in [(0,1),(12,-1)]:
        upper=[a[j] for a in plate_rows[:4]]
        lower=[fold[j]]
        for h,idx in enumerate(upper[1:]):
            co=m.p[idx]+(v(11,5,-6) if not j else v(5,-12,-14+3*h))
            lower.append(m.pt(co,lerp(m.w[idx],m.w[fold[j]],.46 if not j else .13)))
        m.strip(chart('lip'+str(j),46,16),upper,lower,0,1,j==12,open=True)
pauldron(models['body'])
def backtie(m):
    # double folded linen tails and a square knot
    q=lerp('chest','cape1',.38)
    path=[(v(x,y,z-60),w,h,q) for x,y,z,w,h in [(-32,-201,1386,14,15),(-22,-208,1380,22,25),(-10,-211,1377,22,26),(2,-213,1376,26,27),(20,-209,1383,22,25),(32,-201,1389,12,13)]]
    # Two six-edge openings in the underside of the binding receive the folded tails.
    key=chart('knot',85,55)
    loops=[]
    for i,(p,r,depth,w) in enumerate(path):
        axis=unit(path[min(5,i+1)][0]-path[max(0,i-1)][0])
        up=unit(np.cross(axis,Y));forward=np.cross(up,axis)
        row=[m.pt(p+r*forward*cos(t)+depth*up*sin(t),w) for j,t in ring(9)]
        if i:m.strip(key,loops[-1],row,(i-1)/5,i/5,skip=[6,7] if i in (2,4) else [])
        loops.append(row)
    for ii in (2,3):
        m.p[loops[ii][2]][2]+=4
    m.cap('knot0' ,loops[0],True,18,18);m.cap('knot1',loops[-1],False,18,18)
    for s in (1,-1):
        key=chart('ribbon'+str(s),46,87)
        for i,(x,y,z,w) in enumerate([(19,-186,1353,14),(28,-196,1328,22),(35,-205,1284,19),(41,-214,1249,21),(48,-220,1207,16)]):
            a=[]
            for j,t in ring(6):
                f=(j%3-1)*10*(i==4)
                p=v(s*x+w*coss(t,.76),y-26+9*sins(t,.72)+s*6*cos(t),z-79+(3 if i==0 and s<0 else 0)+f+(24 if s==1 else -10)*i/4-6*cos(t))
                weight=lerp(q,lerp('chest',lerp('cape1','cape2',.65*smooth((1220-p[2])/170)),.48+.433*smooth((1295-p[2])/185)),min(1,.77+i*.23))
                a.append(m.pt(p,weight))
            if not i:
                lo=3 if s>0 else 1
                prev=[loops[lo+(j in (0,1,5))][q] for j,q in enumerate((7,8,8,7,6,6))]
            m.strip(key,prev,a,i/5,(i+1)/5,True)
            prev=a
        m.cap('end'+str(s),a,True,20,14)
backtie(models['body'])
def belt(m):
    # a coil hanging slightly aft of the left hip
    w=lambda g:lerp('hips','legL',clamp(g)*.88)
    for j,t in ring(17):
        z=963+78*cos(t)
        x=-221+25*cos(t)+1*sin(t);y=-74+42*sin(t)
        a=[]
        for i,u in ring(7):
            a.append(m.pt(v(x-15*cos(u),y+16*sin(u)*sin(t),z+19*sin(u)*cos(t)),w((1045-z)/157)))
        if j:m.strip('coil',prev,a,(j-1)/17,j/17,False)
        else:first=a
        prev=a
    chart('coil',55,186);m.strip('coil',prev,first,16/17,1,False)
    for s in (1,-1):
        z0=795+22*s
        x=-252+13*s;y=61+42*s
        path=[(v(-199,22+14*s,1022+4*s),8,8,'hips'),(v(-220,36+23*s,992),8,8,w(.27)),(v(x,y,z0+51),7,7,w(1)),(v(x,y,z0+40),14,13,w(1)),(v(x,y,z0+29),15,16,w(1)),(v(x-5,y,z0+7),28,27,w(1)),(v(x-6,y,z0-19),30,29,w(1)),(v(x-4,y,z0-34),18,17,w(1))]
        tube(m,'stone'+str(s),path,7,Y,(67,100))
    tube(m,'tie',[(v(-197,y,1046-abs(y)*.07),r,r*.91,'hips') for y,r in [(-34,16),(-19,23),(3,28),(21,23),(42,14)]],8,X,(68,34))
belt(models['body'])
