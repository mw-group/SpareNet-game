# Long glove. A continuous folded ribbon of satin through the wrist before it fans into the hand.
def satin(u,v):
    a=u+.018*wave(2*v+u)
    f=.855+.10*wave(a-.21)*np.tanh(12*(v-.36))+.053*wave(4*a+.26*v)+.029*wave(9*a+.63*v)
    c=col([248,223,184])*field(f)
    for j,t in enumerate([.106,.265,.42,.57,.655,.76]):
        d=v-t+.024*wave(2*u+.09*j)+.022*wave(u+1.7*j)
        c+=field((25*bump(d-.027,.026)-34*bump(d,.022))*(.62+.38*wave(2*u+.27*j)))
    c*=field(1-.24*bump(v-.36,.094)*np.clip(wave(u-.2),0,1))
    for t in [.027,.054]:
        c+=field(19*bump(v-t-.008,.007)-65*bump(v-t,.008))
    for i in range(4):c-=field(49*bump(u-.1*i,.014)*bump(v-1,.1))
    return mix(c,cream*.957,.7*bump(v-1,.05))
tile('satin',134,231,satin,.58)
tile('satintips',64,93,lambda u,v:mix(digits(u,v)*col([1,.96,.88]) + field(14*wave(3*u+.25*v)),cream*.955,.89*bump(v,.15)),.45)
M=Model('glove',400)
G=[]
for x,y,z,w,r,theta,skew in [(14,57,8,49,7,181,.32),(4,121,9,46,7,160,.12),(-4,138,29,42,8,46,.04),(-7,41,34,30,7,6,-.2),(-4,-9,17,37,8,10,.015),(0,-57,9,39,5.6,6,.095)]:
    def fabric(j):
        i=j if j<=8 else 18-j if 10<=j<=18 else 8.23 if j==9 else -.23
        f=(i-4)/4
        h=0 if j in (9,19) else r*(1-.43*f*f)*(1 if j<=8 else -1)
        a=theta*pi/180
        return (x+w*f,y+h*sin(a)+w*f*skew+6*f*f,z+h*cos(a)+1.2*sin(7*f+.03*y)+(.85 if j%2 else -.7)*(1 if j<9 else -.6))
    G.append(M.ring(fabric(j) for j in range(20)))
tile('cuffin',52,18,lambda u,v:cream*field(.65+.22*wave(v)))
M.disc(G[0],'cuffin')

for j,(a,b) in enumerate(zip(G,G[1:])):M.surface(a,b,'satin',j*.2,j*.2+.2,skip=[18,19] if j in (3,4) else [])
for i,base in enumerate(split(M,G[-1])):
    rows=[base]
    for t in [0.76,1.0]:
        y=-56-t*[76,86,79,62][i]
        x=-29.25+19.5*i+[-8,-4,0,6][i]*t
        def tip(j):
            a=pi*.75-j*pi/4
            return (x+(9.2 if t<1 else 6.15)*cos(a),y+(4*cos(a)**2 if t==1 else 0),6+(5 if t<1 else 3.77)*sin(a)+t*[1,0,1,2][i])
        rows.append(M.ring(tip(k) for k in range(8)))
    M.loft(rows,'satintips');M.disc(rows[-1],'satintips',rad=.12)
port=thumbport(G,3)
thumb=M.tube([(-56,-28,12),(-69,-82,7)],[(12,6.8),(7,4.6)],8,'satintips',ref=(0,0,1),offset=3)
port=nearest(M,thumb[0],port)
for k in thumb[0]:M.v[k][1]+=7
M.surface(port,thumb[0],'satintips',.01,.09);M.disc(thumb[-1],'satintips',rad=.12)
M.fit([0,280,0])

# Balmorals, with stitched and punched wing tips and painted cotton laces
def oxford(u,v):
    x=saw(u);a=abs(x)
    c=stop(v,[(0,[48,35,30]),(.032,[79,54,38]),(.075,[60,42,34]),(.098,[113,77,49]),(.13,[141,98,62]),(.148,[49,32,26]),(.16,[36,27,25]),(.24,[48,41,41]),(.36,[74,62,57]),(.44,[65,57,56]),(.58,[51,47,48]),(.68,[58,51,48]),(.728,[120,83,60]),(.75,[66,45,35]),(.78,[144,93,57]),(.85,[85,49,33]),(1,[48,33,29])])
    c+=field(((17*wave(u+.11)+8*wave(3*u-.33))*bump(v-.369,.22)+42*bump(x+.052,.033)*bump(v-.349,.064)+28*bump(x-.065,.044)*bump(v-.37,.09)+20*bump(a-.42,.018)*bump(v-.39,.19)))*col([1,.95,.88])
    c+=field(31*band(v-.123,.008)*band(saw(u*96),.27,.075))
    # Double row of broguing
    for line,mask in [(v-.455+.18*np.minimum(a/.21,1)-.042*wave(a*8.6),a<.239),
                      (v-.297-1.2*(a-.218)**2-.81*(a-.218),a>.204),
                      (a-.076-.025*wave(v*2),v>.51)]:
        if isinstance(mask,np.ndarray):mask=mask&(v<.71)
        c+=field((17*bump(line-.013,.009)-30*bump(line,.009))*mask)
        hole=np.hypot(saw(u*66+v*8)*.049,line-.029)
        c=mix(c,col([34,26,25]),band(hole,.008,.006)*mask)
    for d in [.53,.574,.618,.662]:
        r=np.hypot((a-.052)*1.4,v-d)
        c=mix(c,col([143,99,63]),band(r,.018,.005))
        c=mix(c,col([31,24,24]),band(r,.013,.005))
        line=v-d+.012*wave(x*6)-x*.05
        c*=field(1-.63*bump(line+.008,.018)*(a<.052))
        c=mix(c,stop(line,[(-.012,[52,36,28]),(.003,[141,105,74]),(.01,[63,42,34])]),band(line,.011,.006)*(a<.054))
    # Two loops and ends of a tied bow
    line=np.hypot((a-.056)/.051,(v-.68+a*.29)/.025)-1
    cut=band(v-.696+a*.9,.01,.005)*(a<.117)
    c*=field(1-.42*bump(line+.06,.6))
    c=mix(c,col([113,76,52])+field(29*bump(line-.18,.19)),np.maximum(band(line,.268,.15),cut))
    # Punched toe medallion
    for j in range(4):
        hole=np.hypot(a*1.98-.022*j,v-.37+.012*j)
        c=mix(c,col([30,24,24]),band(hole,.009,.005))
        c+=field(11*bump(hole-.012,.005))
    c+=field(16*bump(v-.709,.006)-26*bump(v-.725,.009))
    return c
tile('oxford',375,232,oxford,.74)
def insole(u,v):
    c=stipple(u,v,brown)*field(.6+.77*bump(u-.5,.28)*bump(v-.54,.32))
    x=u-.5;y=v-.493
    ray=np.arctan2(x,y)
    mask=(abs(ray)<1.22)&(np.hypot(x,y)<.25-.078*abs(ray))&(y>0)
    return mix(c,gold,mask*band(saw(ray/.38),.37,.1)*.85)
tile('innersole',77,104,insole)
M=Model('shoes',500)
edge=[(0,-150),(37,-140),(54,-104),(53,-48),(43,25),(45,101),(31,139),(0,150)]
rim=[(0,-21),(21,-12),(32,11),(36,43),(40,83),(39,114),(28,136),(0,142)]
for s in [-1,1]:
    R=[]
    for k in range(9):
        def shoept(i):
            j=min(i,14-i);a=1 if i<8 else -1
            x,y=edge[j];p,q=rim[j]
            arch=12 if j==4 else 3 if j==5 else 9 if j==0 else 4 if j==1 else 0
            delta=[0,0,.03,.08,.32,.68,1,1,1][k]
            x=(1-delta)*x+delta*p;y=(1-delta)*y+delta*q
            x*=[.94,1,.94,.93,.94,1,1,.76,.73][k]
            z=[arch,17+arch*.74,21+arch*.66,[46,44,42,41,48,55,57,58][j],[62,61,63,67,76,84,84,84][j],[89,85,80,86,94,105,108,107][j],[130,123,114,104,99,111,118,116][j],[118,114,104,94,91,100,108,106][j],42][k]
            if k>=7:y=61+(y-61)*(.8 if k==7 else .71)
            return (s*(61-.053*y)+a*x,y,z)
        R.append(M.ring(shoept(i) for i in range(14)))
    M.loft(R,'oxford',[0,.093,.161,.288,.439,.554,.703,.768,1])
    M.disc(R[0],'ink')
    M.disc(R[-1],'innersole')
M.fit([240,300,130])

# Moulded felt with a rolled bound brim and a pinched crown.
def felt(u,v):
    z=v*9;x=saw(u)
    c=stop(z,[(0,[62,46,41]),(.7,[83,57,45]),(1,[66,48,42]),(1.18,[108,95,85]),(2,[145,130,118]),(2.22,[81,65,59]),(2.68,[112,96,87]),(3,[197,181,161]),(3.17,[139,125,115]),(3.69,[132,119,108]),(4,[74,59,54]),(5,[90,72,62]),(5.12,[142,128,118]),(5.91,[158,146,138]),(6.64,[173,161,152]),(7.16,[183,171,161]),(8,[112,99,94]),(9,[137,126,119])])
    c*=field(1+.08*wave(u+.17)+.05*wave(3*u+.2)-.19*bump(abs(x)-.086,.036)*bump(z-6.3,1.1)-.09*bump(z-4,.18))
    d=z-4.47
    gros=col([66,49,43])*field(1+.15*wave(u+.1)+.13*wave(121*u)+.08*wave(3*u))+field(11*bump(d-.47,.06))
    q=saw(u-.235)
    flap=np.maximum(abs(q)*6,abs(d)*.97+abs(q)*.34)
    gros+=field(37*bump(flap-.43,.044)-38*bump(flap-.51,.05)+15*bump(q-.035,.025)+18*bump(abs(q)-.016,.003)-12*bump(q,.01))
    return mix(c*col([.93,.94,.965]),gros,band(d,.515,.044))
tile('felt',274,178,felt,1.33)
tile('crease',42,54,lambda u,v:col([123,115,113])+field(7*wave(.4*v+.4*u)-13*bump(u-.5,.285)),1.25)
M=Model('hat',300)
R=[]
for k,(rx,ry,h) in enumerate([(74,83,62),(91,97,8),(160,140,12),(160,140,20),(103,106,21),(100,105,55),(92,99,103),(82,91,129),(58,69,112),(28,51,100)]):
    def feltpt(i):
        t=polar(i,20 if k in [2,3] else 14);x=cos(t);y=sin(t)
        z=h
        if k in [2,3]:z+=17*x*x+10*y-5*x
        if k>3:z+=9*y+2*x
        if k>=6:z+=6*x*x-10*(1-x*x)*(y<0)
        if k==8:z-=6*x*x
        pinch=1-[0,0,0,0,0,.06,.26,.28,.43,.49][k]*max(0,-y)
        return (rx*x*pinch+2*y,ry*y,z)
    R.append(M.ring(feltpt(i) for i in range(20 if k in [2,3] else 14)))
for k,(a,b) in enumerate(zip(R,R[1:])):
    if len(a)==len(b):
        M.surface(a,b,'felt',k/9,(k+1)/9)
        continue
    # Match uneven loop counts at the hatband, keeping the brim smooth.
    i=j=0
    while i<len(a) or j<len(b):
        f=[a[i%len(a)],b[j%len(b)]]
        uv=[(i/len(a),k/9),(j/len(b),(k+1)/9)]
        if (i+.5)/len(a)<(j+.5)/len(b):
            i+=1;f.append(a[i%len(a)]);uv.append((i/len(a),k/9))
        else:
            j+=1;f.append(b[j%len(b)]);uv.append((j/len(b),(k+1)/9))
        M.face(f,'felt',uv)
M.disc(R[0],'ink');M.disc(R[-1],'crease')
M.fit([320,280,140])

def rubber(u,v):
    e=np.sin(pi*v)
    x=saw(u*3+.25)
    d=(abs(x)-.25)*e
    c=mix(col([179,64,52]),col([234,204,157]),band(x,.25))
    c+=field(-40*bump(d,.012)+16*bump(abs(d)-.024,.011))
    a=np.minimum(v,1-v)
    c=mix(c,col([206,159,101]),band(a,.103))
    c+=field(-63*bump(a-.104,.008)+34*bump(a-.096,.006)-23*bump(a-.079,.005))
    c*=field(.86+.16*np.sin(pi*v)*wave(u+.17)-.195*wave(v*.5)-.16*wave(u)*e)
    return c
tile('rubber',248,136,rubber,1.2)
M=Model('ball',200)
R=[]
for j in range(9):
    t=j*pi/8
    R.append(M.ring(circle(0,0,-100*cos(t),100*sin(t),100*sin(t),14)) if j not in (0,8) else [M.pt((0,0,-100*cos(t)))])
M.loft(R[1:-1],'rubber',np.arange(1,8)/8)
for j,r in [(0,1),(8,7)]:
    for i in range(14):M.face([R[j][0],R[r][i],R[r][(i+1)%14]],'rubber',[((i+.5)/14,j/8),(i/14,r/8),((i+1)/14,r/8)])
M.v=[A(Matrix.Rotation(.83,3,'X')@Matrix.Rotation(-.42,3,'Y'))@p for p in M.v]
M.fit([200]*3)
