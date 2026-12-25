# The mantle is cut like a poncho. One long perimeter folds under at the
# torn edge, then divides into a waist and two open sleeves.
def wrapshoulders(m,waist):
    n=44
    trim=chart('lining',349,46)
    top=chart('mantle',794,258)
    hood=chart('hood',432,174)
    under=[]
    for j in range(n):
        h=min(j,n-j);s=1 if j<=22 else -1
        k='R' if s>0 else 'L'
        if h<=6 or h>=16:
            under.append(waist[(s*(h if h<=6 else h-8))%28]);continue
        U,line=limb(k,s)
        t=(h-8)*pi/6
        p=line(133)+U*66*sin(t)+Y*66*cos(t)
        under.append(m.pt(p,armw(k,133,sin(t))))
    for k,s in sides.items():
        arc=[under[(j*s)%44] for j in range(6,17)]+[waist[7*s%28]]
        sleeve(m,arc[-3:]+arc[:-3],k,s)
    # Half patterns from centre front or back to upper arm, measured in mm.
    # The ridges turn diagonally over the acromion and fan out at the torn edge.
    edge=[(0,174,1176),(40,160,1162),(78,166,1141),(122,141,1195),(154,157,1199),(195,134,1211),(235,137,1249),(272,113,1246),(316,123,1306),(365,93,1339),(393,57,1375),(414,0,1405)]
    breast=[(0,153,1332),(37,148,1332),(73,149,1323),(104,139,1341),(136,137,1349),(169,126,1368),(197,126,1383),(227,111,1392),(260,113,1417),(294,92,1437),(323,54,1459),(336,0,1478)]
    clavicle=[(0,124,1430),(31,122,1436),(58,117,1442),(84,110,1455),(109,105,1465),(130,96,1478),(152,91,1485),(171,82,1492),(191,67,1500),(210,50,1508),(224,28,1516),(230,0,1520)]
    hems=[]
    for row in range(5):
        a=[]
        for j in range(n):
            h=min(j,n-j);s=1 if j<=22 else -1
            k='R' if s>0 else 'L';back=h>11;d=min(h,22-h)
            X0,M,C=[np.array(row0[d],float) for row0 in (edge,breast,clavicle)]
            if back:
                X0[2]+=[-94,-78,-37,-49,-65,-32,-33,-13,-27,-7,-12,0][d]
                X0[1]+=[31,40,36,50,20,38,18,29,6,10,7,0][d]
                M[1]+=[12,19,9,25,11,16,7,17,5,6,3,0][d]
                M[2]-=max(0,8-d)*6
                C[1]+=14*(1-d/11);C[2]-=max(0,7-d)*4
            p=[X0,mix(X0,M,.39),M,mix(M,C,.55),C][row].copy()
            amp=[1,.92,.77,.49,.22,0][row]
            fold=sin(1.76*j+.53*row)+.57*sin(2.65*j+.41*row)
            p[0]+=amp*7*sin(j*1.7+row*.47)*min(1,d*.4)
            p[1]+=amp*(fold*12+sin(j*.93)*6)*min(1,(11-d)*.5)
            p[2]+=amp*(10*fold+6*sin(j*1.17))
            if row==0:
                p[2]+=17*sin(8*j+2)+9*sin(17*j+.8)
                if j in (2,19,24,32,38,41):p[2]-=28
            if not back:
                p[2]+=max(0,1-row*.48)*[17,32,48,34,27,15,6,0,0,0,0,0][d]
                p[2]+=max(0,1-row*.53)*15*s*min(d/2,1)
            if back and d<=6:
                p[2]+=max(0,1-.57*row)*[12,18,22,9,24,12,2][d]
            if d<8:
                p[0]+=sin(d*pi/8)*[16,11,6,0,0][row]
            p[0]*=s;p[1]*=-1 if back else 1
            if d>=8 and row<3:
                U,line=limb(k,s)
                t=radians([0,27,58,90][d-8])
                q=p-line(0)
                dd=q@unit(line(315)-line(0))
                dd=mix(dd,[200,164,93][row],.32)
                if row==0:dd+=[-10,-8,2,0][d-8] if not back else [-12,4,6,12][d-8]
                r=[121,111,99][row]+7*fold+(4 if d==8 else 0)
                if d<11 and not back:
                    tuck=(1 if k=='L' else .55)*[1,.70,.29,0][row]
                    dd-=tuck*[42,47,14][d-8]
                    r-=tuck*[21,7,3][d-8]
                p=line(dd)+r*(U*sin(t)+(-1 if back else 1)*Y*cos(t))
            if not back and 4<=d<=7:
                lift=(1 if k=='L' else .53)*[1,.52,.20,0,0][row]
                p[2]+=lift*[21,48,62,49][d-4]
                p[1]-=lift*[0,6,9,10][d-4]
            if row==3:
                if k=="R":p[2]-=7*smooth((d-7)/4)
                p[1]*=.89
                p[2]-=28*(1-d/11)+9*smooth((d-7)/3)
            if row==4:
                t=d*pi/22
                l=cos(t)
                x=(165+42*sin(t)**7)*sin(t)**.95
                p=v(s*x,(-153 if back else 122)*l**.85,1500-(157 if back else 124)*l**2.2+5*sin(t)**6)
            if row==4 and k=="R":p[2]-=4*smooth((d-7)/4)
            if row==4 and k=="L":p[2]+=5*smooth((d-7)/4)
            if row==0 and j in (15,16,17,18):
                p[2]+=[31,55,44,20][j-15]
            if not back and 4<=d<8:
                p[1]+=[11,15,15,5][d-4]*[.89,1,.55,.18,0][row]
                if k=='L':
                    p[2]+=[8,23,31,16][d-4]*[1,.60,.11,0,0][row]
                if k=='R' and d in (6,7):
                    p[1]-=9
                    p[0]-=10 if d==6 else 2
            if d<9 and row==4:
                p[1]*=.86 if not back else 1.
            if j==22 and row==3:p[1]=-172;p[2]=1340
            if j==22 and row==4:p[1]=-179;p[2]=1349
            if j in (21,23) and row in (3,4):p[1]-=9
            if j in (34,35,36) and row in (1,2):p[1]-=5
            if j in (17,18,28,29) and row<=1:
                p[2]+=(25 if row==0 else 14)
            if j in (7,8) and row==2:
                p[1]+=[-18,8][j-7]
                p[0]+=[-9,3][j-7]
            if not back and d<=5:
                p[2]+=[20,31,37,12,4,1][d]*[1,.50,.04,0,0][row]
                p[1]-=[19,20,12,3,0,0][d]*[1,.64,.16,0,0][row]
            if j in (16,17,28,29) and row<2:
                p[0]+=s*[7,4][row]
                p[1]-=7
            if j in (16,17,28,29) and row==1:p[2]+=9
            if j in (2,3,4,5,6,7) and row<3:
                p[1]-=[8,13,12,8,6,3][j-2]*[1,.77,.35][row]
                p[2]+=[13,24,12,19,13,18][j-2]*[1,.57,.17][row]
            if j in (36,37) and row<3:
                p[2]+=7
                p[1]-=3
            aarm=[0,0,0,.01,.035,.14,.35,.72,.965,1,1,1][d]*[1,1,.96,.55,.07,.09][row]
            sh=[0,0,.04,.11,.21,.36,.58,.74,.81,.86,.91,.92][d]*[.04,.14,.38,.69,.58,.49][row]
            base=lerp('spine','chest',smooth((p[2]-1140)/180))
            if back:
                cape=(1-smooth((d-3)/5))*[.95,.86,.48,.21,.09,0][row]
                base=lerp('chest',lerp('cape1','cape2',.65*smooth((1220-p[2])/170)),cape)
            if d>=5:
                aarm*=[1,1,.85,.94,1][row]
                if d<=8 and back:
                    aarm=[.085,.21,.40,.73][d-5]*[1,.91,.70,.44,.08][row]
            if not back and d<=7:
                aarm*=[1,1,1,1,.74,.65,.69,.83][d]
            if d>=8 and row==3:aarm*=.70
            if j in (7,8):
                aarm*=[.84,.88,.82,1,1][row]
            if row==3 and not back: aarm*=.85
            if j in (35,36,37):aarm*=[1,.92,.78,.68,.64][row]
            w=lerp(lerp(base,'shoulder'+k,sh),'arm'+k,aarm)
            if back and 4<=d<=8 and row<=2:
                follow=[.31,.78,1,.55,.1][d-4]*[1,.85,.35][row]
                w=lerp(w,'arm'+k,follow*(.26 if k=='R' else .33))
            a.append(m.pt(p,w))
        hems.append(a)
    # Add irregular torn points, keeping both sides of each tear on the same edge.
    for j in range(n):
        i=(j+1)%n
        p,q=hems[0][j],hems[0][i]
        torn=j%5!=3
        frac=.50+.28*sin(j*76.5)
        if torn:
            b=mix(m.p[p],m.p[q],frac)
            above=mix(m.p[hems[1][j]],m.p[hems[1][i]],frac)
            dr=unit(b-above)
            mag=15+29*(.5+.5*sin(4.25*j+1.1))
            if j in (20,22,18,40,11,28):mag+=20
            if j in (7,8,9,34,35,36):mag*=.55
            if j in (4,17,23,31,39):mag=-22
            if j in (35,36,37):mag=-13
            if j in (2,5,6):mag=7
            if j in (15,16,17,27,28,29,38,39):mag=-20
            tip=m.pt(b+mag*dr+v(7*sin(j*3),5*cos(j*6),-4),lerp(m.w[p],m.w[q],frac))
        for key,start,other,y0,y1,rev in [(trim,11,under,.16,1,False),(top,11,hems[1],.081,.242,True)]:
            u=(j-start)%n/n
            uv=[(u,y0),(u+1/n,y0),(u+1/n,y1),(u,y1)]
            inds=[p,q,other[i],other[j]]
            if not torn:m.face(inds,uv,key,rev);continue
            uv.append((u+frac/n,y0-mag*(.0012 if key==top else .002)))
            inds.append(tip)
            for tri in [(0,4,3),(4,2,3),(4,1,2)]:m.face([inds[t] for t in tri],[uv[t] for t in tri],key,rev)
        # Short secondary tears on the longer spans. Both sides share the
        # inserted vertex, so the inside stays closed as the arm lifts.
        if torn:
            e0,e1=(p,tip) if frac>.50 else (tip,q)
        else:e0,e1=p,q
        length=np.linalg.norm(m.p[e0]-m.p[e1])
        if length<33 or j in (3,4,7,8,16,17,28,29,30,34,35,36,37,38,39,40):continue
        f=.35+.26*(.5+.5*cos(j*93.45))
        co=mix(m.p[e0],m.p[e1],f)
        direction=unit(co-m.p[hems[1][j]])
        dist=13+9*sin(j*4.78)**2
        mid=m.pt(co+direction*dist,lerp(m.w[e0],m.w[e1],f))
        for ix in range(len(m.f)-7,len(m.f)):
            if e0 not in m.f[ix] or e1 not in m.f[ix]:continue
            face=m.f[ix];uv=m.tex[ix]
            u0=face.index(e0);u1=face.index(e1)
            v0=mix(np.array(uv[u0]),np.array(uv[u1]),f)
            new=list(face);new[u0]=mid
            alt=list(uv);alt[u0]=v0
            face[u1]=mid;uv[u1]=v0
            m.face(new,alt,m.group[ix])
    rounded=[]
    for j in range(n):
        prev,mid,nxt=[hems[i][j] for i in (2,3,4)]
        rolled=m.pt(mix(m.p[mid],m.p[nxt],.37),lerp(m.w[mid],m.w[nxt],.37))
        m.p[mid]=mix(m.p[mid],m.p[prev],.32)
        m.w[mid]=lerp(m.w[mid],m.w[prev],.32)
        rounded.append(rolled)
    hems.insert(4,rounded)
    vs=[0,.242,.497,.64,.785,.898]
    for row in range(2,6):
        m.strip(top,hems[row-1],hems[row],vs[row-1],vs[row],True,11)
    # Mirrored cast-off to a denser, low-slung cowl with rolled folds.
    rings=[
        # radius, front, back, shoulder height, front drop, rear drop
        
        (151,145,192,1510,115,146),
        (170,162,227,1528,118,158),
        (165,167,242,1544,108,137),
        (143,130,196,1546,83,108),
        (154,159,229,1557,77,93),
        (143,155,223,1566,62,76),
        (120,119,163,1553,50,58),
        (95,88,107,1540,21,27),
        (73,72,76,1507,1,1)]
    vs=[0,.151,.28,.415,.555,.69,.79,.89,1]
    for i,(w,f,b,z,fd,bd) in enumerate(rings):
        a=[]
        for j,t in ring(28):
            u=sin(t);l=cos(t);k='R' if u>0 else 'L';h=abs(l)
            amp=[.81,1,1,.75,.88,.88,.61,.3,0][i]
            x=w*sins(t,.91)+amp*(7*sin(2*t+i*.39)+3*cos(4*t))
            y=(f if l>0 else b)*coss(t,.88)+amp*(7*cos(4*t+.41*i)+4*sin(2*t))
            zz=z-(fd if l>0 else bd)*h**(2.35 if l>0 else 1.92)
            zz+=amp*(9*sin(3*t+i*.53)+6*cos(5*t+i*.49)+12*l*u)-6*amp*u
            if i<8:
                zz+=max(-l,0)**3*[-7,-6,-2,6,11,19,31,22][i]
                zz+=max(l,0)**3*[0,0,0,0,1,4,12,14][i]
                zz-=amp*abs(u)**3*12
                x*=1+.075*amp*h
            if l>0 and i<3:y+=8*h
            if j==14 and i==0:y-=8;zz-=6
            if l<0 and i>4 and i<8:zz-=10*h**3
            weights=lerp('chest','shoulder'+k,[.26,.26,.26,.25,.23,.21,.13,.06,0][i]*abs(u)**3)
            if l>0:weights=lerp(weights,'neck',[.09,.11,.15,.20,.29,.36,.40,.46,0][i]*l**2)
            if l<0:weights=lerp(weights,'cape1',.29*amp*l*l)
            a.append(m.pt(v(x,y,zz),weights))
        if i:m.strip(hood,prev,a,vs[i-1],vs[i],True,7)
        else:
            # Bridge 44 mantle vertices to 28 at the neckline.
            remap=[round(28*j/44) for j in range(45)]
            for j in range(44):
                h=(j+11)%44;u=remap[j];v1=remap[j+1]
                face=[hems[-1][h],hems[-1][(h+1)%44],a[(v1+7)%28]]
                uv=[(j/44,.898),((j+1)/44,.898),(v1/28,1)]
                if v1!=u:face.append(a[(u+7)%28]);uv.append((u/28,1))
                m.face(face,uv,top,True)
        prev=a
