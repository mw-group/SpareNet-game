"""Colour bake. Brushwork sampled from the original turnaround on section guides.
All distances in design space, so pale rims, scrapes and paper grain cross UV seams."""
import numpy as np
from shape import allskins
from math import pi
def sat(x):return np.clip(x,0,1)
def smooth(x):
    t=sat(x)
    return t*t*(3-2*t)
def ramp(x,a,b):return smooth((x-a)/(b-a))
def mix(a,b,x):return a+(b-a)*x
def sq(x):return x*x
def lerp(a,b,t):return a+(b-a)*t
def sample(im,x,y):
    u=np.clip(x,0,im.shape[1]-2);v=np.clip(y,0,im.shape[0]-2)
    i=u.astype(int);j=v.astype(int);h=u-i;k=v-j
    return mix(mix(im[j,i],im[j,i+1],h),mix(im[j+1,i],im[j+1,i+1],h),k)
def load_art():
    global ink,chroma
    try:
        from PIL import Image
        rgb=np.array(Image.open("concept.png").convert("RGB")).astype(float)
    except ImportError:
        import bpy,os
        im=bpy.data.images.load(os.path.abspath('concept.png'))
        rgb=np.empty(im.size[1]*im.size[0]*4,dtype='f')
        im.pixels.foreach_get(rgb)
        rgb=rgb.reshape(im.size[1],im.size[0],4)[::-1,:,:3]*255.
    ink=rgb@np.array([.25,.59,.16])
    chroma=rgb[:,:,0]-rgb[:,:,1]
def lookup(x,rows):
    return [np.interp(x,np.arange(len(rows)),q) for q in np.array(rows).T]
def guide(t,k,rows,offset=0):
    a,b,c=lookup(k,rows)
    return sample(ink,a+b*t,c+offset)
def hash2(x,y):
    a=(np.sin(x*12.9898+y*78.233)*43758.5453)%1
    return a*2-1
def noise(x,y):
    a=np.floor(x);b=np.floor(y)
    t=smooth(x-a);r=smooth(y-b)
    return mix(mix(hash2(a,b),hash2(a+1,b),t),mix(hash2(a,b+1),hash2(a+1,b+1),t),r)
def crazing(x,y):
    # Hand-broken edges of rust plates in cylindrical head coordinates
    a=x/29+.116*noise(x/9,y/16)+.044*noise(x/3,y/5)
    b=y/26+.137*noise(y/18,x/15)+.066*noise(y/3,x/6)
    u=np.floor(a);v=np.floor(b)
    first=second=999
    for i in range(-1,2):
        for j in range(-1,2):
            dx=u+i+.5+.41*hash2(u+i,v+j)-a
            dy=v+j+.5+.43*hash2(v+j,-u-i+97)-b
            d=sq(dx)+sq(dy)
            second=np.minimum(second,np.maximum(first,d))
            first=np.minimum(first,d)
    return np.sqrt(second)-np.sqrt(first)
def paint(zone,p,n,st):
    x,y,z=p.T;nx,ny,nz=n.T;t,k=st.T
    u,l=np.sin(t),np.cos(t)
    # bristle clusters, soft edged wash and ragged dry skips
    U=x+.47*y+.31*z;V=z-.27*x+.59*y
    wash=noise(U/33,V/49); speck=noise(U/2,V/2.7)
    grain=wash*4+noise(U/12,V/29)*5+noise(U/4,V/16)*4+speck*4
    dry=noise(U/4,V/8)*.062+wash*.043+speck*.04
    light=nz*.84+.33*ny-.4*nx
    shadow=24*light+7*wash
    rim=0;rust=0;white=243
    if zone=='chest':
        v=guide(u,k,[(262,131,605),(262,130,574),(262,132,554),(263,121,529),(262,112,504),(263,106,468),(264,114,426),(265,111,378),(264,118,340),(263,119,305),(266,86,280),(261,60,285)])
        # Garment below the sternum, rope from both shoulders
        val=82+42*light+18*np.sin(7*t+k*.36)+9*np.sin(13*t+.31*k)
        val+=54*ramp(z,658,909)
        val-=47*ramp(k,3,1.25)
        val=mix(val,v*1.13-8,ramp(l,.02,.48)*ramp(z,640,565))
        val-=ramp(y,145,220)*ramp(z,530,715)*40
        val+=28*ramp(z,809,926)
        cowl=sample(ink,265+x*.37,259+(1060-z)*.366+abs(x)*.17)
        cowl=mix(cowl,sample(ink,105+abs(x)*.13,380-z*.088+.105*y),ramp(abs(x),121,145))
        val=mix(val,cowl*1.1+shadow*.55,ramp(z,618,793)*ramp(y,-94,194)*ramp(abs(x),39,118)*.77)
        path=144-123*ramp(z,780,575)
        q=abs(x)-path
        cord=abs(q+grain*.34)
        w=ramp(y,75,139)*ramp(z,520,577)
        w=np.maximum(w,ramp(z,934,968)*ramp(y,-43,13))
        val=mix(val,18+grain*.6,w*ramp(cord,32,14))
        val=mix(val,114+18*np.cos(.4*q+.29*z+.6*wash)+24*light-52*sq(q/19),w*ramp(cord,18,13))
        val-=35*ramp(z,702,825)*ramp(y,117,254)
        val=mix(val,111+shadow*.74+12*wash+14*np.sin(8*t+.5*k),ramp(k,9.4,11))
        drape=sample(ink,265+.45*x,252+.29*(1073-z)+.09*abs(x)+.06*y)
        val=mix(val,drape*.84+shadow+12+grain,ramp(k,9.1,10.3)*ramp(abs(x),163,148))
        val-=ramp(z,956,908)*ramp(y,95,235)*12
        val=mix(val,79+shadow+14*wash,ramp(k,10,11)*.82)
        val-=ramp(z,904,745)*ramp(y,182,245)*23
        rim=ramp(nz+dry,.93,1.025)*ramp(abs(x),107,228)
    elif zone.startswith('arm'):
        s=1 if zone[-1]=='L' else -1
        left=[(368,38,347),(393,46,365),(412,55,400),(427,55,425),(437,58,446),(441,61,471),
         (449,37,491),(456,33,518),(462,39,551),(471,39,583),(481,39,609),(483,35,626)]
        right=[(138,-33,349),(120,-44,372),(102,-50,409),(89,-52,442),(83,-55,471),(77,-58,500),
         (70,-33,523),(65,-31,552),(60,-32,580),(58,-32,610),(55,-32,635),(54,-31,657)]
        side=[(988,48,300),(972,55,325),(958,56,360),(944,56,392),(937,57,426),(932,62,464),
         (934,46,491),(946,34,522),(961,40,552),(974,41,582),(984,38,604),(995,41,624)]
        rear=[(1330,-36,449),(1317,-45,452),(1281,-45,461),(1262,-47,468),(1252,-44,486),(1250,-43,506),
         (1246,-34,525),(1243,-33,544),(1240,-30,565),(1237,-30,594),(1235,-33,614),(1232,-31,632)]
        front=guide(u,k,left if s>0 else right, -s*u*10)
        back=guide(u,k,rear, -u*9)
        prof=guide(l,k,side,-l*8)
        val=mix(back,front,ramp(l,-.29,.21))
        val=mix(val,prof,ramp(u,.46,.85))
        val=(val-92)*1.12+110+shadow*.81
        val-=ramp(u,-.22,-.94)*41+26*ramp(k,2,.25)
        val-=ramp(k,4.6,5.6)*ramp(k,6.5,5.75)*35
        # ravelled ends at rolled edge and tight alternating wraps
        val-=ramp(abs(k-5.31+.14*np.sin(t*6+s)+grain*.006),.23,.04)*35
        val=mix(val,116+22*wash+shadow,ramp(k,1.5,0)*.57)
        rim=ramp(abs(t-1.40+.065*wash)+dry*.39,.233,.084)*ramp(nx*s,.15,.74)*ramp(k,11,10)*ramp(k,.2,1.5)
        rim*=ramp(np.sin(2*k+.5*s)+.9*wash,-.89,.42)
        crest=ramp(abs(t-1.62+.086*wash)+dry,.21,.065)*ramp(k,.1,.9)*ramp(k,3.54,1.99)
        rim=np.maximum(rim,crest)
        rim=np.maximum(rim,ramp(abs(t-1.69+.07*wash)+dry*.5,.221,.072)*ramp(k,1.1,1.8)*ramp(k,3.61,2.27))
        rim=np.maximum(rim,ramp(abs(t-1.54+.12*wash)+dry*.4,.203,.035)*ramp(k,6.44,7.33)*ramp(k,9.43,8.15))
        # forged plane with dark sides, flake shadows and a scoured strip
        b=np.interp(k,[11,12,13,14,15],[0,.14,.845,.94,1.])
        f=sample(ink,481+39*b+u*(34+42*b),639+175*b)
        r=sample(ink,1717+u*(32+15*b),646+148*b)
        g=mix(r,f,ramp(l,-.23,.3))
        blade=6+.68*g+6*noise(37*u,6*b)+8*noise(12*u,5*b)
        blade+=ramp(abs(u+.57-.22*b-.017*speck),.35,.02)*ramp(b,.1,.73)*26
        blade+=ramp(abs(u+.76-.2*b-.006*speck),.047,.014)*ramp(b,.45,.84)*30
        blade-=ramp(abs(b-.14+dry*.21),.086,.019)*13
        blade+=ramp(abs(u-.39+.09*b),.15,.01)*ramp(b,.26,.13)*19
        edge=b+.023*dry+.011*speck+.012*noise(58*u,b*3)+.012*np.sin(4*u)
        blade=mix(blade,125+58*noise(25*u,6*b),ramp(edge,.79,.955)*.69)
        blade=mix(blade,225+noise(u*58,b*4)*19,ramp(edge,.895,.957))
        blade=mix(blade,252,ramp(b,.975,.998))
        blade=mix(blade,18,ramp(abs(l),.44,.25)*ramp(b,.98,.89))
        blade=mix(blade,207+35*speck,ramp(abs(l)+dry,.21,.078)*ramp(b,.0,.26))
        val=mix(val,blade,ramp(k+.22*np.sin(t*4)+.012*grain,10.68,11.07))
    elif zone.startswith('leg'):
        s=1 if zone[-1]=='L' else -1
        a=[(340,49,568),(345,54,590),(346,52,608),(347,49,631),(343,45,652),(342,31,667),
           (341,27,683),(341,28,702),(341,25,722),(341,24,740),(344,28,754),(356,46,775),(363,51,795),(365,49,805)]
        b=[(1392,-41,566),(1385,-48,592),(1377,-43,609),(1371,-44,635),(1370,-40,654),(1369,-32,671),
           (1369,-28,690),(1368,-24,708),(1367,-24,726),(1365,-25,743),(1364,-31,758),(1354,-42,777),(1351,-53,796),(1355,-48,808)]
        c=[(831,56,566),(837,64,580),(851,62,603),(855,53,625),(847,53,649),(842,44,671),
           (825,32,693),(810,25,710),(794,26,731),(789,24,745),(795,34,769),(817,68,788),(827,73,802),(828,66,809)]
        front=guide(u,k,a,6*u)
        if s<0:front=mix(front,sample(ink,176-39*u,757+(k-10)*15),ramp(k,10,11))
        val=mix(guide(u,k,b),front,ramp(l,-.34,.23))
        val=mix(val,guide(l,k,c,7*l),ramp(u,.42,.83))
        val=val*1.02+4+shadow*.93
        val=mix(val,val*.75+9,ramp(k,5,3.6))
        val-=ramp(k,1.7,0)*30
        val-=ramp(k,12,13)*58
        val-=ramp(u,-.35,-.97)*26
        rim=ramp(abs(t-1.58+.051*wash)+dry*.5,.17,.049)*ramp(nx*s,.1,.65)*ramp(k,0,.61)*ramp(k,10,8)
        rim*=ramp(np.cos(3.7*k+.2)+wash,-.66,.96)*ramp(nz,-.42,.16)*.48
        rim=np.maximum(rim,ramp(abs(t-1.66+.08*wash)+dry*.44,.235,.093)*ramp(k,.16,1.2)*ramp(k,2.81,1.36))
        rim=np.maximum(rim,ramp(abs(t-1.71+.09*wash)+dry*.42,.184,.048)*ramp(k,5.7,6.71)*ramp(k,8.98,7.18))
        val-=ramp(k,12,11)*ramp(k,8,10)*13
    elif zone=='head':
        # denser cracked earth across the frontal plane
        X=x+9;y=y+43;z=z-11
        px=262+X*.508
        py=310+(920-z)*.536
        f=sample(ink,np.clip(px,211,313),np.clip(py,316,472))
        a=sample(ink,np.clip(1009+(y-307)*.495,1043,1134),np.clip(308+(933-z)*.505,317,451))
        long=145*np.arctan2(X,y-374)
        shale=sample(ink,262+39*np.sin(long/89+z*.004),345+32*np.sin((z-777)/68))
        a=mix(a,shale*.85+9*wash,np.maximum(ramp(y,499,452),ramp(z,723,690)))
        a=mix(a,81+shadow*.42+13*wash,ramp(y,435,349))
        a-=ramp(z,793,648)*21
        a+=7*noise(y/27,z/36)
        front=ramp(y,422,504)*ramp(abs(X),122,73)
        val=mix(a,f,front)*1.08+shadow*.68+3
        crust=ramp(y+grain*.9,348,408)*ramp(z,598,656)
        val=mix(83+14*wash+shadow,val,crust)
        val-=ramp(k,3,1.6)*31
        val+=16*noise(U/19,V/24)*ramp(k,4,2)
        val-=ramp(k,3,1)*ramp(nz,.4,-.5)*26
        rust=.84*crust*ramp(y,371,436)
        # branches through the eye plane to remove remaining eye detail
        e=ramp(abs(z-762),31,13)*ramp(abs(X),81,51)*ramp(abs(X),6,16)*front
        val=mix(val,sample(ink,px,py-42)+shadow*.65,e*.89)
        long=long+12*noise(long/47,z/44)
        cracks=crazing(long,z)
        mask=ramp(z,677,738)*ramp(y,376,422)*ramp(crust,0,.84)
        stain=ramp(noise(long/76,z/64)+.5*wash,-.65,.49)
        val+=mask*stain*(13*ramp(abs(cracks-.132),.082,.008)-48*ramp(cracks,.10,.017))
        val+=18*mask*ramp(x,0,-108)*ramp(z,716,876)
        val-=ramp(z,730,644)*ramp(y,455,354)*29
        val=mix(val,72+shadow+wash*18,ramp(k,2.1,.1))
        val=mix(val,50+7*wash+grain,ramp(abs(X),59,94)*ramp(z,733,698)*ramp(y,391,455)*.8)
        val-=24*ramp(abs(k-1.21+.12*wash),.48,.18)*ramp(nz,-.8,.31)
        rim=ramp(abs(k-4.93+.12*wash)+dry,.57,.13)*ramp(nz,.49,.89)*ramp(x,16,-49)
        rim=np.maximum(rim,ramp(np.abs(k-4.45+.18*wash),.46,.14)*ramp(-nx,.59,.88)*ramp(z,782,850))
    elif zone=='ear':
        xx=(x-114)*.373+316
        yy=357+(858-z)*.444
        val=sample(ink,np.clip(xx,317,338),np.clip(yy,359,411))*1.36+34+18*nz
        val=mix(val,240+10*nz,ramp(abs(k-1.42),.77,.21)*.81)
        val-=ramp(abs(k-2.38),.57,.17)*42
        val=mix(val,79+shadow,ramp(k,.93,.22))
        val=mix(val,61+wash*16,ramp(k,2.25,2.84))
        rim=ramp(nz+dry,.52,.91)
    elif zone in ['sack','flat']:
        flat=zone=='flat'
        K=np.interp(k,[0,1,2,3,4,5,6,7,8],[0,1.4,3,4.7,6.1,7.3,8.6,10,11]) if flat else k
        w0=0 if not flat else 45*np.sin(t*2+.12*k)
        rear=[(1482,-68,551),(1482,-147,524),(1490,-199,465),(1493,-215,389),
             (1493,-221,307),(1487,-177,239),(1483,-124,189),(1485,-80,152),(1482,-46,143),
             (1482,-42,127),(1479,-70,103),(1479,-84,82)]
        profile=[(695,44,519),(700,75,480),(725,121,420),(745,133,365),
             (778,148,306),(813,151,243),(849,117,186),(908,66,149),(945,45,144),
             (945,38,128),(960,60,97),(964,58,70)]
        a,b,c=lookup(K,rear);px=a+b*u;py=c+14*u-18*sq(u)+w0
        v=sample(ink,px,py)
        C=sample(chroma,px,py)
        side=guide(-l,K,profile,-47*l)
        val=mix(v,side,ramp(abs(u),.7,.95)*ramp(K,8,6))
        # muted front in the shadow behind the shoulders
        val=mix(val,61+18*wash,ramp(l,.06,-.34)*ramp(K,7.2,5.8))
        # shadows falling from the lip of two square, hand-darned patches
        for side0,k0,wi,he,sl in [(0.64,3.3,.265,1.05,.25),(-1.02,5.16,.233,.87,-.25),(1.93,4.24,.25,.79,-.15)]:
            a0=((t-side0+pi)%(2*pi)-pi)
            b0=(K-k0)*.25
            dx=(a0+sl*b0)/wi;dy=(b0-sl*a0)/(he*.25)
            dist=np.maximum(abs(dx),abs(dy))+.069*wash+.029*speck
            val=mix(val,18+grain,ramp(dist,1.11,1.01)*.8)
            patch=103+16*noise(U/44,V/39)+.42*shadow+grain*.8
            val=mix(val,patch,ramp(dist,1.022,.95)*.9)
            stitches=ramp(np.sin(np.where(abs(dx)>abs(dy),dy,dx)*19+wash*1.7),.37,.89)
            val=mix(val,168+grain*1.65,ramp(abs(dist-1),.122,.041)*stitches*.92)
            C=mix(C,0,ramp(dist,1.14,.93))
        val=(val-70)*1.04+72+shadow*.78
        pside=sample(ink,756-146*l,521-45*K+48*l)
        val=mix(val,np.minimum(148,pside)*1.1+shadow*.48,ramp(abs(u),.71,.94)*ramp(K,1,3)*ramp(K,7,5)*.82)
        val-=ramp(K,2,.25)*14
        # powder rubbed into the weave, leaving mostly warm ash cloth
        dust=noise((x+.3*y)/65,(z-.44*x)/29)*.45+.26*wash+.085*grain
        rust=ramp(C+6*dust,14,28)*ramp(l,-.35,.17)
        rust=np.maximum(rust,ramp(dust+.45*np.sin(t*5+.32*k),.7,1.4)*.79)
        rust*=ramp(K,8.7,6)
        if flat:
            folds=np.sin(11*t+.16*k+wash*.25)+.35*np.sin(21*t-.1*k)
            val+=ramp(K,8,6)*(33*folds-11)
        # torn lip of leak on the dark lower corner
        sx=((t+1.01+pi)%(2*pi)-pi)+K*(-.04 if flat else -.07)
        hole=np.abs(sx+grain*.002)
        b=ramp(K,4.6 if flat else 2.25,.32)
        val=mix(val,150+grain*2,ramp(hole,.17,.08)*b)
        rust=np.maximum(rust,b*ramp(hole,.24,.08))
        val=mix(val,8,ramp(hole,.089,.053)*b)
        if flat:
            slit=abs(((t+.41+pi)%(2*pi)-pi)+.085*K+.038*wash+.017*np.sin(K*5))
            slitw=ramp(K,1,1.78)*ramp(K,5,3.64)
            val=mix(val,154+grain,ramp(abs(slit-.099*slitw),.061,.025)*slitw)
            val=mix(val,8,ramp(slit,.104*slitw+.005,.061*slitw)*slitw)
            rust*=.58
        # gather and rope collar
        q=K-8.5+.12*np.cos(t*2)
        val+=ramp(K,5.6,7.8)*ramp(K,8.35,7.9)*(22*np.sin(t*11+.61*K)+15*np.sin(18*t))
        val=mix(val,14+grain,ramp(abs(q),.88,.55))
        twist=t*16+q*3.1
        braid=105+34*np.sin(twist)+13*np.sin(2*twist+.72)-67*abs(q)+shadow*.63
        braid+=ramp(abs(np.sin(twist*.5)),.42,.1)*22
        val=mix(val,braid,ramp(abs(q),.61,.46))
        val=mix(val,81+43*np.cos(t*(8 if flat else 10)-.33)+shadow*.83+12*np.sin(t*5),ramp(K,9.17,9.73)*.87)
        if flat:
            val-=ramp(K,3,1)*9
        rim=ramp(abs(K-6.37-.76*np.cos(t*2)-.13*wash+dry*.4),.137,.004)*ramp(nz,.54,.91)*ramp(nx,.04,-.84)*.34
        rim=np.maximum(rim,ramp(abs(abs((t+pi)%(2*pi)-pi)-1.66-.047*wash)+dry*.19,.068,.005)*ramp(K,2,3.8)*ramp(K,6,5.3)*ramp(abs(nx),.46,.82))
        crest=ramp(abs(np.cos(t)+.04*wash),.099,.006)*ramp(K,4.8,5.8)*ramp(K,8,7.4)*ramp(nx,.4,-.16)
        rim*=ramp(np.cos(4.4*K+.19)-.3*wash,-.28,.78)*.51
        rim=np.maximum(rim,crest*.46)
        rim=np.maximum(rim,ramp(abs(abs((t+pi)%(2*pi)-pi)-1.53+.034*wash),.091,.01)*ramp(K,4.3,5.1)*ramp(K,7.2,6.6)*ramp(np.cos(4*t+3*K)+wash,-.4,.6))
        rim=np.maximum(rim,ramp(abs(K-6.85-.4*l+.043*wash),.167,.043)*ramp(nz,.74,.97)*ramp(u,-.05,-.56)*.33)
        # Grazing accents broken across the silhouette of the load
        for t0,level,length in [(1.82,5.4,.43),(-1.73,4.36,.45),(.87,6.62,.42),(-.59,6.9,.34)]:
            delta=abs(((t-t0+pi)%(2*pi)-pi)+.11*(K-level)+.022*wash)
            hit=ramp(delta+.16*dry,.061,.009)*ramp(abs(K-level),length,.23)
            rim=np.maximum(rim,hit*.82)
        if flat:rim*=.81
        rim=np.maximum(rim,ramp(K+dry*2,10.55,10.96))
    elif zone.endswith('Top'):
        val=47+21*np.sin(t*(10 if 'sack' in zone else 8))+shadow*.28+13*wash+26*ramp(k%1,.58,.23)
    elif zone=='edge':val=232
    else:val=29+shadow*.41
    # Compact, tapered pulls of paper on the outward turn of a fold.
    # The centres are distributed between front and rear three-quarter views.
    accents=[]
    if zone.startswith('arm'):
        accents=[(1.34,1.22,.17,.89,-.11),(1.95,2.34,.14,.55,-.17),
                 (1.29,4.08,.12,.66,-.16),(1.24,7.57,.17,.95,.08),
                 (1.87,8.86,.13,.69,-.16)]
    if zone.startswith('leg'):
        accents=[(1.33,1.79,.14,.56,.035),(1.91,2.87,.16,.43,-.16),
                 (1.23,6.57,.19,.59,.045),(1.92,7.74,.18,.54,-.058)]
    if zone=='sack':
        accents=[(1.385,5.91,.05,.47,-.15),
                 (-1.63,5.58,.052,.41,-.08),(1.76,5.18,.041,.58,.06),
                 (-1.57,6.92,.083,.46,.48)]
    if zone=='head':
        accents=[(4.29,5.01,.124,.61,.28),(2.41,4.92,.12,.64,-.43)]
    for mid,level,width,length,slope in accents:
        shift=k-level
        tip=(t-mid+pi)%(2*pi)-pi-slope*shift
        dist=sq((tip/width+dry*2.06)) + sq(shift/length)
        spot=ramp(dist+wash*.33,1.42,.18)
        strength=.88 if zone.startswith("arm") and level<6 else (.43 if zone.startswith("leg") and level<4 else .61)
        rim=np.maximum(rim,strength*spot)
    val=np.clip(val+grain,10,242)
    rim=rim*ramp(wash+.18*speck+.017*grain,-.82,-.11)
    val=mix(val,white+speck*9,rim)
    rust=rust*(1-rim)*ramp(val,16,58)*ramp(val,214,153)
    return np.clip(np.stack((val*1.025+rust*42,val*.997-rust*10,val*.964-rust*28),1),3,255)
def bake(objects):
    load_art()
    sheet=np.zeros((1024,1024,3),np.float32)
    fill=np.zeros(sheet.shape[:2],bool)
    colored=area=0.
    for m in objects:
        g={}
        for j,(f,uv) in enumerate(zip(m.f,m.uv)):
            a,b,c=uv-.5
            mat=np.array([a-c,b-c]).T
            lo,hi=np.ceil(uv.min(0)-.5).astype(int),np.floor(uv.max(0)-.5).astype(int)
            y,x=np.mgrid[lo[1]:hi[1]+1,lo[0]:hi[0]+1].reshape(2,-1)
            ab=np.linalg.inv(mat)@(np.stack([x,y])-c[:,None])
            w=np.array([*ab,1-ab.sum(0)])
            sel=(w>=-1e-6).all(0)
            w=w[:,sel].T;x=x[sel];y=y[sel]
            if not len(w):continue
            aa,bb,cc=m.p[f]
            a=np.linalg.norm(np.cross(aa-cc,bb-cc))/len(w)*.5
            g.setdefault(m.zone[j],[]).append(np.column_stack((x,y,w@m.p[f],w@m.N[f],w@m.st[j],np.full(len(w),a))))
        for zone,blocks in g.items():
            A=np.concatenate(blocks)
            x,y=A[:,:2].astype(int).T
            n=A[:,5:8];n=n/np.maximum(1.e-6,np.linalg.norm(n,axis=1))[:,None]
            rgb=paint(zone,A[:,2:5],n,A[:,8:10])
            sheet[y,x]=rgb
            assert not fill[y,x].any(),zone
            fill[y,x]=True
            if m.name!='flat':
                area+=np.sum(A[:,10])
                colored+=np.sum(A[rgb[:,0]-rgb[:,2]>23,10])
    print('UV area',fill.mean(),'rust fraction by area >23',colored/area)
    for _ in range(7):
        m=fill.copy()
        for dim in [0,1]:
            for d in [-1,1]:
                mask=np.roll(m,d,dim)&~fill
                sheet[mask]=np.roll(sheet,d,dim)[mask];fill[mask]=True
    sheet[~fill]=[83,78,74]
    return sheet.astype(np.uint8)
if __name__=='__main__':
    from PIL import Image
    objs=allskins()
    Image.fromarray(bake(objs)).save('tmp/wash.jpg',quality=98,subsampling=0)
