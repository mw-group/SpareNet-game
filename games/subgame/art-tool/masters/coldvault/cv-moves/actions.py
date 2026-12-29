def sight(p,pistol=False,kick=0):
    p.set('neck',rot(9+kick*1.3,-3,-4 if pistol else -9))
    p.set('head',rot(4-kick*2,0,-2 if pistol else -7))
def reload(p,name,t):
    pistol=name.startswith('pistol')
    # time, trigger x, distance forward, height from upper chest, muzzle pitch, yaw, bank
    if pistol:
        rest=(-.034,.567,.243,0,0,-2)
        keys=[(0,*rest),(.18,-.078,.357,.163,-27,14,29),(.34,-.105,.319,.145,-44,17,38),
              (.53,-.096,.345,.176,-39,14,35),(.59,-.094,.337,.198,-35,14,31),(.7,-.063,.381,.158,-17,4,12),
              (.79,-.087,.365,.155,-12,3,3),(.89,-.053,.49,.201,-6,0,1),(1,*rest)]
    else:
        rest=(-.058,.336,.193,0,0,-2)
        keys=[(0,*rest),(.155,-.104,.316,.09,-18,25,34),(.29,-.098,.301,.063,-27,28,43),
              (.46,-.119,.308,.064,-23,20,40),(.59,-.142,.308,.086,-22,24,37),(.63,-.139,.299,.11,-18,22,33),
              (.72,-.108,.331,.106,-9,20,16),(.84,-.097,.304,.112,-5,16,10),(.94,-.063,.326,.178,-1,3,0),(1,*rest)]
    x,f,h,a,y,b=curve(t,*keys)
    k=ease(.01,.2,t)*(1-ease(.72,.98,t))
    p.set('neck',rot(9+9*k,-3,-(4 if pistol else 9)+8*k))
    p.set('head',rot(4+19*k,-7*k,-(2 if pistol else 7)+6*k))
    def support(pos,ori):
        if pistol:
            normal=pos+ori@pt(.032,-.016,-.014)
            hand=ori@rz(-23)@ry(19)@rx(-72)
            mag=pt(0,0,-.08)
            rack=pt(.018,.034,.076)
            path=[(0,0,0,0,0,0,.79),(.09,0,0,0,0,0,.79),(.19,.205,.213,-.071,-40,-14,.31),
                  (.30,.232,.10,-.221,-19,-23,.59),(.39,.214,.174,-.141,-48,-17,.84),
                  (.49,.087,.351,.024,-65,-21,.74),(.55,0,0,0,-69,-21,.78),
                  (.605,0,0,0,-66,-10,.78),(.66,.149,.37,.17,-99,-16,.42),(.72,0,0,0,-105,-26,.78),
                  (.786,0,0,0,-96,-30,.78),(.85,.096,.336,.19,-71,-32,.43),(.95,0,0,0,0,0,.79),(1,0,0,0,0,0,.79)]
            a0,a1,a2,a3=.09,.19,.85,.95
            lead=32;pole=(.48,-.42,-1)
        else:
            normal=pos+ori@pt(.003,.205,.072)
            hand=ori@ry(63)@rx(-83)
            mag=pt(.009,.124,-.065)
            rack=pt(.023,.033,.075)
            path=[(0,0,0,0,0,0,.74),(.075,0,0,0,0,0,.74),(.14,.145,.462,.024,-72,-21,.41),
                  (.208,0,0,0,-71,-12,.79),(.30,.192,.442,-.117,-48,-29,.78),
                  (.402,.244,.13,-.206,-15,-19,.55),(.46,.255,.166,-.164,-44,-21,.86),
                  (.55,.133,.391,-.047,-69,-21,.78),(.60,0,0,0,-79,-20,.85),(.647,0,0,0,-80,-19,.88),
                  (.7,.113,.432,.134,-81,-24,.4),(.75,0,0,0,-99,-26,.73),(.81,0,0,0,-96,-31,.72),
                  (.87,.087,.418,.169,-84,-12,.38),(.963,0,0,0,0,0,.74),(1,0,0,0,0,0,.74)]
            a0,a1,a2,a3=.075,.14,.87,.963
            lead=36;pole=(.28,-.45,-1)
        # Align magazine and charging gestures in the moving receiver's own space
        path2=[]
        for key in path:
            beat=key[0]
            if a0<beat<a3 and not any(key[1:4]):
                tip=mag if beat<.68 else rack-F*(.056 if beat>.77 else 0)
                xx,yy,zz=pos+ori@tip-p.p['chest2']
                key=(beat,xx,-yy,zz,*key[4:])
            path2.append(key)
        dx,df,dz,pitch,yaw,curl=curve(t,*path2)
        # Fill integration knots with actual grip coordinates to avoid pulling off the stock
        blend=ease(a0,a1,t)*(1-ease(a2,a3,t))
        target=p.p['chest2']+pt(dx,df,dz)
        if t<a1:target=p.p['chest2']+pt(*path[2][1:4])
        if t>a2:target=p.p['chest2']+pt(*path[-3][1:4])
        q=hand.slerp(rot(pitch,yaw,-4),blend)
        grip(p,1,normal.lerp(target,blend),q,mix(lead,21,blend),mix(9,4,blend),pole,curl,mix(.79 if pistol else .58,curl,blend))
    gun(p,pt(x,f,h),rot(a,y,b),'pistol' if pistol else 'rifle',support)
def draw(p,t):
    x,f,h,a,y,b=curve(t,(0,-.277,.002,-.298,79,-5,8),(.23,-.264,.065,-.117,71,-4,5),
        (.45,-.186,.232,.011,16,1,2),(.63,-.081,.351,.102,-3,3,1),(.88,-.036,.553,.233,-2,0,-2),(1,-.034,.567,.243,0,0,-2))
    def support(pos,ori):
        u=ease(.39,.7,t)
        goal=pos+ori@pt(.032,-.016,-.014)
        dx,df,dz=curve(t,(0,.19,.097,-.224),(.28,.115,.189,-.042),(.45,.072,.227,.032),(.69,.079,.294,.091))
        grip(p,1,(p.p['chest2']+pt(dx,df,dz)).lerp(goal,u),rot(-46,-28,7).slerp(ori@rz(-23)@ry(19)@rx(-72),u),18+14*u,5+4*u,(.48,-.42,-1),.43+.36*u)
    sight(p,True)
    gun(p,pt(x,f,h),rot(a,y,b),'pistol',support)
def knife(p,t,cut):
    breathing=0 if cut else sin(t*tau)
    if not cut:t=0
    x,f,h,a,y,b=curve(t,(0,-.248,.358,.041,45,-8,-8),(.24,-.451,.267,.189,24,-37,-28),
              (.405,-.307,.501,.238,38,-4,-41),(.56,-.012,.496,.145,66,25,-52),
              (.72,.139,.342,-.005,73,57,-30),(.856,-.116,.286,-.043,65,16,-6),(1,-.248,.358,.041,45,-8,-8))
    c=p.p['chest2']
    x+=.012*breathing;f+=.014*breathing;h+=.014*breathing
    a-=3*breathing;y+=2*breathing
    p.prop='knife'
    grip(p,-1,c+pt(x,f,h),rot(a-104,y+11,b),19+14*sin(pi*t),6+12*sin(pi*t),(1,-.64,-.62),.98,.87,rot(a,y,b))
    w=sin(pi*t)**2
    grip(p,1,c+pt(.106+.11*w,.349-.181*w-.014*breathing,.167+.015*w-.009*breathing),rot(-97+33*w,-27,-12),28-18*w,7,(.79,-.37,-1),.53,.32)
    p.set('head',rot(6,-7*sin(tau*t),3))
def throw(p,t):
    # release at 7.5 ticks
    x,f,h,a,y=curve(t,(0,-.191,.184,.144,-85,14),(.155,-.342,.025,.327,-146,-9),
       (.27,-.374,-.14,.381,-187,-22),(.356,-.342,.057,.584,-171,-13),(7.5/18,-.218,.349,.539,-141,7),
       (.53,-.076,.564,.273,-91,24),(.707,.059,.405,-.021,-53,37),(1,-.211,.217,-.181,-32,5))
    c=p.p['chest2']
    if t<7.5/18:p.prop='throw'
    grip(p,-1,c+pt(x,f,h),rot(a,y,-12),-9+40*ease(.2,.5,t),7+27*sin(pi*t)**2,(1,-.3,-.3),.9-.93*ease(.38,.465,t)+.46*ease(.65,.95,t))
    v=sin(pi*t)
    grip(p,1,c+pt(.112+.16*v,.33+.13*sin(tau*t),.107+.093*sin(tau*t)-.31*t),rot(-87+51*t,-14,0),21,6,(.78,-.58,-1),.31)
    p.set('head',rot(-7+13*t,3,4*v))
def upper(p,name,t):
    base(p)
    if name in ['rifle-fire','pistol-fire','rifle-hold','pistol-hold']:
        k=curve(t,(0,0),(.235,1),(.51,.48),(.816,-.063),(1,0))[0] if name.endswith('fire') else 0
        sight(p,name.startswith('pistol'),k)
        weapon(p,name.split('-')[0],k,sin(tau*t) if name.endswith('hold') else 0)
    elif name.endswith('reload'):reload(p,name,t)
    elif name=='carry-low':lowgun(p,t)
    elif name=='draw':draw(p,t)
    elif name.startswith('knife'):knife(p,t,name=='knife-cut')
    elif name=='throw':throw(p,t)
def aim(p,name):
    # Neutral legs. Neck and both clavicles share the final 13 degrees of the sight line.
    u=-1 if name=='aim-up' else 1
    for n,d in [('spine',14),('chest',28),('chest2',47),('neck',60),('clavicle.L',60),('clavicle.R',60)]:p.set(n,rx(d*u))
def work(p,t):
    # A short test press, sustained pressure, then back the drill out and inspect.
    push,tilt,lateral,head,roll=curve(t,
        (0,.06,4,-.009,16,-4),(.18,.92,0,0,19,-1),(.30,.59,1,0,20,4),
        (.45,1.,0,0,25,2),(.68,1.,0,0,23,0),(.78,.69,0,-.002,14,-4),
        (.89,0,8,-.03,9,-9),(1,.06,4,-.009,16,-4))
    # Keep the HD knee pad and the tip of the trailing boot on the floor.
    pad=.01036-.00070*push
    trunk(p,pt(-.041,-.109+.008*push,.457+pad),(6,-10,1),(17+8*push,-9+5*push,-5-2*push),(head,4*push-2,-3-roll*.65))
    p.solve(1,ankle(1,.195,.27,0,0,17)[0],pt(.48,1,0),rz(17),False,21)
    p.solve(-1,pt(-.206,-.535,.229095),pt(-.12,1,-.62),rot(83,-6),False,-6)
    c=pt(-.059+lateral,.343+.103*push,.784+.019*push+pad)
    q=rot(tilt,0,roll)
    grip(p,-1,c,q@rx(-76),29,6,(.68,-.35,-1),.87,.49,q)
    brace=ease(.68,.91,t)*(1-ease(.91,1,t))
    palm=c+q@pt(.048,.071,.069)+pt(.03,.088,.085)*brace
    grip(p,1,palm,ry(21)@rx(-97-16*brace),29,7,(.45,-.37,-1),.68-.4*brace,.49-.3*brace)
    p.prop='tool'
def mood(p,name,t):
    w=sin(t*tau);v=cos(t*tau)
    if name=='lost':
        trunk(p,pt(-.021+.005*v,-.144,.713+.009*w),(24,-3,2),(62-3*w,-5+2*v,0),(61-7*w,3+6*v,-3))
        feet={s:ankle(s,.227*s,.05*s-.01,0,0,8*s) for s in side}
        legs(p,feet,{s:16*s for s in side})
        for s in side:
            k=p.p['leg2'+side[s]]
            grip(p,s,k+pt(s*.015,.05,.053),rot(-38,-s*21,s*28),12,2,(.96,-.66,-.13),.23,.12)
    if name=='glad':
        val=curve(t,(0,.3),(.19,.97),(.34,.71),(.56,.95),(.82,.24),(1,.3))[0]
        base(p,t,0,1,-10+2*w,17-6*w,.02,.016*(1-val),4+11*w,.041)
        p.set('head',rot(-8-8*val,9*w,-4))
        grip(p,-1,p.p['chest2']+pt(-.316+.047*w,.164-.065*val,.384+.254*val),rot(-166+9*val,-9,-12),9,28+7*val,(.8,-.66,-.2),1.07,1.04)
        loose(p,1,2+8*w,19+4*v,9, .66)
    if name.startswith('stand-'):
        m=int(name[-1])
        base(p,t,0,1,-6 if m==1 else -4,4 if m==1 else 19,-.01 if m==1 else .013,.003,.5+9*w,(-.052 if m==1 else .034)+.009*v)
        if m==1:p.set('head',rot(3+w,8+10*sin(tau*(t-.1)),2+v))
        else:p.set('head',rot(-3+1.5*v,-11-13*sin(tau*(t+.1)),-2.8+1.2*w))
        lowgun(p,t,m)
def hit(p,name,t):
    s=1 if name=='hit-back' else -1
    u=curve(t,(0,0),(.24,1),(.5,.48),(.79,-.107),(1,0))[0]
    v=curve(t,(0,0),(.14,-.11),(.355,1),(.67,.13),(1,0))[0]
    base(p,t,0,0,s*13*u,11*u,0,.045*v,0,-.028*u)
    p.set('head',rot(2+s*(16*v-8*u),-6*v,-1+4*v))
    for i in side:loose(p,i,12*s*u+4*i*u,18+11*v,9*u,.37+.26*v,7*v)
def makepose(name,t):
    p=Pose()
    if name.startswith(('walk-','run-','crouch-')):gait(p,name,t)
    elif name in ['jump','air','land']:spring(p,name,t)
    elif name=='ladder':ladder(p,t)
    elif name in ['idle','crouch']:
        low=int(name=='crouch')
        base(p,t,low,1,look=3*sin(tau*t))
        for s in side:loose(p,s,low*11+s*1.7*sin(tau*t),18+37*low+1.8*sin(tau*t),3*low,.4+.06*cos(tau*t))
    elif name.startswith('aim-'):aim(p,name)
    elif name=='work':work(p,t)
    elif name.startswith('hit-'):hit(p,name,t)
    elif name in ['glad','lost','stand-1','stand-2']:mood(p,name,t)
    elif name.startswith('out-'):fall(p,name,t)
    else:upper(p,name,t)
    return p.finish()
