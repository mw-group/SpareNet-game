"""Frame score for the Household. All positions are in the stage frame, metres, Z up.
The cabin is a rigid tray. Six ankle targets, six knee poles and the hands are solved
after the tray has moved. Detached pieces have their own clocks.
"""
from conducting import *
from tailoring import contain
from ledger import duration,travel
from mathutils import Quaternion
extras={'lurch':[16.5,31.5,37.5],'kick':[24.6,31.5],'kick2':[22.2,28.5],'grab':[13.5,43.8],'sit':[49.2]}
for clip,intervals in dict(notice=[(1,22,2)],lurch=[(31,52,4)],kick=[(25,33,3)],kick2=[(22,30,3)],
        sit=[(44,51,4)],catch=[(0,16,4),(44,60,3)],open=[(8,23,3),(56,70,3)],collapse=[(45,67,2)]).items():
    for left,right,sub in intervals:
        extras.setdefault(clip,[]).extend([round(i/sub,4) for i in range(left*sub,right*sub)])
for clip in ('limp1','limp2','limp1-idle','limp2-idle'):
    d=duration[clip]
    extras[clip]=[.125,d-.125]
for clip,intervals in [('killed',[(17,24),(32,36)]),('limp1',[(15,19),(45,49)]),('limp2',[(15,19),(45,49)])]:
    for a,b in intervals:extras.setdefault(clip,[]).extend(i*.25 for i in range(a*4,b*4))
fallen=('open',78)
bookends={'notice':('count','idle'),'kick2':(('kick',33),'idle'),'grab-hold':(('grab',43.8),('grab',75)),
          'open':('idle',None),'rise':(fallen,'idle'),'killed':(fallen,fallen),'collapse':(fallen,None)}
rest=pose('idle',0)
waiting=pose('count',0)
def curve(t,*p):return keys(t,list(zip(p[::2],p[1::2])))
def seq(t,*p):return keys(t,[(row[0],V(*row[1:])) for row in p])
def step(t,a,b):return sm((t-a)/(b-a))
def flight(t,a,b,h):
    u=np.clip((t-a)/(b-a),0,1)
    return h*16*(u*(1-u))**2
def rotmix(a,b,t):
    return np.array(Matrix(a).to_quaternion().slerp(Matrix(b).to_quaternion(),float(sat(t))).to_matrix())
def mix(f,g,q):
    if q<=0:return f
    for n in bones:
        x,r=f.d[n];v,h=g.d[n]
        f.d[n]=(blend(x,v,q),rotmix(r,h,q))
        if n in f.scales or n in g.scales:
            f.scales[n]=blend(np.array(f.scales.get(n,(1,1,1))),np.array(g.scales.get(n,(1,1,1))),q)
    return f
def sill(p,r=0):
    pitch,roll=np.radians([p,r])
    return .089*cos(pitch)*cos(roll)+2.491*sin(pitch)*cos(roll)+.61*abs(sin(roll))+.002
def ik(f,n,ank,toe,coil=0,packed=0):
    H,K,A,s=feet[n];a,b,c=[n+k for k in 'abc']
    B,T=f.d['house']
    hip=B+T@(H-1.3*Z)
    fold=sm((.94-hip[2])/.75)
    # Aim the knee away from the binding even when the foot comes up beside it.
    d=ank-hip;L=np.linalg.norm(d);axis=unit(d)
    l1=np.linalg.norm(K-H);l2=np.linalg.norm(A-K)
    pole=T@unit(V(s,[-.48,.21,.53]['FMB'.index(n[3])],0))
    u=unit(pole-axis*(axis@pole))
    reach=min(l1+l2-.02,max(.38,L))
    along=(l1*l1-l2*l2+reach*reach)/(2*reach)
    bow=sqrt(max(.0001,l1*l1-along*along))
    # The bundles unroll when the posts are fully extended.
    bow=blend(bow,.115,sm((L-l1-l2+.02)/.42))
    k=hip+d*(.5+(along/reach-.5)*min(1,L/.5))+u*bow
    # In deep flexion the fabric folds out in a fan. The outside knee never inverts.
    roll=max(fold,sm((axis@pole-.32)/.47),coil*.92,sm((axis[2]+.72)/.68))
    radial=pole.copy();radial[2]=0;radial=unit(radial)
    q=blend(hip,ank,.53)+radial*(.50-.27*sm((L-.25)/1.25))
    q[2]=max(.186,(hip[2]+ank[2])*.5+.052)
    k=blend(k,q,roll)
    k[2]=max(.18,k[2])
    # Do not torque the knot as hard as the underlying hinge.
    r1=arc(T@(K-H),k-hip)@T
    r2=arc(T@(A-K),ank-k)@T
    ca=1-.56*fold
    cb=1-.55*fold
    r1=rotmix(r1,T,.16+.59*roll)
    r2=rotmix(r2,rz(f.heading),.11+.71*roll)
    if packed:
        hip=blend(hip,waiting.d[a][0],packed);k=blend(k,waiting.d[b][0],packed)
        r1=rotmix(r1,waiting.d[a][1],packed);r2=rotmix(r2,waiting.d[b][1],packed)
        ca=blend(ca,1,packed);cb=blend(cb,1,packed)
    dh,dk,ac,bc,cc=contain(n,B,T,H,K,A,hip,k,ank,r1,r2,toe,ca,cb)
    dh-=f.knee_relief if n=='legB1' else 0
    ca=blend(ac,ca,packed);cb=blend(bc,cb,packed);cc=blend(cc,1,packed)
    hip=hip+Z*dh*(1-packed);k=k+Z*dk*(1-packed)
    ank=ank+toe[:,2]*.157*(cc-1)
    f.scales[a]=(ca,)*3;f.scales[b]=(cb/ca,)*3;f.scales[c]=(1/cb,1/cb,cc/cb)
    # Cancel inherited scale for the two world-space targets.
    f.d[a]=(hip,r1)
    f.d[b]=(hip+(k-hip)/ca,r2)
    f.d[c]=(f.d[b][0]+(ank-k)/cb,toe)

class Stage:
    def __init__(self,name,t):
        self.name=name;self.t=t
        self.body=V(0,0,1.30,0,0,0) # X,Y,deck height,nod,list,heading
        self.shake=0;self.heave=0;self.slope=0;self.swing=0
        self.ridge=O;self.roofspin=0;self.roofnod=0
        self.flue=0;self.fluepitch=0;self.door=0;self.flop=0;self.droop=0
        self.swag=0;self.cross=0;self.fan=np.zeros(4)
        self.ankles={n:(A,I,0) for n,(H,K,A,s) in feet.items()}
        self.hide=0;self.packed=0;self.squeeze=1.;self.reach=None;self.shut=0
    def lift(self,n,pt,up=0,nod=0,turn=0,coil=0):
        # Rotate on a clear arc, leaving every corner of the caster off the ground.
        rot=rz(turn)@rx(nod)
        self.ankles[n]=(pt+Z*(up+abs(sin(math.radians(nod)))*.45),rot,coil)
    def solve(self):
        x,y,h,p,r,a=self.body
        T=rz(a)@ry(r)@rx(p)
        f=Pose();f.heading=a;f.planted=[]
        f.knee_relief=.039*flight(self.t,24,27.5,1) if self.name=='kick2' else 0
        f.set('house',V(x,y,h-1.30),T)
        for i,(k,s) in enumerate(zip('FBLR',[1,-1,1,-1])):
            th=(self.fan[i]+self.shake)*s
            f.set('wall'+k,delta=rx(th) if i<2 else ry(th))
        for k,s in [('L',1),('R',-1)]:
            f.set('roof'+k,self.ridge+Z*self.heave,rz(self.roofspin)@ry(self.swing)@rx(self.roofnod-s*self.slope))
        f.set('pipe',delta=ry(self.flue)@rx(self.fluepitch))
        f.set('door',delta=rz(-self.door)@rx(self.flop)@ry(self.droop))
        for k,side in [('L',-1),('R',1)]:
            # Shadow silhouettes behind the two gauze panels.
            base=0 if side<0 else .788042
            dx=blend(base,.43+side*.28,self.swag)+self.cross
            if self.name=='notice':
                dx+=self.swag*side*curve(self.t,2,-.28,6,-.28,12,.18,16,0)
            f.set('curtain'+k,V(dx,.097*(1-self.swag) if side>0 else 0,.036*self.cross),rz(-self.cross*8))
            f.scales['curtain'+k]=(.96+(6.4 if self.name=='notice' else 2.81)*self.swag,1,1)
        f.set('hands')
        for i in range(4):f.set('hand'+str(i+1))
        if self.reach:self.arms(f)
        if self.hide or self.reach:
            for j in range(4):
                key='hand'+str(j+1)
                v,r=f.d[key]
                # Fingers nest in the dark sleeve, outside the path through the door.
                tuck=bones[key][1]+V(1.50*(1 if j%2 else -1),-.17,.14*(1 if j<2 else -1))
                hide=self.hide
                if self.name=='grab':
                    end=[66,72,69,75][j]
                    hide=max(hide,step(self.t,end-4,end)*(1-step(self.t,79,84)))
                if self.name=='grab-hold':hide=step(self.t,31+j,33+j)
                f.d[key]=(blend(v,f.d['house'][0]+T@(tuck-1.3*Z),hide),r)
                f.scales[key]=(1-.963*hide,)*3
        for n,(pt,toe,coil) in self.ankles.items():
            ik(f,n,pt,toe,coil,self.packed)
            if abs(pt[2]-.157)<1e-6:f.planted.append(n)
        if self.squeeze<1:
            # The table has no joint: compact the whole folded wreck vertically, last.
            f.scales['house']=(1,self.squeeze,1)
        return f
    def arms(self,f):
        center,T=f.d['house']
        for i,(reach,gather,depth,pat) in enumerate(self.reach):
            k='hand'+str(i+1);side=1 if i%2 else -1;row=1 if i<2 else -1
            H=bones[k][1]
            # Set the finger pads in world space, then rotate the wrists around them.
            y=-depth+(.06 if i in (0,3) else 0)
            target=V(side*(.55-.336*gather),y,1.344+row*(.39-.224*gather)+pat)
            r=rz(side*(14-33*gather))@rx(row*(12+13*gather)+pat*48)@ry(side*row*(16+42*gather))
            v=target-r@V(-side*.025,-1.658,-row*.064)
            P,R=f.d[k]
            f.d[k]=blend(P,v,reach),rotmix(R,r,reach)

def notice(s,t):
    s.body=seq(t,(0,0,0,.401,0,0,0),(5,0,.02,.488,-.8,0,-1),(13,-.056,.076,.608,-4,1,-3),
               (24,-.081,.119,1.194,-9,1.6,-6),(31,.043,.048,1.51,-3,-1.6,-4),(38,.022,-.042,1.241,1.3,1.2,2),
               (44,-.015,0,1.337,-.6,-.41,-.8),(54,0,0,1.30,0,0,0))
    s.swag=curve(t,0,0,3,1,7,1,14,.05,20,.15,35,0)
    s.cross=curve(t,0,0,4,.21,7,.0,15,-.053,23,.024,31,0)
    s.heave=curve(t,21,0,28,.024,34,.154,37,.013,40,.108,43,0,46,.046,50,0)
    s.slope=curve(t,21,0,31,1,35,4,38,-.41,42,2.5,47,-.5,52,0)
    s.swing=curve(t,28,0,32,1,36,-2.9,40,2.4,44,-1.35,49,.56,55,0)
    s.flue=curve(t,15,0,25,7,32,-11,37,16,42,-11,47,6,51,-3,58,0)
    s.door=curve(t,27,0,34,4,37,0,40,1.6,45,0)
    for n,(H,K,A,side) in feet.items():
        a=11+'FMB'.index(n[3])*4+(side>0)
        q=step(t,a,a+12)
        s.lift(n,blend(waiting.d[n+'c'][0],A,q),flight(t,a,a+12,.164),flight(t,a,a+12,6))
    s.packed=1-step(t,0,1)

def lurch(s,t):
    s.body=seq(t,(0,0,0,1.30,0,0,0),(4,.067,-.07,1.19,1.8,2,2),(12,-.256,.51,1.77,-25,-6,-9),
          (16.5,-.41,.76,2.078,-33,-8,-21),(30,-.46,.82,2.124,-35,-8.7,-22),
          (34,-.37,.68,2.08,-31,-7.6,-19),(38,-.19,.31,1.97,-22,-4,-9),
          (39,-.147,.244,1.90,-19,-3,-5),(43,.112,-.38,1.225,14,1,2),(47,.092,-.29,1.302,14.2,1,2),
          (51,.066,-.365,1.212,14.4,1.4,1.2),(56,.074,-.314,1.29,13.8,.8,1),
          (68,.056,-.252,1.26,12.3,1,1),(77,-.04,-.06,1.32,6,-2,-2),
          (85,.017,.03,1.36,-1.5,.46,.5),(93,0,0,1.30,0,0,0))
    s.slope=curve(t,2,0,12,2.4,20,.1,32,.3,42,2,45,6,50,0,54,3,61,.1,74,0)
    s.roofnod=curve(t,3,0,12,2,19,-.5,27,.1,37,-2,42,-8,46,6,50,-3,54,2,59,-.5,65,0)
    s.heave=curve(t,9,0,16,.08,23,.012,36,.012,43,.245,47,.061,52,.135,58,0)
    s.fluepitch=curve(t,5,0,15,16,22,-5,30,-2,42,-22,48,32,54,-16,61,10,71,-4,78,1,92,0)
    s.flue=curve(t,7,0,16,11,25,2,40,5,48,-14,55,9,62,-4,75,0)
    s.door=curve(t,37,0,46,12,49,0,52,6,57,0)
    s.cross=curve(t,5,0,16,.12,30,.1,43,-.14,52,.08,60,0)
    x,y,h,p,r,a=s.body;T=rz(a)@ry(r)@rx(p)
    for n,(H,K,A,d) in feet.items():
        j='FMB'.index(n[3]);k=int(d==1)
        # Successive contacts are specified as landing times and fixed stage marks.
        def planted(at,off):return A+off+Y*(travel('lurch',t)-travel('lurch',at))
        if j<2:
            up=6+j*5+k
            lift=step(t,up,16.5)
            hang=V(x,y,h)+T@(A-Z*1.30+V(-.12*d,-.44+.26*j,.22-.11*j))
            hold=blend(A,hang,lift)
            landing=[39+k,36+k][j]
            stop=[43+k,40+k][j]
            goal=[50+k,46+k][j]
            first=V((.25-j*.14)*d,-.75,.0)
            last=V(.35*d,-.56+.21*j,.0)
            if t<=31.5:
                s.lift(n,hold,flight(t,up,16.5,.21),lift*(13-6*j),lift*a)
                continue
            if t<landing:
                frozen=V(-.46,.82,2.124)+rz(-22)@ry(-8.7)@rx(-35)@(A-Z*1.30+V(-.12*d,-.44+.26*j,.22-.11*j))
                pt=blend(frozen,A+first,step(t,31.5,landing))
                s.lift(n,pt,flight(t,31.5,landing,.33),blend(13-6*j,0,step(t,31.5,landing)))
                continue
        else:
            landing=0;stop=33+k;goal=41+k
            first=O;last=V(.11*d,-.68,0)
        if t<=stop:s.lift(n,planted(landing,first))
        elif t<goal:
            q=step(t,stop,goal)
            s.lift(n,blend(planted(landing,first),planted(goal,last),q),flight(t,stop,goal,.39),flight(t,stop,goal,12))
        elif j==2 and t>goal+3:
            start=goal+3;end=49+k
            q=step(t,start,end)
            s.lift(n,blend(planted(goal,last),A+V(.27*d,.27,0),q),flight(t,start,end,.34),flight(t,start,end,9))
        else:s.lift(n,planted(goal,last))
        home=68+[6,2,0][j]+4*((j+k)%2)
        if t>home:
            pt=s.ankles[n][0]
            s.lift(n,blend(pt,A,step(t,home,home+10)),flight(t,home,home+10,.16),flight(t,home,home+10,5))

def kick(s,t,second):
    sign=-1 if second else 1
    start=9 if second else 12; end=22.2 if second else 24.6
    land=28 if second else 31
    # Positive bank lowers the house's own left shoulder (+X).
    s.body=seq(t,(0,0,0,1.3,0,0,0),(start*.43,.23*sign,.043,1.305,-2,9*sign,2*sign),
          (start,.59*sign,.09,1.492,-3,22*sign,5*sign),(end,.634*sign,.073,1.521,-3.4,23.5*sign,5.5*sign),
          (land-4,.53*sign,.05,1.46,-2,20*sign,4*sign),(land,-.363*sign,-.092,1.038,1.6,-7*sign,-2*sign),
          (land+2,-.46*sign,-.108,1.025,1.9,-8.2*sign,-3*sign),
          (land+6,-.347*sign,-.063,1.18,.2,-5.5*sign,-1*sign),
          (land+12,-.34*sign,-.04,1.146,1.3,-5*sign,-1*sign),(land+19,.056*sign,.02,1.34,-.6,1.3*sign,0),
          (land+23,0,0,1.30,0,0,0))
    if second and t>=38:
        s.body=seq(t,(38,.349,-.046,1.15,1,5.4,1),(45,-.26,.02,1.346,-1,-7.4,-2),
                    (53,.157,-.03,1.206,.72,3.8,1.3),(60,-.063,0,1.33,-.2,-1.5,0),(66,0,0,1.30,0,0,0))
    s.swing=sign*curve(t,1,0,start-2,-2,start+4,.5,end,.1,land,5,land+4,-3,land+8,1,land+15,0)
    s.heave=curve(t,2,0,start-.5,.068,start+3,.022,end,.02,land,.201,land+4,.032,land+8,.067,land+13,0)
    s.slope=curve(t,end,0,land+2,4,land+6,0,land+9,1.25,land+15,0)
    s.flue=sign*curve(t,1,0,start-1,-14,start+4,3,end,2,land+1,23,land+6,-17,land+12,7,land+17,-4,land+23,0)
    if second:s.flue+=curve(t,39,0,47,13,55,-8,62,3,66,0)
    s.cross=sign*curve(t,0,0,start,-.11,end,-.10,land+3,.15,land+10,-.03,land+20,0)
    s.door=curve(t,land-1,0,land+2,7,land+5,0,land+7,2,land+11,0)
    for n,(H,K,A,d) in feet.items():
        if d*sign>0:continue
        j='FMB'.index(n[3]);up=2+.81*j
        q=step(t,up,start)
        high=V(d*[1.49,1.93,1.32][j],A[1]+[-.32,.09,.27][j],1.286+.076*j)
        mark=V(3.4*d,A[1]+[-.25,0,.24][j],.157)
        if t<land:
            down=step(t,land-4.8,land)
            pt=blend(blend(A,high,q),mark,down)
            s.lift(n,pt,flight(t,up,start,.122)+flight(t,land-5,land,.135),
                   (14-3*j)*q*(1-down),d*(18-j*12)*q*(1-down),q*(1-down))
        else:
            a=land+9+1.22*j;b=land+19+1.13*j
            s.lift(n,blend(mark,A,step(t,a,b)),flight(t,a,b,.23),flight(t,a,b,8))

def grab(s,t,hold):
    tt=t;t=43.8+(75-43.8)*step(t,26,36) if hold else t
    s.body=seq(t,(0,0,0,1.30,0,0,0),(5,0,.056,1.297,-1,0,0),(12,.045,-.09,1.036,8.1,.34,0),
          (16,.015,-.156,.967,9.45,-.33,-.56),(18,0,-.13,.998,9,0,0),(36,0,-.156,.963,9.6,0,0),
          (38,0,-.097,1.026,8,0,0),(42,0,-.279,1.019,8.63,0,0),(44,0,-.291,1.012,8.9,0,0),
          (52,-.068,-.213,.991,9.5,-1,-.83),(61,.071,-.16,1.066,7.4,1.1,.61),(71,.014,-.07,1.105,6.71,.4,0),
          (75,0,-.03,1.156,4.22,0,0),(80,0,.017,1.349,-1.4,0,0),(84,0,0,1.30,0,0,0))
    s.door=curve(t,10,0,12,3,15,154,17,135,20,142,36,139,41,124,48,119,70,113,75,108,79,0,81,7,84,0)
    s.droop=curve(t,12,0,16,-6,22,-1,36,-1.4,44,-4,53,-1,77,-1,79,0)
    s.heave=curve(t,5,0,13,.077,18,.001,36,.001,43,.092,48,.017,60,0)
    s.slope=curve(t,7,0,14,2.7,18,.28,36,.33,43,2.2,47,-.34,54,0)
    s.fluepitch=curve(t,4,0,12,-12,18,5,25,1.2,36,1.6,42,-11,48,9,53,-6,64,0,76,1,80,9,84,0)
    s.swag=curve(t,4,0,9,.92,14,.24,18,0,46,0,54,.61,72,.51,81,0)
    s.hide=step(t,3,11)*(1-step(t,36.1,39.4))
    s.reach=[]
    for i in range(4):
        start=[47,53,50,57][i];end=[66,72,69,75][i]
        e=curve(t,37.9,0,39,.047,42,.979,43.8,1,start,1,end,0)
        g=curve(t,40,0,41,.11,43.8,1,start,.93,end,.11)
        depth=curve(t,37,4.31,42,4.51,43.8,4.40,start,4.35,end,3.93)
        s.reach.append((e,g,depth,0))
    if hold:
        s.reach=[]
        for i in range(4):
            # Pull, two uneven pats and an embarrassed release.
            pat=curve(tt,11,0,15,.404,18,.053,21,.319,23,.02,27,0) if i==1 else 0
            e=curve(tt,27,1,29+i,.89,33+i,0)
            d=curve(tt,0,4.4,2,4.35,12,2.97,16,3.13,22,3.08,27,4.338,30,4.18,36,3.95)
            g=curve(tt,0,1,22,1,27,.72,30,.0,36,0)
            s.reach.append((e,g,d,pat))
        s.body+=V(0,1,0,0,0,0)*curve(tt,0,0,12,.174,18,.1,23,.1,27,-.16,36,0)
        s.body+=V(0,0,1,-15,0,0)*curve(tt,0,0,12,.177,18,.102,22,.17,27,.012,36,0)
        s.fluepitch+=curve(tt,0,0,13,7,18,0,21,5,27,-10,31,3,36,0)

def sit(s,t):
    s.body=seq(t,(0,0,0,1.3,0,0,0),(6,0,.033,1.128,1,-1,0),(16,-.034,0,2.094,-1.9,.3,-1),
               (24,0,0,2.4,0,0,0),(42,0,0,2.4,-.35,.25,0),(44,0,0,2.375,0,0,0),
               (46,0,0,2.03,0,0,0),(47,.0,0,1.49,0,0,0),(48,0,0,.74,0,0,0),(49,0,0,.367,0,0,0),
               (51,0,0,.422,0,0,0),(54,0,0,.371,0,0,0),(58,0,0,.384,0,0,0),(63,0,0,.37,0,0,0),
               (90,0,0,.37,0,0,0),(96,.028,.032,.482,-.64,.38,0),(101,.036,.05,.816,-3,1,.5),
               (107,-.012,0,1.397,.57,-.7,-.45),(111,0,0,1.30,0,0,0))
    if 44<t<49:
        s.body[2]=2.375-2.008*((t-44)/5)**2.32
    s.heave=curve(t,7,0,20,.074,26,.016,42,.014,48,.64,50,.93,54,.035,57,.203,61,.0,65,.065,72,0)
    s.slope=curve(t,5,0,13,2,22,-.7,42,-.66,50,9,54,1,58,4,62,0,65,1.3,74,0)
    s.swing=curve(t,44,0,51,-4,55,2,59,-1.6,63,.6,69,0)
    s.shake=curve(t,46,0,50,6.2,54,.12,57,2.1,61,0,65,.48,71,0)
    s.flue=curve(t,6,0,16,-8,25,8,42,9,49,-8,53,-26,57,14,61,-9,66,4,73,-1.5,80,0,99,0,106,7,111,0)
    s.door=curve(t,48,0,52,28,56,0,59,10,63,0,66,2,70,0)
    s.swag=curve(t,8,0,20,.93,42,1,49,.23,54,.9,59,.19,72,0)
    for n,(H,K,A,d) in feet.items():
        j='FMB'.index(n[3]);a=8+1.4*j+(d==1)*3
        narrow=V(d*[1.42,1.7,1.16][j],H[1]*.87,.157)
        wide=V(d*[2.77,3.74,2.281][j],[-2.748,.13,2.77][j],.157)
        q=step(t,a,a+8);spread=step(t,44,49)
        start=90+1.25*j+int(d>0);stop=start+11
        pt=blend(blend(blend(A,narrow,q),wide,spread),A,step(t,start,stop))
        s.lift(n,pt,flight(t,a,a+8,.14)+flight(t,44,49,.28)+flight(t,start,stop,.115),flight(t,a,a+8,6))

def catch(s,t):
    s.body=seq(t,(0,0,0,1.30,0,0,0),(2,-.08,.04,1.12,2,-2,8),(6,-.21,.115,1.565,5,4,94),
          (10,.03,.27,1.518,4,-2,177),(12,.08,.31,1.511,3,-3,184),(16,.0,.316,.699,-4,1,182),
          (21,-.08,.245,.923,1,1,179),(25,0,.21,.86,.3,-.6,179),(31,.067,.17,1.47,3,-4,185),
          (35,-.067,.22,1.239,-2,4,175),(39,.042,.119,1.39,2,-2,183),(43,.025,.1,1.194,-1,.8,177),
          (46,.017,.1,1.17,-1,1,168),(52,.125,.016,1.421,-2,-4,72),(57,.035,-.08,1.18,1.6,1,-4),
          (60,0,0,1.3,0,0,0))
    s.slope=curve(t,1,0,8,41,11,49,13,47,17,24,20,30,26,27,32,12,35,1,38,8,42,0,45,2,49,0)
    s.heave=curve(t,2,0,9,-.045,12,-.084,16,-.146,19,.049,24,-.05,31,.034,35,0,39,.065,45,0)
    s.flue=curve(t,1,0,8,-13,14,17,19,-12,25,4,32,13,37,-11,42,8,47,-3,53,13,58,-7,60,0)
    s.fluepitch=curve(t,3,0,10,18,15,-22,21,11,28,3,34,-11,39,5,44,-2,51,0)
    s.door=curve(t,2,0,8,13,13,0,17,11,21,0,34,6,39,0,50,11,56,0)
    for n,(H,K,A,d) in feet.items():
        j='FMB'.index(n[3]);k=((d>0)+j)%2;dt=k*1.7+.29*j
        a=1+dt;b=9+dt;c=44+dt;end=56+dt
        theta=180*(step(t,a,b)-step(t,c,end))
        mid=step(t,10+dt,15+dt)-step(t,30+dt,37+dt)
        lift=flight(t,a,b,.317)+flight(t,c,end,.28)+flight(t,10+dt,15+dt,.196)+flight(t,30+dt,37+dt,.196)
        pt=rz(theta)@A+Y*(.19*theta/180+.24*mid)
        s.lift(n,pt,lift,19*lift,theta)

def hurt(s,t):
    s.body=seq(t,(0,0,0,1.30,0,0,0),(3,.152,.126,1.237,-2.9,3.9,3.3),(6,.073,.1,1.149,-1.8,2.1,1),(10,-.046,.015,1.349,1.36,-1.72,-1.3),(14,.014,-.01,1.264,-.5,.41,.33),(18,0,0,1.30,0,0,0))
    pulse=lambda u:curve(u,0,0,2,1,5,.0,7,.37,10,.0)
    s.fan=V(.92*pulse(t-2),1.1*pulse(t-4),1.86*pulse(t-6),1.91*pulse(t))
    s.swing=curve(t,1,0,4,3.8,8,-4,12,1.8,16,-.54,18,0)
    s.heave=curve(t,1,0,4,.163,6,.048,8,.174,10,.02,12,.081,16,0)
    s.slope=3.1*pulse(t-3)
    s.flue=curve(t,2,0,6,-18,10,13,14,-7,18,0)
    s.cross=.19*pulse(t-4)
    s.door=19*pulse(t-1)+6*pulse(t-5)

def opened(s,t):
    s.body=seq(t,(0,0,0,1.3,0,0,0),(6,-.136,-.07,1.169,4,-7,-2),(11,-.253,-.187,1.235,11,-6.7,-3.7),
          (16,-.159,-.247,sill(20),20,0,-3.2),(20,-.161,-.217,1.042,18,-.61,-3),
          (25,-.159,-.24,sill(19),19,0,-3),(34,-.159,-.24,sill(19),19,0,-3),
          (40,-.132,-.176,.991,18,.55,-3),(49,-.03,-.043,1.193,11.5,2.2,-1.8),
          (53,-.037,-.063,1.161,12.6,2.4,-1.9),(58,-.03,-.02,1.19,12.25,1.7,-2),
          (63,-.14,-.233,sill(19.8),19.8,0,-2),(66,-.14,-.23,.96,18.8,.092,-2),
          (70,-.14,-.235,sill(19.5),19.5,0,-2),(78,-.14,-.235,sill(19.5),19.5,0,-2))
    s.door=curve(t,4,0,11,11,16,43,23,132,30,108,37,116,48,94,56,101,65,128,72,112,78,119)
    s.droop=curve(t,10,0,20,-19,27,-13,38,-16,52,-9,65,-18,73,-15,78,-16)
    s.flop=curve(t,11,0,22,13,28,9,34,10,57,5,66,14,72,10,78,11)
    s.slope=curve(t,6,0,17,5,22,.4,27,2,34,1.1,51,.12,64,5,68,1,72,2,78,1.3)
    s.heave=curve(t,5,0,17,.241,21,.02,25,.092,31,0,59,0,64,.177,68,0,71,.048,77,0)
    s.fluepitch=curve(t,6,0,14,-13,20,19,26,-8,32,5,40,1,52,11,62,-8,67,16,72,-4,78,3)
    s.flue=curve(t,3,0,10,13,18,-16,24,7,34,-3,46,1,56,4,66,-12,73,4,78,-3)
    s.hide=step(t,2,11)
    s.swag=curve(t,9,0,18,.71,29,.46,42,.47,50,.92,66,.32,78,.26)
    s.fan=V(.0,0,.28,.95)*step(t,8,24)
def damaged(s,t,name):
    opened(s,78)
    if name=='rise':
        s.hide=1-step(t,31,41)
        q=step(t,6,34)
        s.body=seq(t,(0,*s.body),(6,-.14,-.235,sill(19.5),19.5,0,-2),(12,-.117,-.126,1.118,16.6,1.3,-2),
                  (17,-.108,-.131,1.049,15.8,1.1,-2),(28,.067,.064,1.461,-3.6,1.4,1),
                  (34,-.026,0,1.247,1.4,-.92,-.58),(42,0,0,1.30,0,0,0))
        s.door=curve(t,0,112,9,119,18,87,24,54,31,0,34,12,37,0,39,2,42,0)
        s.flop*=1-step(t,0,24);s.droop*=1-step(t,5,26)
        s.slope=curve(t,0,1.3,12,2,20,.32,30,3.1,34,0,37,1,42,0)
        s.heave=curve(t,0,0,14,.03,22,0,31,.124,35,0,38,.032,42,0)
        s.fluepitch=curve(t,0,3,11,-5,18,6,27,16,34,-10,38,4,42,0)
        s.flue*=(1-q);s.swag*=(1-q);s.fan*=(1-q)
    elif name=='killed':
        # The point of the blade arrests the door. The wave runs from hinge to chimney.
        def wave(d):
            return curve(t-d,16,0,18,1,20,-.65,22,.53,24,-.3,26,.22,31,.09,33,.47,36,-.28,39,.11,43,0)
        s.body[1]+=.053*wave(1);s.body[3]-=1.28*wave(1)**2
        s.body[2]=sill(s.body[3])+.035*wave(2)**2+.032*wave(1)**2
        s.body[5]+=1.57*wave(2)
        s.door+=11*wave(0);s.droop-=4*wave(.5)
        s.fan+=V(2.1*wave(1),2.4*wave(4),1.72*wave(3),1.82*wave(2))
        s.slope+=3.2*wave(3);s.heave=.09*abs(wave(3))
        s.fluepitch+=17*wave(5);s.cross=.14*wave(2)
    else:collapse(s,t)
def collapse(s,t):
    # Accelerating rattle, six frames of dead silence, the ridge comes unhooked.
    def tremor(u):
        return sin(.454*u+.031*u*u)*step(u,0,5)*(1-step(u,21,24))
    s.door+=8*tremor(t);s.flue+=11*tremor(t-1)
    s.swing=2.5*tremor(t-1);s.heave=.115*abs(tremor(t-1))
    s.fan+=V(2*tremor(t),1.7*tremor(t-1),1.5*tremor(t-.5),1.6*tremor(t-.7))
    s.body[5]+=1.28*tremor(t)
    drop=step(t,45,65)
    s.body=blend(s.body,V(0,0,.372,0,0,0),drop)
    s.body[2]=max(s.body[2],sill(s.body[3]))
    s.body[2]+=.05*flight(t,66,71,1)
    s.heave+=curve(t,30,0,34,.314,37,.77,41,.64,45,-1.45,48,-3.85,51,-3.67,55,-3.846,59,-3.80,64,-3.84)
    # Counter the tilt and move in stage coordinates once clear of the gable.
    thrown=step(t,30,46)
    T=rz(s.body[5])@rx(s.body[3])
    north=curve(t,30,0,34,.72,39,3.68,43,6.37,48,7.92,54,8.257,63,8.39)
    if t>=30:
        start=s.body[:3]+T@(Z*3.76)
        z=curve(t,30,4.453,34,5.02,38,5.46,41,4.833,45,2.421,48,.61,51,.848,55,.59,59,.65,63,.61)
        goal=V(start[0]*(1-thrown)+.33*thrown,blend(start[1],0,thrown)+north,z)
        s.ridge=T.T@(goal-s.body[:3])-Z*3.76;s.heave=0
        s.roofnod=-s.body[3]*thrown
        s.roofspin=curve(t,30,0,40,-4,48,3,56,2,61,2.3)
        s.slope=curve(t,30,1.3,36,6,41,14,47,32,50,35,55,32,61,33)
        s.flue=curve(t,30,-3,40,9,47,-18,52,-56,55,-39,62,-61,69,-58)
        s.fluepitch=curve(t,30,3,40,33,48,-9,53,12,64,0)
    # Fold the sprung door back into its rebate before the facade lands.
    s.door*=1-step(t,34,51);s.droop*=1-step(t,43,51);s.flop*=1-step(t,32,46)
    for i,(a,b) in enumerate([(46,65),(43,63),(47,66),(45,64)]):
        s.fan[i]=blend(s.fan[i],90,step(t,a,b))-flight(t,b,b+5,3.2)-flight(t,b+5,b+10,1.1)
    for n,(H,K,A,d) in feet.items():
        a=44+'FMB'.index(n[3]);b=a+13
        tuck=V(H[0]-.31*d,H[1]*.58,.157)
        s.lift(n,blend(A,tuck,step(t,a,b)),flight(t,a,b,.023))
    s.hide=1
    s.reach=None
    s.squeeze=curve(t,61,1,66,.33,71,.21,78,.052,86,.022)
    if t>=45:
        s.ridge=s.ridge-Z*(curve(t,45,0,48,.333,51,.33,55,.295,61,.305,65,.255,69,.22,71,.21)+max(0,.114-.30*s.squeeze)*step(t,65,76)/s.squeeze)


def limp(s,t,name):
    two=name.startswith('limp2')
    if name.endswith('idle'):
        w=2*pi*t/120
        hope=curve(t,0,0,14,.08,36,.92,43,.81,54,1,66,.73,78,-.12,89,.06,99,-.16,120,0)
        r=(-1.35 if two else -6.4)*(1-.78*hope)+.41*sin(w*2)
        p=(15.2 if two else 9.4)-(6.2 if two else 4.2)*hope+.53*sin(w)
        s.body=V((-.041 if two else -.134)*(1-hope),-.092+.044*sin(w),(.948 if two else 1.087)+hope*.174,p,r,-1.44+2*hope)
        s.flue=8.1*sin(w-.84)-3.2*sin(3*w+.3)
        s.slope=1.19+.81*cos(w*2-.45)
        s.door=(4 if two else 1)+curve(t,0,0,30,2,54,.1,74,6,80,0,86,2,92,0)
        s.droop=-.37*s.door;s.swag=.43+.35*sin(w-.41)
        s.cross=.17*sin(w+.56)
        return
    w=2*pi*t/60;u=t%30
    knock=curve(u,0,.13,5,.29,9,.67,12,.77,14,.55,17,0,19,.29,22,.16,26,.32,30,.13)
    fall=curve(u,0,.39,6,.21,11,0,14,.34,17,1,21,.57,26,.31,30,.39)
    p=(15.7 if two else 11.7)+(3.1 if two else 5.8)*fall-3*knock
    r=(-1.2 if two else -4.52)+sin(2*w-.66)*(2.7 if two else 2.1)+.95*sin(w)
    r*=1-.94*fall
    h=sill(p,r)+(.246 if two else .406)*(1-fall)+.125*knock
    s.body=V(.101*sin(2*w-.23)-(.028 if two else .101),-.131+.057*cos(w*2),h,p,r,2.75*sin(2*w-.44))
    s.slope=curve(u,0,.76,13,.35,18,3.03,21,.2,24,1.42,30,.76)
    s.heave=curve(u,0,0,14,0,18,.104,21,.008,24,.042,29,0)
    s.flue=6.4*sin(2*w-.63)+2.7*cos(w)
    s.fluepitch=curve(u,0,0,13,-4,17,-6,20,11,23,-7,27,3,30,0)
    s.door=curve(u,0,2,15,0,19,12,22,0,25,5,30,2)
    s.swag=.32+.24*sin(w)
    for n,(H,K,A,d) in feet.items():
        k='FMB'.index(n[3]);offset=([10,24,8] if d<0 else [25,9,23])[k]
        if two:offset=([10,23,8] if d<0 else [25,8,23])[k]
        cut=n=='legF1' or (two and n=='legF2')
        if cut:offset=25
        v=(t+offset)%30
        q=step(v,17,30)
        y=(v-8.5)*1.9/30-1.9*q
        lift=flight(v,17,30,[.114,.264,.235][k])*(1+.21*sin(w))
        pos=A+V((.17 if cut else [-.11,-.014,.02][k]-.16*lift)*d,y-.016*k,0)
        s.lift(n,pos,lift,curve(v,17,0,21,8,26,-4,30,0))

def choreograph(name,t):
    s=Stage(name,t)
    if name=='notice':notice(s,t)
    if name=='lurch':lurch(s,t)
    if name.startswith('kick'):
        kick(s,t,name=='kick2')
        if name=='kick2':
            start=Stage('kick',33);kick(start,33,False)
            q=step(t,0,9)
            for k in ['body','swing','heave','slope','flue','door','cross']:
                setattr(s,k,blend(getattr(start,k),getattr(s,k),q))
            for n,(H,K,A,d) in feet.items():
                if d>0:continue
                j='FMB'.index(n[3]);a=37+1.2*j;b=a+10
                s.lift(n,blend(start.ankles[n][0],A,step(t,a,b)),flight(t,a,b,.264),flight(t,a,b,7))
    if name.startswith('grab'):grab(s,t,name=='grab-hold')
    if name=='sit':sit(s,t)
    if name=='catch':catch(s,t)
    if name=='hurt':hurt(s,t)
    if name=='open':opened(s,t)
    if name in ('rise','killed','collapse'):damaged(s,t,name)
    if name.startswith('limp'):limp(s,t,name)
    f=s.solve()
    if name=='collapse':
        for key in f.d:
            if key!='root':
                pt,r=f.d[key]
                f.d[key]=(pt-Z*.252*step(t,61,66),r)
        ground=max(0,.117-.255*s.squeeze)*step(t,65,75)/s.squeeze
        for key in ['wallF','wallL','wallB','wallR','door','curtainL','curtainR']:
            pp,rr=f.d[key]
            offset=(.64*Y if key=='wallB' else -.23*Y if key in ['wallF','door','curtainL','curtainR'] else O)
            f.d[key]=(pp-Z*ground+offset*step(t,58,66),rr)
        q=step(t,41,49)
        for j in range(4):
            key='hand'+str(j+1)
            pt,r=f.d[key]
            st,T=f.d['house']
            tuck=bones[key][1]+V(-.082*(1 if j%2 else -1),.16,0)
            f.d[key]=(blend(pt,st+T@(tuck-1.30*Z),q),r)
            f.scales[key]=(.037-.035*q,)*3
    if name=='notice':
        # Move the counting arm up from the table before turning it home.
        q=step(t,3,23)
        for k in ['hands','hand2']:
            P,R=waiting.d[k];p,r=f.d[k]
            f.d[k]=(blend(P+Z*(s.body[2]-.401),p,q)+Z*flight(t,2,24,.26),rotmix(R,r,q))
    if not name.startswith('limp'):
        left,right=bookends.get(name,('idle','idle'))
        if left=='idle' and t<2:mix(f,rest,1-step(t,0,2))
        if right=='idle' and t>duration[name]-2:mix(f,rest,step(t,duration[name]-2,duration[name]))
    return f
