from mesh import Surface,box
from paint import *
from wind import sew
from hull import arc
def woodwork(u,v):
    x=u*328;y=v*124
    t=wood(x,y,1.02)
    c=ramp(y,0,'462135',14,'69312a',22,'af5429',25,'6f2d20',27,'ee8840',34,'b45426',46,'a44c25',50,'672621',53,'eb9651',57,'eda851',61,'c77831',67,'8c4022',70,'ffe7a7',76,'ffdf94',77,'762b17',80,'6f2e23',87,'c46b25',91,'ffbb4c',94,'ffd580',101,'ed933e',104,'ffc870',108,'9b5028',113,'633026',119,'8d4218',124,'4f1f1e')
    c=depth(c,t*.9+13*sin(16*u)+18*sin(7*u))
    c=mix(c,'135669',.9*smooth(36,18,y-t*.45))
    c=wear(c,x,y,factor=.75)
    for a in [0,284]:
        dx=abs(x-a)
        c=mix(c,brass(.49+.25*cos(.64*dx)+.16*sin(.3*y)+.008*t),smooth(7.7,6.4,dx)*smooth(111,101,y))
    for a in [27,79,136,192,247,284,321]:
        c=stud(c,x-a,y-86,3.24)
    return c
def oak(u,v):
    x=u*342;y=v*82
    w=(v*8)%1
    c=ramp(w,0,'682835',.121,'dc8747',.287,'c76931',.92,'9e4828',1,'602534')
    c=depth(c,wood(x,y,.82))
    X=(u-.417)*342
    c=mix(c,'4e2024',.6*G(X/18)*G((y-41)/16))
    return c
fac=.969
def dacron(u,v,jib):
    s=mx(0,1-v)
    e=1-u-v;b=smooth(0,.15,u)*smooth(0,.26,e)
    x=u*310;y=v*310
    h=e*210;t=brush(x*.63,y)+brush(y,x*.72)*.57
    # light along the windward belly, cool in the lee of the mast
    dye='ffb111' if jib else 'f95538'
    z=v+(.057+.022*v)*sin(pi*u/(s+.03))*s-.066*u
    t1=(z*(6 if jib else 7.5))%1
    stripe=(z*(6 if jib else 7.5))%3
    dark=smooth(.04,.014,stripe-1)+smooth(2.993,3,stripe)
    c=mix(V('ffe19a' if jib else 'fff0ce'),V(dye),sat(dark))
    c=mix(c,'86352b',.115*G((t1-.967)*37))
    c=depth(c,t+18*G((t1-.034)*44)+7*G((t1-.18)*6))
    c=mix(c,'72243a',.34*G(x/45)+.21*G(h/33)+.22*G(y/18))
    c=depth(c,16*sin(u*11-v*5)+11*b+14*G((u-.33+v*.34)*11)+12*sin(.21*h+u*10)*G(h/27)+11*sin(.18*x+v*25)*G(x/27))
    # reef patches and turned hems
    q=mn(mn(x,h),y)
    c=mix(c,depth(V('ffd66c' if jib else 'ffa25f'),t),.55*smooth(14,11,q))
    c=depth(c,40*G((q-3)*.68)-40*G((q-10)*.63))
    c=sew(c,mn(y,x)-6.9,x+y,stride=13)
    c=sew(c,h-6.9,x-y,stride=18)
    for a,b in [(11,12),(12,284),(285,10)]:
        c=stud(c,x-a,y-b,5)
    return c
def cloth(u,v):
    return np.where(d(u+v<1),dacron(u/fac,v/fac,False),dacron((1-u)/fac,(1-v)/fac,True))
def pennant(u,v):
    c=ramp(u,0,'ad1722',.27,'fe5132',.58,'d42223',.78,'f74421',1,'ff9961')
    c=depth(c,brush(u*78,v*78))
    c=mix(c,'ffc371',smooth(.079,.03,mn(v,1-v)))
    return star(c,(u-.281)*84,(v-.5)*54,14,4,.42,.11)
def painting():
    tile('boat',woodwork)
    tile('floor',oak)
    tile('canvas',cloth)
    tile('flag',pennant)
def sail():
    lo=Surface('soft','wax')
    hi=Surface()
    B=box('sail')
    stem=-.295
    z0=B['hard'][0,2]
    radius=.083
    # registration of flat step with mast
    P=[(0,-2.074),(.389,-1.86),(.664,-1.335),(.753,-.867),(.783,-.17),(.752,.54),(.656,1.4),(.533,1.90),(.41,2.075),(0,2.115)]
    S=arc(P)
    floor=[];base=[]
    def tx(x):return x-.014
    for a in [1,-1]:
        R=[]
        for shrink,z in [(.33,0),(.205,.136),(.108,.426),(.057,.724),(.014,.78),(0,.956),(.024,1),(.117,1),(.139,-1)]:
            L=[]
            for x,y in P:
                X=tx(a*x*(1-shrink/.783))
                Y=y*(1-(shrink*.59)*(abs(y)/2.115))-.041
                Z=-.209+z*(.804+.104*(abs(y)/2.115)**2.5) if z>=0 else z0
                L.append((X,Y,Z))
            R.append(L)
        lo.grid('boat',R,np.array([0,17,43,77,81,91,94,104,124])/124,S)
        floor.append(R[-1]);base.append(R[0])
    L=floor[0]+floor[1][-2:0:-1]
    def deck(P):return [((y+2.115)/4.23,x/1.4+.5) for x,y,z in P]
    q=base[0]+base[1][-2:0:-1]
    lo.face(q,[((y+2.115)/4.23,x/1.39+.5) for x,y,z in q],'keel')
    def ring(r,z):return [(r*sin(a),stem-r*cos(a),z) for a in (np.arange(8)-.5)*pi/4]
    foot=ring(radius,z0)
    # bridge different vertex counts around the mortise
    j=0
    for i in range(18):
        f=[L[i],L[(i+1)%18],foot[j%8]]
        lo.face(f,deck(f),'floor')
        if i in (1,2,5,6,11,12,15,16):
            f=[L[(i+1)%18],foot[j%8],foot[(j+1)%8]]
            lo.face(f,deck(f),'floor')
            j+=1
    masttop=ring(.045,5.418)
    hi.grid('metal',[masttop,ring(.083,5.459),ring(.076,5.56),ring(0,5.62)],[0,.38,.69,1],wrap=True)
    spines=[[v] for v in foot]
    slots=set()
    def attach(edge,strip):
        for j in range(len(strip)-1):
            slots.add((edge,len(spines[edge])+j))
        for a,b in strip:
            spines[edge].append(a)
            spines[edge+1].append(b)
    # cut triangular panels, shaped in all three axes
    for small in [False,True]:
        k=-1 if small else 1
        n=5 if small else 6
        def pt(i,j,face):
            u=i/n;v=j/n
            e=1-u-v
            # apexes preserve the contact with the mast
            x=.130*4*e*u+.052*sin(pi*v)*u+.022*u+.012*face
            Y=stem+k*(.0586-.014*v*((3.2 if small else 3.89)/4.249)+u*(1.378 if small else 2.19)+.115*v*u)
            Z=1.208+(3.2 if small else 3.89)*v+.106*u+.122*sin(pi*u)*e-.07*e*v
            return x,Y,Z
        attach(0 if small else 4,[(pt(0,j,k),pt(0,j,-k)) for j in range(n+1)])
        def uv(i,j):
            a,b=fac*i/n,fac*j/n
            return (1-a,1-b) if small else (a,b)
        for i in range(n):
            for j in range(n-i):
                f=[(i,j),(i+1,j),(i,j+1)]
                if i+j+2<=n:f.insert(2,(i+1,j+1))
                for s in [-1,1]:
                    hi.face([pt(*p,s) for p in f],[uv(*p) for p in f],'canvas')
            for a,b in [((i,0),(i+1,0)),((i,n-i),(i+1,n-i-1))]:
                hi.face([pt(*a,-1),pt(*b,-1),pt(*b,1),pt(*a,1)],[(0,.55),(.99,.55),(.99,.67),(0,.67)],'metal')
    # boom under the larger sail
    # The boom heel and both luffs share edges with openings in the mast
    bs=[]
    for dx,dz,y,z in [(.015,.039,-.234,1.147),(.043,.043,.73,1.195),(.046,.043,1.885,1.23),(.034,.032,1.953,1.24)]:
        bs.append([(.085*(y+.234)*(1.953-y)+dx*a,y,z+dz*b) for a,b in [(1,-1),(1,1),(-1,1),(-1,-1)]])
    hi.grid('stick',bs,[0,.42,.91,1],wrap=True)
    hi.face(bs[-1],[(0,.33),(0,.8),(1,.8),(1,.33)],'metal')
    spines[4][1:1]=bs[0][:2]
    spines[5][1:1]=bs[0][2:][::-1]
    slots={(e,j+2 if e==4 else j) for e,j in slots}
    slots.add((4,1))
    # swelling pennant, tailored to a rounded tip
    pre=None
    for i,(a,w,z) in enumerate([(0,.103,0),(.064,.108,.024),(.113,.083,.016),(.066,.061,-.04),(.021,.034,-.068),(.046,.011,-.041)]):
        R=[(a+dx*.011,stem+.046+i*.114,5.276+dz*w+z) for dx,dz in [(-1,-1),(-1,1),(1,1),(1,-1)]]
        if pre:
            for j in range(4):
                b=(j+1)%4
                T=[0,1,.91,.09]
                hi.face([pre[j],pre[b],R[b],R[j]],[((i-1)/5,T[j]),((i-1)/5,T[b]),(i/5,T[b]),(i/5,T[j])],'flag')
        if i==0:attach(4,[(R[3],R[0]),(R[2],R[1])])
        if i==5:hi.face(R,[(0,0),(0,1),(.1,1),(.1,0)],'flag')
        pre=R
    # Triangulate the spar between unequal runs without internal faces.
    for i in (2,3,6,7):
        for z in [1.147,2.30,3.55,4.8,5.26]:
            r=.058-.0032*(z-1.147)
            spines[i].append((r*(1 if i in (2,3) else -1),stem+r*(.42 if i in (3,6) else -.42),z))
    for i,t in enumerate(masttop):spines[i].append(t)
    for i,A in enumerate(spines):
        B=spines[(i+1)%8]
        def knot(p,side):return (i/8+side/8,(p[2]-z0)/(masttop[0][2]-z0))
        j=l=0
        while j<len(A)-1 or l<len(B)-1:
            a=A[j];b=B[l]
            f=[a,b];t=[knot(a,0),knot(b,1)]
            if (i,j) in slots:
                j+=1;l+=1;continue
            h=A[j+1][2] if j+1<len(A) else 10
            k=B[l+1][2] if l+1<len(B) else 10
            if k<=h:
                l+=1
                f.append(B[l]);t.append(knot(B[l],1))
            if h<=k:
                j+=1
                f.append(A[j]);t.append(knot(A[j],0))
            hi.face(f,t,'stick')
    return [lo,hi]
