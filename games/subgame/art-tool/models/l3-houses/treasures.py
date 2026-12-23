from sculpt import *

def shutter():
    m=Skin('shutter')
    # lobed cast rim, plank drum and raised nautilus boss. All one piece.
    n=16; o=0
    profile=[(1.15,.14),(1.283,.14),(1.35,.071),(1.35,-.112),(1.275,-.18),(1.15,-.18),(1.087,-.13),(.486,-.13),(.439,-.221)]
    rings=[front((0,0,0),r,n,y,o) for r,y in profile]
    m.f(rings[0],'tide',posuv((0,0,0),1.16))
    for i,(a,b) in enumerate(zip(rings,rings[1:])):
        for j in range(n):
            k=(j+1)%n
            q=[a[j],a[k],b[k],b[j]]
            if i==6:m.f(q,'tide',posuv((0,0,0),1.16))
            elif i==7:m.f(q,'iron',strip_uv(.25,.55,.26,.63))
            else:
                lo,hi=[(.01,.215),(.22,.36),(.27,.747),(.71,.84),(.77,.99),(.28,.49)][i]
                m.f(q,'iron',strip_uv((j%3)/3,(j%3+1)/3,lo,hi))
    c=(0,-.25,0)
    for j in range(n):m.f([rings[-1][j],rings[-1][(j+1)%n],c],'shell',posuv(c,.441))
    return m

def bell():
    m=Skin('bell')
    # actual open mouth. Interior returns up to a separate swinging tongue
    n=12
    profile=[(.103,-.12),(.162,-.281),(.407,-.322),(.566,-.481),(.59,-.622),(.657,-1.134),(.77,-1.426),(.874,-1.576),(.953,-1.682),(.937,-1.795),(.809,-1.794),(.668,-1.53),(.483,-.824)]
    rows=[.71,.495,.96,.817,.738,.453,.133,.041,.869,.797,.573,.26,.017]
    rings=[circle(n,r,z,off=0) for r,z in profile]
    for i,(a,b) in enumerate(zip(rings,rings[1:])):
        for j in range(n):
            u=(j%6)/6;v=u+1/6
            if j<6:u,v=1-u,1-v
            if i>=10:
                art='ink';lo,hi=[(.99,.676),(.676,.012)][i-10]
            else:
                art='gold'
                lo,hi=rows[i],rows[i+1]
                if i==1:lo,hi=.976,.908
                if i==7:lo,hi=.931,.828
                if i==8:lo,hi=.862,.976
                if i==9:lo,hi=.013,.126

            m.f([a[j],a[(j+1)%n],b[(j+1)%n],b[j]],art,strip_uv(u,v,lo,hi))
    m.lid(rings[0],'gold',clip=(.07,.47,.65,.97))
    m.lid(rings[-1],'ink')
    prev=None
    for z,r in [(-.824,.051),(-1.635,.064),(-1.775,.191),(-1.924,.162),(-2,.081)]:
        p=circle(6,r,z)
        if prev:m.strip(prev,p,'iron' if r<.08 else 'gold',v=(.44,.84))
        prev=p
    m.lid(prev,'iron')
    return m

def wheel():
    m=Skin('wheel')
    # tapering fluted support and integrated foot
    prev=None
    for i,(x,y,z,mat) in enumerate([(.45,.35,-.02,''),(.45,.35,.123,'moss'),(.396,.302,.22,'rim'),(.186,.16,.39,'iron'),(.197,.163,1.245,'tide'),(.284,.276,1.321,'iron'),(.278,.27,1.461,'iron'),(.221,.2,1.52,'iron')]):
        p=xyloop(x,y,min(x,y)*.411,z)
        # Give the wheel clearance to turn while keeping the cap's rear overhang.
        if z>1.3:p=[(u,max(v,-.226),a) for u,v,a in p]
        if prev:
            for j in range(8):
                clip=(.04,.96,.07,.97)
                if mat=='iron':clip=(.01,.403,.04,.22) if i==6 else (.32,.773,.24,.668)
                if mat=='tide':clip=((j%3)/3,(j%3+1)/3,.03,.99)
                if mat=='moss':clip= (0,.48,.5,.94)
                k=(j+1)%8
                m.f([prev[j],prev[k],p[k],p[j]],mat,strip_uv(*clip))
        prev=p
    m.lid(p,'iron',clip=(.22,.68,.32,.74))
    c=(0,-.30,1.)
    def rim(r,off,n=12):return front(c,r,n,off,pi/6-pi/n)
    # continuous wheel, punched between six spokes
    def hoop(r,d):
        return [(r*cos(pi/6+pi/3*k+j*w/r),c[1]+d,1+r*sin(pi/6+pi/3*k+j*w/r)) for k in range(6) for j,w in [(-1,.04),(1,.04),(1,pi*r/6)]]
    a,b,d,e,f=[hoop(r,z) for r,z in [(.410,.039),(.474,.058),(.531,.002),(.494,-.051),(.41,-.042)]]
    def glow(pts):
        m.f(pts,'gold',lambda p:(.50+.9*p[0],.693+.502*(p[2]-1)))
    for l,(r,s) in enumerate([(a,d),(d,e),(e,f)]):
        for j in range(18):
            k=(j+1)%18
            UV=[]
            for v,ring in enumerate([r,s]):
                for i in ([j,k] if not v else [k,j]):
                    x,y,z=ring[i]
                    UV.append((.53+.76*x,[.46,.77,.98,.54][l+v]+.035*(z-1)))
            m.f([r[j],r[k],s[k],s[j]],'gold',UV)
    p,q=[rim(.14,z) for z in (.044,-.04)]
    m.strip(q,rim(.096,-.066),'gold',v=(.94,.75))
    m.lid(rim(.096,-.066),'gold',(0,2),(.04,.5,.49,.96))
    ax=[(u,-.16-.003*(z-.39)/.855,z) for u,v,z in rim(.077,.141)]
    m.strip(p,ax,'iron',v=(.32,.69))
    for j in range(18):
        k=(j+1)%18
        if j%3:
            m.f([a[j],a[k],f[k],f[j]],'gold',strip_uv(.37,.55,.6,.77))
            continue
        l=j//3*2;h=(l+2)%12
        m.f([p[l+1],p[h],q[h],q[l+1]],'gold',strip_uv(.25,.6,.5,.8))
        for u,v in [(a,p),(f,q)]:glow([u[j],u[k],v[l+1],v[l]])
        for i in (0,1):m.f([a[j+i],f[j+i],q[l+i],p[l+i]],'gold',strip_uv(.54,.81,.47,.79))
    return m
