"""Performance controls. Times in frames, non-uniform cubic cue tracks.
The palms follow a pair of handles, the head and clavicles have independent cues."""
from sculpt import *
from rig import curve
def path(t,keys):
    return curve(t,keys)
def track(t,*pairs):
    return path(t,list(zip(pairs[::2],pairs[1::2])))[0]
def controls(n,t):
    roll=0.;turn=0.;op=0.;pick=0.;stun=0.;step=0.;bowl=B0
    if n=='give':
        c=track(t,0,14,3,14,10,26,19,47,23,48,27,46,35,57,41,56,45,56,52,47,56,48,65,18,69,13.6,72,14)
        extension=track(t,0,4,4,4,13,20,20,33,25,30,36,44,42,42,48,40,53,32,57,31,68,3,72,4)
        turn=track(t,0,0,4,0,16,3,27,2,39,-1,49,3,62,3,69,0)
        head=track(t,0,7,5,7,17,29,23,27,28,26,37,6,41,4,45,5,53,28,58,27,67,8,70,6.6,72,7)
        bowl=path(t,[(0,*B0),(22,*B0),(26,22,532,462),(34,14,590,510),(38,13,603,517),(42,13,600,514),(44,13,600,514),(49,19,533,471),(54,*B0),(72,*B0)])
    elif n=='stay':
        c=track(t,0,14,12,14,22,20,36,48,41,49,48,44,62,45,74,47,87,49,90,47,102,48,113,26,128,13.5,142,14.5,164,14,180,14)
        extension=track(t,0,4,14,4,26,22,36,34,46,31,63,32,77,33,91,34,105,33,122,4,131,3.6,147,4)
        turn=track(t,0,0,8,0,21,6,35,3,57,1,70,-1,79,2,91,4,107,3,119,19,128,22,145,-23,153,-22,172,0,180,0)
        head=track(t,0,7,7,7,22,29,40,32,54,27,72,28,87,32,102,31,122,24,140,27,150,26,170,7,180,7)
        roll=track(t,0,0,16,0,35,1,52,-2,79,1,95,0,122,-1,143,1,167,0)
        bowl=path(t,[(0,*B0),(39,*B0),(46,13,509,411),(53,10,504,416),(66,10,505,415),(77,11,505,410),(87,13,532,360),(96,13,532,360),(101,*B0),(180,*B0)])
    elif n=='flinch':
        c=track(t,0,14,1,14,4,6,7,19,11,43,14,45,18,41,22,41,30,16,33,13,36,14)
        roll=track(t,0,0,2,0,5,-12,9,-5,12,1,18,-2,24,-1,34,0)
        head=track(t,0,7,3,7,6,-5,11,18,14,15,20,-13,23,-11,26,-11,34,8,36,7)
        turn=track(t,0,0,3,0,7,-13,11,-7,16,-2,21,3,25,2,34,0)
        extension=track(t,0,4,3,4,6,-7,11,28,16,31,22,30,31,2,36,4)
        stun=track(t,0,0,1,0,4,1,8,.53,15,.1,22,0)
    else:
        c=track(t,0,14,6,14,25,11,39,11.8,47,13,68,17,80,16,97,13.6,111,14,120,14)
        turn=track(t,0,0,10,0,28,2,40,2,54,-12,64,-13,80,-4,91,1,110,0)
        head=track(t,0,7,9,7,24,-14,29,-13,40,-13,55,9,64,11,81,-11,89,-12,94,-11,111,7,120,7)
        roll=track(t,0,0,8,0,26,1,48,-1,66,-3,80,-2,95,0)
        extension=track(t,0,4,39,4,59,12,70,13,92,4)
    return c,yaw(turn)@pitch(head)@lean(.64*roll),roll,extension,step,op,pick,stun,bowl
def home(s):
    return v(s*135,-65,338 if s>0 else 314),axes(v(-s*.48,.81,-.55),v(-s*.8,-.55,.26))
def hold(bowl,s):
    return bowl+v(s*93.65,-92,44),axes(v(0,1,.053),Z)
def custody(t):
    return track(t,0,0,14,0,18,1,115,1,123,0,180,0)
def handcontrol(k,s,n,t,step,openup,pick,flinch,bowl):
    from motion import blendrot
    W,R=home(s);bend=0
    if n=='talk':
        if s==-1:
            a=track(t,0,0,42,0,59,1,70,.98,74,.99,91,0)
            u=track(t,0,0,46,0,63,1,72,.98,90,0)
            W=W+v(-36*a,286*a,144*a)+Z*48*sin(a*pi)
            # thumb turns through vertical toward the outside
            R1=axes(v(-.06,1,.12),Z)
            R2=axes(v(-.24,1,.04),v(-1,0,.31))
            R=blendrot(R,R1,min(1,2*u)) if u<.5 else blendrot(R1,R2,2*u-1)
            bend=.18*a
    elif n=='give':
        a=track(t-(1 if s<0 else 0),0,0,5,0,11,.37,18,.95,21,1,55,1,60,.75,68,0)
        b=track(t-(1 if s<0 else 0),0,0,7,0,16,.9,21,1,58,1,64,.35,68,0)
        G,S=hold(bowl,s)
        W=mix(W,G,a)+v(s*42,0,94)*sin(pi*a)
        R=blendrot(R,S,b);bend=.34*track(t,0,0,18,0,22,1,54,1,58,0)
    elif n=='stay':
        if s<0:
            a=track(t,0,0,20,0,28,.5,35,.96,38,1,88,1,91,.944,95,.996,97,1,102,1,106,.86,123,0)
            b=track(t,0,0,22,0,37,1,104,1,124,0)
            G,S=hold(bowl,s)
            W=mix(W,G,a)+v(-47,0,89)*sin(pi*a)
            R=blendrot(R,S,b);bend=.34*track(t,0,0,35,0,39,1,88,1,92,0,97,.9,102,.9,105,0)
        else:
            a=track(t,0,0,19,0,32,.72,41,1,79,1,86,.87,99,.82,106,.66,118,.15,125,0)
            wipe=track(t,0,0,47,-.22,53,-1,64,1,68,.95,77,-.42,89,0)
            orient=axes(v(-.54+.16*wipe,1,-.15),v(-1,-.5,.08))
            phi=-.41+.85*wipe
            G=bowl+v(61*cos(phi),61*sin(phi),73)-orient@v(122,-5,-51)
            W=mix(W,G,a)+v(81,0,53)*sin(pi*a)
            R=blendrot(R,orient,a)
            bend=.18*custody(t)
            W+=Z*(correction.get(t,0.)+32*sin(pi*a))
    else:
        a=track(t-(1 if s<0 else 0),0,0,4,0,7,.3,11,.98,12,1,22,1,25,.91,30,.29,34,0)
        b=track(t-(1 if s<0 else 0),0,0,5,0,11,1,23,1,33,0)
        G=v(s*206,312,398)
        W=mix(W,G,a)+v(s*50,0,102)*sin(pi*a)+v(0,-29,23)*flinch*(1 if s==1 else .2)
        R=blendrot(R,axes(v(-.12*s,1,-.062),-s*X),b)
    return W,R,bend
def cloth(n,t,w,bowl):
    from motion import blendrot
    W,R=home(1)
    def grip(W,R):
        return W+R@v(101,-4,-32.7),np.stack([-R[:,1],R[:,0],R[:,2]],axis=1)
    pt,rot=grip(W,R)
    if n=='stay':
        W,R,b=handcontrol('R',1,n,t,0,0,0,0,bowl)
        pt,rot=grip(W,R)
    return pt,rot


correction={}
