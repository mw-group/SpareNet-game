"""Texture bake. Project the two brush paintings of the turnaround on the pattern,
then paint into the atlas in object space. Values here are perceptual grays."""
import numpy as np
from collections import defaultdict
def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3.-2.*t)
def luma(img,x,y):
    x=np.clip(x,0,img.shape[1]-1.01)
    y=np.clip(y,0,img.shape[0]-1.01)
    i=x.astype(int);j=y.astype(int)
    f=x-i;g=y-j
    return (1-g)*((1-f)*img[j,i]+f*img[j,i+1])+g*((1-f)*img[j+1,i]+f*img[j+1,i+1])
def alpha(a,b,x):return a+(b-a)*x
def pixels(p,limit):
    a,b,c=p-.5
    T=np.stack([a-c,b-c],1)
    lo=np.maximum(0,np.ceil(p.min(0)-.5).astype(int));hi=np.minimum(limit-1,np.floor(p.max(0)-.5).astype(int))
    yy,xx=np.mgrid[lo[1]:hi[1]+1,lo[0]:hi[0]+1].reshape(2,-1)
    ab=np.linalg.inv(T)@(np.stack((xx,yy))-c[:,None])
    w=np.array([*ab,1-ab.sum(0)])
    ok=(w>=-1e-7).all(0)
    return xx[ok],yy[ok],w[:,ok].T
def paint_pin(p,side):
    y,z,u,h=p.T
    # Two old ash pins. The wire saddle and the scuffed ends are painted, including its return around the back.
    x=y/40 if side else u
    fib=x+.08*np.sin(z*.034+h*4)+.03*np.cos(.069*z-x*3)
    dark=54 if side else 69
    c=dark+17*np.sin(fib*7+2*h)+6*np.sin(fib*36+.071*z)+10*np.sin(fib*16+.03*z)+9*np.cos(z*.12+4*u)
    c+=22*np.sin(2*x+z*.002)+6*np.sin(z*.38+fib*55)
    if side:
        c+=18*(u<0)+24*smooth(26,45,abs(y))
        r=np.hypot(y,z-49)
        c=alpha(c,11,smooth(23,18,r))
        c=alpha(c,123-y*2+z*.5,smooth(16,14,r))
        c=alpha(c,20,smooth(12,9,r))
        dist=abs(abs(y)-.66*(48-z)-11)
        c=alpha(c,15,smooth(5,1,dist)*smooth(53,43,z))
        c+=89*smooth(5,1,abs(dist-2))*smooth(50,40,z)
    else:
        c+=23*(y<0)+23*(u<-.62)-33*(u>.71)
        c-=61*smooth(.105,.046,abs(u+.61+.06*np.cos(z*.042)))*smooth(93,140,z)
        c+=46*np.exp(-((u+.22+np.sin(z*.065)*.12)/.17)**2)*smooth(168,98,z)
        c-=38*smooth(.16,.07,abs(u-.38+.12*np.sin(z*.035)))*smooth(138,71,z)
        c=alpha(c,24,smooth(26,17,abs(y)))
        c+=26*smooth(155,178,z)
        # thin, worn, uneven planed outer arris
        c+=107*smooth(.46,.81,-u)*(.76+np.sin(z*.103+h)*.20)
        c-=40*smooth(.51,.78,u)
        c+=14*smooth(.80,.91,u)
        knot=np.hypot(u-.08,(z-107-h*37)*.019)
        c-=28*smooth(.15,.03,abs(knot-.28))
        c+=39*smooth(.17,.04,abs(knot-.43))
        c+=86*smooth(167,177,z)
        c=alpha(c,22,smooth(6,1,abs(z-49+3*u))*.78)
        c+=85*smooth(4,1,abs(z-52+3*u))
        c=alpha(c,10,smooth(10,6,abs(z-13-2*u)))
        c+=123*smooth(4,1,abs(z-16-2*u))
        c=alpha(c,202+30*u,smooth(178,181,z))
    # Brushed woodgrain. Keep the dark sprung wire, mute the bright planes.
    fibre=18*np.sin(fib*24-.024*z+1.8*h)+10*np.cos(fib*11+.05*z)
    c+=fibre*smooth(63,70,z)*smooth(180,163,z)
    return np.clip(c*.87+18,24,210)
def pulls(g,u,y,tooth,strokes):
    # Each loaded pull tapers to a split, dry end. Widths are radii in
    # the paper drawing. The taper and value are independent at either end.
    for x0,y0,x1,y1,r0,r1,dye in strokes:
        R=max(r0,r1)+4
        i=np.flatnonzero((u>min(x0,x1)-R)&(u<max(x0,x1)+R)&(y>min(y0,y1)-R)&(y<max(y0,y1)+R))
        if not len(i):continue
        dx=x1-x0;dy=y1-y0
        length=np.hypot(dx,dy)
        a=u[i]-x0;b=y[i]-y0
        q=(a*dx+b*dy)/length
        h=(a*dy-b*dx)/length
        n=tooth[i]
        t=np.clip(q/length,0,1)
        rad=alpha(r0,r1,t)
        rough=.5*np.sin(h*1.8+t*4)+.22*np.sin(h*.83-t)+.45*n
        f=np.hypot(h+rough*.7,q-t*length)
        load=smooth(1.26,.39,f/(rad+.1))
        load*=np.clip(1+(.16+.41*t)*rough-.5*t,.05,1)
        g[i]+=load*dye

def finish(g,X,Z,u,y,back,noise):
    side=abs(u)
    n=noise*.095
    # Long centre book fold, strongest where it crosses another press.
    A=(1-back*2)*u-2*np.sin(y*.023)-1.2*np.sin(y*.046+1.7)+.65*n
    t=smooth(224,321,y)*smooth(641,620,y)
    cast=17+6*np.sin((y-26)*.054)+4*np.sin(y*.019)
    g-=t*smooth(-1,2,A)*smooth(72,0,A)*cast
    g+=t*smooth(16,0,abs(A+3))*4.5
    # Faces of linen: one old press laid over the next. Broken cross-fold
    # shadows lose ink and lift in different places across the width.
    for j,(yy,w,op) in enumerate([(284,31,13),(396,47,16),(507,24,14),(742,34,17),(867,44,16)]):
        d=y-yy-n*.6+1.7*np.sin(.03*u+j+back)
        if j==2:d-=np.maximum(0,side-100)*.04
        i=smooth(-2,2,d)*smooth(w,1,d)
        strength=.83+.29*np.sin(.029*u+j+2*back)+n*.15
        if j==2:strength*=1+smooth(97,112,side)*.73
        g-=i*strength*op
        g+=smooth(8,1,abs(d+3))*strength*4
    # Do not take strokes from one pattern piece across the air gap to another.
    chest=(side<99)&(y>156)&(y<702)
    sleeves=(side>=99)&(y>284)&(y<540)
    legs=(y>=699)&(y<1008)
    def subset(mask,coord,strokes):
        i=np.where(mask)[0]
        local=g[i]
        pulls(local,coord[i],y[i],n[i],strokes)
        g[i]=local
    subset((y>=156)&(y<307),u,[
        (-103,163,-71,269,7,2,-23),(-97,169,-62,228,4,1,-25),
        (-108,162,-117,256,4,12,-25),(-92,167,-84,228,3,1,15),
        (104,161,72,255,10,2,-21),(100,163,41,228,4,1,-27),
        (104,167,88,243,4,1,-22),(106,162,123,275,5,17,-23),
        (114,166,129,228,4,1,-19)])
    subset(chest,u,[
        (-88,278,-47,383,10,2,-27),(-80,299,-58,338,4,1,11),
        (89,264,74,356,9,4,-19),(88,265,50,353,5,1,-17),
        (-85,403,-83,518,11,3,-18),(79,479,30,540,5,1,-14),
        (85,489,6,575,10,2,-18),(22,558,-48,625,1,8,9),
        (-90,524,-54,571,8,1,-19),(89,531,78,592,10,4,-18)]
        if not back else [
        (86,264,38,370,13,1,-27),(85,279,77,362,7,2,-19),
        (-87,288,-52,333,8,1,-13),(-81,347,-86,469,9,4,-19),
        (84,402,4,502,8,2,-22),(69,406,19,468,3,1,10),
        (89,475,57,525,5,1,-17),(-84,578,-40,644,6,0,-13)])
    subset(sleeves,side,[(109,296,119,377,4,3,-26),(111,395,126,469,9,1,-19),
            (141,393,120,446,4,1,-21),(152,473,117,527,7,1,-22),(148,461,129,490,2,1,12)])
    subset(legs,u,[
        (-21,700,-15,832,9,3,-15),(-82,737,-62,808,9,1,-12),
        (-16,780,-72,865,5,2,-18),(-82,875,-77,941,10,4,-18),
        (-84,946,-33,996,5,1,-17),(21,704,40,781,5,1,-13),
        (77,708,79,842,12,4,-23),(86,868,49,936,12,2,-20),
        (81,892,67,988,6,1,-17),(23,913,34,987,7,2,-16)])
    if not back:
        # Underside of the collar and soft, single ink button on the opening.
        subset(chest,u,[(-22,164,-31,205,3,1,-31),(-28,204,-20,180,3,0,-26),
               (20,186,31,205,5,1,-32),(24,196,6,219,3,0,-14),
               (14,178,0,219,2,1,-27),(-2,218,-3,257,1,1,-21)])
        g-=smooth(4.5,2,np.hypot(u-1+.17*n,(y-237)*.90))*40
        # Three fine grey flyaways swept into the folded edge, no extra geometry.
        subset(y<94,u,[(-32,80,-24,90,1.8,.2,-37),(-38,83,-32,92,1.2,.2,-26),
            (31,78,28,86,2,.2,-36),(33,81,34,90,1,.2,-29)])
    else:
        subset(y<144,u,[(39,86,9,100,2,1,-19),(35,84,22,87,2,0,-19),
            (-38,87,-8,102,3,1,-21),(-41,91,-19,109,1.5,.2,-16)])
    # A pressed return above the gauze follows the drawing of each cuff.
    d=y-n*.42-np.interp(side,[101,115,138,166],[520,536,555,574])
    cuff=smooth(99,107,side)*smooth(489,504,y)*smooth(579,570,y)
    g+=cuff*(smooth(5,1,abs(d+4))*11-smooth(5,1,abs(d+10))*11)
    # Tongues of darker wash at the pressed hems, and the darned sock toes.
    hem=np.interp(u,[-96,-58,0,47,92],[660,650,638,622,604] if not back else [678,670,656,639,623])
    d=y-hem-.5*n
    g-=smooth(6,.8,abs(d-2.8))*smooth(95,84,side)*(16+4*n)
    g+=smooth(6,1,abs(d+5))*smooth(95,84,side)*7
    g-=smooth(991,1006,y)*smooth(1023,1006,y)*(19+n*3)
    foot=y>=1006
    # Sock heel and toe seen flat, two rubbed out crescents.
    subset(foot,side,[(37,1014,54,1041,7,1,-20),(53,1013,88,1036,3,1,-16),
                      (104,1042,98,1056,2,1,-19),(93,1040,99,1053,3,1,11)])
    g-=smooth(100,124,side)*smooth(1025,1051,y)*(19+n*3)
    # Uneven shadow along the inner edge of both trouser legs.
    g-=legs*smooth(35,4,side)*(15+9*np.sin(y*.047))
    return g

def ground(X,Z,F,back,noise):
    # The straight presses across the shirt and sleeves belong to one sheet.
    x,y=F.T
    u=1113-x if back else x-335
    side=abs(u)
    sleeve=(side>=100)&(y>=277)&(y<663)
    py=np.where(sleeve&(y<535),np.interp(y,[277,334,395,507,535],[277,346,415,512,535]),y)
    if back:
        py=np.where((side<100)&(y>277)&(y<671),np.interp(y,[277,396,507,619,671],[277,437,568,624,671]),py)
    # The paper around each thumb leaves a small window of light even at a
    # distance. Slightly lengthen the thumb and bring in the outer fingertips.
    thumb=sleeve*smooth(122,114,side)*smooth(574,609,y)
    py-=5.2*thumb*smooth(634,614,y)
    tuck=smooth(144,163,side)*sleeve*smooth(568,612,y)
    ink=luma(src,x+np.sign(u)*(1-2*back)*1.5*tuck,py)
    # Widen the dry middle strokes and leave a lighter paper tooth.
    g=np.interp(ink,[0,55,85,105,123,142,159,176,193,212,255],
                    [50,66,85,99,115,134,156,180,203,218,225])
    head=(y<=159)&(side<29+(159-y)*.53)
    if not back:
        # A second, larger portrait registration keeps lashes & lip at atlas scale.
        take=np.where(head)[0]
        xx=625+u[take]/.108;yy=942+(y[take]-158)/.119
        h=luma(fold,xx,yy)
        face=np.interp(h,[0,70,90,120,156,180,200,225,255],[33,40,63,108,158,192,211,225,230])
        lashes=smooth(32,12,abs(yy-460))*smooth(263,200,abs(xx-625))
        lip=smooth(27,8,abs(yy-696))*smooth(130,96,abs(xx-625))
        face-=(lashes*38+lip*23)*smooth(148,98,h)
        g[take]=alpha(g[take],face,smooth(159,153,y[take]))
    # The shadow inside the gauze is the one reservoir of full black on the sheet.
    take=np.where(sleeve&(y>525))[0]
    f=ink[take]
    g[take]=alpha(g[take],np.interp(f,[0,48,70,86,105,116,127,134,148,175,204,255],
                         [10,15,22,28,38,53,85,130,162,191,211,222]),smooth(525,535,y[take]))
    # Pull the first wash in the direction of the pin jaws.
    at=abs(X)
    pegx=np.where(X<0, .165,.172)+np.where(X<0,.249,.345)*(Z-2.30)
    grip=smooth(2.17,2.27,Z)*smooth(.059,.013,abs(at-pegx))
    g-=grip*42
    # Pool a broken band of shadow under the hem. The two sides of the shirt
    # have independent registers so the wash turns over the edges.
    hem=np.interp(u,[-96,-58,0,47,92],[660,650,638,622,604] if not back else [678,670,656,639,623])
    g-=smooth(33,2,abs(py-hem-5))*smooth(106,85,side)*24
    # Casts from the two long sleeves. Interrupted presses drift slightly with the grain.
    edge=smooth(54,94,side)*smooth(105,92,side)*smooth(264,306,y)*smooth(680,620,y)
    g-=edge*(16+9*np.sin(y*.047)+4*np.sin(u*.91))
    g-=smooth(125,105,side)*sleeve*12
    g+=noise*.48
    # Lift any sliver of the print crossing the turned cuff; the fingers are
    # seen through the fabric on either face, not drawn around the selvedge.
    i=np.flatnonzero(sleeve&(y>536))
    clean=1-smooth(105.5,110,side[i])*smooth(165,161,side[i])
    # Thin wash of flax fibre over the broad palm.
    veil=smooth(99,23,g[i])*smooth(541,573,y[i])*smooth(605,587,y[i])
    g[i]+=veil*(8+5*np.cos(side[i]*.35+.041*y[i])+noise[i]*.55)
    g[i]=alpha(g[i],179+noise[i],clean)
    g=finish(g,X,Z,u,y,back,noise)
    return np.clip(g,13,225)
def brush(x,y):
    return (np.sin(331*x-56*y)+np.sin(237*x+33*y)+np.cos(147*x-17*y)+np.sin(598*x+63*y)+np.sin(811*x+267*y))*2.7
def trim(m,X,Z,back,edge):
    # distance to chosen edge segments only; contrast tapers into each stroke end
    light=np.zeros_like(X)
    for (a,b),style in m.rim.items():
        if back and style not in ('top','arm'):continue
        x,y=m.P[a,[0,2]]
        u,v=m.P[b,[0,2]]
        take=np.where((X>min(x,u)-.031)&(X<max(x,u)+.031)&(Z>min(y,v)-.031)&(Z<max(y,v)+.031))[0]
        if not len(take):continue
        dx=u-x;dy=v-y
        xx=X[take];zz=Z[take]
        t=np.clip(((xx-x)*dx+(zz-y)*dy)/(dx*dx+dy*dy),0.,1.)
        d=np.hypot(xx-x-dx*t,zz-y-dy*t)
        # long dry pulls progressively losing their load
        r=zz*69+xx*21+2.1*back
        if style in ('head','top'):r=xx*78+zz*32+2.1*back
        damp={'head':.76,'top':.56,'arm':.63,'foot':.37,'hip':.31,'shin':.60}[style]
        pressure=damp+.35*np.sin(r*.216)+.35*np.cos(r*.544)+.18*np.sin(r*.876)
        if (x<0) != bool(back):pressure+=.19
        if style=='shin' and abs(dx)>abs(dy):pressure*=.35
        if style=='arm':
            pressure*=smooth(1.99,2.12,zz) if back else .64+.28*smooth(1.7,2.1,zz)
        if style=='head':pressure*=.61
        if style in ('hip','shin','foot'):pressure*=.66
        if style=='hip':pressure*=smooth(.002,-.005,np.sign(xx)*(xx-x-dx*t))
        if style=='top':pressure*=(.96-.54*smooth(.05,.0,abs(abs(xx)-.166)))*(.82 if back else 1.0)
        n=brush(xx,zz)*.014
        tooth=n+.075*np.sin(zz*539+xx*442)+.107*np.sin(1578*d-zz*95)
        width=.0158*np.clip(.83*pressure+.08+tooth,.15,1.28)
        load=smooth(.035,.91,pressure+tooth)*smooth(width+.003,width-.011,d+.004*tooth)
        load*=np.clip(1.09-.32*d/.015+tooth*.56,.32,1.)
        light[take]=np.maximum(light[take],load)
    return light
def bake(m,img,portrait,scale=3):
    global src,fold
    fold=portrait.astype(float)
    src=img.astype(float)
    N=512*scale
    out=np.zeros((N,N),float);mask=np.zeros_like(out,bool)
    batches=defaultdict(list)
    for idx,t,k,a in m.faces:
        x,y,w=pixels(t*scale,N)
        if not len(x):continue
        if k in ('front','back'):att=w@np.array([m.A[i] for i in idx])
        elif k=='edge':
            A=w@np.array([m.A[i//2*2] for i in idx]);B=w@np.array([m.A[i//2*2+1] for i in idx])
            att=np.column_stack((A,B,(w@np.array(a))[:,1]))
        else:att=w@np.array(a)
        batches[k].append(np.column_stack((x,y,w@m.P[idx],att)))
    for k,batch in batches.items():
        pts=np.vstack(batch)
        x,y,X,Y,Z=pts[:,:5].T
        a=pts[:,5:]
        if k in ('front','back'):
            b=int(k=='back')
            c=ground(X,Z,a,b,brush(X,Z))
            rim=trim(m,X,Z,b,False)
            c=alpha(c,249+4*np.sin(X*733+Z*241),rim)
        elif k=='edge':
            r=a[:,4]
            noise=brush(X,Z)
            C=[]
            for j in [0,1]:
                c=ground(X,Z,a[:,2*j:2*j+2],j,noise)
                C.append(alpha(c,241,trim(m,X,Z,j,True)*.65))
            c=alpha(C[0],C[1],smooth(.05,.95,r))
            c*=1-(.23+.05*np.sin(Z*39))*np.sin(np.pi*r)
            c+=6*np.sin(r*26+Z*22+X*54)
        else:c=paint_pin(a,k=='woodside')
        x=x.astype(int);y=y.astype(int)
        mask[y,x]=True;out[y,x]=c
    def reduce(q):return q.reshape(512,scale,512,scale).mean((1,3))
    cover=reduce(mask);out=reduce(out)/np.maximum(cover,.0001)
    # Dilate into the gutters after supersampling, including the end-grain of the pegs
    cover=cover>0
    for _ in range(12):
        old=cover.copy()
        for a,b in [(0,1),(1,0),(0,-1),(-1,0),(1,-1),(1,1),(-1,-1),(-1,1)]:
            r=np.roll(old,(a,b),(0,1))&~cover
            out[r]=np.roll(out,(a,b),(0,1))[r];cover[r]=True
    out[~cover]=85
    return np.clip(out,0,255).round().astype('uint8')
