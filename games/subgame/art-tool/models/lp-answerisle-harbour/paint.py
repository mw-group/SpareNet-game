"""A little painter for the harbour. Coordinates are local to each section of the trim sheet, from bottom left."""
import numpy as np
from numpy import sin,cos,exp,pi,sqrt,arctan2,hypot
import random
import math
from pathlib import Path
layout={}
def pack():
    req=[(s,int(w),int(h)) for s,w,h in (k.split() for k in Path('plan').read_text().splitlines())]
    # split the available free rectangles after placing each chart
    for sc in [1.055,1.04,1.025,1.01,1,.98,.96]:
        for order in range(6):
            rnd=random.Random(31+order)
            avail=[(0,0,1024,1024)]
            layout.clear()
            for name,w,h in sorted(req,key=lambda a:-(max(a[1:])**(1+order%3)*min(a[1:])**(1 if order%3!=2 else 0))*(1+.23*rnd.random()*(order//3))):
                w,h=int(w*sc)+12,int(h*sc)+12
                fits=[(min(A-W,B-H),max(A-W,B-H),y,x,W,H,r) for x,y,A,B in avail for W,H,r in [(w,h,False),(h,w,True)] if W<=A and H<=B]
                if not fits:break
                _,_,y,x,W,H,r=min(fits)
                layout[name]=x+6,y+6,w-12,h-12,r
                nxt=set()
                for i,j,A,B in avail:
                    if (i>=x+W or j>=y+H or i+A<=x or j+B<=y):nxt.add((i,j,A,B));continue
                    if x>i:nxt.add((i,j,x-i,B))
                    if y>j:nxt.add((i,j,A,y-j))
                    if x+W<i+A:nxt.add((x+W,j,i+A-x-W,B))
                    if y+H<j+B:nxt.add((i,y+H,A,j+B-y-H))
                avail=[a for a in sorted(nxt) if not any(a!=b and b[0]<=a[0] and b[1]<=a[1] and a[0]+a[2]<=b[0]+b[2] and a[1]+a[3]<=b[1]+b[3] for b in nxt)]
            else:
                print('atlas scale',sc,'area',sum(w*h for x,y,w,h,r in layout.values())/1024**2)
                return
    raise RuntimeError()
pack()
def uv(name,u,v):
    x,y,w,h,r=layout[name]
    a,b=.5+(w-1)*u,.5+(h-1)*v
    if r:a,b=b,a
    return (x+a)/1024,(y+b)/1024
def rgb(c):
    if isinstance(c,str):return np.frombuffer(bytes.fromhex(c),dtype=np.uint8).astype(float)
    return np.asarray(c)
def cl(v):return np.clip(v,0,1)
def mix(a,b,k):return rgb(a)+(rgb(b)-rgb(a))*cl(np.asarray(k))[...,None]
def G(x,c,w):return exp(-((x-c)/w)**2)
def smooth(a,b,t):
    f=cl((t-a)/(b-a))
    return f*f*(3-2*f)
def ramp(y,*stops):
    stops=list(zip(stops[::2],stops[1::2]))
    result=rgb(stops[0][1])
    for (lo,c),(hi,d) in zip(stops,stops[1:]):result=mix(result,d,(y-lo)/(hi-lo))
    return result
def noise(nx,ny):
    grid=rng.normal(0,1,(ny+2,nx+2))
    u=x*nx;v=y*ny;i=u.astype(int);j=v.astype(int)
    a=smooth(0,1,u-i);b=smooth(0,1,v-j)
    return (grid[j,i]*(1-a)+grid[j,i+1]*a)*(1-b)+(grid[j+1,i]*(1-a)+grid[j+1,i+1]*a)*b
def begin(name,color='ff00ff'):
    global x,y,X,Y,W,H,img,nm,rng,dust,chalk,fine
    nm=name
    W,H=layout[name][2:4]
    rng=np.random.default_rng(sum((i+1)*ord(c)*17 for i,c in enumerate(name)))
    Y,X=np.mgrid[0:H*3,0:W*3]/3+1/6
    x=X/W;y=Y/H
    img=np.broadcast_to(rgb(color),(*x.shape,3)).copy()
    dust=noise(max(W//3,1),max(H//3,1))
    chalk=noise(max(W//11,1),max(H//11,1))
    fine=rng.normal(0,1,x.shape)
def fill(c,a=1):
    global img
    img=mix(img,c,a)
def tint(t,c=(1,1,.84)):
    global img
    img=img+np.asarray(t)[...,None]*np.array(c)
def draw(d,c,a=1,w=.52):fill(c,a*smooth(w,-w,d))
def line(d,r,c,a=1,w=.52):draw(abs(d)-r,c,a,w)
def dot(u,v,r,c,a=1,w=.52):draw(hypot(X-u*W,Y-v*H)-r,c,a,w)
def shine(u,v,w,h,f=1):
    fill('fffbe4',f*G(x,u,w)*G(y,v,h))
def finish(amount=1):
    tint((fine*6+1.9*dust+1.6*chalk)*amount)
    xx,yy,w,h,r=layout[nm]
    c=img.reshape(h,3,w,3,3).mean((1,3))
    if r:c=c.transpose((1,0,2))
    a,b=c.shape[:2]
    atlas[yy-6:yy+a+6,xx-6:xx+b+6]=np.pad(c,((6,6),(6,6),(0,0)),mode='edge')
def rect(u,v,s,t,r=0):
    a=abs(x-u)*W-s*W/2+r;b=abs(y-v)*H-t*H/2+r
    return np.minimum(0,np.maximum(a,b))+hypot(np.maximum(a,0),np.maximum(b,0))-r
def grain(X,Y,strength=1,knots=()):
    # interrupted strokes that follow vessels, wavy annular growth around knots
    p=Y+1.32*sin(X*.042+Y*.09)+.54*sin(.093*X+Y*.26)+.42*chalk+.16*dust
    for u,v in knots:
        a=X-u;b=Y-v
        p+=6.2*b/sqrt(b*b+3)*G(a,0,23)*G(b,0,9)
    f=sin(p*1.28)+.52*sin(2.61*p+.8)+.45*sin(4*p+.2*X)+sin(p*.47+.6*sin(X*.07))+.85*sin(.256*p+.7)
    tint(strength*(f*4+chalk*2.5-13*cl(-f-1.5)*cl(.62+chalk)+4*cl(f-1.4)))
    for u,v in knots:
        a=X-u;b=Y-v
        d=hypot(a*.44,b+.65*sin(a*.18))+.12*dust
        tint(strength*(-36*G(d,0,2.4)-19*G(d,3.8,.6)+14*G(d,5,.78)-10*G(d,6.8,.74)))
def worn(d,f=1):
    fill('773833',cl(dust*.85+fine*.25+chalk*.45-1.15)*G(d,0,3)*f)
    fill('ffde96',cl(dust*.85+fine*.25+chalk*.45-.86)*G(d,1,2.2)*f)
def nail(u,v,r):
    d=hypot((x-u)*W,(y-v)*H)
    draw(d-r-1,'ffde99',.72)
    draw(d-r-.36,'713a28')
    draw(d-r+.6,mix('413039','ad8170',.5+(Y-v*H)/(r*1.6)))
    dot(u-.23*r/W,v+.31*r/H,.33*r,'ffdea7')
def timber():
    for i,col in enumerate(['e8a05e','efb773','d18b4f','ecac68','df9957']):
        begin('board'+str(i),col)
        d=np.minimum.reduce([Y,H-Y,X,W-X])
        tint(10*sin(pi*x)-21*cos(2*pi*y)-23*G(abs(x-.5),.454,.07)+7*chalk)
        if i==4:tint(-39*G(abs(x-.5),.432,.067)*G(y,.5,.42))
        k=[(W*(.2+i*.138),H*(.27 if i%2 else .64))]
        if i in (0,3):k+=[(W*.79,H*.45)]
        grain(X,Y,1.06,k)
        # rays and splits advancing into the ends
        for j in range(6):
            a=X if j%2 else W-X
            p=rng.uniform(.08,.92)*H+.9*sin(a*.18)+.2*dust
            s=rng.uniform(11,42)
            draw(abs(Y-p+.8)-1.3*cl(1-a/s),'ffda94',.82)
            draw(abs(Y-p)-1.14*cl(1-a/s),'753429',.88*cl((s-a)/3))
        d=d+.14*dust+.19*chalk
        tint(-97*G(d,0,1.99)+40*G(d,3.35,1.19)+8*G(d,4,3))
        worn(d)
        for u in [.106,.894]:
            for v in [.245,.755]:nail(u,v,2.52)
        finish()
    begin('end','ae5d39')
    r=hypot(X-W*.38,(Y+13)*1.2)+chalk*1.15+dust*.28
    tint(24*y+9*sin(r*.91)+4*cos(r*1.93)-19*G(y,0,.15)+26*G(y,.94,.07))
    for k in [.12,.167,.37,.58,.83]:line((x-k)*W+sin(y*6)*.5,.8,'672f28',G(y,1,.55))
    finish()
    begin('beam')
    fill(ramp(y,0,'482536',.12,'6a3228',.46,'9d5031',.78,'b66435',.924,'eb9852',.98,'90452e',1,'633326'))
    grain(X,Y,1,[(74,21),(164,43)])
    worn(H-Y-4)
    finish()
    begin('seat')
    fill(ramp(y,0,'77362a',.18,'b96030',.25,'ffb54c',.31,'ffe193',.41,'e89a44',.86,'f7bd6b',.96,'ffe89e',1,'ae5930'))
    grain(X,Y,.75,[(63,19)])
    tint(-39*G(abs(x-.5),.5,.12))
    for u in [.09,.91]:
        for v in [.43,.8]:nail(u,v,1.85)
    finish()
    begin('post')
    a=sin(2*pi*x-.72)
    fill(ramp(y,0,'4b2a2d',.35,'703e34',.53,'705343',.59,'827051',.66,'965331',.697,'622e26',.724,'4e2424',.796,'b56937',.98,'de8848',1,'fbb971'))
    grain(Y,X,.86,[(Y.max()*.83,W*.61),(Y.max()*.58,W*.22)])
    tint(16*a-6*cos(x*12*pi)+4*sin(x*26*pi)-12*G(y,.88,.064))
    for b in [.62,.901]:
        line((y-b)*H,6,'432533',.75)
        line((y-b)*H,4,ramp((y-b)*H,-4,'38313a',-2,'455366',2,'607582',3.7,'dca65f'))
        tint(G(y,b,.013)*(a*13+6*sin(x*22*pi)))
        for u in [.125,.375,.625,.875]:nail(u,b,1.8)
    for i in range(3):
        t=(y-.866-i*.024)*H-.48*sin(2*pi*x*14+.6)
        draw(abs(t)-4.1,'582f27',.9)
        draw(abs(t)-3.3,mix('a55327','ffe49a',.45+.4*cos(.63*t-1)+.21*sin(2*pi*x*14+.35*t)+.19*a))
    line((y-.975)*H,2,'78372e')
    line((y-.969)*H,.9,'ffbf5a')
    finish()
    begin('log')
    r=hypot((x-.467)*W,(y-.56)*H)+sin(x*8+y*4)*1.1+.53*chalk+.22*dust
    fill(mix('c77843','f6bf73',y))
    tint(sin(1.55*r)*11+sin(.8*r)*7-20*G(r,0,3))
    for a in [1.1,3.4,4.8]:
        d=abs((x-.5)*cos(a)+(y-.5)*sin(a))+.008*chalk
        draw((d-.013)*W,'75382a',smooth(.17,.36,(y-.5)*cos(a)-(x-.5)*sin(a)))
    ra=hypot(x-.5,y-.5)*2
    tint(32*G(ra,.84,.033)-39*G(ra,.96,.032))
    finish()
    begin('rope')
    t=x*19*2*pi+y*4.4+chalk*.11
    fill(ramp(y,0,'783f25',.22,'bb702d',.56,'f5be75',.8,'fff7c7',1,'f8da96'))
    tint(15*sin(t)+10*sin(2*t+.96)+4*cos(5*t+.32)-23*G(sin(t*.5+.14),0,.24))
    finish()
    begin('iron')
    fill(ramp(y,0,'241c2a',.11,'536275',.19,'313344',.27,'374a5b',.45,'618193',.57,'2a2e44',.71,'536a79',.78,'e19344',.81,'ffce76',.84,'35404e',.95,'93b2bf',1,'4d6b7b'))
    tint(10*sin(2*pi*x)+9*cos(6*pi*x)+29*G(x,.28,.05)+15*G(x,.8,.02))
    finish()
    begin('tack')
    r=hypot(x-.5,y-.5)
    fill(mix('708e98','344558',r*2))
    line((r-.387)*W,1.3,'f6b855')
    tint(23*y+30*G(r,.45,.028))
    sun(.5,.5,8,False)
    finish()
def sun(u,v,r,wave=True,col='f6a01e',blue='2296ac'):
    a=(x-u)*W*{'liner':1.16,'dinghy':1.43,'market':1.26,'boule':1.46}.get(nm,1);b=(y-v)*H
    t=arctan2(a,b)
    q=hypot(a,b)/r
    mask=abs(((t+pi/8)%(pi/4))-pi/8)
    ray=np.maximum(1.24-q,mask*3+q*.75-1.43)
    if wave:
        ax=abs(a)/r
        c=b/r-.26*sin((ax-1.88)*3.4)+.22
        d=(abs(c)-.31*sin(cl((ax-1.8)/3)*pi))*r
        draw(d,blue,cl((ax-1.8)*3)*cl((4.8-ax)*3))
        line((c-.14)*r,.45,'94f4ed',.6*cl((ax-2.25)*4)*cl((4.3-ax)*4))
    d=np.minimum(q-1,ray)*r
    draw(d-1,'ffedb0')
    draw(d,'cb621d')
    draw(d-.35,col,.9)
    draw((q-.85)*r,mix(col,'ffdc52',.5+b/r))
    shine(u-r*.32/W,v+r*.37/H,.3*r/W,.2*r/H,.9)
def port(u,v,r):
    a=(x-u)*W*1.18;b=(y-v)*H
    d=hypot(a,b)
    draw(d-r-1.7,'91502b',.56,2.1)
    draw(d-r-.7,'7f4026')
    draw(d-r+.6,mix('ffc94a','fff69d',.7*b/r+.3))
    draw(d-r+2,mix('ca6225','742c16',.5+b/r))
    draw(d-r+3.2,mix('2580a2','13223c',.6+b/r))
    shine(u-.23*r/W,v+.28*r/H,.26*r/W,.12*r/H,.87)
def hulls():
    for name in ['liner','dinghy','market']:
        begin(name)
        b=name=='market'
        if b:
            fill(ramp(y,0,'873332',.21,'c54b24',.35,'f37420',.38,'ffdd70',.42,'fff9bf',.425,'de6424',.6,'f99119',.92,'ffd63c',1,'b55321'))
        else:
            fill(ramp(y,0,'1d2843',.14,'214777',.32,'147b9f',.387,'289fbb',.398,'ab6327',.414,'ffc443',.456,'ffe489',.462,'d99354',.476,'ffe3b1',.63,'fff3d8',.87,'fff6de',.96,'e4ae79',1,'9b4731'))
        # painted reflection, brushwork and lapstrakes
        tint(-31*G(x,0,.05)-30*G(x,.88,.058)+10*G(x,.26,.1)-11*G(x,.73,.12)+9*G(x,.97,.03)+6*chalk+1.8*dust)
        grain(X*.76,Y,.26)
        for v in [.16,.286,.62,.8]:
            d=(y-v)*H+.18*dust+.13*chalk
            line(d,.45,'7f392d' if v>.5 else '151e3d',.48)
            line(d+1.1,.45,'ffffc1',.67 if v>.5 else .41)
            worn(d,.4)
        worn((y-.4)*H,.7)
        if name=='liner':
            for u in [.306,.398,.49,.582,.674]:port(u,.686,11.4)
            sun(.153,.691,11.8)
            sun(.839,.69,7.4)
        if name=='market':
            sun(.195,.702,7.9,True,'fff9c6','fffae2')
            for i in range(5):
                u=.36+.081*i
                dot(u,.7,3.15,'c76128')
                dot(u,.709,2.53,'fff4ba')
        if name=='dinghy':sun(.228,.709,7.65)
        finish(.78)
    begin('wale')
    fill(ramp(y,0,'542831',.09,'883320',.23,'c5672c',.41,'ed8639',.51,'ffce72',.56,'ffe29a',.61,'ef9a48',.79,'ec8a38',.87,'ffba58',.91,'9c4323',1,'683024'))
    grain(X,Y,.72,[(152,30)])
    for u in [.2,.71]:
        line((x-u)*W,.8,'753122',.73)
        line((x-u)*W-1.15,.67,'ffeaaa',.85)
        for a in [u-.021,u+.021]:nail(a,.69,1.67)
    worn(Y-20)
    finish()
    begin('belly')
    fill(ramp(y,0,'542835',.07,'7c3525',.39,'af5a2b',.74,'e39852',.97,'914229',1,'783322'))
    grain(X,Y,.65)
    for u in [.2,.72]:
        d=(abs(x-u)-.038)*W
        draw(d-2,'642729',.6,2)
        draw(d,'f6ac66')
        line(d,1,'893f30')
    finish()
    for name,n in [('deck',12),('floor',7),('marketdeck',9)]:
        begin(name)
        a=x*n
        f=np.floor(a)
        t=a%1
        fill(mix('c07a40','ffbc69',.55+.28*sin(f*13.9)+.18*sin(f*4.34)+.12*chalk))
        grain(Y,X,.71,[(W*.3,H*.14),(H*.74,W*.68)])
        d=np.minimum(1-t,t)*W/n+.15*dust
        tint(15*G(d,1.55,.61)-41*G(d,0,.81))
        d2=((Y+(f*29.4))%104)
        line(d2,.74,'763826',.85)
        line(d2-1.5,.5,'ffe791')
        if name=='deck':dist=rect(.5,.591,.832,.55,15)
        elif name=='marketdeck':
            dist=rect(.5,.689,.769,.327,9)
            for u,v in [(.267,.298),(.696,.273),(.491,.138)]:
                dist=np.minimum(dist,rect(u,v,.275,.106,3))
            for v in [.493,.873]:tint(-62*G(abs(x-.5),.43,.064)*G(y,v,.037))
            tint(-11*G(y,.7,.22))
        else:dist=H*(np.minimum(abs(y-.339),abs(y-.738))-.054)
        tint(-42*smooth(16,-1,dist)-34*G(dist,0,3))
        tint(-53*(cl((abs(x-.5)-.3)*5)**2+G(y,.01,.127)+G(y,1,.07)))
        if name=='deck':
            for u,v in [(0,.034),(.294,.164),(.45,.315),(.442,.824),(.309,.942)]:
                tint(-61*G(abs(x-.5),u,.049)*G(y,v,.023))
        finish()
def window(d,light=True):
    draw(d-8,'ab6647',.64,3)
    draw(d-6.5,'5d3428')
    draw(d-5.4,mix('16557a','4eb9ca',y) if light else 'b76229')
    line(d-4.5,.54,'ffe3a3',.7)
    draw(d-2.75,'8e4223')
    draw(d-1.57,'ffbb47')
    draw(d,'ffc354')
def glass(e=.015):
    fill(ramp(y,0,'ffac36',.24,'ffda58',.51,'ffea86',.92,'ffb72f',1,'e48622'))
    d=rect(.5,.5,.993,.991,7)
    fill('cb601e',.44*exp(np.minimum(0,d*.22)))
    for u,w in [(-.46,.044),(-.308,.103),(.12,.021),(.35,.035)]:line((x-.81*y-u)*W,w*W,'ffffe0',.52,1.1)
    line(d+2.1,.8,'ffffb8',.64)
def cabins():
    begin('glass');glass();finish(.3)
    for k in ['cab','door','pilot','counter']:
        begin(k)
        fill(ramp(y,0,'855036',.026,'c6793e',.069,'ffcf73',.082,'8c442c',.095,'e6b579',.18,'ffdfad',.55,'fff4d7',.76,'fff7dc',.98,'c89063',1,'a76746'))
        grain(X,Y,.206)
        for v in [.198,.333,.675,.83]:
            line((y-v)*H,.61,'af7548',.35)
            line((y-v)*H-1,.65,'fffff8',.78)
        if k=='cab':
            window(rect(.5,.651,.66,.368,9))
            for u in [.118,.882]:nail(u,.125,1.55)
        if k=='pilot':
            win=rect(.5,.561,.864,.506,9)
            window(win,False)
            draw(win,mix('ffdc63','fff497',sin(y*pi)))
            draw(win,'faae34',.59*G(y,.816,.16))
            for u,w in [(-.19,.041),(.03,.012),(.29,.097),(.66,.015)]:line((x-y*.517-u)*W,w*W,'fffde6',.61*cl(-win))
            line(win+1,1,'ffd358')
            line((x-.5)*W,2.1,'a45328',cl(-win))
            line((x-.496)*W,.96,'ffbb5e',cl(-win))
        if k=='door':
            tint(-33*G(abs(x-.5),.485,.065))
            for u in [.132,.868]:
                window(rect(u,.591,.162,.23,7))
                port(u,.591,15)
                sun(u,.235,6,False)
            d=rect(.5,.268,.367,1.14,38)
            draw(d-5,'954727',.48,4)
            draw(d-3,'ffcd72')
            draw(d-1,'8a3d21')
            draw(d+1,ramp(x,.3,'c7712f',.52,'f0a24b',.66,'c56d32',.7,'843727'))
            grain(Y,X,.36)
            line(d+6,1,'ffbb5b');line(d+9,2.45,'8a3923')
            for u in [.414,.455,.5,.545,.586]:line((x-u)*W,.61,'843522',.8*cl((.766-y)*28))
            w=rect(.5,.567,.21,.306,13)
            window(w,False)
            draw(w,mix('fff395','ffae2d',y))
            draw(np.minimum(abs(X-W*.5)-2,abs(Y-H*.57)-1.5),'9a4924',cl(-w+2))
            for v in [.105,.342]:draw(rect(.5,v,.263,.049,1),'9c441f');draw(rect(.5,v+.009,.255,.034,1),'e89741')
            dot(.406,.382,6,'663339');dot(.406,.39,4.8,'f08b1e');dot(.403,.397,3.4,'ffdc4f');dot(.399,.408,1.5,'fffadf')
        if k=='counter':
            fill(ramp(y,0,'7b3b34',.08,'b66436',.15,'ffbc58',.2,'edbc81',.44,'ffebbd',.71,'fff7e4',.78,'d79463',.82,'98503b',.89,'edbb84',1,'fffada'))
            for u in [.09,.91]:
                draw(rect(u,.486,.08,.56,2),'bf6b37')
                for v in [.32,.688]:nail(u,v,2)
            sun(.5,.491,9)
        finish(.77)
    for k,n in [('roof',9),('top',6),('boxlid',4)]:
        begin(k)
        if k=='boxlid':fill(mix('ffcf95','fffdeb',y))
        else:fill(mix('2386a8','5fdbdc',.57+.38*cos((x-.48)*pi*1.8)+.15*sin(y*5)+.045*chalk))
        d=(y*n+.021*sin(x*8))%1
        q=np.minimum(d,1-d)*H/n+.14*dust
        tint(-35*G(q,0,.91)+25*G(q,1.8,.74))
        grain(X,Y,.34)
        if k=='roof':
            a=rect(.5,.269,.61,.292,18)
            b=(hypot((x-.5)*W,(y-.7185)*H)-37)
            tint(-53*smooth(23,1,np.minimum(a,b))-34*G(b,1,5)-28*G(a,0,5))
            line(b-3,1,'e0b96c',.68)
        if k=='top':
            for u,v in [(.5,.58),(.775,.43)]:tint(-61*G(x,u,.106)*G(y,v,.13))
        d=rect(.5,.5,.967,.975,14)
        tint(28*G(d,-4,1.6)-16*G(d,0,1.78))
        worn(d+3)
        if k=='boxlid':sun(.5,.5,10)
        finish()
    begin('eave')
    fill(ramp(y,0,'2e2736',.12,'304059',.27,'1c5a78',.36,'1b7799',.63,'3db9c8',.7,'8af4e3',.78,'4ec5d3',1,'39abbb'))
    for u in [.26,.74]:
        line((x-u)*W,.67,'144762',.67)
        line((x-u)*W-1.27,.67,'a4fff4',.63)
        nail(u+.041,.46,1.8)
    worn((y-.68)*H,1.44)
    finish()
def sundries():
    begin('stack')
    fill(ramp(y,0,'74222b',.04,'96322a',.28,'e34227',.55,'fa6034',.56,'983420',.58,'f49e28',.726,'ffde67',.74,'ce541b',.754,'f65c2c',.82,'a4211c',.84,'422034',.858,'233154',.96,'33476a',.985,'7291ac',1,'1f283f'))
    tint(12*sin(2*pi*x)-9*cos(4*pi*x)+23*G(x,.174,.043)+18*G(x,.76,.025))
    for u in np.arange(8)/8+.06:
        for v in [.077,.887]:nail(u,v,1.71)
    for v in [.052,.57,.738,.954]:worn((y-v)*H)
    finish()
    begin('gold')
    fill(ramp(y,0,'7b331a',.105,'e3861c',.21,'ffdf6b',.28,'ffba21',.33,'9d4810',.74,'ffc33b',.89,'ffed90',1,'ffb41c'))
    tint(21*sin(2*pi*x)+9*sin(8*pi*x)+32*G(x,.17,.05)-33*G(x,.62,.084))
    shine(.22,.68,.043,.19,.9)
    finish()
    begin('mast')
    fill(mix('6d3323','ce7738',y*.5+.5))
    grain(Y,X)
    for v in [.18,.54,.935]:
        line((y-v)*H,4,'7e351c')
        line((y-v)*H,2.65,'ffb24c')
        line((y-v)*H-1.6,.67,'ffeeb0')
    tint(17*sin(x*2*pi))
    finish()
    begin('lifering')
    fill(ramp(y,0,'952839',.24,'e63421',.42,'ff6136',.5,'ff9f70',.57,'ff542a',.81,'cc251b',1,'8f1d25'))
    d=(x*2+.5)%1
    line((d-.5)*W/2,13,'97262a')
    line((d-.5)*W/2,11,mix('b87450','fffde5',sin(y*pi)))
    tint(22*G(y,.44,.044))
    finish()
    begin('red')
    fill(mix('af2022','ff6631',y))
    tint(12*sin(2*pi*x))
    finish()
    begin('flag')
    fill(mix('c82520','ff6333',y+.25*sin(x*8)))
    line(np.minimum.reduce([Y,H-Y,X,W-X])-3,.85,'ffb764')
    sun(.319,.5,10,False,'ffe88a')
    finish()
    begin('boule')
    fill(ramp(y,0,'283654',.038,'374b5f',.055,'c57224',.077,'ffcd58',.083,'c4874d',.13,'d5a16a',.268,'ffe6ae',.39,'fff6d8',.4,'e99758',.411,'ffe4a8',.423,'ffbe39',.44,'ac301c',.457,'d42d1d',.589,'ff4923',.636,'ff7043',.683,'fc341c',.703,'8b2824',.719,'ffba26',.742,'ffdf7f',.76,'bb421d',.81,'fe4322',.903,'f82920',.916,'942526',.921,'ffb63c',.955,'ffe479',.96,'ff6936',1,'ff4222'))
    a=sin(x*2*pi)
    tint(14*a-8*cos(4*pi*x)+14*G(x,.244,.061)-11*G(x,.624,.086)+8*G(x,.92,.031))
    for u in [.25,.75]:
        sun(u,.316,8.9,True,'e99921','298ba4')
        shine(u-.085,.581,.025,.045,.94)
        shine(u-.038,.6,.012,.018,1)
        shine(u-.098,.856,.028,.06,.86)
    for v in [.404,.45,.712,.956]:worn((y-v)*H)
    finish(.59)
    begin('oar')
    fill(ramp(x,0,'a85827',.082,'eb9348',.104,'84401f',.124,'ffd789',.59,'ffcd71',.6,'7d321d',.617,'e88a24',.63,'9e481a',.655,'d17232',.786,'f6ac4b',.8,'ffde84',.815,'d73b22',.86,'f44322',.87,'fff5c9',.9,'fff1b6',.91,'e53722',1,'ff5a31'))
    grain(X,Y,.63)
    for a in [.109,.39]:
        d=(x-a)*W
        draw(abs(d)-8,'722d26')
        draw(abs(d)-6,mix('b15d26','ffe7a3',.5+.41*sin(X*2.31-y*4)))
        for b in [-7,7]:line(d-b,.72,'ffd075')
    tint(14*sin(pi*y)-26*G(y,0,.112)+17*G(y,.876,.08))
    finish()
def blossom(u,v,r):
    a=(x-u)*W;b=(y-v)*H
    q=hypot(a,b)
    d=np.abs((arctan2(a,b)*4+pi/2)%pi-pi/2)
    petals=hypot((q-.64*r)*.77,d*.185*r)-.269*r
    draw(petals-1,'7d365b')
    draw(petals,'fff8e1')
    draw(q-r*.34,'d96120')
    draw(q-r*.259,'ffcc3c')
def stall():
    for k in ['awning','frill']:
        begin(k)
        n=7 if k=='awning' else 5
        t=(x*n)%1
        f=np.floor(x*n)
        fill(mix('8746ad','bc7de0',.43+.46*sin(pi*t)+.26*cos(f*pi)))
        tint(3*noise(W//3,H//5)+1.7*sin(X*3)+2.1*cos(Y*3)+5*dust-18*G(t,0,.082)+11*G(t,.11,.039))
        if k=='awning':
            d=rect(.5,.5,.904,.893,14)
            line(d,1.8,'804170')
            line(d,1.05,'ffcc68')
            line(d+4, .61,'fff2b6',.86*cl(.6+sin(1.43*(X+Y))))
            for u,v in [(.13,.13),(.87,.87),(.87,.13),(.13,.87)]:blossom(u,v,8)
            for side in [-1,1]:
                for i in range(3):
                    a=(x-.5)*W-side*(19+i*9);b=(y-.5)*H-i*i*1.64
                    draw(hypot(a,b*1.29)-3+i*.3,'ffdf88')
            blossom(.5,.5,18)
        else:
            d=(y-.38+.29*sin(t*pi))*H
            tint(-49*G(y,1,.3)-33*G(y,0,.11))
            line(d,2,'853249');line(d,1.29,'ffcd5f')
        finish(.78)
    begin('flags')
    fill('d04735')
    for i,c in enumerate(['ff5339','2998b6','88ca43','ffcf31','ff79a3']):
        fill(c,((x*5).astype(int)==i).astype(float))
    tint(-51*G(y,1,.15)+12*sin(x*10*pi))
    for i in range(5):blossom((i+.5)/5,.67,5.16)
    finish()
    begin('crate')
    fill(mix('813c20','ce7832',y))
    grain(X,Y,.65)
    for v in [.32,.62]:
        line((y-v)*H,1.35,'5f2e21')
        line((y-v)*H+2,.64,'f2b44f')
    for u in [.084,.916]:
        line((x-u)*W,8,'612620',.7)
        line((x-u)*W,6.1,mix('bc632d','ffbf60',y))
        for v in [.151,.844]:nail(u,v,2)
    line((y-.951)*H,3.7,'ffc15a')
    draw(rect(.5,.49,.452,.43,3),'fcdb84')
    blossom(.5,.49,11)
    finish()
    begin('apple')
    fill(mix(ramp(y,0,'842533',.49,'f22b15',.81,'ff7a34',1,'b2371a'),ramp(y,0,'4d5423',.42,'83ad27',.78,'cce739',1,'528728'),smooth(.47,.53,x)))
    for u in [.132,.677]:
        tint(6*sin(x*8*pi)+3*cos(x*16*pi))
        shine(u,.698,.024,.081,1)
        shine(u+.051,.755,.018,.039,.91)
    finish()
    begin('leaves')
    a=((x*2)%1-.5)*W/2;b=(y-.5)*H
    q=hypot(a,b)
    fill(mix('e2441c','acce36',smooth(.487,.513,x)))
    tint(-54*G(q,0,7)+11*sin(q*.537)+11*G(q,14,5))
    for sign in [-1,1]:
        u=sign*a-7;v=b-(3 if sign<0 else 6)
        d=hypot(u*.51,(v-u*.48))-3.06
        draw(d-1,'725323')
        draw(d,mix('356326','9cc337',.5+v*.15))
        line(v-u*.49,.67,'ffe175',cl(1-d))
    draw(hypot(a,b)-2.5,'61221a')
    dot(.25,.525,1.22,'ffb748');dot(.75,.525,1.22,'ffb748')
    finish()
    begin('straw')
    fill(mix('ab5a25','f9b346',.52+.19*chalk))
    grain(X,Y)
    d=rect(.5,.5,.87,.86,2)
    tint(-67*G(hypot(x-.5,y-.5),0,.332))
    line(d,1,'8a3920');line(d+1.5,.67,'f3a54e');line(d-2,1,'ffdb85')
    finish()
def make():
    global atlas
    atlas=np.zeros((1024,1024,3))
    timber();hulls();cabins();sundries();stall()
    return atlas.clip(0,255).astype(np.uint8)
if __name__=='__main__':
    from PIL import Image
    Image.fromarray(make()[::-1]).save('tmp/paint.png')
