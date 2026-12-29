"""Hand laid out trim sheet. Units below are in texels, with y measured down."""
import numpy as np, math, zlib,struct
from numpy import sin,cos,pi,exp,sqrt,abs,maximum,minimum,arctan2
tiles={
'jade':(0,0,368,472),'kick':(0,472,368,200),'sash':(0,672,368,60),'wire':(0,732,368,124),
'eye':(0,856,184,168),'hot':(184,856,92,168),'red':(276,856,92,168),
'well':(368,0,448,436),'dial':(816,0,208,218),'cap':(816,218,208,218),
'rim':(368,436,656,100),'beam':(368,536,656,104),'slat':(368,640,656,96),'warning':(368,736,656,88),
'grid':(368,824,280,160),'neon':(368,984,280,40),
'yellow':(648,824,376,58),'steel':(648,882,376,54),'iron':(648,936,376,44),'milk':(648,980,376,44)}
def tex(key,u,v):
    x,y,w,h=tiles[key]
    return ((x+5+(w-10)*u)/1024,(y+5+(h-10)*v)/1024)
def png(path,a):
    def chunk(k,d):
        return struct.pack('>I',len(d))+k+d+struct.pack('>I',zlib.crc32(k+d))
    h,w,c=a.shape
    with open(path,'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,6 if c==4 else 2,0,0,0)))
        f.write(chunk(b'IDAT',zlib.compress(b''.join(b'\0'+r.tobytes() for r in a),8)))
        f.write(chunk(b'IEND',b''))
def sat(a):return np.clip(a,0.,1.)
def bell(d,r):return exp(-(d/r)**2)
def paint():
    atlas=np.zeros((1024,1024,4),np.uint8)
    for name,(xx,yy,ww,hh) in tiles.items():
        rng=np.random.default_rng(36491+xx+yy)
        w,h=ww-10,hh-10
        y,x=np.mgrid[0:h,0:w]+.5
        u,v=x/w,y/h
        def noise(dx,dy=None):
            dy=dy or dx
            grid=rng.standard_normal((int(h/dy)+3,int(w/dx)+3))
            a,b=x/dx,y/dy
            i,j=a.astype(int),b.astype(int)
            a-=i;b-=j
            a=a*a*(3-2*a);b=b*b*(3-2*b)
            return ((1-b)*((1-a)*grid[j,i]+a*grid[j,i+1])+b*((1-a)*grid[j+1,i]+a*grid[j+1,i+1]))
        fine=rng.standard_normal(x.shape)
        fleck=noise(2.1)
        cluster=noise(6)
        cloud=noise(17)
        pool=noise(49)
        rain=noise(1.6,25)*.6+noise(5,55)*.8
        grain=noise(43,1.2)
        chip=1.25*fleck+.82*cluster+.65*cloud+.45*fine
        pat=pool*4+cloud*4+cluster*3+fleck*2+fine*4+rain*2
        rgb=np.zeros((*x.shape,3))
        alpha=x*0+255
        def put(c,t=1.):
            a=sat(t)
            if np.ndim(a):a=a[...,None]
            rgb[:]=rgb*(1-a)+np.array(c)*a
        def light(f):
            rgb[:]+=np.broadcast_to(f,x.shape)[...,None]
        def mul(f):
            rgb[:]*=np.broadcast_to(f,x.shape)[...,None]
        def line(d,r,val):
            light(val*bell(d,r))
        def cut(d,sign=1):
            line(d,2.6,-22);line(d,.84,-58);line(d+1.5*sign,.62,47)
        def wear(edge,rate=1,amount=1):
            # Raised silver lips, oxide seam, bright fragments of exposed steel
            hit=chip+(bell(edge,5)*2.35+bell(edge,1.1)*1.3)*rate
            a=sat((hit-2.92)*1.5)
            put((103,64,40),amount*a*.82)
            put((44,36,31),sat((hit-3.68)*2)*amount)
            put((184,162,128),sat((hit-4.38)*1.8)*amount)
            light((fine*10+fleck*8)*a)
            line(edge,1.1,17*amount)
        def scars(n,base=0.55):
            for _ in range(n):
                cx,cy=rng.uniform(0,w),rng.uniform(0,h)
                th=rng.normal(0,.52) if rng.random()<.7 else rng.uniform(0,pi)
                co,si=cos(th),sin(th)
                r=rng.uniform(2,29)
                a=(x-cx)*co+(y-cy)*si;b=(y-cy)*co-(x-cx)*si+.20*fleck
                k=sat(1-abs(a/r)**2)*sat(.84+fleck*.32)
                light(base*k*(bell(b,.52)*64-bell(b-1,.6)*42))
        def stud(cx,cy,r,brass=False,hex=False):
            a=x-cx;b=y-cy
            d=np.hypot(a,b)
            ang=arctan2(b,a)
            rad=d*cos((ang+pi/6)%(pi/3)-pi/6) if hex else d
            mul(1-.72*bell(np.hypot(a-.12*r,b-.43*r),1.58*r))
            put((19,18,16),sat((r*1.28-d)*1.9))
            line(d-r*1.23,.53,42)
            put((163,118,60) if brass else (119,116,105),sat(r-rad+.3))
            light(sat(r-rad+.3)*(-58*b/r+7*fine))
            light((-b/d.clip(.3))*bell(rad-r*.78,.67)*98)
            if not hex:light(-64*sat(1-abs(a*.78+b*.63))*sat(r*.75-d))
        def polish(t):
            return 31*sin(t*2*pi+.4)+41*bell(t-.24,.059)+56*bell(t-.79,.028)-31*bell(t-.66,.089)+17*bell(t-.49,.12)
        if name=='jade':
            put((68,102,87))
            light(pat*1.16+rain*2.4+12*bell(v-.35,.48)-14*v)
            # Flanged edge with gasket and fasteners
            d=minimum(x,y)
            mul(.58+.42*sat(d/36))
            put((36,52,47),sat(8-d)*.63)
            line(d-4,1,34);cut(d-10,-1);line(d-16,2.6,10)
            mul(1-.2*bell(d-28,9))
            wear(d-12); wear(d-2,.7,.6)
            for a,b in [(23,23),(25,218),(25,404),(265,24)]:
                put((93,59,34),.57*bell((x-a)+rain*2,3)*sat(1-(y-b)/65)*sat(y-b))
                stud(a,b,3.3)
            scars(92,.80)
            # runnels that collect under the folded lip
            put((52,41,26),.27*sat(rain-.8)*bell(x-24,19))
            light(3*grain)
            # tide marks from the joint, primer blooming around chips
            rust=bell(d-15,19)*sat(.51+chip*.40+rain*.26)
            put((116,63,31),sat(rust*1.6-.6)*.51)
            light(-12*bell(d-20,31)+14*bell(d-9,1))
            light(2*noise(57)+3*noise(8,60))
            for a,b in [(24,26),(81,9),(272,17),(166,12),(22,222),(18,330)]:
                dist=y-b
                runoff=bell(x-a+1.2*fleck+.6*rain,2.1)
                put((107,66,37),.49*runoff*sat(1-dist/103)*sat(dist/3))
            # Faint abraded elliptical arcs and rubbed areas polished by hands
            r=np.hypot((x-331)*.83,(y-453)*1.23)
            light((8*bell(r-137,3)+6*bell(r-132,8))*sat(cluster)*sat(cloud))
            wear(d-10,.6,.48)
        elif name=='kick':
            put((74,81,81));light(pat+6*grain+polish(v)*.51)
            d=minimum(x,minimum(y,h-y))
            cut(d-8,-1);line(d-11,1.1,53);line(y-3,2,34)
            mul(.4+.6*sat((1-v)*2.8))
            wear(d-11,1.1); wear((h-y)*.26,.75,.8)
            put((94,56,30),.59*sat(1.6*bell(h-y,35)+.45*chip-1.3))
            line(y-7,4,11)
            light(8*bell(y-150,32)*grain)
            for b in [20,h-21]:
                for a in (22,205): stud(a,b,3.6)
            for i in range(5):
                d=np.hypot(maximum(74-x,0),y-43-i*16)
                mul(1-.39*bell(d,9))
                put((17,22,21),sat(5.3-d))
                line(y-40-i*16,1.6,28*sat((x-71)/6))
                line(y-48-i*16,1.1,46*sat((x-72)/6))
            scars(100,.85)
        elif name=='well':
            # 45 degree sector from inner boss to outer machined lip.
            put((61,69,70))
            D=(u-.5)*(.31+.69*v)*w
            light(5.7*grain+pat*.97+9*bell(v-.67,.37)+8*sin(u*2*pi+1))
            mul(1-.58*bell(D,46)-.25*bell(D-29,14))
            mul(.39+.61*sat(minimum(y,h-y)/56))
            put((68,75,76),sat(y-h+35))
            light(3*grain)
            cut(h-y-35);cut(h-y-30,-1);line(h-y-31,1.2,34)
            wear(h-y-32,.72,.72)
            cut(y-22);line(y-24,2,21)
            for a in (.12,.32,.68,.88):stud(a*w,h-16,3.5,False,True)
            scars(103,.72)
            light(-18*bell(v-.25,.11)-10*bell(v-.029,.17))
            for pos in [.08,.31,.71,.92]:
                put((128,75,39),sat(rain*.33+.4*fleck+.16)*bell(x-pos*w,7)*bell(y-358,52))
            wear(h-y-6,.68,.51)
            line(h-y-27,.75,16)
        elif name in ('rim','beam','slat','sash','warning'):
            d=minimum(y,h-y)
            if name=='rim':
                put((141,138,127))
                light(10*grain+pat*.82+polish(u)*.82+16*sin(v*pi)-11)
                line(y-9,3,42);cut(y-14,-1);cut(y-19);line(h-y-7,1.5,64)
                line(h-y-13,.82,-27);line(h-y-14,.63,30)
                mul(.48+.52*sat(d/7))
                wear(d-7,.55,.42);scars(35,.6)
            else:
                put(dict(beam=(54,63,66),slat=(90,92,86),sash=(66,100,86),warning=(37,41,41))[name])
                if name=='warning':
                    put((219,151,35),sat(((u*4+v*.38)%1-.5)*140))
                light(pat+grain*3.4+rain*1.4+noise(2,45)*3.4)
                if name=='slat':
                    light(13*bell(v-.61,.34))
                    mul(.41+.59*sat(y/30))
                    line(y-7,2.5,41);cut(y-14,-1);line(h-y-13,3.5,19);cut(h-y-6)
                    wear(d-8,.75,.67)
                    for a in (31,w-31): stud(a,39,3)
                else:
                    lip=6 if name=='sash' else 9
                    mul(.58+.42*sat(d/(2*lip)))
                    cut(d-lip);line(y-3,1.8,56);line(h-y-3,1.4,13)
                    line(h-y-lip-3,1.8,20)
                    wear(d-5,.93,.83)
                    put((130,73,39),.53*sat(chip*.61+bell(d-6,11)*1.1-1.41))
                    light(20*bell(d-6,.84))
                    if name=='beam':
                        for a in [36,217,431,w-36]:stud(a,h/2,7,False,True)
                        mul(1-.27*bell(x-w*.5,49)*bell(y-h*.42,26))
                    if name=='sash':
                        for a in (20,w-20):stud(a,24,3)
                    if name=='warning':
                        wear((y-h/2)*.54,.43,.8)
                        for a in (14,w-14):stud(a,h/2,4,False,True)
                scars(32,.67)
        elif name in ('steel','iron','yellow','milk'):
            put(dict(steel=(132,130,120),iron=(57,63,66),yellow=(192,128,30),milk=(166,165,143))[name])
            light(polish(v)*dict(steel=1.32,iron=.69,yellow=.8,milk=.64)[name]+pat*.85+grain*3.5)
            if name=='yellow':
                light(9*bell(v-.3,.25));mul(.64+.36*sat(minimum(x,w-x)/23))
                wear(minimum(x,w-x)-9,1.15)
                wear(y-14,.68)
                light(5*grain+16*bell(v-.28,.075))
                put((80,55,38),.71*sat(.86*chip+bell(x-205,62)*.5-1.48))
                mul(1-.24*bell(v-.71,.2))
            else:
                wear(minimum(y,h-y)-4,.85,.79)
            scars(18,.83)
        elif name=='wire':
            a=(u*10+v*3+.5)%1-.5;b=(u*10-v*3+.5)%1-.5
            d=minimum(abs(a),abs(b))*24
            put((73,93,89));light(pat+fleck*6+fine*8+29*bell((u+v*.23)%1-.3,.11))
            # Real holes between the two strands of embedded wire
            alpha=255*sat(1.43-d+.15*fleck)
            put((25,33,34),sat(1.28-d))
            light(59*bell(d-.86,.4)+29*bell(a*24,.37))
            alpha=maximum(alpha,255*sat((cloud*.5+fleck*.55+fine*.29-1.23)*3))
        elif name=='grid':
            a=(u*12+.5)%1-.5;b=(v*5+.5)%1-.5
            put((41,47,48))
            light(pat+grain*3+39*bell(a-.071,.045)+73*bell(b+.078,.034)-22*bell(b-.102,.044))
            alpha=255*sat(maximum(3.1-abs(a)*22.5,4.7-abs(b)*30))
            wear((a+.09)*25,.49,.74)
        elif name in ('neon','red','hot'):
            f=v if name=='neon' else u
            if name=='neon':
                put((105,163,151));put((221,255,231),sat(.15+1.15*bell(f-.44,.316)))
                put((255,255,243),.75*bell(f-.31,.115))
            if name=='hot':
                put((196,92,21));put((255,178,66),sat(.42+.69*bell(f-.46,.39)))
                put((255,246,187),sat(bell(f-.5,.34)*1.33*bell(v-.56,.54)))
                light(9*cos(x*1.69)+10*bell(v-.74,.042)+fine*2)
                mul(1-.24*bell(v-.5,.47)*(bell(u-.5,.045)+.6*(bell(v-.29,.048)+bell(v-.71,.043))))
                mul(.73+.27*sat(minimum(minimum(x,w-x),minimum(y,h-y))/12))
            if name=='red':
                put((81,8,7));put((176,21,12),bell(u-.53,.32)*.88)
                light(14*cos(v*43)+7*cos(v*86)+11*bell(v-.75,.18))
                put((255,77,45),.54*bell(u-.53,.2)*bell(v-.51,.27))
                put((255,215,175),.87*bell(u-.326,.037)*sat((.88-v)*4)*sat(v*8))
                light(46*bell(u-.76,.022)+18*bell(v-.09,.031)+fine*3)
                light(-15*bell((v*7.1)%1-.79,.085)+11*bell((v*7.1)%1-.68,.06))
                mul(.48+.52*sat(minimum(v+.13,1-v)*5.3))
                put((243,167,123),.75*bell(u-.35,.08)*bell(v-.18,.017))
                light(fleck*1.5+2*grain)
        else:
            X=x-w/2;Y=y-h/2
            r=np.hypot(X,Y); t=arctan2(Y,X);s=sin(t)
            if name=='eye':
                put((28,32,33));light(-10*s+pat*.32)
                for k in (72,67,59,57,52,42,39,32,21):
                    line(r-k,1.04,21-47*s);line(r-k+2,.8,-24)
                put((8,13,18),sat(39-r))
                put((34,81,91),.76*bell(r-29,6)*bell(t-1,1.24))
                put((114,173,181),.66*bell(r-30,3)*bell(t+1.82,.7))
                put((216,241,243),.93*bell(X+14,9)*bell(Y+15+.2*X,5))
                put((210,236,245),.96*bell(X+19,3)*bell(Y+6,3))
                line(r-13,1.3,6)
            else:
                dial=name=='dial'
                put((162,117,58) if dial else (127,126,117))
                light(pat*.67+fine*3+sin(r*3)*4+28*cos(2*t+2)+17*cos(5*t+1)-17*s)
                for k in ((95,89,81,49,44,35,29) if dial else (95,88,83,59,54,41)):
                    mul(1-.48*bell(r-k,1.66));line(r-k-2,1.1,30+41*s)
                    line(r-k+2,1.1,13-40*s)
                mul(1-.54*bell(r-91,3))
                if dial:
                    ticks=abs((t/pi*40+.5)%1-.5)
                    major=abs((t/pi*8+.5)%1-.5)
                    mul(1-.79*sat((.20-ticks)*10)*sat(79-r)*sat(r-67+12*sat(1-8*major)))
                    line(r-39,3,-42)
                    put((30,30,25),sat(4-abs(X))*sat(-Y-33)*sat(44+Y))
                else:
                    for a in np.arange(8)*pi/4:stud(w/2+71*cos(a),h/2+71*sin(a),6,False,True)
                wear(r-91,.66,.54);scars(16,.42)
        a=np.concatenate((rgb,alpha[...,None]),axis=2)
        atlas[yy:yy+hh,xx:xx+ww]=np.pad(np.clip(a,0,255).astype(np.uint8),((5,5),(5,5),(0,0)),mode='edge')
    png('foundry.png',atlas)
