"""Parametric masters, in metres. High and game versions share the engineering sections."""
from forge import *
import forge
def rectloop(cx,y,cz,w,h,num=1):
    corners=section((cx,y,cz),X,Z,w,h)
    return [a.lerp(b,j/num) for a,b in zip(corners,corners[1:]+corners[:1]) for j in range(num)]
def path(m,pts,r,k,axis,n=10,caps=(None,None),offset=0,terminal=None,stair=False):
    pts=list(map(V,pts));n=res(n)
    dirs=[(b-a).normalized() for a,b in zip(pts,pts[1:])]
    rings=[]
    for p,a,b in zip(pts,[dirs[0]]+dirs,dirs+[dirs[-1]]):
        A=(a+b).normalized().cross(axis)
        rings.append(circle(p,axis,A/max(.2,a.dot((a+b).normalized())),r,n,offset))
    if terminal:
        index,value=terminal
        for ring in [rings[0],rings[-1]]:
            for p in ring:p[index]=value
    if stair:
        for p in rings[0]:p.z=pts[0].z+.6*(p.y-pts[0].y)
    # Carry the same coating around each bend instead of starting a fresh
    # weathered strip at each short ring of the elbow.
    lengths=[(a-b).length for a,b in zip(pts,pts[1:])]
    start=0
    while start<len(lengths):
        stop=start+1
        while stop<len(lengths) and sum(lengths[start:stop+1])<1.825:stop+=1
        total=sum(lengths[start:stop]);prev=0
        for j in range(start,stop):
            t=prev+lengths[j]/total
            connect(m,rings[j],rings[j+1],k,prev,t,rep=2 if n%2==0 else 1)
            prev=t
        start=stop
    lid(m,rings[0],caps[0],offset);lid(m,rings[-1],caps[1],offset)

def fasten(m,base,N,r=.016,cap='bolt',n=6,height=.013):
    A=Y if abs(N.y)<.8 else X
    A=(A-N*A.dot(N)).normalized()
    B=A.cross(N)
    if height<.015 and r<.014:
        turn(m,base,A,B,[(r,0),(r*.94,height)],['iron'],n,(None,cap),rep=2)
    else:
        height=max(height,.0162)
        turn(m,base,A,B,[(r,0),(r,.0081),(r*.79,height)],['iron',brite],n,(None,cap),rep=2)
def shaft(m,p,D,profile,keys,n=16,caps=(None,None)):
    A=Y if abs(D.y)<.85 else X
    A=(A-D*A.dot(D)).normalized()
    turn(m,p,A,A.cross(D),profile,keys,n,caps,rep=2)
def boss(m,C,r,z,front=True):
    s=-1 if front else 1
    turn(m,C,X,Z,[(r,z),(r*.93,z+s*.012),(r*.68,z+s*.012),(r*.57,z+s*.021)],
         ['brass','brass','brass'],28,(None,('brass',.36,.1,.50,.90)),rep=4)
def vault():
    f=Part('frame');d=Part('leaf',(1.404,-.19,0));c=1.6*Z
    # Flange, machined shoulder, two sealing lands, journal and rear escutcheon.
    p=[(1.353,-.094),(1.373,-.119),(1.568,-.119),(1.585,-.111),(1.6,-.089),
       (1.6,-.054),(1.592,-.045),(1.592,.161),(1.6,.174),(1.6,.226),
       (1.579,.25),(1.379,.25),(1.353,.228)]
    turn(f,c,X,Z,p,[shade,dict(key='beam',rep=16),brite,chrome,'rim',shade,'iron',shade,'steel',brite,dict(key='beam',rep=16),chrome,'iron'],128,rep=8,close=True)
    # Continuous turning, running out from the drill seat then back in on the reverse.
    p=[(.168,-.229),(.181,-.221),(.197,-.221),(.22,-.205),(.22,-.149),
       (.239,-.137),(.239,-.113),(.325,-.113),(.355,-.088),(.355,-.041),
       (1.091,-.041),(1.102,-.058),(1.102,-.115),(1.121,-.136),(1.309,-.136),
       (1.335,-.122),(1.335,-.063),(1.322,-.051),(1.322,.167),(1.3,.187),
       (1.152,.187),(1.126,.164),(1.126,.103),(1.104,.088),(.351,.088),
       (.351,.168),(.331,.19),(.212,.19),(.19,.207),(.19,.2155),(.17,.229)]
    turn(d,c,X,Z,p,['brass','rubber',chrome,'steel',shade,chrome,'rim',brite,'iron',
         dict(key='well',rep=8,shift=res(8)),shade,'iron',chrome,dict(key='rim',rep=8),
         brite,'iron',shade,dict(key='steel',rep=8),chrome,'beam',chrome,shade,'iron',
         dict(key='well',rep=8,start=1,end=0,shift=res(8)),'iron',chrome,'rim',shade,chrome,brite],128,('dial','cap'),rep=8)
    boss(d,c,.067,-.229)
    # Captive studs with washers, bevelled hex head and exposed stud core.
    for i in range(12):
        a=i*tau/12;C=c+1.474*(X*cos(a)+Z*sin(a))
        turn(f,C,X,Z,[(.087,-.119),(.087,-.13),(.076,-.139)],['iron',chrome],16,rep=4)
        turn(f,C,X,Z,[(.076,-.139),(.076,-.168),(.066,-.178),(.031,-.178),(.026,-.186)],
             ['steel',brite,'steel',shade],6,(None,'bolt'),offset=a+.09,rep=2)
    # Smaller retaining screws on the outside track. Leave room for
    # the hinge knuckles at 3 o'clock on the front.
    for i in range(24):
        a=tau*(i+.5)/24
        pt=c+1.486*(X*cos(a)+Z*sin(a))
        if pt.x<1.29 or abs(abs(pt.z-1.6)-.45)>.226:
            fasten(f,pt-Y*.119,-Y,.017)

    for i in range(8):
        a=i*pi/4;A=X*cos(a)+Z*sin(a);B=Z*cos(a)-X*sin(a)
        # Forging with spread feet. No underside against drum.
        loops=[]
        for r,w,h in [(.355,.158,.067),(.49,.099,.049),(.861,.104,.05),(.879,.112,.063),(1.079,.166,.074)]:
            loops.append([c+A*r+B*t-Y*(.041+u) for t,u in [(-w/2,0),(-w/2,h-.01),(-w/2+.01,h),(w/2-.01,h),(w/2,h-.01),(w/2,0)]])
        extrude(d,loops,[[shade,chrome,('iron',.24,.025,.55,.974),chrome,shade,None],
              [shade,chrome,('iron',.04,0,.48,1),chrome,shade,None],[shade,brite,'iron',brite,shade,None],
              ['iron',gold,'yellow',gold,'iron',None]],shade,shade)
        for sign in (-1,1):
            fasten(d,c+A*1.044+B*.047*sign-Y*.113075,(-A*.055-Y).normalized(),.013,height=.011)
        for t in (.603,.802):
            fasten(d,c+A*t-Y*(.09+.001*(t-.49)/.371),(-Y-A*(.001/.371)).normalized(),.013,height=.012)
        # Eight sliding bolts seat in stepped housings.
        shaft(d,c+Y*.15,A,[(.061,.351),(.061,.388),(.051,.402),(.051,.844),(.06,.854),(.06,.887)],['iron',chrome,'steel',brite,shade],16)
        ll=[section(c+A*t+Y*.154,B,Y,w,h,.017) for t,w,h in [(.887,.173,.132),(.903,.203,.132),(1.083,.203,.132),(1.098,.175,.132)]]
        extrude(d,ll,[[None,chrome,shade,brite,chrome,brite,shade,chrome],[None,chrome,shade,brite,'iron',brite,shade,chrome],[None]+[chrome]*7],shade,shade)
        for sign in (-1,1):
            for t in (.938,1.048):fasten(d,c+A*t+B*.059*sign+Y*.22,Y,.014,height=.012)
        fasten(d,c+A*.28-Y*.113,-Y,.021)
        fasten(d,c+A*.269+Y*.19,Y,.018)
    # Turned wheel, registered ends on the bore of the rim.
    rim(d,c-Y*.184,.515,.04,'steel',96,16)
    for i in range(6):
        a=tau*i/6+pi/2;A=X*cos(a)+Z*sin(a);B=Z*cos(a)-X*sin(a)
        rings=[]
        for t,r in [(.22,.020),(.244,.027),(.257,.028),(.449,.028),(.461,.033),(.475,.033)]:
            ring=circle(c+A*t-Y*.184,B,Y,r,res(14))
            for p in ring:
                if t==.22:p+=A*(sqrt(.22**2-(p-c).dot(B)**2)-t+.00015)
                if t==.475:
                    rr=.515-sqrt(.04**2-(p.y+.184)**2)
                    p+=A*(sqrt(rr**2-(p-c).dot(B)**2)-t-.00095)
            rings.append(ring)
        extrude(d,rings,['iron',chrome,'steel',chrome,'iron'])
    for s in (-1,1):
        P=c+X*1.404-Y*.19+Z*.45*s
        shaft(d,P,Z,[(.051,-.102),(.059,-.091),(.059,.091),(.051,.102)],[chrome,'steel',chrome],24,('bolt','bolt'))
        for sign in (-1,1):
            shaft(f,P,sign*Z,[(.05,.105),(.059,.114),(.059,.175),(.048,.187),(.027,.187),(.027,.202)],
                  [chrome,'iron',chrome,'steel','iron'],20,('bolt','bolt'))
            p=P+Z*sign*.144
            beam(f,p+Y*.059,p+Y*.071,.059,.056,'steel',X,bevel=.009)
        loops=[section(P-X*t,Y,Z,.091,h,.016) for t,h in [(.059,.172),(.086,.178),(.454,.24),(.483,.231)]]
        extrude(d,loops,[[chrome,chrome,'iron',chrome,chrome,brite,('beam',.345,0,.65,1),brite]]*3,shade,shade)
        beam(d,(1.162,-.1445,P.z),(1.162,-.136,P.z),.093,.151,'iron',X,bevel=.009)
        for dx in (.118,.418):
            for sign in (-1,1):fasten(d,P-X*dx+Z*sign*.051-Y*.0455,-Y,.013,height=.012)
    save('vault-door',f,d)
def safe():
    f=Part('cage');d=Part('leaf',(.582,-.455,0))
    # The skin wraps from the rear recess, through the front seal, back inside.
    def casing(m,profile,keys):
        rings=[section((0,y,.983),X,Z,w,h,.026) for y,w,h in profile]
        for k,a,b in zip(keys,rings,rings[1:]):
            for i in range(8):
                j=(i+1)%8
                ps=[a[i],a[j],b[j],b[i]]
                if i%2:m.face(ps,shade if k=='panels' else k)
                elif k=='panels':
                    if i in (2,6):m.face(ps,'jade',[(0,1),(0,0),(1,0),(1,1)])
                    else:m.face(ps,'jade')
                else:m.face(ps,k)
        for loop,(_,w,h) in [(rings[0],profile[0]),(rings[-1],profile[-1])]:
            m.face(loop,'jade',[(.5+p.x/w,.5-(p.z-.983)/h) for p in loop])
    casing(f,[(.466,1.177,1.84),(.466,1.237,1.89),(.449,1.281,1.94),(.429,1.30,1.966),(-.333,1.30,1.966),
              (-.359,1.284,1.94),(-.38,1.236,1.90),(-.38,1.112,1.762),(-.349,1.09,1.74),(.316,1.09,1.74),(.325,1.058,1.707)],
           ['sash','iron','sash','panels','sash','iron','beam','steel','panels','sash'])
    casing(d,[(-.424,.961,1.588),(-.424,.983,1.61),(-.424,1.013,1.655),(-.424,1.041,1.683),(-.411,1.066,1.704),(-.4,1.075,1.714),(-.291,1.056,1.714),(-.271,1.04,1.68)],
           ['brass','iron','brass','rim','steel','iron','sash'])
    for z in (.397,1.57):
        p=V((.582,-.455,z))
        shaft(d,p,Z,[(.043,-.097),(.048,-.084),(.048,.084),(.043,.097)],[brite,'steel',brite],20,('bolt','bolt'))
        for s in (-1,1):
            shaft(f,p,Z*s,[(.042,.10),(.045,.11),(.045,.153),(.033,.161),(.022,.161),(.022,.174)],
                  [chrome,'iron',chrome,'steel','iron'],16,('bolt','bolt'))
            a=p+Z*.129*s+X*.004
            beam(f,a+Y*.045,a+Y*.075,.048,.052,chrome,X,bevel=.008)
        beam(d,p-X*.048,p-X*.21,.062,.168,[shade,chrome,None,chrome,shade,chrome,'iron',chrome],Y,(None,chrome),bevel=.011)
        for sz in (-1,1):fasten(d,p-X*.161+Z*.044*sz-Y*.031,-Y,.019)
    C=Z*1.041
    w=turn(d,C,X,Z,[(.35,-.424),(.347,-.441),(.33,-.456),(.31,-.463),(.139,-.463),(.113,-.483),(.105,-.499),(.105,-.565),(.096,-.573)],
         [shade,chrome,'steel',None,chrome,shade,'iron','brass'],72,(None,'dial'),rep=4)
    for j in range(len(w[0])):
        ps=[w[3][j-1],w[3][j],w[4][j],w[4][j-1]]
        d.face(ps,'iron',[(.5+v.x/.625,.5-(v.z-1.041)/.625) for v in ps])
    for i in range(10):
        a=tau*i/10
        fasten(d,C+X*.278*cos(a)+Z*.278*sin(a)-Y*.463,-Y,.019)
    rim(d,C-Y*.531,.242,.021,'steel',68,12)
    for i in range(4):
        a=tau*i/4+.64
        shaft(d,C-Y*.531,X*cos(a)+Z*sin(a),[(.021,.105),(.021,.116),(.015,.126),(.015,.201),(.019,.211),(.019,.2195)],
              [shade,chrome,'steel',chrome,shade],10)
    turn(d,(-.414,0,1.041),X,Z,[(.064,-.424),(.064,-.44),(.055,-.451),(.055,-.479),(.044,-.489)],[shade,chrome,'brass','brass'],32,(None,'bolt'),rep=2)
    path(d,[(-.414,-.489,1.041),(-.414,-.514,1.037),(-.414,-.526,1.017),(-.414,-.526,.86),(-.414,-.514,.84),(-.414,-.489,.836)],.017,'brass',X,12,(None,'bolt'),terminal=(1,-.489))
    # Back of the locking drum, visible on the opened safe.
    turn(d,C,X,Z,[(.308,-.271),(.308,-.245),(.284,-.23),(.153,-.23),(.136,-.215)],[shade,chrome,'iron',chrome],52,(None,'cap'),rep=4)
    for i in range(8):
        a=tau*i/8
        fasten(d,C+X*.242*cos(a)+Z*.242*sin(a)-Y*.23,Y,.018)
    # Integrated ferrules at both ends of each cage bar.
    def bar(x,y):
        shaft(f,V((x,y,0)),Z,[(.032,.142),(.032,.167),(.019,.179),(.019,1.764),(.032,1.776),(.032,1.801)],
             ['iron',chrome,'steel',chrome,'iron'],12)
    channels=['beam',shade,'iron',shade,'beam',shade,'iron',shade]
    for s in (-1,1):
        x=s*.742
        for y in [-.542,.542]:
            beam(f,(x,y,0),(x,y,1.99),.116,.116,channels,X,('iron',None),cuts=2,bevel=.012)
            for z in (.086,.62,1.322,1.873):
                fasten(f,V((s*.8,y,z)),s*X,.021)
        for z in [.071,1.872]:
            beam(f,(x,-.484,z),(x,.484,z),.09,.142,['beam',shade,'beam',shade]*2,X,bevel=.011)
        for y in np.linspace(-.417,.417,7):bar(x,y)
    for z in [.071,1.872]:
        beam(f,(-.684,.54,z),(.684,.54,z),.09,.142,['beam',shade,'beam',shade]*2,Y,bevel=.009)
    for x in np.linspace(-.61,.61,10):bar(x,.54)
    for y in (-.542,.542):
        beam(f,(-.8,y,2.045),(.8,y,2.045),.116,.11,
             ['iron',chrome,'beam',chrome,'iron',chrome,'warning' if y<0 else 'beam',chrome],Y,('beam','beam'),bevel=.012)
    for s in [-1,1]:
        beam(f,(s*.742,-.484,2.045),(s*.742,.484,2.045),.116,.11,channels,X,bevel=.012)
    save('safe-cage',f,d)
def pull(m,c,s):
    for sign in (-1,1):
        shaft(m,c+X*.154*sign,Y*s,[(.036,0),(.035,.013),(.026,.022)],['iron',chrome],16,(None,'steel'))
    pts=[c+X*x+Y*s*y for x,y in [(-.154,.022),(-.154,.041),(-.146,.059),(-.127,.067),(.127,.067),(.146,.059),(.154,.041),(.154,.022)]]
    path(m,pts,.017,'steel',Z,12)
def door(m,cx,width,side,port):
    x0=cx-width/2;x1=cx+width/2
    depth=.031 if port else .020
    lip=.052 if port else .03
    zc=1.73;top=2.4;bt=1.16;count=res(12)
    n=count*4
    def outline(y,size):
        if port:return circle((cx,y,zc),X,Z,size,n,-3*pi/4)
        w=.333+size-.282;h=.385+size-.282;r=.056+(size-.282)*.38
        ring=[]
        for j in range(4):
            # Radiused vision panel with parallel, inset beads.
            a=-3*pi/4+j*pi/2
            for l in range(count):
                f=l/count
                t=a+min(1,f*4)*pi/4+max(0,f-.75)*pi
                c=V(((-1,1,1,-1)[j]*(w-r),0,(-1,-1,1,1)[j]*(h-r)))
                e=V(((1,1,-1,-1)[j]*(w-r),0,(-1,1,1,-1)[j]*(h-r)))
                ring.append(V((cx,y,zc))+c.lerp(e,min(1,max(0,(f-.25)*2)))+r*(X*cos(t)+Z*sin(t)))
        return ring
    rim0=outline(0,.224)
    for s in (-1,1):
        y=s*depth
        outer=rectloop(cx,y,(top+bt)/2,width,top-bt,count)
        a=outline(y,.296)
        for j in range(n):
            i=(j+1)%n
            pts=[outer[j],outer[i],a[i],a[j]]
            m.face(pts,'jade',[(.5+(p.x-cx)/width,(top-p.z)/(top-bt)) for p in pts])
        for yy,rad,key in [(depth,.286,'rubber'),(lip,.271,chrome if port else 'iron'),
                    (lip,.241,'rim' if port else 'sash'),(lip-.009,.231,'steel'),(0,.224,'rubber')]:
            b=outline(s*yy,rad)
            band(m,a,b,key,12 if port else 8)
            a=b
        if port:
            for i in range(12):
                a=i*tau/12
                fasten(m,(V((cx,s*lip,zc))+X*.255*cos(a)+Z*.255*sin(a)),s*Y,.0095,height=.008)
        # Push plate and pressed lower panel
        xs=[x0+width*j/count for j in range(count+1)]
        for j,(l,r) in enumerate(zip(xs,xs[1:])):
            def quad(t,b):return [V((l,y,t)),V((r,y,t)),V((r,y,b)),V((l,y,b))]
            m.quad(quad(.96,.379),'panel',j/count,0,(j+1)/count,1)
            if not port and j>=count*3//4:continue
            m.quad(quad(1.16,.96),'sash' if port else 'beam',j/count,0,(j+1)/count,1)
        if not port:
            # Sunk hand recess keeps hardware inside the 60 mm door envelope
            c=x1-.175
            p0=rectloop(c,y,1.06,.35,.2,count//4)
            for ys,w,h,k in [(depth,.295,.157,'beam'),(.029,.265,.141,chrome),(.029,.249,.125,'iron'),(.007,.22,.102,'rubber')]:
                p1=rectloop(c,s*ys,1.06,w,h,count//4)
                band(m,p0,p1,k,4);p0=p1
            m.face(p0,'iron',[(.5+(v.x-c)/.22,.5-(v.z-1.06)/.102) for v in p0])
            beam(m,(c-.100,s*.018,1.064),(c+.100,s*.018,1.064),.018,.031,'steel',Y,('bolt','bolt'),bevel=0)
        else:pull(m,V((cx+side*.269,y,1.06)),s)
        # Integral pressed vent. Each louvre slopes out of the shadow return.
        L=x0+.09;R=x1-.09;T=.309;B=.064
        p0=rectloop(cx,y,.1895,width,.379,count)
        p1=rectloop(cx,y,.1865,width-.18,.245,count)
        for j in range(n):
            i=(j+1)%n
            ps=[p0[j],p0[i],p1[i],p1[j]]
            m.face(ps,'kick',[(.5+(v.x-cx)/width,1-v.z/.379) for v in ps])
        p2=rectloop(cx,s*(depth-.01),.1865,width-.203,.222,count)
        band(m,p1,p2,'rubber',4)
        m.face(p2,'iron',[(.5+(v.x-cx)/(width-.203),.5-(v.z-.1865)/.222) for v in p2])
        for i in range(6):
            z=.294-i*.037
            pr=[(depth-.01,z),(depth+.007,z-.011),(depth+.007,z-.021),(depth-.01,z-.013)]
            ll=[[V((xx,s*b,h)) for b,h in pr] for xx in (L+.017,R-.017)]
            extrude(m,ll,[[chrome,'iron',shade,None]],'iron','iron')
        if not port:
            for x in (x0+.045,x1-.030):
                for z in (.055,.32,1.06,1.207,2.35):
                    if x>cx and z==1.06:continue
                    fasten(m,V((x,y,z)),Y*s,.013,height=.009)
            for x in (cx-.366,cx+.366):
                for z in (1.424,1.73,2.036):
                    fasten(m,V((x,y,z)),Y*s,.009,height=.009)
    outer=rectloop(cx,depth,(top+bt)/2,width,top-bt,count)
    edge=outer[count:]+[outer[0]]
    edge+=[V((x0,depth,z)) for z in (.96,.379)]+[V((x0,depth,.379*(1-j/count))) for j in range(1,count+1)]
    edge+=[V((x0+width*j/count,depth,0)) for j in range(1,count+1)]
    edge+=[V((x1,depth,.379*j/count)) for j in range(1,count+1)]+[V((x1,depth,.96))]
    # A folded shoulder runs without a break around all four edges.
    # Inset the face perimeter only. The hinge axis and outer edge stay fixed.
    def inset(p):
        x,y,z=p
        if abs(abs(y)-depth)<1e-6:
            if abs(x-x0)<1e-6:x+=.009
            if abs(x-x1)<1e-6:x-=.009
            if abs(z)<1e-6:z+=.009
            if abs(z-top)<1e-6:z-=.009
        return (x,y,z)
    m.verts={tuple(round(t,6) for t in inset(pt)):index for pt,index in m.verts.items()}
    a=[p-Y*.009 for p in edge];b=[p-Y*(2*depth-.009) for p in edge]
    band(m,[inset(p) for p in edge],a,'sash',len(edge))
    band(m,a,b,'iron',len(edge))
    band(m,b,[inset(p-Y*depth*2) for p in edge],'sash',len(edge))
    # Clip the inset wire to the actual aperture; texture pitch is constant.
    def clip(poly,z,d):
        pts=[]
        for a,b in zip(poly,poly[1:]+poly[:1]):
            if (a.z-z)*d>0:pts.append(a)
            if ((a.z-z)*d>0)!=((b.z-z)*d>0):pts.append(a.lerp(b,(z-a.z)/(b.z-a.z)))
        return pts
    for j in range(-1,1):
        h=.338
        z=zc+j*h
        pts=clip(clip(rim0,z,1),z+h,-1)
        if pts:m.face(pts,'wire',[(.5+(p.x-cx)/.676,(p.z-z)/h) for p in pts])
def doors():
    m=Part('leaf',(-.7,0,0))
    door(m,0,1.4,1,False);save('door-steel',m)
    a,b=Part('leaf.L',(-1,0,0)),Part('leaf.R',(1,0,0))
    door(a,-.502,.996,1,True);door(b,.502,.996,-1,True)
    save('door-double',a,b)
def window():
    f=Part('frame');g=Part('glass')
    profile=[(1.6,1.2,0),(1.6,1.2,.041),(1.586,1.186,.046),(1.564,1.164,.053),
        (1.491,1.091,.053),(1.471,1.071,.046),(1.458,1.058,.039),(1.433,1.033,.033),
        (1.406,1.006,.033),(1.386,.986,.025),(1.37,.97,.014),(1.37,.97,0)]
    for s in (-1,1):
        ll=[rectloop(0,y*s,.6,w,h,4) for w,h,y in profile]
        for a,b,k in zip(ll,ll[1:],['iron','sash',olive,'sash',olive,shade,'iron','steel','sash','rubber','rubber']):
            band(f,a,b,k,4)
        for x in (-.764,.764):
            for z in (.038,.345,.855,1.162):fasten(f,V((x,s*.053,z)),s*Y,.011,height=.009)
        for z in (.038,1.162):
            for x in (-.39,0,.39):fasten(f,V((x,s*.053,z)),s*Y,.011,height=.009)
    for x in [-.685,.022]:
        plate(g,x,x+.663,.115,1.085,0,'wire',1,3)
    # Glazing bar with integral rubber channels and rolled metal caps.
    half=[(-.022,0),(-.022,.018),(-.032,.022),(-.032,.033),(-.021,.04),(.021,.04),(.032,.033),(.032,.022),(.022,.018),(.022,0)]
    loop=half+[(x,-y) for x,y in half[-2:0:-1]]
    ll=[[V((x,y,z)) for x,y in loop] for z in (.115,1.085)]
    keys=['rubber','rubber','iron',olive,'sash',olive,'iron','rubber','rubber']
    extrude(f,ll,[keys*2])
    for s in (-1,1):
        for z in (.181,.6,1.019):fasten(f,V((0,s*.04,z)),s*Y,.011,height=.01)
    save('window',f,g)
def shutter():
    m=Part('shutter')
    for s in (-1,1):
        c=X*(1.733*s)
        pr=[(-.04,-.108),(.054,-.108),(.067,-.095),(.067,.095),(.054,.108),(-.04,.108),(-.067,.079),(-.067,.047),(-.021,.047),(-.021,-.047),(-.067,-.047),(-.067,-.079)]
        loops=[[c+X*(s*x)+Y*y+Z*z for x,y in pr] for z in (0,.99,1.96,2.71)]
        for a,b in zip(loops,loops[1:]):connect(m,a,b,['beam',shade,'iron',shade,'beam','steel',shade,shade,'rubber',shade,shade,'steel'])
        # Planar ends on the profiled channels.
        m.face(loops[0],'iron',[(.5+s*(p.x-c.x)/.14,.5+p.y/.22) for p in loops[0]])
        for sy in (-1,1):
            for z in [.081,.712,1.346,1.99,2.621]:
                fasten(m,c+X*s*.008+Z*z+Y*sy*.108,sy*Y,.019)
    hood=[(-.149,2.71),(-.178,2.753),(-.178,2.886),(-.169,2.924),(-.134,2.978),(-.095,3),(.095,3),(.134,2.978),(.169,2.924),(.178,2.886),(.178,2.753),(.149,2.71)]
    loops=[[V((x,y,z)) for y,z in hood] for x in np.linspace(-1.8,1.8,5)]
    extrude(m,loops,[[shade,'beam','sash','sash',olive,'iron',olive,'sash','sash','beam',shade,'iron']]*4)
    for p in (loops[0],loops[-1]):
        m.face(p,'jade',[(.5+v.y/.38,(3-v.z)/.30) for v in p])
        for s in (-1,1):
            for z in (2.768,2.909):fasten(m,V((p[0].x,s*.104,z)),X*(1 if p[0].x>0 else -1),.02)
    # Rolled joints in a continuous double wall. Elastomer shoe at 1.5m.
    profile=[(1.5,.049,'rubber'),(1.521,.049,'steel'),(1.538,.082,'warning'),(1.679,.082,'iron'),(1.696,.065,'steel'),(1.718,.034,'iron')]
    for i in range(6):
        z=1.718+(2.71-1.718)*i/6
        for dz,y,k in [(.012,.042,'slat'),(.026,.042,'slat'),(.04,.036,'slat'),(.137,.036,'slat'),(.15,.041,'iron'),((2.71-1.718)/6,.034,'iron')]:
            profile.append((z+dz,y,k))
    for s in (-1,1):
        for i,((z,y,k),(zz,yy,_)) in enumerate(zip(profile,profile[1:])):
            A=1.663 if i<6 else 1.7;B=1.663 if i<5 else 1.7
            a=[V((x,s*y,z)) for x in np.linspace(-A,A,7)]
            b=[V((x,s*yy,zz)) for x in np.linspace(-B,B,7)]
            for j in range(6):
                v0,v1=(0,1)
                if i>=5:
                    t=(i-5)%6
                    v0,v1=1-((z-1.718)*6/.992-((i-5)//6)),1-((zz-1.718)*6/.992-((i-5)//6))
                    v0,v1=max(0,min(1,v0)),max(0,min(1,v1))
                u=(j%3)/3
                m.quad([b[j],b[j+1],a[j+1],a[j]],k,u,v1,u+1/3,v0)
            for j in (0,6):m.face([a[j],b[j],V((b[j].x,0,zz)),V((a[j].x,0,z))],shade)
    for a,b in zip(np.linspace(-1.663,1.663,7),np.linspace(-1.663,1.663,7)[1:]):
        m.face([(a,-.049,1.5),(b,-.049,1.5),(b,.049,1.5),(a,.049,1.5)],'rubber')
    for s in (-1,1):
        for x in (-1.59,-.82,0,.82,1.59):
            fasten(m,V((x,s*.082,1.606)),s*Y,.016)
    save('shutter',m)
def rail():
    m=Part('rail')
    pts=[(-.947,0,.065),(-.947,0,.83)]
    for a in np.linspace(0,pi/2,8):pts.append((-.862-.085*cos(a),0,.936+.085*sin(a)))
    pts+= [(0,0,1.021)]+[(-x,y,z) for x,y,z in pts[::-1]]
    path(m,pts,.029,'yellow',Y,14)
    for x in (-.947,0,.947):
        beam(m,(x,0,0),(x,0,.021),.106,.143,'iron',X,('iron','beam'),bevel=.012)
        shaft(m,V((x,0,0)),Z,[(.043,.021),(.043,.044),(.036,.054),(.032,.065)],['iron',chrome,'steel'],14,(None,shade))
        for s in (-1,1):
            fasten(m,V((x,s*.054,.021)),Z,.0105,height=.011)
    # Midrail, central vertical with coped ends fitted to each round rail.
    tube(m,(-.918,0,.505),(.918,0,.505),.021,'yellow',14,Y,cuts=2)
    for b,t in [(.065,.484),(.526,.992)]:
        tube(m,(0,0,b),(0,0,t),.023,'yellow',14)
    save('rail',m)
def ladder():
    m=Part('ladder')
    for s in (-1,1):
        x=.268*s
        ll=[section((x,0,z),X,Y,w,h,.009) for z,w,h in [(0,.044,.068),(.015,.052,.076),(.063,.052,.076),(1.5,.052,.076),(2.937,.052,.076),(2.985,.052,.076),(3,.044,.068)]]
        extrude(m,ll,[shade,'iron',['yellow',gold,'yellow',shade,'yellow',gold,'yellow',gold],['yellow',gold,'yellow',shade,'yellow',gold,'yellow',gold],'iron',chrome],dark,chrome)
        for z in (.214,2.786):
            bracket=[section((x,y,z),X,Z,w,h,.009) for y,w,h in [(.038,.042,.086),(.068,.036,.06),(.142,.036,.06),(.163,.042,.081)]]
            extrude(m,bracket,[shade,'iron',shade])
            beam(m,(x,.163,z),(x,.184,z),.103,.146,'beam',X,('beam',shade),bevel=.012)
            for dz in (-.055,.055):fasten(m,V((x,.163,z+dz)),-Y,.010)
    for i in range(10):
        z=.15+.3*i
        k='steel' if i not in (0,9) else 'yellow'
        shaft(m,Z*z,X,[(.028,-.242),(.028,-.224),(.021,-.211),(.021,.211),(.028,.224),(.028,.242)],
             [shade,chrome,k,chrome,shade],12)
    save('ladder',m)
def stairs():
    m=Part('stairs')
    count=17;run=5/count;step=3/count
    for s in (-1,1):
        x=.762*s
        def top(t):return t*.6+step
        def lower(t):return t*.6-.123
        # Chamfered stringers with a rolled shoulder at the outside edge
        cross=[]
        for y in [0,*np.linspace(.205,5-run,7),5]:
            lo=max(0,lower(y));hi=min(3,top(y))
            cross.append([V((x+s*dx,y,z)) for dx,z in [(-.038,lo),(.025,lo),(.038,lo+.012),(.038,hi-.012),(.025,hi),(-.038,hi)]])
        extrude(m,cross,[['iron',shade,'beam',chrome,'iron','iron']]*8,'iron','iron')
        # Radius bends tangent to inclined handrail
        a=.078;b=4.925
        angle=math.atan(.6)
        p=V((x,a,top(a)));q=V((x,b,3))
        rise=.91
        r=.108
        y0=a+r
        z0=top(y0)+rise-r*math.hypot(1,.6)
        railpts=[p]
        for t in np.linspace(0,pi/2-angle,6):
            railpts.append(V((x,y0-r*cos(t),z0+r*sin(t))))
        # Continuous roll into the upper return
        y1=b-.112;z1=3.879
        val=V((x,y1-.112*sin(angle),z1+.112*cos(angle)))
        end=railpts[-1]
        for j in range(1,6):railpts.append(end.lerp(val,j/6))
        for t in np.linspace(-angle,pi/2,10):
            railpts.append(V((x,y1+.112*sin(t),z1+.112*cos(t))))
        railpts.append(q)
        path(m,railpts,.029,'yellow',X,12,stair=True)
        mids=[1.69,3.31]
        for t in mids:
            h=end.lerp(val,(t-end.y)/(val.y-end.y)).z
            A=circle((x,t,top(t)),X,Y+.6*Z,.027,res(12))
            B=[v+Z*(h-top(t)-.0343) for v in A]
            connect(m,A,B,'yellow',rep=2)
        for i,(p1,q1) in enumerate(zip([a,*mids],[*mids,b])):
            A,B=[circle((x,t,top(t)+.427),X,Z*1.166,.019,res(12)) for t in (p1+(.029 if i==0 else .027),q1-(.029 if i==2 else .027))]
            for j in range(2):
                C=[p.lerp(q,.5) for p,q in zip(A,B)]
                connect(m,A if j==0 else C,C if j==0 else B,'yellow',rep=2)
        for i in range(count):
            y=(i+.45)*run;z=i*step+.117
            fasten(m,V((x+s*.038,y,z)),X*s,.023,height=.014)
    for i in range(count):
        y=i*run;z=(i+1)*step
        # A welded grating and rolled nosings. Split the grid at each load
        # bar so the deck and the underslung steel share their top edges.
        L=y+.042;R=y+run-.026;div=1.448/3
        breaks=[-.724]
        for j in range(3):
            x=-.724+j*div
            cols=[0,.25-.014,.25+.014,.75-.014,.75+.014,1.]
            for l,(u,v) in enumerate(zip(cols,cols[1:])):
                a=x+div*u;b=x+div*v;breaks.append(b)
                if l%2==0:
                    m.quad([(a,L,z),(b,L,z),(b,R,z),(a,R,z)],'grid',u,0,v,1)
                else:
                    loops=[[V((xx,Y,h)) for xx,h in [(a,z),(b,z),(b,z-.036),(a,z-.036)]] for Y in (L,R)]
                    extrude(m,loops,[['steel','iron',shade,'iron']])
        for pr,keys in [
           ([(0,-.045),(0,-.012),(.011,0),(.042,0),(.042,-.036),(.013,-.036),(.013,-.045)],['yellow' if i%4==0 else 'iron',chrome,None,shade,shade,'iron',shade]),
           ([(run-.026,-.036),(run-.026,0),(run-.011,0),(run,-.011),(run,-.036)],[shade,None,shade,'iron',shade])]:
            loops=[[V((xx,y+a,z+b)) for a,b in pr] for xx in (-.724,0,.724)]
            extrude(m,loops,[keys,keys])
        for inner,outer,k in [(L,y+.011,'iron'),(R,y+run-.011,chrome)]:
            pts=[(x,inner,z) for x in breaks]+[(x,outer,z) for x in (.724,0,-.724)]
            m.face(pts,k,[(.5+x/1.448,(t-inner)/(outer-inner)) for x,t,_ in pts])
    save('stairs',m)
def tube_light():
    m=Part('reflector')
    # Single folded reflector from one hemmed edge around the ballast.
    pr=[(-.145,.019),(-.153,.032),(-.15,.046),(-.122,.107),(-.111,.12),(-.092,.131),(-.066,.131),
        (-.056,.122),(.056,.122),(.066,.131),(.092,.131),(.111,.12),(.122,.107),(.15,.046),(.153,.032),(.145,.019),
        (.135,.026),(.103,.078),(.09,.088),(-.09,.088),(-.103,.078),(-.135,.026)]
    hood=[[V((x,y,z)) for y,z in pr] for x in [-.65,-.61,0,.61,.65]]
    keys=[chrome,'iron','sash',olive,'sash','iron',shade,'beam',shade,'iron','sash',olive,'sash','iron',chrome,brite,pale,'steel','milk','steel',pale,brite]
    extrude(m,hood,[keys]*4)
    for ll in [hood[0],hood[-1]]:
        m.face(ll,'sash',[(.5+v.y/.312,(.132-v.z)/.123) for v in ll])
    for s in [-1,1]:
        rings=[section((s*x,0,.047),Y,Z,w,h,.011) for x,w,h in [(.556,.164,.067),(.568,.181,.078),(.622,.181,.078),(.636,.163,.065)]]
        extrude(m,rings,[chrome,['iron',shade,'sash',shade,'iron',shade,'sash',shade],shade],'milk','beam')
        for y in (-.056,.056):
            shaft(m,V((0,y,.039)),s*X,[(.02,.516),(.022,.526),(.022,.537),(.026,.546),(.026,.556)],['iron','steel',shade,'rubber'],14)
        for x in (-.484,0,.484):fasten(m,V((x,s*.034,.122)),Z,.011,height=.008)
    for y in (-.056,.056):
        tube(m,(-.516,y,.039),(.516,y,.039),.02,'neon',14,Y)
    save('tube-lamp',m)
def caged():
    m=Part('bulkhead')
    def oval(y,w,h):
        pts=[]
        for s in (-1,1):
            for a in np.linspace(0,pi,res(14)+1):
                pts.append(V((s*w*cos(a),y,.195+s*(w*sin(a)+h-w))))
        return pts
    ll=[oval(*r) for r in [(.081,.097,.165),(.07,.106,.174),(.043,.109,.185),(.032,.121,.195),(.005,.121,.195),
                (-.009,.119,.192),(-.018,.108,.184),(-.018,.093,.166),(-.025,.089,.16),(-.056,.084,.152),(-.079,.075,.14),(-.09,.06,.125),(-.096,.037,.099)]]
    keys=['iron','iron','sash','sash','iron',shade,'beam','rubber','hot','hot','hot','hot']
    for a,b,k in zip(ll,ll[1:],keys):
        if k=='hot':
            for j in range(len(a)):
                i=(j+1)%len(a);ps=[a[j],a[i],b[i],b[j]]
                m.face(ps,k,[(.5+p.x/.18,.5-(p.z-.195)/.32) for p in ps])
        else:band(m,a,b,k,2)
    m.face(ll[0],'jade',[(.5+p.x/.21,.5-(p.z-.195)/.34) for p in ll[0]])
    m.face(ll[-1],'hot',[(.5+p.x/.18,.5-(p.z-.195)/.32) for p in ll[-1]])
    for z in (.124,.266):
        pts=[(-.101,-.018,z),(-.101,-.06,z),(-.096,-.077,z),(-.083,-.094,z),(-.067,-.104,z),(-.052,-.108,z)]
        path(m,pts+[(-x,y,z) for x,y,z in pts[::-1]],.0082,'iron',Z,6,terminal=(1,-.018))
    pts=[(0,-.018,.02),(0,-.052,.02),(0,-.077,.027),(0,-.102,.044),(0,-.118,.066),(0,-.1245,.089)]
    path(m,pts+[(x,y,.39-z) for x,y,z in pts[::-1]],.0082,'iron',X,6,terminal=(1,-.018))
    for x in (-.069,.069):
        for z in (.047,.343):fasten(m,V((x,-.018,z)),-Y,.009,height=.01)
    save('lamp-cage',m)
def siren():
    m=Part('beacon')
    # Turned plinth, gasket, rolled retaining bezel and Fresnel lens
    profile=[(.123,0),(.132,.009),(.132,.026),(.123,.034),(.112,.034),(.108,.045),(.108,.085),(.116,.093),(.116,.105),(.107,.114),
             (.098,.114),(.098,.127),(.101,.136),(.098,.229),(.095,.251),(.086,.271),(.071,.286),(.050,.299)]
    n=res(36);ll=[circle((0,0,z),X,Y,r,n) for r,z in profile]
    for j,(a,b) in enumerate(zip(ll,ll[1:])):
        if j<10:band(m,a,b,['iron',shade,chrome,'steel','iron','beam',shade,'steel','rim','rubber'][j],2)
        else:band(m,a,b,'red',2,1-(profile[j][1]-.114)/.19,1-(profile[j+1][1]-.114)/.19)
    lid(m,ll[0],shade);# The lens top closes on axis without a tiny high-valence ring.
    for j in range(n):
        m.face([ll[-1][j-1],ll[-1][j],V((0,0,.302))],'red',[(.44+.05*cos(k*tau/n),.018+.015*sin(k*tau/n)) for k in (j-1,j)]+[(.44,.018)])
    for i in range(8):
        a=tau*(i+.5)/8;D=X*cos(a)+Y*sin(a)
        fasten(m,D*.108+Z*.064,D,.011,height=.011)
    save('siren',m)
def camera():
    m=Part('camera')
    ang=.235;F=-Y*cos(ang)-Z*sin(ang);U=Z*cos(ang)-Y*sin(ang)
    O=Z*.298
    def at(y,z=0):return O+F*y+U*z
    loops=[]
    for y,w,h,cut in [(-.246,.174,.158,.022),(-.236,.192,.182,.022),(-.217,.202,.188,.024),(-.194,.202,.188,.024),(-.185,.197,.183,.022),(-.176,.202,.188,.024),(.183,.202,.188,.024),(.2,.202,.188,.024),(.204,.176,.162,.019),(.191,.166,.148,.017)]:
        a=section(at(y),X,U,w,h,cut)
        if y in (.2,.204):
            for p in a:p+=F*(.013+.086*max(0,(p-O).dot(U)/.094))
        loops.append(a)
    body=['iron',shade,None,shade,'milk',pale,None,shade]
    extrude(m,loops,[shade,chrome,'iron',shade,'rubber',body,['iron',shade,'iron',pale,'milk',pale,'iron',shade],['iron',shade,pale,pale,chrome,pale,pale,shade],shade])
    for side in (-1,1):
        pr=[(-.070,.101)]
        for i in range(5):
            b=-.07+i*.028
            pr += [(b+.009,.101),(b+.018,.088),(b+.028,.101)]
        rings=[[at(y,z)+X*(side*r) for z,r in pr] for y in (-.176,.183)]
        for i in range(len(pr)-1):
            j=i+1
            ps=[rings[0][i],rings[1][i],rings[1][j],rings[0][j]]
            m.face(ps,['iron','rubber','iron'][i%3])
            if i%3==1:
                for rr in rings:
                    m.face([rr[i],rr[i+1],rr[i+2]],'iron',[(0,0),(.5,1),(1,0)])
        for y in (-.14,.142):
            fasten(m,at(y,.094)+X*side*.05,U,.012,height=.009)
    m.face(loops[0],'vent',[(.5+p.x/.195,.5-(p-at(-.246)).dot(U)/.17) for p in loops[0]])
    # Concentric stepped lens barrel from recessed gasket to glass
    face=circle(at(.191),X,U,.069,res(32))
    for j in range(8):
        start=(j*len(face)//8-3*len(face)//8)
        ps=[loops[-1][j],loops[-1][(j+1)%8]]+[face[k%len(face)] for k in range(start+len(face)//8,start-1,-1)]
        m.face(ps,'rubber',[(.5+p.x/.189,.5-(p-O).dot(U)/.164) for p in ps])
    lens=turn(m,O,X,U,[(.069,-.191),(.069,-.201),(.061,-.211),(.061,-.222),(.064,-.23),(.064,-.24),(.056,-.248),(.048,-.248),(.044,-.237),(.042,-.247)],
        ['iron',chrome,'rubber','iron','steel',shade,'iron','rubber','eye'],32,(None,'eye'),offset=-3*pi/4,rep=4)
    # Trunnion with integral hex bosses.
    p=at(-.035,-.14)
    shaft(m,p,X,[(.036,-.055),(.046,-.044),(.046,.044),(.036,.055)],[chrome,'iron',chrome],20,('bolt','bolt'))
    for s in [-1,1]:fasten(m,p+X*s*.055,s*X,.022,height=.017)
    beam(m,p-Z*.046,p-Z*.073,.059,.062,'iron',X,bevel=.01)
    arm=[section(q,X,B,w,h,.009) for q,B,w,h in [
        (p-Z*.073,Y,.059,.062),(p-Z*.11+Y*.007,Y+Z*.75,.06,.057),(p-Z*.122+Y*.048,Z,.06,.056),(p-Z*.122+Y*.261,Z,.06,.056),(p-Z*.122+Y*.302,Z,.082,.082)]]
    extrude(m,arm,[shade,chrome,['iron',shade,'beam',chrome,'iron',shade,'beam',chrome],shade])
    q=p-Z*.122+Y*.302
    extrude(m,[section(q,X,Z,.128,.167,.018),section(q+Y*.012,X,Z,.152,.194,.027),section(q+Y*.035,X,Z,.152,.194,.027)],[shade,'iron'],'beam',shade)
    for x in (-.043,.043):
        for z in (-.064,.064):
            if x>0 and z>0:continue
            fasten(m,q+X*x+Z*z,-Y,.013)
    # Curved conduit and strain relief glands
    start=at(-.246,-.026)+X*.043
    end=q+X*.043+Z*.057
    shaft(m,start,-F,[(.019,0),(.019,.015),(.014,.024)],['iron',chrome],10,(None,shade))
    shaft(m,end,-Y,[(.016,0),(.016,.014),(.013,.024)],['iron',chrome],10,(None,shade))
    pts=[start-F*.024,start-F*.05,(.043,.325,.315),(.043,.341,.294),(.043,.348,.258),(.043,.342,.211),(.043,.318,.155),end-Y*.049+Z*.020,end-Y*.04,end-Y*.024]
    path(m,pts,.0085,'rubber',X,6)
    save('camera',m)
