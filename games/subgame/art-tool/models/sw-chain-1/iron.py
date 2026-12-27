from forge import *
from mathutils.geometry import delaunay_2d_cdt
from itertools import chain

def gallery(m):
    # Four corners of the two openings either side, joined into two half-posts.
    far=m.far
    def profile(s,k): # sign of depth, left or right post
        return [(k*x,s*y,z) for x,y,z in (
            (1,.06,0),(.924,.06,.12),(.944,0 if far else .06,.53),
            (.944,.06,.57),(.944,.06,1.04),(1,.06,1.10))]
    rows={}
    for s in [-1,1]:
        ends=[profile(s,k) for k in [-1,1]]
        for k,q in zip([-1,1],ends):
            if far:
                uv=[(.02+z*.37,.5+(1-abs(x))*6) for x,y,z in q]
                m.f(q,'rail2',[(.02+z*.37,.26+(1-abs(x))*5.2) for x,y,z in q])
            else:
                q[0]=(k*.924,s*.06,0)
                q[5]=(k*.944,s*.06,1.1)
                for i,j,t in [(0,1,'rust'),(1,2,'rail2'),(2,3,'stud'),(3,4,'rail2'),(4,5,'iron')]:
                    a,b=q[i],q[j]
                    c=(k,b[1],b[2]);d=(k,a[1],a[2])
                    if t=='rust':m.f([d,a,b,c],t,rect(.13,1,.18,.08))
                    elif t=='rail2':m.f([a,b,c,d],t,[(.02+z*.37,.26+(1-abs(x))*5.2) for x,y,z in [a,b,c,d]])
                    else:m.strip([a,b,c,d],t,.25*i,.14,305)
        for i in range(6):
            a,b=ends[0][i],ends[1][i]
            if far:row=[a,b]
            else:
                y=[.056,.056,.047,.047,.049,.049][i]
                xs=[-.88,.88] if i>3 else []
                if i in (2,3):xs=[-.57,-.34,.09]
                row=[a]+[(x,s*y,a[2]-(.027 if x==-.34 else 0)) for x in xs]+[b]
            rows[s,i]=row
        for i,t in ((0,'rust'),(2,'rail2'),(4,'rail')):
            lo,hi=rows[s,i],rows[s,i+1]
            for j in range(len(lo)-1):
                f=band(hi,lo,j)
                span=[.84,.34,.44][i//2]
                m.f(f,t,[((p[0]+1)*.5, .1 if u<2 else .1+span) for u,p in enumerate(f)])
    for i,t in enumerate(['oxide','black','black','tear','black','iron']):
        a,b=rows[-1,i],rows[1,i]
        if far and i==2:continue
        for j in range(len(a)-1):
            ps=band(a,b,j)
            if t in ['oxide','iron'] and dist(*ps[:2])>1.31:
                # continuous iron trim along the long rails
                m.strip(ps,'tear' if i==5 else 'black',.5,.1,250)
            else:m.strip(ps,t,.46,.15,256)
        if not far and i in [0,5]:
            for k,j in [(-1,0),(1,-1)]:
                m.strip([a[j],b[j],(k,.06,a[j][2]),(k,-.06,a[j][2])],t)
    for j in [0,-1]:
        for i in [1,3]:
            a,b,c,d=rows[-1,i][j],rows[-1,i+1][j],rows[1,i+1][j],rows[1,i][j]
            if b==c:m.f([a,b,d],'oxide',[(.4,.15),(.72,.3),(.4,.4)])
            else:m.strip([a,b,c,d],'oxide',.18,.69,268)

def stair(m):
    # The webs and the plates share their edges. Holes in the inner web follow each tread.
    far=m.far
    def V(x,s,h):
        return (x,s-1.5,.6*s+h)
    def plate(i,x):
        l=i/3+.023;r=(i+1)/3-.056
        z=(i+1)*.2
        if far:
            l=i/3+.025;r=(i+1)/3-.005
            return [(x,l-1.5,z+.00015),(x,r-1.5,z-.01656),(x,r-1.5,z-.03),(x,l-1.5,z-.03015)]
        return [(x,l-1.5,z),(x,r-1.5,z),(x,r-1.5,z-.03),(x,l-1.5,z-.03)]
    for i,sel in enumerate([0,1,0,2,1,0,1,2,0]):
        a,b=plate(i,-.81),plate(i,.81)
        m.f([a[0],b[0],b[1],a[1]],'step'+str(sel),rect(1 if i%2 else 0,0,0 if i%2 else 1,1))
        m.strip([a[0],b[0],b[3],a[3]],'rail2',i/9,.27,293,i%2)
        if not far:
            m.strip([a[1],b[1],b[2],a[2]],'rail',.8-i/12,.25,265)
            m.strip([a[3],b[3],b[2],a[2]],'step0',i/9,.85,241,i%3)
    for k in [-1,1]:
        a,b=k*.81,k*.9
        posts=[.20,1.50,2.80]
        # A roll formed rail with a flat land on the underside for the post tenons.
        section=[(.819,1.066),(.891,1.066),(.9,1.112),(.881,1.143),(.829,1.143),(.81,1.112)]
        if far:section=[(.81,1.066),(.9,1.066),(.855,1.143)]
        for mode in [0,1]:
            cuts=[(s-.06,s+.06) if mode==0 else (s-.036,s+.036) for s in posts] if not far else []
            keys=[0,*chain.from_iterable(cuts),3]
            if mode==0:
                cross=[(.81,.2),(.9,.2),(.9,0),(.81,0)]
                mats=['rail2','stud','black','black']
            else:
                cross=section
                mats=['black','rail','rail'] if far else ['black','rail2','tear','iron','tear','rail']
            for edge,(x,h) in enumerate(cross):
                x2,h2=cross[(edge+1)%len(cross)]
                if edge==0 and not far:
                    for lo,hi in zip(keys[::2],keys[1::2]):
                        ps=[V(k*x,s,h) for s in [lo,hi]]+[V(k*x2,s,h2) for s in [hi,lo]]
                        m.strip(ps,mats[edge],lo/3,.41,257)
                    continue
                left=keys if edge==1 else [0,3]
                right=keys if edge==len(cross)-1 else [0,3]
                ps=[V(k*x,s,h) for s in left]+[V(k*x2,s,h2) for s in right[::-1]]
                t=mats[edge]
                if mode==0 and edge==3 and not far:
                    # planar triangulation with nine rectangular apertures
                    loops=[ps]+[plate(i,a) for i in range(9)]
                    flat=list(chain.from_iterable(loops))
                    planar=[Vector((p[1],p[2])) for p in flat]
                    ed=[];index=0
                    for loop in loops:
                        ed.extend((index+i,index+((i+1)%len(loop))) for i in range(len(loop)))
                        index+=len(loop)
                    vs,_,tris,orig,*_=delaunay_2d_cdt(planar,ed,[],0,1e-7)
                    for tri in tris:
                        pp=[flat[orig[i][0]] for i in tri]
                        mid=sum((Vector(p) for p in pp),Vector())/3
                        if any(l[0][1]<mid.y<l[1][1] and l[2][2]<mid.z<l[0][2] for l in loops[1:]):continue
                        if not 1e-6<mid.z-.6*(mid.y+1.5)<.199999:continue
                        m.f(pp,t,[((p[1]+1.5)/3,1-(p[2]-.6*(p[1]+1.5))/.2) for p in pp])
                else:
                    if t=='iron':t='tear'
                    length=math.hypot(x-x2,h-h2)
                    off=[.1,.07,.52,.25,.11,.18][edge]
                    span=min(.98,length*145/35)
                    start=off*(1-span)
                    if mode==0 and edge in [1,3]:start,span=.01,.98
                    if mode==1 and edge in [1,5]:start=.02
                    v0,v1=(start,start+span) if h>=h2 else (start+span,start)
                    m.f(ps,t,[(s/3,v0) for s in left]+[(s/3,v1) for s in right[::-1]])
        for j,s in enumerate(posts):
            if far:
                for u,w in [((.819,.036),(.891,.036)),((.891,.036),(.891,-.036))]:
                    # far upright
                    ps=[V(k*x,s+y,h) for (x,y),h in [(u,.200002),(u,1.065998),(w,1.065998),(w,.200002)]]
                    m.strip(ps,'rail2',.37,.3,223)
            else:
                def base(w,d,h):
                    return [V(k*x,s+y,h) for x,y in [(.855-w,-d),(.855-w,d),(.855+w,d),(.855+w,-d)]]
                levels=[base(.045,.06,.2),base(.032,.036,.322),base(.036,.036,1.066)]
                for l,(p,q) in enumerate(zip(levels,levels[1:])):
                    for i in range(4):
                        ps=[p[i],q[i],q[(i+1)%4],p[(i+1)%4]]
                        m.strip(ps,['rust','rail2' if i%2 else 'black'][l],.15+.22*j,.15,280,i%3)

