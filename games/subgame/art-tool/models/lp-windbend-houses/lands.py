"""Eight sets of hand placed construction profiles. Units in metres, +Z up."""
from loom import *

def farm():
    a=ring(4.32,2.89,-.10,.155);b=ring(4.21,2.83,2.93,.17)
    walls(a,b,['field','farmdoor',('field',(1,0,0,1))],['fieldside'],['fieldside','fieldside'],('beam',(.1,0,.4,1)),[0,.33,.67,1])
    # Turn a soft rectangular hip up at the corners. Carry the bend into
    # the tied capping timber. The short hips end against the timber end grain.
    def hip(x,y,z,c,lift):
        q=ring(x,y,z+lift,c)
        out=[]
        for i,p in enumerate(q):
            out.append(p)
            if i in (0,4):
                for s in (.29,.71):
                    u,v,_=lerp(p,q[i+1],s);out.append((u,v,z))
        return out
    soffit=hip(5.02,3.19,2.84,.39,.18)
    eaves=hip(5.31,3.4,3.13,.39,.23)
    upper=hip(3.08,.37,5.60,.14,.1)
    for i,j in enumerate((0,3,4,5,6,9,10,11)):
        k=(j+(3 if i%4==0 else 1))%12
        if i in (0,4):
            face([b[i],b[i+1],*soffit[j:j+4][::-1]],'umber',[(0,0),(1,0),(1,1),(.71,1),(.29,1),(0,1)])
        else:
            face([b[i],b[(i+1)%8],soffit[k],soffit[j]],'umber')
    strip(soffit,eaves,'thatch')
    lower=hip(4.31,1.92,4.24,.31,.17)
    fringe=hip(4.439,2.01,4.34,.31,.17)
    strip(lower,fringe,('thatch',(.05,.09,.95,.41)))
    for s,t,y0,y1 in [(eaves,lower,0,.463),(fringe,upper,.537,1)]:
        for j in range(12):
            v=span(s,t,j)
            if j in (4,10):
                u=(.5-s[j][1]*.085,.5-s[(j+1)%12][1]*.085,.5-t[(j+1)%12][1]*.085,.5-t[j][1]*.085)
            elif j in (3,5,9,11):u=(.11,.16,.15,.12)
            else:u=tuple(.5+p[0]/10.62 for p in v)
            face(v,'wheat',list(zip(u,[y0,y0,y1,y1])))
    c=hip(3.18,.42,5.80,.15,.12)
    d=hip(3.14,.34,6.09,.13,.12)
    strip(upper,c,'umber')
    for i in range(12):
        if i in (4,10):face(span(c,d,i),'end')
        elif i in (3,5,9,11):face(span(c,d,i),'beam')
        else:
            j=i%6;u=[0,.29,.71,1]
            face(span(c,d,i),'ridge',rect(u[j],0,u[j+1],1))
    rail(d[:4],d[9:5:-1],'beam')
    for i in [3,9]:
        face([d[j%12] for j in range(i,i+4)],'beam')

def stone_foot(x,y,z0,z1,t='ice',c=.25):
    a=ring(x,y,z0,c)
    b=ring(x-.07,y-.07,z1-.19,c)
    d=ring(x-.17,y-.17,z1,c*.8)
    for i in range(8):
        if i%2:face(span(a,b,i),(t,(.3,.08,.44,.92)))
        else:panels(span(a,b,i),[t,(t,(1,0,0,1))])
    strip(b,d,'cool' if t=='ice' else 'ivory')
    return d

def hut():
    a=stone_foot(4,3.25,-.50,.685)
    b=ring(3.73,3.04,.685,.15)
    strip(a,b,'frost')
    c=ring(3.71,3.01,3.13,.15)
    walls(b,c,['log','redDoor','log'],['shutter','bark'],['shutter','bark','shutter'],'beam',[0,.38,.62,1])
    # Soft snow over timber gable. A swept profile along y, with the right
    # slope cut and sized for the chimney. No roof faces inside the stack.
    xs=[-4.659,-4.28,-2.15,-.38,.13,.53,1.75,2.68,4.33,4.659]
    zs=[3.37,3.72,4.91,6.29,6.47,6.34,5.46,4.83,3.76,3.40]
    ys=[-4,-3.69,.50,1.48,3.69,4]
    def snowpt(i,j):
        lifts=[-.20,0,.075,.05,-.02,-.19]
        drifts=[.06,-.05,-.08,.04,.14,-.04]
        return (xs[i]*(.984 if j in (0,5) else 1),ys[j],zs[i]+lifts[j]+drifts[j]*abs(xs[i]/4.66)**3)
    for j in range(5):
        for i in range(9):
            if (i,j)==(6,2):continue
            k=j+1
            v=[snowpt(i,j),snowpt(i+1,j),snowpt(i+1,k),snowpt(i,k)]
            face(v,('snow' if i not in (0,8) else 'frost'),[((y+4)/8,1-abs(x)/4.7) if i not in (0,8) else ((y+4)/8,1 if p in ([1,2] if i==0 else [0,3]) else 0) for p,(x,y,z) in enumerate(v)])
    base=[snowpt(6,2),snowpt(7,2),snowpt(7,3),snowpt(6,3)]
    top=square(.39,.415,6.48,2.215,.99)
    lip=square(.51,.535,6.56,2.215,.99)
    cap=square(.46,.47,6.85,2.215,.99)
    strip(base,top,'ice');strip(top,lip,'slate');strip(lip,cap,'frost')
    flue=square(.268,.28,6.802,2.215,.99)
    strip(cap,flue,'snow')
    rim=square(.25,.26,6.562,2.215,.99)
    strip(flue,rim,'dark')
    roofcap(rim,'dark')
    e=square(4.36,3.77,3.04)
    bridge(c,e,'umber')
    for j,k in [(0,0),(5,3)]:
        upper=[snowpt(i,j) for i in range(10)]
        low=[(x*.95,y*.9425,max(3.16,z-.47)) for x,y,z in upper]
        low[0]=e[k];low[-1]=e[k+1 if j==0 else 2]
        rail(low,upper,'frost')
        face(low,'loft',[(.5+x/8.72,(z-3.04)/3.02) for x,y,z in low])
    for i,j,k in [(0,0,3),(9,1,2)]:
        path=[snowpt(i,p) for p in range(6)]
        face([e[j],e[k]]+path[::-1],'beam',[(0,0),(1,0)]+[((y+4)/8,1) for x,y,z in path[::-1]])

def shed():
    # Three joined bays with rolled jambs, nine inset light wells and
    # north light glazing, and a continuous folded zinc roof.
    bottom=ring(11,5.565,-.3,.29,cy=-.065)
    shoulder=ring(10.94,5.505,6.5,.23,cy=-.065)
    def bay(v,tex):
        f=[0,.369,.630,1]
        lo,hi=along(v,f)
        row=[lerp(a,b,.675) for a,b in zip(lo,hi)]
        # Three glazed panels share their mullions.
        for j,(l,r) in enumerate([(.126,.344),(.394,.603),(.655,.871)]):
            seg=span(row,hi,j)
            uv=rect(f[j],.675,f[j+1],1)
            u0=(l-f[j])/(f[j+1]-f[j]);u1=(r-f[j])/(f[j+1]-f[j])
            punched(seg,tex,(u0,.246,u1,.65),(0,.143,0),True,'slate',uv)
        u0=.135;u1=.862
        p=[lerp(lo[0],lo[-1],u) for u in (u0,u1)]
        q=[lerp(row[0],row[-1],u) for u in (u0,u1)]
        for a,b,x,y in [(0,0,0,u0),(-1,1,1,u1)]:
            face([lo[a],p[b],q[b],row[a]],tex,rect(x,0,y,.675))
        door=[p[0],p[1],q[1],q[0]]
        mid=inset(door,(.035,0,.965,.948));mid=shift(mid,(0,.085,0))
        inside=shift(mid,(0,.22,0))
        for j in [1,2,3]:
            face(span(door,mid,j),'slate')
            face(span(mid,inside,j),'dark')
        face(inside,tex,rect(.153,0,.844,.61))
    a,b=along(span(bottom,shoulder,0),[0,.333333,.666667,1])
    for i,t in enumerate(('pit','fast','pit')):bay(span(a,b,i),t)
    for i in (2,4,6):
        panels(span(bottom,shoulder,i),['service','vent'] if i!=4 else ['service','vent','service'])
    for i in (1,3,5,7):face(span(bottom,shoulder,i),'slate')
    plinth=square(11,5.55,6.58,cy=-.065)
    bridge(shoulder,plinth,'dark')
    ridge=square(11,5.55,6.78,cy=-.065)
    for i in (0,2):
        panels(span(plinth,ridge,i),['slate']*3)
    for i in (1,3):face(span(plinth,ridge,i),'slate')
    X=[-11,-11/3,11/3,11]
    for l,r in zip(X,X[1:]):
        path=[(l,6.78),(l+.31,6.92),(r-.47,8.935),(r-.15,8.985),(r,8.825),(r,6.78)]
        p,q=[[(x,y,z) for x,z in path] for y in (-5.615,5.485)]
        for loop in (p,q):
            # folded fascia running parallel to the roof angle
            low=[(x,y,max(6.78,z-.23)) for x,y,z in loop[:5]]
            low[0]=(l,loop[0][1],6.78)
            low[1]=(l+.37,loop[0][1],6.78)
            low[-1]=(r,loop[0][1],8.53)
            rail(low,loop,'slate')
            face(low[1:]+[loop[-1]],'tin',[((x-l)/(r-l),(z-6.78)/2.21) for x,y,z in low[1:]+[loop[-1]]])
        rail(p,q,['slate','tin','cool','slate'],skip=[1,4])
        face(span(p,q,1),'tin',[(0,0),(0,1),(1,1),(1,0)])
        v=[p[-1],q[-1],q[-2],p[-2]]
        panels(v,['sky','sky'])
def house():
    # Local west-facing entry, rotated a half turn at the end: the reference
    # house is the one building with its veranda on +Y.
    a=ring(4.33,3.03,-.25,.205)
    b=ring(4.3,3.03,3.15,.19)
    c=ring(4.3,3.03,3.47,.19)
    # Blue glass and the stone quoins
    walls(a,b,['bird','blue','blue','blue'],['blind','blue','blind'],['blind','blue','blue','blind'],'ivory',[0,.3,.3+.7/3,.3+1.4/3,1])
    strip(b,c,['ivory','ivory','ivory','ivory','ivory','ivory','ivory','ivory'],skip=[0])
    # Fade the narrow frieze into a bow-fronted sun blind. Its scalloped
    # edge shares the seam at the crown and is returned underneath.
    ba,ca=along(span(b,c,0),[0,.3,1])
    face(span(ba,ca,0),'ivory')
    count=6
    def arc(y,z,l,r):
        return [(l+(r-l)*i/count,y,z) for i in range(count+1)]
    high=arc(-3.87,3.26,-1.34,4.38)
    lip=arc(-4.4375,2.91,-1.36,4.6)
    lower=[(x,y+.075,z-.155) for x,y,z in lip]
    for i in range(count):
        def uv(t):return rect(i/count,*t[:1],(i+1)/count,t[1])
        foot=(i/count,(i+1)/count)
        front=[lerp(ca[1],ca[2],u) for u in foot]
        underside=[lerp(ba[1],ba[2],u) for u in foot]
        face([high[i],high[i+1],front[1],front[0]],'awning',uv((.56,1)))
        face(span(lip,high,i),'awning',uv((.205,.56)))
        m=lerp(lower[i],lower[i+1],.5);m=(m[0],m[1]-.025,m[2]-.106)
        u,v=foot
        face([lower[i],m,lower[i+1],lip[i+1],lip[i]],'awning',[(u,.05),((u+v)/2,.005),(v,.05),(v,.205),(u,.205)])
        face([*underside,lower[i+1],m,lower[i]],'rockface',[(u,0),(v,0),(v,.94),((u+v)/2,1),(u,.94)])
    for i,k in [(0,1),(-1,2)]:
        face([ba[k],ca[k],high[i],lip[i],lower[i]],'brass',[(1,0),(1,1),(.39,.82),(0,.3),(.05,0)])
    # A continuous white terrace with an azure course of coping.
    d=ring(4.515,3.3,3.58,.19)
    e=ring(4.48,3.28,3.78,.195)
    f=ring(4.4,3.17,3.86,.16)
    strip(c,d,'rockface');strip(d,e,'cerulean');strip(e,f,'cerulean')
    # open terrace with tower socket
    q=ring(1.37,2.09,3.86,.145,-2.95,.40)
    for i in range(8):
        v=span(f,q,i)
        face(v,'terrace',[(.5+x/8.81,.5+y/6.4) for x,y,z in v])
    w=ring(1.37,2.09,5.55,.145,-2.95,.40)
    strip(q,w,['blue','ivory','blind','ivory','blue','ivory','blind','ivory'])
    r=ring(1.80,2.38,5.66,.22,-2.95,.4)
    s=ring(1.8,2.38,5.80,.22,-2.95,.4)
    t=ring(1.34,1.94,6.10,.11,-2.95,.4)
    strip(w,r,'rockface');strip(r,s,'cerulean');strip(s,t,('tileB',(0,0,1,.27)))
    roofcap(t,'tileB')
    for cx in (-.2,3.2):
        def circle(r,z):return disk(r,z,8,cx,-3.745)
        p=circle(.306,-.205)
        q=circle(.45,.452)
        v=circle(.32,.458)
        strip(p,q,'pot',wrap=4);strip(q,v,'umber')
        foliage=circle(.525,.79)
        tips=circle(.389,1.187)
        for i,(x,y,z) in enumerate(tips):tips[i]=(x+.077*sin(i),y+.037*cos(i),z+.089*sin(i*5+cx))
        strip(v,foliage,'leaves',wrap=4,v1=.44)
        strip(foliage,tips,'leaves',wrap=4,v0=.44,v1=.87)
        tip(tips,(cx-.09,-3.73,1.38),('leaves',(.19,.75,.45,1)))
    for i,(poly,t,uv,lit) in enumerate(faces):faces[i]=([(-x,-y,z) for x,y,z in poly],t,uv,lit)

def cabin():
    base=ring(3.49,2.5,-.225,.115)
    eave=ring(3.49,2.5,2.755,.115)
    walls(base,eave,['shop','saloon','shop'],['crate','pine'],['crate','pine','crate'],'beam',[0,.371,.629,1])
    # One outline along the depth section, from porch to parapet to rear.
    ledge=square(3.8,3.55,2.54,0,-1.05)
    L,R=ledge[0],ledge[1]
    s=(-3.8,-2.68,2.79);S=(3.8,-2.68,2.79)
    slots=[(-3.43,-3.16),(-1.09,-.865),(.865,1.09),(3.16,3.43)]
    # horizontal plank soffit, four mortises for the timber uprights
    widths=[-3.8,-1.88,0,1.88,3.8]
    def surf(x,u):return (x,-4.60+1.92*u,2.54+.25*u)
    for i,(x0,x1) in enumerate(slots):
        a,b=widths[i:i+2]
        v=[surf(a,0),surf(b,0),surf(b,1),surf(a,1)]
        tenon=punched(v,'umber',((x0-a)/(b-a),.068,(x1-a)/(b-a),.207),lamp=None)
        feet=[(x,y,-.30) for x,y,z in tenon]
        leg=[(x*.79+(x0+x1)*.105,y*.77-4.339*.23,2.16) for x,y,z in tenon]
        strip(feet,leg,[('post',(0,0,1,.77)),'umber',('post',(0,0,1,.77)),'umber'])
        strip(leg,tenon,[('post',(0,.77,1,1)),'beam',('post',(0,.77,1,1)),'beam'])
    rail([s,S],eave[:2],'umber')
    p=(-3.8,-4.6,2.73);P=(3.8,-4.6,2.73)
    q=(-3.8,-2.68,3.108);Q=(3.8,-2.68,3.108)
    face([L,R,P,p],'beam');panels([p,P,Q,q],[('pine',(0,1,1,0))]*3)
    for i,j in [(0,1),(1,-1)]:
        face([[L,R][i],[s,S][i],[q,Q][i],[p,P][i]],'cedar')
    # Raised, arched false front with a star-and-wings badge
    X=[-3.8,-3.45,-1.66,-.88,.88,1.66,3.45,3.8]
    Z=[3.93,4.19,4.19,4.55,4.55,4.19,4.19,3.93]
    crown=[(x,-2.68,z) for x,z in zip(X,Z)]
    back=shift(crown,(0,.35,0))
    for i in range(len(X)-1):
        v=[(X[i],-2.68,q[2]),(X[i+1],-2.68,q[2]),crown[i+1],crown[i]]
        face(v,'sign',rect(.5+X[i]/7.6,0,.5+X[i+1]/7.6,1))
    rail(crown,back,'cedar')
    y0=-2.33
    top=[(-3.8,y0,3.62),(3.8,y0,3.62)]
    face(top+back[::-1],'pine',[(0,0),(1,0)]+[(.5+x/7.6,(z-3.62)/.93) for x,y,z in back[::-1]])
    rim=[(-3.55,2.5,3.12),(3.55,2.5,3.12)]
    panels([rim[1],rim[0],top[0],top[1]],['tin','tin'])
    for i,k,j in [(0,7,6),(1,2,3)]:
        face([[s,S][i],[q,Q][i],crown[i*7],back[i*7],top[i],rim[i],eave[j],eave[k],eave[i]],'beam',[(0,0),(0,.34),(0,1),(.07,1),(.07,.63),(1,.33),(.95,0),(.067,0),(.022,.071)])
    face([*eave[3:7],*rim],'beam',[(1,0),(.97,0),(.03,0),(0,0),(0,1),(1,1)])
    # Oak rain butt with a rolled metal hoop
    def keg(r,z):return disk(r,z,8,4.4,-3.41)
    foot=keg(.491,-.17);belly=keg(.62,.523);lid=keg(.481,1.3)
    strip(foot,belly,'keg',wrap=4,v1=.5)
    strip(belly,lid,'keg',wrap=4,v0=.5);roofcap(lid,'end')

def shrine():
    foot=ring(2.20,1.90,-.10,.19)
    curb=ring(2.10,1.80,.60,.12)
    step=square(2.03,1.77,.76)
    strip(foot,curb,[(('block',(0,0,1,.68)) if i%2==0 else 'rockface') for i in range(8)])
    bridge(curb,step,'ivory')
    base=square(1.5,1.28,.76,0,.19)
    top=square(1.5,1.28,2.94,0,.19)
    eave=square(2.44,2.39,2.94)
    strip(base,top,['temple','lattice','pine','lattice'],skip=[0])
    panels(span(base,top,0),['lattice','temple','lattice'],[0,.226,.774,1])
    # boardwalk and soffit with timber post sockets
    for a,b,t in ((step,base,'rockface'),(eave,top,'umber')):
        strip(a,b,t,skip=[0])
        for sign in (-1,1):
            x=1.37*sign
            v=[(0,a[0][1],a[0][2]),(sign*a[1][0],a[0][1],a[0][2]),(sign*b[1][0],b[0][1],a[0][2]),(0,b[0][1],a[0][2])]
            hole=square(.153,.15,a[0][2],x,-1.452)
            if sign<0:hole=[hole[i] for i in [1,0,3,2]]
            strip(v,hole,t)
    ties=[]
    for sign in (-1,1):
        x=1.37*sign
        A=square(.153,.15,.76,x,-1.452)
        B=square(.153,.15,2.94,x,-1.452)
        k=1 if sign<0 else 3
        strip(A,B,['vermilion','red','vermilion','red'],skip=[k])
        v=span(A,B,k)
        cord=punched(v,'red',(.20,.791,.80,.874),lamp=None)
        ties.append(cord if sign<0 else [cord[i] for i in [1,0,3,2]])
    mid=shift(ties[0],(.936,-.204,-.285))
    mid2=shift(mid,(.562,0,0))
    for A,B in [(ties[0],mid),(mid,mid2),(mid2,ties[1])]:
        for i in range(4):face(span(A,B,i),'braid',[(0,0),(0,1),(1,1),(1,0)])
    # Temple roof in swept bronze, with upturned corners and gilded ridge.
    profile=[(-2.756,3.47),(-1.68,3.56),(-.30,4.43),(-.15,4.72),(.15,4.72),(.30,4.43),(1.68,3.56),(2.756,3.47)]
    rows=[[(x,y,z+(.17*(abs(x)/2.76)**2+.055 if y else -.125)) for x,z in profile] for y in (-2.6,0,2.6)]
    for p,q in zip(rows,rows[1:]):
        for i,t in enumerate(('jade','jade','patina','brass','patina','jade','jade')):
            v=span(p,q,i)
            if t=='jade':face(v,t,[((2.6-abs(y))/2.6,1-(abs(x)-.3)/2.456) for x,y,z in v])
            else:face(v,t,[(0,0),(0,1),(1,1),(1,0)])
    for k,j in [(0,0),(2,3)]:
        r=rows[k]
        under=[(x*.92,y*.91923,z-.224) for x,y,z in r]
        under=[(x,(-2.39 if not k else 2.39),z) for x,y,z in under]
        rail(under,r,['patina','patina','brass','scroll','brass','patina','patina'])
        poly=[eave[j]]+under+[eave[1 if not k else 2]]
        face(poly,'pediment',[(.5+x/5.10,(z-2.94)/1.63) for x,y,z in poly])
    for j,l,m in [(0,0,3),(7,1,2)]:
        a,b,c=[row[j] for row in rows]
        A=(a[0]*.92,-2.39,a[2]-.224);C=(c[0]*.92,2.39,c[2]-.224)
        face([A,a,b,c,C,eave[m],eave[l]],'patina',[(.04,.51),(0,1),(.5,.87),(1,1),(.96,.51),(.95,0),(.05,0)])

def lighthouse():
    # Continuous rock apron. The inside of the crescent joins the tower
    # foundation and the straight edge to the east becomes the keeper's pier.
    outline=[(0,5.39),(-2.91,4.69),(-4.79,2.46),(-5.095,.04),(-4.36,-2.89),(-2.81,-4.44),(.08,-5.39),(2.53,-4.65),(3.39,-3.11),(3.39,-1.1),(3.39,1.13),(2.51,4.43)]
    lower=[(x*1.12 if i not in (8,9,10) else x,y*1.113 if i not in (8,9,10) else y,-1.5) for i,(x,y) in enumerate(outline)]
    ledge=[(x,y,.61+.22*sin(11*i) if i not in (8,9,10) else .61) for i,(x,y) in enumerate(outline)]
    walk=[(x*.91,y*.9,.98) for x,y in outline]
    strip(lower,ledge,'block',skip=[8,9])
    strip(ledge,walk,'rockface')
    def circle(r,z):return disk(r,z,12,delta=pi)
    plinth=circle(2.89,.98)
    strip(walk,plinth,'rockface')
    def course(prev,r,z,tex):
        up=circle(r,z)
        strip(prev,up,tex)
        return up
    foot=course(plinth,2.85,1.31,'slate')
    start=course(foot,2.68,1.46,'ivory')
    finish=circle(1.68,15.39)
    strip(start,finish,'light',wrap=12)
    gallery=course(finish,1.84,15.53,'dark')
    gallery=course(gallery,2.36,15.98,'slate')
    gallery=course(gallery,2.49,16.18,'brass')
    gallery=course(gallery,2.42,16.72,'balcony')
    gallery=course(gallery,2.27,16.72,'slate')
    gallery=course(gallery,2.23,16.26,'dark')
    gallery=course(gallery,1.29,16.26,'slate')
    lensbase=course(gallery,1.20,16.52,'brass')
    lens=circle(1.2,18.1)
    strip(lensbase,lens,'lens',lit=True)
    rim=course(lens,1.56,18.19,'dark')
    rim=course(rim,1.55,18.34,'red')
    rim=course(rim,1.04,18.97,'copper')
    rim=course(rim,.32,19.41,'red')
    rim=course(rim,.18,19.62,'brass')
    tip(rim,(0,0,20),'brass')
    # east extension of the rock terrace
    U=[ledge[8],(8.58,-3.11,.61),(8.58,1.13,.61),ledge[10]]
    D=[lower[8],(8.85,-3.46,-1.5),(8.85,1.47,-1.5),lower[10]]
    strip(D,U,'block',skip=[3])
    A=ring(2.455,1.97,.70,.16,6,-.99)
    B=ring(2.405,1.94,3.45,.15,6,-.99)
    bridge(A,U,'ivory')
    walls(A,B,['niche','port','niche'],['blind'],['blue','blue'],'ivory',[0,.284,.716,1])
    g=square(2.83,2.35,3.45,6,-1)
    bridge(B,g,'rockface')
    for i,j in [(0,1),(3,2)]:
        y=g[i][1]
        left=(3.043,y,3.62);right=(8.957,y,3.62)
        tipL=(5.86,y,5.16);tipR=(6.14,y,5.16)
        path=[left,tipL,tipR,right]
        inner=[g[i],(6,y,4.90),g[j]]
        face(inner,'white')
        face([inner[0],inner[1],tipL,left],'red')
        face([inner[1],inner[2],right,tipR],'red')
        face([inner[1],tipL,tipR],'brass')
        if not i:front=path
        else:rear=path
    for i,j,k in [(0,0,3),(3,1,2)]:
        face([g[j],g[k],rear[i],front[i]],'umber')
    for i in range(3):
        v=span(front,rear,i)
        if i==1:face(v,'red')
        else:face(v,'tileR',[(.5+(y+1)/4.7,(z-3.62)/1.54) for x,y,z in v])


def pump():
    # Timber trestle. Triangular section corner stiles widen into two
    # integral platforms. Their inside diagonals carve the apron notches.
    levels=[(-.31,1.379,.251),(2.10,1.035,.225),(2.30,1.006,.224),(4.49,.696,.2),(4.70,.666,.199),(7.83,.21,.16)]
    def feet(level,k):
        z,x,w=levels[level]
        p=square(x,x,z)
        return [lerp(p[k],p[k-1],w/(2*x)),p[k],lerp(p[k],p[(k+1)%4],w/(2*x))]
    for i in range(4):
        j=(i+1)%4
        for k in (0,2,4):
            a,b=feet(k,i),feet(k+1,i)
            face([a[2],a[0],b[0],b[2]],'umber')
        for m in (0,1):
            A=feet(0,i);B=feet(5,i)
            # The leg is one board, without cuts at the intermediate platforms.
            a,b=A[m:m+2];c,d=B[m:m+2]
            poly=[a,b]
            uv=[(0,0),(1,0)]
            for k in (1,2,3,4) if m==1 else ():
                p=feet(k,i)[2]
                poly.append(p);uv.append((1,(p[2]+.31)/8.14))
            poly.extend([d,c]);uv.extend([(1,1),(0,1)])
            for k in (4,3,2,1) if m==0 else ():
                p=feet(k,i)[0]
                poly.append(p);uv.append((0,(p[2]+.31)/8.14))
            face(poly,'post' if m else ('post',(1,0,0,1)),uv)
        for k in (1,3):
            face([feet(k,i)[2],feet(k,j)[0],feet(k+1,j)[0],feet(k+1,i)[2]],'cedar')
    for k in range(1,6):
        loop=[p for i in range(4) for p in feet(k,i)[::2]]
        roofcap(loop,'pine' if k%2==0 else 'umber')
    # Solid eight-vane pinwheel, each blade spans one sector of the rotor.
    def xyz(r,theta,y):
        return (r*sin(theta),y,8+r*cos(theta))
    def wheel(y):
        return [xyz(.34,(i-.5)*tau/8,y) for i in range(8)]
    A=wheel(-.812);B=wheel(-.657)
    face(A,'fan',[(.5+x/.68,.5+(z-8)/.68) for x,y,z in A])
    for i in range(8):
        j=(i+1)%8
        u=i*tau/8
        L=xyz(1.635,u-.194,-.864)
        R=xyz(1.639,u+.286,-.585)
        l=shift([L],(0,.068,0))[0];r=shift([R],(0,.068,0))[0]
        t='copper' if i%2==0 else 'milk'
        face([A[i],A[j],R,L],t)
        face([B[i],B[j],r,l],t)
        face([A[i],L,l,B[i]],'slate')
        face([A[j],R,r,B[j]],'slate')
        face([L,R,r,l],'ivory')
    # Rotor bearing to tail boom. Cut the bearing's underside to receive the
    # leg tops. The broad end of the rudder remains over the rear.
    def boom(y,w,s):
        return [(x,y,z+8) for x,z in rect(-w,-s,w,s)]
    root=boom(-.21,.21,.17)
    out=boom(.21,.21,.17)
    for i,idx in enumerate([[3,4,5],[1,2,3],[7,0,1],[5,6,7]]):
        face([root[i],root[(i+1)%4]]+[B[k] for k in idx],'slate',[(0,0),(1,0)]+[(1-k/(len(idx)-1),1) for k in range(len(idx))])
    strip(root,out,'beam',skip=[0])
    pivot=boom(1.35,.063,.071)
    tail=boom(2.40,.055,.695)
    strip(out,pivot,'beam')
    strip(pivot,tail,['red','flag','red','flag'])
    face(tail,'red')
