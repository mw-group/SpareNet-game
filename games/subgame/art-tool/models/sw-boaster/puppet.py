from math import pi
"""Controls in the hero's anatomical space, +X right, +Y towards the player."""
from rig import *
bone('cape1','chest',v(0,-.130,1.420),v(0,-.160,1.050),-Y)
bone('cape2','cape1',v(0,-.160,1.050),v(0,-.19,.79),-Y)
bone('skirtF','hips',v(0,.110,.980),v(0,.130,.55))
bone('skirtB','hips',v(0,-.120,.980),v(0,-.15,.55))
clips={'stay':180,'talk':120,'point':78,'flinch':36}
hip=v(0,.073,.462)
def basis(d,thumb,s):
    A=axes(d,thumb)
    return A[:,0],A[:,1],A[:,2]*s

def pose(name,t):
    f=Frame()
    duration=clips[name]
    def cv(*k,delay=0):
        return curve(t-delay,[(0,*([0]*len(k[0][1:]))),*k,(duration-delay,*([0]*len(k[0][1:])))])
    chest=neck=roll=turn=look=lift=sway=reach=shrug=brow=rock=tail=0.
    left=right=fold=pick=0
    forebeat=handbeat=leftfold=0
    if name=='talk':
        chest,sway=cv((4,0,0),(18,8,2),(27,6,3),(58,8,-1),(73,6,-3),(88,.2,-1),(93,2,1),(99,.1,0),(104,1,0),(113,0,0))
        look,turn,roll=cv((6,0,0,0),(21,33,7,-6),(30,28,4,-5),(44,31,11,-7),(60,27,-5,4),(73,31,-4,6),(91,-4,0,-1),(97,4,1,1),(104,-1,0,1),(115,0,0,0))
        brow,=cv((7,0),(18,1),(35,.32),(54,.85),(79,.3),(94,.6),(106,0))
        tell=[(9,0),(27,1),(41,.88),(57,1.12),(73,1.07),(93,0),(99,-.025),(110,0)]
        right,=cv(*tell)
        forebeat,=cv(*tell,delay=1)
        handbeat,=cv(*tell,delay=3)
        tail,=cv((10,0),(26,1),(44,-.6),(68,1),(89,-.8),(102,.4))
    if name=='stay':
        chest,sway=cv((9,.3,0),(21,.85,-1),(41,.2,0),(59,3,1),(80,6,3),(103,5,3),(123,3,2),(149,.4,-.5),(168,.1,0))
        look,turn,roll=cv((9,0,0,0),(26,-3,-4,3),(46,0,-2,2),(66,49,14,0),(78,69,29,-5),(92,72,35,-4),(112,74,32,-8),(129,47,13,-6),(151,-3,-2,2),(170,0,0,0))
        rock,=cv((8,0),(24,13),(33,10),(49,0),(60,0))
        pick,=cv((48,0),(73,1),(116,1),(141,0),(148,-.025),(155,0))
        lift,=cv((75,0),(91,1),(101,.93),(110,.97),(116,.73),(123,-.04),(130,.05),(138,0))
        brow,=cv((67,0),(92,.7),(113,.55),(134,0))
        tail,=cv((38,0),(66,.6),(97,-.4),(127,.85),(151,-.2))
    if name=='point':
        chest,sway=cv((2,0,0),(14,5,-1),(21,4,0),(57,4,0),(65,3,1),(76,0,0))
        look,turn,roll=cv((3,0,0,0),(17,32,5,4),(23,29,4,5),(52,30,3,6),(59,29,3,5),(74,-1,0,0))
        aim=[(4,0),(11,.42),(18,1),(57,1),(66,.65),(74,0)]
        left,=cv(*aim)
        forebeat,=cv(*aim,delay=1)
        handbeat,=cv(*aim,delay=3)
        brow,=cv((5,0),(18,.7),(30,.45),(56,.44),(71,0))
        tail,=cv((7,0),(21,1),(35,-.1),(53,0),(71,-.65))
    if name=='flinch':
        chest,sway=cv((2,-1,-1),(7,10,4),(12,7,3),(16,8,2),(22,-.7,0),(26,2,-1),(31,.2,0))
        look,turn,roll=cv((1,0,0,0),(4,-3,-5,4),(9,49,-12,7),(16,37,-6,6),(23,-3,1,-5),(27,8,1,0),(33,0,0,0))
        cover=[(1,0),(9,1),(15,.99),(18,1),(30,0),(33,-.035)]
        fold,=cv(*cover)
        leftfold,=cv(*cover,delay=1)
        brow,=cv((1,0),(5,1),(9,-.28),(19,.2),(29,.56))
        tail,=cv((2,0),(6,-1),(13,1.5),(19,-1),(25,.7),(30,-.4))
    C=yaw(sway)@pitch(-26+chest)@lean(-sway*.42)
    N=yaw(turn*.48)@pitch(-20+min(look,54)*.6)@lean(-4+roll*.68)
    H=yaw(-10+turn)@pitch(-42+look)@lean(-12+roll)
    f.trunk(hip,pitch(-30),pitch(-33+chest*.63),C,N,H)
    # The otherwise unoccupied back socket deforms the painted brow ridge.
    f.d['back']=(f.pos('head')+H@(rest['back'][0]-rest['head'][0]+Z*.047*brow),H)
    for n,q in [('cape1',-4),('cape2',-7),('skirtF',5),('skirtB',-6)]:
        f.attached(n,pitch(q+tail*(4 if n!='cape1' else 2)))
    for k,s in sides.items():
        a=14+rock if s>0 else 0
        rot=yaw(-s*(24 if s>0 else 19))@pitch(-a)
        pivot=v(0,-.055,-.08)
        ank=v(-s*.09,.776 if s>0 else .527,.08)+yaw(-s*(24 if s>0 else 19))@pivot-rot@pivot
        f.leg(k,ank,rot,v(s*(.39 if s>0 else .35),1,.8))
    def chestpt(p):return f.pos('chest')+C@(p-rest['chest'][0])
    charm=v(.092,.184,1.198)
    holder=chestpt(charm)
    bell=holder+lift*v(.012,.143,.173)
    for k,s in sides.items():
        R=k=='R'
        l=0 if R else left
        p=pick if R else 0
        r=right if R else 0
        w=fold if R else leftfold
        reach=6*w+7*p+6*r
        q=7*l+8*w+3*p+5*r
        clav='shoulder'+k
        f.attached(clav,C@yaw(-s*reach)@lean(-s*q))
        U='arm'+k; F='fore'+k
        f.attached(U)
        A=f.pos(U)
        W=v(s*(.331 if R else .343),.103 if R else .19,.404 if R else .464)+v(.004*s,.016,.009)*tail
        D=v(-.17*s,.39 if R else .55,-1)
        T=v((- .37 if R else .51),1,.36)
        pole=v(.94*s,-1,-.38)
        if not R and name=="point":
            l=forebeat
            W=mix(W,A-.584*X,l)+l*(1-l)*v(-.04,.47,.02)
            D=mix(D,-X,smooth(handbeat))+Y*(handbeat*(1-handbeat))
            T=mix(T,Z,handbeat)+.25*Y*handbeat
            pole=mix(pole,v(0,-1,-.6),l)
        if R and name=="talk":
            r=forebeat
            delta,up,angle2=cv((20,0,0,0),(28,-.04,.025,-.1),(36,.024,.068,.25),(42,-.038,.018,-.21),(48,-.088,.084,-.36),(63,.187,.174,.48),(69,.145,.151,.38),(78,.1,.11,.2),(95,0,0,0))
            W=mix(W,v(.325+delta,.242,.852+up),r)
            D=mix(D,v(-.48+angle2,.64,.65),handbeat)
            T=mix(T,v(-.85,-.48,.55),handbeat)
            pole=mix(pole,v(.65,-.36,-1),r)
        if p:
            d,u,b=basis(v(-.97,.075,.12),v(-.08,-.98,0),s)
            loc=bell-.13565*d-.037575*u+.026*b
            if 116<t<132:loc+=v(.02,.04,.014)*sin(pi*(t-116)/16)
            W=mix(W,loc,p)+p*(1-p)*v(.26,.49,.22)
            D=mix(D,d,p)+p*(1-p)*Y
            B0=mix(unit(np.cross(v(-.17,.39,-1),T)),b,p)+p*(1-p)*Y*2
            T=unit(np.cross(B0,D))
            pole=mix(pole,v(1,-.42,-.4),p)
        if w:
            loc=chestpt(v(s*.17,.226 if R else .246,1.25 if R else 1.342))
            W=mix(W,loc,w)+w*(1-w)*v(s*.36,.44,0)
            D=mix(D,v(-s,.04,.22),w)+w*(1-w)*Y
            T=mix(T,Z,w)
            pole=mix(pole,v(s*.78,-.3,-1),w)
        E,W,_,_=ik(A,W,pole,.315,.267,158)
        # rotation about long axis shared by sleeve and cuff
        T1=unit(np.cross(B0,W-E)) if p else T
        for n,a,b,hint in [(U,A,E,Y+.38*Z),(F,E,W,T1),( 'hand'+k,W,W+D,T)]:
            f.move(n,a,axes(b-a,-hint if n in (U,F) else hint))
        curl=(19*(1-(handbeat if name=="point" else 0)) if not R else 12*(1-p)-11*r)
        if w:curl*=1-w
        hand0=rest['hand'+k][1]
        f.attached('fingers'+k,f.rot('hand'+k)@hand0@lean(curl*s)@hand0.T)
        f.attached('grip'+k)
        if R and name=='stay':
            spread,=cv((51,0),(68,1),(71,.77),(73,0),(116,0),(119,1),(126,.84),(139,0))
            a,r0=f.d['gripR']
            f.d['gripR']=(a+spread*.011*unit(T),r0)
    B=pitch(-8+9*smooth((t-51)/21)*smooth((142-t)/26) if name=="stay" else -8)@lean(-7)
    f.d['belt']=(bell+B@(rest['belt'][0]-charm),B)
    return f
