from sculpt import *

def quadface(m,a,b,c,d,art,clip=(0,1,0,1)):
    m.f([a,b,c,d],art,strip_uv(*clip))
def brick(i):
    return ((i%2)*.5,(i%2+1)*.5,((i//2+1)%2)*.5,((i//2+1)%2+1)*.5)
def coping(m,fromloop,toloop,art,n,v=(.06,.94)):
    for j in range(8):
        k=(j+1)%8
        N=1 if j%2 else n
        for i in range(N):
            p=i/N;q=(i+1)/N
            a,b,c,d=fromloop[j],fromloop[k],toloop[k],toloop[j]
            quadface(m,mix(a,b,p),mix(a,b,q),mix(d,c,q),mix(d,c,p),art,(.08,.32,*v) if j%2 else (0,1,*v))
def battlement(m,base,R,z,h,n):
    prev=base
    for r,u,b,art,v in [(R-.14,z,.235,'shade',(.05,.37)),(R,z+.088,.245,'rim',(.02,.36)),(R,z+h-.066,.21,'rim',(.36,.8)),(R-.076,z+h,.175,'rim',(.8,1))]:
        a=xyloop(r,r,b,u)
        if prev:coping(m,prev,a,art,n,v)
        prev=a
    return prev
def portal(m,side,w,y,z0,z1,mini=False):
    m.rot=side
    if mini:
        low,hi,r=9.7,11,.255
    else:low,hi,r=1.615,4.45,.89
    a=arch(0,-y,low,hi,r,r*.94)
    for p,q,dep,dy,material in [(0,.067,.042,-.018,'ink'),(.067,.154,.109,-.065,'brick'),(.154,.214,.129,-.011,'rim'),(.214,.253,.068,.01,'ink')]:
        b=arch(0,-y-dep,low+p*.18,hi-p,r-p,r*.94-p)
        m.strip(a,b,material,lambda i:(.12,.94),(.16,.78))
        a=b
        if mini and p>.06:break
    if not mini:
        m.lid(a,'tide',(0,2))
    else:
        m.lid(a,'pane',(0,2),(.312,.655,.16,.86))
    border=[(-w,-y,z0),(w,-y,z0),(w,-y,z1),(-w,-y,z1)]
    edge=arch(0,-y,low,hi,r,r*.94)
    m.panel(border,'shade' if mini else 'rock',lambda p:((p[0]+w)/2/w,(p[2]-z0)/(z1-z0)),[edge])
    m.rot=0

def courses(m,levels,widths,arts,n,opening=None,offset=0):
    # Stagger the course joints across the arrises. One cut stone wraps every corner.
    last=None
    for i,(lo,hi) in enumerate(zip(levels,levels[1:])):
        art=arts[i];mid=(lo+hi)/2;w=widths[i]
        s=(1 if (i+offset)%2 else -1)
        def row(z,r,b):
            points=[]
            for side in range(4):
                xs=[-r+b]+[-r+2*r*j/n+s*(.315 if side%2 else -.315) for j in range(1,n)]+[r-b]
                if opening and side in opening[0]:
                    t=n//2;xs[t]=0;xs[t-1]=-opening[1];xs[t+1]=opening[1]
                for j,x in enumerate(xs):
                    dz=.034*sin(4.41*side+1.9*j+z) if z==mid else 0
                    points.append(rotate((x,-r,z+dz),side))
            return points
        if last is None:
            last=row(lo,widths[0]-.048,.141)
            bottom=last
        else:last=row(lo,min(widths[i-1],w)-.039,.141)
        middle=row(mid,w+.018,.215+.015*s)
        end=row(hi,min(w,widths[min(i+1,len(widths)-1)])-.039,.141)
        for j in range(len(last)):
            k=(j+1)%len(last);side,u=divmod(j,n+1)
            if opening and side in opening[0] and u in [n//2-1,n//2]:continue
            idx=(i*7+side*13+u*3)%4
            if u==n:idx=(i*7+side*13)%4
            l,h,e,f=brick(idx)
            if u==0:l+=.167
            if u==n-1:h-=.166
            if u==n:l,h=l+.11,h-.11
            if (i+side)%2:l,h=h,l
            for a,b,vt,vb in ([(last,middle,e,e+.244),(middle,end,e+.244,f)] if (i==3 and n==6 and not opening) else [(last,end,e,f)]):
                quadface(m,a[j],a[k],b[k],b[j],art,(l,h,vt,vb))
        last=end
    if opening:
        sides,gap=opening
        for side in sides:
            # return the cut reveal ends to one straight edge
            for s in (-1,1):
                pos=side*(n+1)+n//2+s
                for i,(lo,hi) in enumerate(zip(levels,levels[1:])):
                    r=widths[0]-.048
                    def pt(z,b):return rotate((s*gap,-b,z),side)
                    p1=pt(lo,r if not i else min(widths[i-1:i+1])-.039)
                    p2=pt((lo+hi)/2+.034*sin(4.41*side+1.9*(n//2+s)+(lo+hi)/2),widths[i]+.018)
                    p3=pt(hi,min(widths[i:i+2])-.039)
                    f1=pt(lo,r-.085);f2=pt(hi,r-.085)
                    m.f([p1,p3,f2,f1],'brick',[(.18,.01),(.18,.99),(.0,.99),(0,.01)])
            r=widths[0]-.048
            for z,back in [(levels[0],r),(levels[-1],widths[-1]-.039)]:
                m.f([rotate((x,-y,z),side) for x,y in [(-gap,back),(gap,back),(gap,r-.085),(-gap,r-.085)]],'rim')
            portal(m,side,gap,r-.085,levels[0],levels[-1],len(sides)>1)
    return ([bottom[i] for i in range(len(bottom)) if i%(n+1) in (0,n)],[last[i] for i in range(len(last)) if i%(n+1) in (0,n)])

def seamark():
    m=Skin('seamark')
    lo,p=courses(m,[-3.005,-1.85,-.7,.45,1.6],[3.60,3.66,3.60,3.66],['moss']*4,6)
    q,a=courses(m,[1.6,2.5,3.4,4.3,5.15],[3.435,3.46,3.408,3.46],['rock','rock','rock','shade'],6,([0],1.195))
    coping(m,p,q,'rim',3,(.51,.94))
    shoulder=battlement(m,a,4,5.15,.30,3)
    q,p=courses(m,[5.45,6.26,7,7.75,8.4,9.05,9.57],[2.53,2.56,2.53,2.596,2.596,2.586],['rock']*3+['coral']*2+['rock'],4)
    coping(m,shoulder,q,'sand',4)
    b,a=courses(m,[9.57,10.43,11.35],[2.595,2.56],['rock','shade'],4,([0,1,2,3],.574))
    # exactly shared course edges
    crown=battlement(m,a,3,11.35,.30,2)
    roof=xyloop(2.06,2.06,.235,14.8)
    feet=[];tops=[]
    for side in range(4):
        cx,cy,_=rotate((1.60,-1.60,0),side)
        prev=None
        for i,(z,w,material) in enumerate([(11.65,.368,'rim'),(11.91,.293,'rim'),(12.78,.298,'rock'),(13.6,.285,'rock'),(14.46,.307,'rock'),(14.80,.371,'brick')]):
            ring=xyloop(w,w,.086,z,cx,cy)
            if prev:
                for j in range(8):
                    k=(j+1)%8
                    box=brick((i+j//2)%4) if material=='rock' else (.04,.93,.03,.94)
                    quadface(m,prev[j],prev[k],ring[k],ring[j],material,box)
            else:feet.append(ring)
            prev=ring
        tops.append(prev)
    plankfloor(m,crown,feet,'sand',[-2.924,-1.05,1.05,2.924],[-2.924,-1.05,1.05,2.924])
    plankfloor(m,roof,tops,'shade',2,2)
    a=battlement(m,None,2.20,14.80,.40,1)
    # bottom edge of the cornice
    b=xyloop(2.06,2.06,.235,14.8)
    # roof soffit and edge share vertices
    
    roof_tiles(m,a,'sand',2)
    m.bar((0,-1.397,14.70),(0,1.397,14.70),.121,'wood',6,caps=3)
    # shells at the tide line
    for side in range(4):
        m.rot=side
        for k,(u,z,r) in enumerate([(-2.47,.95,.254),(1.14,.62,.187)][:1+side%2]):
            c=(u*(-1 if side%2 else 1),-3.572,z+.092*sin(4*k+side))
            a=front(c,r,6);b=front(c,r*.68,6,-r*.852,.061)
            for j in range(6):
                h=(j+1)%6
                m.f([a[j],a[h],b[h],b[j]],'shellfish',posuv(c,r))
            m.f(b,'shellfish',posuv(c,r))
    m.rot=0;m.turn()
    return m

def gate():
    m=Skin('gate')
    # extruded continuous arch with articulated jambs and a stepped crown
    def ring(cx,z,r,y,ch):
        return xyloop(r,y,ch,z,cx)
    starts=[]
    for k,s in enumerate([-1,1]):
        cx=s*2.30
        prev=None
        for i,(lo,hi) in enumerate(zip([-1.005,-.18,.64,1.6,2.25],[ -.18,.64,1.6,2.25,2.905])):
            art='moss' if i<3 else 'rock'
            if not prev:prev=ring(cx,lo,.996,.67,.13)
            a=ring(cx,lo+.11,1.044,.715,.114)
            b=ring(cx,hi-.086,1.02+.033*sin(i*4),.701,.128)
            c=ring(cx,hi,.982,.662,.135)
            for j in range(8):
                l=(j+1)%8
                u,v,f,g=brick((i+j//2+3*k)%4)
                if j%2:u,v=u+.36,v
                for p,q,t,tt in [(prev,a,0,.11),(a,b,.11,.91),(b,c,.91,1)]:
                    quadface(m,p[j],p[l],q[l],q[j],art,(u,v,f+t*.5,f+tt*.5))
            prev=c
        starts.append(prev)
    # shoulders, soffit and arch stones
    for s in (-1,1):
        cx=s*2.30
        def path(x,z,y):return (s*x,y,z)
        inner=[(1.318,2.905),(1.131,3.267),(.981,3.45),(.729,3.68),(.525,3.8)]
        outer=[(1.915,2.905),(1.78,3.391),(1.549,3.703),(1.202,3.967),(.755,4.088)]
        for sy in (-1,1):
            a=[path(x,z,sy*.64) for x,z in inner]
            b=[path(x,z,sy*(.675 if z==4.088 else .736)) for x,z in outer]
            c=[path(x,z,sy*.736) for x,z in inner]
            for i in range(4):
                quadface(m,c[i],c[i+1],b[i+1],b[i],'brick')
                quadface(m,c[i],c[i+1],a[i+1],a[i],'rim')
            # dressed block either side of arch
            # bridge the springing to the cap of the pier
            m.f([path(1.318,2.905,sy*.527),path(1.453,2.905,sy*.662),path(3.147,2.905,sy*.662),b[0],c[0],a[0]],'brick',lambda p:((abs(p[0])-1.318)/1.9,(abs(p[1])-.45)*2.9))
            m.f([path(0,3.8,sy*.64),c[4],a[4]],'brick',[(.03,.3),(.76,.55),(.76,.3)])
            e=path(3.147,2.905,sy*.662);f=path(3.191,4.088,sy*.675)
            g=path(2.031,4.088,sy*.675)
            m.f([b[0],b[1],b[2],g,f,e],'rock',lambda p:((abs(p[0])-1.53)/1.69,(p[2]-2.905)/1.183))
            m.f([b[2],b[3],b[4],g],'brick',lambda p:((abs(p[0])-.74)/1.4,(p[2]-3.64)/.51))
            quadface(m,c[4],b[4],path(0,4.088,sy*.675),path(0,3.80,sy*.64),'rim')
        for i in range(4):
            q=[path(*inner[k],v) for k,v in [(i,-.64),(i+1,-.64),(i+1,.64),(i,.64)]]
            m.f(q,'shade',strip_uv(*brick(i)))
        for i,sign in enumerate([-1,1]):
            pts=[path(x,z,sign*y) for x,z,y in [(3.147,2.905,.662),(3.282,2.905,.527),(3.356,4.088,.51),(3.191,4.088,.675)]]
            m.f(pts,'brick')
        m.f([path(x,z,y) for x,z,y in [(3.282,2.905,-.527),(3.282,2.905,.527),(3.356,4.088,.51),(3.356,4.088,-.51)]],'rock',strip_uv(*brick(0)))
    m.f([(-.525,-.64,3.8),(.525,-.64,3.8),(.525,.64,3.8),(-.525,.64,3.8)],'shade')
    prev=xyloop(3.356,.675,.165,4.088)
    for i,(x,y,r,z,mat) in enumerate([(3.4,.711,.173,4.20,'rim'),(3.397,.709,.152,4.75,'brick'),(3.313,.628,.13,4.9,'rim'),
        (1.71,.605,.13,4.9,'sand'),(1.655,.614,.095,5.301,'rock'),(1.55,.585,.083,5.387,'rim'),
        (1.103,.583,.112,5.387,'sand'),(1.097,.575,.1,5.754,'brick'),(.986,.528,.09,5.85,'rim')]):
        a=xyloop(x,y,r,z)
        if i==1:
            for j in range(8):
                k=(j+1)%8
                if j in [0,4]:
                    for u,v in zip([0,.206,.376,.5,.624,.794],[.206,.376,.5,.624,.794,1]):
                        q=[mix(prev[j],prev[k],u),mix(prev[j],prev[k],v),mix(a[j],a[k],v),mix(a[j],a[k],u)]
                        if u in (.376,.5) and not j:
                            b=[(x,-.823,z) for x,_,z in q]
                            m.strip(q,b,lambda i:None if i==(1 if u==.376 else 3) else 'rim',lambda i:(.02,.83),(.2,.45))
                            m.f(b,'boat' if u==.376 else 'horn')
                        else:m.f(q,'brick')
                else:m.f([prev[j],prev[k],a[k],a[j]],'brick')
        else:coping(m,prev,a,mat,3 if i<4 else 2)
        prev=a
    m.lid(a,'sand')
    return m

def room():
    m=Skin('room')
    # solid floor, recessed barrel vault, and the passage in one skin
    A=2.48;Y=-3.03
    bot=-1.355
    def block(a,b,c,d,art,n=2,k=1):
        for j in range(n):
            p,q=mix(a,b,j/n),mix(a,b,(j+1)/n)
            r,s=mix(d,c,j/n),mix(d,c,(j+1)/n)
            for i in range(k):
                path=[mix(p,r,i/k),mix(q,s,i/k),mix(q,s,(i+1)/k),mix(p,r,(i+1)/k)]
                if art=='moss':
                    # avoid repeating the shell pairs back-to-back
                    if dist(a,b)<.32:
                        m.f(path,art,strip_uv(.205,.325,0,1))
                    else:
                        uv0,uv1=(.49,1) if (j+int(a[2]>0))%3==1 else (0,.99)
                        m.f(path,art,strip_uv(uv0,uv1,.5 if j==1 and a[2]<0 else 0,1))
                else:m.f(path,art,strip_uv(0 if j%2==0 else 1,1 if j%2==0 else 0))
    prev=None
    for z,r,bevel,art in [(bot,3.03,.159,'moss'),(.06,3.03,.159,'moss'),(1.6,3.03,.159,'moss'),(2.85,3.03,.159,'rock')]:
        ring=xyloop(r,r,bevel,z)
        if prev:
            for j in range(8):
                k=(j+1)%8
                if j==0 and z>.06:continue
                block(prev[j],prev[k],ring[k],ring[j],art,1 if j%2 else 3)
        prev=ring
    def cross(y,small):
        pts=[(1.34,.06),(1.34,1.96),(1.16,2.225),(.91,2.56),(.56,2.76),(.36,2.84)]
        if not small:pts=[(A,.06),(A,1.95),(2.16,2.36),(1.61,2.67),(.94,2.862),(.36,2.916)]
        return [(u,y,h) for u,h in pts]+[(-u,y,h) for u,h in pts[::-1]]
    inside=cross(-A,False);back=cross(A,False)
    lower=cross(Y,True);inner=cross(-A,True)
    # reveal for rolling shutter
    m.strip(lower,inner,lambda j:'moss' if j in (0,10) else 'brick',lambda j:(.02,.92),closed=False)
    for j in range(11):
        art='shade' if j in (0,10) else 'brick'
        block(inside[j],back[j],back[j+1],inside[j+1],art,3)
    block(back[0],back[-1],inside[-1],inside[0],'sand',2,2)
    block(inner[-1],inner[0],lower[0],lower[-1],'sand',1)
    for j in range(5):
        for s in (-1,1):
            a=j if s<0 else -1-j
            b=j+1 if s<0 else -2-j
            quadface(m,inner[a],inner[b],inside[b],inside[a],'shade',brick(1))
    m.f([inner[5],inner[6],inside[6],inside[5]],'brick')
    # rear wall
    for j in range(3):
        x0=-A+j*2*A/3;x1=x0+2*A/3
        quadface(m,(x0,A,.06),(x1,A,.06),(x1,A,1.95),(x0,A,1.95),'shade')
    m.f(back[1:-1],'shade',lambda p:(.5+p[0]/(2*A),(p[2]-1.95)))
    # stepped front and individual arch stones
    for s in (-1,1):
        def pt(x,z,y=Y):return (x*s,y,z)
        outline=[pt(1.645,.06),pt(1.645,1.96),pt(1.52,2.335),pt(1.36,2.564),pt(1.15,2.741),pt(1.,2.85)]
        for j in range(5):
            k=j if s==1 else -1-j;l=j+1 if s==1 else -2-j
            quadface(m,lower[k],lower[l],outline[j+1],outline[j],'brick' if j else 'moss')
        for z,t,x,mat in [(.06,1.6,1.645,'moss'),(1.6,1.96,1.645,'brick')]:
            quadface(m,pt(x,z),pt(2.871,z),pt(2.871,t),pt(x,t),mat)
        m.f(outline[1:]+[pt(2.871,2.85),pt(2.871,1.96)],'rock',lambda p:((abs(p[0])-1)/1.871,(p[2]-1.96)/.89))
    # keystone 
    m.f([lower[5],lower[6],(-1,Y,2.85),(1,Y,2.85)],'rim')
    cap=prev
    for r,z,mat in [(3.196,2.973,'shade'),(3.20,3.606,'brick'),(3.08,3.727,'rim'),(2.85,3.77,'sand')]:
        ring=xyloop(r,r,.187,z)
        if mat=='brick':
            for j in range(1,8):
                k=(j+1)%8
                block(cap[j],cap[k],ring[k],ring[j],mat,1 if j%2 else 4)
            for x0,x1 in [(-1,-.147),(-.147,.147),(.147,1)]:
                q=[mix(cap[0],cap[1],.5+x0/2),mix(cap[0],cap[1],.5+x1/2),mix(ring[0],ring[1],.5+x1/2),mix(ring[0],ring[1],.5+x0/2)]
                if x0==-.147:
                    b=[(x,-3.323,z) for x,y,z in q]
                    m.strip(q,b,'brick',lambda i:(.05,.8))
                    m.f(b,'shell')
                else:block(*q,'brick',2)
        else:coping(m,cap,ring,mat,3)
        cap=ring
    roof_tiles(m,cap,'sand',3)
    # two timber shelves. parcel stamp is on the visible face
    for i,z in enumerate([.66,1.375]):
        a=xyloop(1.843,.32,.065,z,0,2.16);b=[atz(v,z+.13) for v in a]
        m.strip(a,b,'bar',lambda j:(.01,.99),(.05,.47))
        m.lid(b,'deck');m.lid(a,'ink')
    for x,z,r,h in [(-.925,.79,.349,.433),(.994,.79,.387,.47),(-.289,1.505,.417,.425),]:
        a=xyloop(r,.222,.054,z,x,2.104)[:3]+xyloop(r,.222,.054,z,x,2.104)[4:7];b=[atz(p,z+h) for p in a]
        m.strip(a,b,lambda i:'post' if not i else 'wood',lambda i:(0,1) if i==0 else (.01,.48))
        m.lid(b,'post')
    return m
