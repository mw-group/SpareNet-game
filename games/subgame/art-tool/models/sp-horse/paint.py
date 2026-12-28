import time
from numpy import sin as sn,cos as cs,sqrt as sq,exp as ex,absolute as ab
def flat(x):return np.clip(x,0,1)
def sm(a,b,x):
    s=flat((x-a)/(b-a));return s*s*(3-2*s)
def blur(x,w=1):return ex(-(x/w)**2)
def blend(a,b,t):
    t=np.asarray(t)[...,None]
    return np.asarray(a)*(1-t)+np.asarray(b)*t
def rgb(r):return np.frombuffer(bytes.fromhex(r),np.uint8).astype(float)
def gray(v):return np.asarray(v)[...,None]
def paint(a,r,f):return blend(a,rgb(r),f)
def hashval(x,y):
    return (sn(x*143.271+y*310.719)*43758.54%1)-.5
def noise(x,y):
    i=np.floor(x);j=np.floor(y)
    a=x-i;b=y-j
    a=a*a*(3-2*a);b=b*b*(3-2*b)
    return 2*((hashval(i,j)*(1-a)+hashval(i+1,j)*a)*(1-b)+(hashval(i,j+1)*(1-a)+hashval(i+1,j+1)*a)*b)
def fibre(a,b):
    q=a+.8*sn(.057*b+.012*a)+2*noise(a/24,b/32)
    return noise(q/3,b/16)+.54*noise(q/1.4,b/6)+.51*noise(q/9,b/31)
def dashes(u,v,n=1):
    return sm(.62,.34,sq((ab((u*n+.5)%1-.5)*1.27)**2+v*v))
def knit(u,v):
    t=(u+.5)%1-.5
    r=v+.93*ab(t)
    p=ab((r+.48)%1-.5)
    rim=sm(.31,.52,p)
    trough=sm(.35,.52,ab(t))+.52*sm(.12,.01,ab(t))
    stitch=sn(6*pi*(r-.5*v))*.09+sn(20*pi*r)*.05
    return .51+.51*cs(2*pi*r)-rim*.33-trough*.76+stitch
def tartan(c,q,a,d,w):
    # warm red and pine tartan with a bias twill, running stitch and picot fringe
    u=(q+.16*a)/136;v=(a-.14*q)/136
    twill=cs((a+q)*1.23)*.16
    def yarn(t):
        t=ab((t+.5)%1-.5)
        col=blend(rgb('1d5458'),rgb('cf3430'),sm(.22,.24,t))
        col=paint(col,'6b2025',sm(.09,.07,t)*.68)
        col=paint(col,'ffe4a4',sm(.027,.014,ab(t-.107)))
        col=paint(col,'f29736',sm(.025,.009,ab(t-.365)))
        return col
    plaid=blend(yarn(u),yarn(v),.5+twill)
    plaid+=gray(cs(a*1.83)*4+sn(q*1.24)*5+sn((q-a)*.39)*4+w*9)
    edge=d+sn(q*1.19)*.6
    plaid=paint(plaid,'63252b',sm(20,14,edge))
    plaid=paint(plaid,'dd6231',blur(edge-15,2.6))
    plaid=paint(plaid,'ffdb85',dashes(q/17,(edge-22)/4.8))
    tass=cs(q*2*pi/17)
    plaid=paint(plaid,'ffdfa3',sm(10,8,edge)*(.76+.19*tass))
    plaid+=gray(sm(11,9,edge)*(16*tass+sn(q*1.58)*9))
    return blend(c,plaid,sm(-3,1,edge+tass*2))
def pigment(kind,uv,pos,nor,occ):
    u,v=uv.T;x,y,z=pos.T;X=abs(x);nx,ny,nz=nor.T
    fuzz=fibre(x+.68*y+6*sn(z/22),z+.4*y)
    grain=noise(x*.6+z*.22,y*.8+z*.48)
    den=sm(230,535,z)
    chest=blend(rgb('9f4121'),rgb('c55a27'),sm(50,470,z))
    c=chest+gray(13*fuzz+grain*7+noise(x/40+y/31,z/62)*7)
    h=0; inside=0
    if kind in ('bang','mane','tail'):
        freq={'bang':5,'mane':8,'tail':5}[kind]
        r=u*freq
        if kind=='mane':
            r+=.095*sn(v*9+r*2.25)
            r+=.32*sn(6*v)*sm(.48,.1,v)
        else:r+=.10*sn(7*v+u*6*pi)
        a=r*145;b=v*570
        strand=fibre(a+2.5*sn(a/14+b/28),b)
        r+=strand*.018+.008*sn(a*.96)
        wave=ab((r+.5)%1-.5)
        valley=sm(.34,.5,wave)
        if kind=='mane':valley=sm(.30,.49,.5-wave)
        glow=sn(v*17+r*.76)*.5+.5
        c=blend(rgb('cc5e19'),rgb('ffb536'),.42+.32*glow+.21*cs(r*6.28*2+.4*sn(b*.07)))
        c=paint(c,'8e3516',.74*valley)
        c-=gray(19*blur(((r+.33)%1)-.32,.035))
        if kind=='mane':
            c-=gray(20*blur(v-.405-.057*sn(3*r),.065))
            c+=gray(9*cs(v*11+r)-48*blur(v-.99,.1)-16*blur(v-.086,.077))
        if kind=='tail':
            c=blend(chest,c,sm(.015,.168,v+fuzz*.018))
            c*=gray(.78+.26*sm(.09,.36,v))
        c+=gray(13*cs(6*pi*r+sn(4*pi*v))+7*sn(2*pi*7*r+sn(b/9))+strand*14+grain*5)
        c=paint(c,'fff397',(.28*blur(glow-1,.22)+.12)*flat(strand*.63+.32))
        c+=gray(6*cs(2*pi*r*14)*sn(4*pi*v))
        c+=gray(12*sn(6.28*r+.72)*sn(v*10+u*9))
        braid=(r+.025*sn(13*v+4*r))%1
        c-=gray(24*blur(braid-.24,.045)*(.45+.55*cs(7*v+r)))
        c+=gray(17*blur(braid-.34,.065))
        if kind=='bang':
            c-=gray(34*sm(.34,0,v))
    if kind in ('hoof','coat'):
        belly=sq(((z-299)/143)**2+(x/142)**2)
        c=paint(c,'ef9550',sm(1.14,.76,belly-.051*fuzz)*sm(0,-70,y)*.83)
        c+=gray(9*fuzz)
    if kind=='coat':
        q=(u-.5)*1150
        edge=z-401-67*ex(-(q/116)**2)+14*sn(q*.011)**2
        c=tartan(c,q,z,edge,fuzz)
        # domed brass clasp, inset and engraved horseshoe
        a=z-501;t=sq(x*x+a*a)
        button=blend(rgb('b04f12'),rgb('ffd05c'),sm(-23,28,a-x*.36))
        button=paint(button,'653221',blur(t-27,2.7)+.54*blur(t-20,1.8))
        button=paint(button,'fff38e',blur(t-24,2)*sm(0,23,a-x))
        button=paint(button,'804018',sm(4,2,abs(t-12))*sm(11,5,a))
        button+=gray(76*blur(x+7,8)*blur(a-12,7))
        c=paint(c,'4b1f1a',sm(42,27,sq(x*x+(a+5)**2))*sm(-5,-40,y))
        c=blend(c,button,sm(30,28,t)*sm(-5,-40,y))
    if kind=='arm':
        edge=87-285*v
        c=tartan(c,y+420,z,edge,fuzz)
        c=paint(c,'fda861',sm(.57,.69,v+fuzz*.028)*.65)
        c=paint(c,'71392a',sm(.67,.8,v+fuzz*.044))
        c+=gray(10*fuzz+grain*4)
    if kind=='digit':
        c=blend(rgb('693427'),rgb('412330'),sm(0,1,v)*.62)
        c+=gray(fuzz*10+grain*4)
    if kind=='hoof':
        c=paint(c,'ffdeb0',sm(185,114,z+fuzz*21+sn(x/10)*4))
        c+=gray(11*fuzz)
        toe=blend(rgb('432635'),rgb('6a3830'),sm(7,63,z))
        dx=X-132+.12*(y+67)
        toe=paint(toe,'22162a',blur(dx,6)*sm(-112,-146,y)*.86)
        toe=paint(toe,'533036',sm(6,0,z))
        shoe=sq((dx/69)**2+((y+58)/92)**2)
        toe=paint(toe,'cf9263',sm(.116,.035,ab(shoe-.88))*sm(4,0,z)*sm(14,-17,y)*.68)
        toe+=gray(6*sn(dx*.25+z*.04)+14*blur(z-44,18)+grain*5)
        c=blend(toe,c,sm(.425,.453,v+fuzz*.033))
        c-=gray(34*blur(v-.415,.034))
    if kind=='under':
        c=paint(c,'c57921',sm(90,182,y))
    if kind=='lock':
        a=150*u+14*sn(6*v)
        c=blend(rgb('ad4a14'),rgb('ffb838'),.54+.22*sn(u*12+v*3)+.16*sn(u*31+v*6))
        c+=gray(fibre(a,200*v)*19-46*sm(.30,.48,ab(u-.5))-52*blur(v-.91,.23))
    if kind in ('scarf','puff'):
        if kind=='scarf':
            p=(v*2+.067*sn(u*pi*6))
            a=knit(p-.5,(u+.022*v)*30)
            c=231+gray(a*22+fuzz*6+grain*5-19*blur(v-.5,.05)-18*sm(.26,0,v)-15*sm(.77,1,v))
        else:
            a=fibre(u*470,510*v+sn(u*6*pi)*10)
            c=240+gray(11*a+5*grain+6*sn(u*18*pi+sn(5*v)))
        return np.repeat(c+gray(9*nz-19*occ),3,axis=1).clip(173,255)
    if kind=='band':
        k=knit(u*36,v*5.35)
        c=blend(rgb('13505b'),rgb('208681'),.35+.28*k+.29*sm(.1,.35,v))
        f=ab((u*26+.5)%1-.5)+ab(v-.376)*3.75
        c=paint(c,'ffbd45',sm(.49,.43,f)*sm(.077,.17,f))
        c=paint(c,'fed383',blur(v-.204,.022)*.7+blur(v-.545,.019)*.68)
        c+=gray(k*16+fuzz*6+grain*7-28*blur(v-.63,.05))
    if kind=='ear':
        d=sq(((u-.49)/.168)**2+((v-.55)/.314)**2)
        c=paint(c,'55202b',sm(1.16,.89,d))
        c=paint(c,'ea725e',sm(1,.62,d))
        c+=gray(11*fuzz+12*blur(d-1.2,.15))
    if kind=='face':
        c+=gray(5*fuzz)
        # flour blaze tapering into cream cheek patches, rose muzzle
        c=paint(c,'ffcf97',sm(1.15,.9,sq((x/188)**2+((z-788)/157)**2)+fuzz*.024))
        c=paint(c,'ffe0ac',sm(49,30,X-16*sn(z*.047)+6*fuzz)*sm(840,930,z))
        c=paint(c,'f57955',.59*blur(X-191,48)*blur(z-877,49))
        for x1,z1 in [(180,872),(199,890),(208,868)]:
            c=paint(c,'ffd79d',sm(5,2,sq((X-x1)**2+(z-z1)**2)))
        c+=gray(fuzz*8)
        # oval raspberry muzzle
        dist=sq((x/155)**2+((z-852)/86)**2)
        mask=sm(1.05,.94,dist)*sm(.286,.348,v)
        pink=blend(rgb('c45648'),rgb('ff9c7c'),sm(779,902,z))
        pink+=gray(fuzz*6+grain*6+noise(x/8,z/8)*5)
        pink-=gray(10*blur(x,2.8))
        for a,b in [(45,832),(58,820),(28,817),(106,824)]:
            pink=paint(pink,'b54532',.41*blur(X-a,3.9)*blur(z-b,3.5))
        # nostrils with crescent highlight on the lip
        for i in [1]:
            dx=X-81;dz=z-858
            rr=sq(((dx-.20*dz)/31)**2+(dz/34)**2)
            pink=paint(pink,'ffcca1',blur(rr-1.17,.23)*sm(-22,24,dz-dx*.4)*.84)
            pink=paint(pink,'aa3935',blur(rr-.9,.29)*.78)
            pink=blend(pink,blend(rgb('4a1921'),rgb('a34135'),sm(19,-32,dz+dx*.35)),sm(1,.89,rr))
        c=blend(c,pink,mask)
        c=paint(c,'8b352b',.8*blur(v-.342,.012)*sm(153,122,X))
        c=paint(c,'d8674e',blur(v-.235,.041)*sm(171,128,X))
        # eye and eyelid
        dx=X-134;dz=z-965-.047*dx
        eye=sq(((dx+.045*dz)/51)**2+(dz/34)**2)
        c=paint(c,'74301c',sm(1.5,1,eye)*.72)
        c=paint(c,'411c20',sm(1.26,1.045,eye))
        white=blend(rgb('ffefd4'),rgb('f1ba86'),sm(9,48,dz))
        ix=dx+9;iz=dz+5
        iris=sq((ix/29)**2+(iz/30)**2)
        white=paint(white,'2c1522',sm(1.05,.975,iris))
        white=paint(white,'ba6020',sm(.945,.79,iris)*sm(16,-26,iz))
        white=paint(white,'221323',sm(.79,.69,iris))
        white=paint(white,'fffcf1',sm(10,7,sq((ix+9)**2+(iz-14)**2)))
        white=paint(white,'fff8cf',sm(5,2,sq((ix-13)**2+(iz+9)**2)))
        c=blend(c,white,sm(1,.93,eye))
        h=sm(1.23,.90,eye)
        c=paint(c,'2c1120',sm(.89,1,eye)*sm(1.36,1.14,eye)*sm(9,29,dz))
        # rich chocolate brow
        bx=(X-138)/60
        bz=z-(1053-17*bx*bx-8*bx)
        d=sq(bx*bx+(bz/(13-3*bx.clip(-1,1)))**2)
        c=paint(c,'81391c',sm(1.56,1.02,d)*.48)
        c=paint(c,'3e1921',sm(1.12,.91,d))
        c=paint(c,'673023',blur(bz-6,4)*sm(.96,.68,d))
    if kind=='smile':
        p=ab(2*u-1)
        c=blend(rgb('380f20'),rgb('661e2a'),sm(.63,.965,v))
        c=paint(c,'f36b73',sm(1,.72,sq((p/.61)**2+((v-.83)/.15)**2)))
        c=paint(c,'ffabad',blur(v-.8,.034)*blur(p-.29,.185))
        # rounded incisor enamel and side teeth
        for mid,r,bottom in [(.211,.211,.445),(.565,.135,.355),(.772,.072,.256)]:
            dx=ab((p-mid)/r)
            dz=(v-.06)/(bottom-.06)
            shape=(dx**6+dz**6)**(1/6)
            tooth=blend(rgb('fff1c6'),rgb('df9661'),flat(.26*dx**2+.49*sm(.23,.05,v)+.65*sm(.79,1,shape)))
            tooth+=gray(12*blur(v-.31,.063))
            c=blend(c,tooth,sm(1.02,.96,shape)*sm(.018,.07,v))
        inside=1
    light=(-.44*nx-.49*ny+.74*nz)
    shade=1+.16*light+.115*nz-.38*occ
    shade-=.18*sm(57,0,z)
    if kind in ['bang','tail','mane']:shade+=.022-.025*ny
    if kind=='smile':shade=1-.04*occ
    shade=shade*(1-h)+h
    out=c*gray(shade)
    out+=gray(flat(1-shade))*[10,5,32]
    out+=gray(flat(shade-1))*[35,24,5]
    return out.clip(4,255)
