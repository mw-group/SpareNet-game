"""Gouache and ink washes laid out in grain direction."""
from guide import *
def grain(u,t,seed=10):
    rng=np.random.default_rng(seed)
    z=0.
    for n,r in [(7,4),(16,4),(46,3),(93,2),(210,1.5)]:
        brush=rng.normal(size=(n,n))
        z+=r*sample(brush[:,:,None],u*n*.97,t*n*.97)[...,0]
    return z
def cloth(u,t,lum,glow=0):
    fabric=cloth.ref
    if u.shape[1]>600:
        x=(.03+.94*u-.031*t+.009*np.sin(8*t+12*u))
        weight=.65
    elif u.shape[1]<200:
        x=.064+.8*(t+.072*np.sin(5*u-1.5*t))
        weight=.62
    else:
        x=.21+.43*u+.09*t
        weight=.36
    z=sample(fabric,x*2171,(t if u.shape[1]>200 else u)*723)[...,0]-212
    # Keep dry marks on the wide wash, leave large intervals of plain paper.
    l=np.clip(lum+grain(u,t)*.58+weight*z*.346,127,231)
    return l[...,None]*v(1.02,.982,.956)+np.asarray(glow)[...,None]*v(40,12,-17)
def folds(u,t,n,jitter,wide=.08,seed=23):
    rng=np.random.default_rng(seed)
    a=0
    for i in range(n+1):
        p=(u-(i+.3*rng.uniform(-1,1))/n)*n+jitter*np.sin(t*rng.uniform(2,6)+i)
        fade=gauss((t-rng.random())/rng.uniform(.3,.82))
        width=wide*rng.uniform(.52,1.43)
        a+=fade*(rng.uniform(14,47)*gauss((p-.15)/.22)-rng.uniform(26,80)*gauss(p/width))
    return a
def robes(img):
    u,t=pixels(8,523,310,197)
    a=(u-.5)*2*pi
    front=gauss(a/1.25)
    shade=187+11*np.cos(a+.6)-31*gauss((t-.925)/.147)+16*gauss((t-.227)/.124)
    shade-=29*gauss((abs(a)-1.17)/.32)*gauss((t-.52)/.29)
    shade+=folds(u+.038*np.sin(2*a)*np.sin(4*t),t,13,.16,.205)*(.15+.25*t)
    shade+=12*gauss((abs(a)-1.26)/.29)*gauss((t-.205)/.16)
    # One overlap from the high notch, round the throat and diagonally
    # across the breast. Soft shadow on the lower edge of the facing.
    neck=.265-.052*np.cos(a*1.4)
    shade+=7*gauss((t-neck+.033)/.055)-14*gauss((t-neck)/.018)
    shade+=19*gauss((t-neck-.021)/.024)
    shade+=11*gauss((t-.036)/.022)
    line=a+2.34*np.maximum(0,t-.205)+.075*gauss((t-.244)/.057)
    shade-=39*gauss((line+.025)/.041)*smooth((.71-t)/.44)
    shade+=34*gauss((line-.036)/.043)*smooth((.71-t)/.44)
    shade-=24*gauss((a+.01)/.032)*gauss((t-.06)/.053)
    shade-=16*gauss((a-.64)/.64)*gauss((t-.055)/.109)
    img[523:720,8:318]=cloth(u,t,shade,front*gauss((t-.678)/.27)+.48*gauss((t-.07)/.12)*gauss((a+.65)/.53))
    # The facing is wider in the portrait than on the distant model.
    robe=img[523:720,8:318]
    collar=sample(xyz_img("refs/guide-face.jpg"),np.clip(400+a*126,152,519),np.clip(805+464*(t-.09)+38*a,701,883))
    collar=blend(collar,robe,smooth((abs(a)-.4)/1.27))
    robe[:]=blend(robe,collar,.53*smooth((.291-t)/.066))
    seam=a-.024+.12*smooth((t-.069)/.21)
    robe-=v(51,42,33)*(gauss(seam/.029)*smooth((.211-t)/.059))[...,None]
    robe+=v(14,10,8)*(gauss((seam+.05)/.032)*smooth((.22-t)/.061))[...,None]
    u,t=pixels(330,525,178,252)
    q=(u-.5)*2*pi
    # Inside elbow, softly curling ridges, deep unlit cuff interior.
    lum=186+15*np.cos(q-.36)+8*gauss((t-.23)/.31)
    lum-=22*gauss((abs(q)-2.72)/.5)*smooth((t-.28)/.51)
    cross=t*1.32+.112*np.sin(q+2*t)+.088*np.cos(q*2-.5*t)
    lum+=folds(u+.074*np.sin(q)*np.cos(t*5),t,7,.19,.215)*.31
    lum+=folds(cross,u,6,.11,.24,38)*.24
    lum+=17*gauss((q-1.33)/.46)*gauss((t-.7)/.28)
    lum+=13*gauss((t-.56)/.04)-12*gauss((t-.594)/.012)
    depth=smooth((t-.594)/.366)
    inside=183-43*depth+12*np.cos(q+.29)+12*np.sin(4*q+4*t)
    inside+=12*gauss((t-.645)/.034)+20*gauss((q+1.78)/.61)-16*gauss((q-1.96)/.38)
    inside+=folds(u+.033*np.sin(t*9+q),t,8,.19,.18)*.35
    lum=mix(lum,inside,smooth((t-.596)/.069))
    glow=1.48*gauss((q-.13)/1.85)*gauss((t-.665)/.213)
    img[525:777,330:508]=cloth(u,t,lum,glow)
    # Match the shoulder yoke to the armhole on both sides of the UV seam.
    arm=img[525:777,330:508]
    tone=v(203,196,190)
    arm[:]=blend(arm,tone,smooth((.21-t)/.16)*.98)
    u,t=pixels(8,523,310,197)
    d=np.maximum(abs(abs(u-.5)-.25)-.103,0)*310
    dz=np.maximum(abs(t*197-91)-28,0)
    robe[:]=blend(robe,tone,.98*smooth((19-np.hypot(d,dz))/18))
    u,t=pixels(8,790,657,227)
    a=u*2*pi-pi
    p=a+.059*np.sin(t*5+a*3)+.115*t
    lum=196+13*np.cos(a+.69)+4*t-37*gauss(t/.12)
    lum+=9*np.cos(7*p)+6*np.sin(5*a-1.8*t)
    lum+=folds(u+.019*np.sin(4*t+2*a),t,12,.116,.206,72)*.38
    lum+=folds(u,t,17,.12,.25,4)*.145
    lum+=12*gauss((abs(a+.51)-1.44)/.39)*gauss((t-.72)/.46)
    lum-=26*gauss((t-.998)/.042)+6*gauss((t-.89)/.08)
    lum+=9*gauss((a+.58*t)/.41)-6*gauss((a-.81)/.31)
    sweep=a-.1*t+.21*np.sin(3*t-.3)
    lum+=9*np.sin(9*sweep+.72)*gauss((t-.735)/.364)
    lum-=14*gauss((a-.62-.29*np.sin(t*3))/.169)*gauss((t-.68)/.31)
    lum+=7*gauss((t-.923)/.051)*np.sin(a*6)
    img[790:1017,8:665]=cloth(u,t,lum,.23*gauss((u-.5)/.082)*gauss(t/.19))
    u,t=pixels(686,963,330,48)
    img[963:1011,686:1016]=cloth(u,t,189+15*np.cos(6*t+15*u)+18*gauss((t-.1)/.13)+13*gauss((t-.9)/.16)+11*np.sin(20*u))
def hemp(u,t,n):
    wave=(u*n+.52*t)%1
    l=137+30*np.sin(t*pi)+24*np.sin(2*pi*wave)-27*gauss((wave-.77)/.128)
    return (l+9*np.sin(38*wave)+7*np.cos(71*wave)+18*gauss((t-.25)/.118))[...,None]*v(1.08,.944,.805)
def relics(img):
    u,t=pixels(524,654,492,40)
    img[654:694,524:1016]=hemp(u,t,48)
    u,t=pixels(534,706,66,67)
    img[706:773,534:600]=hemp(t,u,6)
    u,t=pixels(843,798,170,135)
    wind=(t*2.3+.4*np.sin(6.28*u)+.55*(u-.5))%1
    lit=117+30*np.cos(2*pi*(u-.46))+41*np.sin(wind*pi)+18*np.cos(13*wind+35*u)
    shadow=57*gauss((wind-.09)/.075)+41*gauss((t-.92)/.05)
    img[798:933,843:1013]=(lit+35*np.sin(4*pi*t)-shadow+grain(u,t))[...,None]*v(1.1,.946,.806)
    u,t=pixels(609,707,56,72)
    x=u*4%1
    light=smooth((np.abs(x-.5)-.32)/.06)+smooth((np.abs(t-.5)-.36)/.06)
    rune=gauss((x-.25)/.05)+gauss((x-.62)/.09)*gauss((t-.6)/.25)+gauss((t-.37)/.06)*gauss((x-.5)/.24)
    img[707:779,609:665]=v(151,48,26)+np.minimum(light,1)[...,None]*v(61,43,17)+rune[...,None]*v(54,36,15)
    u,t=pixels(814,218,199,151)
    a=(u-.5)*2*pi
    q=u*5%1
    ring=gauss((t-.103)/.018)+gauss((t-.205)/.014)+gauss((t-.848)/.02)
    l=42+11*np.cos(a)+34*gauss((a+.91)/.23)+57*ring+grain(u,t)
    l+=29*gauss((t-.128)/.032)+64*gauss((t-.303)/.016)+37*gauss((t-.791)/.015)
    iron=l[...,None]*v(1.14,.97,.80)
    # leadwork reflected from within the globe
    z=(t-.553)/.249
    heat=gauss((q-.5)/.45)*gauss(z/.94)
    glass=v(171,96,36)+heat[...,None]*v(167,125,80)+v(24,21,9)*np.cos(13*a)[...,None]
    glass+=v(42,38,29)*gauss((abs(q-.5)-.34)/.032)[...,None]*gauss(z/.51)[...,None]
    for i in range(5):
        x=(u*5-i-.5)*2+.076*np.sin(6*z)
        flame=gauss(x/(.086+.28*gauss((z-.295)/.27)))*gauss((z-.18)/.49)
        glass=blend(glass,v(255,255,225),sat(flame*2.9))
    for i in range(25):
        x,y=np.random.default_rng(i).random(2)
        glass+=gauss(np.hypot((x-u)*163,(y-t)*151)/1.23)[...,None]*v(114,110,87)
    ribs=smooth((np.abs(q-.5)-.418)/.046)
    glass=blend(glass,iron+v(17,11,4),ribs)
    img[218:369,814:1013]=blend(iron,glass,smooth((1-np.abs(z))/.073))
    u,t=pixels(695,714,78,74)
    img[714:788,695:773]=(47+58*gauss((u-.32)/.125)+14*np.cos(7*t)+grain(u,t))[...,None]*v(1.12,1,.83)
def anatomy(img):
    u,t=pixels(810,7,200,98)
    l=164+14*np.sin(u*6.283)+11*np.cos(u*12.57-2.3)+19*t+12*np.cos(u*31)*t**3
    l-=47*gauss(t/.21)+12*gauss((t-.95)/.15)
    l+=6*gauss((t-.64)/.33)*gauss((u-.2)/.28)*np.sin(20*pi*u+1)
    l+=14*gauss((u-.103-.16*t)/.112)*gauss((t-.78)/.4)
    l+=19*gauss((u-.123)/.069)
    l+=12*gauss((t-.8)/.18)*gauss((u-.29)/.17)
    l-=14*gauss((t-.55-.21*np.sin(u*6.28))/.046)*gauss((u-.71)/.14)
    l+=11*gauss((u-.09)/.047)
    bounce=gauss((u-.79)/.23)*smooth(t/.54)
    img[7:105,810:1010]=l[...,None]*v(1,.802,.677)+v(47,27,8)*bounce[...,None]
    img[7:105,810:1010]+=v(31,22,10)*(gauss((t-.77)/.33)*gauss((u-.063)/.09))[...,None]
    back=img[7:105,810:1010]
    broad=gauss((u-.28)/.28)
    tendons=gauss((t-.83)/.205)*broad
    back+=v(8,6,4)*(tendons*np.cos(20*pi*u+1.1*np.sin(5*t)))[...,None]
    back-=v(10,8,6)*(gauss((u-.277)/.19)*gauss((t-.69+.081*np.cos(12*u))/.061))[...,None]
    back[:]=blend(back,v(172,135,110)+v(24,20,19)*broad[...,None],.78*smooth((t-.78)/.17))
    for j in range(5):
        x=810+41*j
        u,t=pixels(x,109,36,95)
        l=159+23*np.cos((u-.115)*pi*2)+16*t-23*gauss(t/.19)
        l+=13*gauss((t-.48)/.048)+13*gauss((t-.74)/.037)
        l-=12*gauss((t-.55)/.037)+16*gauss((t-.794)/.033)
        nail=gauss(((u-.135)/.142)**2+((t-.862)/.132)**2)
        col=l[...,None]*v(1.10,.875,.714)+nail[...,None]*v(24,29,32)
        col+=v(25,15,2)*gauss((u-.66)/.28)[...,None]
        # Fuse the knuckles into the back of the hand. Darken the webs only.
        light=gauss((u-.22)/.202)
        base=v(170,134,110)+v(31,26,23)*light[...,None]
        base-=v(21,16,11)*(gauss((u-.47)/.065)+gauss((u-.98)/.063))[...,None]
        col=blend(base,col,smooth((t-.024)/.36))
        col+=v(19,9,-2)*(gauss((u-.67)/.28)*gauss((t-.63)/.39))[...,None]
        img[109:204,x:x+36]=col
    u,t=pixels(745,6,57,174)
    lum=174+36*np.cos((u-.42)*pi*2)-47*gauss(t/.19)
    lum-=18*gauss((t-.53)/.094)
    q=(u-.5)*1.45+.13*(t-.78)
    lum+=11*gauss((t-.735)/.058)
    for j in range(5):
        h=-.217+j*.099
        lum-=66*gauss((t-.91)/.121)*gauss((q-h)/.012)
        lum+=32*gauss((t-.92+.02*j)/.044)*gauss((q-h-.047)/.031)
    lum-=17*gauss((t-.957)/.02)
    img[6:180,745:802]=lum[...,None]*v(1,.835,.734)
def paint(meshes):
    img=np.full((1024,1024,3),-1.)
    paint_face(img,meshes[0])
    for i,c in enumerate([(44,35,29),(58,47,35),(160,137,110),(148,128,109),(127,43,28),(189,146,123)]):
        img[737:772,13+i*40:48+i*40]=c
    cut=paint_hair(img,meshes[2])
    cloth.ref=xyz_img("cloth.png")
    robes(img);relics(img);anatomy(img)
    if hasattr(meshes[0],'sleeves'):robe_glaze(img,meshes[0])
    u,t=pixels(681,789,151,159)
    img[789:948,681:832]=sample(xyz_img('plates.png'),368+(u*151-74.38)/.276,115+(t*159-1)/.284)
    pad(img)
    return img,cut



def robe_glaze(img,body):
    # A translucent layer of warm ink from the approved costume. Use the
    # actual lamp-pose positions on both sides of each stitched seam.
    import copy
    drape=copy.copy(body)
    drape.p=pose('lamp').skin(body)
    ref=xyz_img('refs/guide-figure.jpg')
    def paint(x,y,z,i,j):
        col=img[j,i].copy()
        a=abs(x)
        u=331+a*.449
        t=812-z*.455
        paper=sample(ref,u,t)
        lum=paper[:,0]
        soft=smooth((lum-138)/34)*smooth((232-lum)/26)*smooth((27-(lum-paper[:,2]))/15)
        shade=(lum-197)*soft
        axial=smooth((z-1132)/171)*smooth((1440-z)/83)
        if tag=='robe':
            seam=smooth((a-63)/57)*axial
            col=blend(col,v(186,178,172),.26*seam)
            warm=gauss((z-1236)/125)*gauss(x/128)*smooth(-y/58)
            col+=v(17,6,-4)*warm[:,None]
            sidefold=gauss((a-85-.14*(z-1186))/19)*smooth((-y-20)/52)
            col-=v(19,16,13)*(sidefold*gauss((z-1233)/104))[:,None]
            col-=v(13,10,9)*(gauss((z-1101)/48)*gauss(x/97)*smooth(-y/70))[:,None]
        elif tag=='sleeve':
            seam=smooth((a-63)/57)*axial
            col=blend(col,v(186,178,172),.26*seam)
            warm=gauss((z-1176)/104)*gauss((a-109)/94)*smooth((-y-112)/146)
            col+=v(35,16,-1)*warm[:,None]
            # Soft reflected lantern light across the upper turn of the cuff.
            fold=(a-135)+.29*(z-1091)+.0012*(z-1091)**2
            foldlight=gauss((fold-29)/23)-.93*gauss((fold+3)/16)
            col+=v(13,11,9)*(foldlight*gauss((z-1051)/154)*smooth((-y-90)/120))[:,None]
            col-=v(12,10,8)*(gauss((z-1273)/128)*gauss((a-139)/25))[:,None]
            col+=v(9,8,6)*(gauss((a-166)/36)*gauss((z-1355)/92))[:,None]
            col+=v(12,10,9)*(gauss((a-218)/71)*gauss((z-946)/213))[:,None]
        else:
            # Sample both sides of the sweeping skirt, excluding the feet and lamp.
            paper=sample(ref,330+.437*x,t-6)
            lum=paper[:,0]
            soft=smooth((lum-130)/38)*smooth((240-lum)/31)*smooth((31-(lum-paper[:,2]))/16)
            shade=(lum-193)*soft
            col-=v(13,12,10)*(smooth((y+16)/135)*smooth((430-z)/129))[:,None]
        if tag in ('sleeve','robe'):
            # One continuous wash across the seam, down from the shoulder
            # into the fold behind the forearm.
            arm=smooth((a-55)/42)*smooth((181-a)/47)
            mask=arm*smooth((1436-z)/69)*smooth((z-1170)/70)
            warm=smooth((-y-15)/51)*gauss((a-58)/59)*gauss((z-1220)/98)
            tint=v(201,194,188)+v(30,9,-8)*warm[:,None]
            col=blend(col,tint,.89*mask)
            turn=a+.246*(z-1317)+6*np.sin(z/31)
            shade_arm=gauss((z-1263)/112)*smooth((a-71)/48)
            crease=11*gauss((turn-142)/13)-14*gauss((turn-121)/16)
            crease+=8*gauss((turn-171)/15)-9*gauss((turn-155)/10)
            col+=v(1,.96,.9)*(shade_arm*crease)[:,None]
        return col+v(.47,.44,.41)*(shade*smooth((1450-z)/121))[:,None]
    for tag in ('robe','sleeve','skirt'):
        before=img[645:700,520:].copy()
        bake_faces(drape,tag,paint,img)
        img[645:700,520:]=before
