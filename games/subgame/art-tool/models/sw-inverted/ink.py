"""An atlas-space ink wash. Measurements in metres in the local pattern of each piece."""
from motion import *
def sat(x):return np.clip(x,0,1)
def ramp(x,a,b):
    t=sat((x-a)/(b-a))
    return t*t*(3-2*t)
def blob(d,w):return np.exp(-(d/w)**2)
def line(d,w=.003):return ramp(abs(d),1.6*w,.42*w)
def fract(x):return x-np.floor(x)
rng=np.random.default_rng(331)
grain=rng.uniform(-1,1,(256,256))
def noise(x,y):
    i=np.floor(x).astype(int);j=np.floor(y).astype(int)
    a=x-i;b=y-j
    return mix(mix(grain[i%256,j%256],grain[(i+1)%256,j%256],a),
        mix(grain[i%256,(j+1)%256],grain[(i+1)%256,(j+1)%256],a),b)
def roll(t):return fract(t+.5)-.5
def surface(group,p,n,st):
    x,y,z=p.T;nx,ny,nz=n.T
    s,t=st.T
    rough=noise(x*275+z*197,y*296-z*86)
    wash=noise(x*29+z*16,y*33-z*14)
    bite=noise(x*105-z*85,y*102+z*44)
    jitter=.0036*wash+.0017*bite+.0009*rough
    sun=(-.64*nx-.76*ny-.29*nz+.125*wash)
    light=32*ramp(sun,-.42,.51)+18*ramp(sun,.37,.62)-39*ramp(sun,-.12,-.59)
    light-=22*ramp(abs(nz+.04)+.074*wash,.62,.26)*ramp(sun,.21,-.27)
    light+=4*np.round(noise(43*x+14*z,34*y)*2.1)
    # rim follows the skyward contour in the view from the room
    rim=ramp(abs(nz+.19+bite*.044),.43,.092)*ramp(-.69*nx-.84*ny+wash*.27,-.35,.24)
    rim*=ramp(.66*wash+.26*bite+.17*rough,-.43,-.08)
    # Keep the underside quiet. Narrow paper at the turn, broken with the large brush.
    rim*=.54+.46*ramp(noise(x*12+z*10,y*13-z*8),-.43,.17)
    def paper(v,r=1):return mix(v,246+6*bite+4*rough,rim*r)
    def drag(u,v):
        a=u+.005*noise(u*17,v*12)+.0015*bite
        # broken broad dry brush with occasional hard bristle tracks
        g=noise(a*38,v*13)
        return (np.round(g*2.4)/2.4)*16+noise(a*111,v*26)*10+noise(a*340,v*56)*5-10*ramp(noise(a*216,v*14),-.47,-.76)
    if group=='veil':
        a,b,h=((p-bind.p['head'])@bind.r['head']).T
        h+=1.689
        u=abs(a)
        eye=(u-.036)/.019
        q=h+.19*(u-.036)+.0016*wash+.0008*bite
        depth=blob(eye,1.22)*blob(q-1.784,.016)
        front=ramp(b,.021,.058)
        fl=q-.43*u+.006*np.sin(38*a)+.007*wash
        k=roll(fl*35.4)
        shade=drag(q-.52*u,a)*.53-16*line(k,.071)*ramp(h,1.797,1.727)
        val=153+light*.77+12*ramp(h,1.73,1.82)+shade
        val+=front*(14-66*depth-15*blob(eye,.81)*blob(q-1.78,.007)+9*blob(eye,.95)*blob(q-1.798,.005))
        val-=13*blob(h-1.723,.025)
        fold=roll((h-.41*u-.078*a+.0012*wash+.0008*bite)*31.6)
        val+=(-26*line(fold+.124,.068)+12*blob(fold-.01,.12))*ramp(h,1.79,1.725)
        val-=28*ramp(u,.066,.083)
        val+=front*(12*blob(q-1.768,.005)*blob(eye,.97)-17*blob(q-1.789,.006)*blob(eye,.78))
        val-=19*line(h+.147*a-.51*u+jitter*.45-1.701,.0018)*ramp(abs(a),.01,.035)
        val-=16*line(h-.077*a-.125*u+jitter-1.845,.002)*ramp(u,.032,.071)
        val-=24*ramp(h,1.86,1.89)
        val+=8*blob(h-.32*u-1.806,.013)
        # stretched wrap passing obliquely below the shallow eye wells
        pull=h+.147*a-.51*u+jitter*.45
        val+=front*(-22*line(pull-1.709,.0025)+13*blob(pull-1.714,.006)-12*blob(pull-1.702,.006))
        val-=ramp(h+.004*wash+.004*bite+.006*np.cos(75*a),1.875,1.893)*130
        val=paper(val,ramp(h,1.705,1.74)*ramp(h,1.892,1.863))
        val=mix(80+light*.61,val,ramp(h,1.687,1.717))
    elif group=='robe':
        a=s;h=t;u=abs(a)
        # Stroke pattern on a cross-cut shift. V folds point into the waist.
        back=ramp(-nz,-.11,.17)
        q=h+jitter+u*.08
        A=u/(.093+.064*ramp(h,1.19,1.48))
        bias=h-1.04*u+.025*np.sin(14*h+5*A)+.22*u*u
        v=bias+.012*wash+.003*bite
        f=roll(v*11+.1*a)
        ribs=ramp(h,1.204,1.39)*ramp(h,1.587,1.54)
        ridges=(23*blob(f+.134,.16)-40*blob(f-.05,.078)-12*blob(f-.15,.2))*ribs
        pleat=roll(A*1.89+.23*np.sin(h*14)+.12*wash)
        val=123+light+drag(a+.054*np.sin(9*h)*a*3,h)
        val+=ridges*back+(1-ribs*.79)*(16*blob(pleat+.13,.17)-31*blob(pleat-.1,.109))
        val-=34*ramp(A,.58,.97)
        val+=13*blob(h-1.492,.059)*blob(u-.088,.048)
        val-=37*blob(bias-1.245,.024)*ribs
        val-=29*blob(h-1.412,.083)*ramp(u,.079,.15)
        val-=18*blob(A+.08*wash-.73,.12)*ramp(h,1.44,1.54)
        val+=14*blob(A-.4,.15)*ramp(h,1.34,1.515)
        seam=u-.125+.25*(h-1.479)+.003*wash
        val-=42*line(seam,.004)*ramp(h,1.431,1.485)*ramp(h,1.581,1.549)
        val+=21*line(seam+.007,.003)*ramp(h,1.422,1.47)*ramp(h,1.581,1.549)
        # repeating trapezoids lift the cloth over the backbone
        spine=a+.005*np.sin(h*21)+jitter*.53
        v=roll((h-1.215+.32*abs(spine)+.002*wash)/.044)
        width=.014+.006*ramp(h,1.23,1.51)
        edge=abs(spine)-width*(1.04-.67*v)
        bumps=ramp(edge,.006,-.004)
        spinepaint=-50*blob(edge,.008)-11*blob(spine,.026)
        spinepaint+=bumps*(54-63*ramp(v,-.18,-.42)+17*blob(v-.13,.158)-17*ramp(spine,-.006,.008))
        val+=back*ramp(h,1.172,1.213)*ramp(h,1.601,1.562)*spinepaint
        # folded V in the front
        v=h-.95*u+jitter
        val+=(1-back)*ramp(h,1.29,1.5)*(-74*ramp(v,1.419,1.455)-31*line(v-1.415,.007)+23*blob(v-1.395,.013)-41*line(v-1.342,.006))
        # compressed turn of black linen around the waist
        band=h-1.139-.017*np.sin(a*15+.3)+.06*u+jitter*.54
        val-=55*blob(abs(band)-.031,.025)
        ribbon=28+light*.32+drag(band+a*.08,a)*.69+16*blob(band-.014,.007)-15*line(band+.004,.004)+10*blob(band+.02,.011)
        ribbon-=14*line(band-.027,.0024)
        ribbon+=22*line(band-.03,.0018)*ramp(rough,-.62,-.09)
        ribbon+=28*line(band+.022+.006*np.sin(a*11),.002)*ramp(wash,-.12,.48)
        val=mix(val,ribbon,ramp(abs(band),.041,.034))
        val=mix(val,76+.77*light+drag(a,h)*.6,ramp(h,1.579,1.61))
        val-=31*blob(h-1.683,.026)
        val=mix(118+light,val,ramp(h,.91,.995))
        # Broad cloth folds continue through the seat and pooled hem
        r=a-.12*(1.13-h)+.056*a*np.sin(17*h)+.004*wash
        fold=roll(r*17+.09*wash)
        val+=(-33*blob(fold-.08,.119)+18*blob(fold+.17,.14))*ramp(h,1.119,1.003)
        val-=37*blob(h-.988+.79*u+.006*wash,.015)*ramp(A,.91,.31)
        val=paper(val,ramp(abs(band),.038,.056)*ramp(h,1.636,1.564))
    elif group=='mane' or group=='skirt':
        hair=group=='mane'
        u,v=s,t
        g=u+.083*np.sin(12*v+4*u)+.025*wash+.01*bite
        k=roll(g*2.55+.12*np.sin(16*v))
        detail=drag(g*.16,v)
        edge=ramp(abs(u)+bite*.038,.74,.97)
        if hair:
            val=38+light*.29+detail*.76+13*blob(k+.148,.12)-21*blob(k-.055,.118)+16*blob(v-.255,.071)-12*blob(v-.059,.14)
            val+=19*line(roll(2.5*g+.38),.055)*ramp(wash,-.43,.37)
            val+=edge*(11+17*blob(k,.24))
            val+=9*line(roll(g*4.1),.07)*ramp(wash,-.3,.49)
            val=paper(val,.29*edge)
            val+=ramp(abs(u+.04*bite),.9,.998)*(42+16*wash)
            val-=11*blob(v-.062,.044)
            val+=ramp(v,.45,.66)*(8+14*wash)
            val+=23*blob(g-.42+.35*v,.058)*blob(v-.35,.23)
            val+=19*line(roll(g*6),.09)*ramp(wash,-.18,.43)
            val+=32*line(roll(g*3-.2),.044)*ramp(wash,.21,.58)
            val+=24*line(u+.86+.1*np.sin(v*11)+.014*wash,.046)*blob(v-.29,.22)
        else:
            val=127+light+detail*1.28+27*blob(k+.15,.105)-48*blob(k-.08,.107)-17*blob(k-.24,.19)
            val-=39*edge+19*blob(v-.03,.045)
            tip=v+.074*u*u+jitter*3+.021*wash+.026*np.sin(21*u)-.018*noise(63*u,v*6)
            val=mix(val,33+light*.48+detail,ramp(tip,.463,.476))
            val-=19*line(tip-.435,.004)
            val=mix(117+light,val,ramp(v,.002,.074))
            fold=roll((x+.018-.11*v)*17+.07*wash)
            val+=(-38*blob(fold-.08,.112)+18*blob(fold+.17,.14))*ramp(v,.109,0)
            val=paper(val,.74*ramp(tip,.43,.34))
    elif group.startswith(('arm','leg')):
        arm=group.startswith('arm')
        d=s;l=AH if arm else AL;b=BH if arm else BL
        k=group[-1];e=('fore' if arm else 'shin')+k
        # chart centred on the elbow/kneecap
        u=(p-bind.p[e])@bind.r[e][:,2]
        v=(p-bind.p[e])@unit(bind.r[group][:,0]-bind.r[e][:,0])
        q=d+jitter
        detail=drag(u+.009*np.sin(17*d+u*13),d)
        val=136+light+detail*.84
        val-=25*ramp(sun,.19,-.18)
        val+=11*blob(u+.009+.009*wash,.022)
        val-=16*blob(u+.019-.026*np.sin(17*d)+jitter,.008)
        val+=9*blob(u-.006,.014)
        val-=21*blob(q-l,.049)
        val+=22*blob(u,.021)*blob(q-l,.029)*ramp(v,0,.02)
        val-=26*blob(q-l+.43*u-.038,.006)*blob(u,.021)
        val-=32*ramp(q,l+b-.123,l+b-.034)
        val=mix(val,47+light*.57+detail,ramp(q+.014*wash,l+b-.073,l+b+.006))
        # scalloped, heavily worn ends to short sleeves and leg panels
        w=.136 if arm else .217
        hem=q-w+.009*bite+.014*wash+.01*np.cos(u*91)
        g=roll((u+.013*wash+.003*bite+d*.13)*16)
        cloth=137+light+detail+22*blob(g+.19,.1)-55*blob(g-.03,.105)
        cloth-=34*blob(hem+.051,.038)*ramp(g,-.26,.168)
        cloth-=41*ramp(d,w-.027,w+.013)*ramp(wash,-.15,-.54)
        cloth-=29*blob(hem+.01,.013)
        val=mix(val,cloth,ramp(hem,.025,-.008))
        val-=55*blob(hem-.016,.018)
        val-=35*line(hem-.009,.004)
        val-=32*blob(q-l-.035,.012)*ramp(v,.02,-.024)
        val=mix(107+light,val,ramp(d,0,.063))
        val-=33*line(hem-.004,.003)
        val+=16*line(hem+.004,.003)*ramp(wash,-.12,.34)
        val-=19*blob(hem-.008,.022)*ramp(sun,.49,-.19)
        val-=25*ramp(hem,-.021,.011)*ramp(hem,.046,.015)
        val+=16*line(hem+.017,.0035)*ramp(sun,-.67,.08)
        val-=14*ramp(-sun,-.27,.22)
        # brush marks turn with the tapered forearm
        accent=u+.26*(q-l)-.043+.008*wash
        val+=(-22*line(accent,.004)+14*blob(accent-.01,.006))*blob(q-l-.14,.094)
        val-=14*line(q-l+.23*u-.015,.003)*ramp(u,.023,.003)
        val-=19*ramp(q,l+b-.18,l+b-.068)
        val=paper(val,ramp(q,l+b-.015,l+b-.082)*.86)
    else:
        a,b,h=((p-bind.p[group])@bind.r[group]).T
        D=(.106 if group.startswith('hand') else .148)
        v=a/D
        u=b/(.62+v)
        val=59+light*.44+drag(u,a)*1.07
        val+=18*blob(v-.67,.31)-29*ramp(v,.68,1.68)
        val+=13*blob(roll((u+.002*wash)*51),.14)
        val-=14*blob(v-1.08,.055)
        val+=21*blob(v-.991,.16)*blob(roll((u+.002*wash)*55),.19)
        val+=74*ramp(abs(nz+.11*bite),.85,.27)*ramp(sun,-.35,.38)
        val+=13*line(roll(a*22-b*b*18),.061)*ramp(v,.75,1.51)
        val+=18*line(roll(u*29+.02*wash),.08)*ramp(v,1.28,.4)
        val+=14*ramp(v,1,1.4)*ramp(noise(72*b,65*a),-.15,.49)
        val=mix(47+light*.57+drag(u,a)*.65,val,ramp(a,.031,.073))
        # Five separate pads. Worn transverse creases break at each joint.
        val+=14*blob(v-.78,.34)*noise(b*84+.4,v*.65)
        arm=group.startswith('hand')
        side=sides[group[-1]]
        nearest=np.full(len(a),1.)
        skin=np.zeros_like(a)
        for i in range(5):
            flip=(side>0)!=arm
            j=4-i if flip else i
            angle=[60,27,4,-18,-47][j]*(-1 if flip else 1)
            theta=radians(angle+(i-2)*2)
            length=[.103,.149,.169,.153,.117][j]*(1+.082*sin(i*5+side))*(1 if arm else .84)
            start=D-.021*((2-i)/2.5)**2
            along=(a-start)*cos(theta)+(b-(2-i)*.031)*sin(theta)
            cross=-(a-start)*sin(theta)+(b-(2-i)*.031)*cos(theta)
            dis=abs(cross)+np.maximum(0,-along)
            u=along/length+.23*cross+.014*bite
            pad=blob(u-.91,.104)*blob(cross,.012)
            crease=roll((u-.12+.075*abs(cross/.014))*2.62)
            smear=8*wash+6*noise(cross*123,u*8)
            finger=30+smear+light*.28+14*blob(cross-.004,.007)
            finger+=22*blob(u-.407,.08)+21*blob(u-.021,.12)-18*line(crease-.1,.089)
            finger-=17*blob(u-.714,.084)
            finger+=pad*(21+10*wash)+41*line(u-.83+cross*cross*380,.026)*blob(cross,.011)
            finger+=55*ramp(abs(nz+.11*bite),.85,.22)*ramp(sun,-.59,.06)
            finger+=19*line(cross+.008,.0027)*ramp(wash,-.31,.39)
            finger+=14*blob(u-.93,.11)*ramp(wash,.08,.38)
            skin=np.where(dis<nearest,finger,skin)
            nearest=np.minimum(nearest,dis)
        val=mix(val,skin,ramp(v,.64,1.12))
        val+=11*line(roll((a+.52*abs(b)+jitter)*28),.06)*ramp(v,1.04,.75)
        val=paper(val,.46*ramp(a,.033,.058))
    return np.clip(val+wash*9+bite*6+rough*6,10,250)
def paint(F,P,N,G,UV,ST):
    out=np.zeros((1024,1024))
    for name in np.unique(G):
        allpoints=[]
        for idx in np.where(G==name)[0]:
            p=UV[idx]*1024-.5
            a,b,c=p
            lo=np.maximum(0,np.ceil(p.min(0)).astype(int));hi=np.minimum(1023,np.floor(p.max(0)).astype(int))
            y,x=np.mgrid[lo[1]:hi[1]+1,lo[0]:hi[0]+1].reshape(2,-1)
            if not len(x):continue
            M=np.array([a-c,b-c]).T
            if abs(np.linalg.det(M))<1e-11:continue
            w=np.linalg.inv(M)@(np.stack([x,y])-c[:,None])
            w=np.array([*w,1-w.sum(0)]).T
            good=(w>=-1.e-6).all(1)
            if not good.any():continue
            w=w[good];ids=F[idx]
            pattern=ST[ids].copy()
            if name in ('skirt','mane'):
                cut=pattern[:,1]>.84 if name=='skirt' else pattern[:,1]>1.
                pattern[cut,1]=0
                pattern[cut,0]*=10
            if name.startswith(('arm','leg')):
                pattern[pattern[:,1]>.75,0]=0
            allpoints.append(np.column_stack((x[good],y[good],w@P[ids],w@N[ids],w@pattern)))
        if not allpoints:continue
        samples=np.vstack(allpoints)
        xy,p,n,st=np.split(samples,[2,5,8],axis=1)
        n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
        val=surface(name,p,n,st)
        x,y=xy.astype(int).T;out[y,x]=val
    print('paint',round((out>0).mean(),4))
    for i in range(8):
        prev=out.copy()
        for a in [0,1]:
            for d in [-1,1]:
                take=out==0;out[take]=np.roll(prev,d,a)[take]
    out[out==0]=93
    return out
if __name__=='__main__':
    from PIL import Image
    z=np.load('tmp/unwrap.npz')
    im=paint(**{k:z[k] for k in ['F','P','N','G','UV','ST']})
    Image.fromarray(im[::-1].astype('uint8')).save('tmp/ink.jpg',quality=98)
