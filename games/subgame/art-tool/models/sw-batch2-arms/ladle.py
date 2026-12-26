from brush import *
import forge as F
from math import tau
def shell(b,side):
    x,y=b.x,b.y
    r,a=b.round()
    s=sin(a);c=-cos(a);L=.74*c-.68*s
    q=r+.013*b.rag+.008*b.wash
    hammered=go(q,.125,.21)*noise((a+.09*sin(6*r))/0.17,r*5,b.k)*19+go(q,.15,.27)*noise(a*16,r*11,b.k+4)*10
    dry=noise(a*8,q*44,b.k)+b.rag
    if side=='out':
        z=40+go(L,-.05,.48)*27+go(L,.6,.21)*32+17*go(q,.87,.12)+b.ink*.76+hammered
        z+=go(.53-q,0,.08)*12+23*go(L,.28,.4)*stripe(q,.75,.052,.068)
        z-=stripe(q,.89,.022,.032)*31
        z=mix(z,162+38*b.rag,go(q,.913,.037)*go(dry+.6*L,-.53,.5))
        z=mix(z,233+12*b.fine,go(q,.939,.018)*go(dry+.45*L,-.33,.4))
        # Broken reflected light is set back into the curvature to read from behind.
        grazing=band(q,.785+.024*b.rag,.895,.032)*go(L+.63*dry+.4*b.cloud,.31,.29)
        z=mix(z,193+b.ink,grazing*.89)
        z=mix(z,233+.58*b.ink,stripe(q,.824+.024*b.rag,.021,.039)*go(L+.72*dry,.16,.28))
        # slag ring and the runs of congealed lead left by the pouring beak
        for x0,y0,l,w in [(.865,.683,.31,.02),(.789,.594,.105,.014),(.306,.86,.33,.027),(.342,.82,.17,.009),(.458,.921,.20,.012),(.215,.80,.18,.011),(.61,.92,.22,.01)]:
            v=sat((y0-y)/l)
            p=x0+.01*sin(v*6)+(.5-x0)*.18*v
            run=stripe(x+.007*b.rag,p,w*(1-.81*v+.24*b.grit),.006)*band(y,y0-l,y0,.01)
            m=maximum(run,b.dab(x0,y0,w*1.7,.051,.18,.7))
            m=maximum(m,b.dab(x0+(.5-x0)*.18,y0-l,w*.54,.017,0,.6))
            z=mix(z,24,m)
            z=mix(z,163+32*b.rag,m*go(x-p,.001,.008))
            z=mix(z,226,m*stripe(x+.003*b.rag,p+.003,.003,.004))
        a0=go(b.fine*.5+b.grit+.6*b.wash,.64,.13)
        z=mix(z,178+b.ink,a0*go(q,.62,.35)*go(.69-b.x+.4*b.y,.14,.46))
    elif side=='in':
        z=22+16*r+15*L+b.ink*.56+hammered*.6+10*dry
        z+=stripe(q,.63,.05,.06)*16+11*stripe(q,.3,.045,.07)
        z+=go(q,.66,.18)*go(-L,.05,.36)*60
        z=mix(z,12+b.ink*.28,stripe(q,.835,.028,.025))
        z=mix(z,140+19*dry+47*L,go(q,.908,.042))
        z=mix(z,239+b.ink*.5,band(q,.932,1.11,.016)*go(dry+.32*L,-.81,.35))
        z+=65*go(b.grit+b.fine,.81,.17)*band(q,.65,.9,.05)
    else:
        z=195+10*L+b.ink*.54+13*b.wash
        z+=21*go(y-.18*x+.08*b.wash,.29,.045)
        z+=16*stripe(q,.81,.018,.02)
        z-=stripe(q,.884,.041,.031)*(42-14*L)
        z+=36*go(q,.93,.04)*go(dry,-.6,.3)
        z+=b.dab(.34,.61,.36,.094,.39,.32)*29+b.dab(.38,.68,.25,.018,.33)*22
        z-=b.dab(.64,.28,.24,.045,.21,.5)*28
        z=mix(z,108+20*dry,go(q,.957,.04)*go(-L,.28,.53))
        for X,Y,S in [(.29,.26,.05),(.255,.315,.022),(.38,.24,.013),(.72,.78,.028),(.83,.68,.019)]:
            t=sqrt((x-X)**2+(y-Y)**2)+.002*b.rag
            z+=stripe(t,S,.004,.005)*(-26+490*(y-Y))
    return z
def staff(b,j):
    x,y=b.x,b.y
    l=[-474,95,717,1333];h=l[j]+(l[j+1]-l[j])*y
    u=x+.012*b.flow+.006*b.rag
    z=27+b.ink*.55+17*b.fiber+17*b.flow
    z+=37*band(u,.55,.84,.043)+14*band(u,.12,.24,.04)
    z-=16*stripe(u,.40,.067,.035)
    z+=23*go(h,1050,114)*band(x,.14,.82,.06)
    for c,w,t in [(.167,.028,156),(.80,.042,212),(.657,.039,205),(.01,.02,103),(.325,.029,175)]:
        z=mix(z,t+b.ink*.8,stripe(x,c,w*(1+b.flow*.78+b.fiber*.55+b.rag*.45),.025)*go(b.wash+.68*b.rag,-.46,.37))
    if j==0:

        for k in range(4):
            d=h-(-36+24*k)+6*sin(2*pi*x)
            z=mix(z,z*.28+5,band(d,-11,5,4)*band(x,.17,.79,.16))
            z+=stripe(d,6,2.5,5)*band(x,.25,.82,.15)*84
    if j==2:
        z+=go(h,1250,58)*33
        z+=go(b.grit+b.fine,.62,.28)*112*go(h,1090,128)
    return z
def endmetal(b):
    x=b.x-.5;y=b.y-.46
    r=sqrt(x*x+y*y)+.021*b.rag
    z=48+b.ink+22*b.flow+17*b.fiber+15*go(-x,0,.07)
    z+=stripe(r,.227,.022,.036)*118*go(b.flow+.43*b.grit,-.55,.48)
    z+=stripe(r,.408,.035,.047)*138*go(b.wash+.61*b.fine,-.31,.26)
    z+=stripe(x,-.28,.026,.071)*62
    return z
def hanger(b,top):
    sides=[]
    for k,z in enumerate([-2,16]):
        a0,a1,a2=[top[i] for i in ([5,0,1] if k==0 else [4,3,2])]
        out=[a0,a1,a2]+[b.vert(x+8,y,z) for x,y in [(29,-499),(31,-526),(16,-547),(-14,-550),(-30,-530),(-28,-502)]]
        inner=[b.vert(x+8,y,z) for x,y in [(-8,-495),(9,-496),(17,-515),(9,-534),(-8,-534),(-16,-515)]]
        def face(row):b.planar(row,'eye'+str(k),lambda x,y,z:((x-8)/70+.5,(y+552)/82))
        for j,l in enumerate([0,0,1,1,2,3,4,4,5]):
            m=[0,0,1,1,2,3,4,4,5][(j+1)%9]
            face([out[j],out[(j+1)%9],inner[m]]+([inner[l]] if m!=l else []))
        sides.append((out,inner))
    for k in range(2):
        r,q=[side[k] for side in sides]
        for j in range(2 if not k else 0,len(r)):
            l=(j+1)%len(r)
            x=(j-2)/7 if not k else j/6
            y=x+(1/6 if k else 1/7)
            b.face([r[j],r[l],q[l],q[j]],'edge'+str(k),[(x,0),(y,0),(y,1),(x,1)])
def build():
    a=Sheet(82)
    a.cut('back',5,5,246,246,shell,'out');a.cut('mouth',261,5,246,246,shell,'in')
    a.cut('lead',5,261,246,246,shell,'pool')
    for j in range(3):a.cut(j,261+85*j,343 if j<2 else 261,76,164 if j<2 else 246,staff,j)
    for j in range(2):a.cut('eye'+str(j),261+85*j,261,76,72,endmetal)
    # use the two unpainted corners of the interior chart for the eye walls
    for j in range(2):
        a.cut('edge'+str(j),261+j*207,5,39,13,lambda b:(88 if j==0 else 31)+b.ink+14*b.fiber)
    sew(a,0,1);sew(a,1,2)
    for i in range(3):sew(a,i,i,1,5)
    b=F.Body('ladle',a)
    rings=[];n=18
    for k,(r,z) in enumerate([(48,-107),(104,-83),(149,-36),(172,16),(180,66),(165,65),(159,40),(120,-45),(67,-85)]):
        row=[]
        for i in range(n):
            if k in (0,8) and i%3==1:continue
            t=tau*i/n
            sp=[0,0,0,13,37,34,20,0,0][k]*{3:.06,4:1,5:.23}.get(i,0)
            rr=r+(1.35*sin(3*t+.4)+.8*sin(5*t))*min(r/120,1)
            row.append(b.vert(rr*sin(t)+sp,1473-rr*cos(t)-.12*sp,z if k==6 else z+1.65*sin(t*5+.17)+sp*.19))
        rings.append(row)
    rr=[.091,.21,.322,.411,.479,.448,.331,.229,.118]
    b.face(rings[0],'back',[v for i,v in enumerate(F.disc(n,rr[0])) if i%3!=1])
    for j,(s,t) in enumerate(zip(rings,rings[1:])):
        k='back' if j<4 else 'mouth'
        if j in (0,7):
            outer,inner=(t,s) if j==0 else (s,t)
            ua=F.disc(n,rr[1 if j==0 else 7]);ub=[v for i,v in enumerate(F.disc(n,rr[0 if j==0 else 8])) if i%3!=1]
            h=0
            for i in range(18):
                l=(i+1)%18;w=(h+(i%3!=0))%12
                b.face([outer[i],outer[l],inner[w]]+([inner[h]] if h!=w else []),k,[ua[i],ua[l],ub[w]]+([ub[h]] if h!=w else []))
                h=w
            continue
        b.link(s,t,k,F.disc(n,rr[j] if j!=4 else .499),F.disc(n,rr[j+1]),[0,17] if j==2 else [])
    b.face(rings[-1],'mouth',[v for i,v in enumerate(F.disc(n,rr[-1])) if i%3!=1])
    neck=[rings[2][i] for i in (0,1)]+[rings[3][i] for i in (1,0,-1)]+[rings[2][-1]]
    prev=None
    for h,r,x,z in [(-474,18,8,7),(-48,18,0,0),
                    (-36,15.1,0,0),(-24,18,0,0),(-12,15,0,0),(0,18,0,0),(12,15,0,0),(24,18,0,0),(36,15.1,0,0),(48,18,0,0),
                    (95,18,1,0),(717,18.2,23,9),(1148,19,3,-8),(1254,30,0,-11),(1333,0,0,0)]:
        row=F.ring(b,6,h,r*1.085,z,x,min(r,20)) if r else neck
        if prev is None:hanger(b,row)
        else:
            j=0 if h<=95 else 1 if h<=717 else 2
            lo,hi=[(-474,95),(95,717),(717,1333)][j]
            b.bridge(prev,row,j,(last-lo)/(hi-lo),(h-lo)/(hi-lo))
        last=h;prev=row
    p=F.Body('lead',a)
    # The meniscus meets the inside ring exactly, around the whole perimeter.
    out=[];uv=[]
    for v in rings[6]:
        x,y,z=b.v[v]
        out.append(p.vert(x,y,40));uv.append((.5+x/358,.5+(y-1473)/334))
    inn=[p.vert(138*sin(tau*i/11),1473-138*cos(tau*i/11),34) for i in range(11)]
    u=F.disc(11,138/344);p.face(inn,'lead',u)
    j=i=0
    while i<n or j<11:
        l=i%n;h=j%11
        if (i+1)*11<(j+1)*n:
            p.face([out[l],out[(l+1)%n],inn[h]],'lead',[uv[l],uv[(l+1)%n],u[h]]);i+=1
        else:
            p.face([out[l],inn[(h+1)%11],inn[h]],'lead',[uv[l],u[(h+1)%11],u[h]]);j+=1
    return [b.fix(),p.fix()]
