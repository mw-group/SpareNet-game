import numpy as np
from numpy import sin,cos,sqrt,exp,abs,pi,arctan2,hypot
tau=2*pi
def sat(x):return np.clip(x,0,1)
def smooth(x):
    f=sat(x);return f*f*(3-2*f)
def fade(x,r=1.):return smooth(.5+x/r*.5)
def G(x):return exp(-x*x)
def mix(a,b,k):
    k=np.asarray(k)[...,None]
    return np.asarray(a)*(1-k)+np.asarray(b)*k
def rgb(c):return np.array(c,dtype='f')
def noise(x,y):
    a=np.floor(x);b=np.floor(y)
    u=smooth(x-a);v=smooth(y-b)
    def n(a,b):
        t=(a.astype(np.int32)*15913+b.astype(np.int32)*4177)
        t=(t^(t>>8))*15485863
        return ((t^(t>>13))&65535)/32768.-1
    return (n(a,b)*(1-u)+n(a+1,b)*u)*(1-v)+(n(a,b+1)*(1-u)+n(a+1,b+1)*u)*v
def hair(a,b):
    a=a+3*sin(b*.061+a*.019)+1.6*sin(b*.1-a*.03)+4*noise(a/22,b/38)
    return (noise(a/1.85,b/10)*.58+noise(a/4,b/21)*.52+noise(a/9,b/34)*.44+noise(a/23,b/45)*.29)
def seam(c,d,l):
    # sunken running stitch
    c=mix(c,[65,22,20],.57*G(d/4))
    f=hypot(d/3.2,((l+9)%18-9)/6.5)
    return mix(c,[255,186,105],fade(1-f,.38)*.9)
def knit(u,v):
    # overlapping V loops
    x=(u+.5)%1-.5
    h=v-.67*abs(x)
    y=(h+.5)%1-.5
    dist=abs(x)-.234-.085*sin(h*tau+.5)
    rib=G(dist/.18)
    ply=sin(tau*(dist*4.3+h*2))
    return (.76+.375*rib+.074*cos(tau*h)+.053*ply+.10*noise(u*3,v*3)+.05*noise(u,v)),h
def colour(tag,p,n,pr,ao):
    x,y,z=p.T;X=abs(x);nx,ny,nz=n.T;u,v,k=pr.T
    occ,blocked=ao.T
    key=-.49*nx-.53*ny+.7*nz
    rim=sat(.57*nx+.61*ny+.64*nz)**3
    light=.904+.185*key+.110*nz+.10*rim-.64*occ-.43*blocked
    bounce=sat(.48-key)*(.5+.5*sat(-nz+.42))
    shadow=rgb([22,5,29])*bounce[:,None]
    glow=rgb([65,38,12])*(sat(-.68*nx+.72*nz)**3+rim*.74)[:,None]
    fleck=noise((x+y*.68)*.89,(z-y*.76)*.89)
    def lit(c,grain=1):
        # gold edge and violet bounce
        grad=G((z-885)/204)*G((y+250)/108)
        warm=(sat(-nx-.02)*sat(nz+.5)*.54+sat(nz)*.28)
        glint=rgb([17,9,0])*warm[:,None]
        return c*light[:,None]+shadow+glow+glint+(grain*fleck*8)[:,None]
    brown=rgb([144,66,35]);honey=rgb([218,120,57])
    skin=rgb([255,179,119]);cream=rgb([250,211,155])
    if tag=="keeper":
        L,h=knit((u-pi)*10,v*1.1)
        col=mix([26,89,98],[255,179,64],fade(.34-abs(v-16),.1))
        return lit(col*L[:,None])
    if tag in ['wrap','pom','end']:
        if tag=='wrap':
            a=u*8/pi
            b=(v-12)/4;h=b%1
            t=a+np.where(b<1,-.98,.98)*h
            L,_=knit(t*2,h*4)
            L=.985+.38*(L-.93)+.075*cos(tau*t*2)-.061*cos(h*tau)
            L-=.115*G(((b+.5)%1-.5)/.12)
        if tag=='end':
            a=2.8*u+.14*sin(z*.06);t=(v-368)/40
            L,h=knit(a*1.28,t*1.9)
            L=.955+.58*(L-.93)+.055*cos(a*pi)
            L-=.1*G((v-388)/5)+.074*G((v-374)/5)
            L=np.where(v<373,.973+.05*cos(5*pi*u),L)
        if tag=='pom':
            L=.957+hair(x+y*.58,z-x*.36)*.11+.066*noise(x/9,z/10)
        C=np.clip(245*L+11*key+7*nz-55*occ-39*blocked+fleck*7,159,255)
        return np.stack([C,C,C],axis=1)
    if tag in ['shirt','sleeve','band']:
        teal=rgb([40,118,125]);denim=rgb([24,88,99]);gold=rgb([254,173,54])
        if tag=='band':
            a=u/tau*90;b=(v-11)*1.63
            L,h=knit(a,b)
            pat=abs(b-3.0-2.45*abs((a/5+1)%2-1)+.18*sin(a*tau))
            pat=np.minimum(pat,hypot(((a+2.5)%5-2.5)*1.3,b-np.where((a/5+.5)%2<1,2.5,5.8))*1.23)
            col=mix(denim,gold,fade(.68-pat,.16))
            col=mix(col,[13,62,78],fade(abs(v-13.5)-1.82,.22))
            L,h=knit(a,b)
            L=L*(.84+.26*sin((v-11)/5*pi))+.041*cos(a*pi)-.18*G((abs(v-13.5)-1.83)/.18)
        else:
            body=tag=='shirt'
            a=u/tau*(70 if body else 26)
            b=(v-376)/15.3 if body else (161-v)/13.4
            L,h=knit(a,b)
            col=mix(cream,teal,fade(-sin(h*tau/6.1+.32),.13))
            # hem
            border=(v-378 if body else 151-v)
            rib=(.93+.158*cos(a*tau*.5)+.059*cos(a*tau)+.072*noise(a*2,b*1.65))
            L=L*sat((border+5)/7)+rib*(1-sat((border+5)/7))
            L*=1-.24*G(border/4.2)-.11*G((border+42)/5)
            col=mix(col,[28,87,97],fade(-border,2))
            col=mix(col,gold,fade(3.8-abs(border+32),1.7))
        if tag=='sleeve':
            L*=1-.24*G((v-2)/8)
        if tag=='shirt':
            L*=1-.25*G((x-56)/71)*fade(-y-84,10)*fade(z-373,42)
            mark=(1-fade(abs(x+80)-35,1.3))*fade(-y-50,12)*fade(7-abs(v-508-4*cos(a*tau)),1.3)
            col=mix(col,gold,mark)
            # tiny golden herringbone stitch at the armholes
            stripe=G((abs(x)-158)/4.5)*fade(v-457,17)*fade(-y-63,14)
            col=mix(col,[248,191,102],stripe*(.54+.39*cos(v*.44)))
        return lit(col*L[:,None],1.28)
    if tag=='ears':
        t=arctan2(v,u)
        col=mix(brown,[243,122,80],fade(k-3.12,.15))
        col=mix(col,[255,153,103],G((k-5)/.94))
        col=mix(col,[174,57,40],G((k-6.92)/.95))
        col=mix(col,[251,133,88],fade(k-7.48,.8))
        col=seam(col,(k-2.37)*38,t*147)
        col=mix(col,[255,209,149],G((k-4.43)/.078)*fade(sin(t*46)-.03,.28)*.83)
        col*= (1-.23*G((k-3.08)/.19)-.12*G((k-6.62)/.22)+.10*G((k-4.32)/.32))[:,None]
        col+= (6*cos(t*17)*G((k-5)/1.1))[:,None]
        return lit(col+(hair(t*136,k*39)*13)[:,None])
    if tag in ['hand','feet']:
        col=skin- [3,7,9]+(hair(x+y*.6,z)*7)[:,None]
        if tag=='feet':
            q=X+y*.117-116
            line=(G((abs(q)-34)/4.2)*fade(-y-133,46)*fade(z-21,14))
            col=mix(col,[103,37,22],line*.79)
            col+=(G((q%68-34)/18)*18*fade(-y-135,36))[:,None]
            col*= (1-.20*G((z-90)/8))[:,None]
            sole=fade(-nz-.6,.24)
            col=mix(col,[190,92,64],sole)
            big=hypot(q/62,(y+42)/57)
            little=hypot(((q+28)%56-28)/22,(y+136)/27)
            col=mix(col,[255,151,111],sole*fade(1-np.minimum(big,little),.15))
        else:
            col=mix(col,[238,107,71],.43*G((z-265)/44))
            gap=abs(abs(y+43)-24)
            col*= (1-.32*G(gap/4)*fade(X-z-82,44)-.34*G((X-z+11)/11))[:,None]
        return lit(col)
    if tag in ['tail','pelvis','legs','lock','crown']:
        if tag in ['tail','lock']:
            t=u*(40 if tag=='tail' else 63);l=v
            d=hair(t,l)
            col=mix(brown,honey,.09+.16*sin(l*.015)+.15*d)
            if tag=='lock':
                col+=rgb([14,4,1])
                col=mix(col,[79,26,19],.67*G((cos(u*5+l*.017)+1)/.22))
                col+=(sat(sin(u*5+l*.017))*20)[:,None]
            else:
                col=mix(col,[255,174,94],fade(k-18.82+.39*d,.22))
                col=mix(col,honey,.32*G((k-18)/.36))
                col*= (1-.29*G(k/1.19))[:,None]
        else:
            d=hair(x+.33*y,z-.27*y)
            col=brown+rgb([24,18,11])*d[:,None]
            if tag=='crown':col=seam(col,x,y)
            if tag=='pelvis':col=seam(col,x,z)
            col*= (1-.29*G((z-323)/26)-.1*G((z-102)/14))[:,None]
        return lit(col+(d*16)[:,None])
    # velvet face
    t=arctan2(x,-y)
    d=hair(t*260-.16*z*sin(t*3),z+.31*y)
    col=brown+rgb([38,27,17])*d[:,None]
    col*= (1-.24*G((z-(1067-36*(1-cos(t))+8*sin(t)))/15)-.12*G((z-729)/21))[:,None]
    col=seam(col,np.where(y>0,x,abs(x)+100*fade(1040-z,1)),z)
    dist1=hypot((X-107)/134,(z-940)/127)
    dist2=hypot((X-85)/186,(z-847)/113)
    # blend the two felt panels into a heart
    dist=np.minimum(dist1,dist2)-sat(1-abs(dist1-dist2)/.18)**2*.045
    edge=(1-dist)*125
    mask=fade(edge+d*1.25,1.6)*fade(-y-106,18)
    blush=G((X-172)/49)*G((z-852)/35)
    patch=mix([255,184,127],[255,212,159],.9*G((X-93)/112)*G((z-913)/134))
    patch=mix(patch,[253,111,81],blush*.92)
    patch+=(d*6)[:,None]
    patch+=(G((z-883)/24)*G((X-163)/51)*14)[:,None]
    patch*= (1-.13*G(edge/8)-.12*G((edge-2)/3))[:,None]
    stitch=G((edge-6)/2.15)
    patch=mix(patch,[175,78,48],stitch*.68)
    patch=mix(patch,[255,226,160],G((edge-6)/2.3)*fade(sin(atan(z,X)*46),.39))
    patch=mix(patch,[255,229,177],blush*fade(.98-noise(X/6,z/6),.2)*.04)
    for fx,fz,r in [(144,852,3.6),(160,866,4),(181,853,3),(160,841,3)]:
        patch=mix(patch,[255,221,164],fade(r-hypot(X-fx,z-fz),1.5)*.93)
    col=mix(col,patch,mask)
    col=mix(col,[72,23,20],.6*G((edge+2)/5)*fade(-y-100,12))
    # eye rims and brows
    occsoft=G((X-45)/37)*G((z-970)/36)*mask
    light=light*(1-.86*occsoft)+.977*.86*occsoft
    rad=hypot((X-115)/64,(z-930)/48)
    col=mix(col,[147,64,32],.54*G((rad-.96)/.25)*mask)
    b=(X-124)/57
    by=z-(1015-19*b*b-4*b)
    brow=fade(1-hypot(b,by/(12-4*np.clip(b,-1,1))),.105)*mask
    col=mix(col,[142,56,28],.43*G((by+8)/16)*G(b**4)*mask)
    col=mix(col,rgb([72,25,17])+(by*.95+d*10)[:,None],brow)
    if tag=='eye':
        q=u
        # lids drawn into the surrounding face
        rad=hypot(q*1.055,(v-3)*.418)
        E=mix([255,223,178],[255,248,226],fade(4-v,1.8))
        iris=hypot((x-np.sign(x)*108)/48,(z-932)/48)
        irisCol=mix([54,20,16],[174,85,29],fade(927-z,27))
        irisCol+=rgb([62,42,13])*(G((iris-.74)/.07)*fade(920-z,3))[:,None]
        irisCol=mix(irisCol,[32,12,16],fade(.71-iris,.06))
        irisCol=mix(irisCol,[127,84,85],fade(z-931,20)*.56)
        E=mix(E,irisCol,fade(.99-iris,.05))
        E=mix(E,[53,20,17],fade(rad-.904,.062))
        E=mix(E,[255,252,227],fade(12-hypot(x-np.sign(x)*109+15,z-943),1.5))
        E=mix(E,[255,229,172],fade(4.5-hypot(x-np.sign(x)*109-14,z-918),1.3))
        E=mix(E,[43,14,18],fade(rad-.82,.025)*fade(v-3.42,.58))
        return mix(lit(col),E,fade(1-rad,.052))
    if tag=='smile':
        # smile line, ivory scallops and tongue
        inside=fade(v-1.94,.24)*fade(6.1-v,.22)*fade(.968-abs(u),.063)
        dark=mix([102,26,27],[49,12,21],fade(v-2,3))
        tongue=hypot(u/.64,(v-2.51)/1.53)
        pink=mix([239,81,79],[255,147,111],G((v-3.45)/.53))
        pink=mix(pink,[174,39,49],G(u/.03)*fade(v-3.35,.38))
        dark=mix(dark,pink,fade(1-tongue,.12))
        tooth=((abs(u)+.018)%.36-.18)/.18
        iv=fade(v-4.42-.21*tooth**4-abs(u)**2*.78,.13)*fade(.753-abs(u),.03)
        teeth=mix([255,251,219],[218,149,111],G((v-6)/.49)+.38*G((abs(tooth)-1)/.079))
        dark=mix(dark,teeth,iv)
        dark=mix(dark,[75,19,20],fade(abs(v-4)-1.63,.15))
        col=mix(col,[179,74,40],.67*G((abs(v-4)-2.16)/.36)*fade(.96-abs(u),.075))
        return mix(lit(col),dark,inside)
    # salmon button nose
    nr=hypot(X/48,(z-886+5*G(X/16))/25)
    snout=mix([205,60,39],[255,128,86],fade(z-883,10))
    snout=mix(snout,[92,24,15],fade(1-hypot((X-19)/8,(z-883+.38*(X-19))/8),.2))
    snout=mix(snout,[255,219,157],G((x+13)/14)*G((z-899)/4))
    col=mix(col,[146,58,26],.47*G((nr-.98)/.24)*fade(-y-306,12))
    col=mix(col,snout,fade(1-nr,.08)*fade(-y-308,7))
    return lit(col)
def atan(z,x):return arctan2(z-895,x-40)
