# Dimensions are in the imported armature's space. Continuous rings are
# interrupted only for branches. Use the same border for both adjacent charts.
import numpy as np
from math import sin,cos,tan,pi,sqrt,exp,atan2
tau=2*pi
V=[]; W=[]; faces=[]; obj="face";charts={}
def pt(x,y,z,w):
    V.append((x,y,z))
    W.append({w:1.} if isinstance(w,str) else {k:v for k,v in w.items() if v>0.00001})
    return len(V)-1
def mix(b,c,t):
    return {b:1-t,c:t}
def pol(ids,uv,chart,attrs=None):
    if attrs is None: attrs=uv
    faces.append((obj,ids,chart,uv,attrs))
def reg(name,x,y,w,h,margin=6):
    charts[name]=(x+margin,y+margin,w-margin*2,h-margin*2)
def skin(R,name,ys=None,us=None,skip=None,attrs=None,seam=None):
    n=len(R[0]); o=-n//2 if seam is None else seam
    if us is None:us=[k/n for k in range(n+1)]
    if ys is None:ys=np.linspace(0,1,len(R))
    for k in range(len(R)-1):
        for i in range(n):
            j=o+i
            if skip and skip(j,k):continue
            ab=[(i,k),(i+1,k),(i+1,k+1),(i,k+1)]
            pol([R[r][(o+a)%n] for a,r in ab],[(us[a],ys[r]) for a,r in ab],name,
                [attrs[r][(o+a)%n] for a,r in ab] if attrs else None)
def bridge(A,B,chart,ya,yb,sa=0,sb=0):
    i=j=0; n=len(A); m=len(B)
    while i<n or j<m:
        a=(i+1)/n;b=(j+1)/m
        q=[A[(sa+i)%n]];u=[(i/n,ya)]
        if a<=b+1e-5:
            i+=1;q.append(A[(sa+i)%n]);u.append((a,ya))
        if b<=a+1e-5:
            q.append(B[(sb+j+1)%m]);u.append((b,yb))
        q.append(B[(sb+j)%m]);u.append((j/m,yb))
        if b<=a+1e-5:j+=1
        pol(q,u,chart)
def cap(R,center,name,y,ty,seam=None):
    n=len(R);o=-n//2 if seam is None else seam
    for j in range(n):
        pol([R[(o+j)%n],R[(o+j+1)%n],center],[(j/n,y),((j+1)/n,y),((j+.5)/n,ty)],name)
def hole(R,j0,j1,k0,k1):
    return [R[r][i%len(R[r])] for i,r in
            ([(j,k0) for j in range(j0,j1)]+[(j1,k) for k in range(k0,k1)]+
             [(j,k1) for j in range(j1,j0,-1)]+[(j0,k) for k in range(k1,k0,-1)])]
def smooth(t):
    t=max(min(t,1),0)
    return t*t*(3-2*t)
def sp(x,p):return abs(x)**p * (-1 if x<0 else 1)
def count():
    used={p for o,q,*a in faces for p in q};print('used',len(used),'tri',sum(len(q)-2 for o,q,*a in faces))
reg('head',0,0,1024,245)
reg('hat',0,245,1024,246)
reg('coat',0,491,594,258)
reg('bag',670,491,354,258)
for i,h in enumerate(['L','R']):
    reg('leg'+h,i*193,749,193,275)
    reg('arm'+h,386+i*197,749,197,275)
    reg('ear'+h,780+i*78,749,78,94)
    reg('thumb'+h,936,749+55*i,88,55)
reg('bill',780,859,244,105)
reg('mail',780,964,244,60)
# Head. Local pattern coordinates follow the drawn arcs of the moustache.
def head():
    R=[]; A=[]
    # screen distances along chin, smile, whiskers, bridge and brow
    U=[0,16,32,51,73,90,101,114,127,137,141]
    rows=[
    [389]*11,[382]*11,[369,369,369,369,368,367,366,365,364,363,362],
    [354,355,355,354,351,345,339,335,333,332,332],
    [339,346,347,346,341,330,317,318,319,320,320],
    [332,336,337,336,330,317,304,305,306,306,306],
    [321,319,315,322,322,312,298,293,290,290,290],
    [313,307,300,307,313,306,290,280,274,273,273],
    [296,296,292,291,293,286,275,267,260,259,259],
    [278,278,278,277,276,268,258,250,243,242,242],
    [253,253,253,253,249,246,239,233,228,226,226],
    [211,211,211,212,214,216,218,219,220,221,221]]
    for k,row in enumerate(rows):
        r=[];coords=[]
        for i in range(32):
            j=min(i,32-i); side=1 if i<=16 else -1
            a=j*pi/16
            frontang=[0,.113,.23,.37,.544,.69,.794,.938,1.11,1.33,pi/2]
            phi=frontang[j] if j<=10 else pi/2+(j-10)*pi/12
            x0=U[min(j,10)]; py=row[min(j,10)]
            z=1.118+(389-py)*.00302
            if k==0:
                x=.221*sin(a);y=-.205*cos(a);z=1.137
            else:
                phi=phi*(.65 if k==1 else 1)+a*(.35 if k==1 else 0)
                rx=[0,.324,.411,.446,.459,.462,.457,.448,.440,.439,.44,.46][k]
                ry=[0,.32,.384,.416,.431,.44,.436,.421,.413,.411,.42,.438][k]
                if k>=3:
                    ry=.419+.019*exp(-((py-320)/21)**2)
                    rx=.435+.028*exp(-((py-320)/37)**2)
                x=rx*sin(phi);y=-ry*sp(cos(phi),.84)
                if j>10:
                    # Combed crests across the nape
                    back=smooth((j-10)/2)
                    h=[0,.008,.025,.04,.03,.052,.064,.061,.044,.029,.016,.015][k]
                    h=h*back+.008*sin(7*phi*side+k*.72)*back
                    x+=h*sin(phi);y-=h*cos(phi)
                    z+=[0,0,.005,.014,.018,.015,.009,.005,0,-.014,-.029,-.043][k]*back+.011*sin(k*.8+side*phi*4)*back
                if 3<=k<=8 and j<=6:
                    # moustache lobes, socket and turned ends
                    lift=[
                     [0,0,0,0,0,0,0],
                     [.034,.039,.038,.033,.026,.021,.006],
                     [.059,.082,.083,.08,.071,.051,.017],
                     [.092,.095,.09,.077,.072,.054,.016],
                     [.14,.124,.046,.038,.033,.021,0],
                     [.154,.138,.037,.008,.01,0,0]][k-3][j]
                    y-=lift
                    if j==5 and k in (5,6,7):x+=.009
                if k==9 and j<3:y-=[.109,.078,0][j]
                if k in (8,9,10) and 2<=j<=4:y-=[.003,.017,.008][k-8]*[.55,1,.5][j-2]
                if 7<=j<=12 and k>=6:
                    # one lock turning out ahead of each ear
                    h=[0,.004,.02,.068,.079,.046,.011][k-5]*[.12,.52,1,1,.78,.28][j-7]
                    x+=h*sin(phi); y-=h*cos(phi)+h*.35
                    if k==9:z-=.036*sin(phi*2.8-.9)
                    if k==8:z-=.018*sin(phi*2.8-.9)
                if k==1:z+=.011+.025*sin(phi)**2
                if k==2:z+=.008*sin(phi)**2
                if k==3:z+=.008*sin(phi)**2
                if k in (9,10) and j<7:z-=[.009,.017][k-9]*(1-smooth((j-4)/3))
                if k in (6,7,8) and j<=1:
                    y+=[.006,.010,.009][k-6]*j
                    if k==7:z-=.004*j
                if k>=7:
                    end=1.614+.073*cos(phi)
                    t=smooth((j-6)/4)
                    if k==7:z=z*(1-t)+(1.471+.029*cos(phi))*t
                    if k in (8,9,10):z=z*(1-t)+(1.471+.029*cos(phi)+(end-1.471-.029*cos(phi))*[.216,.49,.74][k-8])*t
                    if k==11:z=end
            x*=side
            r.append(pt(x,y,z,'head' if k>1 else mix('chest','head',[.43,.85][k])))
            coords.append((x0*side,py))
        R.append(r); A.append(coords)
    us=[0,36,74,113,152,192,231,269,301,326,351,375,402,432,462,487,512]
    us=np.array(us+[1024-v for v in us[-2::-1]])/1024
    skip=lambda j,k: (j in (-11,-10,9,10) and 2<=k<7)
    skin(R,"head",np.array([0,17,35,58,77,96,116,137,157,180,204,232])/232,us,skip,attrs=A)
    for side,h in [(-1,'L'),(1,'R')]:
        r=hole(R,9,11,2,7) if side==1 else hole(R,-11,-9,2,7)
        if side<0:r=r[2::-1]+r[:2:-1]
        Q=[r]
        # local axis goes from lower front, around the back, over the top
        for dx,dy,ry,rz in [(.48,-.039,.063,.094),(.525,-.057,.060,.090),(.547,-.068,.043,.059)]:
            q=[]
            for i in range(14):
                a=tau*(i-1)/14
                q.append(pt(side*(dx+.023*sin(a)-.014*cos(a)),dy+ry*sin(a),1.352-rz*cos(a), 'head'))
            Q.append(q)
        chart='ear'+h
        skin(Q,chart,[0,.31,.57,.79],seam=0)
        cap(q,pt(side*.561,-.062,1.343,'head'),chart,.79,1,seam=0)
    return R[0],R[-1]
neck,brow=head();count()
def hatjoin(A,B):
    def angles(loop):
        seq=loop[len(loop)//2:]+loop[:len(loop)//2]
        arg=[atan2(V[i][0],-V[i][1])/tau+.5 for i in seq]
        arg[0]=0
        return seq+[seq[0]],arg+[1.]
    p,u=angles(A);q,v=angles(B)
    v=[k/28 for k in range(29)]
    i=j=0
    while i<32 or j<28:
        if j>=28 or (i<32 and u[i]+u[i+1]<=v[j]+v[j+1]):
            pol([p[i],p[i+1],q[j]],[(u[i],0),(u[i+1],0),(v[j],.044)],'hat')
            i+=1
        else:
            pol([p[i],q[j+1],q[j]],[(u[i],0),(v[j+1],.044),(v[j],.044)],'hat')
            j+=1
def hat():
    R=[brow]
    # radius, depth, front pitch, height, back-set
    for k,(rx,ry,tilt,z,dy) in enumerate([
        (.479,.467,.075,1.622,0),(.485,.47,.078,1.647,0),
        (.49,.475,.073,1.733,0),(.552,.537,.071,1.762,.002),
        (.586,.567,.065,1.82,.003),(.599,.579,.06,1.895,.006),
        (.577,.559,.054,1.978,.003),(.515,.506,.051,2.058,-.016),
        (.389,.388,.038,2.149,-.052),(.222,.222,.016,2.24,-.062)]):
        r=[]
        for i in range(28):
            a=tau*i/28
            fold=[0,0,0,.006,.009,.006,.004,.003,.002,0][k]*sin(a*7+.3*k)
            r.append(pt((rx+fold)*sin(a),dy-(ry+fold)*cos(a),z+tilt*cos(a)+.006*sin(a*2)*sin(k*.39),'head'))
        R.append(r)
    hatjoin(R[0],R[1])
    skin(R[1:],'hat',[.044,.083,.171,.235,.309,.385,.466,.563,.702,.833],skip=lambda j,k: -5<=j<5 and k==0)
    cap(r,pt(0,-.067,2.26951003,'head'),'hat',.833,1)
    # Leave the front of the hat band open and extend its boundary to form the visor.
    rim=hole(R,-5,5,1,2)
    Q=[rim]
    for amt in [.44,.83,1]:
        row=[]
        for i in range(22):
            x,y,z=V[rim[i]]
            j=i-5 if i<11 else 16-i
            t=abs(j)/5
            depth=(1-t**2.65)*.139+.03
            x+=amt*(j/5)*.042
            y-=amt*depth
            z-=amt*(.042+.017*sin(pi*t)-.039*t*t)
            if i<11:z+=.003*amt
            if amt==1:z+=.001 if i<11 else -.001
            row.append(pt(x,y,z,'head'))
        Q.append(row)
    # Rectangular UV strips on both sides with a thin return
    for r in range(3):
        for i in range(22):
            def uv(k,j):
                return ((j+1)/12 if j<=10 else (22-j)/12,(.07+.11*k if j<=10 else .93-.11*k))
            l=(i+1)%22
            if i==10 or i==21:
                pol([Q[r][i],Q[r][l],Q[r+1][l],Q[r+1][i]],[(r/78 if i==21 else 1-r/78,.03),(r/78 if i==21 else 1-r/78,.97),((r+1)/78 if i==21 else 1-(r+1)/78,.97),((r+1)/78 if i==21 else 1-(r+1)/78,.03)],'bill')
            else:
                pol([Q[r][i],Q[r][l],Q[r+1][l],Q[r+1][i]],[uv(r,i),uv(r,l),uv(r+1,l),uv(r+1,i)],'bill')
    for i in range(10):
        ids=[i,i+1,20-i,21-i]
        pol([row[a] for a in ids],[uv(3,a) for a in ids],'bill')
hat();count()
obj="body"
def jacket():
    R=[]
    # Coat skirt is rolled inwards, continuous to the two trouser legs.
    for k,(rx,ry,z,ch) in enumerate([
        (.347,.266,.394,.043),(.451,.346,.396,.044),(.46,.353,.412,.057),(.446,.342,.453,.11),
        (.393,.313,.579,.365),(.337,.287,.758,.86),(.344,.291,.845,.95),
        (.353,.281,.93,1),(.34,.254,1.016,1),(.29,.235,1.052,1),
        (.246,.228,1.063,1),(.274,.266,1.07,1),(.282,.265,1.098,1),(.252,.235,1.116,1)]):
        r=[]
        for i in range(24):
            j=min(i,24-i); side=1 if i<=12 else -1
            a=tau*i/24
            dr=(.017*cos(6*a+.4)+.008*cos(10*a-.4)) * (1-smooth((z-.41)/.45))
            x=(rx+dr)*sin(a)
            y=-(ry+dr)*cos(a)
            zz=z+(.013*cos(5*a+.5)-.01*cos(2*a))*(1-smooth((z-.42)/.38))
            weights=mix('hips','chest',ch)
            if k>=5 and k<=9 and 5<=j<=7:
                amt=([.08,.14,.23,.27,.26][k-5] if j!=6 else [.13,.2,.3,.37,.42][k-5])
                weights={'hips':(1-ch)*(1-amt),'chest':ch*(1-amt),'arm'+('R' if side>0 else 'L'):amt}
                y+= (j-6)*[.022,.042,.055,.052,.026][k-5]
                if k==5:zz+=.044 if j==6 else .055
                if k==9:zz+=.005 if j==6 else .005
                x-=side*(.018 if j==6 else .026)
            if k==9 and 4<=j<=8:
                zz-=.015
            if k==5 and i in (8,9):zz=.69
            if k==4 and i in (8,9):zz=.608
            if k in (4,5,6) and 5<=j<=7:
                x-=side*[.021,.024,.013][k-4]
            if k==8:zz-=.044*exp(-j*j*.38)
            if k>=9:
                # neckerchief knot, drape into two ends
                amt=exp(-min(i,24-i)**2*.41)
                zz-=[.059,.061,.052,.041,.027][k-9]*amt
                y-=[.084,.104,.098,.091,.062][k-9]*amt
                zz+=.005*sin(2*a+.55)
                if k>=12: weights=mix('chest','head',.12 if k==12 else .26)
            if k in (6,7,8) and j<=2:
                y-=[.018,.046,.048][k-6]*[.9,1,.55][j]
            r.append(pt(x,y,zz,weights))
        R.append(r)
    skin(R,"coat",[0,.071,.098,.148,.295,.475,.56,.65,.729,.795,.823,.865,.918,.955],skip=lambda j,k: (j in (-7,-6,5,6) and 5<=k<9))
    bridge(R[-1],neck,'coat',.955,1,-12,-16)
    return R
coat=jacket()
def feet():
    q=coat[0]
    center=[pt(0,y,.384,'hips') for y in [-.143,0,.143]]
    for h,side in [('L',-1),('R',1)]:
        rim=[q[(i*side)%24] for i in range(13)]+center[::-1]
        leg='leg'+h
        R=[]
        for k,(rx,ry,z,dy,w) in enumerate([
        (.141,.146,.360,0,.55),(.132,.137,.311,0,.84),(.116,.113,.247,0,.99),
        (.121,.12,.21,0,1),(.117,.119,.182,0,1),
        (.106,.119,.166,0,1),(.123,.156,.152,-.025,1),(.131,.195,.122,-.062,1),
        (.136,.206,.085,-.067,1),(.135,.204,.054,-.068,1),(.141,.213,.041,-.068,1),(.139,.211,.015,-.068,1),
        (.13,.202,0,-.066,1)]):
            row=[]
            for j in range(12):
                a=j*tau/12
                c=cos(a)
                x=rx*sp(sin(a),.87 if k>=6 else 1)
                y=dy-ry*sp(c,.83 if k>=6 else 1)
                zz=z+(.005*sin(a*2+.9*k) if 0<k<=4 else 0)
                if k>=6:
                    x*=1+.13*c
                    if k in (6,7):zz+=.009+.008*c
                    zz+=max(0,-c)*[.014,.018,.003,0,0,.001,0][k-6]
                    zz+=max(0,c)*[.003,.011,.022,.005,.005,.003,.003][k-6]
                    zz+=.011*exp(-((y-.01)/.046)**2)*smooth((k-8)/4)
                row.append(pt(side*(.178+x-.093*y),y+.093*x,zz,mix('hips',leg,w)))
            R.append(row)
        bridge(rim,R[0],leg,0,.115,14,9)
        skin(R,leg,[.115,.195,.286,.346,.396,.433,.492,.607,.698,.755,.781,.834,.866],seam=9)
        cap(R[-1],pt(.18*side,-.041,.006,leg),leg,.866,1,seam=9)
feet();count()
def arm(side):
    h='R' if side>0 else 'L';bone='arm'+h
    rim=hole(coat,5,7,5,9) if side>0 else hole(coat,-7,-5,5,9)
    if side<0:rim=rim[2::-1]+rim[:2:-1]
    rim=rim[1:]+rim[:1]
    R=[rim]
    # local axes point towards outside of sleeve, towards back, down bone
    def hand(u,v,l):
        return pt(side*(.548+.836*u+.548*l),-.021+v-.06*l,.624+.548*u-.836*l,bone)
    for k,(cx,cy,cz,rx,ry,sw,w) in enumerate([
        (.349,0,.933,.15,.131,.77,.52),
        (.39,-.002,.878,.132,.135,.61,.79),
        (.445,-.008,.81,.119,.125,.558,.975),
        (.468,-.01,.766,.123,.127,.54,1),
        (.476,-.011,.755,.133,.136,.54,1),
        (.507,-.014,.706,.132,.134,.54,1),
        (.512,-.016,.695,.121,.123,.54,1),
        (.51,-.016,.686,.086,.091,.54,1),
        (.522,-.017,.668,.095,.096,.53,1),
        (.546,-.022,.623,.096,.115,.475,1),
        (.556,-.026,.587,.085,.117,.38,1)]):
        row=[]
        for i in range(12):
            a=tau*i/12
            c=-cos(a); sn=sin(a)
            u=c*rx;v=sn*ry
            if k==0:
                xx=cx+.062*c; zz=cz+.136*c
                if c<0:xx+=.069*(-c)
            else:
                xx=cx+sqrt(1-sw*sw)*u;zz=cz+sw*u
            if k==1 and c<0: xx+=.039*(-c);zz-=.019*(-c)
            if k in (1,2):zz+=.006*sin(3*a+k)
            if k>=2:
                xx+=max(0,-c)*[.034,.028,.027,.015,.012,0,0,0,0][k-2]
                zz-=[.01,.015,.02,.019,.015,.013,.01,.008,.006][k-2]
            if k>=9:
                v=ry*sp(sn,1.37);xx+=.009*c
            weight=w
            if k==0:
                weight+=.085*c-.042
                xx-=.024*max(0,-c)
                zz-=.036*max(0,c)
                zz+=.01*max(0,-c)
            if k==1:
                xx+=.048*max(0,-c)
                xx-=.017*max(0,c)
            row.append(pt(side*xx,cy+v,zz,mix('chest',bone,weight)))
        R.append(row)
    skin(R,bone,[0,.127,.236,.326,.392,.414,.504,.527,.558,.591,.68,.743],skip=lambda j,k: j in (8,9) and k in (9,10),seam=0)
    # thumb branches from radial side of palm
    T=[hole(R,8,10,9,11)]
    for k,(u,v,l,rad) in enumerate([(-.035,-.135,.006,.048),(-.058,-.157,.048,.045),(-.061,-.161,.076,.033)]):
        q=[]
        for i in range(8):
            a=tau*(i-1)/8
            q.append(hand(u-rad*sin(a),v-rad*cos(a)*(.32 if k==0 else .78),l-rad*cos(a)*(.96 if k==0 else .64)))
        T.append(q)
    skin(T,'thumb'+h,[0,.33,.64,.84],seam=0)
    cap(q,hand(-.063,-.153,.093),'thumb'+h,.84,1,seam=0)
    # paired knuckle rails, sinuous interdigital webs and four curled fingertips
    last=R[-1]
    # 8,7,6,5,4 outer, 10,11,0,1,2 inner. Clip the thumb base clear of knuckles.
    strip=[8,7,6,5,4]
    webs=[last[9]]+[hand(-.005,v,.063) for v in [-.052,0,.052]]+[last[3]]
    for k in range(4):
        ui=strip[k]
        ring=[webs[k],last[ui],last[ui-1],webs[k+1],last[(k+11)%12],last[(k+10)%12]]
        v=(k-1.5)*.052
        Q=[ring]
        length=[.142,.158,.153,.135][k]
        for l,u,ru,rv in [(.087,.002,.055,.022),(length-.025,-.006,.044,.023),(length-.009,-.025,.031,.021)]:
            row=[]
            for i in range(6):
                a=tau*i/6
                x=ru*sin(a)
                row.append(hand(u+x,v-rv*cos(a),l+x*(l-.067)*6))
            Q.append(row)
        for t in range(3):
            for i in range(6):
                j=(i+1)%6
                uv=lambda a,b:((k+.11+.78*a/6)/4,[.789,.849,.913,.952][b])
                pol([Q[t][i],Q[t][j],Q[t+1][j],Q[t+1][i]],[uv(i,t),uv(i+1,t),uv(i+1,t+1),uv(i,t+1)],bone)
        tip=hand(-.037,v,length)
        for i in range(6):
            pol([row[i],row[(i+1)%6],tip],[(uv(i,3)[0],.952),(uv(i+1,3)[0],.952),(uv(i+.5,3)[0],1)],bone)
arm(1);arm(-1);count()
def satchel():
    def bagpt(x,y,z):
        # angled slightly out from the coat
        return pt(.118+x-.105*y,.478+y+.105*x-.19*(z-.625),z+.16*y+.025*x,'bag')
    Q=[]
    for i,(w,d,z,offset) in enumerate([
        (.201,.048,.431,0),(.229,.071,.439,0),(.249,.088,.471,0),(.255,.092,.532,0),
        (.255,.089,.631,0),(.261,.097,.644,.007),(.264,.098,.675,.011),
        (.263,.097,.759,.01),(.255,.087,.789,.006),(.237,.065,.806,.001),
        (.216,.043,.811,0)]):
        r=[]
        for k in range(20):
            a=tau*k/20
            x=w*sp(sin(a),.83 if i==10 and k in (4,6,14,16) else .72);y=d*sp(cos(a),.48)
            zz=z+.032*abs(x/w)**4*([.3,.5,.8,.25,1,1,1,.1,-.25,-.35,-.35][i])
            if i in (4,5,6):zz-=.024*max(0,cos(a))**2
            r.append(bagpt(x,y+offset,zz))
        Q.append(r)
    skin(Q,"bag",[.071,.114,.18,.3,.457,.504,.574,.716,.785,.84,.896],seam=-10)
    cap(Q[0],bagpt(0,0,.431),'bag',.071,0)
    # close the top except for the mouth around the letter
    top=Q[-1]
    def frag(j):return top[j%20]
    for k in list(range(-5,-2))+list(range(1,5)):
        js=[k,k+1,9-k,10-k]
        if k==-5:js.pop()
        if k==4:js.pop(2)
        uv=[(.5+.48*sin(j*tau/20),.965+.029*cos(j*tau/20)) for j in js]
        pol([frag(j) for j in js],uv,'bag')
    E=[[frag(j) for j in [-2,-1,0,1,9,10,11,12]]]
    for k in range(3):
        r=[]
        for j in range(8):
            t=(j if j<4 else 7-j)/3
            x=(t-.5)*(.235 if k<2 else .225)-.043+.012*k
            r.append(bagpt(x,(.017 if j<4 else -.017)*[1,.94,.62][k],[.825,.903,.913][k]-.074*x))
        E.append(r)
    for k in range(3):
        def uv(i,l):
            if i<4:return (.09+i*.82/3,[0,.11,.352,.425][l])
            return (.09+(7-i)*.82/3,[1,.89,.648,.575][l])
        for i in range(8):
            j=(i+1)%8
            u=[uv(i,k),uv(j,k),uv(j,k+1),uv(i,k+1)]
            if i in (3,7):
                u=[((a/75 if i==7 else 1-a/75),b) for a,b in [(k,0),(k,1),(k+1,1),(k+1,0)]]
            pol([E[k][i],E[k][j],E[k+1][j],E[k+1][i]],u,'mail')
    for k in range(3):
        ids=[k,k+1,6-k,7-k]
        pol([r[i] for i in ids],[uv(i,3) for i in ids],'mail')
    # The shoulder strap emerges out of the painted cross-body belt,
    # runs over the negative space to the bag, returns at the hip.
    def open_quad(M,j,k):
        loop=hole(M,j,j+1,k,k+1)
        f=next(f for f in faces if set(f[1])==set(loop))
        faces.remove(f)
        return loop
    for shoulder in [True,False]:
        if shoulder:
            name="sling"
            reg(name,594,491,38,258)
            base=open_quad(coat,13,7)
            end=open_quad(Q,-7,7)
            path=[(-.132,.307,.939,.04),(-.122,.316,.91,.19),(-.116,.328,.862,.48),(-.112,.339,.805,.86)]
        else:
            name="belt"
            reg(name,632,491,38,258)
            base=open_quad(coat,8,4)
            end=open_quad(Q,5,6)
            path=[(.355,.237,.649,.05),(.376,.275,.658,.19),(.397,.324,.67,.41),(.407,.372,.688,.73),(.403,.417,.713,.95)]
        
        B=[base]
        for x,y,z,w in path:
            row=[]
            for j in range(4):
                a=[1,-1,-1,1][j];b=[-1,-1,1,1][j]
                if shoulder:
                    row.append(pt(x+a*.037,y+.007*b,z+.007*b,mix('chest','bag',w)))
                else:
                    row.append(pt(x+a*.01,y,z+.035*b,mix('chest','bag',w)))
            B.append(row)
        # cyclic correspondence avoids twisting on the curve into the hardware
        n=min(range(4),key=lambda k:sum(np.linalg.norm(np.subtract(V[row[j]],V[end[(j+k)%4]])) for j in range(4)))
        B.append(end[n:]+end[:n])
        skin(B,name,seam=0,us=[0,.39,.5,.89,1] if shoulder else [0,.11,.5,.61,1])
satchel();count()
# Round the extreme corners over two rings. Use only the control cage
# (not the triangulation), so the diagonal chosen for export has no bias.
from collections import defaultdict
neighbors=defaultdict(set)
for _,q,*_ in faces:
    for i,j in zip(q,q[1:]+q[:1]):
        neighbors[i].add(j);neighbors[j].add(i)
for step in range(2):
    cage=np.array(V)
    for i,nb in neighbors.items():
        x,y,z=V[i];t=0
        if i<384:
            t=(.18 if abs(x)<.30 else .28) if i//32 not in (0,11) else 0
            if i//32 in (1,2):t=.16
        elif 384<=i<470:t=.14
        if 1.86<z<2.265:t=.13
        if .77<z<1.055 and abs(x)>.269 and y<.195:
            t=.3 if 'armR' in W[i] or 'armL' in W[i] else .18
        if z<.191 and z>.061:t=.21
        if i>=1470 and abs(x)>.436 and z<.657:t=.14
        if t: V[i]=tuple(cage[i]*(1-t)+cage[list(nb)].mean(0)*t)

# Weighted trouser seat and the lining of the coat skirt
for k,row in enumerate(coat[:5]):
    for i in row:
        x,y,z=V[i]
        w=[.22,.168,.162,.121,.054][k]
        w*=.02+.98*max(0,-y/.34)
        w*=min(1,abs(x)/.118)
        W[i]={**{b:v*(1-w) for b,v in W[i].items()},('legL' if x<0 else 'legR'):w}
for i,(x,y,z) in enumerate(V):
    if 'bag' in W[i]:
        # weight the bag lining back towards the hip as it touches the body
        w=W[i]['bag']; support=(.806-.465*smooth((z-.519)/.419))*w
        W[i]['hips']=support
        W[i]['bag']-=support
    elif 'legL' in W[i] or 'legR' in W[i]:
        b='legL' if x<0 else 'legR'
        if b in W[i] and 'chest' not in W[i] and .22<z<.378:
            W[i]=mix('hips',b,.33+.67*smooth((.365-z)/.153))

for i,(x,y,z) in enumerate(V):
    if i<470 and z<1.547 and z>1.162 and abs(x)>.295:
        w=.146*smooth((abs(x)-.295)/.24)*smooth((1.535-z)/.171)*smooth((z-1.165)/.143)
        W[i]=mix('head',('armR' if x>0 else 'armL'),w)
    if 'armR' in W[i] or 'armL' in W[i]:
        if z<.94 and abs(x)>.298:
            amt=smooth((.917-z)/.227)*smooth((abs(x)-.312)/.093)
            V[i]=(x+np.sign(x)*amt*.022*smooth((z-.568)/.093),y-.033*amt,z-.034*amt*smooth((z-.43)/.154))

# Additional silhouette subdivisions on the crown and nose.
obj='face'
def crown():
    group=[f for f in faces if f[2]=='hat' and len(f[1])==3 and f[3][-1][1]==1]
    rim=[f[1][0] for f in group]
    mid=group[0][1][2]
    for f in group:faces.remove(f)
    r=[]
    for j,v in enumerate(rim):
        x,y,z=V[v]
        V[v]=(x*1.095,(y+.062)*1.095-.062,z-.015)
        r.append(pt(x*.56,(y+.062)*.56-.065,2.255+(z-2.222)*.41,'head'))
    skin([rim,r],'hat',[.833,.914],seam=0)
    cap(r,mid,'hat',.914,1,seam=0)
crown()
def refine_nose():
    # Three longitudinal arcs at the center, set off against the moustache
    for k in [6,7,8,9]:
        for j in [-1,0,1]:
            ix=k*32+(j%32)
            x,y,z=V[ix]
            y+=([.009,-.019,.004,.022] if j==0 else [.012,-.009,.003,.022])[k-6]
            V[ix]=(x,y,z)
    for k in [6,7,8]:
        new={}
        for j in [-2,-1,0,1,2]:
            a=k*32+(j%32);b=a+32
            x,y,z=np.mean([V[a],V[b]],axis=0)
            y-=[.011,.009,0][abs(j)]
            new[a]=pt(x,y,z,'head')
        for f in list(faces):
            o,ids,ch,uv,attr=f
            if ch!='head' or len(ids)!=4:continue
            a,b,c,d=ids
            if a in new and b in new:
                faces.remove(f)
                m=new[a];n=new[b]
                def mid(data):
                    return tuple(np.mean([data[0],data[3]],axis=0)),tuple(np.mean([data[1],data[2]],axis=0))
                pm,pn=mid(uv);am,an=mid(attr)
                pol([a,b,n,m],uv[:2]+[pn,pm],ch,attr[:2]+[an,am])
                pol([m,n,c,d],[pm,pn]+uv[2:],ch,[am,an]+attr[2:])
            elif a in new or b in new:
                faces.remove(f)
                # wedge to meet the neighboring row
                if a in new:s,e,indexes=0,3,[(0,1,4),(4,1,2),(4,2,3)]
                else:s,e,indexes=1,2,[(0,1,4),(0,4,3),(3,4,2)]
                ids=ids+[new[ids[s]]]
                uv=uv+[tuple(np.mean([uv[s],uv[e]],axis=0))]
                attr=attr+[tuple(np.mean([attr[s],attr[e]],axis=0))]
                for inds in indexes:pol([ids[i] for i in inds],[uv[i] for i in inds],ch,[attr[i] for i in inds])
refine_nose()
# Button nose arcs from moustache to bridge. The center ridge is a
# rounded, short profile at the same scale as the brows.
for j,it in enumerate([192,len(V)-13,224,len(V)-8,256,len(V)-3,288]):
    for d in (-1,0,1):
        k=(it+d if j%2 or d>=0 else it+31)
        x,y,z=V[k]
        V[k]=(x,-([.518,.543,.554,.551,.537,.498,.447] if d else [.53,.554,.568,.57,.557,.527,.461])[j],z)
for i,(x,y,z) in enumerate(V):
    if z<.0001:z=0
    if z>2.269:z=2.2706069769
    if z<.75 and z>.452 and y<.102 and abs(x)>.383 and i>=1470:
        x+=np.sign(x)*.021*smooth((.51-abs(x))/.113)
    if 1470<=i<=1941:
        k=(i-1470)%236
        if k<=119:
            row=k//12
            u=(1-cos((k%12)*tau/12))/2
            if row>=2:
                # Give the raised hands room to turn past the temples
                z-=u*[.016,.036,.039,.034,.031,.025,.021,.014][row-2]
                x-=np.sign(x)*u*[.015,.017,.014,.01,.014,.013,.011,.01][row-2]
                y-=u*.016
            if row==5:z+=.007
            if row==6:z-=.005
        if 132<=k<157:
            y-=.009
        if k==129:y+=.004
        amount=smooth((.639-z)/.175)
        z+=.034*amount
        y+=.026*amount
        x-=np.sign(x)*.023*amount
    # roll the scarf under the chin and round out the sleeve caps
    if 1009<=i<=1128 and y<-.21:
        y-=.026*exp(-(x/.098)**2)*exp(-((z-.975)/.04)**2)
    if i in (1476,1712):z-=.012
    if i in (1039,1051):z+=.006
    if i in coat[12] and abs(x)>.18:x*=.978
    if i in coat[13] and abs(x)>.18:x*=1.023
    V[i]=(x,y,z)

count()

def report():
    edges={}
    for o,q,ch,uv,att in faces:
        for i,p in enumerate(q):
            e=tuple(sorted((p,q[i-1])))
            edges[e]=edges.get(e,0)+1
    print('unmatched edges',[(i,j,k) for (i,j),k in edges.items() if k!=2][:10])
    print("short edges",[(i,j,round(np.linalg.norm(np.subtract(V[i],V[j])),4)) for (i,j) in edges if np.linalg.norm(np.subtract(V[i],V[j]))<.008][:12])
report()
def triangulate():
    global tri, P, N
    from collections import defaultdict
    P=np.asarray(V)
    tri=[]
    for o,q,ch,uv,at in faces:
        if len(q)==3:ids=[(0,1,2)]
        else:
            a,b,c,d=P[q]
            ids=[(0,1,2),(0,2,3)] if (a-c)@(a-c)<(b-d)@(b-d) else [(1,2,3),(1,3,0)]
        for js in ids:
            tri.append((o,[q[j] for j in js],ch,[uv[j] for j in js],[at[j] for j in js]))
    edges=defaultdict(list)
    for f,(_,q,*_) in enumerate(tri):
        for i,j in zip(q,q[1:]+q[:1]):edges[min(i,j),max(i,j)].append((f,i<j))
    orient={}
    for first in range(len(tri)):
        if first in orient:continue
        todo=[first];orient[first]=False;part=[]
        while todo:
            f=todo.pop();part.append(f)
            q=tri[f][1]
            for i,j in zip(q,q[1:]+q[:1]):
                for g,w in edges[min(i,j),max(i,j)]:
                    if g in orient:continue
                    orient[g]=orient[f]^((i<j)==w)
                    todo.append(g)
        a,b,c=P[[tri[p][1] for p in part]].transpose(1,0,2)
        vol=np.sum(np.cross(a,b)*c*np.array([(-1 if orient[p] else 1) for p in part])[:,None])
        if vol<0:
            for f in part:orient[f]=not orient[f]
    for f,(o,q,ch,uv,at) in enumerate(tri):
        if orient[f]:tri[f]=(o,q[::-1],ch,uv[::-1],at[::-1])
    N=np.zeros_like(P)
    q=np.array([t[1] for t in tri])
    a,b,c=P[q].transpose(1,0,2)
    norm=np.cross(b-a,c-a)
    length=np.linalg.norm(norm,axis=1)
    print('min area',length.min()/2)
    norm/=length[:,None]
    for i in range(3):np.add.at(N,q[:,i],norm)
    N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1.e-9)
def uvs(ch,uv):
    x,y,w,h=charts[ch]
    return [(x+u*w,y+v*h) for u,v in uv]
triangulate()
