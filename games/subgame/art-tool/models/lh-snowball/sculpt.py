"""Cross sections and welded surface patches in metres, in Blender space."""
import numpy as np
from math import tau,pi,cos,sin,sqrt,exp
def sp(x,p):return np.sign(x)*abs(x)**p
def mixweights(a,b,t):
    return {k:w for k,w in ((a,1-t),(b,t)) if w>0}
def unit(v):return np.array(v)/np.linalg.norm(v)
class Form:
    def __init__(self):
        self.xyz=[]; self.skin=[]; self.faces=[]; self.chart={}
    def vert(self,p,w):
        self.xyz.append(np.array(p,float))
        self.skin.append({w:1} if type(w)==str else w)
        return len(self.xyz)-1
    def strip(self,label,rect,rows,vs=None,holes=(),us=None):
        # rings, with optional start/end poles. Texture seams have split UVs only.
        self.chart[label]=rect
        n=max(len(r) for r in rows)
        if vs is None: vs=np.linspace(0,1,len(rows))
        if us is None: us=np.linspace(0,1,n+1)
        for j,(a,b) in enumerate(zip(rows,rows[1:])):
            for i in range(n):
                if any(l<=i<r and bot<=j<top for l,bot,r,top in holes):continue
                u,v=us[i],us[i+1]; y,z=vs[j:j+2]
                f=[(a[0],(.5*(u+v),y))] if len(a)==1 else [(a[i],(u,y)),(a[(i+1)%n],(v,y))]
                f+= [(b[0],(.5*(u+v),z))] if len(b)==1 else [(b[(i+1)%n],(v,z)),(b[i],(u,z))]
                if len(f)>3 and len({k for k,u in f})<4:
                    f=[pair for t,pair in enumerate(f) if pair[0] not in [k for k,uv in f[:t]]]
                if len(f)==3:self.faces.append((label,f))
                else:
                    # Short diagonal on twisted quads
                    def diag(t):return np.linalg.norm(self.xyz[f[t][0]]-self.xyz[f[t+2][0]])
                    if diag(0)>diag(1):f=f[1:]+f[:1]
                    self.faces.extend([(label,[f[0],f[1],f[2]]),(label,[f[2],f[3],f[0]])])
    def clean(self):
        # Long profiles run horizontally on the atlas.
        self.faces=[(k,[(i,(v,1-u)) for i,(u,v) in f] if (k.startswith(('ski','bark')) or k=='bar') else f) for k,f in self.faces]
        used=sorted(set(i for name,f in self.faces for i,uv in f))
        remap={k:i for i,k in enumerate(used)}
        self.xyz=np.array([self.xyz[k] for k in used]);self.skin=[self.skin[k] for k in used]
        self.faces=[(name,[(remap[k],u) for k,u in f]) for name,f in self.faces]
def rim(rows,hole,shift=0):
    l,b,r,t=hole
    ix=[(i,b) for i in range(l,r)]+[(r,j) for j in range(b,t)]+[(i,t) for i in range(r,l,-1)]+[(l,j) for j in range(t,b,-1)]
    return [rows[j][i%len(rows[j])] for i,j in ix[shift:]+ix[:shift]]
def rider():
    m=Form(); V=m.vert
    # Snowball across scarf, emerging cheeks, domed crown with a slight tilt
    ball=[(.423,.413,.614),(.469,.456,.638),(.5,.485,.669),(.528,.51,.722),
          (.548,.533,.78),(.553,.545,.864),(.542,.534,.949),(.514,.507,1.025),
          (.462,.464,1.101),(.39,.396,1.162),(.30,.305,1.201),(.186,.191,1.224),(.091,.09,1.233)]
    N=32
    rows=[]
    for j,(w,d,z) in enumerate(ball):
        row=[]
        for i in range(N):
            a=(i/N-.5)*tau
            a-=.165*sin(a)
            if i in [8,24]:a=(i-16)*tau/N
            elif 5<=abs(i-16)<=11:a=(i-16)*tau/N-.035*sin(a)
            # preserve smooth progression at arm sockets
            if j<=1:a=(i/N-.5)*tau
            x=w*sin(a);y=-d*cos(a)
            h=z+min(1,max(0,(z-.933)/.23))*(-x*.18-y*.058)
            h+=.0045*sin(3*a+.45)*sin(j*.28)
            if y<0:
                y-=.035*exp(-((abs(x)-.323)/.147)**2-((z-.857)/.14)**2)
                y+=.014*exp(-((abs(x)-.195)/.12)**2-((z-1.008)/.086)**2)
            row.append(V((x,y,h),'head'))
        rows.append(row)
    rows+=[[V((0,0,1.236),'head')]]
    sockets=[(7,2,9,4),(23,2,25,4)]
    nose=(15,4,17,6)
    m.strip('face',(0,0,1024,284),rows,[0,.047,.091,.155,.235,.327,.416,.498,.596,.697,.786,.881,.952,1],sockets+[nose])
    # Carrot grows directly out of a dimple. 
    carrot=[rim(rows,nose,1)]
    for i,k in enumerate(carrot[0]):
        a=i*tau/8
        m.xyz[k]=np.array([.098*sin(a),-.531-.006*cos(a),.862-.094*cos(a)])
    for y,z,r,dx in [(-.558,.862,.101,0),(-.583,.862,.103,0),(-.641,.869,.089,.004),
                     (-.673,.873,.076,.005),(-.727,.879,.073,.004),(-.774,.883,.052,.005),
                     (-.822,.892,.048,.011),(-.867,.902,.032,.018),(-.93,.923,.021,.028),(-.96,.939,.012,.035)]:
        carrot.append([V((r*sin(a)+dx,y-.12*r*cos(a),z-r*cos(a)),'head') for a in np.arange(8)*tau/8])
    carrot.append([V((.04,-.968,.946),'head')])
    m.strip('carrot',(884,284,140,148),carrot,[0,.076,.13,.263,.333,.46,.568,.674,.779,.91,.97,1])
    # Wound scarf. Start at underside, finish against snow. Shift seam away from tail.
    scarf=[[V((0,0,.381),mixweights('sled','head',.45))]]
    for j,(rad,z) in enumerate([(.293,.406),(.45,.431),(.526,.457),(.552,.503),(.545,.568),(.509,.603),(.464,.604)]):
        row=[]
        for i in range(N):
            a=(i+8)*tau/N
            h=z+(.53 if j>=5 else min(1,j/4))*(.018*sin(2*a+.9)+.009*sin(3*a))
            r=rad+(.005+min(.005,j*.002))*cos(12*a+j*.43)+.008*sin(3*a+1)
            row.append(V((r*sin(a),-r*cos(a)*.983,h),mixweights('sled','head',[.46,.58,.76,.92,1,1,1][j])))
        scarf.append(row)
    scarf.append(rows[0][24:]+rows[0][:24])
    tailhole=(5,2,7,6)
    m.strip('wrap',(0,588,790,151),scarf,[0,.104,.205,.33,.504,.685,.817,.914,1],[tailhole])
    tail(m,rim(scarf,tailhole,1))
    for side,sock in zip((-1,1),sockets):
        # Ring runs from local lower edge towards the back on both branches
        r=rim(rows,sock,1)
        if side<0:r=[r[0]]+r[:0:-1]
        arm(m,side,r)
    bowler(m)
    m.clean()
    return m
def arm(m,side,r):
    s='R' if side>0 else 'L'
    def V(p,w):return m.vert(np.array(p)*[side,1,1],w)
    A,F='arm'+s,'fore'+s
    def W(a,f):
        return {k:v for k,v in (('head',1-a-f),(A,a),(F,f)) if v>1e-5}
    for i,k in enumerate(r):
        t=i*tau/8
        m.xyz[k]=np.array([side*(.531+.018*cos(t+pi)-.006*sin(t)**2),.061*sin(t)-.004,.72-.061*cos(t)])
    twig=[r]
    for x,y,z,r,ang,a,f in [
        (.592,-.004,.726,.052,.35,.06,0),(.634,-.011,.743,.045,.36,.15,0),(.699,-.029,.765,.037,.39,.25,0),
        (.79,-.025,.816,.036,.43,.36,.03),(.843,-.038,.83,.045,.62,.25,.18),(.878,-.043,.857,.04,.77,.127,.262),
        (.926,-.055,.919,.031,.82,.04,.345),(.976,-.068,.97,.034,.82,0,.348)]:
        twig.append([V((x-r*cos(t)*-sin(ang),y+r*sin(t),z-r*cos(t)*cos(ang)),W(a,f)) for t in np.arange(8)*tau/8])
    x0=744+(0 if side<0 else 140)
    m.strip('bark'+s,(x0,937,140,87),twig,[0,.085,.159,.37,.57,.67,.745,.903,1])
    # Thumbs are grown from the inner arc of the palm.
    base=np.array([.976,-.068,.97]); T=unit([.675,-.15,.728]); U=unit(np.cross(T,[0,1,0])); B=np.cross(U,T)
    def vert(t,u,b):
        return V(base+t*T+u*U+b*B,W(0,.348))
    gl=[twig[-1]]
    for j,(t,w,d,ofs) in enumerate([(.004,.094,.089,0),(.021,.112,.102,0),(.068,.118,.105,.005),(.087,.103,.095,.004),
                              (.096,.09,.076,0),(.125,.115,.088,-.006),(.187,.126,.098,-.008),(.238,.126,.098,-.008),
                              (.292,.11,.088,-.003),(.337,.077,.066,0),(.357,.042,.038,.004)]):
        gl.append([vert(t+(.006*cos(q*3+.7) if j<5 else .003*sin(q)),-w*sp(cos(q),.83)+ofs,d*sp(sin(q),.86)) for q in np.arange(8)*tau/8])
    gl.append([vert(.365,.008,0)])
    hole=(3,6,5,8)
    m.strip('mitten'+s,(x0,739,140,198),gl,[0,.095,.139,.225,.275,.325,.401,.545,.669,.796,.898,.963,1],[hole])
    thumb=[rim(gl,hole,1)]
    for j,k in enumerate(thumb[0]):
        q=j*tau/8
        m.xyz[k]=(base+(.182-.054*cos(q))*T+(.113-.024*sin(q)**2)*U-.063*sin(q)*B)*[side,1,1]
    for t,u,rt,rb in [(.186,.151,.048,.053),(.211,.175,.047,.048),(.24,.187,.038,.04),(.258,.19,.024,.027)]:
        thumb.append([vert(t-rt*.82*cos(q),u+rt*.56*cos(q),-rb*sin(q)-.007) for q in np.arange(8)*tau/8])
    thumb.append([vert(.269,.186,0)])
    m.strip('thumb'+s,(x0+140 if side<0 else 954,432,70,92),thumb,[0,.27,.537,.748,.9,1])
def tail(m,r):
    # Flat, twisted cloth profiles. Narrow dimension of the root aligns with the wrap.
    rows=[r]
    for j,(x,y,z,w,d,tw,a,b) in enumerate([
        (.232,.561,.566,.104,.061,.23,.31,0),(.264,.621,.621,.122,.05,.46,.73,0),
        (.283,.68,.667,.13,.046,.65,.92,0),(.315,.745,.686,.14,.043,.73,.82,.13),
        (.341,.846,.682,.146,.042,.88,.48,.5),(.357,.932,.648,.15,.041,.98,.1,.88),
        (.38,1.024,.622,.158,.043,1.03,0,.98),(.425,1.105,.623,.164,.043,1.14,0,1),
        (.485,1.17,.642,.17,.043,1.24,0,1),(.525,1.208,.661,.174,.041,1.30,0,1),
        (.593,1.264,.675,.181,.03,1.29,0,1)]):
        # u increases towards -x at rear, v rises
        W={k:v for k,v in [('head',1-a-b),('tail1',a),('tail2',b)] if v>1.e-5}
        row=[]
        for i in range(12):
            q=i*tau/12
            # progressively roll the broad axis from horizontal to near-vertical
            u=sp(sin(q),.76)*w; v=-sp(cos(q),.45)*d
            if j==0:u=sin(q)*.099;v=-cos(q)*.070
            if j>=9: v+=.016*sin(2.6*pi*u/w+.3)
            X=-u*cos(tw)+v*sin(tw)
            Y=-X*[.16,.16,.16,.16,.16,.19,.34,.52,.66,.74,.84][j]
            if j==10:Y+=.012*cos(3*pi*u/w)
            row.append(m.vert((x+X,y+Y,z+u*sin(tw)+v*cos(tw)),W))
        rows.append(row)
    r=rows[-1]
    tip={3:r[3],-3:r[9]}
    for i in range(-2,3):
        p=(m.xyz[r[i]]+m.xyz[r[6-i]])*.5+[.009,.014,.002]
        tip[i]=m.vert(p,'tail2')
    rows.append([tip[j] for j in (0,1,2,3,2,1,0,-1,-2,-3,-2,-1)])
    m.strip('tail',(790,588,234,151),rows,[0,.092,.158,.234,.334,.45,.545,.648,.739,.82,.878,.969,1])
def bowler(m):
    N=32
    # Axial tilt, rolled and lifted edge with lower shadow lip, satin band, domed felt and snow.
    rows=[]
    def point(x,y,z):
        return (x+.19*z,y+.025+.104*z,1.249+z-.181*x-.062*y)
    rows.append([m.vert(point(0,0,.009),'hat')])
    profile=[(.331,-.014),(.475,-.039),(.583,-.026),(.62,.004),(.624,.055),(.596,.081),(.54,.07),
             (.452,.043),(.414,.05),(.425,.073),(.427,.214),(.413,.232),(.437,.285),
             (.451,.398),(.43,.513),(.371,.615),(.3,.683),(.205,.725),(.09,.74)]
    for j,(radius,z) in enumerate(profile):
        row=[]
        for i in range(N):
            t=tau*(i/N-.5)
            up=.09*sin(t)**2+.016*sin(3*t+1.1)+.02*max(cos(t),0)
            r=radius; h=z
            if j<=8:h+=up*[0,.27,.82,1,1,.97,.72,.21,.11][j]
            if j in range(9,13): h+=.009*sin(t*2+.55)
            if j>=15:
                # sculpt a scalloped snow cap into the crown profile
                drop=.016*sin(t*5+.45)+.014*sin(8*t)+.042*max(cos(7*t+.6),0)**4
                if j==15:h-=.54*drop;r+=.36*drop
                if j==16:h-=drop;r+=1.17*drop
                if j==17:h-=drop*.35;r+=.68*drop
            x=r*sin(t); y=-r*cos(t)*.965
            row.append(m.vert(point(x,y,h),'hat'))
        rows.append(row)
    rows.append([m.vert(point(0,0,.743),'hat')])
    top=max(m.xyz[i][2] for r in rows for i in r)
    for r in rows:
        for i in r:
            p=m.xyz[i];p[2]+=(2.01036754-top)*max(0,(p[2]-1.6)/(top-1.6))
    m.strip('felt',(0,284,884,304),rows,[0,.046,.091,.145,.17,.197,.229,.259,.301,.326,.349,.462,.482,.53,.617,.715,.805,.877,.94,.984,1])
def sled():
    m=Form()
    def V(p): return m.vert(p,'sled')
    # A contiguous, bevelled deck with four mortises
    deck=[]
    outline=[(-.49,.32),(-.472,.305),(-.448,.305),(-.33,.305),(.33,.305),(.448,.305),(.472,.305),(.49,.32),(.49,.357),(.47,.375),(-.47,.375),(-.49,.357)]
    for y,sc,h in [(-.77,.953,.67),(-.741,1,1),(-.596,1,1),(-.461,1,1),(.451,1,1),(.586,1,1),(.8,1,1),(.83,.953,.67)]:
        deck.append([V((x*sc,y,.34+(z-.34)*h)) for x,z in outline])
    deckholes=[(i,k,i+1,k+1) for i in [2,4] for k in [2,4]]
    m.strip('deck',(470,739,274,245),deck,[0,.024,.122,.204,.774,.859,.976,1],deckholes,
            [0,.017,.029,.071,.281,.323,.335,.352,.39,.413,.936,.966,1])
    # End-grain boards. Quads across the depth avoid long fans on the bevel.
    for slot,ids in enumerate([deck[0],deck[-1]]):
        key='endgrain'+str(slot)
        m.chart[key]=(470,984+20*slot,274,20)
        for tri in [(0,1,10),(1,2,10),(2,3,10),(3,4,10),(10,4,9),(9,4,5),
                    (9,5,6),(9,6,7),(9,7,8),(10,11,0)]:
            m.faces.append((key,[(ids[i],((outline[i][0]+.49)/.98,(outline[i][1]-.305)/.07)) for i in tri]))
    # Runner centreline with rounded rear, ski bed, and returning scroll
    path=[(.91,.047,.024),(.884,.059,.052),(.77,.061,.061),(.67,.061,.061),(.51,.061,.061),
          (-.523,.061,.061),(-.679,.061,.061),(-.798,.071,.064),(-.924,.111,.069),(-1.013,.199,.07),
          (-1.029,.314,.069),(-1.005,.452,.065),(-.95,.516,.064),(-.875,.531,.063),(-.806,.49,.056),(-.796,.441,.042),(-.831,.41,.026)]
    sec=[(-1,-.73),(-.72,-1),(.72,-1),(1,-.73),(1,.73),(.72,1),(-.72,1),(-1,.73)]
    langs=np.linalg.norm(np.diff(np.array(path)[:,:2],axis=0),axis=1).cumsum()
    handles=[]
    for l,side in enumerate([-1,1]):
        ski=[]
        for i,(y,z,r) in enumerate(path):
            yz=unit(np.subtract(path[min(i+1,len(path)-1)][:2],path[max(i-1,0)][:2]))
            ski.append([V((side*(.438+dx*(.045 if i==0 else .055)),y+yz[1]*dy*r,z-yz[0]*dy*r)) for dx,dy in sec])
        # The 1st and last sections close on rounded tips.
        handlehole=(7,11,8,12)
        pegholes=[(5,5,6,6),(5,3,6,4)]
        m.strip('ski'+str(l),(0,739+l*86,470,86),[[V((side*.438,.92,.047))]]+ski+[[V((side*.438,-.859,.409))]],
                [0,.018]+list(.018+.966*langs/langs[-1])+[1],[(a,b+1,c,d+1) for a,b,c,d in pegholes+[handlehole,(3,11,4,12)]],
                [0,.067,.247,.314,.5,.567,.747,.814,1])
        handles.append(rim(ski,handlehole))
        outer=rim(ski,(3,11,4,12))
        stud=[outer]
        for x,scale in [(.523,1.05),(.557,.768)]:
            stud.append([V((side*x,-.98+cos(3.3+t*pi/2)*.072*scale,.512+sin(3.3+t*pi/2)*.071*scale)) for t in range(4)])
        stud.append([V((.57*side,-.98,.516))])
        m.strip('finial'+str(l),(884+70*l,524,70,30),stud)
        for j,hole in enumerate(pegholes):
            # Match corresponding corners by X and Y
            bot=rim(ski,hole)
            top=rim(deck,deckholes[l*2+j])
            top=[top[i] for i in ([3,2,1,0] if side<0 else [2,3,0,1])]
            mid=[V(m.xyz[i]*.76+m.xyz[k]*.24) for i,k in zip(bot,top)]
            m.strip('peg'+str(l*2+j),(117*(l*2+j),911,117,113),[bot,mid,top],[0,.24,1])
    bar=[handles[0]]
    for x in [-.334,.334]:
        bar.append([V((x,-.98+(m.xyz[i][1]+.98)*.74,.52+(m.xyz[i][2]-.485)*.74)) for i in handles[0]])
    m.strip('bar',(884,554,140,34),bar+[handles[1]],[0,.09,.91,1])
    m.clean()
    return m
