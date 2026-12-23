# Red lacquer, brass coach lines and rubbed black stove enamel.
stamp('wheel',116,116,(428,818,825,1230),(.97,1,1))
stamp('fan',139,79,(843,429,1244,793),(.998,1.08,1.09))
def cab(u,v):
    d=np.minimum.reduce([u,1-u,v,1-v])
    c=stipple(u,v,rose)*field(.87+.21*wave(u+.16)+.12*v-.37*bump(v-1,.13))
    c=mix(c,gold,band(d-.058,.015))
    c=mix(c,hi,band(v-.47,.012))
    x=(u-.5)*2.71;y=(v-.697)*5.92
    r=np.maximum(abs(x),abs(y))+.3*np.maximum(0,np.minimum(abs(x),abs(y))-.77)
    c=mix(c,metal(u*.46+.13,v),band(r,1.057,.033))
    c=mix(c,col([45,42,42])+field(14*(1+wave(1.2*u-.62*v)))+field(13*bump(x-y-.22,.11)),band(r,.92,.038))
    c+=field(8*wave(5*u-2*v))
    return c
tile('cab',99,128,cab)
def stove(u,v):
    c=stipple(u,v,coal)*field(1.24+.34*wave(u-.51)-.18*wave(u*3+.57))
    c=mix(c,metal(u,v),band(v-.046,.027)+band(v-.946,.025))
    c+=field(49*bump(v-.892,.011)+24*bump(v-.088,.009))
    return c
tile('enamel',130,130,stove)
def boiler(u,v):
    x=u-.5;y=v-.5
    r=np.hypot(x,y+.124)*2.16
    a=atan(y,x)
    c=stipple(u,v,coal)*field(.96+.41*v)
    for i in [1.05,.865,.3]:
        c=mix(c,metal(a,v),band(r-i,.048))
        c+=field(-24*bump(r-i+.06,.031)+34*bump(r-i-.055,.024))
    c=mix(c,metal(u,v),band(r,.251))
    c+=field(46*bump(saw(a*16),.14)*bump(r-.956,.031))
    return c
tile('engine',95,116,boiler)
tile('rim',103,38,lambda u,v:mix(metal(u,v,coal)*1.35,metal(u+.08,v),band(v-.83,.071)+band(v-.13,.08)))
tile('pilot',84,45,lambda u,v:mix(stipple(u,v,coal),metal(u*.19,v),band(saw(u*7),.17,.11)+band(v,.096)+band(v-1,.101)))
tile("funnel",48,48,lambda u,v:mix(col([41,32,32]),metal(u,v),band(np.hypot(u-.5,v-.5)-.432,.048)))
M=Model("train",500)
# Vary cross-section along the entire length of the stamping, opening into the cab.
def section(k,y):
    a=[(32,14),(32,37),(32,45),(34,51),(29,78),(20,94),(9,100)]
    if k==0:a=[(30,16),(30,37),(30,44),(30,50),(26,76),(17,89),(8,94)]
    if k>=5:a=[(32,14),(32,37),(32,45),(35,53),(33,111),(40,118),(33,126)]
    return M.ring([(s*x,y+(-5 if k==5 and i>4 else 4 if k==6 and i>4 else 0),z) for s,ir in [(1,range(7)),(-1,range(6,-1,-1))] for i in ir for x,z in [a[i]]])
R=[section(j,y) for j,y in enumerate([-81,-73,-39,-9,24,32,96])]
for k,(a,b) in enumerate(zip(R,R[1:])):
    for j in range(14):
        if k==1 and j in [5,6,7]:continue
        n=(j+1)%14
        f=[a[j],a[n],b[n],b[j]]
        i=min(j,12-j)
        if k==5 and i==3:M.flat(f,'cab',(1,2))
        elif i in [0,-1]:M.disc(f,'dark')
        elif i==1:M.disc(f,'red')
        elif i==2 or (k==5 and i==4):M.disc(f,'brass')
        elif k==4 and i>=3:M.disc(f,'red')
        elif k in [2,3] and i in [3,4]:
            M.flat(f,'fan',(1,2),(-39,51,63,43))
        else:
            M.face(f,'enamel',[(j/14,l) for j,l in [(j,0 if k==5 else (k/4)),(n,0 if k==5 else k/4),(n,1 if k==5 else (k+1)/4),(j,1 if k==5 else (k+1)/4)]])
# Front boiler door and the raked cowcatcher grow from one profile.
a=R[0]
M.flat(a[2:12],'engine',(0,2),(-30,44,60,51))
b=[a[i] for i in (11,12,13,0,1,2)]
P=[b,M.ring([(-35,-88,40),(-35,-88,30),(-29,-88,18),(29,-88,18),(35,-88,30),(35,-88,40)]),
   M.ring([(-42,-100,20),(-42,-100,13),(-37,-100,8),(37,-100,8),(42,-100,13),(42,-100,20)])]
for a,b in zip(P,P[1:]):
    M.surface(a,b,'rim',skip=[5])
    M.face([a[5],a[0],b[0],b[5]],'pilot',[(1,1),(0,1),(0,0),(1,0)])
M.disc(P[-1],'red')
a=R[-1]
M.flat([a[0],a[1],a[2],a[11],a[12],a[13]],'dark',(0,2))
M.flat(a[2:12],'cab',(0,2))
port=R[1][5:9]+R[2][5:9][::-1]
S=[M.ring(circle(0,-56,z,r,r,8,.5)) for z,r in [(103,12),(123,15),(131,20),(138,20)]]
M.surface(nearest(M,S[0],port),S[0],"rim")
M.loft(S,'enamel',[0,.63,.91,1]);M.disc(S[-1],"funnel",rad=.488)
for s in [-1,1]:
    for y in [-52,0,57]:
        w=[M.ring([(s*x,q,z) for q,z in oval(y,22,22,22,10)]) for x in [32.2,44]]
        M.surface(w[0],w[1],'rim')
        M.disc(w[0],'dark');M.disc(w[1],'wheel',rad=.478)
M.fit([0,200,0])
