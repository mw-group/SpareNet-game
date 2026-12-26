import sys,os
sys.path.insert(0,os.path.abspath('refs'))
from rig import *
from math import pi
tau=2*pi
class Surface:
    def __init__(self,name):
        self.name=name; self.P=[];self.W=[];self.faces=[];self.uv=[];self.tags=[]
    def vert(self,p,w):
        self.P.append(np.array(p))
        if type(w)==str:w={w:1.}
        w={a:b for a,b in w.items() if b>1e-6}
        assert len(w)<=4 and abs(sum(w.values())-1)<.0001, w
        self.W.append(w)
        return len(self.P)-1
    def patch(self,ids,uv,tag):
        self.faces.append(ids);self.uv.append(np.array(uv));self.tags.append(tag)
    def strip(self,a,b,tag,rect,start=0,count=None,skip=(),indices=None):
        n=len(a)
        x,y,x1,y1=rect
        m=count or n
        r=np.linspace(x,x1,m+1) if indices is None else x+(x1-x)*np.array(indices)
        for j in range(m):
            i=(start+j)%n;l=(i+1)%n
            if i in skip:continue
            self.patch([a[i],a[l],b[l],b[i]],[(r[j],y),(r[j+1],y),(r[j+1],y1),(r[j],y1)],tag)
    def disk(self,a,tag,ctr,rx,ry):
        self.patch(a,[ctr+v(rx*sin(t),ry*cos(t)) for t in np.arange(len(a))*tau/len(a)],tag)
    def tris(self):return sum(len(f)-2 for f in self.faces)
def pair(a,b,u):
    return {a:1-u,b:u}
def body():
    m=Surface('body')
    # Twenty-eight meridians. The cloth hangs from an offset fastening and
    # alternates box pleats with narrower underfolds.
    # height, half width, front, back, pleat amplitude, painted atlas row
    coat=[(139,370,240,253,1,587),(186,360,239,255,.96,567),
        (353,351,217,248,.93,510),(525,336,206,227,.83,451),
        (707,311,173,205,.63,378),(858,292,155,189,.48,322),
        (973,267,151,178,.29,279),(1100,239,136,152,.18,229),
        (1215,221,136,139,.10,189),(1321,204,138,134,.05,145),
        (1412,198,122,119,0,107),(1488,174,83,105,0,76),
        (1503,133,82,100,0,59),(1552,172,111,136,0,40),
        (1543,145,86,116,0,32),(1517,64,58,61,0,18),
        (1556,48,56,51,0,6)]
    T=[]
    folds=[-41,33,5,-39,29,3,-28,24,3,-39,33,9,-31,35,-21,17,-35,24,3,-41,30,-13,-38,35,-18,24,32,-13]
    for i,(z,w,d,b,g,at) in enumerate(coat):
        a=[]
        for j in range(28):
            k='R' if j<=14 else 'L'
            t=j*tau/28
            f=folds[j]*g
            q=t+.033*g*sin(5*t+z*.005)+.027*sin(z*.005+t)*g
            u,l=sin(q),cos(q)
            x=(w+f)*u; y=(d if l>0 else b)*l+f*l;zz=z
            zz+=g*(14*sin(5*t+z*.013)+14*sin(9*t-.3)+9*cos(t))
            x+=g*12*cos(z*.008)
            if i<=1:zz+=13*cos(3*t)+7*sin(11*t)+5*sin(7*t+.8)
            if i==3:x+=15*sin(3*t+.2)
            if i==4:y+=12*cos(4*t)+25*max(l,0)**3
            if i>=7 and i<12:
                y+=max(0,l)**4*([0,6,10,6,2][i-7])*(sin(6*t)**2*2-1)
            if i==11:
                zz-=26*abs(u)**3+66*max(0,l)**4
                y+=41*max(0,l)**3
            if i==8:
                x*=1-.40*abs(u)**3
                zz+=85*abs(u)**3
            if i==7:x*=1-.19*abs(u)**4
            if i in (9,10):
                x*=1-[.49,.382][i-9]*abs(u)**3
                y+=.28*y*abs(u)**4
            if i in [12,13,14,15]:
                # collar points angle forward on either side of the shirt opening
                h=max(l,0)**4
                zz+=[-54,-88,-68,-19][i-12]*h+u*[0,11,11,2][i-12]
                if i in (13,14):
                    zz-=max(0,-l)*25
                    y+= (40 if i==13 else 36)*max(0,l)**3
                    if j in [3,25]:x*=1.23;y+=17;zz+=9
                if i==12:y+=38*h
            if i==16:y+=13
            if i<=5:
                b1=[0,.04,.115,.215,.38,.78][i]
                kn=[0,.04,.187,.45,.46,.12][i]*smooth((l+.22)/1.06)
                wt={'skirtF':1-b1-kn,'skirtB':b1,'cape2':kn}
            elif i==6:
                wt=pair('hips','skirtB',.57)
            elif i<10:
                wt=pair('spine','chest',smooth((z-1110)/210))
                if l<-.4:wt=pair('spine','cape1',smooth((z-1095)/230))
            elif i<=12:
                wt=pair('chest','shoulder'+k,smooth((abs(x)-66)/120)*[.73,.83,.32][i-10])
            elif i<=14:wt={'chest':1}
            elif i==15:wt=pair('chest','neck',.58)
            else:wt=pair('neck','head',.43)
            a.append(m.vert(v(x,y,zz)*.001,wt))
        if i:
            skip=[5,6,7,8,19,20,21,22] if 9<=i<=11 else []
            for tag,x0,j0 in [('front',6,-7),('back',359,7)]:
                m.strip(T[-1],a,tag,(x0,coat[i-1][-1],x0+341,at),j0,14,skip)
        T.append(a)
    print('coat',m.tris())
    # cranial planes, determined from the front and profile ink studies
    # portrait ordinate, half width, facial depth, back, bridge, outer alae
    cranium=[(711,34,106,41,1,0),(667,52,113,51,0,0),(603,66,110,62,0,0),
        (563,69,119,70,1,0),(523,71,116,74,9,2),(486,74,113,78,39,16),
        (438,76,111,81,44,15),(391,77,110,84,34,6),(347,76,105,89,25,1),
        (300,75,114,90,14,0),(246,74,122,88,3,0),(178,69,116,79,0,0),
        (114,58,103,66,0,0),(70,41,83,44,0,0),(47,20,57,10,0,0)]
    prev=T[-1];head=[]
    for i,(py,w,d,b,n,h) in enumerate(cranium):
        a=[]
        for j in range(28):
            t=min(j,28-j);s=1 if j<=14 else -1
            u=[0,.125,.256,.44,.689,.883,.97,1][t] if t<=7 else sin((14-t)*pi/14)
            x=u*w; y=22+(d-22)*max(0,1-u*u)**.5 if t<7 else 22-(b+22)*max(0,1-u*u)**.5
            z=1547+(711-py)*.366
            if t<=6:
                y+=n*[1,.81,.175,0,0,0,0][t]+h*[0,0,1,.29,0,0,0][t]
                if 5<=i<=10:
                    y+=[4,6,3,-9,-7,2][i-5]*[0,.1,.64,1,.85,.1,0][t]
                if i<=3:
                    z+=max(0,u-.2)**1.4*[65,43,26,11][i]
            if t>=7:
                z+=max(0,1-i/4)*min(44,32+4*(t-7))
            if t>=6 and i>=4 and i<=11:
                # short clouds of hair over the ears, fuller on the left
                puff=[0,8,12,20,26,33,38,16][i-4]
                if i<9:puff*=smooth((t-7)/2)
                elif t==6:puff*=.16
                elif t==7:puff*=.75
                if i==10 and t in (8,10,13):puff+=12 if s>0 else 7
                if i==11 and t in (7,9):puff+=10
                if i==9 and t==9:puff+=9
                puff*=1+.09*sin(t*2.9+i*3.5+s)+.09*s
                x+=u*puff; y-=puff*max(0,(t-6)/8)
                if i>=9 and t>=7:z+=4.3*sin(2.76*t+s+i*.48)
                z+=puff*(.18+.21*sin(t*1.8+i*2+s))
            if i==0 and t>=5:y+=6
            if i==14:
                x=31*sin(t*tau/28)
                y=22+31*cos(j*tau/28)
                z-=3
            if i==13:
                x=.45*x+.55*46*sin(t*tau/28)
                y=.45*y+.55*(22+54*cos(t*tau/28))
            a.append(m.vert(.001*v(s*x,y,z),pair('neck','head',.88 if i==0 and t>4 else 1)))
        # front texture coordinates include extra space for temples and bridge
        for x0,y0,y1,tag,start in [(712,6,268,'face',-7),(712,281,448,'hair',7)]:
            h0=736 if i==0 else cranium[i-1][0]
            def row(y):return y0+(y1-y0)*(y-47)/689
            cuts=[0,.06,.139,.231,.325,.395,.454,.5,.546,.605,.675,.769,.861,.94,1] if tag=='face' else None
            m.strip(prev,a,tag,(x0,row(h0),1018,row(py)),start,14,[6,7,20,21] if 5<=i<=9 else [],cuts)
        prev=a;head.append(a)
    pole=m.vert(v(0,.022,1.795),'head')
    for j,a in enumerate(prev):
        m.patch([pole,a,prev[(j+1)%28]],[(897,710)]+[v(897,710)+v(23*sin(t*tau/28),16*cos(t*tau/28)) for t in [j,j+1]],'bald')
    for s in (1,-1):
        def pt(h,j):return head[h][(s*j)%28]
        prev=[pt(4,j) for j in [6,7,8]]+[pt(h,8) for h in range(5,10)]+[pt(9,j) for j in [7,6]]+[pt(h,6) for h in [8,7,6,5]]
        for ring in range(2):
            a=[]
            for j in range(14):
                t=(j-1)*tau/14
                e=sin(t);c=cos(t)
                x=91-5*c+8*(1-c*c)+ring*(7+7*(1-c*c))
                y=18-20*e-9*ring
                z=1656-40*c+s*3+3*ring*c
                if j in (0,1,2):x-=2
                a.append(m.vert(.001*v(x*s,y,z),'head'))
            x0=712 if s>0 else 787
            m.strip(prev,a,'earR' if s>0 else 'earL',(x0,460+ring*29,x0+63,489+ring*29))
            prev=a
        m.patch(a,[(x0+31-29*sin((j-1)*tau/14),538+8*cos((j-1)*tau/14)) for j in range(14)],'earEdge')
    print('plus skull',m.tris())
    for k,s in sides.items():
        # sleeve graft: 14-point perimeter of a deleted shoulder panel
        def p(h,j):return T[h][(7*s+j*s)%28]
        prev=[p(8,j) for j in range(-2,3)]+[p(h,2) for h in [9,10]]+[p(11,j) for j in [2,1,0,-1,-2]]+[p(h,-2) for h in [10,9]]
        U='arm'+k;F='fore'+k;H='hand'+k;D='fingers'+k
        A,E=bones[U][1:];W=bones[F][2]
        up=v(.642788*s,0,.766044)
        # measured from sleeve head, generous dropped armscye, ridges across the elbow, hanging cuff
        specs=[(112,116,102,668),(173,110,103,700),(243,93,96,735),(277,112,107,756),
            (315,100,90,781),(359,118,101,806),(399,91,95,828),(455,105,103,856),
            (502,94,96,881),(568,105,97,915),(622,104,104,940),(589,68,67,950),
            (601,31,41,958),(655,28,43,973),(677,24,40,984),(706,19,36,998),(730,11,31,1016)]
        base=6 if s>0 else 300
        last=600
        rows=[]
        for i,(d,r,w,at) in enumerate(specs):
            a=[]
            for j in range(14):
                t=(j-2)*pi/7
                c=-cos(t);l=-sin(t)
                e=d
                if i<=11:
                    e+=-c*[0,12,27,-18,1,30,-18,-28,-11,6,11,9][i]+l*[2,18,6,-20,3,15,22,-12,-8,-1,0,0][i]
                    e+=7*sin(t*3+i*.49+s)
                    rr=r+11*sin(t*4+i*.57)+4*sin(t*6-i)
                    ww=w+6*sin(t*3+i*.85+s)
                    h=rr*c;f=ww*l
                    if i<=2:h+=[18,42,14][i]*max(0,-c)+7
                else:
                    h=r*c;f=w*l
                    h-=[0,1,3,10,20][i-12]
                    if i>=14:e-=5-6*l+3*cos(4*t)
                    if i in (12,13,14) and j in (12,13):
                        f+=7;h-=6
                ctr=A+(E-A)*e/315 if e<=315 else E+(W-E)*(e-315)/267
                pos=ctr+.001*(up*h+Y*f)
                if i==1:pos+=(s*X*.012+.01*Y)*max(-c,0)
                if i==0:
                    wt=pair('shoulder'+k,U,.54)
                    pos+=.023*s*X+(.009*s*X-.022*Y+.019*Z)*max(0,-c)-.023*s*X*max(0,c)**2
                
                elif i<=7:wt=pair(U,F,smooth((e-223)/186))
                elif i<=11:wt=pair(F,(H if i==11 else 'grip'+k),[.07,.36,.94,.97][i-8])
                elif i==12:wt={H:1}
                else:wt=pair(H,D,smooth((e-655)/42))
                a.append(m.vert(pos,wt))
            m.strip(prev,a,'sleeve'+k,(base,last,base+282,at),0,skip=[11,12] if i==14 else [])
            rows.append(a)
            prev=a;last=at
        m.disk(a,'nails',v(961,700+(1-s)*13),21,8)
        thumb=[rows[13][j] for j in (11,12,13)]+[rows[14][j] for j in (13,12,11)]
        bx=617 if s>0 else 749
        for i in range(2):
            a=[]
            for j in range(6):
                t=(j-1)*pi/3
                radius=14-i*4
                a.append(m.vert(W+.001*(unit(W-E)*(89+i*20-radius*cos(t))+Y*(59-i*4+radius*.58*cos(t))+up*(-4-i*14-radius*sin(t))),H))
            m.strip(thumb,a,'thumb',(bx,627+i*15,bx+79,642+i*15))
            thumb=a
        m.disk(a,'thumbTip',v(bx+39,671),28,4)
    print('with arms',m.tris())
    for k,s in sides.items():
        a=[]
        x0=594 if s==1 else 812
        for i,(z,cy,rx,ry,at) in enumerate([(204,1,46,48,746),(106,0,41,47,783),(78,1,53,58,798),(68,19,56,91,811),(53,66,64,133,836),(23,66,66,141,851),(0,66,62,137,863)]):
            prev=a;a=[]
            for j in range(10):
                t=(j-5)*pi/5;u=sin(t);l=cos(t)
                x=rx*u*(1+.12*l)
                zz=z-max(0,l)**2*[0,7,12,10,4,0,0][i]+(6*max(0,l)**2 if i==6 else 0)
                y=cy+ry*l
                a.append(m.vert(.001*v(s*(87+x),y,zz),pair('shin'+k,'foot'+k,smooth((200-z)/94)) if i<3 else pair('foot'+k,'toe'+k,smooth((y-115)/62))))
            if i:m.strip(prev,a,'shoe',(x0,last,x0+206,at))
            last=at
        m.disk(a,'sole',v(x0+103,875),100,4)
    print('body',m.tris())
    return m

loadOffset=v(0,.322,-.052)
boxPos=v(0,.55,.15)
def cube(load=False):
    m=Surface('load' if load else 'block')
    idx={}
    for a in (-1,1):
        for b in (-1,1):
            for c in (-1,1):
                sign=v(a,b,c)
                for j in range(3):
                    p=sign*(.137+.013*np.eye(3)[j])
                    idx[tuple(sign)+(j,)]=m.vert(bones['chest'][1]+loadOffset+pitch(-90)@p if load else boxPos+p,'chest' if load else 'root')
    def face(ps,j):
        x0,y0=[(595,894),(666,894),(737,894),(808,894),(879,894),(950,894)][j]
        m.patch(ps,[(x0,y0),(x0+60,y0),(x0+60,y0+100),(x0,y0+100)],'lead'+str(j))
    for j in range(3):
        k=(j+1)%3;l=(j+2)%3;A,B,C=np.eye(3)[[j,k,l]]
        for s in [-1,1]:
            face([idx[tuple(A*s+B*d+C*e)+(j,)] for d,e in [(-1,-1),(1,-1),(1,1),(-1,1)]],2*j+(s>0))
            for w in [-1,1]:
                start=595+35*(4*j+(s>0)*2+(w>0))
                m.patch([idx[tuple(A*s+B*w+C*d)+(e,)] for d,e in [(-1,j),(-1,k),(1,k),(1,j)]],
                        [(start,1005),(start,1017),(start+24,1017),(start+24,1005)],'wear')
    for a,b,c,j in idx:
        if j:continue
        x=720+35*((a>0)*4+(b>0)*2+(c>0))
        m.patch([idx[a,b,c,u] for u in range(3)],[(x,576),(x+20,576),(x+10,587)],'wear')
    return m

def frame():
    m=Surface('frame')
    # mortised carrier, a single band with short stiles above and below rails
    def post(x,y,z):
        return m.vert(v(x+.028*(z-1.39)-.012,y-.094*(z-1.19)-.036,z-.042*x),'chest')
    grid={}
    xs=[-.25,-.211,.211,.25];zs=[1.173,1.203,1.239,1.854,1.89,1.923]
    def corner(i,j,k):
        key=(i,j,k)
        if key not in grid:grid[key]=post(xs[i],-.181-.034*k,zs[j])
        return grid[key]
    for k in range(2):
        for i in range(3):
            for j in range(5):
                if i==1 and j%2==0:continue
                x=594+k*133
                def uv(a,b):
                    return v(x+(xs[a]+.25)*242,598+(1.923-zs[b])*178)
                ab=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
                m.patch([corner(a,b,k) for a,b in ab],[uv(a,b) for a,b in ab],'timber')
    for h,line in enumerate([
        [(1,1),(2,1),(2,0),(3,0),(3,1),(3,2),(3,3),(3,4),(3,5),(2,5),(2,4),(1,4),(1,5),(0,5),(0,4),(0,3),(0,2),(0,1),(0,0),(1,0)],
        [(1,2),(1,3),(2,3),(2,2)]]):
        lengths=[0]
        for i,(a,b) in enumerate(line):
            c,d=line[(i+1)%len(line)]
            lengths.append(lengths[-1]+abs(xs[a]-xs[c])+abs(zs[b]-zs[d]))
        m.strip(*[[corner(*p,k) for p in line] for k in [0,1]],'sawn',(860,600+25*h,1018,613+25*h),indices=np.array(lengths)/lengths[-1])
    # folded, tied napkin over lower rail, scalloped fall, separate from timber
    prev=[]
    for i,(y,z,w,at) in enumerate([(-.15,1.195,.086,460),(-.154,1.257,.096,476),(-.221,1.265,.106,494),(-.245,1.214,.094,516),(-.243,1.063,.083,564)]):
        a=[]
        for j in range(6):
            u=[-1,-.22,1,1,.02,-1][j]
            drape=0 if j<3 else .022
            f=[0,0,.2,.8,1][i]
            a.append(post(.063+u*w,y+drape*[1,.6,-.4,-1,-1][i]-.006*(1-u*u)*f,z+drape*[0,.8,.89,0,0][i]-.022*u*f-.021*f*(1-u*u)))
        if i:m.strip(prev,a,'cloth',(862,last,1018,at),indices=[0,.18,.427,.49,.72,.94,1])
        if i in (0,4):m.disk(a,'ragEnd',v(650+33*i,695),28,5)
        prev=a;last=at
    for s in (-1,1):
        for i,(x,y,z) in enumerate([(.224,-.214,1.29),(.187,-.158,1.408),(.167,-.115,1.482),(.150,-.064,1.519)]):
            a=[]
            for j in range(4):
                t=tau*j/4+.785
                a.append(m.vert(v(x*s+.011*sin(t),y-.011*cos(t),z+.011*cos(t)),'chest'))
            if i:m.strip(prev,a,'cord',(858+(i-1)*52,649+(s+1)*11,858+i*52,661+(s+1)*11))
            prev=a
    print('frame',m.tris())
    return m
