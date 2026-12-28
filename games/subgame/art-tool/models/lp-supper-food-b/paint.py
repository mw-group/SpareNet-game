import numpy as np
from numpy import sin,cos,arctan2 as atan,sqrt,abs,pi,exp,maximum as mx,minimum as mn
def col(q):return np.asarray(q,np.float32)[...,None]
def sat(x):return np.clip(x,0,1)
def sm(a,b,x):
    t=sat((x-a)/(b-a));return t*t*(3-2*t)
def mix(a,b,t):
    f=col(t)
    return np.asarray(a,np.float32)*(1-f)+np.asarray(b,np.float32)*f
def g(a):return np.exp(-a*a)
def oval(x,y,px,py,w,h,a=0):
    u=x-px;v=y-py
    return np.hypot((u*cos(a)+v*sin(a))/w,(v*cos(a)-u*sin(a))/h)
def wrap(x,w=2*pi):return (x+w/2)%w-w/2
def dot3(a,b):return (a*np.array(b,np.float32)).sum(1)
rng=np.random.default_rng(412);values=rng.uniform(-1,1,2**17).astype(np.float32)
def noise(x,y,z=0):
    ax=np.floor(x);ay=np.floor(y);az=np.floor(z)
    u=x-ax;v=y-ay;w=z-az
    k=(ax+ay*151+az*3559).astype('i')
    def val(i):return values[(k+i)&131071]
    def plane(i):return (1-v)*((1-u)*val(i)+u*val(i+1))+v*((1-u)*val(i+151)+u*val(i+152))
    return plane(0)*(1-w)+plane(3559)*w
def segment(x,y,x0,y0,x1,y1):
    t=sat(((x-x0)*(x1-x0)+(y-y0)*(y1-y0))/((x1-x0)**2+(y1-y0)**2))
    return np.hypot(x-x0-t*(x1-x0),y-y0-t*(y1-y0))
def anchor(x,y):
    d=abs(np.hypot(x,y-.78)-.172)-.078
    d=mn(d,segment(x,y,0,.59,0,-.86)-.092)
    d=mn(d,segment(x,y,-.382,.342,.382,.342)-.084)
    u=abs(x)
    arch=abs(np.hypot(x,y+.007)-.802)-.091
    d=mn(d,mx(arch,y+.365))
    d=mn(d,segment(u,y,.71,-.358,.525,-.364)-.069)
    d=mn(d,segment(u,y,.74,-.358,.808,-.539)-.061)
    return d
def embroidery(c,x,y,bump):
    d=anchor(x,y)
    c=mix(c,[35,30,23],.52*sm(.13,.03,d))
    mark=mix([219,115,25],[255,212,78],.42+.22*sin(24*y+8*x)+.3*g((d+.045)/.055))
    mark+=col(30*bump+42*sm(-.06,.058,anchor(x+.022,y-.038)-d))
    return mix(c,mark,sm(.028,-.016,d))
def rice(X,Y,Z,little):
    # staggered swollen grains. Each layer overlaps the shadows of the last.
    if little:
        xx=X*1.09;yy=Y*1.11;scale=.77
    else:
        h=np.hypot(X,Y);f=atan(h/.18,(Z+.005)/.146)*.166/mx(.001,h)
        xx=X*f;yy=Y*f;scale=1
    X=xx/(.043*scale);Y=yy/(.028*scale)
    x=X+.13*sin(2.3*Y+.8*cos(X));y=Y+.17*sin(2.1*X)
    i=np.floor(x);j=np.floor(y)
    c=mix([196,153,116],[245,214,181],sat(.34+.44*cos(x*7+y*5)))
    for dy in [1,0,-1]:
        for dx in [-1,0,1]:
            q=i+dx;r=j+dy
            a=noise(q*4,r*3+8)
            b=noise(q*3+39,r*7)
            u=x-q-.5-.24*a;v=(y-r-.5-.26*b)*.65
            rot=.92*noise(q+42,r*2)+.42*sin(.62*x+.65*y)
            xx=(u*cos(rot)+v*sin(rot))/(.627+.074*b)
            yy=(v*cos(rot)-u*sin(rot))/(.38+.033*a)
            d=(abs(xx)**2.32+abs(yy)**2.32)**.43
            c=mix(c,[159,95,70],.29*sm(1.34,.91,d))
            grain=mix([245,208,173],[255,253,244],sat(.28-.18*xx+.32*yy+.54*(1-d*d)+.15*b))
            glow=oval(xx,yy,-.21,.33,.532,.22)
            grain+=col(sm(1.4,.51,glow))*[21,22,32]
            grain+=col(g((d-.84)*11)*7)
            c=mix(c,grain,sm(1.06,.87,d))
    return c
def brush(what,idx,t,p,n,ao):
    k,u,v,X,Y,Z=t.T;nx,ny,nz=n.T
    a=atan(v,u);r=np.hypot(X,Y)
    x,y,z=p.T
    # layers of scumbled colour, fine dry strokes and dapple
    patch=noise(20*x,21*y,19*z)
    stroke=noise(78*x+33*z,92*y-24*x,54*z)
    fleck=noise(219*x,238*y,201*z)
    brushwork=patch*5+stroke*4+fleck*3
    key=dot3(n,[-.39,-.36,.843])
    fill=dot3(n,[.58,.62,.53])
    top=sm(-.8,1,nz)
    light=.46+.23*key+.21*nz+.136*sm(-.23,.87,key)+.13*sm(.38,.99,fill)
    shine=sm(.75,1,key)
    def base(dark,mid,lit,f=light):
        return mix(mix(dark,mid,sm(-.13,.54,f)),lit,sm(.46,1.07,f))
    contact=1
    if what=='spud':
        mott=noise(11*X+1,15*Y,11*Z)
        c=base([116,49,27],[194,117,49],[252,193,93],light+.092*mott+.065*patch)
        c+=col(brushwork*1.5+8*noise(120*x,88*y,52*z))
        c-=col(sm(.51,.78,noise(92*x,98*y,98*z)))*[33,36,24]
        c+=col(sm(.63,.94,fleck))*19
        c+=col(shine*(1+stroke)*.64)*[12,16,26]
        # sculpted looking eyes with a folded, sunlit lip
        for i,(ang,b,w) in enumerate([(-1.44,.61,.017),(-2.36,.19,.019),(-.55,.31,.013),(-2.8,.95,.013),(.75,.47,.017),(2.73,.33,.014),(1.68,.01,.015),(1.23,1.13,.017),(-.08,-.35,.013),(-1.53,-.27,.013),(2.72,-.45,.016),(-2.05,1.18,.012),(.02,.91,.012),(2, .86,.011)]):
            az=atan(Y/.15,X/.225);lat=atan((Z-.118)/.13,np.hypot(Y/.15,X/.225))
            tx=wrap(az-ang)*.173*cos(b)/w;ty=(lat-b)*.135/w
            tx,ty=tx+.39*sin(i*4)*ty,ty-.26*cos(i*2)*tx
            d=np.hypot(tx,ty*1.38+.24*tx*tx)
            c-=col(g(d*.66))*[40,48,35]
            c+=col(g((d-1.02)*4)*(.33+.64*ty))*[43,40,23]
            c=mix(c,[104,47,23],.95*sm(.78,.26,d))
            c+=col(g(oval(tx,ty,-.1,-.19,.43,.16)))*[108,89,52]
            d2=oval(tx,ty,.85,-.6,.174,.152)
            c-=col(sm(1.44,.48,d2))*[52,42,29]
    elif what=='tom':
        az=atan(Y,X);fold=cos(6*az+.24*sin(az*3)+.46)
        f=light+.113*fold+.044*sin(az*4+Z*7)+.042*patch
        c=base([111,20,29],[209,30,23],[255,105,52],f)
        c+=col(brushwork+3*noise(165*X,159*Y,Z*29))
        c+=col(sm(.42,.85,Z*3)*sm(.115,.041,r))*[3,52,6]
        c-=col(sm(.131,.029,r)*sm(.22,.274,Z))*[19,30,11]
        # broad warm reflected window, sharp broken shine, and a few glints
        c+=col(g((key-.97)*10)*sm(.21,.9,nz))*[25,24,16]
        for aa,zz,scale in [(-2.06,.227,1),(.94,.236,.61),(2.91,.23,.34),(-.33,.201,.26)]:
            tx=wrap(az-aa)*.155/scale;ty=(Z-zz)/scale
            d=oval(tx,ty,0,0,.037,.021,-.66)
            c+=col(.53*g(d*.59))*[20,75,49]
            c=mix(c,[255,231,181],sm(1,.38,d+.081*stroke+.04*fleck)*.94)
            c=mix(c,[255,245,208],sm(1,.54,oval(tx,ty,.043,-.017,.008,.007)))
            c+=col(sm(1,.4,oval(tx,ty,-.04,.011,.005,.012,-.7)))*[43,114,87]
        c+=col(sm(.58,.87,stroke)*top)*[9,26,18]
        for aa,zz,w in [(-1.49,.201,.013),(-1.3,.211,.0067),(1.33,.193,.009),(2.56,.169,.013)]:
            tx=wrap(az-aa)*.19/w;ty=(Z-zz)/w
            d=oval(tx,ty,0,0,1,1.2)
            c-=col(.85*g(oval(tx,ty,.08,.33,.93,1.08)))*[38,32,13]
            c+=col(sm(1.2,.85,d)*sm(-.1,-1.11,ty))*[64,81,34]
            c+=col(g((d-1.01)*8))*[33,41,23]
            c+=col(sm(.6,.33,oval(tx,ty,-.27,.51,1,1)))*[116,194,152]
    elif what=='calyx':
        ph=wrap(atan(Y,X)-.13-pi/6,pi/3)
        side=(ph*r-.03*(r/.122)**2)/.021
        c=base([18,53,24],[59,111,27],[162,201,54],light-.13*g(r/.055))
        c+=col(brushwork+9*cos(side*6))
        c+=col(g(side*5))*[51,49,17]
        c+=col(sm(.58,1,abs(side)))*[25,18,2]
        c=mix(c,[202,215,80],.77*sm(.344,.351,Z))
    elif what in ('potatocut','tomatocut','leekcut'):
        aa=atan(Y,X)
        # radial distance in the plane of each face
        D=r
        if what=='potatocut':
            skin=base([122,58,20],[194,122,53],[247,187,90])
            skin-=col(sm(.4,.88,stroke))*[49,37,20]
            flesh=mix([249,206,119],[255,248,192],.58+.35*cos(D*8+.4)+.11*patch)
            flesh+=col(6*sin(74*D+1.6*stroke)*sm(.1,.8,D)*.32+3*sin(aa*37+2*patch))
            flesh+=col(g((D-.79)*24))*[14,23,27]
            c=mix(skin,flesh,sm(.945,.834,D+.013*patch))
            c+=col(g((D-.94)*29)*sm(.8,1,k))*[12,37,33]
        elif what=='tomatocut':
            R=D+.013*patch+.012*sin(aa*6)
            skin=base([97,14,19],[213,36,24],[255,81,38])
            flesh=mix([234,59,37],[255,130,78],sat(.94-.72*D+.32*patch))
            # radial septa and seed pockets
            p=aa+.16*idx+.075*sin(aa*2+.3)
            w=wrap(p,pi/2)
            d=((abs((R-.518+.058*cos(4*p))/.263))**2.24+abs(w/.582)**2.24)**.446
            core=sm(.34,.09,R-.165*(1-cos(p*4)))
            flesh+=col(core*(1-.33*D))*[24,52,35]
            flesh-=col(sm(1.29,.98,d))*[31,42,26]
            jelly=mix([164,24,15],[244,82,20],sm(1,.1,d)+.1*patch)
            flesh=mix(flesh,jelly,sm(1.05,.85,d))
            flesh+=col(g((d-1.12)*12))*[17,29,21]
            for j in [-1,0,1]:
                seed=oval(R,w,.516+.066*j*j+.033*cos(p*2+idx),.305*j,.11,.105,j*.42)
                flesh-=col(g(seed*.8))*[28,38,20]
                flesh=mix(flesh,[255,199,64],sm(1.22,.61,seed))
                flesh+=col(g(seed*1.8))*[12,37,44]
            flesh+=col(sm(.51,.89,stroke))*[12,41,26]
            flesh+=col(g((D-.812)*39))*[16,28,16]
            c=mix(skin,flesh,sm(.907,.805,R))
            c+=col(g((D-.92)*29)*sm(0,.72,cos(aa*5+idx)+.47*patch))*[31,85,64]
        else:
            blade=sin(aa*37+.3*sin(aa*7))+sin(aa*9+idx)+.8*sin(aa*21)
            skin=base([54,98,30],[131,182,59],[202,225,94],light+(.14*cos(idx*2.6)+.073*blade))
            R=D+.023*sin(aa*3+idx)+.019*sin(aa*2-idx)
            R+=.061*sin(aa+idx)*sm(.85,.21,D)
            bands=wrap((4.26*R+.035*aa),1)
            flesh=mix([255,250,194],[178,216,71],sm(.04,.9,D))
            flesh-=col(g((bands+.2)/.129))*[68,48,22]
            flesh+=col(g((bands-.035)/.18))*[75,38,42]
            flesh-=col(g(D/.139))*[40,32,16]
            c=mix(skin,flesh,sm(.992,.932,D))
            c+=col(g((D-.919)*34))*[65,37,48]
        c+=col(brushwork*.92)
        c+=col(g((D-.925)*28)*sm(.38,.92,cos(aa*8-idx)+stroke*.3))*[26,41,47]
        if what=='tomatocut':
            c+=col(g((D-.788)*62)*sm(.35,.92,cos(aa*11+1)))*[23,64,47]
        if what=='potatocut':
            c-=col(sm(.84,.95,D)*sm(.45,.78,patch+stroke*.41))*[31,44,26]
        c-=col(sm(.53,-.08,k))*[57,63,49]
    elif what=='soft':
        c=base([156,89,43],[244,192,90],[255,247,183])
        c+=col(brushwork*1.44+8*sm(.42,.85,fleck))
        c+=col((g((k-2.74)*4)+g((k-1.94)*7))*(.7+.5*stroke))*[12,22,24]
        c-=col(sm(.51,.86,stroke+.23*patch))*[12,24,23]
    elif what=='fry':
        b=wrap(a/(pi/4)-.5,2)
        seed=noise(X*53,cos(a)*5,sin(a)*5)
        d=sm(.087,.153,abs(X))
        c=base([138,51,11],[237,128,13],[255,219,66],light-.23*d+.085*seed+.06*patch)
        ridge=g((abs(b)-.05)*3.7)
        c+=col((ridge+.14)*(1+.36*seed+.24*stroke))*[27,40,40]
        c+=col(brushwork*1.6+5*cos(a*33+.35*sin(79*X)))
        c-=col(sm(.41,.83,seed+fleck*.32))*[28,51,20]
        c+=col(sm(.56,.81,stroke+.25*fleck))*[49,54,76]
    elif what=='leek':
        streak=sin(a*37+.33*sin(X*35+a*4))+.72*sin(a*24+.4*cos(X*28))+.51*cos(a*87)
        f=light+.042*streak+.093*sin(a*5+.7*sin(22*X))
        ivory=base([143,100,54],[238,210,147],[255,255,232],f)
        lim=base([62,93,16],[149,202,58],[219,243,102],f)
        green=base([13,53,30],[26,103,55],[84,171,63],f)
        long=X+.023*sin(3*a)+.015*streak
        c=mix(mix(ivory,lim,sm(-.143,.116,long)),green,sm(.077,.255,long))
        c+=col(brushwork+streak*6)
        c+=col(g((sin(a*3)+.08*sin(24*X))/.12)*sm(-.09,.22,X))*[27,25,11]
        c+=col(sm(8.78,9.11,k))*[53,66,21]
        c+=col(g((k-8.96)*18))*[47,45,9]
        c-=col(g((k-6.04)*2.9)*(.5+.5*cos(2*a)))*[31,41,17]
        c+=col(sm(.06,.206,X)*g((sin(a*2+.11*sin(12*X))-.6)*7))*[35,29,9]
        root=mix([168,95,43],[255,218,140],.5+.44*cos(k*14)+.1*stroke)
        c=mix(c,root,sm(.19,-.06,k))
        c+=col(g((k-.27)*9))*[24,28,23]
        c-=col(g((X+.11)*17))*[64,69,44]
    elif what=='tie':
        f=(X+.16-.004*sin(atan(Z,Y)))/.105
        c=base([94,18,14],[208,51,24],[255,112,56])
        c-=col(g((f-.5)*12))*[48,34,20]
        c+=col(brushwork+10*cos(32*f)+8*sin(f*43))
        tick=sm(.66,.2,cos(21*atan(Z,Y)))
        c=mix(c,[255,199,78],sm(.05,.024,abs(abs(f-.498)-.228))*tick)
        c-=col(sm(.32,.51,abs(f-.49)))*[45,33,24]
    elif what=='pasta':
        # parallel strands on the fluted sheaf, end grain on the two cut planes
        d=wrap(a*32+.28*sin(7*a+X*8))
        groove=sm(1.13,3.2,abs(d))
        c=base([139,66,18],[234,167,57],[255,224,119],light+.054*cos(9*a))
        c-=col(groove)*[44,66,49]
        c+=col(g((d-.72)*1.48))*[21,33,45]
        c+=col(brushwork+6*sin(51*a))
        c-=col(sm(.14,.061,abs(X)))*[65,70,49]
        U=Y/.022;V=Z/.019
        q=np.floor(V+.5)
        u0=wrap(U+.5*q,1);v0=V-q
        cap=np.hypot(u0,v0*.88)
        end=mix([146,67,17],[251,195,69],sm(.56,.35,cap))
        end+=col(g((cap-.34)/.093))*[42,54,58]
        end+=col(g(oval(u0,v0,-.15,.125,.21,.26)))*32
        end-=col(sm(.023,-.062,Z))*[27,36,10]
        c=mix(c,end,sm(.268,.286,abs(X)))
        band=base([12,43,61],[18,102,115],[48,160,156])
        band+=col(brushwork+5*sin(1190*X)*cos(236*a))
        band-=col(sm(.049,.064,abs(X)))*[18,36,32]
        band=mix(band,mix([200,109,27],[255,216,81],light),sm(.006,.0028,abs(abs(X)-.046)))
        band=embroidery(band,X/.041,-wrap(a-pi*.63,pi)*3.19,stroke)
        c=mix(c,band,sm(.069,.06,abs(X)))
    elif what=='sack':
        stitch=sm(.57,-.064,cos(Z*247))
        fold=cos(6*a+.7+.21*k)+.51*sin(3*a)
        weave=4*sin(232*a)*sin(739*Z+3*cos(a*11))+4*cos(808*Z)
        c=base([13,27,50],[27,80,139],[79,144,189],light+.116*fold)
        c+=col(weave+1.33*brushwork)
        c-=col(g((k-4.4)*1.64))*[13,24,37]
        t=wrap(a,pi)
        side=g((abs(t)-pi/2+.085)*18)
        c-=col(g((abs(t)-pi/2)*21))*[21,36,43]
        c=mix(c,[255,187,81],sm(.33,.72,side)*sm(-.42,.22,cos(Z*172+.35)))
        c=embroidery(c,t*3.01,(Z-.074)/.057,stroke)
        cloth=base([132,74,40],[221,185,126],[255,242,205],light+.028*fold)
        cloth+=col(brushwork+weave)
        cloth-=col(g((k-6.97)*4))*[39,48,46]
        cloth+=col(g((k-7.13)*7))*[23,25,24]
        cloth-=col(sm(.65,.01,cos(a*38))*g((k-7.48)*9))*[58,71,64]
        cloth-=col(g((k-10.06)*3))*[89,81,62]
        c=mix(c,cloth,sm(4.8,5.26,k))
        sel=k>9.75
        ricecol=rice(X[sel],Y[sel],Z[sel],True)
        ricecol-=col(g((k[sel]-10)*1.5))*[69,80,59]
        c[sel]=mix(c[sel],ricecol,sm(9.83,10.1,k[sel]))
    elif what=='rice':
        c=rice(X,Y,Z,False)*.83+[41,42,44]
        c-=col(sat(1-light)**1.25)*[106,104,92]
        c-=col(g((k-8.94)*1.5))*[72,74,51]
        c+=col(brushwork*.72)
        plum=base([92,12,15],[199,33,24],[255,92,41],light+.09*cos(a*6)+.055*stroke)
        plum+=col(brushwork*1.7+sm(.68,.96,key)*38)
        plum+=col(sm(1.3,.5,oval(X,Y,-.003,-.012,.014,.007,.22))*sm(.15,.18,Z))*[71,132,108]
        plum-=col(sm(12.1,12.88,k))*[74,49,38]
        c=mix(c,plum,sm(8.93,9.23,k))
    elif what=='nest':
        # twin round noodles in every swept length. Subtle periodic twist follows the turns.
        b=wrap(7*a+2.8*sin(k*pi*10/90)+.85+1.5*cos(k*pi*6/90))
        d=sm(1.14,3.1,abs(b))
        c=base([177,88,20],[246,176,49],[255,231,120],light+.036*patch)
        c-=col(d)*[46,78,43]
        c+=col(g((b-.77)*1.54)*(.85+.25*sin(k*2.18+a)))*[46,58,76]
        c+=col(brushwork*.75+shine*12)
        c+=col(sm(.46,.83,stroke)*sm(.55,.9,nz))*[14,19,30]
        contact=1
    else:raise ValueError(what)
    # warm bounced light, soft sky on the far rim and local contact shade
    c+=col(sm(.71,1,fill))*[6,11,13]
    c*=1-col(sat(ao*contact))*[.61,.76,.81]
    c*=1-col(sm(.04,-.78,nz))*[.138,.186,.17]
    return c
