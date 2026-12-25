"""Sawn sections with a common frame for the two cliff structures."""
from form import *
def deck(xs,ys,zs,deep,thick,roof=False,ends=False,sockets=None):
    # the entire floor or roof is one skin wrapping around the long axis
    # front, top, back, soffit. The grain turns to run down the slope on the roof.
    for i,(x,y,z) in enumerate(zip(xs,ys,zs)):
        back=deep[0] if type(deep)==tuple else deep
        crown=deep[1] if type(deep)==tuple else z
        drop=thick if i in (0,len(xs)-1) else thick+(.036 if roof else .009)*sin(23*i)
        l=[V(x,y,z-drop),V(x,y,z),V(x,back,crown),V(x,back,crown-thick)]
        if i:
            u=(xs[i-1]-xs[0])/(xs[-1]-xs[0]);v=(x-xs[0])/(xs[-1]-xs[0])
            for k,t in enumerate(['oak','deck','shade','tar']):
                j=(k+1)%4
                p=[last[k],l[k],l[j],last[j]]
                uv=rectangle(u,0,v,1)
                if k==1 and roof:
                    t='roof';uv=rectangle(u,0,v,1)
                if k in (2,3):uv=rectangle(u,1,v,0)
                if k==3 or (k==1 and not roof):
                    t='soffit' if k==3 else 'deck'
                    split=.52 if roof else .46
                    def board(s):return s if ends else (s/split if s<=split else (1-s)/(1-split))
                    uv=rectangle(board(u),0,board(v),1)
                    if roof:uv=[(b,a) for a,b in uv]
                if k==1 and sockets and i in sockets:
                    # Annular deck faces abut the post foot without a hidden lid.
                    hole=sockets[i]
                    def at(v):
                        a=(v[0]-xs[i-1])/(xs[i]-xs[i-1])
                        y0=ys[i-1]+a*(ys[i]-ys[i-1])
                        return (board(u+a*(x-xs[i-1])/(xs[-1]-xs[0])),(back-v[1])/(back-y0))
                    for q in range(4):
                        r=(q+1)%4
                        pts=[p[q],p[r],hole[r],hole[q]]
                        face(pts,t,[at(v) for v in pts])
                else:face(p,t,uv)
        elif ends:cap(l,'shade',False,(Y,Z))
        last=l
    if ends:cap(last,'shade',True,(Y,Z))
def crooked(p,q,w,h,seed,kind='oak',ends=(0,0)):
    cuts=[(0,1.075,1,0,0),(.42,1,.91,.031,-.023),(1,.93,.89,0,0)]
    return beam(p,q,w,h,kind,seed=seed,cuts=cuts,ends=ends)
def gallery():
    posts=[-1.62,1.54]
    shoes=[ring((x,-1.266,0),X,Y,(.295,.26),square()) for x in posts]
    deck([-2,-1.308,-.16,1.217,2],[-1.50]*5,[0]*5,0,.255,sockets={1:shoes[0],4:shoes[1]})
    xs=[-2,-1.76,-1.173,-.85,-.34,.08,.71,1.12,1.51,2]
    zs=[2.886,2.841,2.861,2.79,2.743,2.72,2.765,2.784,2.863,2.886]
    deck(xs,[-1.607,-1.56,-1.61,-1.535,-1.62,-1.57,-1.62,-1.543,-1.57,-1.607],zs,(.035,3.30),.125,True)
    # eave and purlin, sawn flush to allow the run to continue
    beam((-2,-1.31,2.728),(2,-1.31,2.728),.184,.204,'shade',cuts=[(0,1,1,0,0),(.52,1.1,1,.127,0),(1,1,1,0,0)])
    beam((-2,-.10,3.066),(2,-.10,3.066),.154,.18,'shade')
    for i,x in enumerate(posts):
        s=1-2*i
        top=x+.082*s
        # Front kingpost in a shoe, hooked underneath the eave
        f=shoes[i]
        g=ring((x,-1.268,.244),X,Y,(.261,.237),square())
        bridge(f,g,sides('band',i))
        mid=ring((x+.038*s,-1.262,1.37),X,Y,(.226,.19),square())
        crown=ring((top,-1.296,2.587),X,Y,(.232,.2),square())
        for j,(a,b) in enumerate([(g,mid),(mid,crown)]):
            bridge(a,b,lambda k:strip(['post','shade','leg','shade'][k],.456*j,.456 if j==0 else .544),[(0,0),(0,1),(1,1),(1,0)])
        beam((x,-.132,0),(x+.05*s,-.127,3.02),.187,.184,'shade',seed=i)
        beam((top+.064*s,-1.315,2.117),(top+.599*s,-1.31,2.594),.146,.144,'shade',seed=4*i)
        beam((x,-1.256,2.799),(x,-.118,3.155),.17,.196,'shade',ref=X)
        # Slanted legs have a horizontal seat and vertical wall end
        a=[V(x+u*.149,-1.258+v*.198,-.4535) for u,v in square()]
        b=[V(x+u*.141,-.20,-1.724+v*.181) for u,v in square()]

        for j in range(4):
            k=link(j,4)
            face([a[j],a[k],b[k],b[j]],['shade','oak','tar','oak'][j],[(.08,1),(.08,0),(.72,0),(.72,1)],True)
        beam((x,-1.536,-.35),(x,.005,-.35),.207,.37,'shade',ref=X,ends=('oak',0),tones=['shade',None,'shade','tar'])
        beam((x,-.101,-2.0),(x,-.101,-.4535),.324,.20,'shade',ends=('iron',0),tones=['shade','tar',None,'shade'])
    # Uneven balusters, with a snapped stub to the right
    for i,x in enumerate([-1.086,-.352,.316,.956]):
        broken=i==3
        beam((x,-1.350,0),(x+.038*sin(i*22+1),-1.341,.241 if broken else .852),.119,.123,'shade' if i%2 else 'oak',ends=(0,'ash' if broken else 0),seed=i)
    beam((-2,-1.45,.866),(2,-1.45,.866),.168,.164,cuts=[(0,1,1,0,0),(.34,.957,.91,.037,.017),(.69,1,1,.014,-.008),(1,1,1,0,0)])
    beam((-2,-1.448,.37),(.34,-1.448,.37),.104,.113,'shade',ends=(0,'oak'))
    beam((1.52,-1.448,.37),(2,-1.448,.37),.104,.113,'shade')
    # A single folded sheet, grain continues around the rail.
    hem=[.427,.566,.315,.247,.324,.18,.26,.62,.428,.55]
    for i,z in enumerate(hem):
        t=i/9;x=-1.312+1.123*t
        fold=.022*cos(21*i)
        row=[V(x-.043,-1.15+fold,.685+.071*cos(i*13)),V(x,-1.303,.981+fold),
             V(x,-1.566,.973+.011*cos(i*23)),V(x-.043,-1.599+fold,z)]
        if i:
            for j,(f,g) in enumerate(zip([0,.202,.368],[.202,.368,1])):
                face([last[j],row[j],row[j+1],last[j+1]],'rag',rectangle((i-1)/9,g,t,f))
        last=row
def pulley(c):
    # At the boom end, wheel lies in the boom plane. Texture includes the axle and pins.
    A=unit(V(.952,-.373,0));B=np.cross(Z,A)
    rims=[]
    for s in (-1,1):
        l=[c+V(A*(x*.341)+Z*(y*.341)+B*(s*.106)) for x,y in ellipse(10)]
        disc(l,'wheel',s==1)
        rims.append(l)
    bridge(*rims,lambda i:strip('oak',i*.065,.175),flip=True)
def hook(c):
    # Flared shank to faceted crescent. Four-sided solid with a broken polished edge.
    a=unit(V(1,-.45,0));b=np.cross(Z,a)
    coords=[(0,.07,.16),(0,-.12,.169),(.159,-.255,.148),(.152,-.419,.138),(.034,-.53,.123),(-.12,-.504,.103),(-.205,-.412,.084),(-.198,-.292,.045)]
    points=[c+a*u+Z*v for u,v,r in coords]
    for i,(p,(_,_,r)) in enumerate(zip(points,coords)):
        tangent=unit(points[min(i+1,len(points)-1)]-points[max(i-1,0)])
        l=ring(p,np.cross(b,tangent),b,(r,r*.944),square())
        if i:
            bridge(last,l,lambda k:strip(['iron','lip','iron','shade'][k],.08*i,.22),[(0,0),(0,1),(1,1),(1,0)])
        else:cap(l,'iron',True,(a,b))
        last=l
    cap(l,'lip',False,(a,b))
def hoist():
    base=V(.006,.262,0);tip=V(-.144,.033,3.4)
    deck([-1.2,-.53,.363,1.2],[-1.2,-1.144,-1.2,-1.167],[0]*4,1.2,.244,ends=True,sockets={2:ring(base,X,Y,(.488,.488*1.01),square())})
    for i,s in enumerate([-1,1]):
        x=s*.901
        beam((x,-1.16,-.346),(x,1.19,-.346),.216,.289,'shade',ref=X,ends=('oak','shade'),tones=['shade',None,'shade','tar'])
        # Cut the seat off horizontally at the underside of the joist.
        A=ring((x,1.2,-1.955),X,Z,(.29,.31),square())
        B=ring((x,-.895,-.454),X,Y,(.247,.344),square())
        bridge(A,B,lambda k:strip(['shade','leg','oak','post'][k],.13,.69),[(0,0),(0,1),(1,1),(1,0)])
        cap(A,'iron',True,(X,Z))
    # Tapered trunk and its iron socket
    for j,(f,w) in enumerate([(0,.488),(.095,.425),(.118,.347),(.561,.324),(.883,.319),(.986,.339),(1,.263)]):
        p=lerp(base,tip,f)
        if j==3:p+=V(-.035,.039,0)
        l=ring(p,X,Y,(w,w*1.01),square())
        if j==5:
            root=[last[0],last[1],l[1],l[0]]
            bridge(last,l,lambda k:band(k) if k else None)
        elif j==1:bridge(last,l,sides('band'))
        elif j==2 or j==6:bridge(last,l,'iron')
        elif j:
            bridge(last,l,lambda i:strip(['post','shade','leg','shade'][i],0 if j==3 else .55,.55 if j==3 else .45),[(0,0),(0,1),(1,1),(1,0)])
        last=l
    cap(l,'ash')
    # cantilever with a crooked, raised fore end
    x=-.132
    for j,(y,z,w,t) in enumerate([(.27,3.142,.347,None),(-.96,3.165,.274,'oak'),(-1.672,3.20,.293,'oak'),(-1.938,3.212,.31,'wrap'),(-2.017,3.213,.247,'oak')]):
        l=ring((x,y,z),X,Z,(w,.321 if j!=4 else .23),square())
        if not j:l=root
        elif t=='wrap':bridge(last,l,'wrap',[(0,0),(1,0),(1,1),(0,1)])
        else:bridge(last,l,lambda i:strip(['tar','oak','ash','oak'][i],.13*j,.43),[(0,1),(0,0),(1,0),(1,1)])
        last=l
    cap(last,'shade',False,(X,Z))
    beam((-.113,.026,1.837),(x,-1.249,3.055),.197,.214,'oak',ref=X)
    c=V(x,-1.802,2.412)
    pulley(c)
    for s in (-1,1):
        cord(V(x+s*.099,-1.80,3.057),c+V(.137*s,-.104*s,.062),.077)
    # Riveted swivel replaces the top knot on the forged hook
    bridge(ring(c-Z*.444,X,Y,(.208,.204),square()),ring(c-Z*.308,X,Y,(.139,.143),square()),sides('band'))
    hook(c-Z*.48)
    p=V(-.027,-.033,-3.50)
    edge=pan(p,.787,9,.268)
    for j in [1,4,7]:cord(lerp(edge[j],p+Z*.26,.07)-Z*.002,V(0,0,-.59)+.051*unit((edge[j]-p)*V(1,1,0)),.063,j,True)
    knots=[ring((0,0,z),X,Y,d,square()) for z,d in [(-.59,.158),(-.46,.205),(-.243,.121)]]
    bridge(knots[0],knots[1],'wrap')
    bridge(knots[1],knots[2],sides('iron'))
    cap(knots[0],'iron',True)
