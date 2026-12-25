"""Carve openings and grow the separate fabric folds and pocket utensil from the edges."""
from math import pi,cos,sin
import numpy as np
from sculpt import F,T,UV,point,face,row,join,trunk,boxes
def hole(name,triangle,inset,weights):
    n=next(i for i,q in enumerate(F) if set(q)==set(triangle))
    t=F.pop(n);tex=UV.pop(n);key=T.pop(n)
    assert key==name
    r=[point(q,weights) for q in inset]
    # keep a continuous edge around the opening in the fabric
    for j in range(len(t)):
        a,b=t[j-1],t[j]
        i=triangle.index(a);k=triangle.index(b)
        u=.67*np.mean(tex,0)+.33*np.array(tex[j-1])
        v=.67*np.mean(tex,0)+.33*np.array(tex[j])
        face(key,(a,tex[j-1]),(b,tex[j]),(r[k],v),(r[i],u))
    return r
def bow():
    # woven band gathered into a knot, then fanned into thick, folded loops
    cut={271,248,249,295,272,273}
    for k in range(len(F)-1,-1,-1):
        if set(F[k])<=cut:F.pop(k);UV.pop(k);T.pop(k)
    profile=[(0,.806,.216,.049,.039),(.026,.806,.215,.037,.032),(.086,.793,.220,.045,.057),(.156,.792,.208,.043,.073),(.18,.793,.208,.027,.062)]
    rings={}
    for s in [-1,1]:
        for k,(x,z,y,dy,dz) in enumerate(profile):
            if k==0 and s==1:continue
            r=[]
            for j in range(8):
                if j in (0,1) and k<2:
                    r.append([[248,272],[271,295],[249,273]][0 if not k else (1 if s>0 else 2)][j])
                    continue
                a=(j-.5)*pi/4
                h=z+dz*sin(a)+.004*s*k
                co=[s*x,y-dy*cos(a)+max(0,.807-h)*.44,h]
                r.append(point(co,trunk(0,.18,.807)))
            rings[k*s]=r
    for k in range(-4,4):
        u=[.015,.09,.275,.424,.5,.576,.725,.91,.985]
        def strip(i):
            return [(n,(u[i+4],j/8)) for j,n in enumerate(rings[i]+rings[i][:1])]
        a,b=strip(k),strip(k+1)
        for j in range(1 if -1<=k<1 else 0,8):
            face('bow',a[j],b[j],b[j+1],a[j+1])
    for s in (-1,1):
        r=rings[s*4]
        a=point([s*.191,.225,.795+s*.015],trunk(0,.18,.807))
        for j in range(8):
            face('bow',(r[j],(.5+.485*s,j/8)),(r[(j+1)%8],(.5+.485*s,(j+1)/8)),(a,(.5+.5*s,.5)))
    boxes['bow']=(385,909,174,110)

def clothends():
    # two kerchief ends sprout from the knot under the centre point of the scarf
    for s,base in [(-1,[806,818,805]),(1,[806,818,807])]:
        name='tie'+str(s)
        for k in range(len(F)-1,-1,-1):
            if set(F[k])==set(base):F.pop(k);T.pop(k);UV.pop(k)
        prev=row([base[j] for j in (0,2,1)],0)
        for t,(x,y,z,w,d) in enumerate([(.032,.239,1.245,.028,.019),(.066,.272,1.218,.049,.024),(.12,.289,1.158,.043,.022)]):
            r=[]
            for j in range(6):
                a=pi*(j+.05)/3
                l=cos(a)*w
                co=[s*(x-l*.79),y-sin(a)*d,z-l*.616]
                r.append(point(co,'head'))
            join(name,prev,row(r,[.18,.43,.77][t]))
            prev=row(r,[.18,.43,.77][t])
        tip=point([s*.158,.306,1.108],'head')
        for j in range(6):face(name,prev[j],prev[j+1],(tip,(.5,1)))
        boxes[name]=(570+112*(s==1),945,102,74)
def spoon():
    # Cut the slot into the top of the pocket. The back of the carved bowl is convex.
    tri=[178,179,210]
    w=trunk(.105,-.20,.651)
    r=hole('skirt',tri,[(.103,-.266,.652),(.13,-.251,.65),(.114,-.253,.676)],w)
    prev=row([r[j] for j in (2,0,1)],0)
    for x,y,z,rx,ry,n,v in [(.118,-.276,.682,.017,.014,5,.13),(.143,-.257,.75,.019,.015,6,.435),(.16,-.236,.785,.042,.02,8,.591),(.171,-.228,.832,.051,.022,10,.784),(.181,-.222,.865,.036,.015,8,.92)]:
        ring=[]
        for k in range(n):
            a=2*pi*k/n
            wid=rx*sin(a);deep=ry*cos(a)
            co=[x+.91*wid+.38*deep,y+.36*wid-.925*deep,z-.32*wid]
            ring.append(point(co,w))
        ring=ring[n//2:]+ring[:n//2]
        join('ladle',prev,row(ring,v));prev=row(ring,v)
    tip=point([.184,-.221,.878],w)
    for a,b in zip(prev,prev[1:]):face('ladle',a,b,(tip,(.5,1)))
    boxes['ladle']=(794,948,221,71)

