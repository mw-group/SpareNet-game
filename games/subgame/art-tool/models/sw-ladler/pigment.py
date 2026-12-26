"""Bake a single, unlit value painting. Areas of the turnaround supply the
washes. Marks for folds, glints, seams and old spills use the sculpt's local
coordinates so the same strokes carry around a form and across cuts."""
from proof import *
from PIL import ImageFilter
# chart bounds in image pixels, with distances along the brush direction
layout={
'coat':(6,6,644,274,[0,17,61,118,175,233,274]),
'hood':(662,6,356,274,[0,43,94,129,145,184,211,239,260,274]),
'back':(6,292,581,271,[0,31,66,103,144,183,219,250,271]),
'cup':(599,292,419,178,[0,23,45,70,85,95,118,147,178]),
'iron':(599,482,419,81,[0,30,65,103,220,336,380,419]),
'armL':(6,575,314,331,[0,26,54,82,99,123,142,157,179,199,222,254,288,311,331]),
'armR':(332,575,314,331,[0,26,54,82,99,123,142,157,179,199,222,254,288,311,331]),
'legL':(658,575,360,211,[0,30,50,65,89,103,118,148,172,185,200,211]),
'legR':(658,798,360,211,[0,30,50,65,89,103,118,148,172,185,200,211]),
'soleL':(6,918,96,96),'soleR':(114,918,96,96),'base':(222,918,88,88),'well':(322,918,88,88),
'chin':(422,918,47,48),'lining':(481,918,165,45),'milk':(423,978,96,40),'milkTop':(531,978,91,40)}
for i in range(4):layout['run'+str(i)]=(114+(i//2)*290+(i%2)*42,406,31,93,[0,28,53,85,105])
def mapping(m):
    uv=m.U.copy()
    for key,d in layout.items():
        j=(m.labels==key);x,y,w,h=d[:4]
        a,b=m.U[j].transpose(2,0,1)
        if key=='iron':a,b=np.interp(b,range(len(d[4])),d[4])/w,a
        elif len(d)>4:b=np.interp(b,range(len(d[4])),d[4])/h
        uv[j]=np.stack([x+a*w,y+b*h],-1)
    return uv
def K(x):return np.clip(x,0,1)
def S(x):
    x=K(x);return x*x*(3-2*x)
def G(x):return np.exp(-x*x)
def tri(x):return abs((x+1)%2-1)
def ang(u):return 2*np.pi*u
def soft(a,w):return S(a/w+.5)
rand=np.random.default_rng(77).standard_normal((400,400))
def noise(x,y):
    x=x%398;y=y%398
    return linear(rand,x,y)
def brush(x,y):
    # The bristles in each impression travel together.
    a=noise(x*.65,y*.47)
    b=noise(2*x+a*.28,y*.92)
    c=noise(5*x+.55*b,y*1.74)
    return .52*a+.32*b+.23*c+.14*noise(13*x+b,y*4)
concept=np.asarray(Image.open('concept.png').convert('L'),float)
blur=np.asarray(Image.open('concept.png').convert('L').filter(ImageFilter.GaussianBlur(5)),float)
def read(x,y):return linear(concept,x,y)
def tooth(x,y):return read(x,y)-linear(blur,x,y)
def broken(a,d,width,dry):
    return S((width-abs(d)+a*.005)/.006+.5)*S(1.03+dry*1.82)
def daub(x,y):
    # Ragged fields of overlapping planes left by a loaded flat brush
    x=x+y*.38+noise(x*.7,y*.59)*.21
    y=y+noise(x*.36,y*.51)*.26
    def mark(x,y):
        a,b=np.floor(x),np.floor(y)
        v=noise(a,b)
        s=x-a-.5+(y-b-.5)*.31
        return v*(.78+.25*noise(x*5,y))+.4*(y-b)+.30*noise(a*2,b+np.floor(s*2.2))
    return mark(x,y)*.55+mark(2.1*x+8,1.7*y)*.37+mark(x*4,y*2.6)*.24
def paint(key,t,q,P,N,transition):
    x,y,z=P.T;nx,ny,nz=N.T
    u=ang(t);sn=np.sin;cs=np.cos
    # Grain in world coordinates has no cut at the back seams.
    l=x+.68*y+.13*z;h=z-.45*y+.22*x
    ch=brush(l*21,h*24)
    dry=noise(l*22-z*16,z*20+y*21)+ch*.58
    br=noise(l*132,h*98)+.37*noise((y+z)*213,(x-z)*221)
    fleck=daub(l*36+z*3,h*24)
    ch=.55*ch+.74*fleck
    edge=ch+.52*br
    pendant=key.startswith('run')
    
    refl=K(-nz+.15*ny)
    if key.startswith('milk'):return x*0+255
    if key=='lining':return 12+ch*5
    if key.startswith('sole'):return 76+24*ch
    if key=='coat':
        # Broad hanging folds interrupted by the gathered, overlapping back panel.
        a=u-pi
        b=q/6
        warp=a+.045*sn(q*1.8+sn(a*3))+.043*ch
        wave=sn(warp*9+.54*sn(a*4+2)+.42*q)+sn(warp*16+q/2)*.46
        f=brush(warp*12+b*3,b*7)
        wash=read(1556+tri(warp*1.4+.41)*116,676-160*tri(q*.183+.17))
        c=32+12*wave+7*f+19*refl+8*nx+.38*(wash-40)+7*ch
        c+=8*K(1-b)+8*G((q-.27)/.2)-19*S((q-4.65)*.9)
        # Secondary flap / shadow under the patched outer layer
        flap=q-2.02-.39*cs(5*a+.2)-.55*sn(2*a)-.36*sn(8*a)-.08*edge
        c*=1-.56*S(-flap*15)*G(flap/.76)
        c+=(9+11*f)*G((flap-.32)/.49)+28*G(flap/.055)-11*G((flap+.07)/.06)
        # Worn apron with a low arched bottom, side welts, rolled lip and piercings.
        dx=(a+.033+.027*sn(q+.2))*(1.16-.05*q)
        bottom=1.25+.45*dx**2+.14*sn(4*dx)+.045*edge
        cut=np.minimum(q-bottom,(.74-abs(dx))*3.5+.032*edge)
        apron=read(122+tri(dx*.90+.33)*68,375+130*tri((q-bottom)*.196+.87))
        crease=q-3.7-1.40*abs(dx)**1.51+.26*dx+.041*edge
        leather=(apron*.76+4+ch*6+8*f+14*refl)*(1-.46*K((q-2.85)/2.27))
        leather+=6*sn(11*dx+q)+9*G((q-1.7)/.68)-14*G(crease/.18)+13*G((crease+.26)/.22)
        leather+=-21*G((crease+.74)/.095)+14*G((crease+.91)/.13)
        leather+=7*G((crease-1.11)/.15)-14*G((crease-.93)/.19)
        leather+=46*G((cut-.038)/.047)-22*G((cut-.128)/.055)+13*G((cut-.202)/.033)
        stitch=sn(55*dx+q*13)
        leather+=G((cut-.145)/.033)*K(stitch*4)*S(.46+ch)*80
        c=mix(c*(1-.78*G(cut/.34)),leather,soft(cut,.035))
        c+=16*G(q/.11)+8*G((q-.4)/.08)
        # Dry, only on the upper ridges and the very outside of the hanging cloth.
        crest=np.where(x<0,-pi*.5,pi*(.4167+.012*S(q-4)))
        rim=broken(edge,(a-crest)*(.437-.026*q),.015,.56+dry*.53)
        rim*=S(1.03+.64*cs(q*4+3*sn(4*a))+ch)
        rim*=S(q*1.28-.52)*S(5.9-q)
        tile=cs(q*5.4+.62*sn(a)+.43*ch)
        rim*=.08+.88*S(.31+tile*.98)
        rim*=S(1.1+sn(q*2+a)*.75)
        c+=K((q-.26)*3)*G((q-1.49)/1.35)*11
        c+=19*G((cut-.074)/.066)*K(.73+dry)
        # the thin, polished corners of the apron and several coarse tack holes
        for side in (-1,1):
            r=((dx-side*.64)*2.7)**2+(q-bottom-.32)**2
            c+=79*G((r-.004)/.003)-42*G(r/.0012)
        c+=daub(a*14+sn(q),q*1.4)*8
        c+=K(1-q/2)*16+16*G((flap-.16)/.13)*K(dry+.23)
        c=mix(c,208+11*ch,rim*.89)
        return np.maximum(8,c)+br*2.1
    if key=='chin' or key=='hood':
        # A pale worn wedge. Two underlit planes either side of a narrow cleft.
        xx=x-.012+.006*sn(z*36)
        fold=z-1.274-.38*abs(xx)-.065*xx-.001*ch
        patina=read(227+np.clip(xx*298,-9,9),np.clip(258-(z-1.243)*363,223,269))
        face=(77+.45*patina-25*nx+39*refl+8*ch)*S((1.351-z)*10.6)
        face+=-51*G(fold/.005)+27*G((fold+.009)/.006)-12*G((xx-.003)/.004)
        face+=-31*G((abs(xx)-.025+.33*(1.269-z))/.005)+27*G((xx-.011)/.007)
        face+=28*G((z-1.224-.17*abs(xx))/.005)-14*G((z-1.213-.26*abs(xx))/.004)
        face*=.53+.47*S((y-.573)/.066)
        if key=='chin':return face
    if key in ['hood','back','armL','armR'] or pendant:
        c=x*0+29
        # White lead is painted in continuous layers in object space.
        # Worn cloth on each side stays near the value of the ink wash.
        if key=='hood':
            a=u-pi
            wash=read(228+np.sign(a)*(21+44*tri(.66*a-.08*q)),60+63*tri(.23*q+.35*a))
            folds=sn(8*a+q*.33+ch*.18)+.45*cs(16*a-q*.94)
            c=18+wash*.35+folds*9+ch*10+refl*16+G(a/.86)*15
            c+=-17*G((abs(a)-.84+.08*q+ch*.06)/.16)+19*G((abs(a)-.62+.07*q+ch*.055)/.12)
            c+=11*sn(7*a+.42*q+sn(4*a)*.6)*G((q-1.1)/1.1)
            c+=broken(edge,a*.17,.011,dry+.33)*19*S((2.6-q)*3)
            c+=broken(edge,(abs(a)-1.53-.12*sn(q*2))*.21,.008,dry-.1)*36*S((2.46-q)*2)
            c+=16*G((q-2.8)/.19)-13*G((q-2.46)/.15)
            c-=13*G((abs(a)-1.36)/.28)
            # Cut edge of black velvet folds into the void.
            c=mix(c,7+4*ch+G((q-4.3)/.37)*9,S((q-3.23)*1.34))
            c+=broken(edge,(q-3.35)*.026,.005,dry+.13)*(120+44*G(a))
            c+=38*G((q-3.18)/.18)+26*G((q-2.75)/.065)*K(.5+ch)
            # Light reaches only the chin, crescent crease under the mouth and worn tip.
            c=mix(c,face,S((q-6.33)*1.1))
            c+=20*G((abs(a)-1.94)/.15)*G((q-1.6)/1.2)
        if key=='back':
            fold=sn(9*u+.6*q+cs(2*u)*1.4+ch*.38)
            wash=read(1471+tri((x+y*.35)*2.5)*105,202-65*tri(q*.163+.4))
            c=19+wash*.35+9*fold+6*ch+14*refl-12*K(ny)
            c+=13*G((z-1.39+.4*x-.15*ch*.15)/.094)
            f=q-1.3+.54*sn(u*3+.2)+.4*sn(u+1)+.056*edge
            c+=14*G((f-.34)/.46)-20*G(f/.17)+11*G((f+.26)/.15)-10*G((f+.57)/.19)
            c*=.84+.16*S((q-.12)*1.8)
            c+=daub(u*9+q*.4,q*2)*9
            c+=8*G((q-2.7)/1.17)+8*refl
            c+=broken(edge,(abs(u-pi)-1.57)*.32,.012,dry+.18)*S((1.31-z)*10)*58
            c+=G((q-1.1+.23*sn(4*u)+ch*.064)/.11)*15
            c=mix(c,14+ch*6,S(1-q*3.7))
        if key.startswith('arm'):
            s=1 if key=='armL' else -1
            a=u-.17*s
            di=sn(a*.999+q*.21+.36*s)
            b=q+.72*sn(a*2+.16*q)+.28*cs(3*a-1.3)+.066*edge
            wash=read(105+53*tri(t*1.99+.26*s+.05*sn(q)),190+100*tri(q*.107+.02*s))
            c=14+wash*.47+7*ch+10*refl+6*di-7*nx
            for y0,width,lift in [(1.8,.46,13),(3.43,.53,19),(5.66,.53,21),(7.31,.48,27),(8.55,.28,13)]:
                d=b-y0
                c+=lift*G((d+.46)/width)-.92*lift*G(d/(width*.51))
            c+=13*G((q-7.49+.28*di)/.32)-22*G((q-8.55+.11*di)/.39)
            c+=13*sn(u*9+.46*q+ch*.58)*G((q-3)/3)
            rim=broken(edge,(t-.501+.011*sn(2*q))*.82,.013,dry+.52)
            c+=G((b-4.92)/.53)*13+G((b-7.1)/.2)*15
            c+=G((q-5.44)/2.4)*9+G((q-4.6)/3.8)*10*refl
            c=mix(c,200+7*ch,rim*S((8.35-q)*2)*S((abs(nx)-.40)*3)*S((abs(x)-.379)*21)*S(.42+.8*cs(q*2.75+1.8+ch*.53)))
            # Neither cuff nor wrist joint separates the skin from the iron.
            r=sn(u*4+q*.42+ch*.28)
            skin=(90+24*r+ch*12+36*refl-24*nx-18*cs(u))*(.43+.57*S((q-8.5)/2))
            skin+=15*G((q-9.2)/.19)
            iron=43+24*r+15*ch+89*refl-15*nx
            c=mix(c,mix(skin,iron,S((q-10)/4)),S((q-8.44+.07*edge)/.6))
            c+=broken(edge,(t-.496)*.41,.008,dry+.48)*144*S(q-8.7)
            c+=G((t-.25)/.048)*S(q-9)*74
            c+=daub(u*5-q*.82,q*1.7)*10
            metal=45+18*ch+9*sn(9*u+q*.43)+76*refl-18*nx
            c=mix(c,metal,S((q-11-.21*ch)/2.7))
            c+=29*G((t-.465)/.036)*S(q-9)
        # Weight and overlap of the old splashes. Flow follows gravity and gathers on the left.
        # Across the shoulder cuts, paint through in a single physical coordinate frame
        shadow=31+ch*10+refl*19+8*sn(y*47+z*28+ch*.33)
        shadow-=13*G((z-1.39-x*.29+y*.16)/.048)*K(.53+nx)
        c=mix(c,shadow,transition)
        bend=.008*edge+.008*noise(x*61+y*56,z*17)+.016*noise(x*24+y*17,z*6.3)
        d0=z-1.602+.44*x+.035*sn(11*x+7*y)+.019*sn(31*x+13*y)
        d0-=.55*np.maximum(0,y-.32)+.06*np.maximum(0,y-.12)
        d0+=bend
        d1=z-1.627+.30*x+.078*sn(7*x-5*y)+.031*sn(14*y+23*x)+.008*edge
        d2=z-1.692+.25*x+.044*sn(x*18+2*y)+.032*cs(y*19-x*11)+bend*.85
        for cx,cy,w,drop in [(.235,-.16,.045,.098),(.135,-.23,.027,.102),(.09,-.25,.014,.142),(.48,.25,.047,.132),(.40,.10,.052,.125),(.362,.388,.023,.116),(-.111,-.167,.029,.11)]:
            d0+=drop*G((x-cx)/w)*G((y-cy)/.146)
        for index,d in enumerate([d0,d1,d2]):
            d=np.minimum(d,.335-y+.24*x+.016*ch+.04*sn(19*x)+index*.046)
            d=np.minimum(d,x+.19-.08*sn(9*y)+.009*ch+index*.023)
            d=np.minimum(d,z-1.304+.10*sn(x*10+2*y)+.014*ch)
            wash=read(1561+tri(3*x+y*2)*76,39+tri(d*7+x)*41)
            mat=57+28*index+.25*wash+ch*19+11*brush(x*30+3*y,z*19+x*15)+nz*20
            mat+=18*G((d-.022)/.018)+34*G(d/.007)-18*G((d-.061)/.036)+12*daub((x+y)*36,z*21)
            mat+=21*G((d-.116)/.01)*S(dry*1.7)
            c=mix(c*(1-.57*G((d+.007)/.026)),mat,soft(d,.012))
        # A brush dragged over the upper shoulder ridge from the crown.
        if pendant:
            flow=129+21*ch+29*sn(6.28*t+.2)+24*G((q-2.27)/.29)-18*G((q-1)/.37)+39*G((q-2.89)/.26)
            flow+=21*G((t-.16+.06*sn(q*2)+edge*.015)/.066)
            return mix(c,flow,S((q-.02)/1.13))
        crest=np.interp(-x,[.036,.16,.24,.33,.40,.43,.475],[1.796,1.71,1.622,1.562,1.497,1.45,1.397])
        rim=broken(edge,z-crest+.004,.012,dry+.29)*S((-x-.035)*32)*S((.475+x)*24)
        rim*=S((y+.01)*10)*S((.47-y)*12)
        rim*=.09+.51*S(.50+.66*sn(61*x+16*y)+ch*.53)
        c=mix(c,223+9*ch,rim)
        c=mix(c,222+9*ch,broken(edge,(z-1.793+.32*abs(x-.045)),.012,dry+.42)*S((.34-y)*14)*K(nz))
        return np.maximum(6,c)+br*2

    if key.startswith('leg'):
        s=1 if key=='legL' else -1
        # Crust with a fractured upper edge and a pooled lip around the foot.
        height=K((q-4.67)/6.34)
        a=u+z*.75+s*.39
        px=(109 if s==1 else 303)+(36+22*height**3)*sn(a*1.98+.26*sn(u))
        wash=read(px,698+height*149)
        shade=113+wash*.48-44+24*ch-23*nx+13*ny+28*refl
        glaze=brush(19*sn(a)+4*cs(a),z*12)
        d=q-4.51+.23*edge+.095*cs(9*a)
        shade+=17*daub(u*4+q*.37,q*1.34)+16*glaze+12*cs(5*u+sn(q)*.4)
        shade+=20*G((q-8.72+.47*ch)/.62)-32*G((q-9.68+.62*ch)/.36)
        shade+=32*G((q-10.01+.17*ch)/.43)-54*G((q-11)/.31)+58*G((d-.34)/.45)-19*G((d-1.02)/.3)
        shade+=18*G((q-7+.45*cs(a*3)+.2*edge)/.12)*S(.56+dry)
        c=15+6*ch+6*sn(u*6+z*33)+10*refl+12*G((q-3.12)/.68)
        shade+=broken(edge,(t-.754)*.84,.014,dry+.38)*63
        shade+=38*G((d-.29)/.26)
        shade-=18*G((q-10.9)/.58)
        c=mix(c,shade,soft(d,.18))
        return c+br*3
    if key=='iron':
        line=cs(u*4+ch*.34)+.52*sn(u*7+.63*y)
        c=40+line*17+ch*17+78*refl-15*nx
        c+=G((t-.25)/.033)*(144+16*dry)+G((t-.76)/.023)*95
        c+=G((t-.51)/.043)*79-G((t-.36)/.044)*20
        return mix(42+15*ch+65*refl-18*nx,c,S(q/1.83))+br*3
    if key=='cup':
        e=q+.047*edge
        a=u+q*.056
        flat=read(217+72*sn(u+.67),615+64*tri(.29*q+.05*sn(u*3)))
        c=flat*.61+3+11*ch+65*refl-nx*26+9*sn(17*a+edge*.19)
        c+=G((e-.77)/.24)*14-27*G((e-3.28)/.15)+24*G((e-3.5)/.17)
        c+=G((t-.72)/.021)*63+G((t-.23)/.045)*46
        c=mix(c,31+12*ch+8*sn(7*u)-nx*15,S((e-4.53)*1.26))
        c+=18*G((e-.42)/.21)*S(.68+dry)+153*G((e-4.26)/.34)+72*G((e-4.92)/.15)+27*G((e-5.84)/.84)
        return c+br*2
    if key=='base':return 104+15*ch
    if key=='well':return 19+6*ch
    raise KeyError(key)
def bake(models,filename='tmp/ink.jpg'):
    tex=np.full((1024,1024),38.);valid=np.zeros_like(tex,dtype=bool)
    for m in models:
        uv=mapping(m)
        seam=np.zeros(len(m.P))
        if 'back' in m.loops:
            for name in ['armR','armL','hood']:
                seam[m.loops[name][0]]=1
        for key in np.unique(m.labels):
            f=np.where(m.labels==key)[0];data=uv[f].reshape(-1,2)-.5
            for x,y,idx,w in sample(data,np.arange(len(data)).reshape(-1,3),(1024,1024)):
                ids=m.T[f[idx]]
                P=interp(m.P[ids],w);N=interp(m.N[ids],w)
                N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-6)
                p,q=interp(m.U[f[idx]],w).T
                transition=S(((seam[ids]*w).sum(1)-.35)/.65)
                c=paint(key,p,q,P,N,transition)
                tex[y,x]=np.clip(c,4,255 if key.startswith('milk') else 231);valid[y,x]=True
    print('coverage',valid.mean())
    for rep in range(7):
        mask=valid.copy()
        for axis in range(2):
            for d in [-1,1]:
                take=np.roll(mask,d,axis)&~valid
                tex[take]=np.roll(tex,d,axis)[take];valid[take]=True
    Image.fromarray(np.uint8(tex)).filter(ImageFilter.UnsharpMask(radius=1.4,percent=41,threshold=4)).convert('RGB').save(filename,quality=98,subsampling=0)
    return np.asarray(Image.open(filename).convert('L'),float)
if __name__=='__main__':
    models=[body(),milk()]
    tex=bake(models)
    for i,m in enumerate(models):np.save("tmp/uv%d.npy"%i,mapping(m))
    turn(*geom(models),np.vstack(list(map(mapping,models))),tex,'tmp/ink.png')
