"""Object-space paint layers rasterised directly into the unwrap."""
import numpy as np
from numpy import exp,cos,sin,sqrt,arctan2,pi
from atlas import coverage,dilation
def cl(x):return np.clip(x,0,1)
def ss(a,b,x):
    t=cl((x-a)/(b-a))
    return t*t*(3-2*t)
def col(x):return np.asarray(x)[...,None]
def lerp(a,b,t):return a+(np.asarray(b)-a)*col(cl(t))
def g(x):return exp(-x*x)
def norm(x):return np.sqrt((x*x).sum(-1))
def unit(x):return x/np.maximum(col(norm(x)),1.e-8)
def grain(x,y,z=0):
    # smoothly interpolated paint dabs
    i=np.floor(x);j=np.floor(y);k=np.floor(z)
    u=ss(0,1,x-i);v=ss(0,1,y-j);w=ss(0,1,z-k)
    h=i*115.43+j*45.74+k*87.71
    def rand(t):return (sin(t)*49512.331)%1-.5
    def mix(t):return (rand(t)*(1-u)+rand(t+115.43)*u)*(1-v)+(rand(t+45.74)*(1-u)+rand(t+161.17)*u)*v
    return mix(h)*(1-w)+mix(h+87.71)*w
def knit(x,y):
    # paired loops in staggered wales
    u=x%1-.5
    v=(y+.64*abs(u)*2-.23*u*u)%1-.5
    yarn=sin((v+.5)*pi)**.5
    strand=.5+.5*cos(6*pi*v+4*u)
    sides=sin(abs(u)*pi*2)**.5
    return (.53*yarn+.47*sides-.62)*1.4+.11*strand+.13*sin(2*pi*v)+.05*cos(12*pi*x)
def paint(uv,P,F,tags,A,N,ao):
    I,B=coverage(uv)
    rgb=np.zeros((1024,1024,3),np.float32)
    for tag in set(tags):
        iy,ix=np.where((tags[I]==tag)&(I>=0))
        if not len(ix):continue
        f=F[I[iy,ix]]
        def sample(a):return np.einsum('ik,ikj->ij',B[iy,ix],a[f])
        p=sample(P);x,y,z=p.T;n=unit(sample(N));nx,ny,nz=n.T
        u,v=sample(A).T
        o=sample(col(ao))[:,0]
        ax=abs(x)
        key=cl((-.43*nx-.34*ny+.82*nz)*.56+.52)
        sun=cl(.66*nz-.43*nx+.62*ny)
        shadow=cl(1-o)
        light=ss(-.18,1.06,key-.88*shadow)
        a=arctan2(x,-y)
        jitter=grain(x*.44,y*.44,z*.44)
        # comb the hair into wavy tapered groups
        X=x.copy();Y=y.copy();Z=z.copy()
        if tag in ('arm','palm','thumb','finger'):
            X=ax*.79+z*.61;Z=z*.79-ax*.61
        if tag=='ear':X=z+ax*.29;Z=ax
        if tag=='tail':X=x*.78+y*.65;Y=x*.44-y*.55+z*.66;Z=z-x
        if tag=='head' or tag=='orbit':
            X=x+.11*(z-925)*sin(4*a)
            Z=z+.21*ax*ss(900,1080,z)
        curl=grain(X/29,Y/29,Z/32)
        X=X+curl*9+3*sin(Z*.075+Y*.04)+1.5*sin(Z*.15+X*.04)
        Y=Y+curl*8+3*cos(Z*.09+X*.034)
        fur=(grain(X/6,Y/6,Z/21)+grain(X/3.1,Y/3.1,Z/13)*.78+grain(X/13,Y/13,Z/31)*.7)
        fluff=fur*1.54+.23*jitter+.24*sin(X*.84+sin(Z/9)+fur*2.5)*cos(Y*.6+Z*.09)
        ivory=lerp([161,101,106],[255,248,216],light**.82)
        ivory+=col(sun**2)*[19,19,21]+col(fluff)*[13,18,19]-col(shadow)*[19,37,31]
        brown=lerp([48,26,44],[109,62,45],light)+col(fluff)*[19,15,13]+col(sun**2)*[57,37,20]
        dark=lerp([33,20,37],[99,57,46],light)+col(fluff)*[11,9,8]
        def darker(t):return lerp(ivory,brown,t)
        c=ivory.copy()
        if tag in ('head','orbit','rim','lip','ear','arm','palm','thumb','finger','coat','leg','sole','tail'):
            patches=[]
            if tag in ('head','orbit','rim','lip'):
                patches=[(-171,-194,1011,91,66,81),(-224,-155,995,44,36,52),(-127,-207,1066,50,46,34),(-244,-139,823,72,65,65),(-252,-118,858,56,54,45),(130,198,941,112,96,109),(185,178,900,68,72,78),(105,216,1011,70,65,56),(29,239,944,29,31,31),(226,86,1085,41,51,47)]
            if tag in ('coat','leg','arm','palm','tail'):
                patches=[(-134,-120,438,68,82,99),(-108,-132,469,53,78,58),(-46,-181,335,23,24,29),(-134,-87,251,86,82,48),(-165,-51,282,56,76,59),(143,-92,224,63,61,68),(168,-73,261,60,60,45),(-85,118,479,94,75,77),(-34,133,506,59,62,45),(95,147,338,82,79,80),(142,100,309,52,57,60),(-163,71,257,62,60,51),(110,70,151,38,32,35),(-268,-49,454,48,53,61),(302,34,460,67,57,69)]
            if tag=='tail':patches+=[(-191,434,192,105,103,97)]
            if patches:
                m=10
                for cx,cy,cz,rx,ry,rz in patches:m=np.minimum(m,((x-cx)/rx)**2+((y-cy)/ry)**2+((z-cz)/rz)**2)
                t=ss(1.12,.85,m+fur*.18+curl*.49)
                c=darker(t)
            if tag in ('head','orbit','lip','rim'):
                c-=col(g((z-710)/34))*[36,41,22]
                c-=col(g((z-1161)/47)*g((ax-167)/75)*g(y/95))*[57,59,34]
                cheek=g((ax-192)/65)*g((z-898)/33)*ss(-70,-182,y)
                c=lerp(c,[251,119,96],cheek*(.82+.26*fluff))
                for cx,cz in [(165,897),(191,909),(210,892)]:
                    c=lerp(c,[195,76,60],ss(6,3,np.hypot(ax-cx,z-cz))*ss(-80,-175,y)*.7)
                muzzle=ss(-210,-292,y)*g((ax-150)/33)*g((z-874)/88)
                c-=col(muzzle)*[20,36,29]
            if tag in ('coat','arm'):
                c-=col(g((z-565)/65)*ss(243,170,ax))*[53,69,43]
                c-=col(g((x-53)/64)*g((z-498)/105)*ss(-95,-150,y))*[35,43,30]
            if tag in ('leg','sole'):
                split=g((ax-134)/10)*ss(-135,-175,y)
                hoof=lerp([44,23,39],[113,62,49],light)+col(fluff)*[12,10,10]
                sheen=ss(-134,-190,y)*g((z-57)/21)*(g((ax-92)/30)+g((ax-180)/32))
                hoof+=col(sheen)*[46,35,22]-col(split)*[43,32,14]
                hoof+=col(g((z-12)/6))*[20,14,13]
                c=lerp(c,hoof,ss(89,78,z+fur*10+curl*11+sin(x*.19)*3))
                if tag=='sole':
                    dx=ax-123+.083*(y+52)
                    r=np.hypot(dx/92,(y+52)/133)
                    c=lerp(c,[58,32,40],.85)
                    c+=col(g((r-.74)/.12))*[35,19,12]+col(fluff)*[9,7,6]
                    c-=col(g(dx/11)*ss(0,-76,y))*[34,23,11]
            if tag in ('arm','palm','finger','thumb'):
                h=.667*(ax-356)-.174*(y+32)-.725*(z-360)
                c=lerp(c,brown,ss(28,41,h+fur*9+6*sin(y*.16)))
            if tag=='ear':
                q=((ax-382)/94)**2+((z-1011+.44*(ax-382))/53)**2
                inner=lerp([112,35,38],[254,135,113],cl(.17+.35*light+q*.33-.43*(z-1011+.44*(ax-382))/48))+col(fluff)*[16,14,10]
                c=lerp(c,inner,ss(1.0,.76,q+.09*fur)*ss(-.10,-.55,ny))
            if tag=='orbit':
                ex=(ax-125)/64;d=sqrt(np.maximum(0,1-.94*ex**2))
                lo=985-29*d-8*ex;hi=985+31*d-8*ex
                liner=ss(1.11,.95,abs(ex))*np.maximum(ss(hi+12,hi+5,z)*ss(hi-19,hi-10,z),ss(lo-9,lo-1,z)*ss(lo+21,lo+12,z))
                c-=col(g((z-hi-7)/21)*g(ex*.9))*[37,45,36]
                c=lerp(c,[42,20,31],liner)
                r=(ax-120)/55;dz=z-(1070-r*11-21*r*r)
                b=np.sqrt(r*r+((dz+2*r)/(12-r*4))**2)
                c=lerp(c,[248,172,112],ss(1.47,.95,b)*.68)
                c=lerp(c,lerp([48,23,27],[122,61,30],cl(dz/24+.31+fluff*.21)),ss(1.1,.84,b))
        if tag=='eye':
            c=lerp([244,198,167],[255,249,220],g((v-.40)/.5)*g(u/1.2))
            c=lerp(c,[55,24,29],ss(.8,1.05,v)*.6+ss(.09,0,v)*.63)
            px=(u+.12+np.sign(x)*.06)*64;py=(v-.67)*61
            r=np.hypot(px,py)
            iris=lerp([78,31,20],[232,133,28],ss(7,-23,py)+.15*sin(29*arctan2(py,px)))
            iris=lerp(iris,[50,21,24],ss(26,31,r))
            iris=lerp(iris,[31,16,26],ss(24,20,r))
            c=lerp(c,iris,ss(34,30,r))
            c=lerp(c,[32,16,25],ss(.84,.97,v)+ss(.98,1,abs(u)))
            c=lerp(c,[255,254,239],ss(8,5,np.hypot(px+np.sign(x)*10,py-7))+ss(4,2,np.hypot(px-np.sign(x)*12,py+5)))
        if tag=='nose':
            c=lerp([158,47,60],[255,148,124],light**.86)+col(fluff)*[7,10,9]
            c+=col(g((z-942)/22)*ss(-287,-354,y))*[25,31,22]
            c-=col(g(x/7)*ss(-303,-350,y))*[10,18,14]
            tx=ax-90;tz=z-905
            r=np.hypot((tx-.34*tz)/21,(tz+.34*tx)/27)
            c+=col(g((r-1.18)/.22))*[27,27,19]
            c=lerp(c,lerp([112,27,38],[219,83,72],ss(12,-24,tz)),ss(1.08,.89,r))
            c=lerp(c,[255,213,184],g((r-1.18)/.17)*ss(-6,16,tz)*.7)
            for cx,cz,sz in [(46,936,4),(60,932,2.5),(124,879,3),(113,873,2)]:
                c+=col(g((ax-cx)/sz)*g((z-cz)/sz))*[25,46,39]
        if tag=='lip':
            c=lerp(c,[151,60,53],ss(-276,-303,y)*.86)
        if tag=='inside':
            c=lerp([34,11,26],[99,30,43],ss(-240,-322,y)*.75)
        if tag=='tongue':
            c=lerp([99,22,45],[255,111,119],ss(-224,-289,y)*(.64+.37*light))
            c-=col(g(x/4)*g((y+268)/21))*[30,21,17]
        if tag=='keeper':
            k=knit((pi-abs(a))*4/pi*6,v*7)
            c=lerp([10,36,48],[42,129,127],light)+col(k)*[43,73,64]
            t=np.hypot(x,z-633)
            ang=arctan2(x,z-633)
            branches=abs(cos(ang*3))*t
            yoke=ss(6,3,branches)*ss(35,28,t)+ss(4,1,abs(t-19))+g((ax-40)/2.5)*(.5+.5*cos(v*59))
            c=lerp(c,[253,192,82],yoke)
        if tag=='horn':
            horn=lerp([124,54,34],[255,194,97],light)+col(fluff)*[9,8,4]
            r=np.hypot(ax-149-.35*v,y+9-.06*v)
            c=lerp(c,horn,ss(71,57,r+fur*3)+ss(6,13,v))
        if tag in ('hat','pom'):
            theta=arctan2(ax-151-.34*v,-y-9+.06*v)
            if tag=='hat':
                k=knit(theta*26/(2*pi),v/19)
                c=lerp([10,36,48],[42,129,127],light)+col(k)*[43,73,64]+col(jitter)*[8,9,10]
                c-=col(g((v-74)/5)+g((v-30)/5))*[20,36,30]
                xx=abs((theta*8/(2*pi)+.5)%1-.5)*52;yy=abs(v-104)
                star=np.minimum(np.minimum(np.hypot(xx,np.maximum(yy-16,0)),np.hypot(yy,np.maximum(xx-16,0))),np.hypot(xx-10,yy-10))
                gold=lerp([194,105,36],[255,210,102],light)+col(k)*[30,37,16]
                c=lerp(c,gold,ss(5,2,star))
                c=lerp(c,gold,ss(140,146,v))
            else:
                val=203+40*key-35*shadow+30*fluff+21*grain(theta*8,v/12)
                c=col(np.maximum(val,125))*[1,1,1]
        if tag in ('scarf','end'):
            if tag=='scarf':
                k=knit(v*6.3+sin(3*a)*.25,a*38/(2*pi))
                val=206+41*key-57*shadow+74*k-51*g((v-.46)/.05)-23*g((v-.89)/.09)+jitter*8
            else:
                k=knit(u*2.8,v*6.4)
                val=204+45*key-45*shadow+64*k-35*g((v-.79)/.04)-30*g((v-.12)/.17)+jitter*9
            c=col(np.maximum(val,125))*[1,1,1]
        rgb[iy,ix]=np.clip(c,6,255)
    return dilation(rgb,I>=0)
