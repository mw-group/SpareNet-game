# Control cage in easel coordinates: x right, d towards the player, y down.
import bpy,bmesh,numpy as np
from math import *
from mathutils import Vector
P=1000/3.955278623848
v=[]; weights=[]; faces=[]; charts={}; maps={}
def chart(n,rect,paint):
    charts[n]=rect
    maps[n]=paint
def vert(x,d,y,w):
    w={w:1} if isinstance(w,str) else {k:a for k,a in w.items() if a>0.0001}
    assert len(w)<=4
    weights.append({k:a/sum(w.values()) for k,a in w.items()})
    v.append((x,d,y))
    return len(v)-1
def mix(a,b,t):return a+(b-a)*t
def sat(t):return max(0,min(1,t))
def ease(t):
    t=sat(t)
    return t*t*(3-2*t)
def row(r,i):return r[i%len(r)]
def poly(ids,c,uv,obj='body',paint=None):
    # split diagonal along the less distorted pair
    if len(ids)==4:
        a,b,d,e=[Vector(v[i]) for i in ids]
        k=0 if (a-d).length < (b-e).length else 1
        if c.startswith("sleeve") and uv[0][1]<.09:k=1
        for f in ((0,1,2),(0,2,3)):
            j=[(l+k)%4 for l in f]
            faces.append(([ids[l] for l in j],c,[uv[l] for l in j],obj,paint))
    else: faces.append((list(ids),c,list(uv),obj,paint))
def strip(a,b,c,ya,yb,obj='body',skip=(),start=None,fn=None):
    # bridge loops of arbitrary counts with monotonic chart coordinates
    m,n=len(a),len(b)
    i=j=0
    def corner(r,k,y):
        ii=k+(start if start!=None else -len(r)//2)
        u=k/len(r)
        return row(r,ii), (u,y) if fn is None else fn(r,ii,u,y)
    while i<m or j<n:
        ii=(i+1)*n;jj=(j+1)*m
        F=[corner(a,i,ya)]
        idx=(i+(start if start!=None else -m//2))%m
        if ii<=jj:
            i+=1;F.append(corner(a,i,ya))
        if ii>=jj:
            F.append(corner(b,j+1,yb))
        F.append(corner(b,j,yb))
        if ii>=jj:j+=1
        if idx in skip:continue
        poly(*([z[0] for z in F],c,[z[1] for z in F]),obj(idx) if callable(obj) else obj)
def tip(r,p,c,y,end,obj='body',start=0,x0=0,x1=1):
    for j in range(len(r)):
        poly([row(r,j+start),row(r,j+start+1),p],c,[(mix(x0,x1,k/len(r)),t) for k,t in [(j,y),(j+1,y),(j+.5,end)]],obj)
def half(f,n):return [f(i if i<=n//2 else n-i,1 if i<=n//2 else -1) for i in range(n)]
def head():
    # Front coordinates describe the carved brow, bridge, orbital rim and inner hairline.
    # Eight front profiles, then six around the occiput.
    chart('mask',(488,332,530,231),'mask')
    # Y, depth at 0..7, x at 1..7, source x at 1..7, source y on face, side extent, rear depth
    specs=[
    (137,[78,77,75,71,64,54,40,20],[11,22,32,42,52,59,64],[35,70,110,144,172,194,207],36,64,39),
    (159,[83,81,79,78,75,63,47,23],[10,19,30,41,50,58,66],[31,59,96,126,158,181,202],96,66,42),
    (181,[79,81,87,89,85,69,51,28],[6,12,24,37,45,55,66],[17,33,68,114,137,164,206],157,66,45),
    (197,[89,75,69,67,72,77,50,16],[5,11,21,32,42,56,79],[14,31,61,96,127,159,237],205,79,48),
    (211,[99,85,78,81,87,76,45,18],[6,12,22,34,45,56,81],[17,34,61,98,132,163,239],246,81,51),
    (222,[108,98,90,86,78,67,40,19],[6,12,20,30,41,52,66],[17,34,56,84,114,148,198],286,66,54),
    (234,[112,96,92,87,83,70,46,18],[5,11,17,26,39,57,79],[15,31,48,79,113,163,222],318,79,59),
    (241,[93,92,90,90,87,72,48,21],[6,13,19,28,40,59,90],[18,39,55,80,115,170,269],335,90,60),
    (249,[82,82,83,90,90,76,48,16],[7,14,22,29,41,59,94],[21,41,61,84,119,168,275],350,94,60),
    (259,[97,96,95,91,96,79,50,14],[7,14,22,31,44,56,82],[20,40,60,88,128,165,242],372,82,63),
    (277,[111,109,104,100,98,82,55,14],[8,16,25,32,47,58,73],[23,45,68,93,144,176,220],421,73,60),
    (296,[123,122,119,110,102,68,40,10],[10,20,30,38,44,54,70],[28,56,87,116,143,170,215],483,70,56)]
    rings=[];coords={}
    def hm(r,i,u,t):
        return (u,t,*coords[row(r,i)])
    T=[0,.1,.20,.282,.37,.44,.515,.566,.624,.692,.81,1]
    for j,(y,dep,x,uv,h,w,back) in enumerate(specs):
        def point(i,s):
            if i<=7: X,D,U=([0]+x)[i],dep[i],([0]+uv)[i]
            else:
                a=(i-7)*pi/14
                X=w*cos(a);D=dep[7]-(dep[7]+back)*sin(a)
                U=0
            Y=y
            if j==1 and i<5:Y+= [9,6,1,-6,-5][i]
            if j==2 and i<5:Y+= [9,10,8,0,-9][i]
            if j==7 and i==0:Y=240
            if j==9 and i<4:Y+=[-2,-1,1,4][i]
            if i in (7,8,9,10) and j in (3,4,7,8):
                Y-=([7,5,2,0] if j<6 else [11,9,3,1])[i-7]
            if j==11 and i>=5:
                Y-=10*min(1,(i-4)*.45)
                D+=max(0,8-(i-5)*2)
            jaw=[0,0,0,0,0,0,0,.06,.47,.90,.99,1][j]*(1-ease((i-2)/4))
            neck=ease((j-8)/4)*ease((i-4)/3)*.54
            k=vert(s*X,D,Y,{'jaw':jaw,'neck':neck,'head':1-jaw-neck})
            # Map the temples to a profile painting, fading to the back painting across curls
            H=h
            if j==1 and i<5:H+=[23,17,6,-12,-9][i]
            if j==2 and i<5:H+=[26,28,21,0,-17][i]
            if j==9 and i<4:H+=[-6,-2,3,11][i]
            if i>=5:
                H=[36,100,148,196,234,275,303,332,370,399,446,505][j]
                if i==7 and j in (3,4,7,8):H-=20
            B=1471+s*X*min(2.9,252/w)
            side= [1090,1060,1015,945,865,779,694,658,689,716,748,784,807,833,850][i]
            if j<3:side=max(side,722 if j<2 else 699)
            if j>9:side=max(side,672)
            coords[k]=[306+s*U,H,side,H+(10 if j<5 else -5),B,H, i]
            return k
        r=half(point,28);rings.append(r)
        if j: strip(rings[-2],r,'mask',T[j-1],T[j],fn=hm)
    # branch the lower lip & chin away from throat, maintaining a common boundary
    last=rings[-1]
    throat=[vert(s*x,d,y,{'head':.35,'neck':.35,'chest':.3}) for s,x,d,y in [(1,0,73,292),(1,19,72,290),(1,33,82,292),(-1,33,82,292),(-1,19,72,290)]]
    base=throat[:3]+last[4:-3]+throat[3:] # 26
    beard=last[:5]+[throat[2],throat[1],throat[0],throat[4],throat[3]]+last[-4:]
    chart('beard',(464,575,190,98),'beard')
    t=0
    for j,(x,d,y,rx,rd,T2) in enumerate([(2,124,311,39,22,.21),(8,139,339,33,22,.43),(7,143,358,23,18,.61),(-2,130,376,13,12,.78),(-5,136,392,6,7,.91)]):
        R=[]
        for i in range(14):
            a=i*2*pi/14
            b=ease((j+1)/2.4)
            jaw=.60+.40*b+.20*cos(a)*(1-b)
            R.append(vert(x+rx*sin(a),d+rd*cos(a),y+sin(a)*3,{'jaw':jaw,'head':1-jaw}))
        strip(beard,R,'beard',t,T2)
        beard=R;t=T2
    tip(beard,vert(0,139,403,'jaw'),'beard',t,1,start=-7)
    crown(rings[0])
    return base
def crown(join):
    # six candles fork out of an annular pool, sharing their bottom edges with the central pinnacle.
    chart('circlet',(464,685,554,46),'circlet')
    def circle(n,r,y):
        return [vert(sin(i*2*pi/n)*r,19+r*cos(i*2*pi/n),y+(4*cos(i*pi/2) if n==24 else 0),'head') for i in range(n)]
    ext=circle(24,64,118);inner=circle(12,31,115)
    strip(ext,join,'circlet',0,1)
    chart('spire',(666,575,145,98),'spire')
    prev=inner;t=1
    for x,y,r,q in [(0,89,21,.80),(1,51,15,.47),(-3,26,9,.22),(1,14,4,.1)]:
        loop=[vert(x+sin(i*pi/6)*r,19+r*cos(i*pi/6),y+2*cos(i*pi/3),'head') for i in range(12)]
        strip(prev,loop,'spire',t,q)
        prev=loop;t=q
    tip(prev,vert(2,21,6,'head'),'spire',.10,0,start=-6)
    for j in range(6):
        a=j*pi/3
        bottom=[row(ext,4*j+i) for i in [0,1,2]]+[row(inner,2*j+i) for i in [1,0,-1]]+[row(ext,4*j+i) for i in [-2,-1]]
        # the corner between two candles needs a supporting radial midpoint
        if j==0:
            mids=[vert(47*sin((k+.5)*pi/3),19+47*cos((k+.5)*pi/3),122,'head') for k in range(6)]
        bottom.insert(3,mids[j]);bottom.insert(7,mids[j-1])
        H=[67,42,72,55,70,44][j]
        x=61*sin(a);d=19+61*cos(a)
        c='cand%d'%j
        chart(c,(464+93*j,743,80,80),'candle')
        prev=bottom;t=1
        for y,r,u,rad in [(110,16,.78,54),(H+11,13,.38,60),(H,16,.22,61),(H-4,12,.12,61)]:
            R=[]
            for i in range(8):
                b=i*pi/4+a
                R.append(vert(rad*sin(a)+r*sin(b),19+rad*cos(a)+r*cos(b),y+2*sin(b*2+j),'head'))
            strip(prev,R,c,t,u)
            prev=R;t=u
        tip(prev,vert(x,d,H-1,'head'),c,t,0,start=-4)
        # Luminous teardrop
        c='fire%d'%j
        chart(c,(823+33*j,575,21,98),'fire')
        prev=None
        for y,r,l,t in [(H-6,4,0,.87),(H-14,7.6,1,.64),(H-23,4.1,3,.33)]:
            R=[vert(x+l+sin(i*2*pi/5)*r,d+r*cos(i*2*pi/5),y,{'head':.75,'flame':.25}) for i in range(5)]
            if prev:strip(prev,R,c,T,t,'glow',start=0)
            else:tip(R,vert(x,d,H-8,'head'),c,t,1,'glow')
            T=t;prev=R
        tip(prev,vert(x+1,d,H-35,{'head':.25,'flame':.75}),c,t,0,'glow')
def eyes():
    for sign in (-1,1):
        # Cut an iris into the face, keeping the boundary welded and animated with the head
        p=min(range(len(v)),key=lambda k: (Vector(v[k])-Vector((sign*21,67,197))).length)
        fan=[f for f in faces if p in f[0] and f[1]=='mask']
        R={}
        for f in fan:
            ids,c,uv,obj,_=f
            k=ids.index(p)
            u0=np.array(uv[k])
            A=[ids[(k+j)%3] for j in [1,2]]
            U=[np.array(uv[(k+j)%3]) for j in [1,2]]
            r=[];u=[]
            for i,q in zip(A,U):
                t=min(.72,12/np.linalg.norm((q-u0)[2:4]))
                if i not in R:R[i]=vert(*(mix(np.array(v[p]),np.array(v[i]),t)+[0,1.1,0]),'head')
                r.append(R[i]);u.append(mix(u0,q,t))
            faces.remove(f)
            poly([p]+r,c,[u0]+u,'glow')
            poly([r[0]]+A+[r[1]],c,[u[0]]+U+[u[1]])
        x,d,y=v[p];v[p]=(x,d+6,y)
def body():
    base=head()
    eyes()
    chart('coat',(6,332,470,231),'coat')
    rings=[]
    for j,(y,w,d,t) in enumerate([(296,137,68,.087),(342,139,102,.3),(411,118,91,.54),(462,108,84,.715),(506,94,77,.849),(511,99,80,.88),(538,98,79,.97),(543,95,76,1)]):
        def pt(i,s):
            a=i*pi/12; X=w*sin(a);D=d*cos(a);Y=y
            if i<=4 and j<3:
                D+=[(0,1,1,0,0),(1,5,6,7,9),(10,8,3,4,5)][j][i]
            if j==0:
                Y+=[10,9,13,9,-5,-15,-20,-15,-5,4,3,1,0][i]
                if i in [4,5,7,8]:D*=1.46
            if j==1:
                if i in [4,8]:D*=1.32
            if j==2:
                if i in [4,5,6,7,8]:
                    Y-=[6,2,0,3,8][i-4];D*=1.19
            if j>2:
                D+=max(0,1-abs(i-1)*.46)*2
            arm=([.31,.44,.54,.49,.32] if j==0 else [.47,.5,.51,.5,.47] if j==1 else [.29,.35,.38,.35,.29] if j==2 else [.03,.06,.08,.06,.03] if j==3 else [0]*5)[i-4] if 4<=i<=8 else 0
            if i in (3,9): arm=[.12,.15,.09,0,0,0,0,0][j]
            if j==1 and 4<i<8:return -1
            hips=ease((y-475)/74)
            chest=(1-ease((y-375)/113))*(1-arm)
            neck=.17*(1-ease((i-1)/3)) if j==0 else 0
            return vert(s*X,D,Y,{'hips':hips,'spine':1-chest-arm-hips,'chest':chest-neck,'neck':neck,'arm'+('R' if s==1 else 'L'):arm})
        r=half(pt,24)
        if j==0:strip(base,r,'coat',0,t,lambda i:'shell' if i<5 or i>=21 else 'body')
        else:strip(rings[-1],r,'coat',prev,t,(lambda i:'shell' if i<4 or i>=20 else 'body') if j<=3 else 'body',skip=[4,5,6,7,16,17,18,19] if j in [1,2] else ())
        prev=t;rings.append(r)
    print('head and coat',len(v))
    for s in [1,-1]:
        armloop=[rings[a][s*i] for a,i in ((1,4),(0,4),(0,5),(0,6),(0,7),(0,8),(1,8),(2,8),(2,7),(2,6),(2,5),(2,4))]
        sleeve(s,armloop)
    print('plus arms',len(v))
    skirt(rings[-1])
    print('plus skirt and legs',len(v))
def sleeve(s,loop):
    code='R' if s==1 else 'L'
    c='sleeve'+code
    chart(c,(6+(s<0)*228,575,216,246),'sleeve')
    # Centerline, fore-aft and transverse radii, angle of sleeve, paint row, arm/fore/hand influences
    prev=loop;T=0
    for j,(x,d,y,h,r,tilt,t,w) in enumerate([
    (165,0,344,65,77,.33,.138,(.78,0,0)),
    (192,0,397,55,61,.61,.275,(.92,.06,0)),
    (216,0,433,46,48,.67,.39,(.72,.28,0)),
    (234,1,457,44,50,.69,.46,(.41,.59,0)),
    (253,7,481,49,55,.71,.56,(.12,.88,0)),
    (267,10,500,54,60,.72,.64,(0,1,0)),
    (288,13,528,61,67,.71,.755,(0,.97,.03)),
    (298,14,541,66,72,.70,.81,(0,.95,.05)),
    (304,15,548,64,70,.70,.84,(0,.93,.07)),
    (299,15,542,58,63,.70,.865,(0,.94,.06)),
    (289,14,529,26,31,.70,.94,(0,.91,.09)),
    (318,18,560,20,24,.70,1,(0,.5,.50))]):
        R=[]
        for i in range(12):
            a=i*pi/6;f=sin(a);g=cos(a)
            wave=(sin(a*3+.7)*4 if j<5 else sin(4*a+1)*4 if j<10 else 0)
            stretch= (-f*13 if j==0 else max(0,-f)*min(1,max(0,(j-3)/3))*22 if j<10 else 0)
            X=x+f*(r+wave)*cos(tilt)+stretch*sin(tilt)
            Y=y-f*(r+wave)*sin(tilt)+stretch*cos(tilt)
            if j==0:
                Y-=f*2
                X+=31*max(0,-f)**2-4*(1-f)+11;Y+=5*max(0,-f)
            W={'arm'+code:w[0],'fore'+code:w[1],'hand'+code:w[2],'chest':1-sum(w)}
            R.append(vert(s*X,d+g*(h+wave),Y,W))
        if j==0:prev=prev[2:]+prev[:2]
        strip(prev,R,c,T,t,(lambda i:'body' if 5<=i<=10 else 'shell') if j<=1 else 'body',start=-3)
        T=t;prev=R
    palm(s,prev,code)
def palm(s,prev,code):
    # Knuckles in a shallow arc. Three fused web spaces and an opposing thumb.
    c='palm'+code
    chart(c,(6+(s<0)*228,833,216,65),'palm')
    o=Vector((318,18,560))
    along=Vector((.53,.10,.845)).normalized()
    width=Vector((.76,-.49,-.42)).normalized()
    out=along.cross(width).normalized()
    width=out.cross(along)
    def point(x,d,t,h=1): 
        p=o+width*x+out*d+along*t
        return vert(p.x*s,p.y,p.z,{'hand'+code:h,'fore'+code:1-h})
    # top of palm
    R=[point(sin(i*pi/6-.50)*26,cos(i*pi/6-.50)*19,27,.85) for i in range(12)]
    strip(prev,R,c,0,.37,start=-3)
    # boundary of hand fan, one front and back edge per digit plus side wall
    front=[];back=[]
    for i in range(5):
        x=[-49,-24,0,24,45][i];t=[48,62,74,77,68][i]
        front.append(point(x,15-(i-2)**2*1.7,t))
        back.append(point(x,-14+(i-2)**2,t-2))
    right=point(48,0,66);left=point(-50,0,45)
    B=front[2:]+[right]+back[::-1]+[left]+front[:2]
    # equalise cross section
    B.insert(1,point(12,16,76))
    B.insert(8,point(-12,-16,69))
    strip(R,B,c,.37,1,start=-3)
    center=[left]+[point(x,0,t) for x,t in [(-24,64),(0,75),(24,80)]]+[right]
    for i in range(4):
        r=[front[i],front[i+1],center[i+1],back[i+1],back[i],center[i]]
        if i==2:r.insert(1,B[1])
        if i==1:r.insert(-2,B[8])
        c='digit'+code+str(i)
        chart(c,(6+(s<0)*228+i*57,910,45,108),'digit')
        T=0
        # distance, lateral offset and flexion
        path=[[(61,-55,4,12),(82,-64,9,10),(100,-63,14,8),(109,-61,19,5),(116,-58,23,0)],
              [(94,-17,3,10.5),(120,-20,-6,9),(137,-26,-20,6),(150,-34,-27,4),(158,-34,-30,0)],
              [(106,13,6,12),(135,10,-4,10),(148,0,-17,7),(173,-7,-24,4),(181,-8,-24,0)],
              [(98,41,4,10),(118,39,-3,8),(136,30,-14,6),(144,25,-22,4),(156,20,-24,0)]][i]
        for k,(l,x,d,rad) in enumerate(path[:-1]):
            R=[point(x+rad*sin((j-.5)*pi/3),d+rad*cos((j-.5)*pi/3),l) for j in range(6)]
            t=[.29,.57,.76,.92][k]
            strip(r,R,c,T,t,start=0)
            r=R;T=t
        l,x,d,_=path[-1]
        tip(r,point(x,d,l),c,T,1)
def skirt(loop):
    chart('skirt',(6,6,1012,314),'skirt')
    chart('lining',(464,835,554,42),'lining')
    # Recess folds at alternating valleys. The apron follows the projecting front facets.
    rim=[977,953,932,950,931,915,944,956,929,947,916,936,950,929,952,933,949,925,938,958,979]
    angle=[0,.135,.27,.423,.49,.58,.73,.94,1.13,1.31,1.54,1.71,1.85,2.02,2.18,2.34,2.50,2.66,2.82,2.98,pi]
    def pt(j,i,s):
        y,xr,dr,pleat=[(568,108,87,4),(679,143,111,11),(803,181,133,18),(893,213,148,24),(rim[i],230,161,27),(rim[i]-2,216,147,26),(822,144,98,13),(748,122,86,0)][j]
        a=mix(i*pi/20,angle[i],min(1,.30+j*.31)) if j<=6 else i*pi/20
        f=0 if i<=3 else -1 if i%2==0 else .25
        if i==3:f=.45
        if j==7:f=0
        X=(xr+f*pleat)*sin(a)
        D=(dr+f*pleat)*cos(a)
        if i<=3 and j<4:
            D+= [7,12,13,6][j]
            if i==3:X+=2
        if j==2 and i<=3:y+=[51,39,19,8][i]
        if j>=4 and j<=5:y+=3*sin(a*5*s)
        l=ease((y-542)/330)
        side=.5+.5*s*ease(X/101)
        z=ease((y-705)/190)*.77
        w={'legR':l*side*(1-z),'legL':l*(1-side)*(1-z),'shinR':l*z*side,'shinL':l*z*(1-side),'hips':1-l}
        if len([k for k in w if w[k]>.0001])>4:
            w['legR']+=1-l if side>.5 else 0
            w['legL']+=1-l if side<=.5 else 0
            w.pop('hips')
        return vert(s*X,D,y,w)
    t=0
    for j,h in enumerate([.066,.34,.645,.838,1,.12,.65,1]):
        r=half(lambda i,s:pt(j,i,s),40)
        if j==5:t=0
        strip(loop,r,'skirt' if j<5 else 'lining',t,h)
        t=h;loop=r
    mid=[vert(0,d,752,{'legR':.28,'legL':.28,'hips':.44}) for d in [-40,0,40]]
    for s in (1,-1):
        L=loop[:21]+mid if s==1 else [loop[0]]+loop[:19:-1]+mid
        boot(s,L)
def boot(s,loop):
    tag='R' if s==1 else 'L'
    c='boot'+tag
    chart(c,(464+283*(s<0),889,271,129),'boot')
    # sole, welt, round toe & squat heel
    T=0
    for j,(y,xr,dr,d,t,l,f) in enumerate([
        (800,28,28,6,.06,.66,0),(823,39,40,7,.13,.23,0),
        (858,42,43,5,.215,.055,0),(889,41,43,3,.3,0,0),
        (894,42,43,3,.335,0,0),(904,37,39,3,.39,0,.03),
        (935,34,35,3,.51,0,.28),(949,38,49,13,.59,0,.56),
        (958,44,69,28,.678,0,.87),(973,46,78,32,.78,0,1),
        (988,46,79,32,.86,0,1),(990,48,80,32,.89,0,1),
        (1006,47,79,32,.974,0,1)]):
        R=[]
        for i in range(12):
            a=i*pi/6
            A=sin(a);B=cos(a)
            if j>=7:
                A=copysign(abs(A)**.73,A)
                B=copysign(abs(B)**.78,B)
            Y=y+(max(0,B)*5 if j==7 else 0)+ (3*sin(a*2+.2) if j in [3,4,5] else 0)
            R.append(vert(s*(64+xr*A+max(B,0)*f*7),dr*B+d,Y,{'leg'+tag:l,'shin'+tag:1-l-f,'foot'+tag:f}))
        strip(loop,R,c,T,t)
        loop=R;T=t
    tip(loop,vert(s*64,31,1006,'foot'+tag),c,T,1,start=-6)
def model():
    body()
    refine()
    shoulders()
    for j,w in enumerate(weights):
        weights[j]={k:a/sum(w.values()) for k,a in w.items()}
    print(len(v),'vertices',len(faces),'tris')
    mesh=bpy.data.meshes.new('cage')
    mesh.from_pydata([(x/P,-d/P,(1006-y)/P) for x,d,y in v],[],[f[0] for f in faces])
    bm=bmesh.new();bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    print('nonmanifold',[(e.verts[0].index,e.verts[1].index) for e in bm.edges if not e.is_manifold][:60])
    assert all(e.is_manifold for e in bm.edges)
    bm.to_mesh(mesh);bm.free();mesh.update()
    for p in mesh.polygons:
        f=faces[p.index]; ids=f[0];uv=f[2];orig=ids.copy()
        newUV=[uv[orig.index(i)] for i in p.vertices]
        ids[:]=list(p.vertices);uv[:]=newUV
    from mathutils.bvhtree import BVHTree
    B=BVHTree.FromPolygons(v,[f[0] for f in faces],all_triangles=True)
    hit=[(a,b) for a,b in B.overlap(B) if a<b and not set(faces[a][0])&set(faces[b][0])]
    from collections import Counter
    print('intersect',len(hit),Counter((faces[a][1],faces[b][1]) for a,b in hit))
    assert not hit
    return mesh
def refine():
    # ease hair into the nape rather than letting the jaw take the whole beard into the chest
    for i,(x,d,y) in enumerate(v):
        w=weights[i]
        def soften(k,t):
            w=weights[i]
            w={n:a*(1-t) for n,a in w.items() if a*(1-t)>.0001}
            w[k]=w.get(k,0)+t
            weights[i]=w
        if i<336 and 76<abs(x) and 186<y<266:
            v[i]=(x,d,y-4)
        if 815<=i<1001:
            if 369<y<414 and abs(x)>99:
                v[i]=(x*.91,d,y-9)
                soften('chest',.20)
        if 1001<=i<1547:
            j=(i-1001)%273
            s=copysign(1,x)
            if 36<=j<48:
                v[i]=(x,d*.96,y)
        if 1547<=i<1867:
            j=(i-1547)//40
            z=((i-1547)%40)
            side=.5+.5*copysign(1,x)*ease(abs(x)/65)
            if z==20 or z==0:side=.5
            f=[0,0,.34,.59,.68,.68,.4,.12][j]
            if d>0 and j>1:f-=[0,0,.12,.07,.04,.04,.12,0][j]
            if d<0 and j==2:f+=.13*ease(-d/66)
            if d<0 and j==3:f+=.095*ease(-d/66)
            if d<0 and j==6:f+=.175*ease(-d/60)
            if d<0 and j==7:f+=.115*ease(-d/68)
            l=[.14,.83,1,1,1,1,1,1][j]
            weights[i]={k:a for k,a in {'legR':l*side*(1-f),'legL':l*(1-side)*(1-f),'shinR':l*side*f,'shinL':l*(1-side)*f,'hips':1-l}.items() if a>.0001}
            if j>0:
                v[i]=(x,d*(1.16 if d>0 else 1.11),y)
        if 1867<=i<1870:
            weights[i]={'legR':.45,'legL':.45,'shinR':.05,'shinL':.05}
        if i>=1870:
            s=copysign(1,x)
            v[i]=(s*(68+.89*(abs(x)-64))+s*ease((y-813)/143)*9,d,y)
        w=weights[i]
        weights[i]={k:a/sum(w.values()) for k,a in w.items()}
        assert len(weights[i])<=4
        # Maintain a flexible collar around the moving jaw
        if i<341 or 803<=i<=814:
            top=ease((y-149)/162)
            depth=ease((d-70)/32)
            jaw=ease((y-239)/19)*(1-ease((abs(x)-20)/26))*depth
            jaw*=.52-.39*ease((y-262)/43)
            neck=.22*top
            chest=(.61-.15*depth)*top
            if y>284:
                chest+=.12*ease((y-284)/13)
                neck-=.062*ease((y-284)/13)
            head=1-neck-chest-jaw
            if head<.065:
                jaw=max(.0,jaw-.065+head);head=1-neck-chest-jaw
            weights[i]={k:a for k,a in dict(jaw=jaw,neck=neck,head=head,chest=chest).items() if a>.00001}
        if 341<=i<412:
            f=ease((y-288)/59)
            weights[i]=dict(jaw=.156-.122*f,head=.16-.12*f,neck=.17-.116*f,chest=.514+.358*f)
            j=min(5,(i-341)//14)
            v[i]=(x,d+[-4,-10,-11,-6,0,5][j],y)
        if 815<=i<1001:
            if d>61 and y<313:
                v[i]=(x,d-3,y+7)
            if 320<y<360 and d>92:
                v[i]=(x,d-10,y+3)
            if abs(x)>98 and 385<y<416:
                v[i]=(x*.86,d,y-13)
                soften('chest',.33)
            if abs(x)>94 and 420<y<475:
                v[i]=(x*.938,d,y)
        if 1001<=i<1547:
            if j<12:
                X=[175,186,187,179,187,186,175,159,146,139,146,159][j]
                Y=[330,307,292,282,292,307,330,361,388,401,388,361][j]
                v[i]=(s*X,d*.97,Y)
                if 7<=j<=11:soften('chest',[.17,.31,.39,.31,.17][j-7])
            if 12<=j<24:
                v[i]=(x+s*11,d,y-5)
                if 19<=j<=23:soften('chest',[.02,.07,.14,.07,.02][j-19])
            if 24<=j<36:
                v[i]=(x+s*8,d,y-2)
        if 1547<=i<1867:
            q=(i-1547)//40
            z=(i-1547)%40
            if q==5:
                v[i]=(x,d*1.063,y)
            if q==7:
                if z==20:d*=.935
                v[i]=(x,d*.95,y)
        if 815<=i<1001:
            s=copysign(1,x)
            if abs(x)>105 and y<360:
                k='arm'+('L' if s<0 else 'R')
                if k in weights[i]:soften('chest',.36)
        if 1001<=i<1547:
            if j<12:
                k='arm'+('L' if s<0 else 'R')
                a=[.75,.72,.70,.70,.72,.76,.8,.75,.69,.64,.66,.69][j]
                weights[i]={k:a,'chest':1-a}
                x,d,y=v[i]
                v[i]=(x+6*s,d*1.08,y-2)
            if 12<=j<19:
                x,d,y=v[i]
                v[i]=(x+s*3,d*1.065,y-1)

def shoulders():
    # Spiral the loops gently into the joint in anticipation of the overhead strike
    for s in [1,-1]:
        off=1001 if s==1 else 1274
        tag='R' if s==1 else 'L'
        ar='arm'+tag
        c='sleeve'+tag
        A=[]
        for j,i in ((1,4),(0,4),(0,5),(0,6),(0,7),(0,8),(1,8),(2,8),(2,7),(2,6),(2,5),(2,4)):
            # armholes remove 3 vertices on each side of the middle ring
            id=815+(s*i)%24
            if j==1:id+=24-(3 if (s*i)%24>=8 else 0)-(3 if (s*i)%24>=20 else 0)
            if j==2:id+=42
            A.append(id)
        B=list(range(off,off+12))
        M=[]
        faces[:]=[f for f in faces if f[1]!=c or min(u[1] for u in f[2])>.001]
        for i in range(12):
            t=i*pi/6
            a=np.array(v[A[i]])
            b=np.array(v[B[i]])
            X,D,Y=mix(a,b,.55)
            X+=s*(2+sin(t)*3)
            D+=cos(t)*6
            Y-=sin(t)*6
            if i in (8,9,10):Y-=7
            w=.58+.09*sin(t)
            m=vert(X+s*4*max(0,-sin(t)),D,Y,{'chest':1-w,ar:w})
            M.append(m)
        def shoulder(i):return 'body' if 5<=i<=10 else 'shell'
        strip(A[2:]+A[:2],M[1:]+M[:1],c,0,.075,shoulder,start=-3)
        strip(M[1:]+M[:1],B,c,.075,.138,shoulder,start=-3)
    # Curl the talons forward to clear the swinging skirt at the bottom of the strike.
    for j in (1001,1274):
        for k in range(j,j+273):
            x,d,y=v[k]
            a=sat((y-1006+1.76*P)/(.59*P))
            v[k]=(x,d+26*a,y-11*a)
    # Separate the six tapers in silhouette, giving the paired outer candles a slight flare
    for k in range(503,803):
        j=(k-503)//50
        r=(k-503)%50
        x,d,y=v[k]
        a=j*pi/3
        f=ease((118-y)/46)
        if r>=33:
            x=x+.24*(x-61*sin(a))
            d=d+.18*(d-19-61*cos(a))
        if j in (2,4):
            x+=copysign(21,x)*(.72+.28*f)
        if j in (1,5):
            x-=copysign(6,x)*f
        v[k]=(x,d,y)
