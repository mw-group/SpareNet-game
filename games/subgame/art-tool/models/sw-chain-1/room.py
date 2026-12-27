from forge import *
from mathutils.geometry import delaunay_2d_cdt

def felt(m):
    if m.far:
        edge=[(-1,-.7),(1,-.7),(1,.7),(-1,.7)]
        well=[]
    else:
        edge=[(-1,-.57),(-.96,-.665),(-.84,-.7),(.82,-.7),(.961,-.673),(1,-.562),
              (.99,.57),(.942,.666),(.831,.7),(-.855,.69),(-.966,.634),(-1,.542)]
        well=[(-.554,.318,.021),(-.543,-.302,.02),(.4,.005,.023),(-.58,0,.046),
              (-.19,.31,.048),(-.21,-.34,.047),(.083,0,.046),(.729,.067,.05)]
    base=[(x,y,0) for x,y in edge]
    top=[(x,y,.05 if m.far else .048+.002*sin(i*2.26)) for i,(x,y) in enumerate(edge)]
    for i in range(len(edge)):
        m.strip(band(top,base,i),'rug',.35,.92,170,i%2)
    m.plane(base,'rug',0,1,-1,1,-.7,.7)
    pts=top+well
    planar=[Vector(p[:2]) for p in pts]
    _,_,faces,orig,_,_=delaunay_2d_cdt(planar,[],[],0,1e-6)
    for f in faces:m.plane([pts[orig[i][0]] for i in f],'rug',0,1,-1,1,.7,-.7)

def straw(m):
    # Rounded corners, flattened long axis and kicked-up binding.
    if m.far:
        contour=[(-.95,-.4),(.95,-.4),(.95,.4),(-.95,.4)]
    else:
        contour=[(-.95,-.336),(-.89,-.397),(-.49,-.4),(.185,-.388),(.644,-.4),(.804,-.396),(.921,-.375),(.95,-.317),
                 (.938,.356),(.89,.399),(.787,.39),(.62,.4),(-.14,.393),(-.66,.399),(-.912,.372),(-.95,.31)]
    def point(x,y,top):
        d=max(0,(x-.665)/.285)
        rise=.015*d*d*(1-max(0,y)*.57)
        if m.far: return (x,y,(.05 if x<0 else .068) if top else 0)
        return (x,y,rise+(.055 if top else 0))
    a=[point(x,y,True) for x,y in contour]
    b=[point(x,y,False) for x,y in contour]
    # Separate polygons so the bend is a cylinder, without diagonal ridges.
    def finish(ps):
        m.plane(ps,'straw',0,1,-.95,.95,.4,-.4)
    for ps in [a,b]:
        if m.far:finish(ps)
        else:
            finish(ps[:5]+ps[11:])
            finish([ps[i] for i in (4,5,10,11)])
            finish(ps[5:11])
    for i in range(len(a)):
        m.strip(band(a,b,i),'straw',.49,.94 if i not in (7,15) else .08,251,i%2)

def bed(m):
    if m.far:
        f=[(-1,-.45,.45),(.99863,-.45,.45),(.8315,-.4255,0),(.7673,-.4392,.3586),(-.7597,-.4274,.3592),(-.8388,-.4407,0)]
        b=[(-.9827,.4479,.45),(.96574,.45,.42853),(.92066,.434015,0),(-.74736,.45,.34839),(-.9325,.4007,0)]
        for ps in [f,b]:
            m.f(([ps[0],ps[1],ps[3],ps[4]] if ps==f else [ps[0],ps[1],ps[3]]),
                'bed',rect(.012,.016,.99,.105) if ps==f else [(.01,.02),(.99,.02),(.09,.12)])
            m.f([ps[0],ps[-1],ps[-2]],'bed',[(.92,.04),(.71,.09),(.9,.132)])
            if ps==f:m.f([ps[1],ps[2],ps[3]],'bed',[(.92,.04),(.71,.09),(.9,.132)])
        m.f([f[0],f[1],b[1],b[0]],'bed')
        m.f([f[3],f[4],b[3],b[1]],'bed')
        m.strip([f[2],b[2],b[1],f[1]],'wood',.38,.38)
        m.f([f[3],b[1],b[2],f[2]],'wood',rect(.03,.01,.94,.53))
        m.strip([f[0],b[0],b[-1],f[-1]],'wood',.38,.38)
        m.f([f[4],b[3],b[-1],f[-1]],'wood',rect(.03,.01,.94,.53))
        return
    # Single continuous bent profile through both splayed plank trestles and the board ends.
    # The central relief in the two aprons is cut from the same surface.
    for k in [-1,1]:
        for s in [-1,1]:
            def p(x,y,z):return (k*x,y*s,z)
            end=[p(.965,.45,.45),p(1,.433,.425),p(.993,.433,.358),
                 p(.916,.417,.358),p(.932+s*.041,.422,0),p(.871+s*.041,.422,0),
                 p(.767,.417,.358)]
            if s==-1:front=end
            else:back=end
        for i in (0,1,2):
            t=['bed','wood','wood'][i]
            m.strip([front[i],back[i],back[i+1],front[i+1]],t,.32,.3,134 if t=='wood' else 222)
        def upright(edge):
            def at(y,z):
                x=(.932 if edge==4 else .871)+y*.097-.12*z
                return (k*x,y,z)
            return [front[edge],at(-.283,0),at(-.222,.058),at(.213,.058),at(.28,0),back[edge]]
        a,b=upright(4),upright(5)
        for foot,t in [(a,3),(b,6)]:
            ps=[front[t],back[t],*foot[::-1]]
            m.f(ps,'wood',[(.04+.912*(p[1]+.422)/.844, .02+(.358-p[2])*1.55) for p in ps])
        for i in range(5):
            m.strip(band(a,b,i),'wood',.4,.1+i*.16)
        for s,end in [(-1,front),(1,back)]:
            m.f(end[3:7],'bed',[(.024,.355),(.201,.355),(.201,.52),(.024,.52)])
            m.f([end[0],end[1],end[2],end[3],end[6]],'bed',[(.967,.028),(.997,.053),(.997,.189),(.958,.189),(.899,.189)])
        if k==-1:left,right=front,back
    m.f([left[0],front[0],back[0],right[0]],'bed')
    m.f([left[6],front[6],back[6],right[6]],'bed',rect(.09,0,.91,1))
    for l,r in [(left,front),(right,back)]:
        m.f([l[0],r[0],r[6],l[6]],'bed',[(0,.665),(1,.665),(.9,.776),(.1,.776)])
