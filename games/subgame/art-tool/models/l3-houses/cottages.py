from sculpt import *

def foundation(m,B,w,d):
    X,Y=w+.9,d+1.375
    holes=[]
    for side in (0,2):
        m.rot=side
        for k in (-1,0,1):
            x=k*(X-.30);y=-Y+.375
            last=None
            for i,(z,r,art,lo,hi) in enumerate([(-2,.204,'',0,0),(1.59,.234,'weed',0,1),(1.68,.183,'rope',.23,.7),(2.78,.218,'wood',.025,1.)]):
                p=circle(6,r,z,x,y,pi/6)
                if last:woodband(m,last,p,art,k*2+(side==2),(lo,hi))
                last=p
            holes.append([rotate(pt,side) for pt in last])
            if k:
                # long diagonal knees across both piles
                run=X-.30
                def post(t):return (x*(1-t),y,.40+2.4*t)
                for s,t,mat in [(.045 if not B else .036,.5,'weed'),(.5,.966 if B else .958,'wood')]:
                    # bevel-cut the two ends against the facets of the pile
                    start=len(m.points)
                    m.bar(post(s),post(t),.092,mat,5,area=(.01,.6,0,1))
                    for l in range(start,len(m.points)):
                        px,py,pz=rotate(m.points[l],-side)
                        if pz<1.2:px=x-k*(.204+.03*(pz+2)/3.59)*cos(pi/6)
                        if pz>2.2:px=k*(.183+.035*(pz-1.68)/1.10)*cos(pi/6)
                        m.points[l]=rotate((px,py,pz),side)
    m.rot=0
    under=xyloop(X-.08,Y-.08,.14,2.78)
    plankfloor(m,under,holes,'ink',[-X+.08,-2.18,-.82,.82,2.18,X-.08],6)
    lower=xyloop(X,Y,.19,2.858); lip=xyloop(X,Y,.19,2.967);top=xyloop(X-.045,Y-.045,.155,3.)
    def wrap(a,b,art,v0,v1):
        for i in range(8):
            j=(i+1)%8
            n=1 if i%2 else 3
            # top edge of each beam picks up reflected color
            for k in range(n):
                l=k/n;r=(k+1)/n
                m.f([mix(a[i],a[j],l),mix(a[i],a[j],r),mix(b[i],b[j],r),mix(b[i],b[j],l)],art,strip_uv(.98 if k%2 else .02,.02 if k%2 else .98,v0,v1))
    wrap(under,lower,'ink',.22,.54)
    wrap(lower,lip,'bar',.04,.50)
    wrap(lip,top,'bar',.51,.83)
    foot=xyloop(w,d,.085,3)
    for i in range(8):
        j=(i+1)%8
        n=1 if i%2 else 3
        if i==0:
            x=-w*.4
            stoop=xyloop(.85,.394,.105,3,x,-d-.416)
            f1=(x-1.023,0,3);f2=(x+1.023,0,3)
            left=top[i][0];right=top[j][0]
            for l,r,cut in [(left,f1[0],[]),(f1[0],f2[0],[stoop]),(f2[0],(right+f2[0])/2,[]),((right+f2[0])/2,right,[])]:
                t1=-w+.085 if l==left else l
                t2=w-.085 if r==right else r
                m.panel([(l,top[i][1],3),(r,top[i][1],3),(t2,-d,3),(t1,-d,3)],'deck',lambda q:((q[0]-l)/(r-l),1+(q[1]+d)*.49),cut)
            continue
        for k in range(n):
            l=k/n;r=(k+1)/n
            m.f([mix(top[i],top[j],l),mix(top[i],top[j],r),mix(foot[i],foot[j],r),mix(foot[i],foot[j],l)],'deck',strip_uv(0 if k%2 else 1,1 if k%2 else 0,.38,1))
    # rails and lashings
    for s in (-1,1):
        x=s*(X-.143);ya=.8+.04*B;yb=Y-.16
        for y in (ya,yb):
            m.bar((x,y,3.0),(x,y,3.854),.091,n=5,r2=.077)
            m.bar((x,y,3.854),(x,y,3.993),.077,'rope',5,.077,2,(0,.42,.02,.97))
        m.bar((x,ya+.062,3.946),(x,yb-.062,3.946),.054,'rope',5,area=(0,1,0,.42))
    m.bar((-X+.204,Y-.16,3.946),(X-.204,Y-.16,3.946),.055,'bar',5,area=(0,1,0,1))
    # ladder rails and eight rungs
    cx=X-.60; y=-Y-.066
    for side in (-1,1):
        x=cx+side*.36
        m.bar((x,y,-1.35),(x,y,1.597),.073,'weed',6,area=(.04,.46,0,1))
        m.bar((x,y,1.597),(x,y,3.15),.073,'wood',6,.078,2)
    for i in range(8):
        z=-.7+.45*i
        span=.36-cos(pi/6)*(.073+.005*max(0,z-1.597)/1.553)
        start=len(m.points)
        m.bar((cx-span,y,z),(cx+span,y,z),.049,'wood' if z>1.6 else 'weed',5,area=(.01,.46,.14,.78))
        for i in range(start,len(m.points)):
            xp,yp,zp=m.points[i]
            m.points[i]=(xp,y+(yp-y)*.736,zp)
    return foot

def facework(m,w,d,Z,B,foot):
    # return the upper contour for roof
    e=Z-.18
    ll=xyloop(w,d,.085,3)
    for side in range(4):
        m.rot=side
        a,b=(w,d) if side%2==0 else (d,w)
        plane=-b
        def p(x,z):return x,plane,z
        # main walls divided into independent left and right panels
        for s in (-1,1):
            cut=[]
            if side==0 and s==-1:
                cut.append(mural(m,-w*.4,-d,3.13,1.36,1.985,'red' if B else 'door',.157,arched=True))
            if side==0 and s==1:
                cut.append(mural(m,w*.45,-d,3.88,1.47,1.055,'pane',.151))
            # centered window in the rear and single oculus on left flank
            if side==2 and s==1:cut.append(mural(m,0,-d,3.88,1.47,1.055,'pane',.15))
            if side==3 and s==1:
                cut.append(ornament(m,(0,plane,4.33),.444,'port',12,.155))
            l=0 if side==0 else -.845
            x0,x1=(-a+.225,l) if s<0 else (l,a-.225)
            n=2 if x1-x0>3.48 else 1
            for j in range(n):
                u0=x0+(x1-x0)*j/n;u1=x0+(x1-x0)*(j+1)/n
                path=[p(u0,3),p(u1,3),p(u1,e),p(u0,e)]
                m.panel(path,'wall',lambda v:((v[0]-u0)/(u1-u0) if (s>0)^(j==1) else (u1-v[0])/(u1-u0),(v[2]-3)/(e-3)),cut if j==0 else [])
        # sculpted corner timbers, flared at the ends
        contours=[]
        for z,flare in [(3,0),(e-.42,.017),(e,.069)]:
            contours.append([(a-.225,-b,z),(a-.15,-b-flare,z),(a+.012+flare,-b+.012,z),(a+flare,-b+.15,z),(a,-b+.225,z)])
        contours[0]=[(a-.225,-b,3),(a-.147,-b,3),(a-.085,-b,3),(a,-b+.085,3),(a,-b+.225,3)]
        for j in range(2):
            m.strip(contours[j],contours[j+1],'wood',[0,.17,.48,.84,1],([0,.81][j],[.81,1][j]),False)
        # architrave, deep shadow under eaves
        for i in range(2):
            x0,x1=(-a+.225,0) if i==0 else (0,a-.225)
            m.f([p(x0,e),p(x1,e),p(x1,Z),p(x0,Z)],'wood',[(0,.04),(0,.96),(.45,.96),(.45,.04)])
        m.f(contours[-1]+[(a,-b+.225,Z),(a,-b,Z),(a-.225,-b,Z)],'wood',lambda q:((q[0]-a+q[1]+b+.27)*1.65,.38+(q[2]-e)+(q[1]+b)*.4))
    m.rot=0
    # sandstone stoop
    x=-.4*w
    a=xyloop(.85,.394,.105,3,x,-d-.416)
    b=xyloop(.85,.394,.105,3.071,x,-d-.416)
    c=xyloop(.801,.36,.115,3.12,x,-d-.416)
    m.strip(a,b,'rim',lambda i:(.02,.9),(.02,.4));m.strip(b,c,'rim',lambda i:(.02,.92),(.4,.85))
    m.lid(c,'sand')
    if not B:
        # ring on front and the three reference floats on the gable end
        ornament(m,(2.224,-d-.046,3.61),.343,'ring',10,.17,hole=True)
        m.bar((2.224,-d,4.003),(2.224,-d-.124,3.974),.056,'iron',5,caps=2)
    m.rot=1
    for k in range(3):
        cen=(.30-k*.30,-w,4.9-k*.42)
        buoy(m,cen,.183,('ring','shellfish','glass')[k],6)
    m.bar((.47,-w-.026,5.247),(-.405,-w-.026,3.89),.033,'rope',5,area=(0,.32,.03,.98))
    m.rot=0

def buoy(m,c,r,skin='glass',n=8,tilt=0):
    start=len(m.points)
    a=front(c,.72*r,n)
    b=front(c,r,n,-r*.57)
    e=front(c,.66*r,n,-r*1.24)
    m.strip(a,b,'rope' if skin=='glass' else 'wood')
    for i in range(n):
        j=(i+1)%n
        m.f([b[i],b[j],e[j],e[i]],skin,posuv(c,r,amount=.475))
    m.f(e,skin,posuv(c,r,amount=.475))
    if tilt:
        # align the back edge with the pitched surface
        for i in range(start,len(m.points)):
            x,y,z=rotate(m.points[i],-m.rot)
            a,b=y-c[1],z-c[2]
            m.points[i]=rotate((x,c[1]+a*cos(tilt)+b*sin(tilt),c[2]-a*sin(tilt)+b*cos(tilt)),m.rot)


def roof(m,w,d,Z,B):
    R=w+.373;D=d+.47
    N=18 if B else 16
    # rise of the ridge, dip at the east end of the ferry house
    def sag(t):return (.215*t**2-.19*t-.16 if B else .252*t*t-.125)+.032*sin(t*4+.6)
    K=Z+2.03
    rad=.21 if not B else .162
    def corners(x):return [(x,-d,Z),(x,0,K-.39+sag(x/R)),(x,d,Z)]
    for s in (-1,1):
        a,b,c=corners(s*w)
        # beams & shiplap gable
        for end in [a,c]:
            f=mix(a,c,.5); j=mix(f,end,.071);k=mix(b,end,.073)
            m.f([f,j,k,b],'wood',strip_uv(.14,.45,.08,.96))
            h=mix(j,end,.08);l=mix(k,end,.53);r=mix(k,end,.64)
            m.f([j,h,r,l],'wood',strip_uv(.02,.48))
            m.f([j,l,k],'wall',[(0,0),(.46,.41),(0,.91)])
            m.f([h,end,r],'wall',[(0,0),(.83,0),(.59,.4)])
    for side in (0,2):
        m.rot=side
        grid=[]
        for j in range(N+1):
            t=j*2/N-1
            x=R*t;sg=sag((-1 if side else 1)*t)
            wave=sin(j*2.17)*.032+cos(3.5*t)*.035
            if B:
                wave+=.052*(1-j%2)+sg*.53
            else:
                wave+=.19*exp(-((x+w*.4)/.83)**2) if not side else .03
                wave+=.044*cos(j*3.06)
            e=Z-.13+wave-.155*abs(t)**4
            grid.append([(x,-d,Z),(x*1.019,-D+.09,e+.028),(x*1.042,-D-.04,e+.16),(x*1.036,-D+.015,e+.328),
                         (x*1.018,-D*.65,Z+.785+sg*.56+wave*.24),(x,-D*.315,Z+1.486+sg*.82),(x,-rad,K+sg-.032)])
        for j in range(N):
            for k in range(6):
                n=N//(3 if B else 2)
                u0=j%n/n;u1=u0+1/n
                if (j//n)%2==1:u0,u1=1-u0,1-u1
                if k==0:mat='ink';v0,v1=.04,.642
                elif k==1:mat='ink' if B else 'ridge';v0,v1=(.14,.58) if B else (0,.28)
                else:
                    mat='slate' if B else 'reed'
                    v0,v1=[.007,.068,.348,.68,1][k-2:k]
                m.f([grid[j][k],grid[j+1][k],grid[j+1][k+1],grid[j][k+1]],mat,strip_uv(u0,u1,v0,v1))
        for s,col in [(-1,grid[0]),(1,grid[-1])]:
            a,b,_=corners(s*w)
            aa,bb,_=corners(s*R)
            if side:
                a,b,_=corners(-s*w);aa,bb,_=corners(-s*R)
                a,b,aa,bb=[(abs(p[0])*s,p[1],p[2]) for p in (a,b,aa,bb)]
            m.f([a,aa,bb,b],'ink',strip_uv(.04,.45))
            base=[aa,aa,aa,mix(aa,bb,.025),mix(aa,bb,.36),mix(aa,bb,.68),bb]
            for k in range(1,6):
                if k<3:
                    m.f([col[k],col[k+1],base[k+1],base[k]],'wood',strip_uv(.041,.48,.07,.23))
                else:
                    m.f([col[k],col[k+1],base[k+1],base[k]],'wood',[(.02,(k-3)/3),(.02,(k-2)/3),(.48,(k-2)/3),(.48,(k-3)/3)])
    m.rot=0
    # The crest is sewn into each slope, including both upturned gable ends
    last=None
    for i in range(N+1):
        t=i*2/N-1;x=R*t;z=K+sag(t)
        q=abs(t)**13
        r=rad*(.67-.37*q)
        tip=x+t*.14*q
        ring=[(x,-rad,z-.032),(tip,-r,z+rad*.87+.144*q),(tip,r,z+rad*.87+.144*q),(x,rad,z-.032)]
        if last:
            for j in range(3):
                art='bar' if B else 'ridge'
                v0,v1=[(.02,.71),(.71,.99),(.71,.02)][j]
                phase=i%4
                a,b=(i-1)%4*.25,(1+(i-1)%4)*.25
                m.f([last[j],ring[j],ring[j+1],last[j+1]],art,strip_uv(a,b,v0,v1))
        if i in (0,N):
            end=corners(x)[1]
            m.f([end]+ring,'wood',[(.23,.07),(.023,.52),(.12,.98),(.34,.98),(.457,.52)])
        last=ring
    if not B:
        for side in [0,2]:
            m.rot=side
            for x,q,r in [(-1.93,.43,.328),(-2.41,.654,.223),(1.73,.50,.31)]:
                z=K+sag(x*(-1 if side else 1)/R)-1.92*q+.044
                buoy(m,(x,-D*q,z),r,tilt=.657)
        m.rot=0

def drying(m,w,d):
    # one stringer of fish, alternating lengths and angle
    x0=-.395; x1=.736;y=-d-.255
    def line(t):return (x0+(x1-x0)*t,y,4.97-.154*sin(t*pi))
    for t in (0,1):
        x,_,z=line(t)
        m.bar((x,-d,z),(x,y+.046,z),.059,'iron',6,caps=2)
    def section(t):
        x,v,z=line(t)
        return [(x,v+cos((k*.4-.7)*pi)*.048,z+sin((k*.4-.7)*pi)*.048) for k in range(5)]
    prev=section(0)
    m.lid(prev,'rope',(1,2))
    for j,t in enumerate([.137,.389,.638,.88]):
        x,y,z=line(t); L=[.79,.93,.72,.84][j]
        # paired faceted flanks following the painted mackerel silhouette
        rings=[]
        for vi,width in [(0,.46),(.134,.11),(.33,.344),(.615,.418),(.817,.314),(.969,.085)]:
            e=(x+(.5-j%2)*vi*.14,y,z-L*vi-.091)
            rings.append([(e[0]+dx*L*.304*width,e[1]+dy*L*.15*width,e[2]) for dx,dy in [(-1,0),(0,-1),(1,0),(0,1)]])
        row=[(0,.46),(.134,.11),(.33,.344),(.615,.418),(.817,.314),(.969,.085)]
        for k,(a,b) in enumerate(zip(rings,rings[1:])):
            for i in range(4):
                d1=(i+1)%4
                def tex(g,h):return (.5+[-1,0,1,0][h]*row[g][1],1-row[g][0])
                m.f([a[i],a[d1],b[d1],b[i]],'fish',[tex(k,i),tex(k,d1),tex(k+1,d1),tex(k+1,i)])
        m.lid(rings[-1],'fish',clip=(.38,.60,.1,.4))
        a,b=section(t-.061),section(t+.061)
        m.strip(prev,a,'rope',v=(.03,.37))
        m.strip(a,b,lambda i: 'rope' if i else None,v=(.03,.37))
        # Cut the tying points directly into the rope
        m.strip([a[1],a[0],b[0],b[1]],rings[0],'rope',v=(.15,.46))
        prev=b
    m.strip(prev,section(1),'rope',v=(.03,.37))
    m.lid(section(1),'rope',(1,2))

def cottage(B=False):
    m=Skin('house-b' if B else 'house-a')
    w,d,Z=(3.6,2.1,5.38) if B else (2.7,2,5.48)
    foot=foundation(m,B,w,d)
    facework(m,w,d,Z,B,foot)
    roof(m,w,d,Z,B)
    if B:drying(m,w,d)
    return m
