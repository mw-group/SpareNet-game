"""Ring lofts. Each bridge shares its boundary vertices (including finger webs
and the two crotch branches). Section tables are in metres in rest space."""
from control import *
from layout import charts
def wt(a,b,f):return {a:1-f,b:f}
class Skin:
    def __init__(self,n):
        self.name=n;self.V=[];self.W=[];self.F=[];self.U=[];self.reg=[]
    def pt(self,p,w):
        self.V.append(np.array(p,dtype=float));self.W.append({w:1} if isinstance(w,str) else {n:t for n,t in w.items() if t>1e-6})
        return len(self.V)-1
    def face(self,n,indices,uv):
        assert n in charts and len(uv)==len(indices)
        self.F.append(list(indices));self.U.append(uv);self.reg.append(n)
    def quad(self,n,ind,x=0,y=0,u=1,t=1):
        self.face(n,ind,[(x,y),(u,y),(u,t),(x,t)])
    def strip(self,n,a,b,y,t,skip=(),us=None,x=0,u=1):
        N=len(a)
        if us is None:us=np.linspace(x,u,N+1)
        for i in range(N):
            if i not in skip:
                j=(i+1)%N
                self.quad(n,[a[i],a[j],b[j],b[i]],us[i],y,us[i+1],t)
    def cap(self,n,a,x,y,w,h):
        self.face(n,a,[(x+w*(.5+.5*cos(2*pi*i/len(a))),y+h*(.5+.5*sin(2*pi*i/len(a)))) for i in range(len(a))])
    def stats(self):
        print(self.name,len(self.V),sum(len(a)-2 for a in self.F),'triangles')
def cabinet():
    m=Skin('case')
    def box(x,f,b,z):
        near=-.239 if f==-.213 else f
        return [m.pt(P+v(i*x,j,z),'case') for i,j in [(-1,f),(1,near),(1,b),(-1,b)]]
    def trim(n,profile):
        rings=[box(w,f,b,z) for z,w,f,b in profile]
        for a,b,c,d in zip(rings,rings[1:],profile,profile[1:]):
            m.strip(n,a,b,1-(c[0]-profile[0][0])/(profile[-1][0]-profile[0][0]),1-(d[0]-profile[0][0])/(profile[-1][0]-profile[0][0]),us=[0,.33,.5,.83,1])
        return rings[0],rings[-1]
    low,A=trim('base',[(0,.526,-.282,.269),(.021,.54,-.293,.28),(.082,.54,-.293,.28),(.098,.522,-.28,.27),(.11,.524,-.271,.276)])
    D,top=trim('cornice',[(1.98,.523,-.276,.276),(2.009,.525,-.281,.277),(2.047,.55,-.30,.30),(2.073,.55,-.3,.30),(2.082,.53,-.282,.282),(2.1,.53,-.282,.282)])
    m.quad('lid',top,0,1,1,0)
    # Inset jambs. The innermost rectangular ring is open right down through the base.
    L=box(.509,-.213,.264,.11);H=box(.509,-.213,.264,1.98)
    l=box(.469,-.213,.226,.11);h=box(.469,-.213,.226,1.98);b=box(.469,-.213,.226,0)
    m.strip('threshold',low,b,0,1,us=[0,.33,.5,.83,1])
    m.strip('lining',b,l,1,0,us=[0,.33,.5,.83,1])
    # profiles are notched at the two front corners to meet both stiles
    for y,outer,wall,inner in [(0,A,L,l),(.69,D,H,h)]:
        m.quad('under',[outer[2],outer[3],wall[3],wall[2]],0,.40+y*.55,1,.545+y*.55)
        m.face('reveal',[outer[0],outer[1],wall[1],inner[1],inner[0],wall[0]],[(0,y),(.49,y),(.488,y+.31),(.469,y+.31),(.021,y+.31),(.002,y+.31)])
        for i,j,r in [(1,2,.515),(3,0,.762)]:
            m.quad('reveal',[outer[i],outer[j],wall[j],wall[i]],r,y,r+.22,y+.31)
    # side walls and inner reveal
    for i,j,k in [(1,2,'L'),(3,0,'R')]:
        m.quad('side'+k,[H[i],H[j],L[j],L[i]])
        m.quad('returns',[h[i],h[j],l[j],l[i]],0 if k=='L' else .56,0,.44 if k=='L' else 1,1)
    for i in (0,1):
        m.quad('edge'+'RL'[i],[H[i],h[i],l[i],L[i]])
    m.quad('board',[H[2],H[3],L[3],L[2]])
    m.quad('dark',[h[3],h[2],l[2],l[3]])
    m.quad('roof',h)
    # door front & inside. The hinge line is the front outside arris.
    for k,s in S.items():
        bone='door'+k
        def panel(d,y):
            left,right=(.007,.509) if s>0 else (-.509,-.007)
            return [m.pt(P+v(x,y,z),bone) for x,z in [(left+d,1.971-d),(right-d,1.971-d),(right-d,.119+d),(left+d,.119+d)]]
        def inset(n,ring,dist):
            a,b=dist[0]/.502,dist[0]/1.852
            c,d=dist[1]/.502,dist[1]/1.852
            def coords(x,y):return [(x,y),(1-x,y),(1-x,1-y),(x,1-y)]
            for j in range(4):
                t=(j+1)%4
                m.face(n,[ring[0][j],ring[0][t],ring[1][t],ring[1][j]],[coords(a,b)[j],coords(a,b)[t],coords(c,d)[t],coords(c,d)[j]])
        backY=-.248 if s>0 else -.221
        front=panel(0,-.28);back=panel(0,backY)
        for ring,n,sign,y in [(front,'door',1,-.28),(back,'inside',-1,backY)]:
            mid=panel(.072,y);end=panel(.088,y+(.012 if s<0 else .009)*sign)
            inset(n+k,[ring,mid],[0,.072]);inset(n+k,[mid,end],[.072,.088])
            m.quad(n+k,end,.088/.502,.088/1.852,1-.088/.502,1-.088/1.852)
        m.strip('rim'+k,front,back,0,1,us=[0,.09,.445,.677,1],skip=[0,1,2] if k=='R' else [])
        if k=='R':
            # 14 mm lip folded behind the meeting stile with two sight notches.
            # The two faces are triangulated as fans from the edge between notches.
            lo=1.328;hi=1.52;u=1.762;d=1.799
            # both sides of the lip are part of the door itself
            L=[(.068,.119),(.068,lo),(-.008,lo+.004),(-.008,hi-.004),(.068,hi),(.068,u),(-.008,u+.004),(-.008,d-.004),(.068,d),(.068,1.971)]
            a=[m.pt(P+v(x,-.236,z),bone) for x,z in [(-.022,.119)]+L+[(-.022,1.971)]]
            b=[back[2]]+[m.pt(P+v(x,-.221,z),bone) for x,z in L]+[back[1]]
            for j in (1,2):
                m.V[back[j]]=m.V[back[j]]+v(-.015,0,0)
            for i,(row,start) in enumerate([(a,0),(b,.375)]):
                for js in [(0,1,2,3),(0,3,4,7,8,11),(4,5,6,7),(8,9,10,11)]:
                    def coords(j):
                        xx,yy,zz=m.V[row[j]]-P
                        return ((zz-.119)/1.852,start+.15*(xx+.022)/.090)
                    m.face('rebate',[row[j] for j in js],[coords(j) for j in js])
            m.strip('rebate',a,b,.75,1,skip=[11])
            m.quad('rimR',[front[1],front[2],a[0],a[-1]],.165,0,.427,1)
            for j,i in [(1,-1),(2,0)]:
                r=0 if j==1 else 3
                x=0 if j==1 else .503
                ids=[front[r],front[j],a[i],back[j],back[r]]
                us=[(x,0),(x+.089,0),(x+.084,.676),(x+.084,1),(x,1)]
                for l in range(1,4):
                    m.face('rimR',[ids[0],ids[l],ids[l+1]],[us[0],us[l],us[l+1]])
        # solid curved bail. The two flat feet finish flush against the inside board.
        backY-=(.009 if s>0 else .012)
        rings=[]
        for i,(z,y,d,r) in enumerate([(.969,backY+.0004,0,.016),(.969,-.20,24,.015),(1.01,-.18,83,.012),(1.112,-.18,97,.012),(1.153,-.20,156,.015),(1.153,backY+.0004,180,.016)]):
            a=[m.pt(P+v(.117*s+r*j,y-r*l*sin(radians(d)),z+r*l*cos(radians(d))),bone) for j,l in [(-1,-1),(1,-1),(1,1),(-1,1)]]
            if i:m.strip('pull'+k,rings[-1],a,(i-1)/5,i/5)
            rings.append(a)
        # hanging suits, faceted over the shoulders with a deep vent and a scalloped hem
        prev=None
        for i,(z,x,w,y,d) in enumerate([(1.925,.347,.042,.138,.03),(1.83,.342,.097,.124,.072),(1.725,.34,.12,.148,.064),(1.46,.362,.095,.156,.056),(1.05,.378,.081,.143,.066),(.595,.385,.075,.141,.063)]):
            a=[]
            for j in range(8):
                t=j*pi/4
                zz=z+(0 if i<5 else [0,.08,.01,.103,.037,.072,.16,.085][j])+.02*s
                a.append(m.pt(P+v((x-w*cos(t))*s,y-d*sin(t)*(.78 if j==2 else 1),zz),wt('case','clothes',[0,.1,.15,.3,.45,.56][i])))
            if prev:m.strip('coat'+k,prev,a,(i-1)*.175+.06,i*.175+.06,us=[0,.16,.32,.48,.64,.73,.82,.91,1])
            else:m.cap('coat'+k,a,0,0,1,.024)
            prev=a
        m.cap('coat'+k,a,0,.971,1,.029)
    m.stats()
    return m

def body():
    m=Skin('body')
    # Rising from the scalloped, bias-cut hem. The front five gores crest
    # separately at the knees and fold back into the high gathered yoke.
    T=[]
    for i,(z,w,front,back,t) in enumerate([
        (.125,.343,.186,.189,.995),(.246,.302,.166,.176,.922),(.555,.261,.13,.168,.748),
        (.926,.224,.109,.172,.543),(1.211,.215,.124,.159,.351),(1.317,.198,.116,.14,.275),
        (1.375,.182,.066,.132,.214),(1.412,.176,.041,.123,.187),(1.507,.216,.072,.122,.107),
        (1.572,.191,.043,.095,.064),(1.603,.085,.035,.077,.033),(1.646,.068,.058,.046,0)]):
        ring=[]
        for j in range(16):
            a=pi*j/8;x=-w*sin(a);y=(front if cos(a)<0 else back)*cos(a)
            dz=0; q=min(j,16-j)
            if i<7:
                if q==8:y+= [.041,.065,.072,.058,.069,.086,.041][i];dz=-[0,.013,.033,.026,.018,.026,.045][i]
                if q in [5,6,7]:
                    y-=([.019,.029,.012][q-5])*(.8 if i>=5 else 1)
                    if q==5:x*=1.02
                    if q==6:x*=.84
                    if q==7:x*=.76
                if i==6 and q in (6,7):dz=.045 if j<8 else .034;y-=.019
                if i<=2:
                    f=[1,.6,.11][i]
                    x-=f*(.016+.016*sin(a*3));y+=f*.019*cos(a*6)
                    dz+=f*[.024,-.002,.058,.024,.062,.035,0,.037,.008,.004,.046,0,.029,.058,.015,.054][j]
            if i in [7,8,9]:
                if q in (3,5):y=.019+(.079 if q==3 else -.079)*(.75 if i!=8 else 1)
                if q==4 and i==9:dz=.014
                if q==8 and i==7:y=-.024
            if i==11: y-=.013;dz=-.016
            if i<=2:
                a1,a2=[(.04,.96),(.17,.76),(.34,.16)][i];g={'case':a1,'hips':a2,'spine':1-a1-a2}
            elif i<6:g=wt('spine','chest',[.23,.52,.62][i-3])
            elif i<10:g='chest'
            elif i==10:g=wt('chest','neck',.67)
            else:g='neck'
            if i in [7,8,9] and q in (3,4,5):g=wt('chest','arm'+('L' if j>8 else 'R'),.32 if q==4 else .18)
            ring.append(m.pt(P+v(x,y,z+dz),g) if i!=8 or q!=4 else None)
        if i:m.strip('gown',T[-1],ring,pt,t,skip=[3,4,11,12] if i in (8,9) else [],us=[0,.031,.062,.095,.13,.208,.306,.405,.5,.595,.694,.792,.87,.905,.938,.969,1])
        T.append(ring);pt=t
    # head, each section has its own jaw width, cheek, nose and hair sweep
    h=T[-1]
    for i,(z,w,chin,back,nose,tuft,t) in enumerate([
       (1.657,.063,-.114,.051,.01,0,.969),(1.673,.067,-.148,.056,.005,0,.916),
       (1.695,.071,-.155,.063,.006,0,.85),(1.712,.077,-.152,.064,.002,.005,.799),
       (1.733,.084,-.153,.069,.035,.028,.738),(1.753,.09,-.15,.073,.027,.044,.674),
       (1.791,.095,-.14,.076,.017,.049,.556),(1.816,.096,-.155,.076,.009,.034,.474),
       (1.845,.101,-.15,.074,.004,.017,.379),(1.877,.114,-.146,.069,0,.011,.269),
       (1.908,.112,-.134,.052,0,.006,.17),(1.932,.086,-.112,.026,0,.002,.086),
       (1.943,.056,-.086,-.004,0,0,.063)]):
        ring=[]
        for j in range(16):
            a=j*pi/8;q=min(j,16-j);l=abs(sin(a))
            x=-w*sin(a);y=(back+chin)*.5+(back-chin)*.5*cos(a);zz=z
            if q==8:
                y-=nose
                if i==1:zz-=.012
                if i==4:zz+=.004
            if q==7:
                y-=.002 if i in (5,6) else .005
                if i in (3,4,5):x*=.73
                if i in [0,1]:zz-=.007
            if q==6:
                y-=.015
                if i in (5,6):y-=.006
            if 2<=q<=5:
                f=[.26,.74,1,.9][q-2]
                x+=(1 if j>8 else -1)*tuft*f*(1.13 if (i+j)%2 else .8)
                zz+=tuft*(.55*sin(2.2*j+i*.34)-.43)
                if i==3 and j==2:zz-=.005
                if i==2 and j==2:zz-=.005
                if i==4 and j==2:zz+=.003
                if i==4 and q==4:zz-=.007
                if i==4 and q in (2,3):zz-=.003
                if i==5 and q in (2,3,4):zz+=.003
                if q==5:y-=tuft*.22
            if i==12:zz+=.005*sin(a*3)
            p=v(x-.019*(min(i*.55+.4,1))+.003*(1-l),y,zz-.012)
            ring.append(m.pt(P+p,wt('neck','head',.6 if i==0 else 1)))
        m.strip('face',h,ring,pt if i else 1,t,us=[0,.04,.077,.12,.17,.227,.315,.413,.5,.587,.685,.773,.83,.88,.923,.96,1])
        pt=t;h=ring
    m.cap('face',h,.16,0,.68,.023)
    bridge=[m.pt(P+v(0,.019,.086),'hips')]
    for k,s in S.items():
        idx=lambda i:(-s*i)%16
        a=[T[0][idx(i)] for i in range(9)]+bridge
        leg='leg'+k;shin='shin'+k;foot='foot'+k
        A,E,W=legrest(k)
        # stocking bunches on the instep, with one turned slipper collar
        for i,(z,cx,cy,w,f,b,t) in enumerate([
            (.624,.185,.003,.145,.14,.13,.083),(.54,.194,-.02,.124,.111,.115,.177),
            (.415,.206,-.078,.118,.13,.123,.29),(.319,.213,-.128,.112,.111,.123,.375),
            (.277,.208,-.111,.11,.117,.117,.448),(.235,.201,-.067,.104,.115,.105,.512),
            (.193,.198,-.023,.087,.094,.089,.593),(.168,.199,.004,.088,.094,.084,.636),
            (.146,.197,.015,.082,.087,.081,.676),(.119,.197,.019,.084,.101,.085,.72),
            (.122,.197,.021,.096,.126,.101,.754),(.105,.197,.02,.101,.245,.109,.831),
            (.069,.197,.019,.104,.291,.117,.906),(.029,.197,.018,.105,.294,.116,.956),
            (.0,.197,.019,.1,.28,.105,1)]):
            ring=[]
            for j in range(10):
                ang=(j-4)*pi/5
                dx,dy=cos(ang),sin(ang)
                if i<3:
                    ang=(j-[1,.5,.15][i])*pi/5;dx,dy=sin(ang),cos(ang)
                else:dx,dy=sin(j*pi/5),cos(j*pi/5)
                if i>=10:
                    dx=np.sign(dx)*abs(dx)**.72
                    dy=np.sign(dy)*abs(dy)**.68
                x=cx+w*dx*(1-.14*dy); y=cy+dy*(f if dy<0 else b);zz=z
                if i>=9:
                    x+=.151*(cy-y)
                    zz-=max(-dy,0)*[0,.005,.016,.013,.003,0][i-9]
                    if i==10:zz+=.004*(1+dy)
                if 3<=i<=6:zz+=dy*[.009,.017,.024,.011][i-3]
                if i==7:zz+=.006*dx*s
                if i==9:zz+=.009*max(0,dy)
                g=wt('hips',leg,[.1,.48,.86][i]) if i<=2 else wt(leg,shin,[0,0,.06,.52,.93,1][i]) if i<=5 else wt(shin,foot,[.63,.94,.99,1][i-6]) if i<10 else foot
                ring.append(m.pt(v(s*x,y,zz),g))
            m.strip('sock'+k,a,ring,0 if i==0 else pt,t)
            a=ring;pt=t
        m.face('sole'+k,a,[(.50-.495*cos(j*pi/5),.5+.495*sin(j*pi/5)) for j in range(10)])
        arm(m,T,k,idx)
    m.stats();return m
def arm(m,T,k,idx):
    s=S[k];n='arm'+k;f='fore'+k;g='hand'+k
    a,e,w,d=armrest(k)
    U=unit(e-a); F=unit(w-e);r=unit(np.cross(U,F))
    u=np.cross(r,U); t=np.cross(r,F)
    h=unit(Z-d*d[2]);y=unit(np.cross(d,h))*s
    old=[T[i][idx(j)] for i,j in [(7,4),(7,3),(8,3),(9,3),(9,4),(9,5),(8,5),(7,5)]]
    pt=0
    # tucks at the cuff and sharp sleeve, then the soft inner elbow dart
    for i,(along,width,uv) in enumerate([
        (.034,.083,.071),(.109,.072,.16),(.222,.065,.26),(.30,.057,.336),
        (.327,.073,.363),(.36,.064,.411),(.378,.041,.432),(.46,.035,.505),
        (.493,.041,.54),(.531,.041,.587),(.614,.047,.674),(.718,.039,.793),
        (.856,.028,.922),(.947,.031,1)]):
        ring=[]
        for j in range(8):
            theta=pi*j/4
            cu,cr=(-sin(theta),cos(theta)) if s>0 else (cos(theta),-sin(theta))
            offset=width*(1+.08*sin(theta*3+i*.9) if i<6 else 1)
            if i<8:
                l=along
                p=a+U*l+offset*(cu*u+cr*r)
                if i==5:p+=U*(.01*(cr*s-1))
                if s>0:p-=[0,.002,.009,.026,.036,.038,.036,.041][i]*u
                if s>0 and i in (5,6,7):p-=U*max(cu,0)*[.0,.0,.025][i-5]
                if i in (0,1):
                    v0=m.V[old[j]]
                    p=mix(v0,p,.57 if i==0 else .92)
                    if i==0:p+=X*s*(.045 if j in (6,7) else .027)+Z*.022
                weight=wt('chest',n,[.67,.96][i]) if i<2 else n
            elif i==8:
                p=e+width*cr*r+unit(F-U)*cu*(.078 if s>0 else .043)
                weight=wt(n,f,.5)
            else:
                l=along-.493
                # roll into the plane of the palm
                norm=cu*t+cr*r
                roll= -s*(h*cos(theta)+y*sin(theta))
                norm=unit(mix(norm,roll,[0,0,.3,.75,1][i-9]))
                p=e+F*l+offset*norm
                if s>0:p+=F*max(cu,0)*(.027 if i==9 else 0)-t*[.042,.033,.022,.008,0][i-9]
                weight=f if i!=13 else wt(f,g,.65)
            ring.append(m.pt(p,weight))
        m.strip('arm'+k,old,ring,pt,uv)
        pt=uv;old=ring
    if s>0:old=old[4:]+old[:4]
    # palm in dorsal rows. Each phalanx shares its root with the next.
    def p(l,b,c):return m.pt(w+d*l+h*b+y*c,g)
    palm='palm'+k
    for i,length in enumerate([.031,.073]):
        row=[p(length,q*([.043,.048][i]),b*[.024,.021][i]) for q,b in [(1,-.61),(.59,.86),(0,1),(-.68,.83),(-1,0),(-.65,-.85),(0,-1),(.59,-.93)]]
        m.strip(palm,old,row,0 if i==0 else .295,.295 if i==0 else .67,skip=[0] if i else [])
        if i:thumb=[old[0],old[1],row[1],row[0]]
        old=row
    distal=[p(.102-.012*(i/4)**2,.048-.024*i,b*.013-.003) for b in [1,-1] for i in (range(5) if b==1 else reversed(range(5)))]
    js=[0,1,2,3,4,4,5,6,7,8,0]
    for i in range(10):
        c=[old[js[i]%8],old[js[i+1]%8],distal[(i+1)%10],distal[i]]
        uv=[(js[i]/8,.67),(js[i+1]/8,.67),((i+1)/10,1),(i/10,1)]
        if i==9:uv[1]=(1,.67)
        m.face(palm,c[1:] if c[0]==c[1] else c,uv[1:] if c[0]==c[1] else uv)
    for j in range(5):
        a=thumb if j==4 else [distal[j],distal[j+1],distal[8-j],distal[9-j]]
        chart=k+str(j)
        t=0
        for i,(frac,wid,tt) in enumerate([(.28,.0108,.25),(.63,.0102,.55),(.845,.0095,.701),(1,.007,.779)]):
            if j==4:
                mid=.042+.077*frac;up=.052+.052*frac;depth=.002+.013*frac
                row=[p(mid+wid*b*1.31,up-wid*b*.68,depth+wid*a1*1.05) for b,a1 in [(-1,-1),(-1,1),(1,1),(1,-1)]]
            else:
                mid=.102-.012*(j/4)**2+frac*[.1,.11,.102,.099][j]
                up=(1.5-j)*(.024+.012*frac)+(.003*i if j==0 else 0)
                depth=-.003-.016*frac**1.6-.005*sin(4*frac)+(.007 if j==0 else 0)*frac
                row=[p(mid,up+b*wid,depth+c*wid) for b,c in [(1,1),(-1,1),(-1,-1),(1,-1)]]
            m.strip(chart,a,row,t,tt)
            a=row;t=tt
        m.quad(chart,a,.22,.918,.78,1)
