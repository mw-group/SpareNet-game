from math import *
def pairs(p):return zip(p,p[1:]+p[:1])
def circ(n,r,z,f=0):return [(cos(tau*i/n+f)*r,sin(tau*i/n+f)*r,z) for i in range(n)]
def rect(l=0,t=0,r=1,b=1):return [(l,b),(r,b),(r,t),(l,t)]
def cord(m,far):
    if far:
        # Three sides above, a short projecting shoulder and a lead point.
        t=circ(3,.031,2.4,pi/2)
        a=circ(3,.031,.235,pi/2)
        b=circ(3,.128,.235,pi/12)
        for i in range(3):
            j=(i+1)%3
            m.f([a[i],a[j],t[j],t[i]],'line',rect(.12,0,.68,1))
        # The cord ends flush at the upper face of the simplified bob.
        for i,(p,q) in enumerate(pairs(b)):
            if i==1:m.f(b,'lead',rect()[:3],(0,0,1))
            m.f([(0,0,0),q,p],'steel',[(.04,.6),(.10,.78),(.10,.57)])
        return
    t=circ(4,.03535534,2.4,pi/4)
    a=circ(4,.03535534,.30,pi/4)
    b=circ(4,.063,.26,pi/4)
    m.strip(a,t,'line',lambda i:rect(.12,0,.68,1))
    m.strip(b,a,'rivet',lambda i:rect(.16,.0,.21,.46))
    c=circ(8,.11,.201)
    d=c
    for i,(p,q) in enumerate(pairs(b)):
        r,s,t=c[2*i],c[2*i+1],c[(2*i+2)%8]
        m.f([r,s,p],'lead',[(0,.84),(.06,.84),(.036,0)])
        m.f([s,t,q],'lead',[(.25,.84),(.31,.84),(.29,0)])
        m.f([p,s,q],'lead',[(.1,0),(.13,.72),(.16,0)])
    for i,(p,q) in enumerate(pairs(d)):
        v=[.59,.32,.21,.55,.85,.43,.61,.20][i]
        m.f([(0,0,0),q,p],'steel',[(.1,v),(.14,v+.07),(.14,v)])
def marks(m,far,new=False):
    def draw(P,k,tx):
        m.f([(x,-.02,z) for x,z in P],k,tx,(0,-1,0))
    a=.025
    main=[(-a,.35),(a,.35),(a,1.3),(-a,1.284)]
    if not far and not new:
        main=[(-a,.35),(a,.35),(a,.405),(a,.472),(a,1.3),(-a,1.284),(-a,.435),(-a,.374)]
    draw(main,'cut' if new else 'old',[(.5+x/.05,(1.30-z)/.95) for x,z in main])
    if not new:
        for p in [[(-a,.374),(-a,.435),(-.115,.314)],[(a,.405),(.250,.596),(a,.472)]]:
            draw(p,'old',[(0,.12),(.95,.24),(.73,.45)])
    n=6 if far or not new else 12
    dots=[(.11*cos(tau*i/n),.16+.11*sin(tau*i/n)) for i in range(n)]
    draw(dots,'fresh' if new else 'well',[(.5+x/.22,.5-(z-.16)/.22) for x,z in dots])
    if not new:return
    def base(ps):m.f(ps,'tailings' if far else 'spall',[(.5+x/.81,.5-(y+.325)/.56) for x,y,z in ps])
    low=[(x,y,-1.6) for x,y in [(-.4,-.30),(-.19,-.6),(.235,-.53),(.4,-.25),(.144,-.05),(-.186,-.13)]]
    base(low[::-1])
    if far:
        for p,q in pairs(low):base([p,q,(.03,-.315,-1.45)])
        return
    cap=[(-.22,-.316,-1.52),(-.15,-.45,-1.52),(.195,-.405,-1.52),(.257,-.30,-1.52),(.092,-.22,-1.52),(-.163,-.249,-1.52)]
    for (p,q),(r,s) in zip(pairs(low),pairs(cap)):base([p,q,s,r])
    base(cap)
    def bar(x,w,h):
        return [(x-.19*y,-.344+.19*x+y,-1.52+z) for y,z in [(-w,0),(w,0),(w,h),(-w,h)]]
    a=bar(-.207,.050,.031)
    m.f(a[::-1],'paper')
    for j,(x,w,h) in enumerate([(-.108,.029,.052),(.026,.029,.052),(.236,.045,.07)]):
        b=bar(x,w,h)
        for i,((p,q),(v,u)) in enumerate(zip(pairs(a),pairs(b))):
            key=['lead','steel','shade'][j]
            tx=rect(.1,.02,.215,.62) if j==0 else rect(.13,.22,.21,.52)
            m.f([p,q,u,v],key,tx)
        a=b
    m.f(a,'lead',rect(.1,.01,.17,.49))
