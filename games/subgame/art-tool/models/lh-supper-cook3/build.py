# Coordinates in mm. Flow the quads directly between features and through the joints.
V=[];W=[];F=[];U=[];parts=[];name=''
def v(p,w='head'):
    i=len(V);V.append(Vector(p))
    if isinstance(w,str): w={w:1}
    W.append({k:a for k,a in w.items() if a>1e-6})
    return i
def mix(a,b,t):return {a:1-t,b:t}
def clamp(t):return max(0,min(1,t))
def step(a,b,x):
    u=clamp((x-a)/(b-a));return u*u*(3-2*u)
def face(indices,uv):
    assert len(indices)==len(uv)
    F.append(tuple(indices));U.append(uv);parts.append(name)
def xy(ids,fn):
    face(ids,[fn(i) for i in ids])
def grid(rows,us=None,vs=None,closed=True,skip=lambda i,j:False,custom=None):
    n=len(rows[0]);m=len(rows)
    if us is None:us=np.linspace(0,1,n+int(closed))
    if vs is None:vs=np.linspace(0,1,m)
    for j in range(m-1):
        for i in range(n+int(closed)-1):
            if skip(i,j):continue
            js=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
            ids=[rows[b][a%n] for a,b in js]
            if custom:xy(ids,custom)
            else:face(ids,[(us[a],vs[b]) for a,b in js])
def cap(row,uv=None,top=True):
    # curved ends finish at an n-gon pole
    if uv:xy(row,uv)
    else:
        face(row,[(i/len(row),1 if top else 0) for i in range(len(row))])
def rim(rows,i0,i1,j0,j1):
    n=len(rows[0])
    return [rows[j0][i%n] for i in range(i0,i1)]+[rows[j][i1%n] for j in range(j0,j1)]+[rows[j1][i%n] for i in range(i1,i0,-1)]+[rows[j][i0%n] for j in range(j1,j0,-1)]
def shift(r,k):return r[k:]+r[:k]
def angles(n):return [i*tau/n for i in range(n)]
def finish(rows,point,w,vs):
    grid(rows,vs=vs)
    pole=v(point,w);row=rows[-1];n=len(row)
    for i in range(n):
        face([row[i],row[(i+1)%n],pole],[(i/n,vs[-1]),((i+1)/n,vs[-1]),((i+.5)/n,1)])
def progress(tag):print(tag,len(V),sum(len(f)-2 for f in F))
# Plastron, neck and foundation of shoulders. The back opens into the shell.
name='vest'
body=[]
for j,(z,rx,yf,yb,cw) in enumerate([
 (145,172,-144,87,.03),(207,205,-202,113,.09),(280,202,-215,121,.48),
 (362,175,-200,115,.90),(407,175,-175,112,1),(461,158,-150,105,1),(481,130,-128,87,1)]):
    row=[]
    for i,a in enumerate(angles(24)):
        x=rx*sin(a);y=(yf+yb)/2-(yb-yf)*cos(a)/2
        za=z
        if j==0:
            za-=28*abs(cos(a))**2
            x*=.953+.05*abs(sin(a))
        # set an oval socket in the armhole
        t=min(i,24-i)
        armw=0
        if 4<=t<=8 and j>=3:
            if j==3: za+=26*(abs(t-6)/2)**2
            if j==6: za-=18*(abs(t-6)/2)**2
            x+=([0,10,15,10][j-3])*sin(a)
            armw=(.24,.23,.14,.14)[j-3]*[.80,.88,1,.88,.80][t-4]
        w=mix('hips','chest',cw)
        if armw:
            w['armR' if i<12 else 'armL']=armw;w['chest']-=armw
        if j==0:
            legw=.49*step(0,61,abs(x))
            w['hips']-=legw;w['legR' if i<12 else 'legL']=legw
        row.append(v((x,y,za),w))
    body.append(row)
grid([shift(r,12) for r in body],vs=[0,.19,.4,.62,.75,.9,1],skip=lambda i,j:i<3 or i>=21 or (j>=3 and (4<=i<8 or 16<=i<20)))
# limbs
for s,side in [(1,'R'),(-1,'L')]:
    A='arm'+side;B='fore'+side
    hole=rim(body,4,8,3,6) if s==1 else rim(body,16,20,3,6)
    if s<0:hole=shift(hole[::-1],-5)
    # start at inside of armpit and wind to the back of the sleeve
    hole=shift(hole,2)
    name='arm'+side
    rows=[hole]
    for cx,cy,cz,r,ry,tilt,wa,wb in [
        (190,-32,429,54,61,62,.49,0),(224,-33,402,54,55,47,.73,0),
        (257,-31,373,52,54,31,.84,.16),(268,-31,334,52,52,22,.49,.51),
        (280,-37,296,52,52,18,.14,.86),(295,-44,264,46,49,17,0,1),
        (304,-49,240,51,61,16,0,1),(310,-52,208,48,70,12,0,1)]:
        row=[]
        for a in angles(14):
            dx=-cos(a)*r
            wj=wa-(.141 if cx==190 else (.119 if cx==224 else (.06 if cx==257 else 0)))*step(.25,.91,cos(a+.50))
            row.append(v((s*(cx+dx*cos(radians(tilt))),cy+ry*sin(a),cz+dx*sin(radians(tilt))+5*sin(a)),{A:wj,B:wb,'chest':1-wj-wb}))
        rows.append(row)
    # adjust palm cross section to a soft rounded rectangle
    for i in [1,2,5,6,8,9,12,13]:
        V[rows[-1][i]].x+=s*(-3 if i in (1,2,12,13) else 3)
    # thumb emerges out of the forward-facing part of the palm
    grid([shift(r,3) for r in rows],vs=[0,.14,.3,.45,.59,.72,.82,.9,1],skip=lambda i,j:8<=i<10 and j>=6)
    # thumb socket i=11..13
    rootthumb=rim(rows,11,13,6,8)
    name='thumb'+side
    tr=[rootthumb]
    for x,y,z,r in [(278,-118,229,26),(269,-137,211,23),(263,-144,194,16)]:
        tr.append([v((s*(x-r*sin(a)*.86-r*cos(a)*.27),y+r*sin(a)*.49-r*cos(a)*.54,z+r*cos(a)*.81),B) for a in [t-pi*.25 for t in angles(8)]])
    finish(tr,(s*259,-143,185),B,[0,.39,.7,.89])
    # 3 separate fingers share webbing and a continuous palm.
    palm=rows[-1]
    m1=v((310*s,-22,200),B);m2=v((310*s,-77,198),B)
    fingers=[[palm[i] for i in [1,2,3,4,5,6]]+[m1],
             [palm[13],palm[0],palm[1],m1,palm[6],palm[7],palm[8],m2],
             [palm[8],palm[9],palm[10],palm[11],palm[12],palm[13],m2]]
    for k,(finger,x,y,z,st) in enumerate(zip(fingers,[353,323,296],[2,-55,-110],[146,129,141],[.6,.17,-.23])):
        name='digit'+side+str(k)
        fr=[finger]
        for h,rad in ((.26,1),(.67,.89),(.9,.59)):
            row=[]
            for i in finger:
                dx,dy=V[i].x*s-310,V[i].y-(-4,-50,-96)[k]
                a=atan2(dy,dx)
                u=cos(a)*rad;w=sin(a)*rad
                bx=310+(x-310)*h+4*sin(pi*h)
                by=(-4,-50,-96)[k]+(y-(-4,-50,-96)[k])*h
                row.append(v((s*(bx+u*(35-13*h)),by+w*(18.5 if k!=1 else 21),210+(z-210)*h+u*st*23+w*(1-k)*4),B))
            fr.append(row)
        finish(fr,(x*s,y,z),B,[0,.28,.64,.88])
progress('arms')
# Legs joined through a short crotch seam
crotch=[v((0,y,z),'hips') for y,z in [(37,96),(-42,91),(-115,97)]]
for s,side in [(1,'R'),(-1,'L')]:
    L='leg'+side
    name='boot'+side
    foot=[[body[0][(i*s)%24] for i in range(13)]+crotch]
    for z,cx,y0,rx,ry,t in [(105,103,-27,83,92,.56),(76,108,-28,73,83,.68),(56,109,-39,76,104,.8),(40,110,-47,80,118,.9),(21,110,-47,81,120,.97),(7,110,-45,74,113,1),(0,110,-44,56,98,1)]:
        row=[]
        for i,a in enumerate(angles(16)):
            # inner quadrants need to meet half of the body ring
            a-=(1-t)**1.65*2.65
            widen=1+.09*cos(a) if z<80 else 1
            toe=step(80,45,z)*step(-.15,.8,cos(a))
            x=cx+sin(a)*rx*widen+cos(a)*10
            y=y0-ry*cos(a)+toe*(-11 if i%2==0 else 8)-19*step(0,1,-cos(a))
            row.append(v((s*x,y,z+(toe*9 if z>18 and i%2==0 else 0)),mix('hips',L,t*(1-.225*step(20,80,z)))))
        foot.append(row)
    grid([shift(r,8) for r in foot],vs=[0,.22,.4,.56,.7,.83,.93,1])
    name='sole'+side
    cap(foot[-1],lambda i:((s*V[i].x-36)/148,(V[i].y+159)/230))
progress('feet')
# The shell is a continuous transition off the back. Local radial coordinate
# shrinks into the saddle ring, rolls over the amber lip and across 7 shields.
base=shift(rim(body,9,15,0,6),15) # top center, going right
name='binding'
shell=[base]
def sw(z):return mix('hips','chest',.48+.52*step(48,315,z))
def shellpoint(a,r,y):
    z=285+245*r*cos(a)+step(.80,1,-cos(a))*step(.97,.904,r)*38
    x=267*r*sin(a)
    w=sw(z)
    if y<130 and z<183:
        amt=step(175,67,z)*.12*step(30,110,abs(x))*step(130,123,y)
        w['hips']-=amt;w['legR' if x>0 else 'legL']=amt
    return v((x,y-7*r*cos(a)+step(-.35,-.8,cos(a))*(9+25*step(190,124,y)),z),w)
for j,(r,y) in enumerate([(.84,123),(.964,126),(1,138),(1.008,154),(.992,169),(.948,176),(.904,176)]):
    shell.append([shellpoint(a,r,y) for a in angles(24)])
grid([r for r in shell],vs=[0,.384,.562,.64,.74,.82,.915,1],skip=lambda i,j:11<=i<13 and 4<=j<7)
# tiny tail breaks through the bottom of the bevel
name='tail'
tail=[rim(shell,11,13,4,7)]
for x,z,ry,r,w in [(0,64,234,25,.22),(0,62,253,23,.53),(0,72,268,19,.83),(0,92,290,13,1)]:
    tail.append([v((x+r*cos(-a-.94248),ry-6*sin(-a-.94248),z+r*.86*sin(-a-.94248)),mix('hips','tail',w)) for a in angles(10)])
finish(tail,(0,302,106),'tail',[0,.32,.64,.84,.94])
name='carapace'
def shelluv(i):return (.5+V[i].x/488,.5+(V[i].z-285)/448)
def dome(x,z,d):
    y=177+123*sqrt(max(0,1-(x*x+z*z)/.823))+.30*d
    return v((267*x,y-7*z,285+245*z),sw(285+245*z))
def circum(n,r):return [dome(r*sin(a),r*cos(a),0) for a in angles(n)]
center=[dome((.393 if i%2 else .343)*sin(a),(.393 if i%2 else .343)*cos(a),0) for i,a in enumerate(angles(12))]
bridges=[dome(.64*sin(a),.64*cos(a),6) for a in angles(12)]
def panel(ring,cx,cz,central=False):
    rings=[ring]
    for r,d in ((.888,10),(.70,19)) if central else ((.84,7),(.60,13)):
        rings.append([dome(cx*(1-r)+V[i].x/267*r,cz*(1-r)+(V[i].z-285)/245*r,d) for i in ring])
    grid(rings,custom=shelluv)
    mid=dome(cx,cz,24)
    for i,a in enumerate(rings[-1]):xy([rings[-1][i-1],a,mid],shelluv)
panel(center,0,0,True)
for i in range(6):
    ax=tau*i/6
    ring=[center[(2*i+j)%12] for j in [-1,0,1]]+[bridges[(2*i+1)%12]]+[shell[-1][(4*i+j)%24] for j in range(2,-3,-1)]+[bridges[(2*i-1)%12]]
    panel(ring,.622*sin(ax),.622*cos(ax))
progress('shell')
# neckerchief - raised rolls and rounded piping
name='scarf'
wrap=[body[-1]]
for j,(rx,ry,z) in enumerate([(138,129,492),(166,143,500),(181,154,513),(171,148,525),(177,155,538),(167,144,549),(127,117,554)]):
    row=[]
    for i,a in enumerate(angles(24)):
        amp=cos(a-.16)
        dz=(8*sin(3*a+j*.27)+5*cos(2*a)-20*max(0,amp)**12+6*sin(2*a+.3))*sin((j+1)*pi/9)
        row.append(v((rx*sin(a),-23-ry*cos(a)-max(0,-cos(a))**4*34,z+dz),mix('chest','head',(.035,.06,.115,.20,.33,.49,.61)[j])))
    wrap.append(row)
grid([shift(r,12) for r in wrap],vs=[0,.13,.31,.46,.57,.68,.85,1],skip=lambda i,j:12<=i<14 and 2<=j<6)
# knotted square, then a turned and folded leaf-shaped corner
name='knot'
knot=[rim(wrap,0,2,2,6)]
for x,y,z,rx,rz in [(40,-187,508,50,46),(43,-211,506,47,43),(48,-222,505,32,31)]:
    knot.append([v((x+rx*sin(a-.52),y,z-rz*cos(a-.52)),'chest') for a in angles(12)])
grid(knot,vs=[0,.39,.7,1],skip=lambda i,j:1<=i<4 and j>=1)
name='knotface'
cap(knot[-1],lambda i:((V[i].x-11)/74,(V[i].z-462)/74))
name='tie'
tie=[rim(knot,1,4,1,3)]
for x,y,z,r,d,tilt in [(74,-209,472,24,19,.86),(93,-204,452,36,22,.82),(111,-195,424,42,20,.67),(123,-183,394,36,17,.48),(136,-168,369,24,14,.61),(146,-151,354,12,9,.74)]:
    row=[]
    for a in angles(10):
        b=a-1.0;u=r*sin(b)
        row.append(v((x+u*cos(tilt),y+d*cos(b)+u*.41+3*sin(b*3),z+u*sin(tilt)),'chest'))
    tie.append(row)
finish(tie,(161,-137,339),'chest',[0,.155,.36,.56,.74,.88,.96])
progress('silk')
def adapt(L,R,uv1,uv2):
    n=len(L);m=len(R);i=j=0
    while i<n or j<m:
        lo=(i+1)*m;hi=(j+1)*n
        f=[L[i%n]];uv=[uv1(i)]
        if lo<=hi:
            i+=1;f.append(L[i%n]);uv.append(uv1(i))
        if hi<=lo:
            f.append(R[(j+1)%m]);uv.append(uv2(j+1))
        f.append(R[j%m]);uv.append(uv2(j));j+=int(hi<=lo)
        face(f,uv)
# Head volume, reshape near the hat seating plane
normal=Vector((.173,.327,.929)).normalized()
basisX=Vector((normal.z,0,-normal.x)).normalized()
basisY=normal.cross(basisX)
origin=Vector((27,68,914))
def hatp(x,y,z):return origin+basisX*x+basisY*y+normal*z
head=[]
AA=[0,.111,.223,.34,.46,.59,.73,.89,1.075,1.30,pi/2]+[pi/2+k*pi/16 for k in range(1,9)]
for j,(z,rx,yf,yb) in enumerate([(565,142,-166,115),(578,173,-212,145),(606,204,-232,166),(632,222,-232,182),(666,239,-236,196),(703,246,-238,206),(739,251,-229,212),(779,249,-217,213),(819,243,-199,208),(851,231,-183,198),(888,211,-155,183),(923,186,-124,158),(955,157,-88,143)]):
    row=[]
    for i in range(36):
        a=AA[min(i,36-i)]*(1 if i<=18 else -1)
        x=rx*sin(a);y=(yb+yf)/2-(yb-yf)/2*cos(a)
        if min(i,36-i)==4 and 1<=j<=4:x+=copysign([0,16,15,11,8][j],x)
        if j<6:y-=16*exp(-((abs(x)-169)/47)**2-((z-693)/56)**2)*max(0,cos(a))
        if j==5:
            y-=36*exp(-(x/84)**2)*max(0,cos(a))
        if j==6:y-=11*exp(-(x/48)**2)*max(0,cos(a))
        p=Vector((x,y,z))
        # compress high back and blend into oblique crown, without folding the silhouette
        if j>=6:
            tgt=hatp(sin(a)*152,-cos(a)*149,0)
            amount=(j-6)/7
            p.z+=(tgt.z-982)*amount**1.85+14*step(7,9,j)*step(12,9,j)
            p.y+=max(0,-cos(a))*amount**2*(tgt.y-218)
            p.x+=amount**2*17
        row.append(v(p,mix('chest','head',[.71,.84,.97,1][min(3,j)])))
    head.append(row)
seat=[v(hatp(153*sin(a),-147*cos(a),0)) for a in angles(36)]
head.append(seat)
name='chin'
adapt(shift(wrap[-1],12),shift(head[0],18),lambda i:(i/24,0),lambda j:(j/36,1))
name='face'
def faceuv(i):
    x,y,z=V[i]
    u=x*(1+.23*step(-164,0,y))
    return ((u+339)/678,(z-554)/335)
def frontskip(i,j):
    return (j>=1 and j<5 and 6<=i<14) or (j>=5 and j<9 and (3<=i<9 or 11<=i<17))
grid([shift(r,-10)[:21] for r in head[:10]],closed=False,custom=faceuv,skip=frontskip)
name='nape'
grid([r[10:27] for r in head[:10]],closed=False,vs=[0,.084,.18,.28,.4,.54,.66,.78,.90,1])
name='brow'
grid([shift(r,18) for r in head[9:]],vs=[0,.265,.50,.745,1],skip=lambda i,j:16<=i<20 and 1<=j<3)
name='face'
# eye socket, lid and domed cornea
for s in [-1,1]:
    socket=rim(head,1,7,5,9) if s>0 else rim(head,-7,-1,5,9)
    rings=[socket]
    for r,d in [(1.12,1),(.947,8),(.76,20)]:
        row=[]
        for k,i in enumerate(socket):
            # distribute by angle on the orbit
            t=(k-3)*pi/10
            z=776-r*cos(t)*63
            x=107*s+r*sin(t)*54-s*3*r*cos(t)
            y=-221+.00159*x*x+.315*(z-779)+.00135*(z-779)**2-d
            row.append(v((x,y,z)))
        rings.append(row)
    grid(rings,custom=faceuv)
    pupil=v((107*s,-235,776))
    for k,i in enumerate(row):xy([row[k-1],i,pupil],faceuv)
# smile. radiating loops around the opening, lower lip and beak
lip=rim(head,-4,4,1,5)
def pout(a,b,c,d,depth):
    pts=[]
    for i in range(9):
        t=(i-4)/4;pts.append((a*t,b+(c-b)*t*t*.56,depth[0]+(depth[1]-depth[0])*t*t))
    for i in range(1,4):
        t=i/4;pts.append((a*(1+.032*sin(t*pi)),b+(c-b)*(.56+.44*t),depth[1]-2*sin(t*pi)))
    for i in range(9):
        t=(4-i)/4;pts.append((a*t,d+(c-d)*t*t,depth[2]+(depth[1]-depth[2])*t*t))
    for i in range(1,4):pts.append((-pts[12-i][0],*pts[12-i][1:]))
    return [v((x,y,z)) for x,z,y in pts]
liprows=[lip,pout(89,585,681,682,[-234,-229,-282]),pout(74,593,667,663,[-244,-235,-274]),pout(64,604,657,650,[-236,-231,-255])]
grid(liprows,custom=faceuv)
mid=v((0,-222,623))
for i,p in enumerate(liprows[-1]):xy([liprows[-1][i-1],p,mid],faceuv)
progress('head')
# Forelock, hand-shaped crest curling over the brow
name='curl'
curl=[rim(head, -2,2,10,12)]
for x,y,z,r,d,theta in [(-11,-147,946,43,24,-.37),(-10,-171,950,49,29,.05),(4,-190,938,49,27,.69),(20,-203,917,39,26,1.26),(26,-209,892,24,20,1.58),(21,-211,875,13,13,1.78)]:
    row=[]
    for a in angles(12):
        t=a-pi/3
        q=r*sin(t)*(1-.12*cos(3*t))
        row.append(v((x+q,y+d*cos(t)*sin(theta)+q*.10,z-d*cos(t)*cos(theta)+q*.13)))
    curl.append(row)
finish(curl,(14,-213,865),'head',[0,.16,.32,.5,.69,.84,.94])
# Fluted sailor cap
name='cap'
hrows=[seat]
for j,(r,z,pleat) in enumerate([(168,13,0),(165,43,0),(184,44,1),(208,54,4),(222,78,8),(220,108,10),(199,130,9),(139,150,7),(51,162,3)]):
    row=[]
    for i,a in enumerate(angles(36)):
        t=a+z*.0008
        g=cos(9*a+.15*sin(3*a))
        rr=r+pleat*g+pleat*.59*sin(3*a+1.2)
        row.append(v(hatp(rr*sin(t),-rr*.965*cos(t),z+g*pleat*(.63 if j>=7 else -.37))))
    hrows.append(row)
grid([shift(r,18) for r in hrows],vs=np.array([0,18,51,71,98,126,159,190,252,340])/340)
name='pom'
ball=[[v(hatp(r*sin(a),-r*cos(a),z)) for a in angles(12)] for r,z in [(38,163),(57,189),(56,218),(34,240)]]
name='pombase'
adapt(hrows[-1],ball[0],lambda i:(i/36,0),lambda j:(j/12,1))
name='pom'
finish(ball,hatp(0,0,250),'head',[0,.27,.58,.82])
progress('cap')
exec(open('finish.py').read())
