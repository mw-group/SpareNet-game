from sculpt import *
lengths={'stay':180,'talk':120,'flinch':36,'lifts':90,'holds':150,'talk2':120}
def arm(f,k,wrist,d,ear=0,carry=0):
    s=sides[k]
    C=f.rot('chest')
    f.attached('shoulder'+k,C@yaw(-s*17)@lean(s*mix(-5,6,carry)))
    un,fn,hn='arm'+k,'fore'+k,'hand'+k
    f.attached(un)
    a=f.pos(un)
    pole=mix(v(1.36*s,-.95,-.66+1.72*ear),C@v(.78*s,-.17,-1.25),carry)
    # Ease into the extension limit so the tucked elbows do not pop on a reach.
    reach=norm(wrist-a)
    if reach>.566:
        wrist=a+unit(wrist-a)*(.566+.014*np.tanh((reach-.566)/.014))
    elif reach<.162:
        wrist=a+unit(wrist-a)*(.162+.021*np.tanh((reach-.162)/.021))
    elbow,b,r1,r2=ik(a,wrist,pole,.315,.267,154)
    def rotate(n,p,dir,ref):
        up=v(.642788*s,0,.766044)
        f.d[n]=(p,axes(dir,ref)@axes(bones[n][2]-bones[n][1],up).T)
    rotate(un,a,elbow-a,v(s*(1-.88*ear),.97+.09*ear,.82+.29*ear))
    rotate(fn,elbow,b-elbow,v(s,.42,-.12))
    rotate(hn,b,d,mix(v(s,0,0),C@v(s,0,0),carry))
    f.attached('grip'+k);f.attached('fingers'+k)
    # loose cuff rotates around the wrist, partially following the hand
    blend=.75+.15*carry
    U=unit(mix(unit(b-elbow),unit(d),blend))
    rn=axes(U,mix(v(s,.06,0),C@v(s,0,0),carry))@axes(bones[hn][2]-bones[hn][1],v(.642788*s,0,.766044)).T
    f.d['grip'+k]=(b+rn@(rest['grip'+k][0]-rest[hn][0]),rn)
    f.errors[k]=norm(b-wrist)
def torso(f,base,ch,head,ear,cheek):
    x,y,z,p=base
    yaw0,pc,roll=ch
    H=yaw(yaw0*.22)@pitch(p)
    S=yaw(yaw0*.65)@pitch((pc+p)*.5)@lean(roll*.46)
    C=yaw(yaw0)@pitch(pc)@lean(roll)
    a,b,c=head
    N=yaw(.50*a+.50*yaw0)@pitch(.17*b+.83*pc+25-ear*7+cheek*71.7)@lean(.36*c)
    Q=yaw(a)@pitch(b)@lean(c)@yaw(83*ear-27*cheek)
    f.trunk(v(x,y,z),H,S,C,N,Q)
    f.d['cape1']=(f.pos('chest'),C)
    f.d['cape2']=(v(x*.3,.228-.41*(.84-z)+y*.25,z+.027),I)
    f.d['skirtF']=(v(0,0,0),I)
    f.d['skirtB']=(v(x,y,z),pitch(3+.11*p))
def palette(f):
    D={}
    for n,(pos,rot) in f.d.items():
        r=rest[n][0] if n in rest else rest[{'cape1':'chest','cape2':'hips','skirtB':'hips','skirtF':'root'}[n]][0]
        D[n]=np.column_stack((rot,pos-rot@r))
    return D
# Original poses in metres. Each station is hips, pelvis pitch, chest yaw/pitch/roll.
# Gaze is delayed independently. The shoulder, elbow and fingers solve back
# from separate hand curves. A silent count at each loop seam keeps C1.
wait=(-.012,-.085,.846,16, -4,39,3)
ask=(.005,-.09,.67,35, -1,67,1)
waithead=(2,-7,11)
askhead=(0,9,-7)
upright=(.012,.005,.936,0, -3,3,-2)
proud=(1,11,-8)
crouch=(0,.266,.472,90, 0,90,0)
floorGaze=(1,53,-2)
bodyKeys={
'stay':[(0,*wait),(9,*wait),(24,.011,-.105,.644,41,5,69,3),(37,-.013,-.077,.662,40,-6,68,1),
    (53,0,-.055,.641,44,4,71,3),(69,.012,-.025,.53,73,2,97,0),
    (79,.013,-.043,.5075,92,0,98,0),(99,.013,-.043,.5075,92,0,98,0),
    (110,.004,-.091,.588,59,0,84,0),(133,-.043,-.111,.861,13,-11,32,2),
    (144,-.052,-.106,.852,15,-16,36,-1),(155,-.051,-.102,.848,15,-16,36,-1),(176,*wait),(180,*wait)],
'talk':[(0,*ask),(6,*ask),(23,-.018,-.081,.835,14,5,37,1),(34,-.031,-.08,.854,15,8,30,-3),
    (46,-.029,-.075,.837,17,6,35,-2),(62,.023,-.075,.812,18,-7,42,4),
    (78,.031,-.071,.827,16,-5,38,4),(94,.009,-.092,.818,19,1,42,-1),
    (102,.006,-.104,.784,21,2,48,1),(116,*ask),(120,*ask)],
'flinch':[(0,*ask),(5,-.107,-.113,.691,34,-11,63,-8),(12,-.14,-.093,.61,40,-6,71,2),
    (17,-.133,-.087,.614,39,-5,71,1),(27,.004,-.079,.644,40,0,72,1),(36,*ask)],
'lifts':[(0,*ask),(6,*ask),(16,.014,-.042,.595,53,-3,72,-1),
    (27,0,.175,.485,83,0,88,0),(34,*crouch),(42,*crouch),
    (49,0,.249,.535,83,0,86,0),(68,-.022,.005,.802,24,1,35,3),
    (82,.013,.002,.941,-2,-3,1,-2),(90,*upright)],
'holds':[(0,*upright),(9,*upright),(32,.023,-.009,.92,3,-5,8,-2),(64,.018,-.012,.91,4,-4,9,-3),
    (83,-.052,-.006,.916,3,-1,8,-4),(103,-.042,-.014,.901,6,0,11,-3),
    (129,.021,-.009,.925,1,-4,6,-1),(146,*upright),(150,*upright)],
'talk2':[(0,*upright),(7,*upright),(24,.021,-.013,.925,4,-3,6,-3),
    (49,.024,-.018,.917,5,-5,9,-3),(66,-.018,-.021,.922,4,3,7,1),
    (83,-.029,-.011,.931,2,3,4,2),(98,-.019,-.008,.918,5,1,6,1),(116,*upright),(120,*upright)]}
eyeKeys={
'stay':[(0,*waithead),(9,*waithead),(22,5,44,9),(42,-7,47,3),(56,6,54,1),
(79,0,89,0),(99,0,89,0),(109,-4,65,0),(127,-34,22,-7),(139,-41,32,-9),(155,-41,32,-9),(168,1,-10,8),(177,*waithead),(180,*waithead)],
'talk':[(0,*askhead),(6,*askhead),(20,2,-5,-4),(36,14,6,4),(44,11,4,2),
(55,0,-8,12),(71,0,-4,11),(84,9,24,6),(96,3,19,-1),(106,-1,0,-6),(117,*askhead),(120,*askhead)],
'flinch':[(0,*askhead),(6,-20,3,-14),(13,-4,31,-5),(20,2,7,-8),(27,0,29,-6),(36,*askhead)],
'lifts':[(0,*askhead),(6,*askhead),(19,-5,39,-3),(34,*floorGaze),(44,*floorGaze),(62,2,33,2),(75,-1,22,-2),(84,1,7,-9),(90,*proud)],
'holds':[(0,*proud),(10,*proud),(32,2,54,4),(47,0,61,5),(100,0,61,5),(112,1,58,2),(132,0,21,-6),(146,*proud),(150,*proud)],
'talk2':[(0,*proud),(6,*proud),(28,3,44,4),(37,2,40,3),(49,1,49,3),(60,2,44,2),(73,-3,-7,-8),(89,-2,-4,-6),(99,-2,1,-9),(115,*proud),(120,*proud)]}
def hands(name,t,s):
    # wrist and direction of the fingertips
    knee=(s*.158,.313+s*.009-.027*(s>0),.725+s*.006,-s*.17,-.152,-1)
    top=(s*.105,.505+s*.034,.448,-s*.07,.07,-1)
    dig=(s*.263,.495,.189,-s*.595,.793,-.102)
    if name=='stay':
        near=(s*.204,.645+s*.052,.465,-s*.14,.14,-1)
        if s==1:
            return curve(t,[(0,*knee),(10,*knee),(18,.16,.408,.553,-.15,.51,-1),
            (27,.098,.592,.420,.08,.975,-.16),(39,-.031,.594,.420,.08,.975,-.16),
            (51,.10,.597,.422,.08,.975,-.16),(60,.199,.665,.495,-.1,.12,-1),
            (76,*near),(100,*near),(114,.13,.47,.484,-.11,.09,-1),
            (136,*knee),(180,*knee)])
        return curve(t,[(0,*knee),(11,*knee),(21,-.15,.396,.532,.11,0,-1),(29,-.145,.445,.447,.17,.04,-1),(54,-.145,.445,.447,.17,.04,-1),(74,*near),(103,*near),(114,-.182,.443,.451,.14,.04,-1),(134,*knee),(180,*knee)])
    if name=='talk':
        if s==1:
            return curve(t,[(0,*top),(7,*top),(18,.234,.477,.834,-.27,.72,-.72),
            (29,.365,.517,1.251,-.18,.8,.58),(38,.353,.498,1.225,-.19,.88,.49),
            (49,.178,.513,1.125,-.25,1,.33),(55,.159,.502,1.113,-.24,.91,.26),
            (67,.425,.49,1.2,-.193,.96,.48),(73,.408,.47,1.167,-.2,.92,.43),
            (86,.166,.579,1.023,-.09,.89,.21),(95,.179,.603,1.061,-.08,.89,.26),
            (106,.18,.508,.716,-.23,.53,-.83),(117,*top),(120,*top)])
        return curve(t,[(0,*top),(10,*top),(25,-.168,.356,.778,.18,.48,-.71),
            (41,-.13,.432,.94,.13,.83,-.26),(65,-.19,.353,.881,.17,.71,-.66),
            (73,-.164,.398,.917,.38,.763,-.32),(85,-.0815,.556,1.022,1,.08,-.05),
            (95,-.040,.474,1.057,.89,.32,-.1),(106,-.174,.42,.728,.19,.33,-.86),(115,*top),(120,*top)])
    if name=='flinch':
        return curve(t,[(0,*top),(6,-.077+s*.147,.47+s*.04,.56-s*.036,-s*.09,.12,-1),
        (12,*top),(36,*top)])
    if name=='lifts' and t<36:
        return curve(t,[(0,*top),(8,*top),(14,s*.213,.486,.449,-s*.04,.14,-1),
        (20,s*.288,.466,.345,-s*.19,.39,-.93),(28,s*.279,.49,.222,-s*.43,.68,-.42),(36,*dig)])
    return np.array(dig)
def pose(name,t):
    f=Frame()
    dur=lengths[name]
    def val(keys,delay=0):
        return curve(max(0,min(t-delay,dur)),keys)
    B=val(bodyKeys[name])
    delay=2*smooth(t/6)*smooth((dur-t)/6)
    C=val(bodyKeys[name],delay)[4:]
    E=val(eyeKeys[name],delay*.78)
    ear=val([(0,0),(55,0),(79,1),(99,1),(121,0)],2)[0] if name=='stay' else 0
    cheek=val([(0,0),(12,0),(41,1),(102,1),(137,0)])[0] if name=='holds' else 0
    torso(f,B[:4],C,E,ear,cheek)
    step=z=0
    if name=='flinch':
        step,z=val([(0,0,0),(3,.039,.027),(8,.16,0),(17,.16,0),(22,.086,.033),(27,0,0)])
    if name=='holds':
        step,z=val([(0,0,0),(62,0,0),(68,.013,.012),(77,.055,0),(102,.055,0),(111,.026,.013),(121,0,0)])
    # The hem trails the high part of the coat
    x,y=val(bodyKeys[name],delay*2)[:2]
    sway=.09*(B[0]-x)
    f.d['skirtF']=(v(.21*x+sway,.114*y,.005),yaw(C[0]*.28)@lean(-sway*30))
    if name=='lifts':
        p,r=f.d['cape2']
        f.d['cape2']=p-Y*val([(0,0),(46,0),(58,.092),(74,0)])[0],r
        p,r=f.d["skirtB"]
        f.d["skirtB"]=p-Y*val([(0,0),(50,0),(66,.03),(81,0)])[0],r
    carry=1 if name in ('holds','talk2') else smooth((t-19)/17) if name=='lifts' else 0
    for k,s in sides.items():
        planted(f,k,s*.128-step*(s<0),s*.025,s*13,z=z*(s<0))
        g=hands(name,t,s)
        w,d=g[:3],g[3:]
        if name in ('holds','talk2') or name=='lifts' and t>=36:
            M=f.rot('chest')@pitch(-90)
            w=f.pos('chest')+f.rot('chest')@loadOffset+M@(w-boxPos)
            d=M@d
        arm(f,k,w,d,ear,carry)
        drag=0
        if s==1 and name=='talk':
            drag=val([(0,0),(25,0),(47,.047),(73,.106),(83,.106),(96,-.016),(114,0)])[0]
        if s==1 and name=='stay':
            drag=val([(0,0),(18,0),(26,.049),(51,.049),(61,0)])[0]
        if drag:
            n='grip'+k
            f.d[n]=(f.pos(n)+drag*unit(d),f.rot(n))
    return f
