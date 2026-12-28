"""Palette, markings and projected gouache for the UV bake. Values here are in perceptual sRGB."""
import numpy as np
from numpy import abs,exp,sin,cos,sqrt,pi,maximum,minimum
art=None
def mask(a,b,x):
    u=np.clip((x-a)/(b-a),0,1)
    return u*u*(3-2*u)
def bell(t,width=1): return exp(-(t/width)**2)
def vec(a):return a[:,None]
def mix(a,b,m):return a*(1-vec(m))+b*vec(m)
def sample(u,v):
    u=np.clip(u-.5,0,1534)
    v=np.clip(v-.5,0,1022)
    i=u.astype(int);j=v.astype(int)
    return mix(mix(art[j,i],art[j,i+1],u-i),mix(art[j+1,i],art[j+1,i+1],u-i),v-j)
def grain(u,v):
    def h(i,j):
        return np.remainder(sin(i*89.77+j*57.19)*4011,1)-.5
    i=np.floor(u);j=np.floor(v)
    a=u-i;b=v-j
    return (h(i,j)*(1-a)+h(i+1,j)*a)*(1-b)+(h(i,j+1)*(1-a)+h(i+1,j+1)*a)*b
def render(part,x,y,z,nx,ny,nz,ao,u,v):
    r=1/sqrt(nx*nx+ny*ny+nz*nz+.00001)
    nx=nx*r;ny=ny*r;nz=nz*r
    light=.87*nz-.38*ny-.21*nx
    bounce=bell(light+.49,.35)
    ax=abs(x)
    a=np.arctan2(x,-y)
    furangle=a*210+sin(z*.041+a*7)*3+sin(z*.027+a*5)*4+sin(a*2.1)*z*.19
    tufts=grain(furangle*.38,z*.058)*16+grain(furangle*.17,z*.026)*12+grain(furangle*.8,z*.27)*8
    cloth=grain(x*.7+y*.6,z*.86)*14+grain(x*.29-y*.35,z*.38)*5
    key=vec(light)
    fill=vec(bounce)
    fur=np.array([156,89,58])+key*[44,37,29]+fill*[5,1,5]+vec(tufts)
    gold=np.array([255,177,42])+key*[26,57,34]+fill*[0,-12,2]+vec(cloth)
    C=fur.copy()
    occ=ao*.65
    if part=='face':
        # Colour changes and directional streaks under the sides of the head
        C+=vec(bell(z-710,100))*[12,6,2]+vec(bell(z-590,36))*[-14,-10,-7]
        C+=vec(mask(100,207,y)*bell(z-813,121))*[12,5,2]
        # front projection calibrated between the nose break and the chin
        p=298+x/1.39
        q=491-(z-552)/1.38
        m=mask(66,136,-y)*mask(238,185,ax)*mask(576,609,z)

        m*=mask(955,896,z)*mask(223,239,q)
        m*=1-mask(313,275,q)*mask(82,67,ax)
        m*=1-mask(308,289,q)*mask(145,164,ax)
        m*=1-mask(141,176,ax)*mask(300,269,q)
        m*=1-mask(300,270,q)*mask(130,174,ax)
        upper=mask(420,466,q)
        m*=mask(200-65*upper,173-72*upper,ax)+mask(350,365,q)*mask(421,398,q)*mask(166,202,ax)
        m=np.clip(m,0,1)
        src=sample(p,q)
        m*=1-mask(152,190,src[:,0])*mask(298,279,q)
        m*=1-mask(85,140,src[:,1])*mask(253,211,q)
        # feather the fur bordering the inner ends of the eyebrows
        m*=1-mask(95,62,ax)*mask(235,263,q)*mask(277,264,q)*mask(62,93,src[:,1])
        m*=1-mask(140,175,src[:,1])*mask(274,261,q)
        m*=1-mask(312,280,q)*mask(140,187,src[:,2])
        # exaggerate the warm muzzle and reflected amber in the eyes at game scale
        src+=vec(mask(110,211,src[:,1]))*[6,12,17]
        src+=vec(mask(185,57,src[:,1])*mask(69,157,src[:,0]))*[4,4,1]
        src+=key*[6,5,4]
        C=mix(C,src,m)
        occ*=1-.66*m
        # Larger painted tufts on the crown and nape
        dark=mask(107,185,y)*mask(258,164,ax)*mask(568,637,z)*mask(814,747,z)
        back=sample(1264+x*.66,355-(z-750)*.72)

        C=mix(C,back+key*[13,9,6],dark*.43)
        C+=vec(mask(85,154,y)*bell(z-696,72))*[8,4,2]
    if part=='ear':
        d=sqrt((ax-268)**2+(y+79)**2+((z-842)*.93)**2)
        C=mix(C,np.array([241,132,107])+key*[29,36,30]+vec(cloth)+vec(mask(33,13,d))*[-25,-32,-26],mask(39,31,d)*mask(-31,-58,y))
        C-=vec(mask(-51,-73,y)*mask(43,29,d)*mask(832,873,z))*[56,41,30]
    if part in ('ruff','curl'):
        flow=u*13+sin(v*5)*.56
        ridges=6*sin(flow*2*pi)+4*sin(flow*23)+12*cos(u*6*pi+sin(v*5)*.51)
        C+=vec(mask(0,.45,v))*(np.array([17,10,6])+vec(ridges))
    if part=='bib':
        # chest, lower cream belly
        C=mix(C,np.array([252,195,137])+key*[46,44,39]+vec(tufts),mask(96,54,ax)*mask(0,-102,y)*mask(131,149,z))
        # continuous apron tie around the body
        h=z-(311+12*sin(a)**2)
        C-=vec(31*bell(h+12,11))
        S=gold+vec(20*bell(h-7,3)-16*bell(h+9,3))
        C=mix(C,S,mask(15,10,abs(h)))
        # use the turnaround as a flat pattern over the belly. Fit the hem to the curved surface.
        p=292+x/1.31
        q=568+(427-z)/1.17
        lim=np.interp(q,[475,534,566,599,622,640,665,730,787,804,818],
                       [97,99,101,110,117,135,143,154,158,150,105])
        near=mask(lim+10,lim-1,abs(p-292))*mask(-48,-121,y)*mask(820,806,q)*mask(512,544,q)
        # bib straps under the neckerchief
        stripe=abs(ax-94-.22*(z-425))
        C=mix(C,gold+vec(10*bell(stripe-11,2)),mask(-69,-109,y)*mask(416,426,z)*mask(18,13,stripe))
        tex=sample(p,q)
        tex+=vec(mask(111,208,tex[:,1]))*[4,10,15]
        tex+=vec(mask(116,176,tex[:,1]))*key*[9,14,11]
        # Use the unobstructed half of the bib under the tied end.
        twice=sample(584-p,q)
        twice+=vec(mask(111,208,twice[:,1]))*[4,10,15]
        twice+=vec(mask(116,176,twice[:,1]))*key*[9,14,11]
        tex=mix(tex,twice,mask(294,319,p)*mask(628,597,q))
        near*=1-mask(615,632,q)*mask(682,658,q)*mask(174,146,tex[:,0])
        near*=1-mask(112,134,abs(p-292))*mask(80,157,tex[:,2])
        near*=1-mask(100,110,abs(p-292))*mask(600,618,q)*mask(675,654,q)
        # Carry the waistband into the folded side of the bib.
        near*=1-mask(92,127,abs(p-292))*mask(24,12,abs(h))
        C=mix(C,tex,near)
        C=mix(C,S+vec(8*bell(h-2,3)),mask(136,158,ax)*mask(15,10,abs(h))*mask(0,-65,y))
        # back loops on the straps. Keep the tail root free.
        C=mix(C,gold+vec(10*bell(stripe-10,2)),mask(53,93,y)*mask(291,325,z)*mask(18,14,abs(ax-82-.14*(z-430))))
        p=1259+x/1.21
        q=634+(311-z)/1.05+maximum(291-z,0)*1.05
        tex=sample(p,q)
        m=mask(115,160,y)*mask(135,104,ax)*mask(586,600,q)*mask(748,730,q)
        m*=mask(115,173,tex[:,0])+.28*mask(158,113,tex[:,0])
        C=mix(C,tex+vec(mask(116,176,tex[:,1]))*[6,10,6],m)
    if part in ('scarf','tie','knot'):
        C=gold+np.array([0,-15,-11])
        if part=='scarf':
            fold=z-524-8*sin(a*2)+18*maximum(cos(a),0)**5
            C+=vec(21*bell(fold-12,11)+18*bell(fold+17,11)-56*bell(fold,6)-16*bell(fold+28,5))
            C+=vec(13*bell(fold+10+8*sin(a*3),4)-21*bell(fold-15+8*sin(a*3),5)*bell(sin(a),.55))
            C-=vec(34*bell(x-20,64)*mask(-110,-152,y))
        if part=='knot':
            fold=x-.26*(z-497)-14
            C+=vec(25*bell(fold,13)-58*bell(abs(fold)-22,4)-22*bell(fold+12,4)*mask(509,525,z))
            cur=z-514-.19*x
            C-=vec(mask(-193,-173,y)*(39*bell(cur,6)+22*bell(cur+26,6)))
            C-=vec(46*bell(y+192,8)*mask(17,35,abs(fold)))
        if part=='tie':
            fold=.78*(z-460)+.64*(x-76)
            C+=vec(18*bell(fold+17,9)-52*bell(fold,6)*mask(145,84,x)+11*bell(fold-11,7))
            C-=vec(33*mask(85,47,x)+24*bell(fold-24,5)*mask(151,95,x))
    if part=='tail':
        C+=vec(mask(272,434,y))*[6,2,0]+vec(bell(z-77,34)*mask(0,-.7,nz))*[15,13,5]
    if part in ('arm','foot','digit','sole'):
        foot=part in ('foot','sole')
        tip=mask(86,59,z) if foot else mask(288,200,z)
        C=mix(fur,np.array([106,56,42])+key*[45,37,30]+vec(tufts),tip)
        if not foot:
            C+=vec(mask(301,209,z)*mask(135,205,z))*[14,8,6]
            C+=vec(bell(z-168,13)*mask(0,1,-ny))*[17,12,6]
            C+=vec(bell(z-223,18)*mask(0,1,-ny))*[12,8,5]
        if foot:
            seam=abs(abs(ax-116+.085*y)-30)
            C-=vec(46*bell(seam,6)*mask(-69,-151,y)*mask(76,46,z))
            C+=vec(12*bell(z-43,14))
    if part=='seat':
        C-=vec(15*mask(0,1,v))
    if part in ('bonnet','brim','pom','gather'):
        if part=='brim':
            C=gold+vec(10*bell(v-.22,.08)-33*bell(v-.12,.055)-23*bell(v-.84,.06)+13*bell(v-.74,.065))
            C+=vec(19*bell(v-.26,.058)*mask(-.35,.4,sin(u*pi*156)))
        if part=='bonnet':
            turn=pi*u
            folds=(.5+.5*cos(turn*8))**8
            C=np.array([249,236,214])+vec(cloth)+key*[30,38,48]
            C+=vec((-34*folds+11*sin(turn*8+.7))*mask(.99,.68,v)+9*bell(v-.51,.22))
            C-=vec(bell(v-.025,.14))*[21,34,45]
            C-=vec(mask(.72,1,v))*[46,50,45]
            C-=vec(17*folds*mask(.92,.75,v)*mask(.17,.51,v))
            C+=vec(mask(.8,.2,nz))*[-5,0,12]
        if part=='pom':
            grains=14*sin(x*.36+y*.13)*cos(z*.47-y*.15)+14*sin(y*.41+z*.13)*cos(x*.19+z*.22)
            grains+=grain(x*.19+y*.13,z*.24)*43
            C=gold+vec(grains)
        if part=='gather':
            C=np.array([205,187,169])+vec(cloth)+key*[28,31,38]-vec(40*v)
    return C*(1-vec(occ)*[.86,1.,1.07])
