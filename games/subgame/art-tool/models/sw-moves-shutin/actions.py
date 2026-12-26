"""Controller tracks in frames, metres and degrees. Blender -Y is forward.
The case has one rigid frame. Wrists are specified in case coordinates and
ankles in the arena, except for the telescoping tuck and airborne kicks.
"""
from asset import *
from rig import curve
DUR={'notice':27,'gulp':78,'gulp-hold':33,'slam':45,'tip':93,'fall':120,'whirl':57,'hurt':15,'open':66,'killed':48,'rise':33,'die':90}
HITS={'gulp':(34.5,39.6),'slam':(18.6,23.4),'tip':(39,42.6),'fall':(19.5,22.5),'whirl':(22.5,30)}
WARN={'gulp':25,'slam':14,'tip':27,'fall':15,'whirl':19}
def c(t,*rows):return curve(t,rows)
def a(t,*rows):return c(t,*rows)[0]
def ease(t,b,e):
    u=min(1,max(0,(t-b)/(e-b)))
    return u*u*(3-2*u)
def ramp(t,b,e):return min(1,max(0,(t-b)/(e-b)))
def game(n,t):return {'gulp':.60*ramp(t,28.5,34.5),'tip':1.50*ramp(t,31.5,40.5)}.get(n,0)
def foot(k):return v(.211*S[k],.045*S[k],.115)
def shoe(k):return rz(4*S[k])
def polar(k,deg):
    # A planted pivot rolls over the actual foremost or rearmost sole vertex.
    r=rx(deg)
    p=v(0,-.28235402 if deg>0 else .09765285,-.115)
    return foot(k)+p-r@p,r@shoe(k)
def interpolate(L,R,u):
    if u==0:return L
    if u==1:return R
    M=L.T@R
    a=np.arccos(np.clip((np.trace(M)-1)*.5,-1,1))
    if a<.00001:return L
    K=(M-M.T)/(2*sin(a))
    return L@(I+sin(a*u)*K+(1-cos(a*u))*(K@K))
idle=(-.02125,-.01275,.46685,3.174,-1.289,-.677)
gap=7.364
shy=(-.328,.356,0,0,-3.43,-4.66)
def box(values,left=gap,right=0,follow=0,tuck=0,hip=None,ground=False):
    x,y,z,p,r,u=values
    Q=ry(r)@rx(p)@rz(u)
    pos=v(x,y,z)
    f=Pose()
    f.lift(pos,Q,left,right)
    if ground:
        # Lower onto the supporting arris, including the thickness of the leaves.
        dz=-min(meshes[1].skin(f)[:,2])
        pos+=dz*Z
        f.lift(pos,Q,left,right)
    A=ry(r*follow)@rx(p*follow)@rz(u*follow) if hip is None else hip
    f.d['hips']=pos+A@Z*(.092+tuck),A
    f.gap=left
    return f
def soft(f,look=shy,cloth=(0,.239),tilt=0):
    p,b,n,h,r,u=look
    f.put('clothes',rx(cloth[0]*.32)@ry(cloth[1]*.36))
    f.put('spine',rx(p)@ry(tilt))
    f.put('chest',rx(b)@ry(.31*tilt))
    f.put('neck',rx(n)@ry(-.273-.42*tilt))
    f.put('head',rx(h)@ry(r)@rz(u))
    f.grip(f.gap)
    g=f.gap
    right=np.degrees(atan2(*(f.d['case'][1].T@f.d['doorR'][1])[:2,0][::-1]))
    # Draw the fingertips inside the rebate before the leaves meet.
    retreat=1-ease(g,0,7.35)
    if retreat>0 or g>7.5 or right<-.01:
        draw=ease(-right,0,2.5)*(1-ease(-right,12,55))
        pull=max(draw,ease(retreat,0,.14))
        f.reach('L',v(.173+.058*pull,-.213-.0009*(min(55,g)-7)+.02*retreat,1.398+.043*pull),v(.29-.096*pull,-.05,-.94),v(-1,-.385+.41*retreat,.016),Z)
    return f
def legs(f):
    for k in S:f.leg(k,foot(k),shoe(k))
    return f
def tuckleg(f,k,u):
    s=S[k]
    w,fm=f.d['case']
    sc=1-.625*u
    pt=v(s*(.211-.015*u),mix(.045*s,.018,u),.115-.031*u)
    f.leg(k,w+fm@pt,fm@rz(s*4*(1-u)),scale=sc,pole=fm@v(s*.13,-1,0))
def restarm(f,k):
    s=S[k]
    if k=='L':
        return np.array([.173,-.212-.0009*(f.gap-6),1.398,.29,-.05,-.94,-1,-.385,.016])
    pp=f.d['case'][1].T@(f.x('chest',armrest(k)[2])-f.d['case'][0])
    return np.array([-pp[0],*pp[1:],1,-.24,-.16,-1,.022,-.67])
def reach(f,k,row,weight=1,thumb=Z):
    if weight<=0:return
    s=S[k];mirror=v(s,1,1)
    b=mix(restarm(f,k),np.asarray(row),weight)
    # Keep the same pole side of each bend throughout.
    # The elbow circle must clear the jamb on its way out. Rotate its
    # pole in the perpendicular plane, preserving the two link lengths.
    origin,frame=f.d['case']
    shoulder=mirror*(frame.T@(f.x('chest',armrest(k)[0])-origin))
    elbow,w=ik(shoulder,b[:3],b[3:6],.493,.454)
    d=unit(w-shoulder)
    centre=shoulder+d*((elbow-shoulder)@d)
    width=.37+.28*ease(-shoulder[1],.21,.57)+.33*ease(-centre[1],.55,.71)
    r=np.linalg.norm(elbow-centre)
    if elbow[0]>width and r>.003:
        side=unit(X-d*d[0])
        h=np.clip((width-centre[0])/side[0]/r,-.99,.99999)
        down=unit(np.cross(X,d))
        # Stay on one continuous branch of the circle. In the near-
        # vertical resting arm ease back towards its natural elbow.
        if k=='R':
            h=mix((elbow-centre)@side/r,h,ease(-w[1],.165,.216))
            h=np.clip(h,-.99999,.99999)
        pole=side*h+down*sqrt(1-h*h)
        if k=='R':pole=mix(unit(elbow-centre),pole,ease(-w[1],.167,.21))
        b[3:6]=pole
    f.reach(k,mirror*b[:3],mirror*b[3:6],mirror*b[6:],mix(Z,thumb*mirror,weight))
    # Distribute axial roll between sleeve and cuff instead of winding
    # the narrow elbow section during the near-straight embrace.
    if k=='R':
        # Swing already transports each axis. Use an explicit roll curve
        # through extension to avoid the long way around at full reach.
        twist=ease(-b[1],.72,1.36)
        for name,angle in [('armR',32),('foreR',-49)]:
            p,A=f.d[name]
            basis=rest[name][1]
            f.d[name]=p,A@basis@rx(angle*twist)@basis.T
    else:
        p,A=f.d['armL']
        d=rest['armL'][1][:,0]
        B=f.d['chest'][1]
        C=swing(B@d,A@d)@B
        f.d['armL']=p,interpolate(A,C,.37*ease(-b[1],.31,.8))
# Arm waypoints. The first three entries locate a wrist, then elbow pole
# and direction of the fingers. One side is mirrored by reach().
hover=(.247,-.382,1.18,.47,-.02,-.82,-.48,-.91,.12)
low=(.267,-.401,.797,.63,-.08,-.49,-.41,-.84,-.41)
def notice(t):
    x,y,z,p,r,u=c(t,(0,0,0,0,0,0,0),(8,0,0,0,0,0,0),(10,.005,.005,.012,-.8,0,.6),(13,.045,.021,.184,-3.3,4.8,1.5),(17,.016,.002,.535,-4.3,2.8,1.7),(19,-.014,-.015,.559,1,-1,0),(22,-.037,-.03,.425,6.8,-3,-2),(25,-.024,-.016,.475,3,-1.3,-1),(27,*idle))
    g=a(t,(0,8.42),(.85,10.3),(2.6,0),(3.6,1.2),(5,0),(15,0),(18,1.1),(21,11.7),(24,6.65),(27,gap))
    b=ease(z,.0,.49)
    f=box((x,y,z,p,r,u),g,tuck=.24*(1-b))
    soft(f,c(t,(0,0,0,0,0,.8,-1.3),(9,0,0,0,0,0,0),(17,0,0,1,5,3,0),(21,-.4,0,-3,-4,-2,-4),(24,0,.1,0,1,-5,-5),(27,*shy)),c(t,(0,0,0),(14,0,0),(19,3,-.6),(24,-1,.5),(27,0,.239)))
    for k,s in S.items():
        w=ease(t,9,16 if s==1 else 17)
        sc=mix(.375,1,w)
        goal=mix(v(s*.196,.018,.084),foot(k),w)
        f.leg(k,goal,rz(s*4*w),scale=sc)
    return f
def hurt(t):
    d=c(t,(0,*idle),(1,-.036,.012,.448,.8,-3.7,3),(3.5,-.072,.104,.49,-11,-8.7,10),(5,-.066,.11,.493,-10,-6,7),(8,.03,-.061,.41,9.1,4,-5),(11,-.008,.006,.491,.8,-.6,0),(15,*idle))
    f=box(d,a(t,(0,gap),(1.8,0),(3,2),(4.3,.7),(6.8,32),(8,29),(10,4),(11,2),(13,9.6),(15,gap)))
    soft(f,c(t,(0,*shy),(2,*shy),(5,0,0,2,4,5,3),(8,-.5,-.2,-4,-8,3,5),(11,.6,.2,1,2,-6,-8),(15,*shy)),c(t,(0,0,.239),(2,0,0),(6,5.8,1.6),(9,2,-1.1),(11,-1.1,-.3),(13,1,.34),(15,0,.239)))
    return legs(f)
def slam(t):
    t-=.43*ease(t,15.6,18)*(1-ease(t,21.3,24.8))
    # The outer arris crosses the centre as both the hinge and the case turn.
    d=c(t,(0,*idle),(3,-.072,.032,.433,-1,-4,-12),(7.5,.081,.053,.501,-6,10,-43),(15.6,.097,.063,.506,-7,12,-46),(17.6,.077,.03,.485,0,10,-32),(18.7,.044,-.064,.436,14,5,-4),(19.7,-.002,-.213,.395,31.5,-1,39),(20.8,-.047,-.19,.373,25,-7,59),(22.3,-.062,-.136,.361,18,-12,64),(25,-.08,-.105,.399,13,-9,55),(29,-.036,-.087,.408,14,-6,37),(36,.022,-.05,.463,6,3,13),(41,-.017,0,.48,.3,.8,-1),(45,*idle))
    left=a(t,(0,gap),(3,5),(5,0),(40.7,0),(45,gap))
    right=a(t,(0,0),(2,8),(5,113),(7.5,169),(15.6,173),(18,163),(19,151),(19.7,123),(20.7,49),(21.65,3),(22.3,1),(24,37),(26.8,71),(32,49),(40.5,46),(44,0),(45,0))
    x,y,z,p,r,u=d
    d=d.copy()
    d[2]+=a(t,(17,0),(19.45,.09),(21,.087),(23,.058),(26,0))
    d[1]-=.023*ease(t,17.7,19.5)*(1-ease(t,20,21.5))
    f=box(d,left,right,hip=ry(r*.86)@rx(p*.88)@rz(u*.8))
    soft(f,c(t,(0,*shy),(7,0,0,-2,-2,-4,7),(16,0,0,-2,-2,-5,10),(21,0,0,-4,-6,4,-9),(25,.6,.7,3,7,5,7),(32,.3,.6,4,8,2,4),(40,0,0,0,0,-2,-1),(45,*shy)),c(t,(0,0,.239),(8,1,.4),(17,0,0),(21,4,-1),(25,0,1.15),(30,1,-.5),(45,0,.239)))
    return legs(f)
def whirl(t):
    # A gathering crouch, a short airborne turn, and two diminishing checks.
    x,y,z,p,r,u=c(t,(0,*idle),(5,-.065,-.05,.415,6,-3,23),(10.5,-.038,.023,.44,10,-13,60),(20.4,-.042,.033,.432,11,-16,63),(22,-.045,.01,.467,6,-8,47),(23.6,-.019,0,.555,1,-3,-4),(25,0,0,.593,0,1,-96),(26.5,.02,-.012,.599,3,4,-206),(28,.034,-.033,.53,6,6,-272),(30.8,.057,-.038,.439,8,10,-329),(34,.057,-.025,.415,7,12,-351),(39,.063,-.01,.434,4,6,-367),(46,-.045,.003,.49,-.3,-3,-356),(52,-.018,-.023,.46,4,-1,-361),(57,*idle[:5],idle[5]-360))
    l=a(t,(0,gap),(6,41),(10.5,82),(20.4,85),(22,116),(24,175),(28.7,178),(32,135),(37,54),(40,28),(44,41),(51,3),(54,10),(57,gap))
    rgt=a(t,(0,0),(5,54),(10.5,91),(20.4,93),(22.5,148),(24,178),(28.5,176),(33,169),(39,93),(46,0),(49,11),(54,0),(57,0))
    take=ease(t,20.4,23.8)
    land=ease(t,27.8,31.2)
    turn=mix(u*.85,u,take)-land*(u+360)*.15
    f=box((x,y,z,p,r,u),l,rgt,hip=ry(r*.77)@rx(p*.8)@rz(turn))
    soft(f,c(t,(0,*shy),(9,0,0,1,4,-4,-12),(20.4,0,0,2,4,-6,-15),(24,-1,0,-3,-4,7,-9),(30,.4,.3,2,6,8,9),(36,1.2,1,6,10,6,13),(41,.4,0,3,6,-1,5),(49,0,0,-3,-1,-6,-6),(57,*shy)),c(t,(0,0,.239),(10,.6,.4),(21,0,0),(25,3,1.1),(30,4,-1.2),(34,1,0),(40,2,.7),(49,-.6,0),(57,0,.239)))
    for k,s in S.items():
        w=ease(t,20.4,23.6)-ease(t,27.7,31.25)
        yaw=mix(0,u,take)+land*(-u-360)
        target=rz(yaw)@(foot(k)+w*v(.03*s,.034*s,.108-.017*s))
        f.leg(k,target,rz(yaw)@rx(w*(13-4*s))@shoe(k),pole=rz(turn)@v(.13*s,-1,0))
    return f
# The embrace is spliced at two exact poses, in arena space after the step.
caught=(.009,-.205,.443,14,1.4,1)
drained=(-.035,-.087,.423,9,-3.5,-3)
hug=(31,24,-24,-19,-4,-4)
tired=(13,21,6,11,9,-6)
foldhand=(.157,-1.524,1.366,.53,.04,-.22,-.91,-.56,.14)
hang=(.394,-.852,.64,.55,.02,-.54,-.17,-.43,-1)
def windup(t,snap=False):
    g=a(t,(0,gap),(2,12),(6,103),(9,162),(10.5,166),(31.5,169),(36,172),(41,160),(49,166),(61,161),(69,161),(71,141),(75,26),(76.6,3),(78,gap))
    r=a(t,(0,0),(2.6,6),(6.8,117),(10.5,163),(31.5,166),(36,171),(39.6,158),(49,163),(61,157),(69,157),(71,138),(74.8,7),(76,0),(78,0))
    d=c(t,(0,*idle),(3,.018,-.026,.42,5,1,0),(10.5,.019,.047,.512,-3,1.4,1),(27,.023,.053,.51,-4,1.6,2),(31.5,.017,.013,.491,-4,2,2.8),(33.3,.004,-.052,.474,2,1,2),(35.9,0,-.268,.456,14.3,.3,0),(37,.002,-.299,.451,14.7,.4,0),(39.6,*caught),(45,-.03,-.112,.433,8,-4,-4),(51,-.047,-.063,.474,4,-5,-6),(58,.012,-.111,.373,13,2,2),(63,.002,-.091,.41,10,-1,0),(69,*drained),(73,-.036,.019,.478,-.3,-3,-4),(76,-.024,-.025,.457,4,-2,-2),(78,*idle))
    f=box(d,g,r,hip=rx(.46*d[3]))
    soft(f,c(t,(0,*shy),(9,-.7,0,1,1,2,1),(13,-1,0,4,4,7,3),(31.5,-1,0,5,5,9,2),(33,-.5,1,5,5,9,2),(35.98,34,19,-18,-24,3,2),(36.8,35,21,-25,-25,0,0),(39.6,*hug),(46,29,25,-16,-10,-10,3),(51,22,27,-13,-9,-14,7),(56,24,28,-2,4,-6,4),(60,20,26,6,9,5,-3),(69,*tired),(71,8,11,7,11,9,-4),(74,0,0,2,4,1,0),(78,*shy)),c(t,(0,0,.239),(11,.4,0),(31,0,0),(36,4,.3),(39.6,2,.6),(47,0,-.3),(56,2,.3),(69,1,.6),(74,-.6,0),(78,0,.239)))
    for k,s in S.items():
        # The two forearms leave their hiding places by different routes.
        start=restarm(f,k)
        u=t-(.73+.04*(s<0))*ease(t,31.5,33.5)*(1-ease(t,35.9,37.44))+1.7*ease(t,69,74)*(1-ease(t,76,78))
        row=c(u,(31.5,*start),(33.32,*(hover if s>0 else low)),(34.65,.65,-.93,1.386 if s>0 else 1.124,.59,.05,-.32,.55,-1,.1),(35.25,.918,-1.209,1.441,.65,.05,-.32,.21,-1,.1),(35.9,.574,-1.473,1.468,.63,.12,-.27,-.25,-1,.07),(36.88,.177,-1.571,1.485,.55,.12,-.21,-.84,-.55,.12),(39.6,*foldhand),(45,.181,-1.322,1.241,.59,.05,-.36,-1,-.2,.18),(51,.196,-1.065,1.098,.71,-.03,-.38,-.96,-.04,.2),(54,.306,-1.141,1.02,.75,.05,-.49,-.72,-.48,.07),(58,.613,-1.156,.799,.44,.14,-.71,.16,-.39,-.94),(62,.501,-.975,.56,.47,.11,-.69,.11,-.26,-1),(69,*hang),(72,.307,-.588,1.001,.49,.04,-.54,-.28,-.81,-.54),(74,*(hover if s>0 else low)),(76.4,*start))
        row=row.copy()
        row[2]+=s*a(t,(32,0),(34,.057),(36.6,.072),(39.6,.07),(45,.094),(51,.092),(55,.027),(61,.052),(69,.05),(73,.018),(75,0))
        if snap:
            row[1]+=a(t,(36,0),(36.5,.046),(36.68,.066),(36.84,.054),(36.92,.04),(36.966,.025),(37,.0))
        reach(f,k,row)
        if snap and k=='R':
            # Carry the cuff across the singularity of the shortest swing.
            # Hold the inner elbow in one plane as the hand wheels in.
            p,A=f.d['foreR']
            B=rest['foreR'][1]
            free=ease(t,35.31,35.95)*(1-ease(t,36.45,37))
            T=axes(A@B[:,0],v(.68,0,.75))@B.T
            f.d['foreR']=p,interpolate(A,T,free)
        if s>0:
            # left slipper is the old support, right takes the new weight
            b=ease(t,31.5,36.5)
            y=game('gulp',t)-.60*b
            h=a(t,(31.5,0),(33.6,.111),(36.5,0))
            tip=a(t,(31.5,0),(33.6,16),(35,4),(36.5,0))
        else:
            b=ease(t,26.5,31.5)
            y=game('gulp',t)-.60*b
            h=a(t,(26.5,0),(29,.145),(31.5,0))
            tip=a(t,(26.5,0),(28.3,14),(30,-9),(31.5,0))
        f.leg(k,foot(k)+v(0,y,h),rx(tip)@shoe(k))
    return f
# The flash, both branches of the catch and the last exhausted droop all
# share targets. Coordinates for the grip are relative to the stationary
# game root, so the heavy box can rock independently of the arms.
flash=36.3
catch=39.6
def chest_pose(f,centre,bow,pitch,lean,nod,roll,yaw,cloth):
    # Crouch into the gown. Compensate for case pitch at the waist.
    o,A=f.d['case']
    f.put('clothes',rx(cloth*.32)@ry(.25*lean))
    f.put('spine',A.T@ry(lean*.58)@rx(bow))
    p,B=f.d['spine']
    R=ry(lean)@rx(pitch)
    f.put('chest',B.T@R)
    shift=centre-f.x('chest',P+v(0,.018,1.505))
    f.d['spine']=p+shift,B
    f.put('chest',B.T@R)
    f.put('neck',rx(-24+.98*(nod-8))@ry(roll*.32))
    f.put('head',f.d['neck'][1].T@ry(roll+lean)@rx(nod)@rz(yaw))
def cradle_arm(f,k,goal,pole,direction,thumb,slide):
    # The existing rig has no separate clavicle. Protract the socket
    # under the sleeve, leaving both rigid IK links at their bind lengths.
    o,A=f.d['case']
    f.reach(k,A.T@(goal-o-slide),A.T@pole,A.T@direction,A.T@thumb)
    for n in ('arm','fore','hand'):
        p,R=f.d[n+k]
        f.d[n+k]=p+slide,R
def embrace(t,rock):
    # Two progressively smaller arcs. Body leads, cheek and palms follow.
    def swing_at(lag):
        return a(t-lag,(0,0),(4.2,-1),(9.6,.88),(15.1,-.8),(20.3,.64),(25,-.12),(29,0)) if rock else 0.
    sway=swing_at(0);cheek=swing_at(1.75);hands=swing_at(1.1)
    if rock:
        # Shorter release after the player has been held.
        u=a(t,(21,0),(23.8,5),(27.5,11),(30,15.5),(33,21))
        dip=a(t,(0,0),(4,.9),(9,-.65),(15,.74),(20,-.39),(25,.2),(30,0))
        press=a(t,(0,0),(4,1),(9,.47),(14,1),(20,.52),(23,0))
    else:
        u=max(t-8.4,0)
        dip=a(t,(0,0),(2.5,1),(6.5,-.57),(10,0))
        press=a(t,(0,0),(3.6,1),(7,.25),(10,0))
    keep=1-ease(u,0,10)
    d=c(u,(0,.005,-.092,.382,4.8,.7,0),(5,-.003,-.081,.379,4.1,-.4,-1),
        (11,-.033,-.054,.39,3.9,-1.9,-.8),(17,-.041,-.048,.39,4.5,-2,-1),
        (21,-.031,-.054,.395,3.1,-1.4,-.8)).copy()
    d+=sway*v(.023,0,0,0,3.0,1.7)+dip*v(0,.006,-.015,-.85,0,0)
    l,r=c(u,(0,165,164),(8,168,164),(16,160,156),(21,161,157))
    f=box(d,l+1.6*sway-1.5*dip,r-2.6*sway-1.6*dip,hip=rx(.46*d[3]))
    x,z,h,bow,pitch,lean,nod,roll,yaw=c(u,
        (0,0,.314,1.505,14,.8,-3.5,7,-11,-18),
        (5,0,.298,1.509,14,.2,-3.2,9,-13,-16),
        (11,-.058,.26,1.656,10,3,-4,14,-9,-12),
        (17,-.079,.214,1.633,6,5,-2,23,4,-4),
        (21,-.062,.226,1.654,7,3,1,20,7,-3))
    chest_pose(f,v(x+.034*sway,-z+.003*dip,h-.016*dip),bow,pitch,
               lean+2.7*sway,nod+1.5*cheek,roll-12*press+6*cheek,
               yaw-15*press-5*cheek,1+1.35*dip-.9*cheek)
    for k,s in S.items():
        # Unclasp along the back, trace the outside of each shoulder, let
        # the wrists go limp last. The lower hand trails on the release.
        w=u-.77*(s<0)*ease(u,0,3)*(1-ease(u,14,21))
        xx,zz,yy,spread,drop,dx,dz,dy=c(w,
            (0,.1735,1.222,1.306,1,-.075,-1,.115,.016),
            (2,.205,1.222,1.294,1,-.21,-1,.28,-.09),
            (5,.335,1.16,1.238,.58,-.81,-.66,.68,-.35),
            (8,.436,1.012,1.096,.106,-.93,-.12,.69,-.73),
            (12,.431,.812,.963,.12,-.87,.05,.54,-1),
            (17,.346,.629,.816,.13,-.85,-.1,.27,-1),
            (19.4,.303,.566,.794,.18,-.78,-.24,.15,-1),
            (21,.307,.58,.803,.18,-.75,-.24,.17,-1))
        grip=1-ease(w,0,3)
        xx+=(-s*.005-s*.006*hands-.005)*keep
        yy+=s*a(w,(0,.037),(5,.066),(12,.049),(18,.028),(21,.034))
        yy+=(.008*s*hands-.014*dip-.001-.015*s)*keep
        dz+=(-.155 if s>0 else .11)*grip
        dy+=(-.083 if s>0 else .018)*grip
        zz+=(.004-.005*press+s*.003*hands)*keep
        # Peel the lower hand away before the higher fingers open.
        peel=a(u,(0,0),(.8,.018),(1.75,.038),(3.5,0))
        zz+=peel*(.75 if s<0 else -.47)
        if s<0:xx+=.37*peel
        goal=v(s*xx-.048*ease(w,5,16),-zz,yy)
        slide=keep*v(.032*s,-.058,-.052)
        thumb=v(0,-(.125 if s>0 else .19)-1.5*ease(w,2,13),1)
        cradle_arm(f,k,goal,v(s*spread,0,drop),v(dx*s,-dz,dy),thumb,slide)
    return legs(f)
def bridge(f,g,body,look,arm,hand):
    # FK on the way back through the doorway. Interpolate directions,
    # not joint positions, so elbows and wrists cannot detach in flight.
    b=Pose()
    for n in ('hips','case','doorL','doorR','clothes','spine','chest','neck','head'):
        p,A=f.d[n];q,B=g.d[n]
        u=look if n in ('head','neck','clothes') else body
        par=bones[n][0]
        R=interpolate(A,B,u)
        if n in ('case','hips','spine'):
            b.d[n]=mix(p,q,u),R
        else:b.d[n]=b.x(par,rest[n][0]),R
    for k,s in S.items():
        # Transport the pole in world space, recovering the socket motion
        # separately so the forearms lead the soft hands by a fraction.
        def controls(h):
            a,e,w=[h.d[j+k][0] for j in ('arm','fore','hand')]
            axis=unit(w-a)
            pole=unit(e-a-axis*((e-a)@axis))
            return a-h.x('chest',armrest(k)[0]),pole,w
        da,pa,wa=controls(f);db,pb,wb=controls(g)
        slide=mix(da,db,arm)
        R=interpolate(f.d['hand'+k][1],g.d['hand'+k][1],hand)@rest['hand'+k][1]
        pole=mix(pa,pb,arm)
        target=mix(wa,wb,arm)
        if wb[1]<-1.0 and k=='R':
            target-=.04*sin(pi*arm)**2*Y
        if k=='L' and wb[1]>-.4:
            pole+=v(-.14,-.03,-.16)*sin(pi*arm)
            target-=Y*(.12*sin(pi*arm)**2+.095*ease(arm,.48,.78)*(1-ease(arm,.959,1)))
        cradle_arm(b,k,target,pole,R[:,0],R[:,1],slide)
        # Axial roll corrections of the original wind-up.
        for j in ('arm'+k,'fore'+k):
            p,A=b.d[j]
            T=f.d[j][1] if arm<.5 else g.d[j][1]
            axis=rest[j][1][:,0]
            A0=swing(T@axis,A@axis)@T
            b.d[j]=p,interpolate(A0,A,ease(min(arm,1-arm),0,.42))
    return legs(b)
def gulp(t):
    if t<=34.5 or t>=74:return windup(t)
    if t<=flash:
        r=(t-34.5)/(flash-34.5)
        f=windup(t+.7*r*r,True)
    elif t<catch:
        body=a(t,(flash,0),(37,.168),(38.35,.765),(catch,1))
        look=a(t,(flash,0),(37,.12),(38.55,.754),(catch,1))
        arm=a(t,(flash,0),(37,.15),(38.4,.746),(catch,1))
        f=bridge(windup(37),embrace(0,False),body,look,arm,ease(t,36.42,catch))
    elif t<=69:return embrace(t-catch,False)
    else:
        f=bridge(embrace(33,True),windup(74),ease(t,69,74),ease(t,69.5,74),
                 ease(t,69.12,74),ease(t,69.7,74))
    if t<36.5:
        # Finish the original trailing step on the original clock.
        f.leg('L',foot('L')+v(0,.60*(1-ease(t,31.5,36.5)),a(t,(31.5,0),(33.6,.111),(36.5,0))),
              rx(a(t,(31.5,0),(33.6,16),(35,4),(36.5,0)))@shoe('L'))
    return f
def hold(t):
    return embrace(t,True)
def tip(t):
    pitch=a(t,(0,idle[3]),(5,7),(11,-6),(18,-24.7),(30,-25.4),(31.8,-23.3),(35,-7),(37,13),(38,29),(39,51),(40,79),(40.5,90),(41.9,86.8),(44,90),(46,89),(49,90),(54,88),(59,71),(60,70),(64,89),(66,87),(68,89),(72,77),(73,76),(76,90),(78,88),(80,86),(83,61),(87,8),(89,-6),(91,1),(93,idle[3]))
    roll,yaw=c(t,(0,*idle[4:]),(7,2,1),(17,-.4,0),(32,0,0),(40.5,0,0),(46,.9,0),(51,0,0),(57,-2,-1),(64,0,0),(72,2.2,1),(76,0,0),(80,-1,0),(85,-5,-3),(89,3,2),(93,*idle[4:]))
    x,y,z=c(t,(0,*idle[:3]),(6,.036,-.05,.393),(11,.019,.026,.497),(18,0,.161,.519),(30,0,.17,.523),(32,0,.145,.521),(33.5,0,.08,.487),(35,0,-.014,.464),(37,0,-.206,.416),(39,0,-.293,.36),(40.5,0,-.30,.3),(48,0,-.3,.3),(76,0,-.3,.3),(80,0,-.3,.3),(83,-.03,-.215,.359),(87,-.043,.036,.487),(89,.018,.061,.492),(91,.009,-.009,.428),(93,*idle[:3]))
    g=a(t,(0,gap),(6,3),(12,0),(40.5,0),(42,14),(44,8),(46,33),(48,104),(51,147),(54,159),(59,161),(64,154),(68,160),(72,163),(76,155),(80,161),(84,147),(88,58),(91,2),(93,gap))
    r=a(t,(40.5,0),(42,7),(44,5),(46,27),(48,86),(51,149),(55,156),(60,159),(64,151),(69,158),(72,161),(76,152),(80,161),(84,154),(88,49),(91,0))
    tuck=ease(t,35,40)-ease(t,82,87)
    follow=ease(t,6,16)-ease(t,84,90)
    f=box((x,y,z,pitch,roll,yaw),g,r,follow,.24*tuck)
    if 37<=t<=84:
        limit=-2.4-meshes[1].skin(f)[:,1].min()
        if limit>0:
            for b,(pos,M) in f.d.items():
                if b!='root':f.d[b]=pos+Y*limit,M
    ground=max(0,-meshes[1].skin(f)[:,2].min())
    if 40.5<=t<83:
        ground=-meshes[1].skin(f)[:,2].min()
    if ground:
        for b,(pos,M) in f.d.items():
            if b!='root':f.d[b]=pos+Z*ground,M
    soft(f,c(t,(0,*shy),(18,0,0,1,4,4,1),(35,0,0,1,5,4,1),(40,0,0,-2,-4,3,0),(44,0,0,2,5,-3,-1),(52,3,6,5,4,-4,-9),(60,6,10,-13,-17,-7,2),(65,2,4,3,6,-1,5),(72,5,7,-10,-14,2,8),(77,2,4,6,7,2,9),(83,6,10,-10,-13,4,1),(87,1,1,4,5,3,0),(93,*shy)),c(t,(0,0,.239),(20,-.5,0),(38,0,0),(42,5,.9),(53,2,0),(62,4,-.5),(73,2,.5),(85,4,0),(89,-1,0),(93,0,.239)))
    for k,s in S.items():
        blend=ease(t,45.7+(s<0)*.15,51.8)-ease(t,84,88.5)
        if blend:
            # Put the heel of the palm on the floor, fingers towards the plinth.
            pos,Q=f.d['case']
            handX=.335*s
            handZ=1.174+.039*s
            handY=(.054-pos[2]-Q[2,0]*handX-Q[2,2]*handZ)/max(.64,Q[2,1])
            hoverY=a(t,(45,-.29),(49,-.59),(52,-1.4),(83,-1.4),(86,-.63),(89,-.26))
            handY=max(handY,hoverY)
            if s<0:handY-=.24*(1-blend)
            restHand=f.d['hand'+k][1]
            reach(f,k,(.335,handY,handZ,.69,.11,-.55,.85,-.21,-.58),blend,thumb=v(.5,0,.84))
            if blend>0:
                # Roll palms parallel to the floor under load.
                name='hand'+k
                direction=unit(v(s*.85,.58,0))
                p,M=f.d[name]
                base=axes(direction,v(s*.58,-.85,0))@rest[name][1].T
                base=interpolate(Q@rx(-90)@base,base,ease(blend,.6,1))
                mid=Q@axes(v(.12*s,-1,-.24),Z)@rest[name][1].T
                if k=='R':
                    f.d[name]=p,interpolate(restHand,mid,2*blend) if blend<.5 else interpolate(mid,base,2*blend-1)
                else:f.d[name]=p,interpolate(restHand,base,blend)
        if t<=33.5 or t>=87:
            angle=a(t,(0,0),(9,0),(18,-24.7),(30,-25.4),(33.5,0))
            if t>=87:angle=0
            pos,M=polar(k,angle)
            if t<=33.5:pos=pos+game('tip',t)*Y
            f.leg(k,pos,M,pole=rx(angle)@v(.13*s,-1,0))
        elif 40<=t<=82:tuckleg(f,k,1)
        else:
            w=ease(t,33.5,40)-ease(t,82,87)
            pos,Q=f.d['case']
            start=foot(k)+(.33333333*Y if t<40 else O)
            target=mix(start,pos+Q@v(.196*s,.018,.084),w)
            target[2]+=.035*sin(w*pi)
            sc=1-.625*tuck
            target=mix(target,pos+Q@v(.196*s,.018,-.35+.434*tuck),sin(w*pi))
            f.leg(k,target,rx(pitch*w)@rz(4*s*(1-w)),scale=sc,pole=Q@v(.13*s,-1,0))
    return f
def fall(t):
    # Acceleration comes from behind. The legs trail over the plinth,
    # then alternately paw the air. Roll onto the long edge before rising.
    p=a(t,(0,idle[3]),(3,14),(7,24),(11,22),(15,30),(17.5,37),(19,49),(20,67),(21,90),(22.8,85),(25,90),(27,88.6),(30,90),(90,90),(98,88),(103,81),(108,56),(113,7),(115,-6),(118,4.6),(120,idle[3]))
    roll,u=c(t,(0,*idle[4:]),(4,-6,-8),(8,-8,-11),(14,6,7),(18,2,4),(21,0,0),(24,-2,-1),(28,0,0),(90,0,0),(93,-4,0),(97,17,0),(102,72,0),(104,76,2),(107,61,3),(113,7,1),(115,-5,-4),(120,*idle[4:]))
    x,y,z=c(t,(0,*idle[:3]),(4,-.062,-.114,.492),(8,-.073,-.183,.543),(13,.056,-.165,.549),(18,.02,-.243,.47),(21,0,-.286,.34),(90,0,-.286,.34),(94,-.032,-.286,.34),(98,.107,-.286,.34),(103,.439,-.276,.38),(107,.35,-.175,.411),(113,.092,.012,.513),(116,-.024,.048,.45),(120,*idle[:3]))
    g=a(t,(0,gap),(4,23),(7,93),(12,151),(16,149),(19,162),(21,173),(23,159),(25,171),(29,167),(40,170),(78,169),(90,169),(95,179),(102,177),(107,163),(112,74),(117,2),(120,gap))
    r=a(t,(0,0),(5,24),(9,123),(13,162),(17,159),(21,169),(23,163),(25,171),(29,169),(90,169),(96,140),(102,111),(107,130),(113,41),(116,0))
    d=(x,y,z,p,roll,u)
    follow=ease(t,1,8)-ease(t,109,116)
    f=box(d,g,r,follow)
    lo=-meshes[1].skin(f)[:,2].min()
    if lo>0 or 21<=t<=107:
        f=box((x,y,z+lo,p,roll,u),g,r,follow)
    soft(f,c(t,(0,*shy),(5,0,0,-5,-7,2,-6),(11,9,12,-13,-19,8,-14),(16,13,14,-13,-18,-7,12),(19,6,5,-5,-6,-4,16),(21,1,1,2,2,-3,19),(24,2,4,-2,-5,-1,18),(28,1,0,0,3,-4,24),(44,1,0,0,4,-5,27),(87,1,0,0,4,-5,27),(97,0,0,-1,-1,6,15),(105,1,2,-3,-4,9,6),(110,4,4,-4,-8,-6,0),(116,0,0,1,5,-4,-2),(120,*shy)),c(t,(0,0,.239),(6,4,.8),(13,-.6,-.4),(19,.3,.5),(23,4,.2),(32,1,.2),(91,1,0),(103,.3,-.7),(114,3,.7),(120,0,.239)))
    for k,s in S.items():
        when=t-(1.4 if s<0 else 0)*(1-ease(t,15,20))
        w=ease(when,4.5,9)-ease(t,106,113)
        if w:
            row=c(when,(5,*(hover if s>0 else low)),(10,.534,-1.031,1.28+s*.24,.63,.01,-.56,.24,-1,.21*s),(14,.617,-1.198,1.61-s*.12,.71,.04,-.38,-.22,-1,.13),(17,.76,-1.105,1.34-s*.17,.74,.08,-.56,.56,-1,.16),(19,.78,-.637,1.143-s*.142,.42,.04,-.78,.95,-.12,-.25),(21,.69,-.341,1.11-s*.14,.28,.13,-.69,.9,-.05,-.4),(24,.728,-.374,1.14-s*.14,.26,.14,-.7,1,0,-.54),(30,.74,-.336,1.119-s*.14,.25,.11,-.75,.84,0,-.59),(90,.753,-.336,1.102-s*.14,.25,.11,-.75,.84,0,-.65),(96,.59,-.381,1.082,.47,.04,-.58,.23,.08,-1),(103,.32,-.523,.97,.45,.16,-.61,-.41,-.21,-.88),(109,.258,-.462,1.109,.6,0,-.6,-.55,-.8,-.26))
            flat=(.307,-.32,1.393-s*.014,.36,-.12,-.82,.32,-.09,.95)
            laid=ease(t,17,20.8)-ease(t,97,105)
            row=mix(row,flat,laid)
            row[6]+=.24*sin(pi*laid)
            row[0]-=.06*sin(pi*laid)+.029*ease(t,92,96)*(1-ease(t,98,104))
            row[1]+=.005*ease(t,92,96)*(1-ease(t,98,104))
            row[7]-=.45*sin(pi*laid)+.29*(1-laid)*ease(t,85,95)
            reach(f,k,row,w,mix(Z,v(-.97,0,.26),laid))
        kick=a(t-(5.6 if s<0 else 0),(20,0),(24,.75),(28,.05),(33,1),(38,.12),(42,.87),(47,.03),(51,.64),(56,.08),(62,.51),(68,.09),(74,.23),(83,.04),(90,0))
        if t<=15 or t>=114:
            angle=a(t,(0,0),(3,4),(7,22),(12,17),(15,26),(18,33),(114,0))
            pos,M=polar(k,angle)
            f.leg(k,pos,M,pole=rx(angle)@v(.13*s,-1,0))
        else:
            w=ease(t,15,21)-ease(t,107,114)
            pos,Q=f.d['case']
            back=.135+.324*kick
            target=pos+Q@v(s*(.267+.048*kick),back,-.458+.215*kick)
            start,M=polar(k,26 if t<21 else 0)
            ang=26 if t<21 else 0
            ori=ry(roll*w)@rx(mix(ang,p+11+27*kick,w))@rz(4*s+9*w*s)
            goal=mix(start,target,w)
            sole=meshes[0]
            points=sole.V[sole.main==names.index('foot'+k)]-legrest(k)[2]
            goal[2]=max(goal[2],-(points@ori[2]).min()+.001)
            f.leg(k,goal,ori,pole=Q@v(.18*s,-1,-.58))
    return f
# Seated branch. Both ankles arrive by separate arcs and stay planted across
# the execution and the first part of the pickup.
seat=(.019,.022,0,0,0,1.5)
free=(18,11,-23,-19,-9,4)
sunk=(1,3,24,31,24,-34)
limp=(.409,-.766,.599,.53,-.13,-.54,.21,-.2,-1)
curl=(.204,-.29,1.035,.53,-.05,-.75,-.98,-.01,.12)
def settle_hips(f,angle):
    p,M=f.d['hips']
    f.d['hips']=p+M@Y*(angle*.001),M@rx(angle)
def sitting(f,w,k):
    s=S[k]
    # Retire the slippers through the underside first. Lift the toes
    # inside the case, then ease the heels out across the apron moulding.
    W,Q=f.d['case']
    final=v(.33*s+.019,-.436+.008*s,.145)
    seated=rz(29*s)@rx(-24)
    target=c(w,(0,.211,0,-.284,1,0),(.27,.19,.017,.012,.495,3),(.437,.188,.001,.112,.409,-2),(.562,.192,-.149,.19,.497,-18),(.735,.226,-.314,.253,.769,-33),(.89,.27,-.404,.206,.935,-29),(1,.33,-.45,.145,1,-24))
    x,y,z,sc,ang=target
    goal=W+Q@v(s*x,y,z)
    u=ease(w,0,.28);v2=ease(w,.86,1)
    goal=mix(mix(foot(k),goal,u),final,v2)
    rot=interpolate(interpolate(shoe(k),Q@rz(s*(4+18*w))@rx(ang),u),seated,v2)
    h=(1-ease(w,.1,.32))*ease(w,0,.14)
    goal[2]=max(goal[2],.115*sc+.054*h)
    pole=Q@v(s*(.13+.24*w),-1,1.84*ease(w,.39,.76))
    f.leg(k,goal,rot,scale=sc,pole=pole)
def opened(t):
    d=c(t,(0,*idle),(5,.039,.027,.501,-4,5,6),(10,.118,.024,.383,1,12,8),(14,-.042,-.044,.276,6,-4,-2),(17,.001,.009,.001,0,0,0),(19,.024,.041,.083,-4,3,3),(22,.017,.023,.001,0,0,1.5),(24,.021,.024,.019,.8,-.8,1.7),(26,*seat))
    g=a(t,(0,gap),(6,14),(11,59),(15,115),(19,135),(26,171),(35,138),(42,154),(53,147),(66,149))
    r=a(t,(0,0),(7,4),(12,62),(15,111),(17,122),(24,167),(32,131),(42,147),(54,139),(66,142))
    f=box(d,g,r,follow=ease(t,5,10)-ease(t,14,17),tuck=a(t,(6,0),(10,.186),(12,.29),(14,.268),(17,.195),(19,.262),(22,.195)))
    settle_hips(f,a(t,(11,0),(14,-23),(15,-24),(17,-12),(19,-24),(22,-12)))
    soft(f,c(t,(0,*shy),(9,0,0,-2,-5,-9,-8),(15,2,1,-5,-7,-7,-9),(19,4,6,6,12,7,-4),(23,3,5,2,9,-5,5),(32,12,16,4,13,-2,9),(42,17,23,9,16,6,4),(49,19,22,-1,2,4,0),(57,20,17,-19,-24,-6,1),(63,19,12,-24,-20,-10,4),(66,*free)),c(t,(0,0,.239),(9,0,-.7),(15,3,.6),(20,5,-.4),(27,.3,1.1),(38,2,0),(66,1,.5)))
    for k,s in S.items():
        w=a(t,(7+.65*s,0),(10+.37*s,.227),(12+.31*s,.431),(14.6+.23*s,.741),(17,1),(19,.867),(22,1))
        sitting(f,w,k)
        u=t+s*1.7*(1-ease(t,43,66))
        row=c(u,(10,*(hover if s>0 else low)),(18,.368,-.589,1.13+s*.22,.51,.03,-.54,-.36,-1,.36),(24,.581,-.734,1.021+.13*s,.44,.05,-.72,.67,-.81,-.08),(32,.546,-.863,.793+.04*s,.43,.09,-.65,.63,-.47,-.89),(43,.422,-1.01,.511,.41,.09,-.67,.19,-.21,-1),(52,.412,-.871,.61,.58,-.06,-.47,-.02,-.29,-1),(66,*limp))
        reach(f,k,row,ease(u,10,19))
    return f
def collapse(f,amount):
    Q=f.d['case'][1]
    for n in ['spine','chest','neck','head','armL','armR','foreL','foreR','handL','handR']:
        p,R=f.d[n]
        f.d[n]=p+Q@v(-.012,-.012,-.212)*amount,R
    return f
def killed(t):
    f=box(seat,a(t,(0,149),(18,149),(22,154),(27,147),(37,149),(48,149)),a(t,(0,142),(18,142),(23,148),(28,141),(48,142)),tuck=.195)
    settle_hips(f,-12)
    soft(f,c(t,(0,*free),(12,18,12,-21,-22,-8,3),(17.9,18,11,-20,-21,-8,3),(19.9,6,1,-11,-23,-12,-6),(22,7,4,-9,-22,-16,-10),(26,9,9,1,-9,-11,-8),(31.5,9,10,4,-4,-9,-7),(34,14,18,9,9,1,0),(37,14,27,14,18,9,-6),(42,6,13,19,27,13,-13),(47,*sunk)),c(t,(0,1,.5),(17,1,.5),(23,3,-.5),(30,.1,.7),(35,1,.5),(42,3,.4),(48,0,0)))
    for k,s in S.items():
        sitting(f,1,k)
        u=t-s*.78*(ease(t,18,22)-ease(t,42,47))
        reach(f,k,c(u,(0,*limp),(18,.36,-.722,.688,.28,-.14,-.56,.14,-.26,-1),(21,.695,-.631,.92,.66,.03,-.54,.78,-.68,-.53),(25,.488,-.732,1.041,.69,.02,-.51,.14,-.91,-.24),(31.5,.233,-.73,1.225+.079*s,.69,.04,-.45,-.95,-.21,.31),(35,.183,-.712,1.122+.074*s,.67,.04,-.46,-.91,.01,.38),(40,.186,-.604,1.211+.065*s,.6,.01,-.61,-1,.04,.25),(47,.191,-.368,1.295+.084*s,.53,-.05,-.75,-.98,-.01,.12)))
    return collapse(f,ease(t,34,47))
def rise(t):
    d=c(t,(0,*seat),(6,*seat),(11,*seat),(13,.032,.022,.042,-3,2,3),(16,.017,-.018,.342,4,3,1),(21,-.048,-.022,.535,4,-5,-3),(24,-.022,.025,.496,-3,-2,-2),(28,-.016,-.024,.443,5,-.5,1),(33,*idle))
    g=a(t,(0,149),(7,153),(14,125),(19,98),(24,24),(26,1),(29,12),(33,gap))
    r=a(t,(0,142),(7,149),(14,118),(19,89),(24,0),(26,7),(30,0))
    f=box(d,g,r,follow=ease(t,9,13)-ease(t,16,20),tuck=a(t,(4,.195),(8,.289),(11,.314),(13,.292),(15,.213),(18,.074),(21,0)))
    settle_hips(f,a(t,(4,-12),(8,-22),(10,-24),(13,0)))
    soft(f,c(t,(0,*sunk),(5,6,7,18,25,16,-15),(12,11,9,-1,-5,8,-11),(16,6,6,-9,-14,-5,3),(23,-.4,0,-1,1,-3,2),(27,.2,.2,2,5,-5,-6),(33,*shy)),c(t,(0,0,0),(10,4,.4),(19,1,-.6),(27,1,.2),(33,0,.239)))
    for k,s in S.items():
        w=a(t,(4+.5*s,1),(8,.804),(10.5+.25*s,.66),(13+.36*s,.46),(15+.4*s,.272),(20+s,0))
        sitting(f,w,k)
        reach(f,k,c(t,(0,.191,-.368,1.295+.084*s,.53,-.05,-.75,-.98,-.01,.12),(5,.226,-.397,1.088+.061*s,.69,.01,-.53,-1,-.12,.31),(11,.382,-.622,1.118,.6,.04,-.57,-.23,-1,.24),(17,.345,-.52,1.187+s*.21,.59,.02,-.74,-.47,-1,.09),(21,*(hover if s>0 else low))),1-ease(t,18,24))
    return collapse(f,1-ease(t,4,14))
def die(t):
    d=c(t,(0,*idle),(10,.017,.009,.461,-1,1,1),(27,.027,-.014,.476,2,2,1),(44,.001,0,.451,1,0,0),(50,.001,0,.451,1,0,0),(56,-.039,.01,.397,-2,-5,-2),(60,.011,0,.298,1,2,.5),(64,0,0,0,0,0,0),(66,.026,.003,.064,-1,5,2),(69,.001,0,.002,0,0,1),(75,-.032,0,.031,0,-3.25,-1),(80,-.032,0,.031,0,-3.25,-1))
    g=a(t,(0,gap),(6,19),(13,70),(18,75),(21,68),(32,25),(39,9),(43,6),(47,6),(52,0))
    r=a(t,(0,0),(7,9),(14,65),(18,71),(21,62),(31,18),(39,0))
    w=ease(t,54,64)
    f=box(d,g,r,follow=w,tuck=.24*w,ground=t>=69)
    soft(f,c(t,(0,*shy),(10,1,1,1,4,4,-9),(17,4,6,4,5,2,-5),(25,3,4,6,8,-5,7),(34,.4,.5,5,9,-8,0),(41,0,0,3,5,-5,-4),(50,0,0,3,7,-6,-3),(64,0,0,1,3,-5,-4),(72,0,0,2,5,-7,-3)),c(t,(0,0,.239),(38,1,.3),(52,0,0),(61,3,.5),(67,0,-.5),(76,0,0)))
    for k,s in S.items():
        blend=ease(t,6+(k=='R'),15)-ease(t,24 if s<0 else 31,31.5 if s<0 else 39)
        theta=g if s>0 else r
        grip=v(.509,-.28,1.06)+rz(theta)@v(-.30,.151,.224+.021*s)
        finger=rz(theta)@v(-1,-.32,.12*s)
        if s<0 and blend>0:
            grip[1]-=min(.32,.122*sin(pi*blend)/blend)
            grip[0]+=.026*(1-blend)
            finger[0]-=.22*(1-blend)
        reach(f,k,(*grip,.62,.02,-.64,*finger),blend)
        if t>=64:tuckleg(f,k,1)
        else:
            f.leg(k,mix(foot(k),v(s*.196,.018,.084),w),rz(4*s*(1-w)),scale=1-.625*w)
    return f
tracks=dict(zip(DUR,[notice,gulp,hold,slam,tip,fall,whirl,hurt,opened,killed,rise,die]))
def tidy(f,name,t):
    # Preserve an anatomical pole as the cabinet rolls through 90 degrees.
    Q=f.d['hips'][1]
    d=motion_idle
    for k in S:
        for bone,end in [('leg','shin'),('shin','foot')]:
            j=bone+k
            pos,A=f.d[j]
            sc=np.linalg.norm(A[:,0])
            axis=rest[j][1][:,0]
            def align(M):return swing(axis,M@axis)
            R=align(Q.T@A/sc)
            initial=d.d[j][1]
            twist=align(initial).T@initial
            f.d[j]=pos,sc*(Q@R@twist)
    return f
motion_idle=motion('idle',0)
def act(name,t):
    if t==0:
        if name=='notice':return motion('wait',0)
        if name=='killed':return tidy(opened(66),'open',66)
        if name=='rise':return tidy(killed(48),'killed',48)
        if name=='gulp-hold':return tidy(gulp(39.6),'gulp',39.6)
        return motion('idle',0)
    if t==DUR[name]:
        if name=='gulp-hold':return tidy(gulp(69),'gulp',69)
        if name not in ('open','killed','die'):return motion('idle',0)
    return tidy(tracks[name](t),name,t)
