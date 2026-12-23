from workshop import *
from joinery import puncture
def feet(w,d,z,w0,d0,cy,low=False):
    # Continuous corner joints from the underside of the apron.
    xs=[-w/2,-w/2+w0,w/2-w0,w/2]
    ys=[cy-d/2,cy-d/2+d0,cy+d/2-d0,cy+d/2]
    net=[[(x,y,z) for x in xs] for y in ys]
    for j in range(3):
        for i in range(3):
            q=[net[j][i],net[j][i+1],net[j+1][i+1],net[j+1][i]]
            if i==1 or j==1:face(D,q);continue
            s=i-1;t=j-1
            loops=[q]
            if low:
                dims=[(.86,1.1,.017,.008),(.61,.86,.023,.014),(.28,.6,.002,0),(.13,.61,.012,.009),(0,.69,.015,.013)]
            else:
                dims=[(.83,1.15,.009,.013),(.31,.61,-.008,-.005),(.142,.62,.006,.008),(0,.71,.013,.017)]
                if t>0:dims=[(.79,.95,0,-.012),(.30,.69,0,0),(.14,.67,.005,.018),(0,.71,.009,.031)]
            for h,k,x,y in dims:
                loops.append(rect(k*w0,k*d0,h*z,s*((w-w0)/2+x),cy+t*((d-d0)/2+y)))
            skin(loops,[U,U,U,U,B] if low else [U,U,U,B],(None,D),1,[1,.83,.59,.33,.12,.85] if low else [1,.75,.36,.12,.84])
    return [*net[0],net[1][3],net[2][3],*net[3][::-1],net[2][0],net[1][0]]
@model
def diner():
    w=.42;d=.46;cy=-.018
    q=feet(w,d,.324,.061,.062,cy)
    top=[(x,y,.375) for x,y,z in q]
    band(q,top,[A,L,A,A,A,A,A,A,A,A,A,A],wrap=0)
    # Seat padding wraps around the fronts of the stiles.
    topfront=top[:6]+[(.149,.15,.375),(-.149,.15,.375)]+top[10:]
    cushions=[topfront]
    for z,a,b,c in [(.399,.23,-.26,.145),(.444,.223,-.254,.137),(.47,.18,-.216,.102)]:
        cushions.append([(-a+.019,b+.016,z),(-.139,b,z),(.139,b,z),(a-.019,b+.016,z),(a,b+.074,z),(a-.007,c-.021,z),(a-.056,c,z),(-a+.056,c,z),(-a+.007,c-.021,z),(-a,b+.074,z)])
    skin(cushions,'roseband',(None,R),wrap=0,v=[0,.28,.78,.962])
    quad(W,topfront[6],topfront[7],top[8],top[7])
    # Uprights bridge into the tapered, bow-backed crest.
    for s,root in [(1,[topfront[6],top[5],top[6],top[7]]),(-1,[topfront[7],top[10],top[9],top[8]])]:
        def rail(z,a,b,y0,y1):return [(s*a,y0,z),(s*b,y0,z),(s*b,y1,z),(s*a,y1,z)]
        skin([root,rail(.468,.137,.186,.151,.207),rail(.509,.133,.184,.153,.205)],U,wrap=1,v=[.05,.6,.95])
    loops=[]
    for i in [0,1]:
        def loop(pts,pad=0):
            return [(x,(.153 if not i else .205)+(z-.509)*.116+pad+(.006 if z>.54 else 0)*(1-(x/.212)**2),z) for x,z in pts]
        outline=[(-.184,.509),(-.133,.509),(0,.52),(.133,.509),(.184,.509),(.195,.628),(.221,.766),(.214,.807),(.188,.837),(.147,.845),(.118,.87),(.072,.871),(.032,.895),(0,.9)]
        outline+= [(-x,z) for x,z in outline[5:-1][::-1]]
        side=loop(outline)
        loops.append(side)
        rc=[(-.149,.558),(0,.55),(.149,.558),(.162,.65),(.177,.754),(.15,.786),(.093,.801),(0,.81),(-.093,.801),(-.15,.786),(-.177,.754),(-.162,.65)]
        inset=loop(rc)
        for k in [[0,1,2,3,4],[4,5,6,7],[7,8,9,10,11,12,13,14,15,16,17,18,19],[19,20,21,0]]:
            j=[0,4,7,19].index(k[0])
            c=[[2,1,0],[5,4,3,2],[9,8,7,6,5],[0,11,10,9]][j]
            face('crown' if j==2 else W,[side[idx] for idx in k]+[inset[idx] for idx in c],ax=(0,2))
        pill=loop([(x*.924,.68+(z-.68)*.901) for x,z in rc],.013 if i else -.026)
        band(inset,pill,'roseband',.02,.84,wrap=3)
        face(R,pill,ax=(0,2))
    band(*loops,W,wrap=0,skip=[0,3])
@model
def side():
    a=feet(1.71,.442,.162,.099,.094,0,True)
    b=[(x,y,.216) for x,y,z in a]
    band(a,b,[T,T,T,T,T,T,T,T,T,T,T,T],wrap=0)
    l=roundrect(1.752,.442,.253,.033,cy=.008)
    # join rectangular rail to radius corners with split edges
    def ledge(a,l):
        for i in range(4):
            if i==0:
                row=[(x,-.213,.253) for x in [-.843,-.809,-.275,.275,.809,.843]]
                face(T,a[:4]+row[::-1],ax=(0,2))
            else:face(T,[a[3*i],a[(3*i+1)%12],a[(3*i+2)%12],a[(3*i+3)%12],l[2*i+1],l[2*i]],uv=[(0,0),(.1,0),(.9,0),(1,0),(1,1),(0,1)])
            face(T,[a[(3*i+3)%12],l[2*i+1],l[(2*i+2)%8]],uv=[(.5,0),(0,1),(1,1)])
    ledge(b,l)
    upper=roundrect(1.752,.442,.763,.033,cy=.008)
    band(l,upper,[None,P,F,P,A,P,F,P],wrap=0)
    def line(z):return [(x,-.213,z) for x in [-.843,-.809,-.275,.275,.809,.843]]
    p=line(.253);r=line(.763)
    for j in range(5):
        q=[p[j],p[j+1],r[j+1],r[j]]
        if j in [0,4]:face(P,q,ax=(0,2));continue
        cx=(p[j][0]+p[j+1][0])/2
        f=xz(.512,.477,-.232,cx,.51)
        band(q,f,[A,U,A,U],wrap=0)

        # The same ring borders the socket in the door and the handle stem.
        s=1 if j==1 else -1
        cx+=s*.194
        rings=[[(cx+x,y,.504+z) for x,z,h in circ(6,0,r,ang=-2*pi/3)] for y,r in [(-.232,.023),(-.244,.016),(-.260,.024)]]
        skin(rings,[B,B],(None,G),1,ax=(0,2))
        patch_socket(f,rings[0],'bloom')
    high=roundrect(1.8,.5,.792,.035)
    edge=roundrect(1.797,.497,.824,.039)
    flat=roundrect(1.742,.465,.842,.044)
    band(upper,high,A,wrap=0,skip=[0])
    face(T,r+[high[1],high[0]],ax=(0,2))
    skin([high,edge,flat],[T,A])
    # crest follows the rear of the counter, cut into the tabletop.
    y0=.176;y1=.2325
    face(W,flat[:4]+[(.827,y0,.842),(-.827,y0,.842)]+flat[7:])
    for s,i,j in [(1,3,4),(-1,7,6)]:
        face(W,[flat[i],flat[j],(s*.827,y1,.842),(s*.827,y0,.842)])
    pts=[(-.827,.842),(.827,.842),(.802,.866),(.426,.883),(.34,.902),(.24,.909),(.156,.936),(0,.95),(-.156,.936),(-.24,.909),(-.34,.902),(-.426,.883),(-.802,.866)]
    rows=[[(x,y,z) for x,z in pts] for y in [y0,y1]]
    band(*rows,U,skip=[0]);face('crown',rows[0],ax=(0,2));face(A,rows[1],ax=(0,2))
@model
def piano():
    # Section through the keybed. Its ends grow into scroll brackets with pierced knees.
    section=[(-.097,0),(-.097,.074),(-.072,.098),(-.072,.536),(-.096,.565),
             (-.272,.589),(-.304,.609),(-.304,.645),(-.319,.659),(-.319,.683),(-.297,.696),
             (-.29,.711),(-.279,.725),(-.108,.733),(-.088,.761),(-.074,.809),
             (-.074,1.146),(-.114,1.162),(-.092,1.185),(-.113,1.202),(-.11,1.234),(-.084,1.25),
             (.303,1.25),(.325,1.228),(.325,1.193),(.305,1.174),(.305,.107),(.318,.087),(.318,0)]
    n=len(section);half=.63
    def at(x,pts):return [(x,y,z) for y,z in pts]
    a=at(-half,section);b=at(half,section)
    tex=[T,A,None,T,D,A,T,A,G,A,C,C,'keys',D,A,'lyre',A,T,A,T,A,W,A,T,A,A,A,T,D]
    for j in range(n):
        k=(j+1)%n
        if j==0:continue
        if j==1 or j==28:
            edge=[(x,-.097,.074 if j==1 else 0) for x in [-.63,-.121,-.04,.04,.121,.63]]
            face(A if j==1 else D,edge+([b[2],a[2]] if j==1 else [b[-1],a[-1]]))
            continue
        if j==15:
            q=[a[j],b[j],b[k],a[k]]
            top=[(-.582,.936),(.582,.936),(.582,1.07),(.55,1.083),(.532,1.11),(.233,1.11),(.191,1.118),(.118,1.127),(0,1.132)]
            top+=[(-x,z) for x,z in top[-2:1:-1]]
            def carved(y,s,t):
                return [(x*s,y,1.028+(z-1.028)*t) for x,z in top]
            rim=carved(-.074,1,1)
            puncture(q,[rim],lambda v:face(W,v,ax=(0,2),bounds=(-.63,.809,.63,1.146)))
            skin([rim,carved(-.087,.977,.878),carved(-.068,.953,.752)],[T,U],(None,L),ax=(0,2))
        elif j==11:
            quad(('keys',0,0,1,.086),a[j],b[j],b[k],a[k])
        elif j==2:
            q=[a[j],b[j],b[k],a[k]]
            g=xz(1.187,.369,-.058,0,.32)
            h=xz(1.116,.308,-.064,0,.32)
            skin([q,g,h],[T,A],(None,F),ax=(0,2))
        else:
            quad(tex[j],a[j],b[j],b[k],a[k])
    for s,mid in [(-1,a),(1,b)]:
        # Cross-section of the end standard, with a radiused waterfall out over the keys.
        endpath=[(-.307,0),(-.319,.016),(-.319,.084),(-.302,.106),(-.263,.111),
                 (-.238,.201),(-.227,.316),(-.247,.459),(-.289,.536),(-.31,.56),
                 (-.324,.599),(-.324,.67),(-.318,.729),(-.296,.767),(-.261,.781),
                 (-.204,.789),(-.154,.808),(-.128,.841),(-.109,.908),(-.109,1.146)]+section[17:]+[section[0]]
        socket=[(-.128,.09),(-.179,.09),(-.16,.191),(-.155,.321),(-.164,.454),(-.183,.506),(-.172,.534),(-.126,.549)]
        # Boundaries inside and outside the cheeks
        inside=at(s*half,endpath);outside=at(s*.736,endpath)
        # Small rounded-over arris on the curved cheek, cut in the section plane
        smooth=[]
        for i,(y,z) in enumerate(endpath):
            u=Vector((y,z))
            d0=(u-Vector(endpath[i-1])).normalized()
            d1=(Vector(endpath[(i+1)%len(endpath)])-u).normalized()
            delta=(d0+d1).normalized()
            smooth.append((s*.75,y+.012*delta.y,z-.012*delta.x))
        band(outside,smooth,('walnut',.15,.62,.86,.91),wrap=0)
        inner=at(s*half,socket);outer=at(s*.75,socket)
        band(inner,outer,U,wrap=0)
        v=inside
        hole=inner
        face(A,v[:5]+hole[1::-1]+[v[-1]],ax=(1,2))
        for j1,j2,k1,k2 in [(4,5,1,2),(5,6,2,3),(6,7,3,4),(7,8,4,5),(8,9,5,6)]:
            quad(U,v[j1],v[j2],hole[k2],hole[k1],VT)
        face(A,[v[-1],hole[0],hole[7]]+mid[4:0:-1],ax=(1,2))
        face(W,[hole[7],hole[6],v[9],v[10],mid[6],mid[5],mid[4]],ax=(1,2))
        face(W,v[10:21]+mid[16:5:-1],ax=(1,2))
        f=[(s*.75,u,z) for u,z,k in roundrect(.331,1.025,0,.039,.118,.62)]
        h=[(s*.734,.11+(y-.11)*.90,.63+(z-.63)*.956) for x,y,z in f]
        puncture(smooth,[outer,f],lambda p:face(W,p,ax=(1,2),bounds=(-.325,0,.325,1.25)),(1,2))
        band(f,h,T,wrap=0)
        face('bloom',h,ax=(1,2))
        # Edge roll on the lateral silhouette extends only on the cap
        edges=[A,T,A,W,U,U,U,U,U,A,T,A,A,A,W,A,A,W,P,A,T,A,T,A,W,A,T,A,A,A,T,D,D]
        for j in range(len(inside)):
            k=(j+1)%len(inside)
            if 4<=j<9:
                s0=(inside[j][2]-.111)/.449;s1=(inside[k][2]-.111)/.449
                quad(U,inside[j],outside[j],outside[k],inside[k],[(0,s0),(1,s0),(1,s1),(0,s1)])
            else:quad(edges[j],inside[j],outside[j],outside[k],inside[k])
    # cast pedals on the kickboard
    divisions=[-.63,-.121,-.04,.04,.121,.63]
    for i in [0,4]:
        face(T,[(divisions[k],-.097,z) for k,z in [(i,0),(i+1,0),(i+1,.074),(i,.074)]],ax=(0,2))
    for i,x in enumerate([-.081,0,.081]):
        path=[(x,-.097,.056),(x,-.127,.055),(x,-.163,.036),(x,-.201,.031),(x,-.215,.036)]
        rings=tube(path,[.015,.017,.024,.026,.017],6,B,(1,0,0),[None,G],pi/6)
        ring=sorted(rings[0],key=lambda p:(atan2(p[2]-.056,p[0]-x)+2.53)%(2*pi))
        patch_socket([(divisions[k],-.097,z) for k,z in [(i+1,0),(i+2,0),(i+2,.074),(i+1,.074)]],ring,A)
    part('lid',(0,-.131,.746))
    # opened just past the vertical. Local X is the hinge pin
    v=Vector((0,.071,.9975));d=Vector((0,.9975,-.071))
    def plank(w,h,a,b):
        return [tuple(Vector((0,-.131,.746))+v*h+d*t+Vector((s*w,0,0))) for s,t in [(-1,a),(1,a),(1,b),(-1,b)]]
    rows=[plank(.602,0,-.012,.012),plank(.621,.019,-.018,.016),plank(.621,.142,-.017,.016),plank(.621,.158,-.031,.018),plank(.613,.186,-.03,.018),plank(.597,.199,-.014,.008)]
    skin(rows,[T,[A,W,A,W],A,T,A],(D,W))
