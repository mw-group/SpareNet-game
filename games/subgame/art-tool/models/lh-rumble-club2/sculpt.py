import numpy as np, math, collections
from math import pi,sin,cos,sqrt,exp,atan2
# Model in turnaround coordinates, with depth positive towards the back.
P=[]; W=[]; F=[]; UV=[]; group=[]; dims={}; attrs=[]
def pt(p,w,extra=()):
    i=len(P);P.append(p);W.append({w:1} if isinstance(w,str) else w);attrs.append([*extra,*([0]*(3-len(extra)))]);return i
def mix(a,b,k):
    k=max(0,min(1,k));return {n:t for n,t in [(a,1-k),(b,k)] if t>0.00001}
def side(s):return 'R' if s>0 else 'L'
def face(name,ids,coords):
    F.append(list(ids)); UV.append(list(coords)); group.append(name)
def grid(name,rows,xs=None,ys=None,skip=None,shift=0,wrap=False):
    n=len(rows[0]);m=len(rows)
    xs=xs if xs is not None else np.linspace(0,1,n+int(wrap))
    ys=ys if ys is not None else np.linspace(0,1,m)
    for j in range(m-1):
        for i in range(len(xs)-1):
            k=(i+shift)%n; l=(k+1)%n
            if skip and skip(k,j):continue
            face(name,[rows[j][k],rows[j][l],rows[j+1][l],rows[j+1][k]],[(xs[i],ys[j]),(xs[i+1],ys[j]),(xs[i+1],ys[j+1]),(xs[i],ys[j+1])])
def hole(rows,a,b,j,k):
    n=len(rows[0])
    return [rows[j][i%n] for i in range(a,b)]+[rows[y][b%n] for y in range(j,k)]+[rows[k][i%n] for i in range(b,a,-1)]+[rows[y][a%n] for y in range(k,j,-1)]
def disk(name,rs,center,radii=None,offset=0):
    n=len(rs[0])
    if radii is None:radii=np.linspace(1,1/len(rs),len(rs))
    def polar(i,j):
        t=2*pi*(i+offset)/n
        return (.5+.5*radii[j]*sin(t),.5-.5*radii[j]*cos(t))
    for j,r in enumerate(rs):
        for i in range(n):
            k=(i+1)%n
            ids=[r[i],r[k]]; uv=[polar(i,j),polar(k,j)]
            if j+1==len(rs):ids.append(center);uv.append((.5,.5))
            else:ids.extend([rs[j+1][k],rs[j+1][i]]);uv.extend([polar(k,j+1),polar(i,j+1)])
            face(name,ids,uv)
def angles(n):return [2*pi*i/n for i in range(n)]
def sg(v):return 1 if v>=0 else -1
def power(v,e):return sg(v)*abs(v)**e
def bell(x):return exp(-x*x)
# head -- horizontal cheek / skull loops, with the snout inset in the facial grid
def head(neck):
    # row centre, width, front and rear depths, row tilt at sides
    prof=[
    (65,54,67,52,8),(80,89,94,79,6),(97,111,109,101,3),(113,123,116,112,2),
    (129,131,118,123,1),(147,138,119,131,0),(160,143,120,136,0),(174,147,121,139,0),
    (188,151,124,142,0),(202,153,126,143,0),(214,156,129,143,0),(225,157,128,142,0),
    (238,155,124,139,0),(251,151,119,133,0),(265,144,114,126,0),(281,135,108,114,0),
    (297,116,96,99,0),(311,91,78,80,0),(319,68,62,63,0)]
    X=[0,.136,.252,.374,.49,.598,.722,.846,.944,1]
    R=[]
    for j,(v,rx,fr,ba,tilt) in enumerate(prof):
        ring=[]
        for i in range(36):
            t=i*pi/18;a=min(i,36-i);s=1 if i<=18 else -1
            u=X[a] if a<=9 else sin(t)*s
            x=rx*u; y=-fr*sqrt(max(0,1-u*u)) if a<=9 else -ba*cos(t)
            z=v+tilt*(1-abs(cos(t)))
            if a<9:
                # eye orbits, lids and the convex globe
                y+=bell((x-55)/36)*(10*bell((v-182)/33)-5*bell((v-144)/12))
                if 6<=j<=10 and 1<=a<=5:
                    x+=[-1,-2,0,1,0][a-1]
                    y-=[2,14,21,17,3][a-1]*[.09,.78,1,.76,.03][j-6]
                    z+=[2,0,-2,1,4][a-1]*[1,.5,0,-.4,-.6][j-6]
                # face opening
                if j==9 and a<=5:
                    x=[0,19,35,54,72,89][a];z=[182,189,207,213,211,209][a]
                    y=[-138,-132,-122,-122,-115,-106][a]
                if j==8 and a<=1:z-=12
                if j==7 and a<=1:z-=6
                if j==15 and a<6:
                    z=[296,296,294,290,282,274][a]; x=[0,20,40,59,75,88][a]
                    y=[-111,-109,-105,-100,-96,-92][a]
                if j==16:
                    z+=10*bell(x/68)
                if j==17:z+=4*bell(x/62)
                if 9<j<15 and a==5:
                    z=[218,228,241,253,265][j-10];x=[94,96,97,96,93][j-10];y=[-106,-106,-104,-101,-97][j-10]
                if 9<j<15 and a==6:x+=5
                # forelock swept across brow
                if j<=4:
                    f=x*s
                    z+= [0,-2,0,5,0][j]*bell((f-3)/56)
                    y-= [7,17,21,11,0][j]*bell((f-1)/58)
                    y+= [1,5,6,2,0][j]*bell((f+22+(v-100)*.48)/11)
                    if a<=4:
                        x+=s*(98-v)*.35*(1-a/5)
            # turn up the tips of the double cheek ruff
            if 9<=j<=15 and 7<=a<=11:
                q=[.14,.54,1,.34,.05][a-7]
                x+=q*[0,18,11,-1,16,11,0][j-9]
                z+=q*[1,-22,-1,1,-19,-4,0][j-9]
                y-=q*[8,30,24,16,29,21,8][j-9]
            w='head'
            if j>13:w=mix('head','chest',[.05,.12,.23,.34,.45][j-14])
            if j>=15:z-=[1,3,5,5][j-15]
            if a<=6 and j in [7,8,9]:
                y= y+ ([0,0,0],[0,1,0],[7,5,0])[j-7][min(a,2)]
                if a<2 and j==9:z=189+a*7;y=-130+a*5
            if j in [0,1,2,3] and a<6:
                z-= [15,8,3,0][j]*bell((x*s-6)/48)
                y-= [29,21,9,0][j]*bell((x*s+1)/50)
            if j>=14:
                y-=([0,12,14,10,4][j-14])*bell(x/62) if a<7 else 0
            ring.append(pt((s*x,y,z),w))
        R.append(ring)
    def omit(i,j):
        return (9<=j<15 and (i>=31 or i<5)) or (1<=j<5 and (7<=i<11 or 25<=i<29))
    # shaped face chart
    xx=np.array([0,24,46,68,90,112,133,154,174,192])
    xs=np.r_[-xx[:0:-1],xx]/384+.5
    ys=np.array([0,22,44,64,80,99,114,129,145,164,179,192,206,220,236,251,270,292,312])/312
    grid('face',R,xs,ys,omit,-9)
    grid('skull',R,np.linspace(0,1,19),ys,omit,9)
    # concentric loops shape the smile, the muzzle and the rounded triangle of the nose
    rim=hole(R,-5,5,9,15)
    def uv(a,j):return np.array((xs[a+9],ys[j]))
    coords=[uv(i,j) for i,j in hole([[(i if i<=18 else i-36,j) for i in range(36)] for j in range(len(R))],-5,5,9,15)]
    # param along the outside, top middle -> right corner -> bottom
    params=[0,18,33,44,55,66,76,86,97,108,118,129,140,151,161,171,180]
    prior=rim
    for k,(cx,cz,rx,rz,depth) in enumerate([(0,234,72,47,138),(0,232,58,36,150),(0,224,42,29,156),(0,222,29.5,21,158),(0,220,25,17,175),(0,219,16,10,181)]):
        rr=[];uc=[]
        for i,h in enumerate(rim):
            j=(i-5)%32;a=min(j,32-j);s=1 if j<=16 else -1
            t=math.radians(params[a])
            amp=[.02,.05,.095,.24,.23,.14][k]
            x=rx*sin(t)*(1+amp*cos(t))*s
            z=cz-rz*cos(t)
            y=-depth+[7,5,4,1,1,1][k]*sin(t)**2+[4,1,1,0,2,1][k]*cos(t)
            if k==0:
                z=234-46*cos(t)
                if a<7:
                    x=[0,16,29,43,55,64,69][a]*s
                    z=[192,197,211,217,219,221,224][a]
                    y=[-139,-137,-136,-132,-130,-127,-127][a]
                y+=1*(a/16)**3
            if k==1 and a<7:
                x=[0,14,24,34,43,51,56][a]*s
                z=[195,199,206,214,219,222,225][a]
            if k==2 and a<6:
                z+=[2,3,5,7,7,6][a]
            if k==1:
                # smile and dimples
                y+=4*(a/16)**3;y+=2*bell((a-9)/1.4)
            if k==3:z-=1.6*cos(2*t)
            if 1<=k<=2 and a<5:
                x*=.91
                z+=[0,1,2,3,3][a]
            rr.append(pt((x,y,z),'head',(k+1,)))
            u=.5+sin(t)*s*[91,75,58,41,29,16][k]/384
            vv=([207,206,201,199,198,197][k]-[39,34,28,24,18,11][k]*cos(t))/312
            uc.append(np.array((u,vv)))
        for i in range(32):
            l=(i+1)%32;face('face',[prior[i],prior[l],rr[l],rr[i]],[coords[i],coords[l],uc[l],uc[i]])
        prior=rr;coords=uc
    tip=pt((0,-184,218),'head',(7,))
    for i in range(32):
        l=(i+1)%32;face('face',[prior[i],prior[l],tip],[coords[i],coords[l],(.5,197/312)])
    upper=[]
    for i,t in enumerate(angles(36)):
        x,y,v=P[R[0][i]]
        upper.append(pt((x*.8+2,y*.63-28,59-14*max(0,cos(t))+6*max(0,-cos(t))),'head'))
    disk('crown',[R[0],upper],pt((4,-44,49),'head'),[1,.64])
    # link lower skull to collar
    bridge('neck',R[-1],neck)
    for s in [-1,1]:
        rim=hole(R,7,11,1,5) if s==1 else hole(R,25,29,1,5)
        if s==-1:rim=[rim[(4-i)%16] for i in range(16)]
        ear(s,rim)
def bridge(name,top,bot):
    i=j=0;n=len(top);m=len(bot)
    while i<n or j<m:
        a=(i+1)*m;b=(j+1)*n
        ids=[top[i%n]];uv=[(i/n,0)]
        if a<=b:i+=1;ids.append(top[i%n]);uv.append((i/n,0))
        if b<=a:ids.append(bot[(j+1)%m]);uv.append(((j+1)/m,1))
        ids.append(bot[j%m]);uv.append((j/m,1))
        if b<=a:j+=1
        face(name,ids,uv)
def ear(s,root):
    nm='ear'+side(s)
    rs=[root]
    for j,(cx,cy,v,w,d) in enumerate([(114,0,106,37,34),(122,-2,95,47,38),(129,-2,81,49,38),(137,-2,67,43,33),(146,0,56,30,24),(151,0,49,16,14)]):
        ring=[]
        for i,t in enumerate(angles(16)):
            t-=pi/4
            u=-cos(t)*w
            y=d*sin(t)
            indent=[4,17,24,11,0,0][j]*max(0,-sin(t))**5
            x=cx+.769*u-.14*y
            z=v+.64*u+.10*y
            pos=np.array((s*x,cy+y+indent,z))
            if j==0:pos=pos*.45+np.array(P[root[i]])*.55+np.array([s*4,0,-3])
            ring.append(pt(pos,mix('head',nm,[.14,.23,.37,.57,.78,1][j]),(u,sin(t),j)))
        rs.append(ring)
    grid(nm,rs,wrap=True,skip=lambda i,j:s==1 and 13<=i<16 and 2<=j<4)
    disk(nm+'tip',[rs[-1]],pt((s*154,0,46),nm,(0,0,6)))
    if s==1:flower(hole(rs,13,16,2,4))
def flower(rim):
    # five petals on a shallow curved backing, attached at the centre
    n=30; loops=[]
    for j,(r0,r1,off) in enumerate([(21,0,10),(44,10,3),(47,10,-7),(32,8,-16),(14,0,-14),(11,0,-24)]):
        rr=[]
        for i,t in enumerate(angles(n)):
            t-=.155
            r=r0+r1*(.72*cos(5*(t+.155))-.28*cos(10*(t+.155)))
            u=r*sin(t);v=-r*cos(t)
            d=off+.64*u-.20*v
            rr.append(pt((108+.82*u+off*(-.46),-77+d,87+v+off*.18),mix('head','earR',.12),(u,v,j)))
        loops.append(rr)
    bridge('stem',rim[6:]+rim[:6],loops[0])
    grid('petalback',loops[:3],wrap=True)
    disk('bloom',loops[2:],pt((121,-105,82),mix('head','earR',.12),(0,0,6)),[1,.72,.32,.19])
def body():
    rings=[]
    # front, side and back hem heights follow the round belly
    prof=[(330,327,326,69,67,67),(342,335,330,98,82,83),
          (365,346,341,129,97,97),(386,371,365,142,110,107),
          (420,404,403,147,123,113),(455,438,446,145,128,116),
          (482,470,470,137,133,117),(505,497,493,143,135,119),
          (530,519,508,154,139,123),(549,534,521,150,138,121),
          (571,548,540,160,141,123),(587,560,561,163,143,126),
          (593,566,568,159,139,123),(595,571,573,149,129,115),
          (612,604,598,151,119,118),(631,628,629,147,105,106),
          (646,655,651,141,93,95)]
    for j,(vf,vs,vb,rx,f,b) in enumerate(prof):
        rr=[]
        for i,t in enumerate(angles(24)):
            c=cos(t);a=min(i,24-i)
            x=rx*sin(t);y=-c*(f if c>0 else b)
            v=vs+((vf if c>0 else vb)-vs)*c*c
            if j in (1,2,3) and a<5:
                if j==1:v=[355,344,333,327,332][a]
                if j==2:
                    v=[378,355,343,367,347][a];y-=[0,5,6,14,3][a]
                if j==3:
                    v=[394,385,376,377,379][a];y-=[0,1,1,3,0][a]
            if j in (1,2):y+=8*max(0,-c)
            if j>7 and j<13 and a>9:v-=(j-7)*2.3*bell((12-a)/1.05)
            if 6<=j<=10:v+=3.8*sin(3*t+j*.7)*sin(t)**2
            if j>=14:
                y+=4
                y*=1-.045*(j-13)/3
            if j in [2,3,4,5,6,7] and a in [4,5,6,7,8]:
                fac=[.5,.93,1,.93,.5][a-4]
                x+=sg(x)*fac*[9,-6,-13,-20,-17,-9][j-2]
                v-=fac*[5,6,17,29,46,14][j-2]
            if j==16:
                y*=.97+.03*abs(sin(t))
                v+=4*abs(c)**5
            w=mix('hips','chest',min(1,(600-v)/128))
            if j>12 and abs(x)>2:
                w=mix('hips','leg'+side(x),[.08,.21,.36,.51][j-13]*min(1,abs(x)/52))
            if j<2:w=mix('chest','head',[.38,.16][j])
            if 4<=a<=8 and j<=6:
                q=[0,0,.36,.35,.24,.14,.04][j]*(1-.21*abs(a-6))
                if q>0:w=mix('chest','arm'+side(x),q)
            rr.append(pt((x,y,v),w,(j,)))
        rings.append(rr)
    def skip(i,j):
        return (2<=j<6 and (4<=i<8 or 16<=i<20)) or (10<=j<14 and 11<=i<13)
    grid('top',rings[:14],ys=np.array([0,20,49,74,108,141,171,196,218,235,254,270,278,289])/289,skip=skip,wrap=True,shift=6)
    grid('seat',rings[13:],ys=[0,.33,.68,1],wrap=True,skip=lambda i,j:skip(i,j+13),shift=6)
    tail(hole(rings,11,13,10,14))
    hips=rings[-1]
    crotch=[pt((0,y,v),{'hips':.7,'legL':.15,'legR':.15},(v,)) for y,v in [(35,655),(3,658),(-32,655)]]
    for s in [-1,1]:
        root=hole(rings,4,8,2,6) if s>0 else hole(rings,16,20,2,6)
        if s<0:root=[root[(4-i)%16] for i in range(16)]
        arm(s,root[-2:]+root[:-2])
        leg(s,[hips[(s*i)%24] for i in range(13)]+crotch)
    return rings[0]
def tail(rim):
    # round off the four corners of the root into the fabric
    for i,x,z in [(0,26,542),(2,-26,542),(6,-26,591),(8,26,591)]:
        P[rim[i]]=(x,P[rim[i]][1],z)
    for i in [3,4,5,9,10,11]:
        x,y,z=P[rim[i]]
        P[rim[i]]=(sg(x)*34,y,z)
    rs=[rim]
    for j,(y,rx,z,rz) in enumerate([(135,34,565,34),(151,41,571,41),(171,36,572,36),(182,22,570,24)]):
        rs.append([pt((-rx*sin(t-pi/6),y,z-rz*cos(t-pi/6)),mix('hips','tail',[.6,.95,1,1][j]),(j,)) for t in angles(12)])
    grid('tail',rs,wrap=True)
    disk('puff',[rs[-1]],pt((0,186,570),'tail',(4,)))
def arm(s,root):
    arm='arm'+side(s);fore='fore'+side(s);hand='hand'+side(s)
    # angled sleeve and piping, elbow, wrist
    prof=[(151,380,45,60,36),(162,400,46,59,30),(173,420,46,58,25),
          (177,433,47,59,24),(178,438,45,57,24),(178,438,36,47,19),
          (181,459,35,45,12),(186,484,37,44,8),(194,516,37,44,8),
          (200,548,33,40,6),(207,570,31,38,5),(213,588,34,41,3),
          (214,605,37,45,2),(214,622,36,46,1)]
    rs=[root]
    for j,(x,v,w,d,a) in enumerate(prof):
        ring=[]
        for i,t in enumerate(angles(16)):
            X=x+w*sin(t);z=v-a*sin(t);y=-d*cos(t)
            if j==0:
                X-=14*max(0,sin(t))**2;z+=12*max(0,sin(t))**2
                X+=19*max(0,-sin(t))+1;z+=15*max(0,-sin(t))**2
            if j==1:X+=15*max(0,-sin(t));z+=18*max(0,-sin(t))**2
            if j in [2,3,4,5]:
                z+=max(0,-sin(t))*[9,6,6,7][j-2];X+=max(0,-sin(t))*[14,13,13,11][j-2]
            if j in [2,3,4]:
                z-=max(0,-sin(t))*[1,2,2][j-2]
                X-=max(0,-sin(t))*[1.5,3,3][j-2]
            if j<=2:wgt=mix('chest',arm,[.6,.88,1][j])
            elif j<=8:wgt=mix(arm,fore,[.085,.10,.13,.35,.66,.94][j-3])
            else:wgt=mix(fore,hand,[.1,.38,.67,.88,1][j-9])
            if j>9:y-=(j-9)*2
            ring.append(pt((s*X,y,z),wgt,(j,)))
        rs.append(ring)
    nm=side(s)
    grid('arm'+nm,rs,ys=np.array([0,39,65,97,112,118,129,147,165,194,225,247,266,283,302])/302,wrap=True,shift=12,skip=lambda i,j:10<=j<=12 and 10<=i<14)
    # projecting thumb, continuous web
    rr=hole(rs,10,14,10,13)
    thumb=[rr[-1:]+rr[:-1]]
    for j,(xx,yy,z,rx,ry) in enumerate([(172,-38,590,13,18),(166,-42,607,13,16),(166,-42,620,10,11)]):
        ring=[]
        for i,t in enumerate(angles(14)):
            t-=6*pi/7
            ring.append(pt((s*(xx+rx*sin(t)*.89),yy-ry*cos(t),z+rx*sin(t)*.46),mix(fore,hand,[.69,.88,1][j]),(j,)))
        thumb.append(ring)
    grid('thumb'+nm,thumb,wrap=True)
    disk('pad'+nm,[thumb[-1]],pt((s*169,-42,627),hand,(3,)))
    # three independently curled digits with shared web edges on the palm
    r=rs[-1]
    div=[]
    for ii in [3,5]:
        y=-8-46*cos(pi*ii/8)
        div.append(pt((s*212,y,628),hand))
    roots=[[r[i%16] for i in range(-3,4)]+[div[0]],
           [div[0],r[3],r[4],r[5],div[1],r[11],r[12],r[13]],
           [div[1]]+[r[i] for i in range(5,12)]]
    for f,rr in enumerate(roots):
        off=[3,0,0][f]
        rr=[rr[(i+off)%8] for i in range(8)]
        rings=[rr]
        for j,(x,v,rad,dy,tilt) in enumerate([(212,636,30,15,.26),(204,651,24,14,.54),(194,660,14,11,.83)]):
            rings.append([pt((s*(x+sin(t)*rad*math.cos(tilt)+f*1.5),-9+(f-1)*34-cos(t)*dy,v+rad*sin(t)*math.sin(tilt)-[3,0,5][f]),hand,(j,)) for t in angles(8)])
        name='digit'+str(f)+nm
        grid(name,rings,wrap=True,shift=6)
        disk(name+'end',[rings[-1]],pt((s*(188+f*1.5),-9+(f-1)*34,664-[3,0,5][f]),hand,(3,)))
def leg(s,root):
    nm=side(s);leg='leg'+nm;shin='shin'+nm
    rs=[root[2:]+root[:2]]
    for j,(x,v,rx,d,yc) in enumerate([(72,678,68,75,4),(73,702,65,73,0),(73,718,64,71,-2),
                         (73,735,60,67,-1),(74,754,58,64,1),(74,762,57,62,1),
                         (74,766,62,66,1),(74,787,61,64,1),(74,794,57,61,1),(74,795,47,51,1)]):
        ring=[]
        for i,t in enumerate(angles(16)):
            z=v
            if j in [1,2,3,4]:z+=sin(2*t+.6)*[3,5,5,2][j-1]
            if j<2:w=mix('hips',leg,[.75,1][j])
            else:w=mix(leg,shin,[.41,.71,.9,.97,1,1,1,1][j-2])
            if j==1:w={leg:.78,shin:.15,'hips':.07}
            ring.append(pt((s*(x+rx*sin(t)),yc-d*cos(t),z),w,(j,)))
        rs.append(ring)
    # smooth blend along bifurcation
    for i in root[1:12]:
        W[i]=mix('hips',leg,.5 if abs(P[i][0])>46 else .31)
    grid('denim'+nm,rs,ys=np.array([0,28,51,69,86,104,113,120,140,148,159])/159,wrap=True,shift=12)
    boot=[rs[-1]]
    for j,(v,cx,w,d,e) in enumerate([(805,-21,50,80,.86),(814,-31,53,92,.78),(829,-36,54,98,.72),
                      (844,-37,53,99,.69),(848,-37,56,101,.66),(856,-37,56,101,.66),(861,-37,53,98,.65)]):
        ring=[]
        for i,t in enumerate(angles(16)):
            y=cx-d*power(cos(t),e)
            X=74+w*power(sin(t),e)*(1-.065*y/100)-.04*y
            z=v
            if j==0:z+=6*max(0,cos(t))
            if j==1:z+=5*max(0,cos(t))
            ring.append(pt((s*X,y,z),shin,(j,)))
        boot.append(ring)
    grid('boot'+nm,boot,ys=np.array([0,51,74,92,108,114,122,128])/128,wrap=True,shift=12)
    disk('sole'+nm,[boot[-1]],pt((s*74,-36,861),shin,(7,)))
def build():
    head(body())
    polish()
    thin_loops()
    # Maintain spacing around the rim of the nose, thumbs and flower centre.
    points=np.array(P,dtype=float)
    edges=sorted({tuple(sorted((i,k))) for f in F for i in f for k in f if i!=k})
    I,J=np.array(edges).T
    for _ in range(32):
        delta=points[I]-points[J]
        r=np.linalg.norm(delta,axis=1)
        close=r<4.79
        force=(delta[close].T*(4.79/r[close]-1)*.45).T
        np.add.at(points,I[close],force);np.add.at(points,J[close],-force)
    P[:]=points.tolist()
    print('Mesh',len(set(i for f in F for i in f)),sum(len(f)-2 for f in F))

def polish():
    # Soften transitions with a few local relax passes along the edge loops
    by=collections.defaultdict(set)
    rings=collections.defaultdict(set)
    for f,n in zip(F,group):
        for a,b in zip(f,f[1:]+f[:1]):
            by[a].add(n);rings[a].add(b);rings[b].add(a)
    coords=np.array(P,dtype=float)
    for _ in range(3):
        new=coords.copy()
        for i,links in rings.items():
            x,y,z=coords[i];a=abs(x);k=0
            if z<125 and 'bloom' not in by[i] and 'petalback' not in by[i]:
                k=.26
                if 'crown' in by[i]:k=.53
            elif 175<z<290 and a>121:k=.08
            elif 260<z<321 and a<120:k=.24
            elif 330<z<425 and a>105:k=.32
            elif 521<z<730 and a>169:k=.12
            elif 607<z<710 and a<146:k=.18
            if k:new[i]+=k*(np.mean(coords[list(links)],axis=0)-coords[i])
        coords=new
    for i,(x,y,z) in enumerate(coords):
        a=abs(x);s=sg(x)
        if z<316 and a<94 and 'crown' in by[i]:
            z+=max(0,y+66)*.052
        if 79<z<312 and a>88:x-=s*min(1,(a-88)/56)*5
        if 206<z<285 and a>149:
            x-=s*1.8
        if z<324 and a>75 and z>100:
            x-=s*bell((z-209)/75)*6*min(1,(a-75)/44)
        if z>309:
            if any(n.startswith(('arm','digit','thumb','pad')) for n in by[i]):
                t=min(1,max(0,(z-436)/135))
                x-=s*(11*t+max(0,a-200)*.06*t)
                y-=12*t
            elif z>391:
                x-=s*min(1,max(0,(z-420)/82))*max(0,a-86)*.14*min(1,max(0,(734-z)/122))
        P[i]=(x,y,z)

def thin_loops():
    # Reduce loop density around the centre of the flower and on the snout.
    # Preserve seam endpoints, crease lines and the smooth flow into wider rings.
    for iteration in range(4):
        locs=collections.defaultdict(lambda:collections.defaultdict(set))
        edges=set()
        for j,f in enumerate(F):
            for i,v in enumerate(f):
                locs[v][group[j]].add(tuple(UV[j][i]))
                edges.add(tuple(sorted((v,f[i-1]))))
        remap={};st=set();merged={}
        def length(ab):return math.dist(P[ab[0]],P[ab[1]])
        for a,b in sorted(edges,key=length):
            if length((a,b))>=8:break
            if length((a,b))>=4.6 and 'stem' not in locs[a]:continue
            if a in st or b in st or locs[a].keys()!=locs[b].keys():continue
            if not set(locs[a])&{'face','bloom','petalback','thumbR','thumbL'}:continue
            slot=2 if set(locs[a])&{'bloom','petalback'} else 0
            if attrs[a][slot]!=attrs[b][slot]:continue
            if any(len(v)!=1 for v in [*locs[a].values(),*locs[b].values()]):continue
            st.update([a,b])
            remap[b]=a
            P[a]=tuple(np.mean([P[a],P[b]],axis=0))
            attrs[a]=list(np.mean([attrs[a],attrs[b]],axis=0))
            merged[a]={n:tuple(np.mean([next(iter(locs[k][n])) for k in (a,b)],axis=0)) for n in locs[a]}
        for j in range(len(F)-1,-1,-1):
            f=[];uv=[]
            for k,u in zip(F[j],UV[j]):
                a=remap.get(k,k)
                if a in f:continue
                f.append(a);uv.append(merged.get(a,{}).get(group[j],u))
            if len(f)<3:
                for column in (F,UV,group):column.pop(j)
            else:
                F[j]=f;UV[j]=uv
