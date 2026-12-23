# Coordinates here use the registration grid of the full length turnaround.
# The y field measures the depth from a plumb line through the ankles.
C=[]
def tailor(a,t):
    if C: band('coat',shift(C[-1],-5),shift(a,-5),ct[-1],t, [9,10,19,0] if len(C) in (6,7,8) else ())
    C.append(a);ct.append(t)
ct=[]
def tunic(i,t,j,rx,fy,by,hf,hb):
    a=sin(t); b=cos(t); lat=abs(a)
    d=(by+fy)/2-(by-fy)/2*sp(b,.88)
    x=rx*sp(a,.92)
    h=(hf+hb)*.5-(hb-hf)*.5*b
    w=torw(h)
    if i<=3:
        h-=2*a*a
        if i<=1:h+=3.8*(1-b)+4*a*a
        w=mixbone('neck','chest',[.65,.74,.95,1][i])
    if i in (4,5,6,7,8):
        h-=lat**4 * [6,9,7,1,-3][i-4]
        if lat>.91:
            x=math.copysign([90,109,104,100,102][i-4]-(0 if lat>.99 else 6),x)
            d=([4,3,1,0,0][i-4]-b*[93,109,140,161,133][i-4])
            h=[211,217,250,290,349][i-4] + (0 if lat>.99 else [2,5,3,7,-13][i-4])
        sh=suffix(a)
        r=max(0,(lat-.55)*1.95)*[.38,.85,.85,.67,.32][i-4]
        w=weight('chest',1-r,'shoulder'+sh,r*.8,'upper_arm'+sh,r*.2)
        if i==8:w=weight('chest',.36,'spine',.5,'shoulder'+sh,.14)
    if i>=8:
        if i==9:x*=1-.036*lat**5
        h+=(1.5*sin(3*t+.3)+1.7*sin(5*t))*(1 if i<14 else .35)
    # offset ridges under the arms and below the half belt
    if 9<=i<=12:
        f=sin(4*t+.5)*2.5+sin(t*7)*1.1
        k=[1,-.65,.2,1][i-9]
        d+=b*f*k
        x+=a*f*k
        h+=4*sin(2*t+.6)*k
    if i==9 and abs(a)>.98:x*=.98
    if i>=13 and b<-.99:d-=5
    return vert((x,d,h),w)
# collar facing, shoulder slope, top and bottom of scye, waist, hem and return
for i,(v,rx,fy,by,hf,hb) in enumerate([
 (0,48,-60,32,207,172),(.022,55,-67,39,204,169),(.076,56,-63,48,244,190),
 (.094,59,-64,51,251,195),(.158,89,-68,77,251,212),(.216,109,-80,93,261,225),
 (.276,112,-87,102,286,255),(.35,110,-91,102,311,294),(.431,102,-94,98,354,342),
 (.483,104,-106,92,374,369),(.53,101,-113,92,402,397),(.601,111,-124,97,439,431),
 (.708,121,-131,106,484,469),(.841,127,-132,112,543,533),(.899,129,-130,113,564,557),
 (.923,126,-128,110,569,562),(.965,118,-107,96,566,562),(1,116,-99,93,577,573)]):
    tailor(circ(20,lambda t,j:tunic(i,t,j,rx,fy,by,hf,hb)),v)
# Remove the two unneeded columns in the scye when all parts have been sewn.
total('coat')
cross=vert((0,6,597),{'hips':1})
for s in (1,-1):
    ext=suffix(s); thigh='thigh'+ext; shin='shin'+ext; foot='foot'+ext
    k='leg'+str(s)
    top=[cross]+[C[-1][(s*j)%20] for j in range(11)]
    rows=[top]; v0=0
    # leg pleats before and behind knee, break of trouser on instep
    for i,(v,h,cx,cy,rx,ry) in enumerate([
      (.088,609,59,3,56,88),(.215,661,60,4,54,76),
      (.32,706,60,0,51,64),(.383,733,59,-5,49,60),
      (.438,750,58,-4,48,55),(.49,772,58,2,48,58),
      (.60,816,59,7,49,58),(.738,865,59,11,50,56),
      (.79,886,59,9,49,58),(.837,904,58,6,47,52),
      (.889,918,58,5,51,58),(.945,939,59,6,50,55),(1,962,60,6,46,52)]):
        def trouser(t,j):
            a=sin(t);b=cos(t)
            f=sin(t*3+s*.35);g=sin(t*2+s*.4)
            dh=0;dr=0
            if 2<=i<=5:
                dh=(g*7-b*4)*[.6,1,.8,.3][i-2]
                dr=f*[2,-2,2,-1][i-2] - max(-b,0)*(6 if i==4 else 0)
            if i>=6:
                dr=sin(3*t+.6*s+i*.29)*[2,2,1.5,-1.5,1.5,-1.7,1][i-6]
                dh=[3*g,-7*g,6*a+g*4,-8*b+g*4,-b*9+a*7,-b*13-a*4,-16*b+1][i-6]
            x=max(2.6,cx+(rx+dr)*sp(a,.94))
            y=cy+(0 if i<5 else (i-4)*-.8)-(ry+dr)*sp(b,.94)
            if j==3:y-=4 if i<9 else 1
            if h<685:w=mixbone('hips',thigh,(h-555)/99)
            elif h<880:w=mixbone(thigh,shin,(h+dh*.5-696)/99)
            else:w=mixbone(shin,foot,(h-899)/60)
            return vert((x*s,y,h+dh),w)
        row=circ(12,trouser,-pi/2)
        band(k,rows[-1],row,v0,v)
        rows.append(row);v0=v
    k='boot'+str(s)
    row=rows[-1];v0=0
    # each row moves forward over the laces, finally around the shoe sole
    for i,(v,front,back,r,hf,hb) in enumerate([
       (.085,-43,42,32,946,976),(.213,-60,46,34,960,980),
       (.38,-94,49.5,37,964,984),(.596,-126,52,39,967,987),
       (.745,-139,53,40,976,991),(.853,-141,54,40,988,995),
       (.908,-146,57,43,994,999),(1,-145,55,42,1006,1008)]):
        def boot(t,j,front=front,back=back):
            a=sin(t);b=cos(t)
            front=front*.925;back*=.93
            y=(back+front)*.5-(back-front)*.5*sp(b,.77)
            x=60+sp(a,.65)*r*.97*(1-.11*max(0,-b))-min(.13,i*.045)*y
            h=hf+(hb-hf)*(1-sp(b,.82))*.5
            h+=max(0,1-abs(y+8)/42)*[2,2,2,2,1,1,1,0][i]
            if i==7:h=1008-max(0,-y-105)*.12-max(0,1-abs(y+16)/24)*5
            return vert((s*x,y,h),{foot:1})
        r2=circ(12,boot,-pi/2)
        band(k,row,r2,v0,v)
        v0=v;row=r2
    cap('sole'+str(s),row,vert((s*64,-32,1008),{foot:1}),lambda p:((p[1]+148)/206,(s*p[0]+.13*p[1]-16)/88))
total('trousers and shoes')
for s in (1,-1):
    ext=suffix(s);ua='upper_arm'+ext;fa='forearm'+ext;hand='hand'+ext
    k='arm'+str(s)
    row=[C[i][(s*j)%20] for i,j in [(8,5),(8,4),(7,4),(6,4),(5,4),(5,5),(5,6),(6,6),(7,6),(8,6)]]
    v0=0
    for i,(v,h,cx,cy,rx,ry) in enumerate([
       (.182,310,124,2,31,54),(.276,351,135,4,33,47),
       (.358,376,141,6,34,45),(.409,393,144,6,32,39),
       (.466,408,146,3,36,42),(.55,431,150,-1,34,39),
       (.744,485,159,-16,32,35),(.783,494,160,-19,33,36),
       (.933,540,165,-32,34,36),(.958,548,165,-34,32,35),(1,544,165,-34,24,27)]):
        def sleeve(t,j):
            a=sin(t);b=cos(t)
            dh=[-48,-21,-9,-6,-3,0,4,4,5,5,5][i]*a+max(0,i-4)*b*-1.6
            f=sin(2*t+.25*s)
            dr=0
            if i<=5:
                dr=(.4*sin(3*t+.7*s)+f)*[2,3,3,-2,3,-1][i]
                dh+=f*[2,3,6,4,5,4][i]
            x=cx+(rx+dr)*a;d=cy-(ry+dr)*b
            if i==0:x+=max(0,-a)*16
            if i==1:x+=max(0,-a)*8
            if i<2:w=mixbone('shoulder'+ext,ua,.66+.24*i)
            elif h<470:w=mixbone(ua,fa,(h-347)/90)
            else:w=mixbone(fa,hand,.34 if i>7 else 0)
            return vert((s*x,d,h+dh),w)
        r2=circ(10,sleeve,-pi/2)
        if i==0:
            def shoulder(j):
                t=-pi/2+j*pi*.2
                w=mixbone('shoulder'+ext,ua,.54)
                x,y,h=[.48*n+.52*m for n,m in zip(V[row[j]],V[r2[j]])]
                return vert((x+s*8*max(0,sin(t)),y-3*cos(t),h-8*max(0,sin(t))),w)
            inter=[shoulder(j) for j in range(10)]
            band(k,row,inter,v0,.088)
            v0=.088;row=inter
        band(k,row,r2,v0,v)
        row=r2;v0=v
    k='hand' +str(s); v0=0
    palm=[row]
    # Curved metacarpal block, index through little finger
    for i,(v,h,cx,cy,rx,ry) in enumerate([
        (.099,555,165,-37,24,26),(.231,572,165,-45,24,30),
        (.45,595,169,-48,23,32),(.617,615,166,-49,20,31),
        (.806,633,158,-51,14,29),(.94,641,148,-54,9,23)]):
        def glove(t,j):
            a=sin(t);b=cos(t)
            x=cx+rx*sp(a,.85)-b*min(10,2+i*2)
            y=cy-ry*sp(b,.85)+a*min(6,2*i)
            height=h+(-b*7+a*4 if i<2 else max(-b,0)*(-2.25*(i-1))+a*(i*1.5+1))
            return vert((s*x,y,height),mixbone(fa,hand,min(.65+i*.25,1)))
        r2=circ(10,glove,-pi/2)
        band(k,row,r2,v0,v,skip=[0,1] if i in (1,2) else [])
        row=r2;v0=v;palm.append(row)
    pinch(k,row,v0,vert((s*142,-60,647),{hand:1}))
    row=[palm[i][j] for i,j in [(1,0),(1,1),(1,2),(2,2),(3,2),(3,1),(3,0),(2,0)]]
    k='thumb'+str(s);v0=0
    for i,(v,cx,cy,h,r) in enumerate([(.37,136,-84,578,11),(.69,129,-92,597,10),(.9,130,-93,607,8)]):
        def thumb(t,j):
            return vert((s*(cx+r*sin(t)),cy-r*cos(t),h+(7 if i==0 else 2)*(sin(t)-cos(t))),{hand:1})
        r2=circ(8,thumb,-pi*.5)
        band(k,row,r2,v0,v)
        row=r2;v0=v
    pinch(k,row,v0,vert((131*s,-93,613),{hand:1}))
total('gloves')
