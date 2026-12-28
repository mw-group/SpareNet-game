"""Dye, brushed nap, crewel embroidery and baked lighting. Working RGB in sRGB 0..255.
The atlas is designed in cloth pattern coordinates with the origin at lower left."""
from math import pi
import numpy as np
import bpy
from tailoring import SIDE,CORNER,extended,CROWN
clip=lambda v: np.clip(v,0.,1.)
def step(a,b,x):
    t=clip((x-a)/(b-a))
    return t*t*(3.-2.*t)
def bell(x):
    return np.exp(-x*x)
def mix(a,b,t):
    return a+(np.asarray(b)-a)*np.asarray(t)[...,None]
def ink(a,b,t):
    return mix(a,b,clip(t))
def sd(x,y,p,q):
    a,b=q[0]-p[0],q[1]-p[1]
    u=clip(((x-p[0])*a+(y-p[1])*b)/(a*a+b*b))
    return np.hypot(x-p[0]-u*a,y-p[1]-u*b),u
def curve(x,y,pts):
    d=10000.
    for a,b in zip(pts,pts[1:]):
        d=np.minimum(d,sd(x,y,a,b)[0])
    return d
rng=np.random.default_rng(47)
lattice=rng.normal(0.,1.,(1024,1024)).astype('f')
def noise(x,y,seed=0):
    x=x+seed*17.123
    y=y+seed*93.673
    i=np.floor(x).astype(int)
    j=np.floor(y).astype(int)
    a=step(0,1,x-i)
    b=step(0,1,y-j)
    return (1-b)*((1-a)*lattice[i%1024,j%1024]+a*lattice[(i+1)%1024,j%1024])+b*((1-a)*lattice[i%1024,(j+1)%1024]+a*lattice[(i+1)%1024,(j+1)%1024])
# The shadow hues drift cooler as the wool turns away from the lamp.
dyes={
 'blue':[(8,16,36),(15,42,65),(31,75,108),(51,109,146),(75,144,179),(147,205,220),(237,246,219)],
 'green':[(5,20,27),(8,48,42),(20,83,64),(42,124,86),(70,157,102),(147,205,142),(235,244,187)],
 'sand':[(55,26,28),(103,55,39),(156,97,58),(193,139,86),(222,174,115),(249,214,161),(255,244,199)],
 'wine':[(33,9,27),(78,13,36),(125,24,45),(167,39,52),(196,62,67),(233,136,111),(255,219,162)]}
def wool(c,l):
    return np.stack([np.interp(l,[0,.26,.5,.75,1,1.34,1.8],channel) for channel in zip(*dyes[c])],axis=-1)
def flecks(x,y):
    # Broken, slanted clumps catch the light, individual wool pills on top.
    a=x+.67*y
    b=y-.54*x
    lint=noise(a/1.29,b/.67,8)
    spec=12*np.maximum(0,noise(x/.86,y/.79,31)-1.35)**1.25
    return 4.7*lint+spec+noise(a/3.8,b/1.01,19)*2.6+noise(x*.85,y*.92,5)*3.7
def weave(rgb,x,y,l,detail=1):
    lint=flecks(x,y)
    lint+=1.5*noise(x/5.,y/4,23)+.97*noise(x/10,y/7,16)
    return rgb+(detail*lint*(.39+.61*clip(l*1.4)))[...,None]*[.97,1.,.93]
def silk(im,mask,highlight,brightness,shade=1):
    tone=mix(np.array([152,86,41]),[245,193,91],clip(highlight))
    tone=mix(tone,[255,240,170],clip(highlight-1))
    return ink(im,tone*np.asarray(shade)[...,None],mask*brightness)
def embroidery(im,r,theta,light,c):
    # Work in distance along the bias and distance out from the pocket.
    # A sun rising over the horizon with a paired olive sprig.
    a=np.abs(theta)*83
    y=(r-80.)*.937
    fibre=noise(a*.89,y*.84,71)
    h=a*0.
    m=a*0.
    def lay(alpha,val):
        nonlocal m,h
        h=np.where(alpha>m,val,h)
        m=np.maximum(m,alpha)
    # Double hem and the short coiled couching stitches that hold it.
    lay(step(1.48,.20,np.abs(y+6.1))*step(85,64,a),.72-.42*(y+6.1))
    lay(step(1.7,.23,np.abs(y+.05)-.26)*step(69,57,a),1.1+.32*y)
    # Sun disk, ring and fan.
    rr=np.hypot(a,y)
    disk=step(13.3,11.45,rr)*step(-.6,.8,y)
    lay(disk,.72+.62*step(12,0,rr)+.25*np.sin(a*2.2+.24*y)-.16*bell((rr-9.5)/1))
    lay(step(1.6,.25,np.abs(rr-13.1))*step(-.5,1.3,y),1.47+.22*(rr-13.1))
    for k in range(5):
        angle=pi/2-k*.313
        length=[38,29,33,26,27][k]
        cross=np.cos(angle)*y-np.sin(angle)*a
        along=np.cos(angle)*a+np.sin(angle)*y
        f=clip((along-17)/(length-17))
        w=(1.85-.13*k)*(1-f**1.38)+.35
        shape=step(w+.73,w-.65,np.abs(cross))*step(15,17,along)*step(length+.5,length-1.,along)
        lay(shape,.87+.46*f+.33*cross)
    # Curved laurel, paired lance-shaped leaves and a terminal bud
    stem=4.+.05*(a-24)+.0033*(a-24)**2
    lay(step(1.7,.15,np.abs(y-stem))*step(22,25,a)*step(65,58,a),.85+.35*(y-stem))
    for i in range(3):
        for hand in (-1,1):
            x0=27+i*9.5+(2 if hand<0 else 0)
            y0=4.+.05*(x0-24)+.0033*(x0-24)**2
            dx=10.+(1 if hand<0 else 0)
            dy=(10.5-i*.95 if hand>0 else -5.0)+i*.15
            f=clip(((a-x0)*dx+(y-y0)*dy)/(dx**2+dy**2))
            b=(a-x0)*(-dy)+(y-y0)*dx
            cross=b/np.hypot(dx,dy)-hand*.8*np.sin(f*pi)
            thick=(2.87 if hand>0 else 2.1)*clip(np.sin(f**.86*pi))**.91
            leaf=step(thick+.76,thick-.51,np.abs(cross))*step(0,.1,f)*step(1,.93,f)
            lay(leaf,.85+.47*np.tanh(cross*2)+.14*f)
    d,t=sd(a,y,(55,9),(65,17))
    lay(step(2.78,.65,d)*clip(np.sin(t*pi))**.49,1.1)
    lay(step(2.57,1.,np.hypot(a-22.1,y-24.5)),1.3)
    lay(step(2.85,1.,np.hypot(a-33.,y-11.5)),.9)
    # Cast a warm thread shadow and leave some of the underlying dye visible.
    m*=step(78,65,a)*step(126,122,r)
    shade=.71+.37*step(.05,.69,light)
    # Soft, dyed bind around the sun. Neighbour samples are taken on
    # the complete mask below, so each tip of gold has a darker edge.
    if c=='sand':
        shade+=.095
        h=h+.14
    return silk(im,m,h+.22*fibre,.92+.055*fibre,shade)
def field(c,x,y,pixel):
    # contact shadow of each rebounding rubber, including the overhanging nose
    s=1270.-x
    t=635.-y
    d=np.minimum(s,t)
    side=(x<250)&(t<170)
    corner=(s<210)&(t<210)
    near=np.minimum(np.abs(d),np.abs(d+51))
    crease=np.minimum(np.abs(d+16),np.abs(d+48))
    for mask,frames,coord in [(side,SIDE,[(x,-t)]),(corner,CORNER,[(s,-t),(t,-s)])]:
        if not np.any(mask): continue
        for index,target in [(2,near),(0,crease)]:
            D=10000.
            for a,b in coord:
                D=np.minimum(D,curve(a[mask],b[mask],extended(frames[index])))
            target[mask]=D
    # Brushwork in long shallow arcs, in table rather than UV space.
    u=x+.16*y
    v=y-.16*x+.00012*(x-550)**2
    clouds=noise(u/183,v/121,4)*.012+noise(u/73,v/56,12)*.008+noise(u/27,v/23,33)*.007
    nap=noise(u/59,v/11,6)*.006+noise(u/29,v/5,35)*.006
    lamp=bell((x/1250)**1.55+(y/685)**1.65)
    L=.46+.285*lamp+.171*bell(x/845)*bell(y/352)+clouds+nap
    # Long marks where the cloth has been groomed towards the foot rail.
    swirl=y-.000055*(x-420)**2+7*noise(x/240,y/149,28)
    L+=.008*noise(x/120,swirl/7,38)+.008*noise((x-y*.43)/62,(y+x*.15)/2.8,26)
    L+=.018*bell((swirl-106)/24)*bell((x-215)/385)
    L-=.018*bell((swirl-118)/17)*bell((x-321)/311)
    L+=.025*bell((swirl-228)/38)*bell((x-796)/340)
    L-=.085*bell(d/117)
    L-=.195*np.exp(-near/19.)+.131*np.exp(-crease/6.)
    L-=.145*(d<0)*step(0,16,-d)*step(35,12,near)
    # A brushed track beside the banks and a few soft scuffs under the ball.
    L+=.021*bell((d-34)/11)*(.6+.33*noise(x/55,y/48))
    L+=.013*bell((t-69-noise(x/135,y/98)*4)/6)*step(200,390,x)
    # Folded pocket edge. Angle zero points into the playfield.
    r1=np.hypot(x,701-y)
    r2=np.hypot(1292-x,657-y)
    rp=np.minimum(r1,r2)
    edge=np.minimum(r1-65,r2-67)
    L+=.158*bell((edge-2.6)/2.2)-.064*bell((edge-6.2)/1.6)+.032*bell((edge-9)/1.4)
    L-=.052*bell((edge-23)/31)
    L=np.where(edge<0,L-.055,L)
    im=weave(wool(c,L),x/2.79,y/2.79,L,.84)
    if pixel<2.:
        im+=((.68*step(161,91,rp)*flecks(x/1.21,y/1.21))*(.51+L*.6))[...,None]
    im+=np.stack([3.8*lamp+1.6*clouds,1.2*lamp,-1.3*lamp],axis=-1)
    mask=rp<128
    if mask.any():
        angle=np.where(r1<r2,np.arctan2(x,701-y),np.arctan2(1292-x,657-y)-pi/4.)
        if pixel<2.:
            inked=embroidery(im,rp,angle,L,c)
            bump=np.maximum(0,(inked-im).mean(axis=2))
            # Raking light across the embroidery.
            off=int(3.85/pixel)
            relief=sum(np.roll(bump,(di,dj),(0,1)) for di,dj in [(off,0),(-off,0),(0,off),(0,-off),(off,off),(-off,-off)])/6.
            im=inked*(1.-(.30*clip(relief/62)*step(60,4,bump))[...,None])
        else:
            im[mask]=embroidery(im[mask],rp[mask],angle[mask],L[mask],c)
    return im
def cushion(c,x,y):
    # Signed distance from the roll-over curve, including the mitred jaw.
    dist=curve(x,y,CROWN[7::-1])
    inner=np.interp(x,[p[0] for p in CROWN[7::-1]],[p[1] for p in CROWN[7::-1]])
    q=np.where((y<inner)|(x<56),-dist,dist)
    q=np.maximum(q,-38)
    l=np.interp(q,[-38,-36,-30,-23,-16,-11,-7,-3,1,7,15,28,38,45,47],
                 [.082,.16,.31,.285,.38,.59,.765,.89,.911,.842,.77,.684,.622,.465,.45])
    l+=.112*bell((q+3)/3.4)+.123*bell((q-2)/1.6)
    l+=.17*bell((q+1)/1.64)*(.48+.51*noise(x/27,y/30,2))
    l+=.051*noise(x/36,y/5,78)*bell((q-4)/13.)
    broad=step(63,125,x)
    l*=.82+.18*broad
    l+=.037*noise(x/74,y/23,17)+.014*noise(x/30,y/10,55)+.015*noise(x/12,y/6,7)
    # Compressed dart in the wrap at each throat.
    tuck=x-87-.067*(y-296)-.004*(y-303)**2
    l+=(-.13*bell(tuck/1.27)+.082*bell((tuck-2)/1.83)-.034*bell(tuck/5.4))*step(-20,-4,q)
    l+=.044*bell((q+18)/1.5)*broad
    # Pile is polished away on the struck edge, in small irregular patches.
    mark=noise(x/21,y/8,27)
    l+=.024*bell((q+13.7)/2.05)*mark+.086*bell((q+9+noise(x/34,y/18,74))/2.3)*step(.21,1.1,mark)
    # Short patchy burnishing along the nose.
    l+=.083*bell((q+6.6+.45*noise(x/21,y/17))/1.17)*step(-.52,1.09,noise(x/19,y/8,27))
    # Feather the far bevel under the adjacent timber.
    fade=step(9,.55,curve(x,y,CROWN[7:]))
    l*=1-.23*step(80,53,x)*step(301,330,y)
    l+=.07*bell((y-334)/1.3)*broad
    l+=fade*(.55-l)
    l=np.where(y>=337,.55,l)
    im=weave(wool(c,l),x,y,l,1.05)
    # Pair of narrow rolled grooves with a hand-couched gilt stripe.
    d=y-308.5+.12*noise(x/12,y/22,18)
    a=x-112
    diamond=np.abs(a)*.585+np.abs(d)*.86
    joint=np.minimum(np.where(a>0,np.abs(d),80),diamond-7.42)
    im*=1.-(.42*bell((joint-1.75)/2.09)+.20*bell((joint+1.9)/2.54))[...,None]
    sheen=.18*noise(x/16,y/32,9)+.18*np.sin(x*1.92+d*1.25)+.07*noise(x,y*.91)
    # Thread profile, antique gold to flax.
    im=silk(im,step(2.5,1.28,np.abs(d))*step(10,13,a),1.25+.36*d+sheen,.98)
    im=silk(im,step(8.3,6.9,diamond),1.21+.41*np.sign(d)+sheen,.99)
    im=ink(im,wool(c,.25+.12*step(-2,3,d)),step(5.5,4.1,diamond))
    im=silk(im,step(3.5,1.8,diamond),1.51-.4*d+sheen,.97)
    # Fine double line at the welt and tiny lock stitches.
    f=step(84,98,x)
    seam=y-329.+.15*noise(x/6,y/12)
    im*=1.-(f*.29*bell(seam/1.56))[...,None]
    st=step(-.36,.28,np.cos(2*pi*(x+.25*y-506)/6.5))
    im=silk(im,st*step(1.14,.31,np.abs(seam-1.4))*f,.95+sheen,.53)
    return im
def back(c,x,y):
    l=np.interp(y,[350,352,355,360,364,369,373,375,378],[.091,.19,.34,.365,.345,.40,.51,.58,.55])
    l+=step(302,283,x)*(.09*bell((y-371)/6)-.066*bell((y-355)/4))
    l+=.073*bell((y-375)/1.37)*step(315,337,x)
    l+=.04*bell((y-357)/2.44)
    tuck=x-320.-.054*(y-372)-.006*(y-372)**2
    l+=(-.095*bell(tuck/1.14)+.066*bell((tuck-1.51)/1.27))*step(361,373,y)
    l+=.015*noise(x/15,y/7,8)
    return weave(wool(c,l),x,y,l)
def welt(c,x,y):
    a=y-390.
    l=np.interp(a,[-1,1,3,6,9,18,21,23,27,29],[.32,.43,.36,.225,.27,.255,.199,.23,.14,.11])
    l+=.014*noise(x/23,y/10,24)
    l+=.106*bell((a-7)/.84)-.086*bell((a-8.4)/.94)
    l+=.096*bell((a-20)/1.1)-.115*bell((a-18.4)/.84)
    l*=.71+.29*step(302,321,x)
    im=weave(wool(c,l),x,y,l)
    st=step(-.35,.39,np.cos(2*pi*(x+.2*y-506)/4.9))
    return silk(im,st*step(1.15,.21,np.abs(a-15.8))*step(315,319,x),1.12,.62,.9)
def reverse(c,x,y):
    e=np.minimum((506-x)*1.,(506-y)*1.56)
    l=.147+.104*bell((x-282)/170)*bell((y-431)/68)-.09*bell((e-6)/1.56)+.06*bell((e-8)/1.45)
    l+=.019*noise(x/13,y/7,1)
    return weave(wool(c,l),x,y,l)
def dye(c):
    im=np.zeros((512,512,3),'f')
    def patch(x0,x1,y0,y1,func,n=1):
        yy,xx=np.mgrid[y0*n:y1*n,x0*n:x1*n].astype('f')
        rgb=func((xx+.5)/n,(yy+.5)/n)
        im[y0:y1,x0:x1]=rgb.reshape(y1-y0,n,x1-x0,n,3).mean(axis=(1,3))
    patch(0,512,0,248,lambda u,v:field(c,np.abs(u-6)*1330/500,np.abs(v-6)*695/236,2.79))
    patch(0,512,248,344,lambda u,v:cushion(c,506-np.abs(506-u),v),2)
    def throat(x,y,scale):
        # Sample the quilted-in field pixels right on the UV cuts. Blend
        # into the finer yarn of the pocket patch over the next 34 mm.
        u,v=x*500/1330+5.5,y*236/695+5.5
        i,j=u.astype(int),v.astype(int)
        coarse=mix(mix(im[j,i],im[j,i+1],u-i),mix(im[j+1,i],im[j+1,i+1],u-i),v-j)
        edge=np.minimum(y-519,np.where(x<260,116-x,x-1154))
        return mix(coarse,field(c,x,y,scale),step(1,35,edge))
    patch(0,168,344,512,lambda u,v:throat(1154+(u-6)*176/156,519+(v-350)*176/156,1.12),3)
    patch(168,277,344,512,lambda u,v:throat(np.abs(u-174)*116/97,519+(v-350)*176/156,1.16),3)
    patch(277,512,344,384,lambda u,v:back(c,u,v))
    patch(277,512,384,425,lambda u,v:welt(c,u,v),2)
    patch(277,512,425,512,lambda u,v:reverse(c,u,v))
    assert np.isfinite(im).all()
    return np.clip(im,0,255)
def save_rgb(filename,rgb,quality=98):
    h,w=rgb.shape[:2]
    im=bpy.data.images.new('Proof pixels',width=w,height=h,float_buffer=True,alpha=False)
    rgba=np.ones((h,w,4),'f')
    rgb=clip(rgb/255)
    rgba[:,:,:3]=np.where(rgb<.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
    im.pixels.foreach_set(rgba.ravel())
    im.update()
    settings=bpy.context.scene.render.image_settings
    settings.file_format='JPEG' if filename.endswith('.jpg') else 'PNG'
    settings.color_mode='RGB'
    settings.quality=quality
    im.save_render(filename)
    bpy.data.images.remove(im)
    settings.file_format='PNG'
    settings.color_mode='RGBA'
def loom(colors,filename):
    atlas=np.empty((1024,1024,3),'f')
    for i,c in enumerate(colors):
        u,v=i%2*512,i//2*512
        atlas[v:v+512,u:u+512]=dye(c)
    save_rgb(filename,atlas,98)
