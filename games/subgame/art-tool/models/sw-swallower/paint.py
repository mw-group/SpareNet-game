"""Ink wash albedo. Six hand-directed paint studies are sampled in surface
coordinates, combined with relief, contact shadow, calligraphic masks and
discontinuous rim lighting, and filtered into the final mip-safe UV atlas.
"""
import os,bpy
import numpy as np
from rig import *

def paper(name):
    image=bpy.data.images.load(os.path.abspath(name+'.png'))
    image.colorspace_settings.name='Non-Color'
    w,h=image.size
    buf=np.empty(w*h*4,dtype='f');image.pixels.foreach_get(buf)
    grey=buf.reshape(h,w,4)[::-1,:,:3]@np.array([.31,.59,.10])*255
    bpy.data.images.remove(image)
    def sample(x,y):
        x=np.clip(x,0,w-1.01);y=np.clip(y,0,h-1.01)
        i=x.astype(int);j=y.astype(int)
        return lerp(lerp(grey[j,i],grey[j,i+1],x-i),lerp(grey[j+1,i],grey[j+1,i+1],x-i),y-j)
    return sample

def clamp(f):return np.clip(f,0,1)
def fade(a,b,t):
    q=clamp((t-a)/(b-a))
    return q*q*(3-2*q)
def band(t,w,e=.007):return fade(w+e,w-e,abs(t))
def gauss(x):return np.exp(-x*x)

def noise(x,y,z):
    def rand(a,b,c):
        return np.mod(np.sin(a*47.193+b*129.78+c*89.62)*43758.542,1.)-.5
    i,j,k=np.floor(x),np.floor(y),np.floor(z)
    u,v,w=x-i,y-j,z-k
    def plane(h):
        return lerp(lerp(rand(i,j,h),rand(i+1,j,h),u),lerp(rand(i,j+1,h),rand(i+1,j+1,h),u),v)
    return lerp(plane(k),plane(k+1),w)

def silver(ink,x,y,z,arc,row,dry):
    # Arc length across the temple and round onto the nape. Pull tapered
    # strokes through the two projections to break the edge of the hair.
    s=.170+.350*np.arctan2(y+.49,1.26*abs(x))
    area=fade(5.25,6.42,arc)*np.maximum(fade(11.45,12.10,row),fade(10.4,11.2,arc))
    area*=fade(3.713,3.79,z)*fade(4.12,4.045,z)
    # Each stroke has a root, a tip, a bow and a loaded brush width.
    strokes=[
        (.032,4.012,.316,3.868,.046,.014),
        (.015,3.982,.304,3.829,.053,.009),
        (.051,4.016,.263,3.899,.031,.008),
        (.087,4.039,.345,3.860,.046,.007),
        (.122,4.021,.366,3.827,.052,.012),
        (.191,4.024,.413,3.804,.037,.009),
        (.174,4.036,.380,3.855,.032,.005),
        (.233,4.010,.445,3.813,.028,.008),
        (.282,3.991,.493,3.791,.030,.009),
        (.337,3.986,.530,3.807,.016,.004),
        (.339,3.966,.562,3.778,.011,.008),
        (.404,3.948,.642,3.801,.013,.007),
        (.495,3.920,.668,3.790,.016,.005)]
    white=np.zeros_like(s);shade=np.zeros_like(s)
    for k,(a,root,b,tip,bow,r) in enumerate(strokes):
        t=clamp((s-a)/(b-a))
        wave=.011*np.sin(3.8*t+k*2.2+np.sign(x))+.005*np.sin(8*t+k)+.008*(t**3)*np.cos(k+np.sign(x))
        dz=z-lerp(root,tip,t)-bow*np.sin(pi*t)-wave+.003*dry
        shape=4*t*(1.-t)
        w=r*(.24+.63*shape)
        mark=(.77*gauss(dz/w)+.28*gauss((dz+.006)/(2.4*w)))*fade(0,.55,shape)
        white=np.maximum(white,mark)
        shade=np.maximum(shade,gauss((dz+1.45*w)/(1.16*w))*shape)
    ink-=17*area*shade
    return lerp(ink,231+37*dry,area*white*.72)

def pigment(P,N,tag,param,L,plates,layers=None):
    ref,empty,face,weight,nape=plates
    x,y,z=P.T
    nx,ny,nz=N.T
    ax=abs(x)
    # Form-following directional brush grain
    a=x-.43*y+.37*np.sin(2.31*z+1.4*x+1.45*y)
    b=z+.177*np.sin(x*4+y*2.5+z*1.81)
    pool=noise(6*a,5*y,8*b)
    stroke=noise(18*a+pool,11*y,10*b)
    hair=noise(87*a+1.65*stroke,29*y,17*b)
    grain=noise(x*162,y*162,z*162)
    dry=pool*.5+stroke*.89+hair*.66+grain*.43
    luminance=-.465*nx-.365*ny+.774*nz
    raw=luminance+.23*pool+.18*stroke+.07*hair
    lit=lerp(raw,np.floor(raw*5+.25)/5,.38)
    ink=145+65*lit+19*dry
    rim=1.
    if tag=='head':
        # Keep the features registered to the original portrait and give
        # the thinner brush strokes above each ear their own projection.
        xc,yc,zc=x,y,z
        x,y,z,arc,row,U,V=param.T
        u=626+1394*x
        h=(4.2-z)*1614
        portrait=face(np.clip(u,68,1180),np.clip(h,18,1224))
        side=ref(1796+np.clip(x*156,-44,44),np.clip(15+(4.2-z)*143,18,61))
        side=.42*side+.58*ink+17
        nose=fade(-.392,-.61,y)
        portrait=lerp(portrait,ink,fade(.298,.426,ax)*.45)
        ink=lerp(side,portrait*1.098-6,nose)
        ink-=50*fade(3.601,3.45,z)

        # The side painting wraps over the rim of the ear. Cool dark ink in
        # the concha, a small stroke of reserved paper on the high edge.
        lateral=nape(np.clip(U,998,1426),np.clip(V,62,630))
        lateral=(lateral-120)*1.205+135+13*lit+11*dry
        helix=fade(8.98,9.62,arc)*fade(11.2,10.4,arc)*fade(4.34,5.1,row)*fade(12.0,11.06,row)
        backEar=126+26*lit+32*dry+40*gauss((arc-9.73)/.66)
        backEar-=29*gauss((arc-10.86)/.38)+30*gauss((row-6.4)/.69)
        backEar=lerp(backEar,136+23*dry+33*gauss((arc-9.54)/.72)+22*gauss((zc-3.929)/.023),fade(3.869,3.894,zc))
        lateral=lerp(lateral,backEar,helix)
        sulcus=arc-10.80+.17*gauss((row-6.9)/.88)+dry*.08-.12*gauss((row-9.15)/1.2)
        lateral-=(21*gauss(sulcus/.48)+29*gauss(sulcus/.21))*fade(4,6,row)*fade(11.96,10.14,row)
        lateral-=55*gauss((row-11.84+.11*dry)/.37)*fade(5.94,7.63,arc)*fade(11.64,10.32,arc)
        lateral+=23*gauss((row-11.02)/.31)*fade(6.91,7.93,arc)*fade(9.81,8.94,arc)
        # Back portrait. Pin the painted fold to its sculpted counterpart.
        nuchal=zc-3.771
        # Raise the hairline behind the ear, then let it sink toward the nape.
        sweep=48*fade(.067,.275,ax)*fade(3.82,3.96,zc)*fade(4.17,4.06,zc)
        back=nape(1825-754*xc, np.clip(516+sweep-1120*np.maximum(nuchal,0)-909*np.minimum(nuchal,0),28,683))
        back=1.15*back-5+7*lit+8*dry
        back-=24*gauss((row-5.04)/.57)*fade(11.8,15,arc)
        fold=zc-3.759-.31*xc**2+.004*dry
        back+=gauss((fold+.045)/.032)*(19*dry+9*stroke+9*gauss((xc-.107)/.1))
        back-=21*gauss((fold+.016)/.012)*fade(.292,.16,ax)
        lateral=lerp(lateral,back,fade(10.7,13.88,arc))
        # The wash below the lobe is continuous with the rear roll.
        crease=zc-(3.769-.007*np.sin(13*yc)+.14*(yc+.12))
        neck=131+32*lit+23*dry+21*gauss((crease+.064)/.062)-52*gauss(crease/.018)
        lateral=lerp(lateral,neck,fade(9.84,11.58,arc)*fade(14,12.3,arc)*fade(3.848,3.729,zc))
        # A broken crescent of dry pigment runs along the rolled skin.
        lip=lerp(crease,fold,fade(11.86,14.55,arc))
        wash=noise(23*xc+yc*11,5*yc,83*lip)+.72*noise(11*xc,10*yc,181*lip)
        bristle=gauss((lip+.057+.013*wash+.008*np.sin(30*xc))/.023)
        highlight=15*bristle+31*bristle*fade(-.1,.43,wash)
        scratch=gauss((lip+.036+.006*dry+.004*wash)/.005)
        lateral+=fade(10.42,12.13,arc)*(highlight+15*scratch+12*wash*gauss((lip+.061)/.071))
        lateral-=20*gauss((lip+.008*wash)/.011)*fade(10.81,12.58,arc)
        # Sparse hair lets the darker side of the old skull show through.
        lateral-=26*fade(6.3,8.8,arc)*fade(11.95,10.,arc)*fade(3.95,4.025,zc)*fade(4.19,4.12,zc)
        lateral=silver(lateral,xc,yc,zc,arc,row,dry)
        # Blend beneath the cheek and behind the outer tips of the brows.
        join=fade(4.9,6.63,arc)*fade(2.6,5.6,row)+fade(6.5,11.4,arc)*fade(.4,3.2,row)
        join=np.maximum(join,fade(4,6.74,arc)*fade(12,13.75,row))
        ink=lerp(ink,lateral,clamp(join))
        ink+=8*dry
        # Catch a small point of white inside each of the dark eyelids.
        ink+=105*gauss((ax-.139+.005*np.sign(x))/.008)*gauss((z-3.894)/.007)*fade(-.70,-.81,y)
        rim=.06*fade(-.68,-.51,y)+fade(4.118,4.19,zc)
    elif tag in ('trunk','gut'):
        if tag=='trunk':
            ventral=fade(.121,-.314,y)
        else:
            u,h,_=param.T
            ventral=fade(1.16,1.045,u)*fade(-.163,-.077,u)
            # use angular distance to blend spine into flanks
            ventral*=fade(.96,.635,abs(u-.5))
        if L:
            U=1801+np.clip(x*140,-70,70)
            back=empty(U,np.clip(712-z*166,62,640))
            back=lerp(back,ink,fade(.42,.79,ax)*.7)
            front=empty(382+np.clip(x*140,-63,60),np.clip(711-167*z,274,642))
            if tag=='gut':
                # Matted vertical folds, deep gaps at the lower hem.
                cloth=empty(382+np.clip((u-.5)*132,-69,59),np.clip(709-166*z,273,597))
                front=lerp(front,cloth,fade(2.61,2.14,z))
                front-=36*fade(.61,.16,z)
            front=lerp(front,ink,fade(2.68,3.114,z))
            ridge=np.cos((z+.14*np.cos(x*5))*45+.48*stroke)
            ribs=(1-fade(3.03,3.28,z))*fade(2.22,2.54,z)*fade(.18,.45,ax)
            front+=ribs*(28*ridge-21+16*lit)
            back=lerp(back,ink,fade(2.47,2.9,z))
            back+=ribs*(24*ridge-11)
            if tag=='gut':back=lerp(back,ink*.91,fade(1.64,1.32,z))
        else:
            back=ref(1800+np.clip(x*150,-205,192),np.clip(708-162*z,67,555))
            back=lerp(back,ink,fade(2.306,2.732,z))
            if tag=='gut':
                front=weight(np.clip(u,0,1)*1252,h*1252)
                front=lerp(front,ink,fade(.474,.598,abs(u-.5))*.97)
                front=lerp(front,ink,fade(.122,.009,h))
                back=lerp(back,ink*.85,fade(1.53,1.32,z))
            else:front=ink
        ink=lerp(back,front,ventral)*.858+ink*.142+14*dry+11*lit
        if tag=='gut':
            ink+=9*lit
            ink-=18*fade(.3,1.16,x)
            ink-=26*fade(.64,1.18,ax)*gauss((z-2.14)/.72)*gauss((y+.22)/.724)
            ink-=15*fade(-.22,.45,ny)*fade(1.71,1.28,z)
            if L:
                folds=gauss(np.sin(17*x+1.12*np.sin(4*z+2*x))/.32)
                ink+=(-53*folds+12)*fade(2.55,1.77,z)*fade(.0,.44,ny)
                ink+=14*lit*fade(2.56,1.99,z)*fade(.40,-.54,ny)
            else:
                # pool under each weight, warm paper reserved above
                ink-=27*fade(132,59,ink)*fade(-.74,-1.6,y)
                ink-=42*fade(2.12,1.49,z)*fade(1.32,.98,ax)*fade(-.86,-.48,y)*fade(.23,-.14,y)
                ink-=41*gauss((z-1.54-.24*(ax-.71))/.07)*fade(-.32,.13,y)
                ink-=28*gauss((z-1.99+.35*ax)/.11)*fade(-.23,.24,y)
        # Spine, scapula, hollow above the clavicles
        ink-=36*gauss((x+.016*stroke)/.068)*fade(.05,.32,y)*fade(1.3,2,z)
        ink-=73*gauss((z-3.438)/.102)*gauss(x/.406)*fade(.02,-.34,y)
        ink-=30*gauss((z-2.917)/.181)*fade(.54,.91,ax)
        # Torn high bib. Leather straps run over the summit and cross behind.
        width=.428 if L else .602
        off=width+.431*(3.147-z)
        front=fade(.076,-.209,y)
        bottom=2.794+.122*ax+.091*np.sin(8*x)+.188*pool+.13*stroke+.049*hair+.034*np.sin(82*x)
        top=3.282+.083*(ax/.544)**2+.008*hair
        bib=fade(.024,-.016,z-top)*fade(-.019,.023,z-bottom)*fade(.04,-.006,ax-off)*front
        distFront=abs(ax-(width-.041+(.128 if L else .52)*np.maximum(0,3.258-z)))
        distBack=abs(ax-abs(z-3.048)*(.96 if L else 1.14))
        if tag=='trunk':
            distBack=abs(ax-abs(z-3.048)*(.96 if L else 1.14))
        strapDist=lerp(distBack,distFront,fade(.203,-.147,y))
        # Bend the belt round the flanks as it descends from the crossed straps.
        if not L:
            strapDist=lerp(strapDist,abs(z-2.063+.28*y),fade(.921,1.126,ax)*fade(2.67,2.34,z)*fade(1.51,1.86,z))
        else:strapDist=lerp(strapDist,abs(z-2.537+.14*y),fade(.322,.46,ax)*fade(2.817,2.596,z))
        strap=band(strapDist+.008*hair,.079)*fade(1.832,1.993,z)
        strap*=1-front*fade(3.215,3.075,z)*fade(2.6,2.83,z)
        straps=np.maximum(bib,strap)
        if layers is not None:
            layers.update(leather=straps,dry=dry,pool=pool,lit=lit)
        shade=gauss((strapDist/.111))*fade(1.89,2.11,z)
        ink-=shade*47
        ink-=37*gauss((z-bottom+.037)/.098)*front*fade(off+.091,off,ax)
        leather=51+21*lit+31*dry+11*pool
        leather+=strap*(55*band(strapDist-.063,.007,.005)+19*gauss((strapDist-.042)/.018))-22*band(strapDist-.08,.006)
        leather+=bib*48*band(z-top+.026,.009)
        leather+=.33*(ref(396+np.mod(a*84,54),178+np.mod(93*b,16))-59)
        ink=lerp(ink,leather,straps)
        # The square harness keep and two steel rivets
        square=ax+abs(z-3.055)
        ink=lerp(ink,63+38*dry+91*band(square-.127,.009),fade(.167,.156,square)*fade(-.014,.1,y))
        stud=abs(ax-width+.036)**2+(z-3.216)**2
        ink=lerp(ink,145+63*lit+73*hair,fade(.0016,.00071,stud)*front)
        cord=abs(ax-.76*(z-3.199))
        ink=lerp(ink,23+14*dry,band(cord,.017)*fade(3.196,3.201,z)*fade(-.25,-.49,y))
        # keep the lateral band narrow even on broad, flat side planes
        rim=(1-.91*straps)*(.13+.43*fade(2.856,3.387,z))
        if L:rim=np.maximum(rim,.19)
        if tag=='gut' and not L:
            ink=lerp(ink,ink*.79-18,gauss((x-1.185)/.206)*gauss((z-1.92)/.59)*fade(-.39,-.92,y))
        ink-=gauss((z-2.711)/.045)*gauss((ax-.251)/.131)*56*front
        ink-=gauss((ax-.25)/.16)*gauss((z-2.672)/.07)*26*front
    elif tag.startswith('arm'):
        # Sample the ref along and across the humerus, retaining the ink tide line.
        s=sides[tag[-1]]
        q=np.clip((.45*(ax-.816)+.895*(3.36-z))/2.23,0,1)
        cross=np.clip((ax-.816)*.89-(3.36-z)*.45,-.279,.279)
        px=496+184*q+np.clip(cross*107,-24,24)
        py=130+246*q-59*cross
        arm=ref(px,py)
        if L:arm=lerp(arm,empty(504+176*q+np.clip(cross*81,-8,8),136+248*q-64*cross),.65)
        p=np.clip((3.46-z)/2.08,0,1)
        delta=ax-(.929+1.039*p+.065*np.sin(p*4.8))
        handwash=ref(520+175*p+np.clip(delta*130,-40,36),130+268*p-67*delta)
        arm=lerp(arm,handwash,.73*fade(.05,.21,q))
        arm=lerp(arm,ink,fade(.43,.59,q))
        ink=.34*ink+.66*arm+13*dry+12*lit+6
        # Deltoid insertion, bicep furrow, crook of the elbow.
        plane=delta-.127+.18*np.sin(8*q)+.028*stroke
        ink-=27*gauss((q-.298-.22*delta-.019*stroke)/.039)*fade(.22,-.12,ny)
        ink+=26*gauss(plane/.041)*fade(0,.188,q)*fade(.64,.42,q)
        ink-=42*gauss((q-.513+.143*delta+.014*pool)/.036)*fade(0,-.7,ny)
        ink-=30*fade(.03,-.22,delta)*fade(.091,.23,q)
        ink+=17*fade(.38,.51,q)*fade(.598,.524,q)
        tide=z-2.341+.148*(ax-1.33)+.32*pool+.212*stroke+.139*hair+.039*np.sin(41*a)
        lead=fade(.026,-.021,tide)
        black=21+9*dry+13*lit+12*pool+18*fade(.55,.81,lit)
        black+=fade(.14,.31,cross)*13+fade(.114,.185,tide)*17
        ink=lerp(ink,black,lead)
        pigmentLine=gauss((delta-.177-.044*stroke)/.027)*gauss((z-1.95)/.339)
        ink+=lead*32*pigmentLine
        rim=.82-.47*lead
        rim*=fade(.24,.07,abs(y+.21*fade(2.44,1.417,z)))
    elif tag.startswith('palm'):
        ink=22+14*lit+12*dry+9*pool+39*fade(.495,.81,lit)
        ink-=9*band(z-1.05,.024)
        ink+=28*fade(.68,.91,nx*np.sign(x))*fade(1.08,.89,z)*fade(.57,.776,z)
        # knuckle ridges and dull lead grey nails
        vein=gauss((np.sin(24*y+4*z+1.7*pool))/.49)
        ink+=17*vein*fade(.874,1.213,z)*fade(.39,.91,nx*np.sign(x))
        tip=gauss((z-.868)/.082)*gauss((ax-1.587)/.06)*fade(-.51,-.621,y)
        ink+=tip*76+18*gauss((z-1.018+.08*stroke+.084*np.sin(17*y))/.043)
        ink+=15*gauss((z-.795+.05*stroke)/.028)
        rim=.14
        ink=lerp(ink,21+13*lit+9*dry+18*fade(.55,.81,lit),fade(1.298,1.441,z))
    elif tag.startswith('sail'):
        fold=empty(201+np.clip((ax-1.102)*117,-34,33),np.clip(712-166*z,210,324))
        ink=ink*.54+fold*.46+22*dry+28*lit
        ink-=67*fade(2.112,2.66,z)
    elif tag.startswith('leg'):
        px=555+(ax-.963)*121
        leg=ref(np.clip(px,518,599),np.clip(708-161*z,558,701))
        if L:leg=empty(515+np.clip((ax-.818)*68,-9,9),np.clip(708-161*z,480,690))
        foot=ref(np.clip(565+145*(ax-.939),515,643),np.clip(704-105*z+9*y,652,704))
        ink=lerp(ink,leg,.43*fade(1.392,.622,z))
        ink=lerp(ink,foot,.71*fade(.36,.163,z)*fade(.15,-.196,y))
        ink-=45*fade(.1,.019,z)+34*fade(.69,1.366,z)+34*fade(.786,.35,ax)
        ink+=18*lit+7*dry
        ink-=24*gauss((z-.354-.035*stroke)/.026)*fade(.28,-.18,y)
        ink-=29*gauss((z-.828+.126*np.cos(ax*7))/.052)*fade(.11,-.34,y)
        if L:ink+=47*fade(1.25,1.56,z)
        rim=.72
    elif tag=='loop':
        ink=51+28*lit+31*dry+94*gauss((z-2.532)/.018)
        rim=.06
    elif tag=='paper':
        lines=gauss((np.sin(74*z+4*x+stroke))/.38)
        ink=207+19*lit+12*dry-66*lines*fade(-.12,.32,pool+.14)
        rim=.19
    else:
        ink=51+54*lit+22*dry+89*fade(.38,.66,lit)
        if tag=='pan':ink+=61*fade(-.14,.46,nz)
        rim=.42
    # Let the back of the hip and the thigh run together through one wash.
    if tag.startswith('leg') or tag=='gut':
        z0=1.576 if L else 1.407
        blend=gauss((z-z0)/.152)*fade(-.31 if L else -.74,-.14 if L else -.31,y)
        if tag.startswith('leg'):blend=np.maximum(blend,fade(z0-.173,z0,z))
        value=125+17*dry+48*lit-44*fade(.67,.23,ax)
        ink=lerp(ink,value,blend)
    # Broken 2-3cm white reserve over the outer and sky-facing planes
    lightEdge=fade(.754,.968,nz+.13*dry)
    outer=fade(.704,.953,abs(nx)+.11*dry)*fade(-.59,-.04,nz)
    edge=np.maximum(lightEdge,outer)*fade(-.435,.21,dry+.118)
    edge=np.maximum(edge,fade(.93,.985,ny+.1*stroke)*fade(.23,.46,nz)*.82)
    edge*=fade(.381,.117,abs(ny))
    ink=(ink-120)*1.126+122
    ink=lerp(ink,248+12*hair,clamp(rim*edge))
    return np.clip(ink,8,251)

def reserve(P,N,F,lab,tag,Q,value):
    # Project a broken reserve inward from the actual front/back contour,
    # rather than whitening a whole side plane whose normal faces outwards.
    if tag in ('iron','paper','pan','loop','key') or tag.startswith(('palm','sail')):return value
    if tag in ('trunk','gut'):names=['trunk','gut']
    else:names=[tag]
    p=P[F[np.isin(lab,names)]]
    edges=p[:,[0,1,2,1,2,0]].reshape(-1,2,3)
    edges=edges[abs(edges[:,0,2]-edges[:,1,2])>.0001]
    rows=512
    top=np.ceil(edges[:,:,2].max(1)*rows).astype(int)
    low=np.floor(edges[:,:,2].min(1)*rows).astype(int)
    count=top-low+1
    idx=np.repeat(np.arange(len(count)),count)
    z=np.arange(len(idx))+(low-np.cumsum(count)+count)[idx]
    a,b=edges[idx].transpose(1,0,2)
    mix=clamp((z/rows-a[:,2])/(b[:,2]-a[:,2]))
    x=lerp(a[:,0],b[:,0],mix)
    bound=np.zeros(2300)
    np.maximum.at(bound,z,abs(x))
    x,y,z=Q.T
    d=bound[np.rint(z*rows).astype(int)]-abs(x)
    brush=noise(y*11,x*27,z*6)+.48*noise(x*53,y*29,z*41)
    amount=fade(.029,.003,d+.009*brush)*fade(-.26,.15,brush)
    # A reserve follows the visible crest, fading under the wrist and armpit.
    amount*=fade(.148,.022,abs(y+.195*fade(2.52,1.44,z))) if tag.startswith("arm") else 1
    if tag.startswith('arm'):amount*=.67*fade(1.48,1.78,z)
    if tag=='trunk':amount*=fade(3.23,3.528,z)*.24
    if tag.startswith('leg'):amount*=.72*fade(.11,.43,z)
    if tag=='head':amount*=fade(3.656,4.031,z)*(.25+.75*fade(4.053,4.148,z))
    if tag=='gut':amount*=fade(1.39,2.44,z)*.36*fade(2.8,2.65,z)
    return lerp(value,245.+brush*16,amount)

def belly_edge(Q,front):
    """Pull the brush along the visible crest. Positions follow the
    silhouette of the sack in metres. Lift the brush at the overhangs
    where the front contour jumps from the flank to a projecting corner.
    Constraining width in depth keeps the stroke fine in profile too."""
    x,y,z=Q.T
    left=[
        [(.225,1.454),(.35,1.453),(.52,1.324),(.64,1.309),(.78,1.369),(.87,1.307),(.949,1.196),(1.049,1.101)],
        [(1.118,1.473),(1.31,1.402),(1.516,1.341),(1.681,1.276),(1.815,1.167),(1.879,1.105)],
        [(1.973,.819),(2.17,.775),(2.27,.781),(2.426,.704)]]
    right=[
        [(.22,1.455),(.342,1.453),(.58,1.344),(.71,1.351),(.84,1.396),(.924,1.304),(1.054,1.173)],
        [(1.123,1.266),(1.217,1.208),(1.332,1.064),(1.413,.948),(1.495,.86),(1.586,.825)],
        [(1.632,.951),(1.783,.903),(1.94,.817),(2.21,.782),(2.35,.684),(2.43,.554)]]
    wash=noise(x*6,y*4,z*9)
    tuft=noise(22*x,41*y,23*z)
    tooth=noise(103*x,83*y,115*z)
    ink=np.zeros_like(z);fold=np.zeros_like(z)
    for sign,lines in [(-1,left),(1,right)]:
        for line in lines:
            height,depth=np.array(line).T
            d=y+np.interp(z,height,depth)+.024*wash+.009*tuft
            taper=fade(0,.124,np.minimum(z-height[0],height[-1]-z))
            width=(.017+.019*wash+.014*tuft)*taper
            bristle=fade(width+.012,width-.012,abs(d)+.01*tooth)
            wet=fade(-.28,.091,wash+.36*tuft+.27*tooth)
            ink+=bristle*wet*taper*(x*sign>0)
            # A dragged half-tone and a pool on the reverse edge put the
            # pale stroke on a ridge of skin when viewed obliquely.
            load=gauss((d+.011)/.033)+.63*gauss((d+.029)/.083)
            groove=gauss((d-.059)/.048)
            fold+=(load*(35+31*wash+25*tuft)-groove*22)*taper*(x*sign>0)
    # Flick the tip under the bottom, leaving black between the two ends.
    turn=z-.192-.453*x*x+.009*tuft+.005*tooth
    heel=fade(.444,.255,abs(x))*fade(.018,.21,abs(x+.03))*fade(-1.401,-1.471,y)
    ink+=gauss(turn/.011)*heel*fade(-.26,.15,wash+.42*tuft)
    fold+=gauss((turn-.009)/.026)*heel*31
    # Unload the brush before reaching the top face of the large block.
    lift=1-.31*fade(1.59,1.803,z)*fade(-.94,-1.23,x)
    return ink*fade(.97,.999,front)*lift,fold*fade(.96,.999,front)*lift

def belly_wash(Q,param,original,layers,lead,weight,edge):
    """One translucent membrane over the complete set of weights.
    Only exposed skin below the torn apron receives this wash."""
    x,y,z=Q.T
    u,h,front=param.T
    dry=layers['dry'];pool=layers['pool'];lit=layers['lit']
    # Follow the flank back to its crease. Keep the back, thighs, leather
    # and the cloth above the ragged hem on their original paint pass.
    seam=np.interp(z,[.15,.72,1.1,1.41,1.68,2.03,2.78],
                   [-1.36,-1.16,-.96,-.63,-.42,-.28,-.15])
    skin=fade(.24,-.055,y-seam+.055*pool)
    skin*=fade(2.975,2.798,z+.045*dry)*fade(.985,.23,layers['leather'])
    # Low broad strokes across the flanks and the top under the scales.
    dragged=noise(x*5+y*6,y*11,26*(z+.32*y+.15*np.sin(3*x+z)))
    side=30+.33*original+14*lit+15*dry+17*dragged
    side-=22*fade(1.71,.48,z)+18*gauss((z-2.71)/.094)
    # Bury the small bright spots under a second, diffuse ink pass. Keep
    # definition on the two ring-shaped impressions in the membrane.
    U=1252*clamp(u);V=1252*h
    base=lead(U,V)
    value=np.interp(base,[15,27,40,59,82,107,131,165],
                         [ 7,9,25,64,100,123,133,138])
    relief=np.interp(weight(U,V),[38,65,91,124,162,202,245],
                                  [ 8,12,29, 64,101,123,132])
    rings=gauss((u-.142)/.092)*gauss((h-.508)/.116)
    rings+=gauss((u-.668)/.066)*gauss((h-.75)/.078)
    value=lerp(value,relief,.265+.58*rings)
    value+=14*rings*fade(30,97,relief)
    # Stain the hollows. The same brush passes through a whole group of
    # bulges, with a softer shoulder in the half-tones and a dry edge.
    bleed=sum(lead(U+i,V+j) for i,j in [(-18,-10),(10,-18),(18,10),(-10,18)])*.25
    brush=np.clip(base-bleed,-23,19)
    value+=fade(13,59,value)*(10*lit+10*dry+7*pool+5*dragged+.72*brush)
    value-=3*fade(.69,.88,h)+4*fade(.23,1.24,x)
    value-=7*fade(74,26,value)*fade(.82,.64,h)
    fill=fade(.59,.474,abs(u-.5))*fade(.006,.102,h)*fade(.93,.997,front)
    fill*=fade(.993,.91,h)
    reserve,ridge=edge
    ink=lerp(side,value,fill)+ridge
    ink=np.minimum(ink,135+9*dry+6*pool)
    ink=lerp(np.maximum(ink,8),190+13*dry,reserve)
    return lerp(original,ink,skin)

def rasterize(F,uv,S):
    # texel centres covered by each triangle, batched in one contiguous array
    uv=uv*S-.5
    lo=np.ceil(uv.min(1)).astype(int);hi=np.floor(uv.max(1)).astype(int)
    sh=np.maximum(0,hi-lo+1)
    counts=sh.prod(1)
    f=np.repeat(np.arange(len(uv)),counts)
    l=np.arange(len(f))-(np.cumsum(counts)-counts)[f]
    i=lo[f,0]+l%sh[f,0];j=lo[f,1]+l//sh[f,0]
    a,b,c=np.moveaxis(uv,1,0)
    T=np.stack([a-c,b-c],-1)
    inv=np.linalg.pinv(T)
    xy=np.stack((i,j),1)
    ab=np.einsum('ijk,ik->ij',inv[f],xy-c[f])
    w=np.column_stack((ab,1-ab.sum(1)))
    ok=(w.min(1)>=-1e-6)
    return i[ok],j[ok],f[ok],w[ok]

def paint(ms,obs,geometry):
    plates=tuple(map(paper,('keeper','empty','kind','burden','nape')))
    lead=paper('lead')
    S=1024
    canvas=np.zeros((S,S))
    before=np.zeros_like(canvas)
    mask=np.zeros_like(canvas,dtype=bool)
    protected=mask.copy()
    belly=mask.copy()
    rim=mask.copy()
    for m,ob in zip(ms,obs):
        P,N,F,W,ids,lab,uv=geometry(m,ob)
        i,j,f,w=rasterize(F,uv,S)
        for tag in set(lab):
            if m.light and tag=='head':continue
            selected=lab[f]==tag
            a,b,tr,wt=i[selected],j[selected],F[f[selected]],w[selected]
            def coords(A):return np.einsum('ij,ijk->ik',wt,A[tr])
            Q=coords(P);D=coords(N)
            D/=np.maximum(1.e-8,np.linalg.norm(D,axis=1)[:,None])
            default=(0,)*(7 if tag=="head" else 3)
            pv=np.array([m.param.get((tag,k),default) for k in ids])
            layers={}
            val=pigment(Q,D,tag,coords(pv),m.light,plates,layers)
            if tag=='head':
                # Four samples for the fine dry brush. Leave the original
                # single-sample details across the face exactly as painted.
                anti=np.flatnonzero(coords(pv)[:,3]>5.75)
                faces=tr[anti]
                corners=uv[f[selected][anti]]*S
                delta=np.linalg.inv(np.stack([corners[:,0]-corners[:,2],corners[:,1]-corners[:,2]],-1))
                acc=np.zeros(len(anti))
                for du,dv in [(-.28,-.21),(.21,-.28),(.28,.21),(-.21,.28)]:
                    off=delta@np.array([du,dv])
                    sw=wt[anti]+np.column_stack([off,-off.sum(1)])
                    def sample(A):return np.einsum('ij,ijk->ik',sw,A[faces])
                    sn=sample(N)
                    sn/=np.maximum(1.e-8,np.linalg.norm(sn,axis=1)[:,None])
                    acc+=.25*pigment(sample(P),sn,tag,sample(pv),m.light,plates)
                val[anti]=acc
            val=reserve(P,N,F,lab,tag,Q,val)
            before[b,a]=val
            if not m.light and tag in ('gut','trunk'):
                params=coords(pv)
                edge=belly_edge(Q,params[:,2]) if tag=='gut' else (0.,0.)
                val=belly_wash(Q,params,val,layers,lead,plates[3],edge)
                protected[b,a]=(Q[:,1]>.25)|(Q[:,2]>3.17)
                belly[b,a]=(params[:,2]>.999)&(params[:,1]>.01)&(layers['leather']<.01)
                rim[b,a]=edge[0]>0
            else:
                protected[b,a]=True
            canvas[b,a]=val;mask[b,a]=True
    print('Coverage',mask.mean())
    surface=mask.copy()
    for j in range(9):
        m=mask.copy()
        for axis in (0,1):
            for k in (-1,1):
                use=(~mask)&np.roll(m,k,axis)
                canvas[use]=np.roll(canvas,k,axis)[use]
                before[use]=np.roll(before,k,axis)[use]
                mask[use]=True
    canvas[~mask]=65
    before[~mask]=65
    old=pigments(before)
    new=pigments(canvas)
    guard(old,new,surface,protected)
    original=bake(old,'tmp/before.jpg')
    decoded=bake(new,'tmp/ink.jpg')
    changed=np.any(decoded!=original,axis=2)
    print('Protected texels',protected.sum(),'changed after JPEG',np.sum(changed&protected))
    assert not np.any(changed&protected)
    for label,img in [('Before',original),('After',decoded)]:
        tone=img[belly&~rim]@np.array([.299,.587,.114])
        print(label,'belly excluding rim, sRGB luma (1/50/95/99/100%)',
              np.percentile(tone,[1,50,95,99,100]).round(1))
    mat=vellum('tmp/ink.jpg','Vellum')
    for ob in obs:ob.data.materials.append(mat)

def pigments(canvas):
    # Gentle warmth in the paper only, charcoal in the shadows.
    warm=np.sin(canvas/280*pi)
    return np.stack((canvas+5.83*warm,canvas+.4*warm,canvas-6.1*warm,np.full_like(canvas,255)),axis=-1)

def guard(old,new,surface,protected):
    """Keep the JPEG encoder from changing neighbouring UV islands.
    Protect luma blocks in the padding, and hold the original chroma for
    any 4:2:0 block shared across the gap between islands."""
    def spread(area):
        return np.logical_or.reduce([np.roll(area,(i,j),(0,1))
                                     for i in (-1,0,1) for j in (-1,0,1)])
    def blocks(area,n):
        tiles=area.reshape(len(area)//n,n,-1,n).any(axis=(1,3))
        return tiles.repeat(n,0).repeat(n,1)
    changed=(new[:,:,1]!=old[:,:,1])
    guard=spread(protected)
    shared=blocks(guard,8)&changed
    assert not np.any(shared&surface)
    new[shared]=old[shared]
    chroma=blocks(spread(guard),16)&changed
    rgb=np.rint(old[chroma,:3])
    offset=np.rint(new[chroma,1])-rgb[:,1]
    new[chroma,:3]=rgb+offset[:,None]

def bake(rgba,path):
    S=len(rgba)
    image=bpy.data.images.new('Vellum',width=S,height=S,alpha=False)
    image.pixels.foreach_set(np.clip(rgba/255,0,1).astype('f').ravel())
    image.filepath_raw=os.path.abspath(path);image.file_format='JPEG';image.save(quality=98)
    bpy.data.images.remove(image)
    check=bpy.data.images.load(os.path.abspath(path))
    check.colorspace_settings.name='Non-Color'
    data=np.empty((S,S,4),dtype='f')
    check.pixels.foreach_get(data.ravel())
    bpy.data.images.remove(check)
    return np.rint(255*data[:,:,:3]).astype(np.uint8)

def vellum(path,name):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True;nodes=mat.node_tree.nodes
    tex=nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(os.path.abspath(path))
    mat.node_tree.links.new(tex.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
    nodes.active=tex
    return mat
