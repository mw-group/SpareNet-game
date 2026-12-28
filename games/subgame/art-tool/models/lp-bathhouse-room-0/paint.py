"""Paint in local surface coordinates. Texture charts are in pixels, including a six pixel
dilation on each side. All colors in this file are display (sRGB) pigments."""
import numpy as np, json, math
from PIL import Image, ImageDraw, ImageFilter
from math import pi,tau
from numpy import sin,cos,abs,sqrt,exp,minimum as mn,maximum as mx
rng=np.random.default_rng(2745)
S=2
book={}
pages=[Image.new('RGB',(2048,2048),(108,56,36)),Image.new('RGB',(1024,512),(255,202,103))]
def sat(a):return np.clip(a,0,1)
def sm(a):
    a=sat(a); return a*a*(3-2*a)
def G(x):return exp(-x*x)
def line(r,w,b=.002):return sm((w+b/2-abs(r))/b)
def box(x,y,w,h,r=0):
    a,b=abs(x)-w+r,abs(y)-h+r
    return mn(mx(a,b),0)+sqrt(mx(0,a)**2+mx(0,b)**2)-r
def rgb(c):
    if isinstance(c,str):return np.array(list(bytes.fromhex(c)),np.float32)
    return np.array(c,np.float32)
def mix(a,b,k):
    if isinstance(a,str):a=rgb(a)
    if isinstance(b,str):b=rgb(b)
    return a+(b-a)*sat(k)[...,None]
def add(c,v,w=(1,.85,.61)):return c+v[...,None]*rgb(w)
def mul(c,v):return c*v[...,None]
def noise(col=1,row=1):
    a=rng.standard_normal((int(row),int(col)),dtype=np.float32)
    return np.asarray(Image.fromarray(a).resize((W,H),Image.Resampling.BICUBIC))
def fiber(c,k=1.0):
    return add(c,k*(noise(W,H)*3.7+noise(W//4,H//4)*1.6),[1,1,1])
def chart(name,x,y,w,h,page=0):
    global u,v,U,V,W,H,loc
    gap=6
    W,H=(w-2*gap)*S,(h-2*gap)*S
    U,V=np.meshgrid((np.arange(W,dtype='f')+.5)/W,(np.arange(H,dtype='f')+.5)/H)
    u,v=U,V
    for (a,b,i,j,p) in book.values():
        if p==page:assert x+w<=a-gap or x>=a+i+gap or y+h<=b-gap or y>=b+j+gap,name
    assert x+w<=pages[page].width and y+h<=pages[page].height,name
    loc=book[name]=[x+gap,y+gap,w-2*gap,h-2*gap,page]
def save(c):
    x,y,w,h,p=loc
    im=Image.fromarray(np.uint8(np.clip(c[::-1]+.5,0,255))).resize((w,h),Image.Resampling.LANCZOS)
    a=np.pad(np.asarray(im),((6,6),(6,6),(0,0)),mode='edge')
    pages[p].paste(Image.fromarray(a),(x-6,y-6))
def disk(x,y,r):return sm((r+.002-sqrt(x*x+y*y))/.004)
def crest(x,y): # the bathhouse guest's five circles
    return mx(disk(x,y,.455),disk(abs(x)-.56,abs(y)-.56,.233))
def steam(x,y):
    bowl=sm((1.-(x/.93)**2-((y+.38)/.52)**2)*55)*sm(((x/.81)**2+((y+.236)/.392)**2-1)*55)*sm((.08-y)*40)
    a=0
    for t in (-1,0,1):
        f=(y+.28)/ (1.25-.19*abs(t))
        b=x-t*.41+.081*sin(f*tau)
        a=mx(a,line(b,.101*mx(0,sin(pi*sat(f)))**.63,.007)*sm(f*40)*sm((1-f)*40))
    return mx(a,bowl)
def waves(x,y,n=3,l=.044):
    # overlapping seigaiha fans
    ans=0.
    for i in range(n):
        h=y-i*.45
        d=sqrt(((x+.5*(i%2)+.5)%1-.5)**2+h*h)
        ar=sm((.68-d)*150)*sm(h*120)
        wave=mx(mx(line(d-.637,l*.65,.008),line(d-.47,l*.45,.008)),line(d-.31,l*.55,.008))
        ans=ans*(1-ar)+ar*wave
    return ans
def grain(x,y,scale=1):
    # slow bent cathedral grain and shorter wavy sap lines, x across grain in metres
    a=noise(max(3,int(W/28)),max(3,int(H/125)))
    b=noise(max(4,int(W/13)),max(4,int(H/76)))
    l=x+sin(y*5.6+x*15)*.004+sin(x*49+sin(y*3)+y*3.4)*.004+.0016*a
    ring=70*l+1.5*sin(y*2+x*11)+.28*b
    var=4.6*sin(22*l+sin(y*4))+3.3*a+2.2*b+3.3*sin(ring)+2.5*sin(2*ring+.75)
    var+=(-15*G((sin(1.7*ring)-.99)/.18)+6*G((sin(1.7*ring-.83)-.99)/.35))*sat(.59+b*.39)
    var+=(-10*G((sin(324*l+.26*b)-.96)/.16)+6*G((sin(324*l-.9)-.96)/.17))*sat(a+.25)
    var+=2.9*noise(W//3,max(4,H//32))
    return var*scale
def ao(c,d,r=.25,s=1):
    a=.44*G(mx(0,d)/.038)+.35*G(mx(0,d)/r)+.22*G(mx(0,d)/(r*2.2))
    return mix(c,'351a26',a*s)
def lit(c,x,y):
    r=x*x+y*y
    return add(c,exp(-r*2)*58+exp(-r*.65)*35,[1,.69,.22])
def floor():
    chart('floor',0,0,1024,896)
    x=(u-.5)*8.96;y=v*7.596
    xx=abs(x);j=np.floor(x/.24+.5).astype(int);a=x/.24+.5-j
    yy=y+np.sign(j)*((abs(j)%3)*.8+.4)+1.2*(j==0)
    b=yy%2.4;k=np.floor(yy/2.4).astype(int)
    key=np.where(k<0,(-j+20)*9-k-1,(j+20)*9+k)
    shade=rng.uniform(-16,16,440).astype('f')[key]
    # lines of grain curving around small knots
    dy=(b-.42-rng.random(440).astype('f')[key]*1.51)
    dx=(a-.18-rng.random(440).astype('f')[key]*.64)*.24
    r=sqrt(dx*dx+(dy*.34)**2)
    warp=G(r/.073)*dx
    g=grain(x+warp*.83,y,.84)+shade
    g+=(sin(182*r)*12-2)*G(r/.047)-42*G(r/.017)+12*G((r-.021)/.006)
    e=mn(mn(a,1-a)*.24,mn(b,2.4-b))
    g+=-19*G(e/.02)-62*G(e/.0047)+28*G((e-.009)/.0045)
    g+=10*sin(a*pi)+2.5*sin(a*tau)+4*noise(6,8)
    g-=25*disk((abs(a-.5)-.313)*.24,mn(b,2.4-b)-.035,.009)
    c=add(rgb('b77146'),g)
    c=add(c,(noise(11,6)*4+8*G(x/2)+10*cos(y*1.9)))
    # pools of late-afternoon light and broken golden reflections
    p=y+.46*x+.22
    sun=sm((1.65-abs((p+2.5)%5-2.5))/.46)
    sun*=.77+.23*sm((abs((p+.45)%1.22-.61)-.031)/.13)
    c=add(c,(33*sun+7)*sm((y-.3)/.8),(1,1,.64))
    c=add(c,(G((x-2.25)/.65)+G((x+2.25)/.65))*(16+13*sin(a*pi)+5*noise(40,3)),(1,1,.7))
    c=add(c,15*G((y-5.2)/1.55)+10*G((y-7.45)/.43))
    c=ao(c,box(x,y,1.50,3.5,.04),.094,.9)
    c=ao(c,box(xx-3.55,y,1.,4.5),.22,.83)
    c=lit(c,x+3,y-4.7)
    for sign in (-1,1):
        c=ao(c,box(x-2.72*sign,y-6.2,.12,.12),.22,.95)
        c=ao(c,box(x+1.95+.5*sign,y-6.2,.035,.18),.093,.75)
    c=ao(c,box(x+1.95,y-6.2,.56,.146),.25,.66)
    c=ao(c,box(x-1.95,y-6.30,.53,.239),.27,1)
    c=ao(c,box(x+3,y-4.70,.173,.173),.116,1)
    # polish and lamp reflections in the long walkway
    c=c*rgb([.958,.916,.91])
    c=add(c,(G((x+2.28)/.21)*G((y-1.6)/.88)+G((x+2.68)/.23)*G((y-4.85)/1.32)+G((x-2.31)/.34)*G((y-5.60)/.83))*(36+14*sin(a*pi)+7*noise(90,8)),(1,1,.61))
    c=mix(c,c[:,::-1],.5*G(y/.25))
    c=add(c,-14*G((7.596-y)/.041)+22*G((7.583-y)/.008))
    save(fiber(c,.88))
def tatami():
    chart('tatami',1024,0,320,1448)
    x=(u-.5)*1.84;y=(v-.5)*8.84
    p=y+4.45
    dy=abs(p%1.78-.89)
    dx=abs(x)
    grain=sin(310*x+.34*sin(y*93))*(5+2*cos(31*y))+2*sin(164*y)+3*sin(57*y)+3*noise(7,188)+2.6*noise(200,14)
    c=add(rgb('d5b974'),grain+9*sin(y*3.53+1)+6*cos(y*1.7)+11*G(x/.78))
    c=add(c,19*sm((1.25-abs((y-.42*x+1.65)%3.1-1.55))/.3))
    # deep green stitched brocade tape
    d=mn(.89-dy,.969-dx)
    c=add(c,-40*G((d-.038)/.014)-16*G((d-.044)/.041))
    tape=add(rgb('28514b'),7*sin(y*3.6)+8*cos(46*x)+grain*.52)
    tape=add(tape,73*line(d-.033,.003)+40*line(d-.012,.002)+19*line(d-.006,.001))
    tape=add(tape,36*line(abs(d-.020)+abs((x+.0125)%.025-.0125)-.009,.002))
    c=mix(c,tape,sm((.041-d)/.002))
    c=add(c,-12*G((.92-dx)/.03))
    c=ao(c,x+.92,.195,.81)
    c=lit(c,x-.54,y-1.60)
    c=lit(c,x-.54,y-4.70)
    for oy in (0,3.1,-3.1):
        c=ao(c,box(x-.82,y-oy,.095,.095),.19,.96)
        c=ao(c,box(x-.71,y-oy+.09,.081,.078),.16,.32)
    c=ao(c,box(x-.54,y-1.60,.177,.177,.025),.051,.77)
    c=ao(c,box(x-.50,y-1.54,.16,.17,.022),.128,.33)
    c=add(c,-30*sm((.31-abs((y+x*.37+.19)%2.95-1.475))/.16)*sm((.8-x)*1.5),(.78,.79,.58))
    c=ao(c,box(x+.06,y-3.1,.24,.24,.04),.16,1)
    save(fiber(c))
def rug():
    chart('rug',1344,0,352,808)
    x=u*1.5;y=v*3.5
    t=1.5-x;l=3.5-y;d=mn(t,l)
    n=noise(12,26)+noise(26,65)*.43
    # deep plum field with a jacquard trellis
    c=add(rgb('403759'),2*n+8*cos(x*2)+4*sin(y*3)+4*G((x-.58)/.5),(1,.86,1))
    def grid(x):return abs((x+.25)%.50-.25)
    a,b=grid(x+y),grid(x-y)
    c=add(c,6*line(mn(a,b),.006)+8*line(mx(a,b),.023),(.87,.81,1))
    c=add(c,-11*G((d-.21)/.069)+2*sin(x*3))
    c=mix(c,'2b294b',sm((.192-d)*180)*.84)
    gold=add(rgb('dd9953'),11*n+18*cos(x*5-y*3))
    gold=add(gold,30*G((d-.099)/.007)+22*G((d-.145)/.004))
    edge=mx(mx(line(d-.102,.016),line(d-.146,.005)),line(d-.05,.004))
    c=mix(c,gold,edge)
    c=add(c,36*line(d-.069,.009)*line(abs(((x+y)*116)%2-1),.45))
    c=add(c,15*line(d-.022,.007)-30*G(d/.013))
    # roundels set in gold tipped indigo lozenges
    py=abs((y+.375)%.75-.375)
    h=abs(x-1.14)+py
    c=mix(c,'6b5874',sm((.18-h)*240)*.8)
    c=mix(c,gold,.70*line(h-.178,.005)+.58*line(h-.146,.004))
    c=mix(c,gold,crest((x-1.14)*10.7,py*10.7)*.88)
    c=mix(c,gold,line(abs(x-1.14)+abs(py-.375),.034)*.82)
    # seigaiha at both short ends, two tiers
    z=(l-.181)/.577
    f=waves(x/.585,z,2,.037)*sm((t-.187)*140)*sm((.98-x)*12)
    c=mix(c,gold,f*(.78-.38*sat(z)))
    c=add(c,2*sin(x*305)+2*sin(y*507))
    save(fiber(c))
def flags():
    for i in range(4):
        chart('flag'+str(i),i*256,896,256,256)
        x=u-.5
        h=v+.021*cos(x*6)+.005*sin(u*19)
        # double scattering at the folded edges
        folds=sin(u*11+v*2+i*3)+.45*cos(u*18-v*2)
        d=mn(u,1-u)
        c=mix('19305f','3c68a6',sm(v*1.8))
        c=mix(c,'162859',v**3*.89+.68*G((1-v)/.12))
        c=add(c,folds*7+6*noise(9,4)+6*sin(22*x+v)*v*v,[.71,.94,1.31])
        c=add(c,8*G((h-.24)/.008))
        icon=steam(x*3.26,(v-.553)*3.34) if i==0 else crest(x*3.94,(v-.555)*3.87) if i==1 else 0*u
        wave=waves(u*2.5,(h+.087)*6,3,.060)
        # two plain panels, ghost diamond & gold stars
        if i>=2:
            z=abs(x)+abs(v-.54)
            c=mix(c,'90bedb',.22*line(z-.205,.008))
            icon=sm((.112-z)*110)*.88
            icon=mx(icon,sm((.032-abs(abs(x)-.204)-abs(v-.54))*110))
        c=mix(c,'93badd',wave*.79)
        c=add(c,-27*line(h-.084,.017))
        c=mix(c,'f6b853',line(h-.088,.012)+line(h-.049,.004))
        c=mix(c,'ffefcf' if i<2 else 'ffc057',icon)
        c=add(c,(folds*6-19*G(d/.017)+12*G((d-.019)/.007)+6*line(d-.039,.003)+5*line(v-.9,.004)+4*line(h-.032,.003)))
        c=add(c,-30*G((1-v)/.08)-15*G(v/.01)+3.2*noise(180,7)+2*sin(v*650))
        save(fiber(c,.84))
def bend(z,n,rad=.1):
    return sm((n+rad/2-z)/rad)
def relief(c,D,gold=False):
    # painted chisel cut, warm upper reflection and dark undercut
    gy,gx=np.gradient(D)
    a=(gy-gx*.55)/mx(1e-7,sqrt(gy*gy+gx*gx))
    c=add(c,-54*G((D-.014)/.024)-28*G((D-.002)/.006))
    if gold:c=mix(c,metal(U,V),sm(-D/.008))
    c=add(c,(a*74+7)*G((D+.012)/.009)+a*23*G((D+.027)/.013))
    return c
def metal(x,y):
    k=sin(x*11+y*1.9)
    c=mix('834226','efac4c',sm(y*1.3)+.14*sin(x*16+y*4))
    return add(c,27*k+32*G((k-.97)/.21)+25*G((y-.15)/.035)+24*G((x-.4)/.02))
def woodwork():
    chart('panels',1696,0,352,808)
    x=v*3;z=u
    edge=abs((x+.125)%.25-.125)
    border=mn(x,3-x)
    b=mn(z,1-z)
    g=grain(x,z)
    c=add(rgb('ae6236'),g+6*cos(z*3)+7*sin(x*22)+17*G((x-1.45)/.76)+10*z)
    c=add(c,-65*G(edge/.005)+21*G((edge-.011)/.006)-13*G(edge/.024))
    c=add(c,-40*G(b/.089)-47*G(border/.02)-24*G(b/.024))
    c=add(c,18*G((z-.061)/.007)-45*line(z-.05,.006))
    c=add(c,-16*disk(edge-.044,abs(z-.5)-.38,.006))
    c=ao(c,z,.15,.52)
    c=add(c,-17*G((1-z)/.143)+6*sin(z*2.+x*3.))
    save(fiber(c))
    # timber faces run vertically on the atlas. Width includes stained bevel glints.
    for i in range(4):
        chart('post'+str(i),i*96,1152,96,640)
        x=u*.17;z=v*2.4
        d=mn(u,1-u)
        g=grain(x+.02*i,z)+5*sin(v*12+i)+6*noise(3,5)
        a=mx(.0,sin((i+1)*1.3+v*4))*14
        c=add(rgb(['a35431','844125','b96837','8f462a'][i]),g+a+14*G((v-.59)/.34))
        c=add(c,12*G((v-.29)/.12)-9*G((v-.75)/.23)+9*G((u-.8)/.21))
        c=add(c,29*G((u-.064)/.041)+15*G((u-.938)/.025)-25*G(d/.016))
        c=add(c,-39*G(v/.092)-45*G((1-v)/.16)-21*G((1-v)/.028))
        c=add(c,19*G((v-.026)/.008)-31*G((v-.018)/.0045))
        save(fiber(c))
    for i in range(3):
        chart('beam'+str(i),384+i*112,1152,112,640)
        x=u*.22
        d=mn(u,1-u); e=mn(v,1-v)
        g=grain(x+i*.17,v*2.92)+5*sin(v*17+i)
        c=add(rgb(['ad5c2e','72371f','93472a'][i]),g+15*G((u-.73)/.33))
        c=add(c,-34*G(e/.073)-23*G(e/.021)-19*G(d/.014)+33*G((u-.939)/.036)+16*G((u-.056)/.029))
        c=add(c,18*G((u-.146)/.011)-37*line(u-.132,.008))
        save(fiber(c))
    chart('step',720,1152,96,640)
    c=add(rgb('93502f'),grain(u*.24,v*2.7)+7*sin(v*15)-36*G(u/.24)+9*u)
    c=add(c,-24*G((u-.83)/.061)+37*line(u-.897,.023)+17*line(u-.74,.008)-33*line(u-.704,.02)+36*G((1-u)/.029))
    save(fiber(c))
    for i in range(2):
        chart(['cedar','shadow'][i],816+i*104,1152,104,640)
        c=add(rgb(['d38544','6e3624'][i]),grain(u*.25,v*2.4)+14*u+9*sin(12*v))
        c=add(c,25*G((u-.91)/.06)-31*G(u/.03)-8*G((1-u)/.018))
        save(fiber(c))
    for i in range(3):
        chart(['kiku','foot','bronze'][i],i*192,1792,192,176)
        x=u-.5;y=v-.5
        d=mn(.5-abs(x),.5-abs(y))
        c=metal(u,v) if i!=1 else add(rgb('663627'),grain(u*.3,v*.22)+28*v)
        c=add(c,-38*G(d/.035)+43*G((d-.046)/.012)-20*line(d-.086,.005))
        if i==1:c=add(c,-44*G(v/.12)-26*G((v-1)/.12))
        riv=sqrt((abs(x)-.34)**2+(abs(y)-.34)**2)-.038
        c=relief(c,riv,True)
        if i!=2:
            q=sqrt(x*x+y*y)
            a=sqrt((abs(x)-.145)**2+(abs(y)-.145)**2)
            c=relief(c,mn(q-.117,a-.061),True)
        save(fiber(c))
    chart('gold',576,1792,192,96)
    c=add(metal(u,v),-36*G(v/.067)+31*G((v-.904)/.041))
    save(fiber(c))
    chart('stone',576,1888,192,80)
    c=add(rgb('796567'),noise(9,7)*7+22*v-34*G(v/.12)+36*G((v-.862)/.054))
    save(fiber(c,2.2))
    chart('end',768,1792,128,176)
    r=sqrt((u-.42)**2+((v-.55)*1.22)**2)
    c=add(rgb('ad6137'),5*sin(r*98+noise(7,7))+6*noise(5,5)+18*v)
    save(fiber(c))
    chart('leg',896,1792,128,176)
    c=add(rgb('a45830'),grain(u*.26,v*.4)+17*sin(u*pi))
    c=add(c,-51*G(v/.174)-52*G((1-v)/.18)+15*G((u-.05)/.036))
    save(fiber(c))
    for i,k in enumerate(['edge','teaedge','rugedge','char','rim','cord','ivory','ink']):
        chart(k,i*128,1968,128,80)
        c=add(rgb(['c9773e','852e24','352642','4a2521','e8ac63','723820','ffe0ac','293958'][i]),8*noise(6,4)+20*v-19*G(v/.14)+34*G((v-.86)/.05))
        save(fiber(c))
def cabinet():
    chart('cabinet',1344,808,352,288)
    x=u-.5;y=v-.5
    d=box(x,y,.426,.418,.024)
    c=add(rgb('a55631'),grain(u,v*.76)+15*v-39*G(v/.136)-42*G((1-v)/.091))
    a=abs(x)
    b=box(a-.214,y,.208,.405,.018)
    c=add(c,-30*G(d/.026)+15*G((d-.029)/.008)-18*line(d-.045,.006))
    dr=add(rgb('b76838'),grain(u,v*.76)+17*G(y/.27)-28*G((a-.216)/.16)*G((y-.39)/.095))
    p=box(a-.214,y,.172,.355,.012)
    dr=add(dr,-28*G(p/.014)+21*G((p-.016)/.008)-32*G((p+.018)/.016))
    dr=add(dr,-40*G((a-.214)/.2)*G((y-.36)/.183))
    # rail joints, key escutcheons and cast brass pull rings
    c=mix(c,dr,sm(-b/.007))
    c=add(c,-44*G(b/.008)+27*G((b+.013)/.009))
    c=add(c,-59*G(a/.007))
    ax=(a-.092)*1.27
    ay=y-.126
    dist=sqrt(ax*ax+ay*ay)
    c=relief(c,dist-.082)
    c=add(c,-55*G((sqrt(ax*ax+(ay+.083)**2)-.061)/.02))
    c=relief(c,mn(abs(sqrt(ax*ax+(ay+.062)**2)-.065)-.013,dist-.038),True)
    c=add(c,48*disk(ax-.009,ay-.018,.01))
    save(fiber(c))
    chart('side',1696,808,176,288)
    d=box(u-.5,v-.5,.40,.423,.025)
    c=add(rgb('904528'),grain(u*.5,v*.8)+8*v-39*G(v/.14)-42*G((1-v)/.071))
    c=add(c,-33*G(d/.016)+16*G((d-.024)/.012))
    save(fiber(c))
    chart('bucket',1872,808,176,288)
    a=abs((u*6+.5)%1-.5)
    c=add(rgb('da9047'),grain(u*.5,v*.17)-45*G(a/.043)+12*G((a-.069)/.04)+37*v+19*sin(u*tau)-24*G(v/.146))
    c=add(c,-41*G((abs(v-.51)-.267)/.074)-41*G(v/.137))
    c=mix(c,add(metal(u,(v*2)%1),-26+u*4),line(abs(v-.51)-.267,.057))
    c=add(c,55*line(abs(v-.537)-.267,.009))
    save(fiber(c))
    for i in range(2):
        chart(['desk','bench'][i],1344+i*384,1096,[384,320][i],[192,128][i])
        x=(u-.5)*[1.16,1.26][i];y=(v-.5)*[.54,.38][i]
        c=add(rgb('e4a058'),grain(y,x)*.84+9*v+6*sin(x*7))
        c=add(c,-18*line(abs(v-.5)-.1667,.005)+15*line(abs(v-.495)-.165,.004))
        c=ao(c,box(x-[-.35,-.25][i],y,.163,.116,.03),.049,.76)
        if i:
            c=ao(c,sqrt((x-.35)**2+y*y)-.123,.066,.80)
        else:
            for k,(a,b) in enumerate(bottles):
                c=ao(c,sqrt((x-a)**2+(y-b)**2)-.036,.039,.8)
        save(fiber(c))
    chart('tray',1344,1288,160,160)
    d=box(u-.5,v-.5,.448,.448,.085);r=sqrt((u-.5)**2+(v-.5)**2)
    c=add(rgb('a64022'),grain(v*.5,u*.5)*.69+16*u+14*v-30*G(d/.033)+54*line(d,.0065))
    save(fiber(ao(c,r-.073,.089)))
    chart('pailin',1504,1288,160,160)
    r=sqrt((u-.5)**2+(v-.5)**2)
    c=add(rgb('bd7132'),grain(u*.3,v*.3)-62*G((r-.49)/.15)-23*line(abs(u-.5)-.18,.008))
    save(fiber(c))
    chart('tea',1664,1288,160,160)
    r=sqrt((u-.5)**2+(v-.5)**2)
    c=add(rgb('703216'),40*v-38*G((r-.49)/.067)+26*G(r/.42))
    c=add(c,121*line(r-.413,.017)*sm((u-.42)*8)*sm((v-.54)*6)+135*disk(u-.36,v-.86,.032))
    save(fiber(c))
    chart('apron',1728,1224,320,64)
    c=add(rgb('b26334'),grain(v*.18,u*1.1)-41*G((v-1)/.31)-24*G(mn(u,1-u)/.047)+31*G(v/.065))
    save(fiber(c))
    chart('rimwood',1824,1288,224,160)
    c=add(rgb('d17a3b'),grain(v*.13,u*.8)*.81+25*v+18*line(v-.911,.016)-24*G(v/.084))
    save(fiber(c))
bottles=[(.40,-.08),(.284,.058),(.166,-.08),(.048,.058),(-.066,-.08),(-.105,.077)]
def goods():
    cabinet()
    for i in range(3):
        for j,name in enumerate(['fold','terry']):
            chart(name+str(i),1024+256*i,1448+j*86,[256,256][j],[86,178][j])
            x=u-.5
            c=rgb(['fff7dd','89bfef','ff9982'][i])
            s=['3469b1','f7f0cd','fff1cd'][i]
            d=abs(abs(x)-.345)
            c=mix(c,s,line(d-.035,.019)+.63*line(d-.071,.006))
            if not j:
                c=add(c,-62*G(v/.25)+11*G((v-.75)/.17)-29*G((1-v)/.09)-29*G((abs(x)-.5)/.080),[.88,1.13,1])
                c=add(c,-36*line(v-.46-.061*sin(x*6.4),.046)*sm((.4-abs(x))/.09))
            else:
                c=add(c,-19*G((abs(x)-.48)/.054)-20*G(mn(v,1-v)/.056)+3*noise(9,6),[.75,1,1.12])
                c=add(c,-12*line(mn(v,1-v)-.079,.008))
            save(fiber(c,1.84))
    chart('cup',1792,1448,256,264)
    c=mix('142641','497fa2',sm(v))
    c=add(c,16*sin(7*u)+20*G((u-.21)/.048)+8*sin(u*71)+4*noise(30,2),(.86,1,1))
    c=mix(c,'f8eacd',waves(3*u,(v-.072)*4,2,.059)*.88+line(v-.784,.019)+line(v-.852,.009)+crest((u-.5)*5.3,(v-.57)*7))
    c=add(c,91*G((u-.21)/.022)*G((v-.722)/.177))
    save(fiber(c))
    for i in range(4):
        chart('milk'+str(i),1024+i*256,1712,256,224)
        x=u-.5
        c=rgb(['fff6d7','dea46d','ffe3da','fff4db'][i])
        d=['3672be','7b3626','dd5246','df4637'][i]
        c=add(c,-24-30*cos(u*tau)-55*G(v/.11)+16*G((v-.747)/.12)-36*G((v-.964)/.06),(.78,.97,1))
        c=mix(c,d,line(abs(v-.456)-.222,.009))
        c=mix(c,d,disk(x*1.71,v-.451,.175))
        c=mix(c,'fff6ce',crest(x*13.3,(v-.47)*7.86))
        c=add(c,69*G((x+.206)/.027)*G((v-.491)/.31)+91*G((x+.164)/.022)*G((v-.764)/.033))
        save(fiber(c))
    for i in range(2):
        chart('cap'+str(i),1024+i*256,1936,256,112)
        c=add(rgb(['255daa','ca3929'][i]),22*sin(u*tau)+25*v+13*sin(100*u)-22*G(v/.158)+54*G((v-.86)/.061))
        save(fiber(c))
    chart('lattice',1536,1936,256,112)
    c=add(rgb('4a2420'),grain(u*.04,v*.45)+28*sin(u*pi)+15*G((u-.08)/.03)+25*G((1-u)/.172))
    save(fiber(c))
    chart('lacquer',1792,1936,256,112)
    c=add(rgb('672922'),8*noise(16,4)+9*sin(11*u)+42*G((v-.825)/.039)-32*G(v/.087))
    save(fiber(c))
def lanterns():
    chart('globe',0,0,672,512,1)
    x=u-.5;y=v-.5
    a=abs((v*17+.5)%1-.5)
    c=mix('ff9b36','fff7bd',1.-(2*y)**2-.075*cos(x*tau*2))
    c=add(c,-40*G((abs(y)-.5)/.080)+10*sin(u*tau)-18*G((y+.25)/.15))
    c=add(c,-28*G(a/.073)+16*G((a-.134)/.13),(.75,1,.75))
    mask=steam(x*4.84,y*3.61)
    c=mix(c,add(rgb('54303a'),5*noise(18,9)+11*sin(v*71)),mask)
    save(fiber(c,1.7))
    chart('paper',672,0,352,512,1)
    x=u-.5;y=v-.5
    e=mn(.5-abs(x),.5-abs(y))
    c=mix('ff9f31','fffac1',sm(e*3.6)+.22*cos(y*4))
    c=add(c,-56*G(e/.072)-42*G((v-.61)/.034))
    c=add(c,noise(10,15)*2.5+noise(70,7)*1.6)
    c=mix(c,'e7842a',.53*waves(u*2,v*5.5+.11,2,.051)*sm((e-.062)/.03))
    # a faint wax-resist mon on handmade lantern paper
    c=mix(c,'ffc264',crest(x*3.65,(y+.128)*5.88)*.72)
    save(fiber(c,1.74))
if __name__=='__main__':
    floor();rug();tatami();flags();woodwork();goods();lanterns()
    for i,a in enumerate(pages):a.save('tmp/onsen%d.jpg'%i,quality=97,subsampling=0)
    json.dump(book,open('tmp/charts.json','w'))
