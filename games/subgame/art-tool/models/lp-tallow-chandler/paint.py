# Texture projection and glaze, evaluated at texel centres
import bpy,os
import sculpture as S
import numpy as np
from numpy import sin,cos,pi,abs,exp,interp,maximum as mx,minimum as mn,where,clip,sqrt
def read(name):
    im=bpy.data.images.load(os.path.abspath(name+'.png'))
    w,h=im.size
    im.colorspace_settings.name='Non-Color'
    a=np.empty(w*h*4,np.float32)
    im.pixels.foreach_get(a)
    return a.reshape(h,w,4)[::-1,:,:3].copy()*255
def sat(x):return clip(x,0,1)
def sm(x,l,h):
    z=sat((x-l)/(h-l))
    return z*z*(3-2*z)
def C(x):return np.asarray(x)[...,None]
def blend(a,b,t):return a+(b-a)*C(t)
def mix(a,b,t):return a+(b-a)*t
def rgb(a,b,c):return np.stack(np.broadcast_arrays(a,b,c),axis=-1)
def lut(x,keys):return interp(x,np.linspace(0,1,len(keys)),keys)
def sample(a,x,y):
    i=x.astype(int);j=y.astype(int)
    return blend(blend(a[j,i],a[j,i+1],x-i),blend(a[j+1,i],a[j+1,i+1],x-i),y-j)
def ref(x,y):return sample(art,x,y)
def port(x,y):return sample(art2,x,y)
def gauss(x):return exp(-x*x)
def gold(t):
    return rgb(lut(t,[66,144,199,231,255,255,255]),lut(t,[22,56,99,146,190,222,251]),lut(t,[11,17,23,45,87,145,222]))
def mask(k,u,t):
    # Interpolate projections from the low mesh's portrait cage
    grid=np.zeros((*u.shape,7))
    for f,c,uv,_,_ in S.faces:
        if c!=k:continue
        q=np.array(uv)
        xy=q[:,:2]
        ww=np.linalg.inv(np.column_stack([xy,np.ones(3)]))
        x0,y0=np.floor(xy.min(0)*(u.shape[1],u.shape[0])).astype(int)
        x1,y1=np.ceil(xy.max(0)*(u.shape[1],u.shape[0])).astype(int)
        st=np.s_[y0:y1+1,x0:x1+1]
        w=rgb(u[st],t[st],1)@ww
        inside=w.min(2)>=-1e-5
        grid[st][inside]=w[inside]@q[:,2:]
    x,y,xs,ys,xb,yb,i=grid.transpose(2,0,1)
    front=port(x,y)
    # stay inside the profile curls
    limit=interp(ys,[20,115,153,178,210,250,281,350,410,447,500],[714,726,737,720,692,672,671,638,646,679,671])
    xs=limit+(xs-650)*(.71)
    side=port(xs,ys)
    side=blend(side,port(876+sin(ys*.03)*35,ys),sm(side[:,:,0]-side[:,:,2],45,5))
    back=port(xb,yb)
    f=blend(front,side,sm(i,5.2,6.8))
    f=blend(f,back,sm(i,8.2,10.9))
    f=blend(f,port(1470+sin(i)*130,yb),sm(f[:,:,0]-f[:,:,2],25,2)*sm(i,5,6))
    f=blend(f,front,sm(t,.82,1)*sm(i,5,4))
    # fire reflected in eye
    e=np.hypot((abs(x-307)-61),y-204)
    a=sm(e,34,10)*sm(i,5,3.6)
    f=blend(f,rgb(255,99+sm(e,20,6)*138,20+sm(e,10,5)*136),a*.77)
    f+=C(gauss(e/7)*sm(i,5,3.8))*[19,55,84]
    return f*C(1.02-.19*sm(t,.84,1)*sm(i,3.9,8))
def beard(k,u,t):
    a=(u-.5)*pi*2
    center=interp(t,[0,.33,.51,.8,1],[304,330,327,285,301])
    width=interp(t,[0,.2,.45,.62,.82,1],[115,127,101,76,39,3])
    x=center+sin(a)*width
    y=interp(t,[0,.2,.43,.62,.78,.91,1],[483,541,610,705,766,830,861])
    x=mix(306+interp(a*7/pi,[-7,-4,-3,-2,-1,0,1,2,3,4,7],[-66,-116,-87,-56,-28,0,28,56,87,116,66]),x,sm(t,0,.42))
    left=interp(y,[483,560,630,690,738,780,820,860],[195,192,228,254,256,264,283,301])
    right=interp(y,[483,560,630,690,738,780,820,860],[420,422,389,363,344,330,317,307])
    x=mix(x,(left+right)*.5+(right-left)*.5*sin(a),sm(t,.01,.30))
    f=port(x,y)
    f=blend(f,gold(.53+.1*sin(a*4+t)),sm(f[:,:,0]-f[:,:,2],30,10))
    return f*C(.99+sm(abs(a),1.34,2.92)*(-.35+.17*t)-.04*sin(a))
def circlet(k,u,t):
    q=sin(2*pi*u*6+.5*sin(t*3))
    return gold(.56+.07*q-.06*cos(12*pi*u*2)+.15*cos(t*3.3)+gauss((t-.68+q*.17)/.08)*.14)
def spire(k,u,t):
    a=u*pi*2
    y=8+t*111
    return gold(.7+.11*sin(4*a+5*t)+.065*sin(7*a+4*t)-.17*t+.13*cos(3*a+3*t)+.16*gauss((t-.21)/.13))
def candle(k,u,t):
    a=(u-.5)*2*pi
    n=int(k[-1])
    # dripping tallow, pool rim, scorched centre
    a+=n*1.73
    z=a+.15*sin(t*5+n)
    h=.32+.39*gauss(sin(1.5*z)/.42)*(.7+.32*cos(z+n))+.024*sin(z*6)
    base=.52+.115*cos(a)+.06*sin(4*z)+.10*sin(z*3+.8)-.11*t+.21*gauss((t-.32)/.43)
    drip=base+.12+.19*gauss((t-h+.036)/.036)
    base-=.205*gauss((t-h-.006)/.033)
    f=gold(mix(base,drip,sm(t-h,.02,-.011))+.20*gauss((t-.21)/.047))
    f=blend(f,rgb(255,217,115),sm(t,.205,.122))
    f=blend(f,rgb(206,83,13),sm(t,.117,.062))
    f=blend(f,rgb(60,19,11),sm(t,.058,.03))
    return f
def fire(k,u,t):
    core=gauss((t-.64)/.34)*(.9+.12*cos(u*4*pi+t*4))
    return rgb(255,85+170*core,3+154*core**2)
def coat(k,u,t):
    q=(u-.5)*24;i=abs(q)
    y=interp(t,[0,.087,.30,.54,.715,.849,.88,.97,1],[241,264,309,372,416,450,454,480,486])
    # Keep the bronze buckles clear of the coat edge
    w=interp(t,[0,.08,.3,.54,.715,.88,1],[64,110,124,105,92,84,85])
    xf=(np.sign(q)*interp(i,[0,1,2,3,4,5,6],[0,.237,.47,.71,.93,.97,1]))
    xf=mix(xf,sin(q*pi/12),sm(t,.58,.8))
    x=xf*w
    # sample shoulder wax around the beard
    x+=np.sign(q)*sm(y,337,255)*sm(abs(x),52,0)*37
    f=ref(315+x,y)
    xb=-np.sign(q)*interp(12-i,[0,1,2,3,4,5,6],[0,.237,.47,.71,.93,.97,1])
    xb=mix(xb,-sin(q*pi/12),sm(t,.58,.8))
    b=ref(1233+xb*w,y+3)
    f=blend(f,b,sm(i,5,7))
    f*=C(1-.48*sm(i,3.8,6)*sm(i,8.2,6)*sm(t,.29,.6)-.47*sm(i,2.55,.55)*sm(t,.58,.13))
    return f
def skirt(k,u,t):
    a=(u-.5)*40;i=abs(a);s=np.sign(a)
    # drape the apron in front and match the gold border to actual hem
    y=interp(t,[0,.066,.34,.645,.838,1],[486,515,635,804,881,950])
    w=interp(t,[0,.066,.34,.645,.838,1],[86,94,143,190,215,233])
    # front
    x=interp(i,[0,1,2,3,4,5,6,7,8,9],[0,.333,.666,1,1.09,1.18,1.31,1.44,1.6,1.72])*lut(t,[73,82,90,98,109,120,126])
    x=mn(x,w*.965)
    x=mix(x,w*interp(i,[0,1,2,3,4,5,6,7,8,9],[0,.135,.26,.4,.5,.634,.71,.82,.91,.96]),sm(t,.64,.94))
    x=mn(x,interp(y,[486,542,613,700,810,948],[81,105,130,164,198,229]))
    # hem in source, front ornaments
    lineR=interp(x,[0,42,53,69,86,118,133,154,172,202,235],[974,939,908,900,919,901,887,898,926,917,931])
    lineL=interp(x,[0,40,55,72,93,115,140,168,186,217,252],[974,939,902,886,916,913,895,905,924,937,933])
    edge=where(s>0,lineR,lineL)
    yh=mix(y,edge-3-(1-t)*462,sm(t,.80,1))
    f=ref(315+s*x,yh)
    j=20-i
    xb=w*interp(j,[0,1,2,3,4,5,6,7,8,9,10],[0,.143,.303,.456,.566,.69,.78,.858,.925,.96,.98])
    xr=1232-s*xb
    yh=mix(y,interp(xr,[986,1016,1044,1073,1090,1117,1148,1174,1194,1208,1236,1266,1293,1318,1343,1377,1404,1429,1467],[933,945,926,942,961,943,926,949,940,957,979,956,938,960,943,951,929,954,932])-5-(1-t)*453,sm(t,.77,1))
    b=ref(xr,yh+2)
    # sides, use profile
    xs=756+sin((10-i)*.19)*w*.64
    side=ref(xs,mix(y,935+8*cos(2*i)-(1-t)*430,sm(t,.83,1)))
    side=blend(ref(1233+(i-10)*18,y),side,sm(y,701,780))
    f=blend(blend(f,side,sm(i,5.4,7.4)),b,sm(i,11.9,14.5))
    # repeat chased leaf & flame motif along the velvet scallops
    phase=(a+2)%4-2
    X=315+phase*24.5
    edge=interp(X,[266,272,281,293,301,315,328,343,357,364],[940,943,943,953,962,976,963,948,943,941])
    yy=mix(864,edge-3,sat((t-.795)/.205))
    motif=ref(X,yy)
    fall=sm(t,.775,.83)
    cloth=ref(1232+sin((a-1)*.53)*68,755+109*sat((t-.71)*3.8))
    f=blend(f,cloth,sm(t,.666,.765)+sm(i,1.2,2.0)*(sm(t,.632,.688)-sm(t,.666,.765)))
    f=blend(f,motif,fall)
    f=blend(f,rgb(244,164,56),.9*gauss((t-.989)/.006))
    return f*C((1-.22*sm(t,.08,0))*(1+.137*sm(i,3,4)*sin(i*pi-pi*.5)*sm(t,0,.26)))
def lining(k,u,t):return rgb(53+15*cos(u*pi*36),14,22)*C(1.10-.78*t+.45*gauss(t/.09))
def sleeve(k,u,t):
    a=(u-.25+.171*sm(t,.152,0))*2*pi;z=sin(a);i=abs(z)
    # through the scalloped shoulder and across the flared sleeve
    r=sm(t,.18,.62)
    y=interp(t,[0,.138,.275,.39,.46,.56,.64,.755,.81,.84,1],[279,313,351,391,411,439,459,489,507,513,525])
    q=interp(t,[0,.138,.275,.39,.46,.56,.64,.755,.81,.84,1],[425,448,465,473,480,488,495,506,511,513,521])
    X=q+z*interp(t,[0,.14,.275,.46,.57,.68,.81,.84,1],[32,31,27,30,36,44,49,46,48])
    Y=y-z*interp(t,[0,.14,.275,.46,.57,.68,.81,.84,1],[19,24,30,32,33,35,32,30,30])+z*z*46*r
    Y+=sm(t,.29,0)*(29+sm(z,.3,-.4)*39)
    Y+=sm(t,.39,.14)*sm(z,0,-.95)*29
    X=mn(X,interp(Y,[240,300,345,395,420,470,510,550,590],[433,477,490,499,516,548,573,569,540]))
    X=mx(X,interp(Y,[300,370,435,482,525,570],[381,401,419,431,449,457]))
    front=ref(X,Y)
    back=ref(1232-(X-314),Y+2)
    back=blend(back,front,sm(t,.33,.55))
    f=blend(front,back,sm(cos(a),.44,-.44))
    # outer profile of the epaulette
    sh=ref(754+cos(a)*87,244+36*cos(a)**2+183*sm(t,.068,.566))
    f=blend(f,sh,sm(z,.47,.91)*sm(t,.536,.394))
    f=blend(f,ref(1231+sin(2*a)*37,322+t*271),sm(z,-.49,-.88)*sm(t,.6,.47))
    f=blend(f,ref(1120+cos(a)*19+z*5,382+t*111),sm(z,-.42,-.85)*sm(t,.54,.44)*.8)
    f=blend(f,rgb(64+z*16,17,23),sm(t,.8,.853))
    f=blend(f,gold(.47+.12*cos(a)+.12*sin(3*a+.4)),sm(t,.93,.955))
    f*=C(1-.58*sm(z,-.4,-.98)*sm(t,.56,.16)-.18*sm(t,.83,.89)+.12*sm(t,.94,1))
    return f
def palm(k,u,t):
    a=(u-.25)*2*pi
    f=ref(540+sin(a)*lut(t,[9,15,16,21])+t*12,512+49*t)
    f=blend(f,gold(.5+.15*cos(a)+.12*cos(3*a+t*2)),sm(f[:,:,0]-f[:,:,1],2,0)*sm(f[:,:,0],162,90))
    # Tendons and the undercut between the talons
    tone=.45+.14*cos(a-.36)+.042*cos(6*a+.3)+.036*sin(a*2+t*3.5)
    for j,b in enumerate([.102,.177,.286,.399,.56,.65,.766,.846]):
        q=(u-mix(.25 if j<4 else .74,b,.35+.65*t)+.007*sin(t*6))/([.019,.023,.032,.026][j%4])
        tone+=.149*gauss(q)*sm(t,.29,.88)+.14*gauss(.4+2*q)*gauss((t-.84)/.095)
        tone+=.10*gauss((t-.88)/.12)*gauss(q)-.069*gauss((q-.87)*2)*sm(t,.57,.98)
    return blend(f,gold(tone),sm(t,.3,.89))*C(.95+.045*cos(a)-.18*sm(t,.35,0))
def digit(k,u,t):
    i=int(k[-1]);a=(u-1/12)*2*pi+.4
    phase=[.75,0,.32,-.28][i]
    z=cos(a+.25*sin(t*9+phase))
    light=.433+.138*z+.046*sin(2*a+4*t)+.122*gauss((z-1)/.052)
    light+=.165*gauss((t-.301)/.049)+.16*gauss((t-.544)/.064)-.088*gauss((t-.625)/.064)
    light+=.125*gauss((t-.83)/.10)+.1*gauss((z-.97)/.08)*sin(16*t+.2)
    light+=.21*gauss((z-.987)/.02)*gauss((t-.385)/.115)+.18*gauss((t-.923)/.08)
    light+=.125*gauss((z-.962)/.038)*gauss((t-.71)/.22)
    return gold(light)
def boot(k,u,t):
    a=(u-.5)*pi*2
    front=ref(439+sin(a)*34,927+sat((t-.52)/.46)*77)
    side=ref(783+cos(a)*62,934+sat((t-.54)/.44)*70)
    leather=blend(front,side,sm(abs(a),.8,1.93))
    leather=blend(rgb(43,24,29)*C(1+.26*cos(8*a+t*9)),leather,sm(t,.34,.59))
    return leather*C(.42+.61*sm(t,.1,.90)+.37*gauss((t-.32)/.027))
def paint(mesh):
    global art,art2
    art=read('concept')
    art2=read('portrait')
    for a in (art,art2):
        # extend edge pigment on slate ground into the sampling border
        mask0=(a[:,:,0]<a[:,:,2]*1.03)
        for _ in range(12):
            for axis in [0,1]:
                for s in [1,-1]:
                    e=mask0&~np.roll(mask0,s,axis)
                    y,x=np.where(e)
                    a[y,x]=a[(y-s*(axis==0))%len(a),(x-s*(axis==1))%a.shape[1]]
                    mask0[e]=False
    atlas=np.full((1024,1024,3),[81,33,18],np.float32)
    for k,(x,y,w,h) in S.charts.items():
        t,u=np.mgrid[.5:h,.5:w]
        col=globals()[S.maps[k]](k,u/w,t/h)
        atlas[y-6:y+h+6,x-6:x+w+6]=np.pad(col,((6,6),(6,6),(0,0)),'edge')
    import finish
    atlas=finish.weld(finish.shade(atlas,mesh))
    atlas=clip(atlas/255,0,1)
    im=bpy.data.images.new('Pigment',1024,1024,alpha=False)
    im.colorspace_settings.name='Non-Color'
    im.pixels.foreach_set(np.dstack((atlas[::-1],np.ones_like(atlas[:,:,0]))).astype(np.float32).ravel())
    im.filepath_raw=os.path.abspath('tmp/atlas.jpg')
    im.file_format='JPEG'
    im.save(quality=98)
