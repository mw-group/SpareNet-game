"""Silhouettes for the distance switch. Share the near material and atlas."""
from parts import *

def stairs():
    m=Clay('sw-steps-far')
    profile=[(-2,0),(-2,.125),(1.76,2),(2,2),(2,1.817)]
    lo=[(-2,y,z) for y,z in profile]
    hi=[(2,y,z) for y,z in profile]
    m.lid(lo,'wall',axes=(1,2))
    m.lid(hi,'wall',axes=(1,2),reverse=True)
    for i in range(5):
        j=(i+1)%5
        key=['rise0','flight','step1','rise1','rise0'][i]
        m.face([lo[i],hi[i],hi[j],lo[j]],key)
    return m
def wall():
    m=Clay('sw-wall-far')
    bot=[(-2,-.30,-.3),(2,-.30,-.3),(2,.30,-.3),(-2,.30,-.3)]
    top=[(x,y,4) for x,y,_ in bot]
    for i in range(4):
        m.face(strip(bot,top,i),'wall',rect() if i%2==0 else rect(.321,0,.48,1))
    m.lid(top,'step0')
    m.lid(bot,'wet',reverse=True)
    return m
def pier():
    m=Clay('sw-pier-far')
    for j,(z,w,f,b) in enumerate([(-.30,.65,.60,.60),(2.57,.394,.33,.38),(4.4,.431,.414,.423)]):
        row=[(-w,-f,z),(w,-f,z),(w,b,z),(-w,b,z)]
        if j:
            for i in range(4):
                m.face(strip(prev,row,i),'p'+str(i),rect(0,(4.4-z)/4.7,1,(4.4-prev[0][2])/4.7))
        else:m.lid(row,'wet',reverse=True)
        prev=row
    m.lid(row,'vous',(.26,.058,.488,.793))
    return m
def gate():
    m=Clay('sw-arch-far')
    # Traced outline with the lower broken crest and two wider springers.
    arch=[(-3,-.3)]+[(-3*cos(i*pi/8),3+3*sin(i*pi/8)) for i in range(9)]+[(3,-.3)]
    profile=arch+[(5,-.3),(4.069,8.51),(2.81,8.57),(2.488,7.88),(-1.59,7.83),(-4.046,7.57),(-5,-.3)]
    sides=[]
    for side in [-1,1]:
        f=[(x,side*(1-(z+.3)*(.040 if i<11 else .048)),z) for i,(x,z) in enumerate(profile)]
        st=[(.5-x/10*side,(8.6-z)/8.9) for x,_,z in f]
        m.face(f,'facade' if side==-1 else 'rear',st,side>0)
        sides.append(f)
    for i in range(len(profile)):
        face=strip(sides[0],sides[1],i)
        if i<10:key='vault';st=[(.007,0),(.007,.975),(.993,.975),(.993,0)]
        elif i in (10,17):key='wet';st=rect()
        elif i in (11,16):key='wet';st=[(.016,.98),(.016,.002),(.474,.002),(.474,.98)] if i==11 else [(.51,0),(.51,1),(.962,1),(.962,0)]
        else:key='step1';st=rect()
        m.face(face,key,st,True)
    return m

def lamp():
    m=Clay('sw-lamp-far');g=Clay('hard-light')
    # Ground pieces have the same open soles as their near counterparts.
    bottom=[(-1.90,-.30,-.3),(-.60,-.30,-.3),(-.60,.4,-.3),(-1.9,.4,-.3)]
    top=[(-1.833,-.27,.437),(-.674,-.275,.437),(-.674,.366,.437),(-1.833,.366,.437)]
    for i,k in enumerate(['litrock','foot','rock','rock']):m.face(strip(bottom,top,i),k,rect(.08,.02,.94,.99))
    m.lid(top,'seat')
    # Square-to-triangle transition under the post.
    foot=[(-.335,-.36,-.3),(.313,-.355,-.3),(0,.36,-.3)]
    top=[(-.251,-.262,.241),(.243,-.27,.241),(.243,.269,.241),(-.267,.269,.241)]
    m.face(foot[:2]+[top[1],top[0]],'foot')
    m.face(foot[1:]+[top[2],top[1]],'wet')
    m.face([foot[2],top[3],top[2]],'wet',[(.09,.86),(.18,.08),(.78,.08)])
    m.face([foot[2],foot[0],top[0],top[3]],'foot')
    a=[(-.093,-.096,.241),(.095,-.091,.241),(0,.096,.241)]
    b=[(-.065,-.068,2.08194),(.067,-.066,2.08194),(0,.068,2.08194)]
    for i in range(3):
        m.face(strip(a,b,i),'fire' if i==0 else 'iron',[(0,.99),(0,.05),(1,.05),(1,.99)])
    m.lid([top[0],top[1],a[1],a[0]],'litrock')
    m.lid([top[1],top[2],a[2],a[1]],'litrock')
    m.lid([top[2],top[3],a[2]],'litrock')
    m.lid([top[3],top[0],a[0],a[2]],'litrock')
    beam=[]
    for x in [-.65,.65]:
        beam.append([(x,-.100,2.082),(x,.101,2.082),(x,x*.144,2.207)])
    for i in range(3):m.face(strip(*beam,i),'iron',[(.01,.91),(.01,.03),(.99,.03),(.99,.91)])
    for i in range(2):m.lid(beam[i],'rivet',axes=(1,2),reverse=i==0)
    for x in [-.582,.582]:
        m.face([(x-.077,-.074,2.08194),(x+.067,.068,2.08194),(x,0 if x<0 else -.137,1.86906 if x<0 else 1.898)],'iron',[(.02,0),(.2,0),(.12,1)],True)
    # Stone in the round and glass, each with a separate closed silhouette.
    x=.582
    weight=[(x+.16,-.11,1.61),(x+.16,.11,1.807),(x-.16,.11,1.807),(x-.16,-.11,1.61)]
    for i in range(4):
        j=(i+1)%4
        m.face([weight[i],weight[j],(x,-.137,1.898)],'weight',[(0,.64),(.58,.64),(.22,0)])
        m.face([weight[j],weight[i],(x,.137,1.528)],'weight',[(0,.49),(.58,.49),(.22,1)])
    x=-.582
    a=ring(x,0,1.369,.241,.245,4,.7854)
    b=ring(x,0,1.869,.209,.222,4,.7854)
    for i in range(4):g.face(strip(a,b,i),'glowFar')
    m.lid(a,'iron',reverse=True);m.lid(b,'rivet')
    return m,g
