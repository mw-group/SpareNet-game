"""Paint on the surface in a mixture of pattern-piece, object and tangent coordinates.
All inks are baked down to a single sRGB atlas. No runtime shader required."""
import numpy as np
from numpy import abs, sin,cos,pi,sqrt,maximum as mx, minimum as mn,exp,clip
def sat(x):return np.clip(x,0,1)
def a2(x):return np.asarray(x)[...,None]
def mix(a,b,f):return a+a2(sat(f))*(np.asarray(b)-a)
def sm(t):return sat(t)**2*(3-2*sat(t))
def ga(t):return exp(-t*t)
def inside(t,w=.002):return sat(.5-t/w)
def stripe(t,width):return inside(abs(t)-width,width*.65)
def ell(x,y):return sqrt(x*x+y*y)
def softbox(x,y,k=4):return (abs(x)**k+abs(y)**k)**(1/k)
def noise(x,y,z):return sin(263*x+312*y+127*z)*sin(324*z-102*y+177*x)
def fold(t,w):return .11*ga((t+w)/w)-.27*ga(t/(w*.60))+.055*ga((t-1.8*w)/w)
def color(tag,x,y,z,nx,ny,nz,ao,u,v,a,b):
    length=mx(1.e-5,sqrt(nx*nx+ny*ny+nz*nz))
    nx/=length;ny/=length;nz/=length
    X=abs(x)
    def C(c):return np.ones((len(x),3))*c
    L=ny*-.31+nz*.92+nx*-.22
    lit=sat(.55+.49*L)
    def ramp(a,b,c,t):
        return mix(mix(C(a),b,t*2),c,t*2-1)
    def highlight(base,power,hot=[255,255,250]):return mix(base,hot,power)
    white=ramp([126,90,91],[232,207,182],[255,252,238],lit)
    orange=ramp([142,40,11],[247,100,6],[255,182,12],lit)
    ink=ramp([13,13,28],[36,40,62],[76,92,119],lit)
    navy=ramp([9,9,23],[21,23,37],[52,60,83],lit)
    iron=ramp([21,19,35],[77,87,107],[157,170,190],lit)
    steel=ramp([74,57,66],[181,177,190],[250,250,255],lit)
    cream=white*.67+C([94,88,75])
    shine=ga((L-.85)/.11)*.19+ga((L-.96)/.038)*.4
    orange=highlight(orange,shine,[255,243,152])
    leather=ink*a2(1+.04*noise(x,y,z))
    paper=[255,234,184]
    black=[16,10,23]
    # extruded border on leather / trim
    def trim(base,t,width,dark=black,light=paper):
        result=mix(base,dark,stripe(t,width))
        return highlight(result,.65*ga((t+width*1.35)/(.6*width)),light)
    def badge(base,fill,d,w,edge=[84,39,24]):
        tmp=mix(base,edge,inside(d-w*.55,w*.72))
        tmp=mix(tmp,fill,inside(d,w*.8))
        tmp=highlight(tmp,.70*ga((d+1.43*w)/(.37*w)),[255,230,150])
        return tmp*a2(1-.2*ga((d+.55*w)/(.49*w)))
    def screw(base,D):
        T=ramp([26,28,45],[140,152,178],[244,240,213],.49+.47*cos(D*9.0))
        return mix(base,T,inside(D-1,.14))
    def tex(ux,uy):
        i=np.floor(ux).astype(int);j=np.floor(uy).astype(int)
        return mix(mix(ref[j,i],ref[j,i+1],ux-i),mix(ref[j+1,i],ref[j+1,i+1],ux-i),uy-j)
    if tag=='suit':
        # ivory leather with navy gussets and ochre piping
        q=mn(u,12-u)
        panel=abs(q-3)-.53-.24*cos((v-4)*1.19)
        side=leather*a2(.78+.21*sat(cos(v*22+q*2)))
        col=mix(white,side,inside(panel,.04))
        col=trim(col,panel,.043,[28,22,35],[255,174,49])
        col=mix(col,trim(col,X-.001,.003),q<1.4)
        col=mix(col,white,sm((2.98-v)*1.33))
        col=mix(col,trim(white,q-3.10,.115,[30,34,55],[255,169,60]),sm((2.62-v)*2.1))
        # tension around waistband and sleeves
        f=.75*fold(v-3.4+.39*cos(q*1.7),.16)*ga((q-4.1)/1.8)
        f+=.79*fold(v-4.2+.39*cos(q*2.2),.14)*ga((q-4.1)/1.6)
        f+=.69*fold(v-1.93-.24*sin(q*2),.136)*ga((q-5.2)/1.18)
        f+=.52*fold(v-6.1+.64*sin(q*2.5),.14)*ga((q-4.2)/.6)
        f+=.4*fold(v-7.3+.65*cos(q*1.5),.20)*ga((q-4.1)/.8)
        col=col*a2(1+f)
        col=trim(col,v-2.55+.18*cos(q*pi/3),.055)
        col=mix(col,ink,(abs(v-2.33+.18*cos(q*pi/3))<.12)&(q>3.16))
        col=mix(col,orange,(abs(v-2.33+.18*cos(q*pi/3))<.082)&(q>4.89)&(q<5.84))
        col=mix(col,trim(col,q-1.94,.055),sm((v-5.5)*1.5)*sm((8.75-v)*4))
        col=mix(col,navy,(v<1.47)&(q>4.85)&(X<.028+(.9-v)*.04))
        col=trim(col,v-8.5+.39*cos(q*1.6),.069)
        col=mix(col,navy,(v>8.55-.39*cos(q*1.6)))
        # graphic swallow from the turnaround, across the shoulder blades
        xx=(x+.005)/.222;hh=((z-1.298)*.65+(y-.192)*-.76)/.195
        bird=mn(ell((xx+.136)/.218,(hh-.018)/.146),ell((xx-.05)/.262,(hh+.016)/.105))
        bird=mn(bird,mx(abs((hh-.104-.21*xx)/.108),abs((xx+.34)/.124)))
        for d in [1,-1]:
            wing=mx(ell((xx-.095)/.446,(d*hh-.052)/.328),2-ell((xx-.36)/.328,(d*hh-.178)/.209))
            wing=mx(wing,1+(xx-.051-d*hh*1.08)*3)
            bird=mn(bird,wing)
            bird=mn(bird,mx(abs(d*hh-.32*xx+.026)/mx(.006,.115-.204*xx),abs((xx-.326)/.162)))
        bird=mn(bird,mx(abs(hh-.024-.12*xx)/mx(.005,.18+.36*xx),abs((xx+.392)/.109)))
        emblem=ramp([204,50,3],[249,94,5],[255,161,7],.42+hh*1.4)
        emblem=mix(emblem,navy,ell(xx+.350,hh-.058)<.026)
        col=mix(col,emblem,inside(bird-1,.063)*(q>4.0))
        col=mix(col,orange,inside(abs(hh+.330-.145*xx)-(.025-.056*abs(xx)))*(abs(xx)<.336)*(q>4.0))
        # rolled collar
        t=v-9+.12*cos(pi*u/3)
        scarf=orange*a2(1+fold(t-.49,.21)+fold(t-1.75+.26*cos(q*1.78),.24)+.6*fold(t-2.8,.23))
        scarf=trim(scarf,t-.18,.052,[127,42,5],[255,195,58])
        col=mix(col,scarf,t>0)
        col=mix(col,navy*a2(1+fold(v-13.6+.2*cos(q*3),.2)),v>12.88)
        # squared off, folded silk end on the back
        tail=mx(abs(x)/.090,(8.47-v+.08*cos(x*24))/.85)
        flap=orange*a2(1+.15*ga((X-.070)/.009)-.12*ga((X-.054)/.015))
        col=mix(col,badge(col,flap,tail-1,.083), (q>4.2)&(v<10.05))
    elif tag=='leg':
        # seam sweeps down outside leg, flex bellows at the knee
        sdist=u-3.10+.31*ga((v-3.97)/1.48)-.16*ga((v-9)/1.9)
        col=white*a2(1+.009*noise(x,y,z))
        col=trim(col,sdist,.107,[30,34,55],[255,169,60])
        col=highlight(col,.30*ga((sdist+.31)/.115))
        col=col*a2(1+.56*fold(v-2.4+.73*cos(u*1.73),.13)*ga((u-2.25)/.74))
        col=mix(col,ink,(u>4.45)&(u<6.2)&(v>11.65))
        knee=abs(v-6.11)-1.56+.22*cos(u*pi/2)
        col=mix(col,leather*a2(.77+.3*sat(cos((v-.25*cos(u*2))*14))),inside(knee,.1))
        col=trim(col,knee,.056)
        delta=mn(abs(u-1.64),8-abs(u-1.64))
        d=softbox(delta/2.15,(v-6.08)/1.68,2.72)
        col=badge(col,orange,d-1,.074)
        d2=softbox((delta+.11*cos(v*2.2))/1.51,(v-6.13)/1.255,2.48)
        col=badge(col,highlight(orange,.82*ga(delta/.56)*ga((v-5.51)/.174)),d2-1,.068,[180,56,5])
        col=highlight(col,.58*ga((d2-.82)/.068)*ga((v-5.7)/.56))
        f=fold(v-4.24+.45*cos(u*1.7),.18)*ga((u-2.85)/.85)+fold(v-8.08-.40*cos(u*1.9),.16)*ga((u-3.65)/.8)
        f+=fold(v-11.65-.41*cos(u*2.2),.20)*.74
        col*=a2(1+f)
        boot=mix(leather,navy,(v>14.7-.49*cos((u-1)*pi/2)))
        boot=trim(boot,v-13.6+.19*cos(u*pi/2),.080)
        boot=trim(boot,v-14.77+.49*cos((u-1)*pi/2),.073)
        boot=mix(boot,iron*.75,(v>15.76+.13*cos(u*1.5)))
        boot=mix(boot,orange,(abs(u-3.2)<1.29)&(abs(v-14.53-.45*cos(u*1.90))<.166))
        boot=screw(boot,ell((u-3)/.27,(v-13.75)/.35))
        tongue=mn(abs(u-1),8-abs(u-1))
        boot=mix(boot,iron*.73,(tongue<.65)&(v<15.7)&(v>13.8)&(cos(v*12)>-.33))
        boot=mix(boot,cream*.84,(v>15.78)&(v<16.21))
        boot=mix(boot,navy,v>16.21)
        col=mix(col,boot,v>12.22)
        col=trim(col,v-12.26,.087)
    elif tag=='arm':
        dist=mn(u,8-u)
        col=mix(white,leather,dist>3.34)
        col=trim(col,dist-3.32,.09)
        col=trim(col,dist-1.78-.12*cos(v),.054,[51,47,55])
        col=trim(col,v-.07,.08,[48,36,46])
        elbow=softbox((u-6)/1.54,(v-6.78)/1.63,2.45)
        col=mix(col,leather,elbow<1)
        col=trim(col,elbow-1,.062)
        col=highlight(col,.21*ga((elbow-.59)/.066))
        col=mix(col,navy,(elbow<.48)&(cos((v+abs(u-6)*.32)*14)>.05))
        f=fold(v-6.12-.48*cos(u*1.95),.19)+fold(v-7.14-.52*cos(u*1.58),.201)
        f+=.74*fold(v-7.85-.4*cos(u*2),.174)+.5*fold(v-4.05-.22*cos(u*2.25),.14)
        col=col*a2(1+f*(.22+.7*ga((u-2)/2)))
        # rounded hard shoulder shell
        offset=mn(abs(u-.39),8-abs(u-.39))
        d=softbox((v-1.83-.26*cos(offset*1.5))/1.578,offset/2.085,2.28)
        col=badge(col,highlight(orange,.59*ga((dist-.64)/.42)*ga((v-1.69)/.36)),d-1,.069)
        col=highlight(col,.46*ga((d-.77)/.043)*ga((v-1.5)/1.12))
        t=v-8.71-.13*cos(pi*u/2)
        cuff=orange*a2(1+.14*ga(dist-.9)-.18*ga((dist-2.4)/.28))
        cuff=trim(cuff,t-.21,.073,[170,63,15])
        cuff=trim(cuff,v-11.64,.065,[148,47,11])
        cuff=highlight(cuff,.46*ga((dist-1.36)/.087))
        col=mix(col,cuff,(t>0)&(v<=12))
        col=trim(col,t,.092)
        # padded curled glove, four articulated fingers, thumb welt
        fg=(X-.343)/.0315+2+.14*(v-15)
        phase=fg-np.floor(fg)
        pad=softbox((phase-.5)/.5,(v-15.37-.22*cos(pi*fg/2))/1.57,3)
        glove=mix(leather,iron*.82,inside(pad-.884,.25))
        glove=mix(glove,black,inside(mn(phase,1-phase)-.107,.12)*(v>14.05))
        glove=highlight(glove,.36*ga((phase-.28)/.096)*ga((v-14.78)/.64))
        glove=trim(glove,v-15.29-.16*cos(pi*fg/2),.051,[25,17,35],[117,118,155])
        glove=trim(glove,v-16.03-.18*cos(pi*fg/2),.044,[25,17,35],[92,95,130])
        glove=trim(glove,v-13.1,.086)
        glove=mix(glove,orange,(v>13.34)&(v<13.67)&(X>.31))
        glove=mix(glove,leather,(u>3.46)&(u<6.57))
        col=mix(col,glove,v>=12)
    elif tag in ['helm','top']:
        # midnight enamel: violet bounce, cool sky and a warm key
        H=mx(0,nz*.734-ny*.36-nx*.572)
        col=ramp([11,11,26],[37,42,67],[83,101,131],lit)
        col=highlight(col,.24*ga((nz-.47)/.19)*ga((ny-.61)/.34),[145,181,229])
        col=highlight(col,.48*H**39+.43*H**180)
        col=highlight(col,.27*ga((nz-.64)/.022)*ga((y+.24)/.09))
        stripe_t=X-.026
        line=trim(col,stripe_t,.0022)
        line=mix(line,cream,inside(stripe_t+.002))
        col=mix(col,line,(z>1.669)|(y>-.194))
        if tag=='helm':
            front=abs(u-10)
            # helmet sill rises towards the rear
            lip=z-1.503-.205*(y+.17)
            col=mix(col,navy,lip<0)
            col=trim(col,lip,.0033,[8,9,18],[142,158,190])
            col=mix(col,ink*.70,(v<3)&(y<-.235))
            col=mix(col,trim(col,v-2.27,.097,[15,12,19],[144,166,201]),(y<-.072))
            col=highlight(col,.56*ga((y+.194)/.051)*ga((z-1.691+(y+.194)*.32)/.0045))
            col=highlight(col,.46*ga((X-.096)/.013)*ga((z-1.629+(X-.096)*1.1)/.008)*(y>-.121))
            vent=(z-1.599-.28*(y+.054))
            width=.008*sat(1-((y+.052)/.053)**2)
            col=mix(col,black,(abs(vent)<width)&(front>4.1))
            col=highlight(col,.42*ga((vent+width+.003)/.0023)*sat(width*100))
            col=mix(col,line,(X<.036)&(y>-.086)&(z>1.548))
            col=mix(col,navy*.79,(front<4.68)&(v>=3)&(v<11.46))
            fx=clip(232.3+x*420,170,294)
            fy=clip(189+(1.568-z)*440,134,247)
            mask=(v>=3)&(v<11)&(front<4.07)
            face=tex(fx,fy)
            face=255*(face/255)**1.23
            col=mix(col,face,mask)
            ao=ao+(1-ao)*mask
            col=highlight(col,.29*ga((v-11.44)/.095)*(front<4.75))
            d=ell(y+.201,z-1.607)/.028
            col=mix(col,black,inside(d-1.25,.1))
            col=screw(col,d)
    else:col=machine(tag,x,y,z,nx,ny,nz,u,v,a,b,ink,navy,iron,steel,orange,cream,white,C,ramp,badge,trim,highlight,screw)
    return col*a2(.10+.90*ao)
def machine(tag,x,y,z,nx,ny,nz,u,v,a,b,ink,navy,iron,steel,orange,cream,white,C,ramp,badge,trim,highlight,screw):
    X=abs(x)
    def chrome(theta):
        t=cos(theta)
        c=ramp([64,52,62],[190,179,173],[222,236,255],sat(.56+.48*t))
        c=mix(c,C([55,61,82]),.80*ga((t+.32)/.23))
        c+=a2(65*ga((t-.62)/.17)+42*ga((t+.91)/.053))
        return c
    hot=[255,253,213]
    brown=[133,48,13]
    if tag=='bike':
        h=mn(u,16-u)
        # Gunmetal crankcase, rows of brushed cooling fins, cast cover
        panel=softbox((y+.038)/.242,(z-.558)/.190,4)
        block=badge(navy,iron*.69,panel-1,.044,[11,10,24])
        slat=softbox((y+.045)/.218,(z-.585)/.125,7)
        phase=((z+.007)*19)%1
        fins=mix(ink*.43,ramp([76,68,84],[192,181,171],[234,240,255],phase),inside(abs(phase-.53)-.292,.10))
        block=mix(block,fins,inside(slat-1,.05))
        # intake on front
        rib=softbox(x/.110,(z-.609)/.13,6)
        part=(z*23)%1
        grill=mix(navy*.45,ramp([74,65,74],[180,182,191],[249,250,255],part),inside(abs(part-.49)-.30,.11))
        block=mix(block,grill,(y<-.249)&(rib<1))
        d=ell(y-.025,z-.504)
        cover=badge(block,iron*.79,d-.129,.008,[6,9,24])
        cover=badge(cover,navy,d-.105,.005)
        cover=badge(cover,ink*1.2,d-.071,.004,[70,61,66])
        cover=trim(cover,d-.048,.004,[14,20,32],[130,155,179])
        angle=np.arctan2(z-.504,y-.025)
        cover=screw(cover,ell((d-.117)/.011,sin(angle*4)/.36))
        cover=mix(cover,steel*.8,(d<.039)&(abs((y-.024)+1.5*(z-.504))<.013))
        block=mix(block,cover,(X>.087)&(v<7.7))
        # orange race panel and long navy blade taper
        edge=4.98-.27*y+.29*cos((v-3.2)*1.04)
        side=orange*a2(1-.19*ga((h-4.8)/.55))
        side=highlight(side,.57*ga((h-3.22)/.085))
        side=highlight(side,.34*ga((h-3.43)/.23)*ga((y+.15)/.245))
        # ivory dawn, three swept-back feathers
        Y=y+.283;Z=z-.826-.14*Y
        sun=ell(Y,Z)
        mark=inside(sun-.050)
        phi=np.arctan2(Y,Z)
        mark=mx(mark,inside(abs(sin(4.5*phi))-.15,.10)*inside(abs(sun-.072)-.010)*sat((Z+.045)*70))
        for j,(w,dy,k,up) in enumerate([(.024,.342,.13,.018),(.019,.257,-.076,-.010),(.016,.184,-.34,-.032)]):
            t=Y/dy
            curve=Z-up-k*Y-mx(t-.55,0)**2*.104
            thickness=w*sat(1-t**6)
            mark=mx(mark,inside(abs(curve)-thickness,.004)*(t>.00)*(t<1)*inside(.061-sun))
        side=mix(side,cream,mark*(h>2.39))
        side=trim(side,h-edge+.23,.065,brown,[255,193,38])
        side=mix(side,cream,(h-edge>-.18))
        side=badge(block,side,h-edge,.067)
        # navy radiator cheeks
        cut=(y+.33)-.31*(.8-z)
        side=mix(side,trim(navy,cut-.034,.004,[31,38,59],[255,133,25]),(v<2.51)&(cut<0)&(h>3.72))
        tank=highlight(orange,.79*ga((h-1.23)/.12)*ga((y+.24)/.17))
        tank=mix(tank,cream,X<.026)
        tank=trim(tank,X-.036,.003,brown,[255,186,20])
        tank=mix(tank,ink,h>2.06-.42*ga(y/.22))
        tank=screw(tank,ell(x+.002,y+.211)/.051)
        tank=trim(tank,h-2.71,.047)
        col=mix(side,tank,h<=2.82-.28*sin(v*.68))
        col=trim(col,h-2.82+.28*sin(v*.68),.055,[74,29,16])
        # seat rail and rising tail stripe
        sill=4.4+.48*ga((v-11)/1.45)
        fair=badge(navy,orange,h-sill,.095)
        fair=mix(fair,cream,abs(h-sill+.64)<.148)
        fair=highlight(fair,ga((h-1.25)/.075)*.76)
        fair=mix(fair,cream,(h<.37)&(v>11.8))
        fair=mix(fair,navy,h>5.47)
        fair=mix(fair,ink*.67,(h>6)&(h<6.47))
        seat=softbox((v-8.98)/2.97,h/2.65,4.6)
        body=badge(fair,ink*.77,seat-1,.045,[11,12,22])
        body=highlight(body,.36*ga((seat-.895)/.016)*sat(2*sin(v*58)))
        col=mix(col,body,inside(6.02+.23*(h-2.6)-v,.05))
        col=mix(col,block,(h>5.67)&(v<7.55))
        col=mix(col,navy*.88,sm((h-7.12)*2)*(v<9.0)*(v>2.4))
        col=highlight(col,.51*ga((h-3.37)/.074)*ga((y-.768)/.122))
        # LED rear lens
        led=(v>=14)&(h<=2)
        col=mix(col,ramp([176,9,8],[255,32,15],[255,99,56],v-14),led)
        col=highlight(col,led*ga((h-1.41)/.11)*.8)
    elif tag=='tail':
        d=softbox((a-.50)/.45,(b-.359)/.267,3)
        col=badge(navy,C([235,9,23]),d-1,.118,[89,14,19])
        col=highlight(col,.9*ga((d-.58)/.126),[255,168,81])
        col=highlight(col,.7*ga((b-.236)/.036)*ga((a-.47)/.29))
    elif tag=='nose':
        h=mn(u,12-u)
        # pearl orange top shell with two rising edges
        col=orange*a2(1-.28*ga((h-3.48)/.41))
        col=highlight(col,.58*ga((h-1.95)/.064)*ga((v-4.7)/1.9))
        col=highlight(col,.34*ga((h-1.77)/.25))
        col=trim(col,v-1.55+.39*cos(h*1.40),.084,brown)
        col=mix(col,navy,(v<1.50-.39*cos(h*1.4)))
        d=v-2.21-.39*h+.40*ga((h-2.62)/.5)
        col=mix(col,ink,(h>1.39)&(d<.2))
        col=highlight(col,.37*ga((d-.14)/.062)*(h>1.39))
        # headlight and satin bezel
        lens=softbox(h/.99,(v-3.50)/.50,4.0)
        col=badge(col,navy,lens-1.47,.078,brown)
        col=badge(col,C([255,213,104]),lens-1.12,.079,[60,25,24])
        col=highlight(col,.97*inside(lens-.89,.24))
        col=highlight(col,.53*ga((v-3.67)/.08)*(h<.82))
        # brow chevrons
        brow=(v-5.05)-h*.755
        col=mix(col,cream,(h<1.26)&(abs(brow)<(.28-.194*h)))
        col=mix(col,navy,(h<.93)&(abs(brow-.64)<(.16-.14*h)))
        # smoked blue windshield with sky reflection
        t=sat((z-1.117)/.173)
        glass=ramp([27,43,73],[58,139,191],[164,234,255],t)
        glass=highlight(glass,.55*ga((x+.042-.034*t)/.015)+.68*ga((x+.072-.026*t)/.004))
        glass=highlight(glass,.31*ga((x-.084+.019*t)/.007))
        glass=highlight(glass,.38*sat(8*(t-.75+X*1.19)))
        glass=trim(glass,h-2.87,.058,[33,38,63],[191,236,255])
        glass=highlight(glass,.75*ga((v-9.85)/.081))
        col=mix(col,navy,(v>6.18+.61*X/.14)|(h>4.1))
        col=trim(col,v-6.26-.61*X/.14,.049,[15,11,22])
        col=mix(col,glass,v>7.0)
    elif tag=='pole':
        col=chrome((u-1.3)*pi/4)
        col=mix(col,orange,(v>3.6))
        col=highlight(col,ga((u-5.58)/.15)*.55*(v>3.6))
        col=mix(col,navy,(v<2.03)|(v>5.58))
        col=screw(col,ell(mn(u,8-u)/.81,(z-.336)/.021))
        col=trim(col,v-3.82,.117,brown)
        col=highlight(col,.63*ga((u-5.036)/.19)*(v>4.0))
    elif tag=='mirror':
        col=mix(ink,orange,v>1.23)
        d=softbox((X-.411+.11*(z-1.17))/.055,(z-1.169-.11*(X-.411))/.028,3.2)
        glass=ramp([37,51,88],[101,180,217],[255,254,227],.52+13*(z-1.171))
        glass=highlight(glass,.74*ga((X-.395+.68*(z-1.15))/.006))
        col=mix(col,badge(col,glass,d-1,.112),y>-.455)
        col=highlight(col,.82*ga((d-1.02)/.089)*sat((z-1.161)*72)*(y<-.461))
    elif tag in ['exhaust','swing','iron','bend']:
        col=chrome((u-2.57)*pi/4) if tag=='exhaust' else steel
        if tag=='exhaust':
            col=trim(col,v-5.15,.063,[27,26,37])
            col=trim(col,v-7.48,.086,[27,26,37])
            col=mix(col,navy,(v>8.65)&(v<10.28))
            col=mix(col,navy*.43,v>11.11)
            col=mix(col,navy,(v<5.1)&(v>4.66))
            col=mix(col,ink,(v>5.45)&(v<6.36)&(u>-.5)&(u<.91))
            col=mix(col,orange,(v>5.65)&(v<6.1)&(u>.22)&(u<.63))
            col=highlight(col,.59*ga((u-1.02)/.12)*ga((v-5.88)/1.25))
        if tag=='bend':
            col=mix(navy,steel,sat(b*1.7-.5))
        if tag=='swing':
            col=chrome((u-1)*pi/3)
            col=mix(col,ink,v<.72)
            col=screw(col,ell(y-.697,z-.33)/.023)
    elif tag in ['fender','fenderedge','amber']:
        col=orange
        if tag=='fender':
            col=highlight(col,.41*ga((X-.013)/.006))
            col=mix(col,navy,v<.78)
            col=mix(col,cream,(v>.89)&(v<1.157))
    elif tag=='plate':
        col=navy
        t=softbox(x/.077,(z-.66)/.075,6)
        col=badge(col,cream,t-1,.086)
        col=mix(col,navy,(z>.693)&(z<.722)&(t<.9))
        col=mix(col,orange,abs(z-.621-.70*X)<.025-.22*X)
        col=mix(col,ink,abs(z-.664-.23*X)<.016-.25*X)
        col=screw(col,ell(X-.052,z-.708)/.008)
    elif tag=='bar':
        col=mix(ink,iron,X<.24)
        col=mix(col,steel,X>.401)
    elif tag=='glass':col=C([195,240,255])
    elif tag=='grip':col=ink*.6
    else:col=navy
    return col
