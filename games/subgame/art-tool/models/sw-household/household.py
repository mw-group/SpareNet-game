from atelier import *
bones={}
def bone(n,p,h,t):bones[n]=(p,h,t)
bone('root',None,O,-.58*Y)
bone('house','root',1.30*Z,2.85*Z)
for key,pt in [('F',-2.08*Y),('B',2.08*Y),('L',2.48*X),('R',-2.48*X)]:
    bone('wall'+key,'house',pt+1.26*Z,pt+3.47*Z)
for b,k in [('roofL',-1),('roofR',1)]:bone(b,'house',5.06*Z,k*2.44*Y+3.54*Z)
bone('door','wallF',V(-.711,-2.165,1.30),V(-.711,-2.165,3.1))
bone('pipe','roofL',V(-1.835,-.841,4.54),V(-2.29,-.841,6.04))
for k,s in [('L',-1),('R',1)]:
    bone('curtain'+k,'wallF',V(1.545*s-.429,-2.007,3.44),V(1.545*s-.429,-2.007,2.35))
feet={}
for i,k in enumerate('FMB'):
    for l,s in [('1',-1),('2',1)]:
        n='leg'+k+l
        y=(i-1)*1.57
        H=V([1.602,1.749,1.187][i]*s,y,1.083)
        K=V([2.242,2.49,1.711][i]*s,y+[-.265,.151,.243][i],.742)
        A=V([1.932,2.461,1.212][i]*s,y,.157)
        bone(n+'a','house',H,K);bone(n+'b',n+'a',K,A);bone(n+'c',n+'b',A,A-.292*Y)
        feet[n]=(H,K,A,s)
bone('hands','house',V(0,.03,2.333),V(0,-.513,2.333))
for i in range(4):
    s=1 if i%2 else -1
    h=2.565 if i<2 else 1.978
    pt=V(.31*s,.032,h)
    bone('hand'+str(i+1),'hands',pt,pt-Y*1.49)
def weights(a,b,f):
    f=float(sat(f))
    return {a:1-f,b:f}
def rag(u,v):
    c=gray(pigment('linen',u*1248,6+v*261))
    return rim(c*.89+14,v,u,.076,.92)
def chair(u,v):
    c=gray(pigment('linen',u*1253,288+v*267))*.76
    return c*(.38+.58*v)+5
def carving(u,v,k):
    # clipped detail on individual furniture spindles
    a=np.interp(v,[0,.52,.66,1],[0,.67,.9,1])
    x=k*125+24+81*((u*2)%1)
    c=gray(pigment('linen',x,288+a*260))*.68+9
    # wheel boss
    if k%2==0:
        r=np.hypot((((u*2)%1)-.5)*1.85,(v-.884)*8.5)
        c=np.where(v>.733,22+c*.19+120*np.exp(-((r-.704)/.132)**2)+90*(r<.244),c)
    else:c=np.where(v>.74,wood(v,u,.81),c)
    return rim(c,u-.21,v,.041,.93)
def bundle(m,n,stump=False):
    H,K,A,s=feet[n]
    a,b,c=[n+x for x in 'abc']
    def ring(p,r,h,w,tilt,f=0):
        row=[]
        for i in range(12):
            t=pi*i/6
            x=cos(t);y=sin(t)
            co=p+V(x*r,y*h,s*tilt*x+f*sin(2*t+.4))
            row.append(m.point(co,w))
        return row
    first=ring(H-Z*.023,.309,.371,'house',-.01)
    m.cap(first,Plate(17,17,shadow))
    shaft=Plate(129,46,chair)
    hip=ring(blend(H,K,.348)-Z*.066,.412,.387,weights('house',a,.78),.067,.022)
    m.span(first,hip,shaft,0,.49)
    if stump:
        end=[]
        for i in range(12):
            t=pi*i/6
            q=blend(H,K,.57)+V(.312*cos(t),.30*sin(t),.087*s*cos(t)-.165*(i%2)+.046*sin(3*t))
            end.append(m.point(q,a))
        m.span(hip,end,shaft,.49,1)
        def cut(u,v):
            r=np.hypot(u-.5,v-.5)
            return 104+wood(u,v,.52)+np.sin(r*83)*15
        mid=m.point(blend(H,K,.583),a)
        pl=Plate(39,39,cut)
        for i in range(12):
            m.face([end[i-1],end[i],mid],pl,[(.5+.49*cos(j*pi/6),.5+.49*sin(j*pi/6)) for j in [i-1,i]]+[(.5,.5)])
        return
    thigh=ring(blend(H,K,.628),.351,.331,weights(a,b,.094),.083,.014)
    m.span(hip,thigh,shaft,.49,1)
    knot=Plate(192,41,rag)
    old=thigh
    for i,(center,r,d,z,v,w,tilt) in enumerate([(K,.409,.387,.094,.21,.365,.083),(K,.362,.344,-.052,.618,.593,.068),(blend(K,A,.25),.288,.268,-.007,1,.867,.018)]):
        row=ring(center+Z*z,r,d,weights(a,b,w),tilt,.023)
        # Offset the seam so the knot lands at the outside of each leg
        k=5 if s==1 else 1
        m.span(old[k:]+old[:k],row[k:]+row[:k],knot,[0,.21,.618][i],v);old=row
    hub=m.point(blend(K,A,.235),weights(a,b,.87))
    for j in range(4):
        t=(j+.5)*pi/2
        out=V(cos(t),sin(t),0)
        stem=old[j*3:j*3+4]+([old[0]] if j==3 else [])+[hub]
        wheel=(j+int(n[-1]))%2==0
        pattern=((j*2+'FMB'.index(n[-2])*3)%10//2)*2+(not wheel)
        plate=Plate(43,71,lambda u,v,k=pattern:carving(u,v,k))
        # carved bun, shaft, clutch, toe and a low contact patch
        profile=[(.388,.09,0,.14),(.496,.084,0,.30),(.705,.065,0,.53),(.86,.114,.008,.642),(.975,.12,.043,.712),(1.051,.072,.066,.755),(1.103,.09,.077,.82),(1.197,.091,.077,.91),(1.282,.052,.077,1)]
        if not wheel:profile=[(.388,.09,0,.14),(.615,.068,0,.47),(.787,.085,0,.61),(.979,.128,.036,.744),(1.112,.11,.115,.86),(1.282,.038,.176,1)]
        prev=0
        for j2,(f,r,d,tv) in enumerate(profile):
            base=blend(K,A,min(1,f))
            base[2]=max(0,base[2]+min(0,1-f)*.557)
            if j2==len(profile)-1:base[2]=0
            base+=out*(.156+.092*min(f,1)+.03*sin(6*f))-.014*Y+d*unit(out*.84-Y)
            wt=weights(a,b,.956) if j2==0 else weights(b,c,(f-.54)/.38)
            if f>1:wt=c
            row=[]
            for i in range(5):
                dt=t+(i-1.5)*2*pi/5
                row.append(m.point(base+V(r*cos(dt),r*sin(dt)*1.09,.018*s*cos(dt)*max(0,(1-f))),wt))
            m.span(stem,row,plate,prev,tv);prev=tv;stem=row
        m.cap(stem,Plate(8,8,shadow))
    # Two ends of the knot, kicked out by the wind.
    for j in range(2):
        rows=[]
        for i,(x,y,z,d) in enumerate([(.29,-.155,.025,.056),(.408,-.148,-.135,.060),(.49,-.147,-.236,.084),(.47,-.105,-.348,.078),(.485,-.126,-.452,.012)]):
            if j:x-=i*.049;z-=.023*i;y-=i*.099
            if i==0:
                k=(11-j if s>0 else 7+j)
                rows.append([old[k],old[(k+s)%12]])
                continue
            z-=.073
            mid=K+V(x*s,y,z+sin(i*.7+H[1])*.039)
            axis=unit(V(.69*s,.74,-.68+.35*i))
            rows.append([m.point(mid+axis*d*f,weights(b,c,[0,.32,.70,.95,1][i])) for f in [-1,1]])
        m.patch(rows,Plate(19,51,lambda u,v:rim(wood(v,.03+u*.16,1.45)+60,u,v,.11)))
def legs():
    back=Form('legsB')
    for n in feet:
        if n[3]=='B':bundle(back,n)
        else:
            bundle(Form(n),n);bundle(Form('stub'+n[3:]),n,True)

def arms():
    m=Form('hands')
    def chalk(u,v):
        t=gray(pigment('linen',19+u*1084,8+v*250))
        return rim(103+53*np.sin(u*2*pi)+t*.26,u-.12,v,.052)*(.09+.91*sat(v*2.43))
    def fingers(u,v):
        return 54+.73*chalk(u,.55+.45*v)-19*v
    for i in range(4):
        b='hand'+str(i+1)
        s=1 if i%2 else -1
        start=bones[b][1]
        def pt(x,y,z):return start+V(x*s,-y,z*(1 if i<2 else -1))
        prev=None; pl=Plate(44,116,chalk)
        for j,(d,x,z,rx,rz) in enumerate([(0,.045,0,.129,.141),(.26,.095,-.02,.139,.121),(.703,.17,-.131,.082,.088),(.894,.14,-.085,.095,.103),(1.281,.01,.021,.054,.058),(1.369,-.008,.035,.092,.049),(1.488,-.025,.029,.101,.038)]):
            if j<6:
                coords=[(cos(t*pi/4),sin(t*pi/4)) for t in range(8)]
            else:coords=[(1,0),(.5,.81),(0,.86),(-.5,.86),(-1,0),(-.5,-.9),(0,-1),(.5,-.9)]
            row=[m.point(pt(x+rx*q,d,z+rz*w),weights('hands' if i==1 else 'house',b,[0,.182,.464,.713,1,1,1][j])) for q,w in coords]
            if j==5:
                for k in range(8):
                    if k==4:continue
                    h=(k+1)%8
                    m.face([prev[k],prev[h],row[h],row[k]],pl,[(k/8,old),((k+1)/8,old),((k+1)/8,d/1.49),(k/8,d/1.49)])
                thumb=[prev[4],prev[5],row[5],row[4]]
            elif prev:m.span(prev,row,pl,old,d/1.49)
            else:m.cap(row,Plate(12,12,shadow))
            prev=row;old=d/1.49
        # Four curved, slightly spread fingers branch off the knuckle line.
        for k in range(4):
            base=[[4,5,3],[5,6,2,3],[6,7,1,2],[7,0,1]][k]
            a=[row[l] for l in base]
            fp=Plate(14,28,fingers)
            for j,(d,z,r) in enumerate([(.062,-.002,.022),(.142,-.038,.018),(.18,-.103,.012)]):
                center=-.025+(k-1.5)*(.052+d*.199)
                seq=[]
                for l in range(len(a)):
                    t=pi*2*l/len(a)+[pi,pi*1.25,pi*1.25,pi*1.39][k]
                    seq.append(m.point(pt(center+r*cos(t),1.488+d*[.957,1.06,.962,.754][k]+r*sin(t)*j*.45,.033+z+r*sin(t)),b))
                m.span(a,seq,fp,j/3,(j+1)/3);a=seq
            m.cap(a,Plate(6,6,fingers))
        
        tp=Plate(18,38,fingers)
        for j,(x,d,z,r) in enumerate([(-.129,1.363,-.029,.032),(-.176,1.451,-.047,.029),(-.195,1.51,-.097,.018)]):
            a=[m.point(pt(x+u*r*.45,d+u*r*.65,z+v*r),b) for u,v in [(-1,1),(-1,-1),(1,-1),(1,1)]]
            m.span(thumb,a,tp,j/3,(j+1)/3);thumb=a
        m.cap(thumb,Plate(7,7,fingers))
