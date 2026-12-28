"""The paint master. Distances for all local brush strokes are in mm."""
import numpy as np
from numpy import sin,cos,pi,exp,hypot,abs,sqrt,minimum as mn,maximum as mx,arctan2 as angle
grain=np.random.default_rng(275).normal(size=(512,512)).astype('f')
def noise(a,b):
    i=np.floor(a).astype(int);j=np.floor(b).astype(int);u=a-i;v=b-j
    def get(i,j):return grain[j%512,i%512]
    return ((1-u)*get(i,j)+u*get(i+1,j))*(1-v)+((1-u)*get(i,j+1)+u*get(i+1,j+1))*v
def clip(t):return np.clip(t,0,1)
def G(x,y=0):return exp(-x*x-y*y)
def S(t,w=1.5):
    k=clip(.5+t/(w*2))
    return k*k*(3-2*k)
def band(t,r,w=1.6):return S(r-abs(t),w)
def col(s):
    if isinstance(s,str):return np.array(list(bytes.fromhex(s)),dtype='f')
    return np.asarray(s,dtype='f')
def mix(a,b,t):
    a=col(a);return a+(col(b)-a)*t[:,None]
def lit(c,t):return col(c)*np.asarray(t)[:,None]
def dot(x,y,x0,y0,r,ry=None,w=1.2):
    return S(r-hypot(x-x0,(y-y0)*r/(ry or r)),w)
def seg(x,y,a,b,c,d):
    u=clip(((x-a)*(c-a)+(y-b)*(d-b))/((c-a)**2+(d-b)**2))
    return hypot(x-a-u*(c-a),y-b-u*(d-b))
def path(x,y,q):
    a,b=q[0];D=1e6
    for c,d in q[1:]:
        D=mn(D,seg(x,y,a,b,c,d));a,b=c,d
    return D
def fur(a,b):
    k=a+2.6*sin(b/16+a/17)+1.3*noise(a/12,b/10)
    return (noise(k/2.1,b/10)*5.5+noise(k/4.4,b/24)*4.4+noise(k/1.2,b/3.6)*4+noise(a/14,b/39)*2.7)
def shade(part,u,v,x,y,z,nx,ny,nz,ao):
    d=np.maximum(.001,np.sqrt(nx*nx+ny*ny+nz*nz))
    nx=nx/d;ny=ny/d;nz=nz/d
    A=abs(x);R=np.sign(x)
    top=clip(.5+nz*.52-.14*nx-.092*ny)
    def base(a,b):
        return mix(a,b,top)
    def finish(C,grain=0,shadow=.53):
        return (C+np.asarray(grain)[...,None])*((1-clip(ao)*shadow)[:,None])
    if part=='face':
        # At the cheeks the fur turns outwards towards the tips.
        q=clip((1210-z)/92)*clip((A-60)/140)
        fibre=fur(x*(1-q)+q*R*(z-1110-0.14*A),z*(1-q)+q*A)
        t=clip((z-1020)/300)
        honey=mix('b96736','ffbd61',clip(.06+top*.70+t*.35))
        honey+=lit([16,16,13],G(x/42,(z-1240)/113))
        milk=base('97604c','fff3d4')
        milk=mix(milk,'fff0cd',clip(.32-.15*nz+.2*G(A/130,(z-1110)/100)))
        milk+=lit([13,15,18],G((z-1130)/55,y/260))
        # Ivory sweep curves under lower lids.
        line=1157+17*G(A/43)+23*G((A-181)/59)+.8*fibre-10*G((A-88)/36)
        mask=S(line-z,9)*S(62-y,65)
        C=mix(honey,milk,mask)
        front=S(-y-76,17)
        C=mix(C,'fc8161',.60*G((A-153)/41,(z-1147)/29)*front)
        C=mix(C,'ee7046',.23*G((A-147)/52,(z-1152)/25)*front)
        for a,b,r in [(142,1150,5.8),(161,1158,6.4),(166,1140,4.9)]:
            C=mix(C,'ce5436',.66*dot(A,z,a,b,r,r*.94)*front)
        C+=lit([1,.87,.69],fibre)
        C+=lit([14,14,12],G((z-1124)/30,(A-45)/37)*front)
        C-=lit([13,18,17],G((z-1040)/36)*front*G(A/111))
        C-=lit([19,26,19],G((z-1101)/9,A/34)*front)
        C+=lit([12,10,4],G((z-1264)/70,(x+64)/82))
        # tuft shadows, sideburns combed in three locks
        for a,b,t0 in [(130,1157,.22),(155,1117,.31),(188,1090,.38)]:
            q=z-b-.0008*(A-a)**2-t0*(A-a)
            C+=lit([1,.8,.7],S(A-a,25)*(14*G((q-4)/5)-21*G((q+6)/6))*G((y+62)/100))
        # Eyes
        t=A-88.;h=z-1200.-.04*t
        D=hypot(t,h*.92)
        E=front*S(z-1141+5*G(t/35),4)
        C=mix(C,'7a371c',.51*G(D/65)*E)
        C=mix(C,'783420',.27*G((D-50)/7)*E)
        C=mix(C,'ffc578',.48*G((D-61)/4)*E*S(h,12))
        eye=mix('c79163','fff6dc',clip(.23+.92*G((t-6)/42,(h+9)/42)-.24*h/46))
        eye=mix(eye,'72402d',.38*S(h-21,20))
        dx=t+8;dh=h+4
        rad=hypot(dx,dh*.85)
        iris=mix('492216','ca7235',clip(.31-dh*.023))
        iris+=lit([29,24,9],G((rad-26)/5)*S(-dh,9))
        iris+=lit([10,9,5],sin(31*angle(dh,dx))*G((rad-26)/5))
        eye=mix(eye,'32151a',S(31.5-rad,1.4))
        eye=mix(eye,iris,S(28-rad,1.2))
        eye=mix(eye,mix('1a0d16','452535',clip((dh-2)/31)),S(22-rad,1.1))
        # Gloss, two window reflections and a warm reflected stop at the bottom
        eye=mix(eye,'ffdb95',dot(dx,dh,13, -22,3.2,2.8)*.8)
        eye=mix(eye,'fffaeb',dot(dx*R,dh,-10,15,7.7,8.3))
        eye=mix(eye,'fff5d4',dot(dx*R,dh,6,22,3.2))
        eye=mix(eye,'fff1cd',dot(dx*R,dh,14,-10,2.1)*.78)
        C=mix(C,'2e1314',S(48.7+.084*h-D,1.4)*E)
        C=mix(C,eye,S(43-0.071*h-D,1.15)*E)
        # A glint on the lower lid and a fine outer eyelash
        C+=lit([31,20,11],G((D-48)/2)*S(-h-27,8)*E)
        C=mix(C,'301517',.74*dot(t,h,42,23,5.5,6.8)*E)
        # Arched auburn brows with tapered tips
        T=clip((A-48)/99)
        curve=1271+28*clip(sin(T*pi))**.85-11*T+5*R
        wid=(5+12*(1-T))*np.maximum(.00001,sin(T*pi))**.47
        dist=abs(z-curve)-wid
        C=mix(C,'7f3316',G((dist+6)/10)*S(wid-2)*front*.60)
        brow=mix('552015','8d3c1c',S(z-curve,10))
        brow+=lit([11,8,4],noise(A/12,(z-curve)/2))
        C=mix(C,brow,S(-dist,1.7)*S(wid-.4,.5)*front)
        # Smile, interrupted at the centre by the incisors.
        sm=1089+11*G(A/17)+37*(A/105)**3
        d=z-sm;end=S(103-A,3)*front
        C=mix(C,'944125',end*.54*G((d+2)/9))
        C=mix(C,'512015',end*band(d,3.45,1.45))
        C=mix(C,'68251d',front*band(x,1.8)*S(z-1103)*S(1146-z))
        D=hypot(A-100,z-1125)
        C=mix(C,'9e4327',.44*G(D/13)*front)
        C=mix(C,'542118',band(z-1125+.032*(A-102)**2,3.1)*S(12-abs(A-102),3)*front)
        return finish(C,0,.42)
    def skin():
        return shade('face',u,v,x,y,z,nx,ny,nz,ao)
    if part=='nose':
        C=base('8b3230','ff936f')
        C=mix(C,'ffdac6',.78*G((x+9)/14,(z-1165)/4))
        C=mix(C,'6e241d',.8*band(x,1.3)*S(1143-z))
        C=mix(C,'7f3128',.42*band(z-1142-.39*(A-22),2.1)*S(8-abs(A-20),5))
        return mix(skin(),finish(C+lit([14,4,4],G(x/26,(z-1154)/18)),0,.26),S(v-.253,.018))
    if part=='teeth':
        C=base('e0aa80','fffae2')
        C=mix(C,'fff9df',.71*G((y+232)/13,(z-1061)/26))
        C=mix(C,'935139',.93*band(x,1.6))
        C=mix(C,'683026',S(z-1081-5*G(A/22),3))
        return mix(skin(),finish(C,0,.21),S(v-.16,.045))
    if part.startswith('ear'):
        # recessed pink satin centre; the folded tip turns away
        L=part[-1]=='L';a=(u-.5)*2; q=abs(a)
        C=base('b96937','ffcb72')
        C+=lit([16,12,9],G((v-.68)/.38))
        width=.245*(1-.20*cos(6*v))
        dep=mn(width-q,mn((v-.094)*1.6-.88*q**1.65,((.87 if L else .49)-v)*1.64-1.52*q**1.6))
        pink=mix('a74434','ffab83',clip(.23+dep*3+v*.11))
        C=mix(C,pink,S(dep,.028))
        C+=lit([26,19,14],G((dep+.043)/.035))
        C+=lit([16,15,12],G((v-.79)/.12)*G((q-.29)/.17))
        C-=lit([17,18,7],G((v-.1)/.125)*clip(1-q))
        return finish(C,fur(u*360+13*sin(v*6),v*500),.52)
    if part.startswith('lock'):
        f=u*147+12*cos(v*5)
        C=base('b45d2a','ffcf74')
        C+=lit([22,16,12],G((v-.69)/.30))
        return mix(skin(),finish(C,fur(f,v*170)*1.22+sin(f*.22)*9,.55),S(v-.126,.118))
    if part=='tail':
        return finish(base('b28060','fff2cf')+lit([19,16,14],G((y-280)/97)),fur(u*375,v*190),.57)
    textile=noise(x*.47+z*.41,y*.51-z*.51)*3.2+noise((x+y)/6,z/5)*1.7+noise((x-y)/14,z/10)*1.8
    if part=='shirt' or part.startswith('arm'):
        torso=part=='shirt'
        a=angle(x,-y)
        if torso:
            c=cos(14*a+.12*sin(z/40+2*a))
        else:c=cos(u*2*pi*6+.3*sin(v*14))
        C=base('062838','38b9ad')
        C+=lit([4,27,23],S(c,.11)-.44)
        if torso:
            C=shirt(C,x,y,z,v,top)
        else:
            # piping and sleeve turn
            C+=lit([9,29,26],G((v-.313)/.017)-1.2*G((v-.352)/.016))
            C=mix(C,base('bd825e','fff0b8'),band(v-.291,.011,.003))
            C=mix(C,base('b5795a','fff0b8'),band(v-.318,.004,.0025))
            C=mix(C,'073b45',.72*G(v/.032))
            C=mix(C,'063137',S(v-.36,.01)*.78)
            F=base('a55e30','ffcb76')
            F+=lit([20,15,6],clip((.9-v)*2))
            F+=lit([9,7,5],G((z-424)/58))
            F+=lit([15,11,8],G((z-577)/84)*S(-ny-.4,.53))
            F-=lit([25,22,12],G((z-691)/37))
            C=mix(C,F,S(v-.393,.004))
            textile=np.where(v>.39,fur(x-2*y,z),textile)
        return finish(C,textile,.56)
    if part.startswith(('digit','thumb')):
        C=base('a55e30','ffcb76')+lit([9,7,5],G((z-424)/58))
        C=mix(C,'e27855',.34*G((z-317)/25)*S(-R*nx-.1,.65))
        if part.startswith('thumb'):C+=lit([16,10,5],G((v-.57)/.31)*S(-ny,.48))
        return finish(C,fur(x-2*y,z),.62)
    if part=='hips' or part.startswith('pant'):
        return finish(pants(part,x,y,z,top,v,u),textile,.56)
    if part.startswith('shoe'):
        return finish(shoes(A,y,z,top,nx,ny,nz,v),textile*.73,.48)
def shirt(C,x,y,z,v,top):
    A=abs(x);f=S(-y-65,9);b=S(y-39,7)
    C+=lit([6,18,17],G((v-.055)/.012)-1.25*G((v-.031)/.017))
    d=z-580-14*sin(x/58)-.32*(A-170)
    C+=lit([10,32,28],(G((d-12)/14)-G(d/10))*S(A-140,42))
    d=z-619+10*sin(x/48)+.23*(A-140)
    C+=lit([10,25,23],(G((d-11)/10)-G(d/9))*S(A-152,47))
    C-=lit([8,25,24],G((z-533)/20))
    C+=lit([7,12,12],G((x+65)/117,(z-741)/116)*f)
    C+=lit([6,14,13],G((z-562)/10)*S(abs(x)-135,23))
    C-=lit([13,23,21],G((z-865)/45)*G((A-95)/103)*f)
    # front placket and domed mother of pearl buttons
    C=mix(C,'032835',f*G((x+3)/5)*.8)
    C=mix(C,'f8d48f',f*band(x-1.6,2.2))
    C+=lit([5,14,12],f*G((x-30)/4))
    for zz in [580,678,776]:
        s=x-17;t=z-zz
        C=mix(C,'291c22',.85*dot(s,t,1,-4,16,16,4)*f)
        btn=mix('c78c53','fff3c3',S(t+3,12))
        btn=mix(btn,'ffffff',.93*dot(s,t,-3,5,5))
        btn=mix(btn,'99522c',dot(abs(s),t,4,0,2.1)*.84)
        C=mix(C,btn,dot(s,t,0,0,13)*f)
    # chest pocket
    s=x-96;t=z-745
    d=mn(42-abs(s),mn(t+55-.29*abs(s),47-t))
    C=mix(C,'06343b',.65*f*S(d+7,7))
    C=mix(C,lit(C,1.36+.12*G((s-20)/20)),f*S(d))
    C=mix(C,'143c42',.65*f*band(d-6,1.6))
    C=mix(C,'f8deaa',f*band(t-39,6)*S(d+1))
    C=mix(C,'ffe6ae',.41*band(d-9,1.2)*S(cos((s-t)*.8),.45)*f)
    # Side seam on shoulder, then a cream satin lapel with a notch
    collar=mix('c3946b','fff4cf',clip(top+.17))
    cut=mn(172-A,z-821-.53*A)
    notch=mx(abs(z-884-.16*(A-98))-.39*(A-69),69-A)
    cut=mn(cut,notch)
    height=mx(cut,(v-.884)*412)
    d=height*f+((v-.886)*473)*(1-f)
    C=mix(C,'132328',.64*S(d+8,8))
    C=mix(C,collar,S(d))
    C=mix(C,'ad7441',.62*band(d-5,1.3))
    C=mix(C,'fff7d1',.88*band(d-9,1.4))
    C+=lit([15,15,11],G((d-19)/8)*f)
    # triangle of cream fur down the V
    w=(z-854)-A*1.38
    neck=mx((v-.955)*480,w*f-500*(1-f))
    C=mix(C,'88522e',.55*G((neck+2)/6))
    C=mix(C,mix('a3663b','f8d99f',top)+fur(x,y+z)[:,None],S(neck,1.8))
    # team patch on back. Double border, saddle stitches, pin and glints
    p=x;q=z-738
    rad=hypot(p,q)
    C=mix(C,'0a2631',.75*b*dot(p,q,0,-4,122,122,6))
    C=mix(C,'aa6635',b*S(116-rad))
    C=mix(C,mix('ecbe80','fff1c7',clip(.62+q/230)),b*S(113-rad))
    C=mix(C,'ba7c42',.85*b*band(rad-103,1.55)*S(cos(39*angle(p,q)),.48))
    C=mix(C,'fff5d2',.86*b*band(rad-109,1.4))
    pin=np.interp(q,[-81,-70,-48,-35,-12,15,34,58,70,78],[17,25,29,28,22,12,12,17,15,5])
    D=mn(pin-A,mn(80-q-.029*A*A,q+80-.009*A*A))
    C=mix(C,'ba3c32',b*S(D+3))
    C=mix(C,'fff3cd',b*S(D-5))
    C=mix(C,'b93324',b*S(D)*band(abs(q-23)-8,3.3))
    for cx,cy,s in [(-66,15,1),(67,-5,.94),(-42,-49,.4),(43,48,.47)]:
        X=abs(p-cx)/s;Y=abs(q-cy)/s
        star=mn(20-X,30-Y)-mx(Y*X/6,0)
        C=mix(C,'ae5921',b*S(star+1,3))
        C=mix(C,'ffae29',b*S(star-4,2))
    # radial glint on the embroidered patch
    C+=lit([15,18,11],b*G((rad-111)/2.6)*S(q+3,24))
    return C
def pants(part,x,y,z,top,v,u):
    A=abs(x);a=A-126
    C=mix('361d21','905237',top)
    C+=lit([12,6,2],G((z-271)/92))
    C=mix(C,'2e1720',.62*G(x/32)*S(-y-68,8))
    C=mix(C,'29171b',.45*G((A-13)/2.5)*S(-y-108,5))
    C+=lit([17,12,6],G((y-2)/4)*S(A-161,20))
    C=mix(C,'2c171d',.49*band(y+4,2)*S(A-175,16))
    C=mix(C,'b7824f',.61*band(y-10,1.5)*S(A-165,18)*S(cos(z*.74),.45))
    f=S(-y,14)
    C=mix(C,'281719',.59*f*band(A-173+(z-466)*.5,3.4)*S(z-398,7))
    C+=lit([21,13,9],f*G((A-180+(z-466)*.5)/3.5)*S(z-398,6))
    for h,t,w in [(263,.31,14),(224,-.27,10),(187,.08,7),(374,.33,18)]:
        D=z-h-a*t-.0029*a*a-7*sin(x*.032+h)+25*(1-f)
        C+=lit([21,15,12],(G((D-12)/w)-1.35*G(D/w))*G((a-18)/92))
    if part=='hips':
        d=z-463+.065*a
        m=S(42-abs(a),4)*S(y-35,8)
        C+=lit([28,18,9],m*(G((d-8)/5)-2*G(d/6)+.6*G((d+10)/4)))
        C*=1-.23*G((z-512)/22)[:,None]
    else:
        C+=lit([26,17,12],G((v-.865)/.017)-1.43*G((v-.813)/.025)-.67*G((v-.983)/.013))
        C=mix(C,'46221b',.74*band(v-.94,.006,.005))
        C=mix(C,'b58254',.58*band(v-.93,.004,.005))
    C-=lit([10,9,7],G((z-107)/21))
    return C
def shoes(x,y,z,top,nx,ny,nz,v):
    a=abs(x-130+.06*y)
    red=mix('8c2020','ff6044',top)
    buff=mix('c18d55','fff0c4',top)
    d=mx(-y-161+z*.16,y-39-z*.17)
    C=mix(buff,red,S(d))
    C=mix(C,'863924',.75*band(d,2.6))
    C=mix(C,'ffbc82',.92*band(d-6,1.4))
    laces=mn(42-a,mn(-y-57,146+y))
    C=mix(C,lit(red,.86+top*.05),S(laces))
    C=mix(C,'9f492e',.8*band(laces,2.5))
    for zz in [-91,-112,-133]:
        C=mix(C,'6b2a1b',.76*dot(a,y,34,zz,8))
        D=abs(y-zz+8-.006*a*a)
        C=mix(C,'702813',S(9-D,3)*S(41-a,2))
        C=mix(C,'ffe6b5',S(5.8-D,1.8)*S(38-a,2))
    C=mix(C,'eb9a5c',.9*band(d-10,1.15)*S(sin(z*.76),.42))
    C+=lit([17,11,6],G((z-61)/17)*S(y-52,9))
    C-=lit([26,18,14],G((z-105)/9))
    C+=lit([56,66,63],G((y+183)/14,(x-112)/43)*G((z-69)/12))
    C=mix(C,'912f1d',band(z-31,2))
    C=mix(C,mix('d19a58','ffe3a6',top),S(28-z,1))
    C=mix(C,'ffe9be',band(z-23,1.45))
    C=mix(C,'673426',S(11-z,1))
    return C
