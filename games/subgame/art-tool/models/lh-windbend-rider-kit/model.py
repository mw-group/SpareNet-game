import math, numpy as np
from math import pi,cos,sin,sqrt
from mathutils import Vector as V
from collections import Counter,defaultdict
verts=[];weights=[];faces=[];charts=[];grp='';sizes={}
def vert(p,w):
    i=len(verts);verts.append(tuple(p));weights.append({w:1.} if isinstance(w,str) else w)
    return i
def mix(a,b,f):
    return {a:1-f,b:f} if 0<f<1 else a if f<=0 else b
def chart(label,w,h):
    i=len(charts);charts.append((label,w,h));return i
def tri(c,tag,idx,uv,xy,shine=False):
    faces.append((tuple(idx),c,tag,tuple(uv),tuple(xy),shine))
def quad(c,tag,idx,uv,xy,shine=False):
    p=[V(verts[i]) for i in idx]
    for s in ([(0,1,2),(2,3,0)] if (p[0]-p[2]).length < (p[1]-p[3]).length else [(1,2,3),(3,0,1)]):
        tri(c,tag,[idx[i] for i in s],[uv[i] for i in s],[xy[i] for i in s],shine)
def loft(tag,r,w,h,holes=None,shine=None,us=None,vs=None):
    n=len(r[0]);m=len(r)-1
    c=chart(tag,w,h)
    if us is None:us=np.arange(n+1)/n
    if vs is None:
        vs=np.linalg.norm(np.diff(np.array(verts)[np.array(r)],axis=0),axis=2).mean(axis=1)
        vs=np.cumsum([0]+list(vs**.78));vs/=vs[-1]
    else:vs=np.array(vs)/vs[-1]
    for j in range(m):
        for i in range(n):
            if holes and holes(i,j):continue
            q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
            quad(c,tag,[r[b][a%n] for a,b in q],[(us[a],vs[b]) for a,b in q],q,shine and shine(i,j))
def cap(tag,row,d,end=0,shine=False,mid=None):
    n=len(row);c=chart(tag,d,d)
    uv=[(.5+sin(2*pi*i/n)*.495,.5-cos(2*pi*i/n)*.495) for i in range(n)]
    if tag in ('dash','amber','sole','grip','tail','glass') and mid is None:
        centre=np.mean([verts[i] for i in row],axis=0)
        if tag=='dash':centre[1]=-.449
        if tag=='amber':centre[2]+=.003
        if tag=='tail':centre[1]+=.008
        mid=vert(centre,weights[row[0]])
    if mid!=None:
        for i in range(n):
            j=(i+1)%n
            tri(c,tag,[row[i],row[j],mid],[uv[i],uv[j],(.5,.5)],[(i,end),(i+1,end),(0,end)],shine)
    else:
        for i in range(1,n-1):
            s=(0,i,i+1)
            tri(c,tag,[row[j] for j in s],[uv[j] for j in s],[(j,end) for j in s],shine)
def ring(p,x,y,n,w,offset=0,power=1.):
    def s(z):return math.copysign(abs(z)**power,z)
    return [vert(V(p)+V(x)*s(cos(2*pi*(i+offset)/n))+V(y)*s(sin(2*pi*(i+offset)/n)),w) for i in range(n)]
def log(s):
    print(s,len(faces))
# One continuous suit. The shoulder holes and the two half-loops at the hips
# are also the first rows of the sleeve and trouser charts.
body=[]
for i,(wid,yf,zf,yb,zb,sp) in enumerate([
 (.169,.225,.993,.430,.920,0),(.176,.207,1.052,.501,.999,.04),
 (.155,.184,1.088,.464,1.087,.16),(.137,.162,1.068,.389,1.165,.49),
 (.125,.098,1.096,.313,1.214,.78),(.146,.032,1.122,.257,1.264,.95),
 (.179,-.047,1.140,.209,1.318,1),(.193,-.099,1.184,.147,1.370,1),
 (.180,-.133,1.253,.080,1.398,1),(.124,-.140,1.294,.041,1.427,1),
 (.134,-.166,1.307,.071,1.449,1),(.142,-.189,1.325,.045,1.466,1),
 (.117,-.194,1.355,.013,1.474,1),(.091,-.182,1.382,-.013,1.487,1),
 (.080,-.219,1.424,-.029,1.503,1)]):
    row=[]
    for k in range(12):
        a=pi*k/6; t=.5-.5*cos(a)
        x=wid*sin(a);y=yf+(yb-yf)*t;z=zf+(zb-zf)*t
        if i==0:y-=.016*sin(a)**2;z-=.026*sin(a)**2
        if i==1:z-=.014*sin(a)**2
        if i in [6,7,8] and k%6 in [2,3,4]:
            x*=.82; z+=.012; y-=.027
        if i in [10,11,12]:
            z-=.014*max(0,cos(a))**3
            if k in (5,6,7):y+=.042 if i==10 else .022;z-=.012 if i==10 else .004
        weight=mix('hips','spine',sp) if i<10 else mix('spine','head',[.03,.09,.19,.36,.69][i-10])
        if i in [6,7,8] and k%6 in [2,3,4]:weight=mix('spine','arm'+('R' if k<6 else 'L'),.22 if i==7 else .14)
        row.append(vert((x,y,z),weight))
    body.append(row)
loft('suit',body,308,256,lambda i,j:j in [6,7] and i%6 in (2,3))
crotch=vert((0,.322,.897),'hips')
log('body')
for sign,s in [(1,'R'),(-1,'L')]:
    leg=[[body[0][i*sign] for i in range(7)]+[crotch]]
    # centres, outer and inner width, radius, bend, thigh weight, shin weight
    for j,(x,y,z,ro,ri,h,a,t,b) in enumerate([
        (.127,.266,.946,.092,.089,.100,  2,.54,0),
        (.164,.187,.932,.095,.071,.095,  8,.87,0),
        (.206,.079,.899,.085,.066,.084, 11,1,0),
        (.234,.012,.876,.073,.065,.075, 17,1,.03),
        (.244,-.026,.868,.083,.072,.084, 29,1,.17),
        (.251,-.071,.858,.087,.075,.092, 65,1,.42),
        (.248,-.062,.823,.084,.070,.095, 99,1,.68),
        (.243,-.033,.798,.077,.063,.082,122,1,.88),
        (.238,.003,.756,.065,.054,.066,126,1,1),
        (.237,.044,.706,.066,.057,.071,125,1,1),
        (.221,.128,.592,.054,.050,.054,122,1,1),
        (.211,.169,.549,.056,.050,.054,117,1,1),
        (.208,.184,.531,.061,.055,.064,108,1,1),
        (.205,.207,.498,.067,.059,.079, 95,1,1),
        (.202,.190,.461,.070,.061,.125, 86,1,1),
        (.202,.187,.421,.072,.064,.132, 90,1,1),
        (.202,.188,.403,.069,.061,.126, 90,1,1)]):
        w=mix('hips','thigh'+s,t) if b==0 else mix('thigh'+s,'shin'+s,b)
        row=[]
        for k in range(8):
            u=(k-1)*pi/4;sn,cs=sin(u),cos(u)
            if j>=13:
                sn=math.copysign(abs(sn)**.67,sn);cs=math.copysign(abs(cs)**.62,cs)
            dx=sn*(ro if sn>0 else ri)
            da=math.radians(a)
            r=h*cs
            if 3<=j<=8 and cs<0:r*=[.46,.31,.22,.22,.30,.55][j-3]
            if j in (4,5,6) and cs>.4:r+=.009
            dy=-sin(da)*r+sn*(.027 if j<3 else 0)
            dz=cos(da)*r
            if j>=13:dz+=max(0,cs)*(-.027 if j==13 else -.016 if j==14 else .009)
            row.append(vert((sign*(x+dx),y+dy,z+dz),w))
        if j==0:
            for k,(xp,yp,zp) in enumerate([(.066,.201,.971),(.132,.222,1.014),(.193,.27,.988),(.212,.298,.941),(.188,.320,.893),(.126,.322,.866),(.066,.305,.890),(.046,.244,.928)]):
                verts[row[k]]=(xp*sign,yp,zp)
        if j==1:
            for k,(xp,yp,zp) in enumerate([(.103,.148,.985),(.17,.172,1.022),(.230,.193,.994),(.251,.215,.935),(.229,.221,.882),(.166,.215,.853),(.113,.198,.879),(.091,.172,.940)]):
                verts[row[k]]=(xp*sign,yp,zp)
        leg.append(row)
    for ind in leg[1][1:4]:
        weights[ind]=mix('hips','thigh'+s,.42)
    loft('leg',leg,185,363)
    cap('sole',leg[-1],49)
    arm=[[body[j][sign*k] for k,j in [(4,7),(4,8),(3,8),(2,8),(2,7),(2,6),(3,6),(4,6)]]]
    for j,(x,y,z,r,h,t,a,b,c) in enumerate([
        (.199,-.018,1.314,.092,.090,55,38,.57,0),
        (.227,-.042,1.289,.090,.084,41,36,.85,0),
        (.257,-.073,1.248,.084,.082,33,36,1,0),
        (.270,-.086,1.222,.071,.070,33,36,1,0),
        (.328,-.132,1.153,.063,.064,30,37,1,.04),
        (.356,-.152,1.115,.063,.064,21,42,1,.22),
        (.370,-.176,1.089,.061,.065, 9,52,1,.49),
        (.371,-.207,1.071,.060,.059,-5,62,1,.81),
        (.365,-.236,1.057,.070,.068,-8,64,1,.96),
        (.352,-.300,1.030,.065,.063,-9,66,1,1),
        (.342,-.345,1.016,.053,.052,-9,66,1,1),
        (.341,-.360,1.005,.055,.055,-9,67,1,1),
        (.337,-.380,1.001,.053,.049,-7,71,1,1),
        (.342,-.412, .998,.062,.053, 0,78,1,1),
        (.343,-.455, .990,.063,.053, 0,101,1,1),
        (.338,-.477, .960,.060,.035, 0,131,1,1),
        (.338,-.472, .937,.050,.019, 0,161,1,1)]):
        w=mix('spine','arm'+s,b) if c==0 else mix('arm'+s,'fore'+s,c)
        a,t=math.radians(a),math.radians(t)
        row=[]
        for k in range(8):
            f=2*pi*k/8; M,N=cos(f),sin(f)
            if j>=13:M=math.copysign(abs(M)**.47,M);N=math.copysign(abs(N)**.54,N)
            U=r*M;W=h*N
            if j==0 and M>0:U+=.010
            if j==0 and k==1:U-=.002
            if j>=12 and 3<=k<=5:
                if k==5:U-=.008 if j<15 else .001
                if k==4:W-=.009
            row.append(vert((sign*(x+cos(t)*U),y+sin(t)*sin(a)*U-cos(a)*W,z+sin(t)*cos(a)*U+sin(a)*W),w))
        if j==0:
            for k,xp,yp,zp in [(0,.248,.032,1.378),(1,.226,-.033,1.396),(2,.20,-.080,1.375)]:
                verts[row[k]]=(sign*xp,yp,zp)
        if j>=12:
            inner=[(-.380,.964),(-.402,.983),(-.434,.984),(-.448,.961),(-.444,.944)]
            outer=[(-.395,1.038),(-.428,1.049),(-.479,1.034),(-.497,.966),(-.471,.919)]
            for k in range(8):
                X,Y,Z=verts[row[k]]
                f=.5+.5*math.copysign(abs(sin(k*pi/4))**.58,sin(k*pi/4))
                yi,zi=inner[j-12];yo,zo=outer[j-12]
                verts[row[k]]=(X,yi+(yo-yi)*f,zi+(zo-zi)*f)
        arm.append(row)
    loft('arm',arm,164,291)
    cap('grip',arm[-1],32)
log('with limbs')
# Helmet profile. Each row lists the section from the facial centre line
# to the right temple, followed by the crown section behind the temple.
helm=[]
for j,(z,ys,width,ty,tz,by,bz) in enumerate([
 (1.430,[281,277,262,235,197],.105,-.145,1.493,-.026,1.520),
 (1.434,[345,337,310,272,223],.126,-.164,1.509,-.018,1.531),
 (1.456,[367,357,334,299,246],.142,-.179,1.529,-.017,1.539),
 (1.468,[334,330,312,280,238],.146,-.182,1.543,-.015,1.552),
 (1.495,[349,345,331,311,273],.151,-.184,1.552,-.009,1.563),
 (1.517,[362,343,336,315,280],.154,-.184,1.562,-.005,1.576),
 (1.547,[346,339,335,319,280],.156,-.184,1.574,-.004,1.590),
 (1.580,[342,337,332,315,280],.157,-.184,1.588,-.004,1.602),
 (1.615,[342,337,332,315,291],.158,-.184,1.606,-.006,1.619),
 (1.626,[369,365,355,339,306],.157,-.185,1.620,-.009,1.632),
 (1.668,[363,361,351,330,295],.153,-.185,1.641,-.016,1.652),
 (1.678,[383,379,366,337,287],.150,-.186,1.652,-.024,1.663),
 (1.695,[364,359,341,308,260],.139,-.187,1.679,-.042,1.687),
 (1.726,[308,302,286,258,222],.102,-.186,1.719,-.082,1.723),
 (1.746,[252,249,239,225,204],.056,-.185,1.744,-.129,1.746)
]):
    row=[]
    for k in range(-10,10):
        a=abs(k);q=1 if k>=0 else -1;f=a*pi/10
        x=width*sin(f); y=ty-(by-ty)*cos(f); h=tz-(bz-tz)*cos(f)
        if a<5:
            y=-ys[a]*.001
            if 2<=j<=10:
                x=width*([0,.18,.392,.615,.841][a] if j>3 else [0,.235,.46,.68,.86][a])
            h=z+(tz-z)*(a/5)**(3.6 if 3<=j<=9 else 2.2)
            if j==3:h+=.014*(a/4)**2
            if j in (8,9):
                h+=(0,-.012,-.005,.005,-.009,-.011,-.003,.029,.002,-.009)[k+5]
                if k==-4:y-=.025;x+=.011
                if k in (-3,-1,3):y-=.009
            if j==10:h-=.008*max(0,-k)/4
        if a==5 and j in (8,9) and k<0:x+=.006;y-=.006
        row.append(vert((q*x,y,h),'head' if j>0 else mix('spine','head',.9)))
    helm.append(row)
# zipper from neck to helmet
c=chart('under',140,21);i=j=0
while i<12 or j<20:
    a=[(i,0),(j,1)]
    if (i+.5)/12<(j+.5)/20:i+=1;a.append((i,0))
    else:j+=1;a.append((j,1))
    tri(c,'under',[body[-1][(k+6)%12] if t==0 else helm[0][k%20] for k,t in a],[(k/(20 if t else 12),t) for k,t in a],a)
loft('helm',helm,428,234,us=np.interp(list(range(21)),[0,6,14,20],[0,.235,.765,1]),vs=[0,15,31,42,58,73,91,111,132,145,169,180,195,216,234])
cap('top',helm[-1],48,mid=vert((0,-.185,1.7529296875),'head'))
log('head')
def soften(ids,strength):
    remap={}
    for row in ids:
        for ind in row:
            n={k for f,*_ in faces if ind in f for k in f if k!=ind}
            if n:remap[ind]=tuple(V(verts[ind]).lerp(sum((V(verts[k]) for k in n), V())/len(n),strength))
    for i,p in remap.items():verts[i]=p
soften([body[i] for i in (0,1,2,6,7,8)],.24)
# Monocoque. Cross sections pass continuously through tank, fairing,
# motor housing, saddle and tapered tail. Shared edges along the lamp.
shell=[]
# y, top, tank width, shoulder, shoulder width, blade, blade width, waist, crank width, bottom
for j,(y,top,tw,sh,sw,bl,bw,wa,cw,bt) in enumerate([
 (-.435,.951,.062,.921,.072,.858,.072,.822,.047,.794),
 (-.371,1.006,.107,.924,.139,.846,.162,.768,.096,.636),
 (-.285,1.051,.140,.938,.180,.850,.205,.735,.127,.438),
 (-.191,1.069,.155,.935,.199,.842,.222,.698,.155,.360),
 (-.072,1.063,.152,.924,.187,.813,.169,.675,.170,.337),
 (.032,1.021,.136,.903,.155,.783,.134,.686,.157,.344),
 (.117,.961,.101,.866,.112,.765,.103,.710,.132,.383),
 (.181,.915,.070,.857,.082,.771,.086,.695,.118,.451),
 (.256,.884,.065,.848,.081,.779,.089,.707,.098,.541),
 (.340,.885,.081,.844,.097,.787,.093,.731,.080,.631),
 (.427,.908,.104,.856,.114,.805,.103,.782,.076,.738),
 (.510,.982,.119,.901,.127,.862,.115,.821,.083,.786),
 (.570,1.022,.117,.953,.121,.902,.110,.879,.078,.841),
 (.696,1.111,.104,1.055,.116,1.000,.104,.969,.076,.928),
 (.872,1.174,.094,1.135,.102,1.085,.096,1.066,.070,1.032),
 (.954,1.186,.078,1.164,.085,1.127,.082,1.113,.062,1.086)
]):
    row=[]
    for k in range(16):
        a=min(k,16-k);s=1 if k<=8 else -1
        x,z=[(0,top),(.68*tw,top-(top-sh)*.18),(tw,top-(top-sh)*.66),(sw,sh),(bw,bl),(.5*(cw+bw)*.93,wa),(cw,wa*.68+bt*.32),(cw*.91,.19*wa+.81*bt),(0,bt)][a]
        if j<=8:
            if a==3:z+=.009
            if a==5:x*=.89
            if a==7:x*=.94
            if j in (4,5,6) and a in (2,3,4):x*=.894
        dy=0
        if a>=4 and j<5:
            dy=[-.012,-.008,-.061,-.036,0][j]*[1,.66,.52,.30,.12][a-4]
        if j==15 and a>=6:dy=-.014*(a-5)
        row.append(vert((x*s,y+dy,z),'frame'))
    shell.append(row)
loft('bike',shell,337,498,shine=lambda i,j:j==14 and (i<2 or i>=14))
cap('dash',shell[0],50)
cap('tail',shell[-1],86,shine=True)
log('chassis')
# front light nacelle and windscreen, from the underside to the glass lip
hood=[]
for j,(zf,yf,w,ys,yb,zb) in enumerate([
 (.833,-.758,.084,-.704,-.609,.835),
 (.862,-.828,.116,-.699,-.585,.864),
 (.895,-.850,.133,-.695,-.552,.908),
 (.920,-.851,.142,-.686,-.521,.953),
 (.998,-.813,.147,-.670,-.510,1.006),
 (1.030,-.795,.151,-.661,-.522,1.043),
 (1.084,-.742,.141,-.640,-.541,1.078),
 (1.109,-.704,.122,-.631,-.563,1.104),
 (1.194,-.630,.127,-.599,-.562,1.186),
 (1.275,-.553,.114,-.543,-.526,1.254),
 (1.298,-.523,.100,-.516,-.501,1.276)
]):
    row=[]
    for k in range(12):
        a=min(k,12-k);x=w*[0,.536,.82,1,.92,.59,0][a]
        y=[yf,.83*yf+.17*ys,.52*yf+.48*ys,ys,.64*ys+.36*yb,.15*ys+.85*yb,yb][a]
        z=zf+(zb-zf)*a/6
        if 1<=j<=7:z+=min(1,a/2)*[.01,.023,.023,.029,.035,.042,.026][j-1]
        if j>=8:z-=.020*(x/w)**2
        if j>=5 and a==1:x+=.016 if j<=7 else 0
        if j>=8 and a==3:x*=1.04
        if j==7 and a==2:y+=.006
        row.append(vert((x*(1 if k<=6 else -1),y,z),'fork'))
    hood.append(row)
loft('nose',hood,232,182,shine=lambda i,j:j==3 and i in [0,11])

cap('glass',hood[-1],38)
log('hood')
posts=[];stems=[];arms=[];pegs=[]
for s in (1,-1):
    pole=[]
    for i,(z,r) in enumerate([(.303153,.02804),(.332,.041),(.385,.037),(.627,.031),(.634,.043),(.821,.042),(.937,.028)]):
        pole.append(ring((s*.101,-.74+(z-.33)*.433,z),(s*r,0,0),(0,r,-r*.433),8,'fork'))
    loft('pole',pole,80,203)
    cap('rubber',pole[0],20);posts.append(pole)
    # swing arm shaped around the rear hub
    rods=[]
    for x,y,z,w,h in [(.107,.241,.485,.021,.035),(.106,.368,.434,.020,.042),(.118,.662,.334,.025,.032),(.118,.715,.331,.025,.031),(.118,.737,.329,.023,.017)]:
        rods.append(ring((x*s,y,z),(w*s,0,0),(0,0,h),6,'frame',.5,.58))
    loft('swing',rods,62,165)
    cap('iron',rods[-1],20);arms.append(rods)
    steps=[ring((x*s,.231,.388),(0,-r,0),(0,0,r*.65),6,'frame') for x,r in [(.133,.022),(.245,.022),(.264,.019)]]
    loft('peg',steps,43,30)
    cap('rubber',steps[-1],17);pegs.append(steps)
    # rear-view mirror and stalk share a skin
    mirror=[]
    for i,(x,y,z,w,b,e) in enumerate([
        (.245,-.464,1.038,.015,.015,.45),
        (.337,-.457,1.105,.014,.014,.58),(.366,-.460,1.119,.030,.021,.22),
        (.406,-.460,1.142,.060,.024,-.05),(.411,-.460,1.180,.067,.025,-.15),
        (.415,-.461,1.201,.066,.017,-.1),(.421,-.462,1.211,.049,.012,-.10)]):
        mirror.append(ring((x*s,y,z),(s*w,0,-w*e),(0,b,0),8,'fork',.5,.80 if i<2 else .52))
    loft('mirror',mirror,99,86)
    cap('amber',mirror[-1],25);stems.append(mirror)
bar=[]
for s in (-1,1):
    half=[ring((x*s,y,z),(0,-r,0),(0,0,r),8,'fork',0,.76) for x,y,z,r in [(.070,-.463,.995,.032),(.139,-.462,.994,.030),(.213,-.438,.979,.021),(.251,-.433,.972,.018),(.277,-.418,.960,.016),(.421,-.419,.963,.018)]]
    bar.extend(half if s==1 else half[::-1])
loft('bar',bar,48,208)
cap('iron',bar[0],19);cap('iron',bar[-1],19)
log('hardware')
pipe=[]
for x,y,z,r,slope in [
 (.175,-.235,.363,.035,.94),(.175,-.082,.326,.035,.04),
 (.172,.120,.327,.034,-.09),(.184,.298,.340,.035,-.16),(.214,.391,.362,.037,-.37),
 (.218,.444,.395,.052,-.48),(.226,.497,.414,.066,-.33),(.228,.816,.526,.070,-.32),
 (.228,.857,.539,.066,-.32),(.228,.936,.565,.055,-.32),(.228,.957,.571,.047,-.32),
 (.228,.956,.571,.035,-.32),(.228,.925,.560,.032,-.32)
]:
    pipe.append(ring((x,y,z),(r,0,0),(0,slope*r,r*sqrt(1-slope**2)),8,'frame'))
loft('exhaust',pipe,133,307)
cap('rubber',pipe[-1],19)
log('pipe')
def ribbon(rows,name,bone,w,h):
    r=[]
    for y,z,width,dy,dz in rows:
        r.append([vert((width*a,y+b*dy,z+b*dz),bone) for a,b in [(-1,1),(0,1),(1,1),(1,-1),(0,-1),(-1,-1)]])
    loft(name,r,w,h)
    for ii in ((-1,) if name=='plate' else (0,-1)):
        a=r[ii];c=chart(name+'edge',30,8)
        for k in [0,1]:
            quad(c,name+'edge',[a[k],a[k+1],a[4-k],a[5-k]],[(k*.5,0),((k+1)*.5,0),((k+1)*.5,1),(k*.5,1)],[(0,ii)]*4)
    return r
fender=ribbon([(-1.146,.716,.058,-.007,.009),(-1.107,.748,.072,-.007,.010),(-1.014,.783,.078,-.004,.012),(-.886,.796,.081,0,.014),(-.736,.770,.081,.005,.014),(-.615,.723,.076,.006,.009)],'fender','fork',106,157)
for row in fender:
    for i in [1,4]:
        x,y,z=verts[row[i]];verts[row[i]]=(x,y,z+.017)
plate=ribbon([(.908,.827,.022,-.011,-.008),(.960,.752,.024,-.011,-.007),(.973,.739,.083,-.010,-.006),(1.046,.594,.083,-.009,-.006),(1.049,.581,.071,-.009,-.006)],'plate','frame',86,127)
def hole(rows,i,j,w=1,h=1):
    def f(x,y):return rows[j+y][(i+x)%len(rows[0])]
    rm={f(x,y) for x in range(w+1) for y in range(h+1)}
    faces[:]=[fc for fc in faces if not rm.issuperset(fc[0])]
    return ([f(x,0) for x in range(w)]+[f(w,y) for y in range(h)]
        +[f(w-x,h) for x in range(w)]+[f(0,h-y) for y in range(h)])
def join(a,b,tag='joint',w=68,h=28):
    def cost(b):
        return sum((V(verts[a[i]])-V(verts[b[round(i*len(b)/len(a))%len(b) ]])).length**2 for i in range(len(a)))
    b=min([q[j:]+q[:j] for q in (b,b[::-1]) for j in range(len(b))],key=cost)
    c=chart(tag,w,h);i=j=0
    while i<len(a) or j<len(b):
        q=[(i,0),(j,1)]
        if (i+.5)/len(a)<(j+.5)/len(b):i+=1;q.append((i,0))
        else:j+=1;q.append((j,1))
        tri(c,tag,[(a,b)[z][k%len((a,b)[z])] for k,z in q],[(k/len((a,b)[z]),z) for k,z in q],q)
for i in range(2):
    join(hole(bar,5,6 if not i else 4,2),posts[i][-1])
    join(hole(bar,1,8 if not i else 2,2),stems[i][0],w=38)
    join(hole(shell,6 if not i else 9,6),arms[i][0],w=65)
    join(hole(arms[i],4,0),pegs[i][0],w=41)
join(hole(hood,5,3,2,2),hole(bar,7,5,2),w=82)
join(hole(shell,7,2),pipe[0],'bend',75,38)
join(hole(shell,7,13,2),plate[0],w=46)
join(hole(fender,0,4,2),hood[0],'jaw',95,42)
log('total')
