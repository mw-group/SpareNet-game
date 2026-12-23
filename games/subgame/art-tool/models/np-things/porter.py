def lamp(u,v):
    z=v*19
    data=[(0,[78,46,32]),(.23,[139,82,44]),(.51,[210,150,78]),(.86,[242,182,98]),(1.25,[165,105,53]),(1.82,[186,127,63]),(2.04,[105,59,32]),(2.18,[235,172,91]),(2.44,[155,95,53]),(2.9,[163,100,51]),(3.35,[193,130,69]),(3.75,[178,109,54]),(4,[239,179,99]),(4.35,[188,127,66]),(4.85,[123,70,35]),(5,[88,53,35]),(5.42,[153,96,45]),(5.75,[101,57,31]),(6,[225,160,76]),(6.41,[241,182,89]),(6.82,[93,46,24]),(7,umber),
          (11,umber),(11.3,[206,132,55]),(11.6,[109,58,35]),(12,[76,46,31]),(12.34,[139,87,47]),(12.91,[86,45,26]),(13,[242,179,91]),(13.4,[194,133,69]),(14,[128,79,46]),(14.1,[174,111,59]),(14.82,[84,45,27]),(15,[62,39,30]),(15.9,[112,73,47]),(16,[227,162,78]),(16.22,[163,98,45]),(16.8,[229,170,95]),(17,[96,60,36]),(17.35,[211,146,75]),(17.74,[187,120,57]),(18,[154,91,37]),(18.3,[221,158,73]),(19,[244,189,107])]
    a=u+.006*wave(v*3+u)
    s=.94+.12*wave(a+.11)+.095*wave(a*3+.31)+.13*wave(a*5-.4)+.08*wave(a*7+.45)
    c=stop(z,data)*field(s)
    c+=field(16*bump(saw(6*a+.1),.065))*col([1,1.36,1.2])
    c*=field(1-.32*bump(saw(2*u-.5),.088)*(bump(z-4.4,1.2)+bump(z-13.3,1.2)))
    # Vent slots, scalloped lips and a knurled fuel cap
    r=np.hypot(3.9*saw(18*u),np.maximum(0,abs(z-14.48)-.195)*5.7)
    c=mix(c,hi,band(r-.93,.17,.18))
    c=mix(c,umber*.69,band(r,.99,.14))
    c=mix(c,mix(umber,hi,bump(z-14.16,.34)),band(r,.65,.18))
    x=saw(u)*35;y=(z-4.47)*2.24
    r=np.hypot(x,y)
    c*=field(1-.6*bump(r-.86,.55))
    c=mix(c,stop(r,[(0,gold),(.6,hi),(.68,umber),(.79,hi),(.92,gold),(1,umber)])*field(.99+.18*y+.12*wave(20*np.arctan2(y,x)/TAU)*band(r-.86,.15)),band(r,1,.06))
    # Warm rubbed arrises and broad patches of oxide
    patina=bump(wave(5*u+v*3+.18*wave(u-4*v))+.76*wave(7*v+u*4)-1.4,.29)
    c=mix(c,col([99,94,60]),.15*patina*(z<5))
    return c
def globe(u,v):
    d=v
    c=stop(d,[(0,[152,74,25]),(.045,[241,149,44]),(.19,[253,187,77]),(.38,[251,175,75]),(.72,[205,120,41]),(.89,[189,111,44]),(1,[121,73,37])])
    x=saw(u*2)
    c=mix(c,col([255,242,173]),bump(x,.18)*bump(d-.34,.307))
    c=mix(c,col([255,249,189]),bump(x-.014*np.sin(12*d),.045)*bump(d-.31,.29))
    c+=field((bump(x+.248,.038)+bump(x-.29,.05))*bump(d-.62,.32)*48+10*wave(4*u-.1)+8*wave(9*u+.16*v))
    c*=field(1-.18*bump(abs(x)-.49,.065))
    for j in [1,-1]:
        line=.34+j*.31*np.sin(x*pi)
        dy=d-line
        c*=field(1-.23*bump(dy+.025,.063))
        c=mix(c,stop(dy,[(-.03,umber),(-.006,[129,61,22]),(.009,hi),(.024,gold)]),band(dy,.026,.011))
    return c
def handle(u,v):
    x=abs(v-.5)
    grain=wave(15*u+.36*wave(2*v+u)+v)*7+wave(31*u+wave(3*v-u))*5
    wood=stop(x,[(0,[140,78,46]),(.125,[107,57,36]),(.14,[60,35,21]),(.148,[183,115,66]),(.16,[104,58,37]),(.17,umber)])*field(.93+.26*wave(u-.24)+.04*wave(3*u))+field(grain)
    return mix(trim(u,v,gold),wood,band(x,.169))
tile('tank',324,230,lamp,1.24)
tile('chimney',242,119,globe,.75)
tile('grip',63,172,handle)
tile('brace',72,161,lambda u,v:metal(u+.01*wave(v),v)*field(.75+.32*np.sin(pi*v)-.25*bump(v-.81,.08)+.28*bump(v-.85,.02)))
M=Model('lantern',900)
prof=[(0,79),(6,85),(16,83),(35,78),(48,74),(63,41),(70,46),(77,41),(95,55),(123,57),(151,49),(163,39),(172,38),(177,51),(188,39),(215,38),(220,50),(228,39),(239,30),(249,16)]
R=[M.ring(circle(0,0,z-340,r,r,14)) for z,r in prof]
for k,(a,b) in enumerate(zip(R,R[1:])):
    M.part=int(7<=k<11)
    if M.part:M.surface(a,b,'chimney',(k-7)/4,(k-6)/4)
    else:M.surface(a,b,'tank',k/19,(k+1)/19,skip=[3,10] if k in (3,4,12,13) else [])
M.disc(R[0],'warm');M.disc(R[-1],'brass')
for s,i in [(1,3),(-1,10)]:
    def port(k):
        a,b,c=R[k:k+3];p,q=(i,i+1) if s==1 else (i+1,i)
        return [a[p],a[q],b[q],c[q],c[p],b[p]]
    tube=[port(3)]
    for x,z,r,theta in [(70,62,12,42),(75,80,11,89),(70,129,10,96),(65,174,11,98),(58,184,11,150)]:
        theta*=pi/180
        tube.append(M.ring((s*(x-r*sin(theta)*sin(polar(j-.5,6))),r*1.09*cos(polar(j-.5,6)),z-340+r*cos(theta)*sin(polar(j-.5,6))) for j in range(6)))
    g=port(12)[::-1];tube.append(g[1:]+g[:1])
    for k,(a,b) in enumerate(zip(tube,tube[1:])): M.surface(a,b,'brace',k/6,(k+1)/6,skip=[0] if k==3 else [])
    if s==1:start=[tube[3][0],tube[3][1],tube[4][1],tube[4][0]]
    else:end=[tube[3][0],tube[3][1],tube[4][1],tube[4][0]]
# Bail meets both rails through real ports. Two hexagonal ferrules and a turned walnut grip.
path=[(82,166,7),(81,182,4),(79,241,4),(72,288,4),(61,318,4.5),(54,326,7),(49,326,13.5),(42,326,11.8),(0,326,15.3)]
path=path+[(-x,z,r) for x,z,r in path[-2::-1]]
bail=M.tube([(x,0,z-341.3) for x,z,r in path],[r for x,z,r in path],6,'grip',v=[0,.05,.13,.21,.28,.32,.338,.36,.5,.64,.662,.68,.72,.79,.87,.95,1])
def adapt(port,ring):
    # Pick the correspondence at the four corners of a hexagonal section
    def seq(t,i):return t[i:]+t[:i]
    best=None
    for row in [ring,ring[::-1]]:
        for i in range(6):
            b=seq(row,i)
            e=sum(np.linalg.norm(M.v[x]-M.v[b[j]]) for x,j in zip(port,[0,2,3,5]))
            if best is None or e<best[0]:best=(e,b)
    a,b,c,d=port;p,q,r,s,t,u=best[1]
    for f in [[a,p,q],[a,q,b],[b,q,r],[b,r,s,c],[c,s,t],[c,t,d],[d,t,u],[d,u,p,a]]:M.disc(f,'brass')
adapt(start,bail[0]);adapt(end,bail[-1])
low,high=M.bounds()
M.v=list((M.v-A([0,0,high[2]]))*([170,170,340]/(high-low)))

# Tailoring. The same edge layout opens into four independently jointed digits.
def sleeve(u,v):
    w=saw(u-.45)
    weave=wave(77*u+11*v)*2.6+wave(80*u-15*v)*2.2
    c=stop(v,[(0,[59,65,47]),(.24,[78,87,59]),(.32,[68,73,46]),(.39,[47,51,35]),(.42,[64,67,43]),(.49,[103,112,68]),(.62,[85,93,55]),(.87,[74,81,49]),(.94,[53,54,36]),(1,[31,32,24])])
    c=c*field(.9+.28*wave(u-.2)+.07*wave(u*4+.65*v)+.06*wave(7*u-.31*v))+field(weave)
    for p,width in [(.494,.031),(.55,.009),(.859,.009),(.897,.019)]:
        d=v-p+.014*wave(u-.2)
        c*=field(1-.36*bump(d,width*1.5))
        c=mix(c,metal(u,v)*field(1.16+.09*wave(75*u+6*v)+d*.9),band(d,width))
    # Turn-back seam, button, shank and little stamped star
    c*=field(1-.5*bump(w,.007)+.24*bump(w+.009,.006))
    x=(w-.051)*19;y=(v-.693)*6;r=np.hypot(x,y)
    c*=field(1-.65*bump(np.hypot(x,y+.28),1.1))
    c=mix(c,stop(r,[(0,hi),(.52,gold),(.66,umber),(.8,hi),(.92,gold),(1,umber)])*field(1.05+.24*x+.04*wave(5*atan(y,x))),band(r,1,.075))
    fan=np.arctan2(x,y+.25)
    c+=field(48*(abs(fan)<1.15)*band(saw(fan/.38),.35,.15)*(np.hypot(x,y+.25)<.7))
    return c
atan=lambda y,x: np.arctan2(y,x)/TAU
tile('coat',248,179,sleeve)
ivory=col([236,222,201])
def palmtex(u,v):
    c=ivory*field(.865+.13*wave(u-.2)-.23*bump(v,.105)+.012*wave(5*u+v))
    for i in [-1,0,1]:
        line=u-.2-i*(.078-.029*v)
        c*=field(1+(.075*bump(line+.012,.01)-.125*bump(line,.008))*bump(v-.48,.36))
    for j in range(4):
        c+=field(12*bump(u-.05-j*.1,.04)*bump(v-.88,.15))
        c-=field(25*bump(u-.1*j,.018)*bump(v-1,.18))
    c-=field(22*bump(v-.17-.035*wave(u*4),.019))
    return c
tile('palm',160,96,palmtex,.6)
def digits(u,v):
    c=ivory*field(.814+.17*wave(u-.125)+.026*wave(u*2-.3)-.07*wave(v+.18))
    c-=field(43*bump(saw(u-.36),.058)+36*bump(saw(u-.88),.053))
    for t in [.32,.63]:
        d=v-t+.018*wave(2*u+.1)
        c+=field((10*bump(d-.038,.032)-32*bump(d,.024))*(.69-.3*wave(u)))
    c+=field(16*bump(v-.095,.19)*bump(u-.12,.125))
    return c
tile('digit',82,120,digits,.55)
def split(M,ring):
    mid=[ring[-1]]+[M.pt((M.v[ring[k]]+M.v[ring[18-k]])/2) for k in [2,4,6]]+[ring[9]]
    return [[ring[2*i],ring[2*i+1],ring[2*i+2],mid[i+1],ring[16-i*2],ring[17-i*2],ring[18-2*i],mid[i]] for i in range(4)]
def nearest(M,a,b):
    assert len(a)==len(b)
    choices=[c[k:]+c[:k] for c in (b,b[::-1]) for k in range(len(b))]
    return min(choices,key=lambda row:sum(np.linalg.norm(M.v[m]-M.v[n]) for m,n in zip(row,a)))
def thumbport(R,k,left=True):
    l,b,h=(18,19,0) if left else (8,9,10)
    a,c,d=R[k:k+3]
    return [a[l],a[b],a[h],c[h],d[h],d[b],d[l],c[l]]
M=Model('hand',1100)
# Rings perpendicular to the forearm, then to the metacarpals
R=[]
for x,y,z,w,r,theta in [(56,250,-143,57,58,36),(21,123,-54,45,46,36),(19,114,-47,46,47,36),(18,111,-44,51,52,36),(9,80,-24,55,55,32),(8,73,-20,57,57,30),(8,72,-19,48,48,30),(7,77,-22,35,34,30)]:
    def sleevept(j):
        a=(j-4)*TAU/20
        return (x+w*sin(a),y+r*cos(a)*sin(theta*pi/180),z+r*cos(a)*cos(theta*pi/180))
    R.append(M.ring(sleevept(j) for j in range(20)))
M.loft(R,'coat',[0,.36,.415,.46,.83,.91,.96,1])
M.disc(R[0],'green')
P=[R[-1]]
for x,y,z,w,r,th,shape in [(5,65,-14,30,27,27,1),(1,48,-6,35,28,20,.83),(-1,34,3,42,24,26,.68),(0,21,10,44,16,30,.66),(1,6,14,44,10,10,.48),(1,-8,13,43,10,-15,.4)]:
    def knuckle(j):
        i=j if j<=8 else 18-j if j>=10 and j<=18 else 8.33 if j==9 else -.33
        l=(i-4)/4
        if j in (9,19):q=0
        else:q=(1 if j<9 else -1)*((1-l*l*.76)**shape)
        dx=w*l
        dz=q*r
        if y<=6:
            dz=q*(r+(.9 if j%2 else -1.1))
            if 0<=j<=8:dz-=1.9*l*l
        return (x+dx,y+sin(th*pi/180)*dz+(l*l*3 if y<=21 else 0),z+cos(th*pi/180)*dz-l*2.2)
    P.append(M.ring(knuckle(i) for i in range(20)))
for i,(a,b) in enumerate(zip(P,P[1:])):M.surface(a,b,'palm',i/6,(i+1)/6,skip=[18,19] if i in (2,3) else [])
for i,base in enumerate(split(M,P[-1])):
    rows=[base];sc=[1,1.05,.98,.88][i]
    for j,(y,z,th,r) in enumerate([(-19,7,-45,10.9),(-25,-4,-69,10),(-26,-19,-100,9.7),(-21,-32,-134,9.4),(-10,-39,-157,8.8),(6,-35,-204,6.6)]):
        l=(i-1.5)/1.5
        a=th*pi/180
        cx=-32+22*i+j*.48
        y=y*(.99+.02*sc)+(1.8 if i==3 else 0)
        z=z-(sc-1)*20-1.5*l
        rows.append(M.ring((cx-(10.8 if i!=3 else 9.6)*cos(polar(k,8)-pi)*(r/10.9)**.5,y+sin(a)*r*sin(polar(k,8)-pi),z+cos(a)*r*sin(polar(k,8)-pi)) for k in range(8)))
    # roll cross sections so edge 1 is dorsal
    rows=[base]+[row[-1:]+row[:-1] for row in rows[1:]]
    M.loft(rows,'digit');M.disc(rows[-1],"digit",rad=.13)
port=thumbport(P,2)
thumb=M.tube([(-50,28,-8),(-52,25,-25),(-49,11,-37),(-50,-5,-41),(-49,-19,-39),(-47,-29,-32)],[12.5,11.4,10.6,10.5,9,6.8],8,'digit',ref=(1,0,0))
M.surface(nearest(M,thumb[0],port),thumb[0],'palm',.3,.6)
M.disc(thumb[-1],"digit",rad=.13)
