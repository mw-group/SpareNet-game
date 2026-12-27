"""Performance controls for the supplied sw-linked rig. Units x, back, down.
All curves below use frames at 30 Hz. Shared targets are driven in beam space.
"""
import os, sys
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'refs'))
from motion import *
from math import atan2
clips={'notice':36,'reach':87,'reach-hold':78,'reach-back':54,'clap':63,'torn':42,
       'pulled':48,'hurt':15,'open':66,'killed':48,'rise':33,'die':132}
rest=pose('hangs',0)
def sat(v):
    return max(0.,min(1.,v))
def ease(t,a,b):
    u=sat((t-a)/(b-a))
    return u*u*(3-2*u)
def soft(t,a,b):
    u=sat((t-a)/(b-a))
    return u**3*(10+u*(-15+6*u))
def bell(t,a,b,c):
    return ease(t,a,b)*(1-ease(t,b,c))
def gate(t,a,b,c,d):
    return ease(t,a,b)*(1-ease(t,c,d))
def sequence(t,keys):
    # Cubic Hermite with monotone handles. At each reversal the handle is broken.
    if t<=keys[0][0]:return np.array(keys[0][1:],float)
    if t>=keys[-1][0]:return np.array(keys[-1][1:],float)
    for i,(a,b) in enumerate(zip(keys,keys[1:])):
        if t<=b[0]:
            def delta(j):
                return (np.array(keys[j+1][1:])-keys[j][1:])/(keys[j+1][0]-keys[j][0])
            def slope(j):
                if j<=0 or j>=len(keys)-1:return 0.
                l,r=delta(j-1),delta(j)
                return np.where(l*r<=0,0.,2*l*r/np.where(abs(l+r)>1e-9,l+r,1.))
            u=(t-a[0])/(b[0]-a[0])
            return mix(np.array(a[1:]),np.array(b[1:]),u*u*(3-2*u))+(b[0]-a[0])*u*(1-u)*((1-u)*slope(i)-u*slope(i+1))
def arc(M,N,t):
    if t<=0:return M
    if t>=1:return N
    A=M.T@N
    u=V(A[2,1]-A[1,2],A[0,2]-A[2,0],A[1,0]-A[0,1])
    a=atan2(norm(u),np.trace(A)-1)*t
    x,y,z=unit(u)
    K=np.array([[0,-z,y],[z,0,-x],[-y,x,0]])
    return M@(I+sin(a)*K+(1-cos(a))*K@K)
def between(A,B,t):
    return mix(A[0],B[0],t),arc(A[1],B[1],t)
def turn(old,new,M):
    # Shortest swing on a transported frame avoids the flip at horizontal reach.
    p=unit(M@old);q=unit(new)
    W=np.outer(q,p)-np.outer(p,q)
    return (I+W+W@W/max(1e-8,1+p@q))@M
def elbow_ik(A,E0,A0,B0,B,R,bend,pole,weight):
    # The reference two-link solve, with explicit control of signed distance
    # from the line of pull for extension under load.
    e=E0-A0;f=B0-E0
    d=B-A;axis=unit(d);r=unit(B0-A0)
    h=e-r*(r@e);n=R@unit(h)
    hint=mix(n,unit(pole),weight)
    hint=unit(hint-axis*(axis@hint))
    if bend<0:
        # Folded arms preserve length until almost straight.
        a,b=norm(e),norm(f)
        u=(d@d+a*a-b*b)/(2*max(norm(d),.001))
        k2=a*a-u*u
        k=sqrt(.5*(k2+sqrt(k2*k2+.00045))+.0042)
        bend=mix(norm(h),k,-bend)
    gap=(e@e-f@f)
    u=.5*(norm(d)+gap/norm(d))
    E=A+axis*u+hint*bend
    return E,turn(e,E-A,R),turn(f,B-E,R)
def center(frame,i):
    n='abcd'[i]+'chest';p,R=frame[n]
    return p+R@(chests[i]-bones[n][1])
def grab(s,pitch,fan,twist,curl):
    Q=rot(0,pitch)@rot(1,s*fan)@rot(2,-s*twist)
    return Q@handaxis(s).T,Q@rot(0,curl)@handaxis(s).T
def stillhand(k):
    return rest['hand'+k][1],rest['fingers'+k][1]
def hands_mix(A,B,v):
    return arc(A[0],B[0],v),arc(A[1],B[1],v)
def controls():
    result=[]
    for i,a in enumerate('abcd'):
        p,P=rest[a+'hips'];_,C=rest[a+'chest']
        f=dict(pin=rest[a+'legs'][0],l=rest[a+'legs'][1],p=p,r=P,c=center(rest,i),b=C,head=C,
               arms={})
        if i<3:f['end'],f['g']=rest[a+'hands']
        for k,s in sides():
            e=elbow(i,s)-shoulder(i,s);n=unit(hold(i+1,s)-shoulder(i,s))
            f['arms'][s]=dict(bend=norm(e-n*(n@e)),pole=V(s,.15,0),wt=0,M=C)
            if i==3:f['arms'][s].update(B=rest['hand'+k][0],hands=stillhand(k))
        result.append(f)
    return result
def bake(c):
    out={'root':(O,I),'swing':(O,I)}
    for i,a in enumerate('abcd'):
        f=c[i]
        if i==0:
            f['l']=I
            f['p']=hips[0]+f['pin']-.066*Y*sat(abs(f['c'][1]+.05)*7)
            f['r']=I
        pin=f['pin'] if not i else c[i-1]['end']
        p,P,C,M=f['p'],f['r'],f['c'],f['b']
        out[a+'legs']=pin,f['l']
        out[a+'hips']=p,P
        out[a+'chest']=C+M@(bones[a+'chest'][1]-chests[i]),M
        off=bones[a+'spine'][1]-mix(hips[i],chests[i],.41)
        mid=basis(P@H+M@H,P@X+M@X)
        out[a+'spine']=mix(p,C,.41)+mid@off,mid
        out[a+'head']=C+M@(neck(i)-chests[i]),f['head']
        if i<3:out[a+'hands']=f['end'],f['g']
        for k,s in sides():
            arm=f['arms'][s]
            A0,E0,B0=shoulder(i,s),elbow(i,s),hold(i+1,s)
            A=C+M@(A0-chests[i])+arm.get('shrug',O)
            B=f['end']+f['g']@(B0-anchor[i+1]) if i<3 else arm['B']
            E,R,S=elbow_ik(A,E0,A0,B0,B,arm['M'],arm['bend'],arm['pole'],arm['wt'])
            out[a+'arm'+k]=A,R;out[a+'fore'+k]=E,S
            if i==3:
                hand,dig=arm['hands']
                out['hand'+k]=B,hand
                out['fingers'+k]=B+hand@(bones['fingers'+k][1]-B0),dig
    return out
def ripple(f,x=0,z=0,h=0,lean=0,side=0,twist=0,droop=0,bend=1.,under=O):
    # Centre of mass, trailing shoulders and bowed neck.
    D=V(x,-z,h)
    f['p']=f['p']+D*.93+under
    f['c']=f['c']+D
    f['l']=orient(twist*.32,side*.52,lean*.5)@f['l']
    f['r']=orient(twist*.66,side*.72,lean*.79)@f['r']
    f['b']=orient(twist,side,lean)@f['b']
    f['head']=f['b']@rot(0,droop)
    if 'end' in f:
        f['end']=f['end']+D
        f['g']=orient(twist*.6,side*.6,lean*.67)@f['g']
    for arm in f['arms'].values():
        arm['bend']*=bend;arm['M']=f['b']
        if 'B' in arm:arm['B']=arm['B']+D
def fork(t):
    c=controls()
    # The release of tension travels from the beam. Stay wide right to the last third of a frame.
    snap=sat((t-30.6)/2.4)**1.63
    for i,f in enumerate(c):
        v=soft(t,2*i,12+2*i)
        go=.021*ease(t,21+i*2,30.6)+.979*ease(t,28.9+i*.56,33)
        recovery=ease(t,43+2.65*i,80+2*i)
        w=v*(1-recovery)
        z=go*(1-recovery)
        sag=bell(t,41+i*2,53+i*2,79+i)
        x=[.059,-.101,.097,.047][i]*w
        ripple(f,x,(.185*(i+1)*z-.114*w+.15*sag),(.09*i+.046)*w+.091*sag,(-5*w+14*z-7*sag),
               [-5,6,-4,4][i]*w,[6,-11,9,14][i]*w,7*w-13*sag,1-.43*w+.65*sag)
        if i<3:
            f['end']+=V(.036*(1 if i%2==0 else -1)*w,-.06*z,.047*w+.06*sag)
        else:
            for k,s in sides():
                a=f['arms'][s]
                w0=ease(t,6,18)
                off=ease(t,64+s,86)
                ext=ease(t,45,66)
                a['B']=mix(mix(a['B'],V(s*.55,-.095,7.55225),w0),V( .163*s,-.90,7.66),snap)
                a['B']=mix(a['B'],V(.49*s+.047,-.53+s*.055,7.80+.072*s),ext)
                a['B']=mix(a['B'],rest['hand'+k][0],off)
                wait=grab(s,4,39,0,-6)
                close=grab(s,47,0,86,56)
                empty=grab(s,80,24,27,14)
                h=hands_mix(stillhand(k),wait,ease(t,8,18))
                h=hands_mix(h,close,snap)
                h=hands_mix(h,empty,ease(t,48+s,67+s))
                a['hands']=hands_mix(h,stillhand(k),off)
                a.update(wt=w0*(1-off),pole=V(s,.32,-.12),bend=mix(a['bend'],.085+.085*snap+.046*ext,w0*(1-off)))
    return c
def clap(t):
    c=controls()
    for i,f in enumerate(c):
        w=ease(t,1.7*i,8+i*1.3)
        go=.024*ease(t,15+i*2,22.8)+.976*ease(t,21.15+i*.55,27.6)
        r=ease(t,32+2*i,57+1.6*i)
        q=w*(1-r);u=go*(1-r)
        slump=bell(t,31+i*2,43+i*2,58+i*1.45)
        ripple(f,[-.028,-.013,.013,.028][i]*q,-.35*q+[.159,.322,.514,.621][i]*u+.138*slump,
              -.043*i*q+(.066+.132*i)*u+.188*slump, -9*q+19*u-11*slump,[-4,4,-3,6][i]*q,[-8,9,-7,18][i]*q,9*q-12*slump,1+.38*q-.72*u+.52*slump)
        if i<3:f['end']+=H*(-.02*q+.081*u+.072*slump)
        else:
            for k,s in sides():
                a=f['arms'][s]
                spread=soft(t,4,12)
                smack=ease(sat((t-22.8)/4.8)**1.42,0,1)
                part=ease(t,33+s,49+s)
                home=ease(t,48+s,62)
                b=mix(rest['hand'+k][0],V(1.1*s,.29,6.325),spread)
                b=mix(b,V(.0505*s,-.90,7.46),smack)
                b+=V(s*.158,-.192,0)*sin(pi*smack)
                b=mix(b,V(.445*s,-.443,7.693+.062*s),part)
                a['B']=mix(b,rest['hand'+k][0],home)
                h=hands_mix(stillhand(k),grab(s,0,90,0,-4),ease(t,5,12))
                h=hands_mix(h,grab(s,46+4*s,1,77,-24),smack)
                h=hands_mix(h,grab(s,12,4,41,15),part)
                a['hands']=hands_mix(h,stillhand(k),home)
                v=spread*(1-home)
                a['shrug']=f['b']@(V(0,-.148,.012) if s<0 else V(.0,.0,.053))*gate(t,5,8,25,27.6)
                a.update(pole=V(s*smack,.55-.82*smack,.04-.41*smack),wt=v,
                         bend=mix(a['bend'],.042+.207*smack-.032*part,v))
    return c
def loose(t):
    # t runs from open through the thrust, the weight settling, and rise.
    c=controls()
    for i,f in enumerate(c):
        lag=2.7*(3-i)
        v=soft(t,3*i,57+3*i)*(1-ease(t,114+2*i,140+2*i))
        x=bell(t,2*i,30+i*2,72+i*2)
        wound=gate(t,82+lag,85+lag,97.5+lag,108+lag)
        slump=ease(t,97+lag*.5,111+lag*.3)*(1-ease(t,114+2*i,139+2*i))
        spring=bell(t,123+i*2,134+i*2,145+.65*i)
        ripple(f, .039*(i+1)*x-.016*slump*i, (.073*(i+1)*v+.049*x-.148*wound*(1+i*.52)-.14*spring),
              (.085+.217*i)*v-.063*wound+.07*slump-.051*spring,7*v-10*wound-12*slump-6*spring,6*x-3*wound,
              [-8,6,-6,8][i]*v-7*wound,(-14 if i==3 else 7)*v+15*wound-13*slump,1-.43*v+.44*spring+.26*wound)
        if i<3:f['end']+=V(.019*x,-.03*v,.132*v)
        else:
            for k,s in sides():
                a=f['arms'][s]
                wt=ease(t,12+s,65)*(1-ease(t,121,146))
                a['B']=mix(a['B'],V(.412*s+.15*x,-.451+.36*wound-.053*x-.041*s,8.2876+.026*s-.105*wound+.06*slump),wt)
                h=grab(s,86-22*wound-29*slump,7,7+17*wound,12+42*wound+21*slump)
                a.update(hands=hands_mix(stillhand(k),h,wt),pole=V(s,.39,0),wt=wt)
    return c
def react(t,kind):
    c=controls()
    for i,f in enumerate(c):
        j=3-i
        if kind=='notice':
            u=bell(t,2*i,14+2*i,31+1.45*i)
            v=bell(t,1+2*i,10+2*i,31+i)
            ripple(f,(i+1)*.023*v,.041*u*i,-.014*u*i,-5*u,4*v,[-3,5,-6,9][i]*u,-6*u,1+.27*u)
            if i==3:
                for k,s in sides():
                    a=f['arms'][s];p=gate(t,7+s,17+s,22,35)
                    a['B']+=V(.118*s*p,-.154*p,.018*p);a['shrug']=V(s*.017,-.049,.094)*u
                    a['hands']=hands_mix(stillhand(k),grab(s,-13,17,0,-6),p)
        else:
            torn=kind=='torn'
            wave=bell(t,2*j,3+2*j,(20 if torn else 14)+j*.26)
            lag=bell(t,2*j+1,4+2*j,(21 if torn else 14.6)+j*.12)
            ripple(f,-.104*wave,-.122*wave,-.112*wave,-13*wave,-8*wave,10*lag,-8*lag,1+.46*lag)
            if i<3:f['end']+=V(.082,.043,-.007)*lag
            if i==3:
                for k,s in sides():
                    a=f['arms'][s]
                    a['shrug']=V(.04*s,0,.025)*lag if s<0 else O
                    a['B']+=V(-s*.079,-.143,-.02)*lag
                    a['hands']=hands_mix(stillhand(k),grab(s,29,2,46,55),lag)
    return c
# Ribcage and grip tracks for the coil. The six tracks are staggered,
# flexion starting in A, passing through B, then through C and D.
# frame, x, back, down, pitch of the costal arch, x/back/down of grip and pitch
coil=[
[(5,.056,-.03,.9,1,.08,.024,1.793,-11),
 (12,.061,.106,.876,-12,.109,.865,1.27,-31),
 (19,.054,.184,.831,-15,.096,.978,.86,-52),
 (31,.01,.186,.856,-13,.096,.973,.83,-45),
 (48,.01,.146,.88,-10,.083,.938,.84,-43)],
[(7,-.094,.161,2.606,-16,-.016,-.134,3.614,12),
 (12,-.045,.888,2.162,7,.13,.416,3.055,36),
 (18,.036,1.314,1.719,21,.049,.424,2.276,76),
 (24,.106,1.16,1.68,38,-.113,.268,1.89,86),
 (31,.104,1.141,1.65,46,-.138,.209,1.789,89),
 (48,.18,1.304,1.64,43,.021,.47,1.666,90)],
[(9,.18,-.362,4.39,13,.086,-.396,5.304,13),
 (12,.148,-.104,3.866,34,.037,-.497,4.762,23),
 (18,-.071,-.319,2.803,64,-.177,-.979,3.514,0),
 (24,-.253,-.659,2.163,66,-.065,-1.612,2.517,-31),
 (28,-.463,-.732,2.066,81,.026,-1.73,2.356,-74),
 (31,-.54,-.701,1.987,91,.103,-1.614,2.298,-103),
 (34,-.51,-.674,1.902,108,.155,-1.492,1.954,-152),
 (38,-.354,-.56,1.787,118,.145,-1.15,1.346,-162),
 (42,-.214,-.426,1.724,117,.037,-.913,.92,-176),
 (48,-.164,-.415,1.665,116,-.094,-.843,.715,-175)],
[(10,-.002,-.567,6.005,11),
 (12,-.041,-.72,5.51,4),
 (18,-.044,-1.017,4.29,-16),
 (24,.026,-1.253,3.221,-52),
 (28,.119,-1.072,2.599,-89),
 (31,.187,-.923,1.983,-129),
 (34,.18,-.847,1.232,-155),
 (38,.106,-.761,.442,-166),
 (42,.051,-.747,-.041,-174),
 (48,.016,-.699,-.318,-171)]]
def lift(t):
    c=fork(36)
    u=ease(t,0,48)
    setdown=ease(t,48,75);splay=ease(t,75,78)
    for i,f in enumerate(c):
        start=[0,2,4,6][i]
        v=ease(t,start,18+2*i)
        co=coil[i]
        initial=[start,*f['c'],9]
        if i<3:initial.extend([*f['end'],6])
        row=sequence(t,[tuple(initial)]+co)
        C=row[:3];ang=row[3]
        if i==3:C+=V(.053,-.461,.019)*setdown
        if i==2:C+=V(.035,-.053,0)*setdown
        if i<3:
            end=row[4:7]
            if i==2:end+=V(.037,-.206,-.019)*setdown
            f['end']=end
            f['g']=rot(0,row[7])@arc(rot(0,-6)@f['g'],I,v)
        pin=O if i==0 else c[i-1]['end']
        D=C-pin
        theta=atan2(-D[1],D[2])*180/pi
        if i==3 and theta>120:theta-=360
        elif i!=3 and theta<-120:theta+=360
        Ptheta=(theta+ang)*.5
        # Retain a curved back, with a counter arc at the pelvic girdle
        d=rot(0,Ptheta)@V([.055,-.058,.073,-.045][i],[-.102,.131,-.151,-.121][i],0.)
        f['p']=mix(f['p']+(C-initial[1:4]),mix(pin,C,.457)+d,ease(t,0,12+1.5*i))
        f['l']=arc(f['l'],rot(0,theta if i else 0),ease(t,0,10+i))
        f['r']=rot(0,Ptheta)@arc(rot(0,-Ptheta)@f['r'],I,ease(t,0,9+i))
        if i==0:
            C[1]-=.124*v
        f['c']=C;f['b']=rot(0,ang)@arc(rot(0,-9)@f['b'],orient([3,-7,6,4][i],[4,-3,3,-4][i]),v)
        f['head']=f['b']@rot(0,7-14*ease(t,6+3*i,28+4*i))
        if i==0:
            f['head']=f['head']@rot(0,18*v)
            f['g']=rot(0,-16*v+36*bell(t,15,26,39))@f['g']
        swe=bell(t,15,29,41)
        if i==1:
            f['head']=f['head']@rot(1,-9*swe)@rot(0,-8*swe)
            f['p']-=X*.155*swe
            f['end']+=V(-.187,.275,.047)*swe
            f['c']+=V(-.306,.066,.032)*swe
        if i==2:
            f['c']+=V(-.538,.307,.266)*swe
            f['end']+=V(-.831,.293,.134)*swe
            g=sequence(t,[(16,.0,-.2,1),(23,.4,-.7,.83),(29,.9,-.5,0),(34,.86,-.41,-.57),(41,.08,-.08,-1)])
            f['g']=arc(f['g'],basis(g,V(.66,-.325,.98)),gate(t,16,23,35,41))
            f['head']=rot(2,8*swe)@f['head']@rot(1,7*swe)
            f['b']=rot(1,-28*swe)@f['b']
            f['head']=rot(1,-25*swe)@f['head']
            f['p']+=V(-.173,.145,.132)*swe
        if i==3:
            f['r']=rot(2,-42*swe)@f['r']
            f['l']=rot(2,-54*swe)@f['l']
            f['p']+=V(.023,-.134,-.042)*swe
            f['l']=arc(f['l'],turn(H,f['c']-pin,f['l']),swe)
            f['r']=arc(f['r'],turn(H,f['c']-pin,f['r']),swe)
            f['l']=f['l']@rot(2,-66*swe)
            f['r']=f['r']@rot(2,-39*swe)
            f['b']=rot(2,-30*swe)@f['b']
            f['head']=rot(2,-22*swe)@f['head']
            f['c']+=V(.07,-.081,-.026)*swe
        for k,s in sides():
            a=f['arms'][s]
            pole=rot(0,ang)@V(s,.12,.24)
            if i==2:pole+=V(-.07,-.144,s*1.10)*swe
            if i==3:pole+=V(0,-.96,-.21)*swe
            if i==1:pole+=V(.35,.03,-.89)*swe
            bend=ease(t,start+1,7+2*i)
            a.update(M=f['b'],wt=mix(a['wt'],1.,bend),pole=mix(a['pole'],pole,bend),
                    bend=-bend if bend>.01 else a['bend'])
            if i==3:
                a['B']=V(s*(.163+.159*splay),-.9+.6*ease(t,0,48)-.9*setdown-.131*bell(t,17,34,48),7.66-8.86*u)
                pitch=47-235*ease(t,5,35)-25*bell(t,27,35,45)-8*setdown
                a['hands']=grab(s,pitch-79*splay,19*splay,86-84*splay,58-58*splay)
                a['M']=f['b']
    return adjust(c,t)
def adjust(c,t):
    r=V(*[4.16681, 29.52511, -21.3518, -0.08984, -0.05548, -0.108, 0.0198, 0.03993, 0.04613, -0.05278, -0.01552, -0.06435, -53.21595, 3.45594, -2.60845, 0.10667, 0.16238, 1.00063, -0.10763, 0.41851, -0.13977, -0.44039, 0.14761, 0.47844])
    b,c0,d=c[1:]
    x=gate(t,16,24,34,41)
    f={**c0,'arms':{s:dict(a) for s,a in c0['arms'].items()}}
    h={**d,'arms':{s:dict(a) for s,a in d['arms'].items()}}
    g=orient(*r[:3])@c0['g']
    f['g']=arc(c0['g'],g,x)
    f['end']=c0['end']+x*r[3:6]
    f['c']=c0['c']+x*r[6:9]
    f['p']=c0['p']+x*.57*r[6:9]
    h['p']=d['p']+x*(.5*r[3:6]+r[9:12])
    h['l']=arc(d['l'],orient(*r[12:15])@d['l'],x)
    h['r']=arc(d['r'],orient(*(.5*r[12:15]))@d['r'],x)
    for s,j in [(-1,15),(1,18)]:
        a=f['arms'][s];a['pole']=a['pole']+x*r[j:j+3]
        h['arms'][s]['pole']=d['arms'][s]['pole']+x*r[21:24]
    if 16<t<29:
        a=gate(t,16,20,26,29)
        M=basis(h['p']-f['end'],V(1,-.76,.21))
        h['l']=arc(h['l'],M@rot(2,-67*ease(t,21,28)),a)
        h['r']=arc(h['r'],M@rot(2,-44*ease(t,21,28)),a*.66)
        G=arc(I,basis(V(.88,-.39,-.28),V(.44,.43,.79)),ease(t,18,29))
        f['g']=arc(f['g'],G,a)
    h['head']=h['head']@rot(1,-22*bell(t,28,33,39))
    h['arms'][-1]['shrug']=h['b']@V(-.054,-.104,.081)*bell(t,21,30,40)
    h['arms'][1]['pole']+=V(1.,-.16,-.14)*bell(t,28,33,39)
    w=gate(t,17,22,25,30)
    f['g']=arc(f['g'],orient(17.29,24.62,-22.30)@f['g'],w)
    f['end']+=V(-.0084,.1366,-.0435)*w
    f['c']+=V(.0988,.1383,-.0784)*w
    f['p']+=V(.0563,.0788,-.0447)*w
    h['p']+=V(-.011,.0487,-.0576)*w
    h['l']=arc(h['l'],orient(6.99,-1.97,-2.64)@h['l'],w)
    h['r']=arc(h['r'],orient(3.5,-.98,-1.32)@h['r'],w)
    f['arms'][-1]['pole']+=V(-.25,-.667,-.057)*w
    f['arms'][1]['pole']+=V(-.187,.119,-.799)*w
    for side in (-1,1):h['arms'][side]['pole']+=V(.12,.211,.116)*w
    # Turn the joined ankles through the narrowest point beside the hip.
    r=V(*[26.3778, -28.0345, -8.1421, 0.0361, -0.0577, -0.0699, -0.0152, 0.0347, -0.0375, 0.0742, 0.0122, -0.0526, -34.6489, -5.3753, -32.9444, 0.0446, 0.1146, 0.0013, 0.158, -0.5837, 0.1105, 0.1077, 0.0475, 0.3136])
    w=bell(t,21,26,31)
    f['g']=arc(f['g'],orient(*r[:3])@f['g'],w)
    f['end']+=w*r[3:6]
    f['c']+=w*r[6:9]
    f['p']+=w*.57*r[6:9]
    h['p']+=w*(.5*r[3:6]+r[9:12])
    h['l']=arc(h['l'],orient(*r[12:15])@h['l'],w)
    h['r']=arc(h['r'],orient(*(.5*r[12:15]))@h['r'],w)
    for side,j in [(-1,15),(1,18)]:
        f['arms'][side]['pole']+=w*r[j:j+3]
        h['arms'][side]['pole']+=w*r[21:24]
    # The weight settles into the back of the folded chain while the hands
    # clear the beam. Both structural bends hang at the same depth.
    seat=ease(t,37,48)
    b['p']+=H*.034*seat
    b['c']+=H*.051*seat
    b['end']+=H*.082*seat
    f['p']+=H*.292*seat
    f['c']+=H*.300*seat
    f['end']+=H*.126*seat
    h['p']+=H*.042*seat
    return [c[0],b,f,h]
def back(t):
    # The empty hands lead, followed by the shared grips. The final load
    # goes into the upper arms, with one soft rebound.
    u=sequence(t,[(0,48),(7,43.6),(19,28.8),(33,11.8),(45,0)])[0]
    b=lift(u)
    end=lift(78)
    high=lift(48)
    if t==0:return end
    for i,f in enumerate(b):
        v=ease(t,0,11+2*(3-i))
        j=high[i]
        for key in ['p','c','end']:
            if key in f:f[key]+=(1-v)*(end[i][key]-j[key])
        for key in ['r','l','b','head']:
            f[key]=arc(end[i][key]@j[key].T@f[key],f[key],v)
        if i==3:
            for k,s in sides():
                a=f['arms'][s]
                w=1-ease(t,0,14)
                a['B']+=V(.159*s,-.90,0)*w
                swing=bell(t,0,10,22)
                a['B']+=V(.197*s,-.23,.109)*swing
                a['hands']=hands_mix(a['hands'],end[i]['arms'][s]['hands'],w)
                # No second grab as the chain pays out.
                palm,digits=a['hands']
                a['hands']=(palm,arc(digits,palm,ease(t,2,9)))
                a['B']+=V(.078*s,0,0)*gate(t,12,24,32,44)
                a['M']=f['b']
        if t>=29:
            opened=ease(t,29+1.7*(3-i),43+1.7*(3-i))
            settle=ease(t,36+1.4*(3-i),53)
            bow=bell(t,30+1.6*(3-i),41+1.6*(3-i),53)
            ref=controls()[i]
            for key in ['p','c','end']:
                if key in f:f[key]=mix(f[key],ref[key],settle)+V(-.021,.045,.039)*bow*(i+1)
            for key in ['l','r','b','g','head']:
                if key in f:f[key]=arc(f[key],ref[key],settle)
            for k,s in sides():
                a=f['arms'][s];home=ref['arms'][s]
                a['M']=f['b']
                a['wt']=mix(a['wt'],0,settle)
                if i==3:
                    a['B']=mix(a['B'],home['B'],settle)+V(s*.17,.23,.145)*bow
                    a['hands']=hands_mix(a['hands'],grab(s,18,26,16,4),opened)
                    a['hands']=hands_mix(a['hands'],home['hands'],settle)
    return b
def bereft(t):
    # A reaches out twice, lets the elbows fall, then draws both forearms in.
    c=controls()
    f=c[0]
    l=bell(t,17,34,54);r=bell(t,42,61,82)
    fold=ease(t,76,116)
    x=-.186*l+.204*r
    ripple(f,x*.51,.065+.067*l+.117*r-.048*fold,.028-.059*fold,4+12*l+9*r-21*fold,
           x*36,-9*l+19*r-15*fold,5-24*ease(t,86,120),.61)
    mid=sequence(t,[(0,-.066,-.257,1.986,1,5),(17,-.073,-.266,1.997,2,5),
            (34,-.567,-.615,1.708,-14,26),(44,-.46,-.596,1.793,-19,22),
            (53,.073,-.561,1.912,2,13),(62,.586,-.555,1.628,22,34),
            (74,.295,-.441,1.869,14,22),(82,.012,-.37,1.912,8,15),
            (94,-.074,-.632,1.52,13,58),(109,-.058,-.57,.825,-8,153),
            (119,-.062,-.425,.766,-4,188)])
    f.update(end=mid[:3],g=orient(mid[3],fold*49,mid[4]))
    for k,s in sides():
        a=f['arms'][s]
        v=ease(t,70+s*2,106+s*2)
        a.update(wt=1.,pole=V(s*(1-.52*v),.28-.09*v,.28+1.37*v),
                 bend=.105+.082*(l+r)+.344*v,M=rot(0,fold*(78 if s>0 else 17)))
        if s>0:
            a['pole']=mix(a['pole'],V(1.,-.42,1),fold)
            a['bend']+=.082*fold
            # Let the leading elbow clear the thicker edge of the coat.
            q=bell(t,89,102,116)
            v=ease(t,90,118)
            a['shrug']=V(.033,0,.075)*fold+V(-.00523,.03272,-.00542)*q+V(.01889,.043,-.00165)*v
            a['M']=a['M']@rot(0,.812*q+7.651*v)
            a['pole']+=V(.03281,.04205,.06792)*q+V(.00651,-.08359,.07658)*v
            a['bend']+=.0094*q+.01389*v
    return c
def snapoff(kind,t):
    heavy=kind=='pulled';brk=27 if heavy else 21
    lap=t-brk
    if heavy:
        c=fork(36)
        for i,f in enumerate(c):
            lag=(3-i)*2
            v=ease(t,lag,13.5)
            ripple(f,-.025*i*v,.022*i*v,(.133+.098*i)*v,-6*v,1.6*v,-4*v,4*v,1-.26*v)
            if i<3:f['end']+=H*.057*v
            if i==3:
                for a in f['arms'].values():a['B']+=V(.075,-.066,.073)*v
        c[0]['pin']=H*(.103*ease(t,6,13.5))
    else:c=react(min(21,t),'torn')
    a=c[0];b=bereft(0)[0]
    start=22.5 if heavy else 7.5
    duration=brk-1.5
    relax=ease(t,start,duration)
    roll=bell(t,start,(start+duration)/2,brk+3)
    # Tilt the linked grips, send load to the opposite wrist.
    a['g']=a['g']@orient(-14*roll,-11*roll,7*relax)
    if not heavy:a['end']=mix(a['end'],V(-.038,-.22,1.977),relax)
    for k,s in sides():
        arm=a['arms'][s]
        arm['bend']*=1-.37*ease(t,start+1.3+s*1.3,duration+1.3*s)
    if lap<=0:return c,O
    oldgrip=a['end'].copy()
    if heavy:
        q=bell(lap,0,7,21)
        a['c']+=V(-.097,-.26,-.123)*q;a['p']+=V(-.056,-.117,-.066)*q
        a['b']=rot(0,27*q)@a['b'];a['head']=rot(0,37*q)@a['head']
        a['end']=oldgrip+V(-.25,-.86,-.782)*q
        for arm in a['arms'].values():arm['bend']+=.224*q
    for m in ['p','c','pin','end','r','l','head','g','b']:
        u=ease(lap,0,20 if m in ('head','end','g') else 18)
        a[m]=(mix if a[m].ndim==1 else arc)(a[m],b[m],u)
    for s in [-1,1]:
        arm=a['arms'][s];base=b['arms'][s]
        for m in ['wt','pole','bend','M']:
            arm[m]=(arc if m=='M' else mix)(arm[m],base[m],ease(lap,0,18+s))
    # Skin-space translation of the separate lower shell. Its top rim
    # shares ahands with upper, so this channel is applied after skinning.
    # C's knees buckle as D meets the floor. The grips rotate with the
    # legs. Ground contact runs backwards along the links.
    q=sat(lap/12)
    drop=(4.675 if heavy else 3.40)*q*q + (.0 if not heavy else .284*bell(lap,0,9,12))
    startpin=oldgrip
    offset=startpin-a['end']
    for i in (1,2,3):
        f=c[i]
        # Use a lower-local carrier, keep the released ankles over the same spot.
        for k in ['p','c','end']:
            if k in f:f[k]-=offset
        if i==3:
            for arm in f['arms'].values():arm['B']-=offset
    if heavy:
        targets=[
         [(4,-.09,-.18,3.24,0,.069,-.254,4.331,8),
          (8,-.043,.069,3.095,-14,.011,.401,4.008,5),
          (10,-.031,.238,3.012,-21,.014,.731,3.79,11),
          (12,-.066,.231,2.89,-16,.099,.84,3.472,16)],
         [(4,.097,-.502,5.14,16,.022,-.698,6.056,28),
          (7,.116,-.197,4.876,27,.053,-.88,5.435,61),
          (9,.137,-.018,4.544,52,.043,-.986,4.682,87),
          (11,.128,.104,4.079,72,.068,-.801,4.073,102),
          (12,.09,.14,3.895,78,.046,-.79,3.872,112)],
         [(3,-.051,-.81,7.082,22,-.047,-1.44,8.095,69),
          (5,-.051,-1.19,6.739,50,-.047,-1.886,7.757,78),
          (7,-.067,-1.65,5.919,74,.004,-2.25,6.753,95),
          (9,-.082,-1.886,4.781,99,.004,-2.466,5.694,113),
          (11,-.167,-1.541,3.698,129,.014,-2.122,4.473,112),
          (12,-.271,-1.378,3.294,141,-.613,-2.011,3.837,102)]]
    else:
        targets=[[(12,.018,.126,2.778,2,.112,.04,3.739,6)],
                 [(6,.079,-.108,4.592,11,-.051,-.135,5.58,19),
                  (9,.036,-.081,4.61,25,-.076,-.499,5.384,47),
                  (12,.032,.026,4.626,39,-.071,-.783,5.063,74)],
                 [(5,-.062,-.196,6.43,12,-.015,-.693,7.122,41),
                  (7,-.096,-.544,6.287,34,-.03,-1.179,6.743,69),
                  (9,-.093,-1.14,5.978,62,-.033,-1.956,6.202,74),
                  (12,-.101,-1.618,5.132,92,-.023,-2.395,5.235,101)]]
    for i in [1,2,3]:
        f=c[i]
        hand=f['end'] if i<3 else mix(f['arms'][1]['B'],f['arms'][-1]['B'],.5)
        key=(0,*(f['c']+offset),0,*(hand+offset),0)
        d=sequence(lap,[key]+targets[i-1])
        f['c']=d[:3]-offset
        v=ease(lap,0,8 if heavy else 10)
        f['b']=rot(0,d[3])@arc(f['b'],I,v)
        f['head']=f['b']
        pin=c[i-1]['end']
        D=f['c']-pin
        angle=atan2(-D[1],D[2])*180/pi
        f['l']=arc(f['l'],rot(0,angle),v)
        f['r']=arc(f['r'],rot(0,(angle+d[3])*.5),v)
        f['p']=mix(f['p'],mix(pin,f['c'],.49)+f['r']@V(.024,.074,.008),v)
        if i<3:
            f['end']=d[4:7]-offset
            f['g']=rot(0,d[7])@arc(f['g'],I,v)
        for k,s in sides():
            arm=f['arms'][s]
            arm.update(M=f['b'],pole=mix(arm['pole'],V(s,.07,-.41),v),wt=mix(arm['wt'],1.,v),bend=mix(arm['bend'],.226,v))
            if i==3:
                arm['B']=d[4:7]-offset+mix(arm['B']-hand,V(.38*s,-.067*s,.033*s),ease(lap,0,6))
                arm['hands']=hands_mix(arm['hands'],grab(s,d[7],19,4,21),ease(lap,0,5))
    return c,H*drop+offset
def hidden(name,t):
    return name=='die' or (name=='torn' and t>=33) or (name=='pulled' and t>=39)
def act(name,t):
    drop=O
    if name in ('notice','hurt'):c=react(t,name)
    if name=='reach':c=fork(t)
    if name=='reach-hold':c=lift(t)
    if name=='reach-back':c=back(t)
    if name=='clap':c=clap(t)
    if name in ('torn','pulled'):c,drop=snapoff(name,t)
    if name in ('open','killed','rise'):c=loose(t+{'open':0,'killed':66,'rise':114}[name])
    if name=='die':
        c,drop=snapoff('torn',42);c[0]=bereft(t)[0]
    p=bake(c)
    if name in ('reach-hold','pulled') and t<5:
        original=bake(fork(36))
        for n in p:
            if name=='pulled' and n.endswith('head'):
                p[n]=between(original[n],p[n],ease(t,0,5))
        if t==0:p=original
    if name=='reach-back' and t>38:
        for n in p:
            p[n]=between(p[n],rest[n],ease(t,40,53))
    if name=='pulled' and t>=39:
        source,offset=snapoff('torn',42)
        u=ease(t,39,48)
        for k,x in bake(source).items():
            if k[0] in 'bcdhf':p[k]=between(p[k],x,u)
        drop=mix(drop,offset,u)
    if (name in ['reach','notice','clap','torn','hurt','open'] and t==0) or (name in ['reach','notice','clap','hurt','rise','reach-back'] and t==clips[name]):p=rest
    if name in ('notice','clap','reach','hurt') and (t==1 or t==clips[name]-1):p=rest
    return p,drop,hidden(name,t)
