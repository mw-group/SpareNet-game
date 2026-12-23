"""Projection paint and unlit lighting bake. All the arithmetic here is in
display-referred colours. The texture is the only shading in the game."""
import bpy,os,numpy as np
from numpy import sin,cos,pi,exp,sqrt,abs,arctan2,clip,maximum as mx,minimum as mn
import bake

def sat(x):return clip(x,0,1)
def ease(x):
    x=sat(x)
    return x*x*(3-2*x)
def fade(x,a,b):return ease((x-a)/(b-a))
def mix(a,b,k):return a+(np.asarray(b)-a)*np.asarray(k)[...,None]
def mul(a,k):return a*np.asarray(k)[...,None]
def bell(x,w):return exp(-(x/w)**2)
def line(x,w):return sat((w-abs(x))*1.25+.52)
def read(name):
    im=bpy.data.images.load(os.path.abspath(name+'.png'),check_existing=False)
    w,h=im.size
    p=np.empty(h*w*4,'f')
    im.pixels.foreach_get(p)
    bpy.data.images.remove(im)
    return p.reshape(h,w,4)[::-1,:,:3].copy()*255
def tex(a,x,y):
    H,W=a.shape[:2]
    x=clip(x-.5,0,W-1.01);y=clip(y-.5,0,H-1.01)
    i=x.astype(int);j=y.astype(int)
    return mix(mix(a[j,i],a[j,i+1],x-i),mix(a[j+1,i],a[j+1,i+1],x-i),y-j)
def remap(x,xs,ys):return np.interp(x,xs,ys)
def tube(x,y,xa,ya,xb,yb):
    dx=xb-xa;dy=yb-ya
    t=sat(((x-xa)*dx+(y-ya)*dy)/(dx*dx+dy*dy))
    return np.hypot(x-xa-t*dx,y-ya-t*dy)
def edge(c,d,w,shadow,thread):
    c=mix(c,shadow,1-fade(d,w,w+1.8))
    return mix(c,thread,1-fade(d,w*.4,w+.2))

class Painter:
    def __init__(self):
        self.src=read('concept')
        self.portrait=read('face')
        self.vest=read('wool')
        self.curls=read('hair')
    def curl(self,x,y,z):
        theta=arctan2(x,y)
        ix=abs(((theta/pi-.11*sin(theta)+.038+.027*sin(theta*3)+.025*sin((z-1000)/23))%1)*2-1)
        iy=clip((1192-z)/336+.029*sin(6*theta+.42)+.08*fade(z,960,876),.01,.99)
        return tex(self.curls,ix*(self.curls.shape[1]-1),iy*(self.curls.shape[0]-1))
    def head(self,t):
        u,v,x,y,z,n,f,h,ao,L=self.p
        x=x/1.059
        X=abs(x)
        skin=[1,1.018,1.132]
        if t=='ear':
            xx=1023-(X-162)*1.89+.75*(y-52)
            yy=611-(z-985)*1.94
            rr=mx(1,np.hypot((xx-1022)/93,(yy-611)/82))
            inner=tex(self.portrait,1022+(xx-1022)/rr,611+(yy-611)/rr)
            inner=mix([235,132,86],inner,fade(v,.24,.52))
            inner=mix(inner,[198,93,63],fade(v,.71,.98)*.39)
            ear=mul(inner*skin,.89+.2*L-.31*ao+.07*bell(v-.55,.12))
            # The ear root and cheek use the same triplanar skin and hair paint.
        hair=self.curl(x,y,z)
        if t=='locks':
            # Forelock painted along the sweep of the sculpt, not screen-space.
            a=(u-.5)*26
            q=clip(418+47*a-53*(1-v),150,695)
            p=clip(267-206*v-abs(a)*13,10,285)
            gold=tex(self.portrait,q,p)
            gold=mix(gold,hair,fade(abs(a),1.02,2.24))
            value=(.88+.24*L-.31*ao)*(.61+.47*bell(v-.58,.38))
            # Continue the nape up under the rim of the hat.
            value=mix(value[:,None],(.8+.23*L-.34*ao)[:,None],fade(abs(a),6.1,8.1)*fade(v,.48,.1))[:,0]
            return mul(gold*[1.03,1.03,1.04],value)
        # Frontal landmarks; correct the subtle foreshortening of the source.
        yy=remap(z,[890,915,964,985,1009,1033,1060,1094,1127,1166],[780,738,640,588,544,498,441,366,295,216])
        offset=remap(yy,[200,300,440,550,652,783],[412,412,415,422,423,415])
        xx=offset+2.013*x
        xx-=np.sign(x)*13*bell(abs(xx-415)-132,47)*bell(yy-451,53)
        xx=clip(xx,164,657)
        # Restrict the front swatch to skin. Turn into profile paint across the cheek.
        rim=remap(yy,[200,275,365,565,638,700,735,780],[150,187,241,241,230,188,141,65])
        xx=offset+clip(xx-offset,-rim,rim)
        front=tex(self.portrait,xx,yy)
        # Clean the skin under the central free-standing curl.
        front=mix(front,[253,177,124],fade(yy,343,302)*fade(X,38,26))
        front=mix(front,[235,154,100],fade(yy,265,238))
        # Richer sky reflection under the iris, freckles that hold at 512.
        ir=fade(front[:,2]-front[:,0],8,39)*bell(yy-446,60)
        front+=mul([-10,15,25],ir)
        for fx,fy,wide in [(28,1014,2),(42,1010,1.7),(12,1025,1.4),(74,1006,2),(63,1012,2.3),(84,1016,1.8),(93,1006,1.5),(51,999,1.6),(77,995,1.4)]:
            front=mix(front,[167,78,44],.69*bell(X-fx-1.45*sin(x),wide)*bell(z-fy-1.9*sin(x*.14),wide))
        sx=clip(1162+1.06*y+.12*(z-985),1148,1330)
        sx=mn(sx,1234+123*fade(yy,498,550))
        sy=mn(yy,739+19*fade(sx,1160,1330))
        sx=mx(sx,1190+39*fade(yy,555,495))
        sy=mx(sy,428+76*fade(sx,1250,1177))
        side=tex(self.portrait,sx,sy)
        soft=np.zeros_like(side)
        for du in (-6,0,6):
            for dv in (-6,0,6):
                soft+=tex(self.portrait,sx+du,sy+dv)/9
        side=mix(side,soft,.82)
        a=arctan2(X,y)
        # Keep the whole rounded cheek inside the side swatch, clear of
        # the near ear in the source. Paint the lower cheek across the seam.
        side=mix(side,[242,156,111],fade(a,.9,1.25)*fade(yy,530,650)*.64)
        front=mix(front,side,fade(X,104,117)*fade(yy,538,566))
        c=mix(front,side,fade(a,.804,1.088))
        jaw=.86*fade(a,.74,.978)*fade(z,1010,967)*fade(z,893,932)
        c=mix(c,mul([251,165,117],1+.07*bell(z-941,46)-.06*fade(y,100,50)),jaw)
        c=mix(c,[242,151,110],.51*fade(a,1.2,1.9))
        c=mix(c,[230,141,98],fade(z,909,885)*fade(y,111,70))
        c*=skin
        c=mul(c,1.019-.045*n-.08*fade(h,.1,-.63)-.21*ao)
        c=mul(c,1-.22*fade(v,.846,1)) if t=="face" else c
        # wisps around ears and taper following the angle of the jaw
        edge=1.38-.41*fade(z,1004,1060)-.25*fade(z,970,927)+.027*sin(z*.076)
        q=fade(a-edge,-.033,.029)
        # A little lock curling down and forward at the temples.
        q=mx(q,fade(a,.97+.036*sin(z*.077),1.002+.036*sin(z*.077))*fade(z,1010,1048))
        q=mx(q,fade(a,.89,.932)*fade(z,1090,1134))
        c=mul(c,1-.26*bell(a-edge,.089))
        hair=mul(hair,.8+.23*L-.34*ao)
        result=mix(c,hair,q)
        if t=='ear':
            # A rounded helix ends in a soft lobe with a narrow reflected shadow.
            extent=np.hypot((y-35)/42,(z-984)/43)
            amount=fade(v,.07,.36)
            amount=mx(amount,fade(extent,1,.77)*fade(v,.015,.18))
            
            amount=mx(amount,fade(X,144,154))
            ear=mul(ear,1-.21*bell(X-147,11)*fade(y,42,9))
            ear=mul(ear,1-.094*bell(v-.08,.073))
            ear=mix(ear,mul([239,134,90],.82+.33*L-.35*ao+.08*bell(v-.45,.106)),fade(f,.11,-.19))
            root=mix(result,ear,amount)
            fall=fade(extent,1.12,.92)
            shade=fade(y,52,18)*fade(X,167,146)
            root=mix(root,mul(root,.8+.18*fall),shade)
            return mix(root,hair,shade*fade(extent,1,1.095))
        return result
    def hat(self,t):
        u,v,x,y,z,n,f,h,ao,L=self.p
        if t=='puff':
            # Pull short locks of cream wool over the ball.
            xx=1150+275*sin(2*pi*u+v*.29)
            yy=172+610*v
            c=tex(self.vest,xx,yy)
            c=mix(c,[255,236,208],.47)
            return mul(c,.84+.21*L-.29*ao)
        # Blue-plum felt with warm brushed edges. Seams on the wine ribbon.
        a=2*pi*u
        wave=sin(3*a+v*3+.5*sin(5*a-v))*.6+.35*cos(6*a+v*5)+.15*sin(11*a-v*3)
        press=sin(10*a+v*6+1.2*sin(5*a+v))
        fleck=tex(self.src,1210+34*sin(45*a+v*20),84+24*sin(88*v+.3*cos(49*a)))
        col=mul(np.array([125,54,124]),.81+.32*L+.04*wave)
        if t=='brim':
            edge=bell(v-.44,.087)
            col=mul(col,.72+.25*fade(v,.13,.344)+.14*edge+.08*fade(v,.46,.71))
            col+=mul([51,25,25],edge*.7+.1*press)
            col=mul(col,1-.26*bell(v-.833,.052))
            # Narrow burnished binding on the rolled brim.
            col+=mul([33,15,22],bell(v-.449-.005*sin(4*a),.016))
            col=mul(col,1-.17*bell(v-.515,.018)+.035*bell(v-.376,.027))
            band=v-.83+.006*sin(a*3)
            ribbon=mul([112,32,62],.94+.24*L+.09*wave)
            ribbon+=mul([70,47,32],bell(band-.025,.014)+bell(band-.154,.012))
            col=mix(col,ribbon,fade(band,.0,.009)*fade(band,.177,.16))
            d=np.hypot(mx(0,abs((u*32+.2)%1-.5)-.236)*11,(band-.101)*185)
            col=edge_thread(col,d,1.1,[70,22,53],[255,177,95])
        else:
            col=mul(col,.9+.07*wave+.04*press+.08*sin(7*v))
            col+=mul([51,42,66],bell(v-.31,.26)*L+.11*wave)
            col=mul(col,1-.17*bell(v,.058)-.16*bell(press+1,.17)*bell(v-.22,.27))
        col+=.09*(fleck-[104,48,75])
        return mul(col,1-.52*ao)
    def shoulder(self,x,y,z):
        return tex(self.vest,1144+1.47*y,267+2.9*(826-z)+.53*abs(x)+14*sin(.055*y))
    def body(self,t):
        u,v,x,y,z,n,f,h,ao,L=self.p
        if t=='neck':
            skin=mul([247,165,116],.79+.23*L-.32*ao)
            col=mul([105,121,41],.76+.38*L-.26*ao+.066*sin(u*45))
            skin=mul(skin,.76+.2*bell(v-.45,.5))
            col+=mul([53,31,19],bell(v-.259,.057))
            col=mul(col,1-.28*bell(v-.395,.061))
            return mix(col,skin,fade(v,.401,.427))
        theta=(u-.5)*2*pi
        a=abs(theta);s=np.sign(theta)
        # Fleece wraps onto both flanks. The centre of the jacket and the
        # pocket stay undistorted across the belly.
        yy=remap(v,[0,.07,.126,.19,.28,.444,.532,.64,.747,.836,.915,.963,1],[941,933,917,873,778,601,506,388,276,192,119,98,82])
        xx=391+theta*(255+23*fade(v,.35,.8))
        xx=clip(xx,remap(yy,[82,144,210,410,570,810,941],[285,210,136,134,124,82,175]),remap(yy,[82,145,210,420,600,845,941],[504,547,628,657,648,684,592]))
        front=tex(self.vest,xx,yy)
        # Two softened fold marks and a few faded strokes on the tucked letter.
        paper=fade(xx,527,535)*fade(xx,619,607)*fade(yy,277,289)*fade(yy,372,363)
        crease=yy-322+.132*(xx-574)
        front=mul(front,1+paper*(.14*bell(crease-3,2)-.225*bell(crease,2)-.13*bell(xx-550-.12*(yy-330),2)))
        for j in range(3):
            mark=yy-293-8*j+.12*(xx-571)+2*sin(.21*xx)
            front=mul(front,1-paper*.38*bell(mark,1.63)*fade(xx,536,545)*fade(xx,587-6*j,575-6*j))
        # Cover each flank with vertically falling ringlets.
        bx=1146-s*mn(266,(pi-a)*200)
        by=clip(yy+14*sin(4*theta),152,903)
        back=tex(self.vest,bx,by)
        # transition around the armholes
        wrap=tex(self.vest,1170+242*sin((a-1.6)*2.07),clip(yy+58*sin(a*4),144,910))
        back=mix(back,wrap,fade(a,2.32,2.05))
        w=fade(a,.957,1.146)
        c=mix(front,back,w)
        green=fade(c[:,1]-c[:,0],-55,-13)*fade(c[:,2],115,51)
        green=green*fade(a,.49,.30)
        c=mix(c,c*[.74,1.16,1.52]+[0,17,6],green)
        c=mix(c,c*[1.007,1.027,1.087],1-green)
        c=mul(c,.826+.213*L-.44*ao)
        c=mul(c,1-.14*bell(v-.474,.042)*bell(theta-.656,.24))
        c=mul(c,1-.25*fade(v,.199,.078))
        # Dappled occlusion and light rim on the stepped curls at the hem.
        c=mul(c,1-.08*bell(v-.387+.036*cos(13*theta),.047))
        denim=mul([58,88,140],.73+.3*L-.43*ao+.034*sin(9*theta))
        denim=mul(denim,1-.27*bell(theta,.026))
        # underside, cuff and collar are in local garment coordinates
        c=mix(c,mul(self.shoulder(x,y,z)*[1.01,1.03,1.09],.86+.19*L-.4*ao),fade(a,.906,1.22)*fade(a,2.54,1.96)*fade(v,.61,.72))
        c=mul(c,1-.32*bell(v-.995,.043))
        c=mul(c,1-.16*fade(v,.84,.98)*fade(a,.39,.012))
        return mix(denim,c,fade(v,.062,.078))
    def leg(self,side):
        u,v,x,y,z,n,f,h,ao,L=self.p
        a=(u-.5)*2*pi
        s=1 if side=='R' else -1
        # denim with twill, folds at the knee and a patched right knee
        q=(v-.466)*2
        fold=sin(a+v*13)*.012+.018*cos(2*a-v*21)
        val=.75+.3*L-.41*ao
        for j,w in enumerate([.492,.572,.639,.81]):
            d=v-w+fold*(-1)**j
            val+=(-.235*bell(d,.023)+.12*bell(d-.029,.028))*(.5+.48*cos(a+j))
        val+=.041*cos(a*7+v*11)+.026*sin(410*u+650*v)
        val-=.18*bell(v-.482,.019)
        val+=.074*bell(v-.53,.055)*sin(7*a+.2)
        val+=.066*bell(v-.74,.15)*cos(5*a+.4)
        c=mul([54,84,136],val)
        c=mix(c,mul([58,88,140],.73+.3*L-.43*ao),fade(v,.91,1))
        seam=(a-pi*.5+.08*sin(13*v))
        c=mul(c,1-.31*bell(seam,.064)+.17*bell(seam+.095,.054))
        c=mix(c,[172,169,145],bell(seam-.086,.028)*.68*fade(cos(q*139),-.2,.3))
        if side=='R':
            X=(a-.14)*65+(z-274)*.125;Y=(z-274)-a*8
            d=np.maximum(abs(X)-26,abs(Y)-32)
            d=np.hypot(mx(abs(X)-21,0),mx(abs(Y)-28,0))-10
            patch=mul([186,121,61],val+.045*sin(X*3.2)+.034*cos(Y*3.1))
            c=mul(c,1-.41*bell(d,5))
            c=mix(c,patch,fade(d,1,-1))
            st=mx(fade(2.1-abs((X+4)%12-6),0,1.5)*fade(abs(Y),29,34),fade(2.1-abs((Y+5)%13-6),0,1.5)*fade(abs(X),22,27))
            c=mix(c,[249,203,120],st*fade(abs(d),7,5))
        boot=self.boot(a,v,L,ao)
        return mix(boot,c,fade(v,.456,.463))
    def boot(self,a,v,L,ao):
        r=abs(a)
        # Russet hide; turned and welted sole, toe cap, counter and lacing.
        t=v+.008*sin(5*a)
        sheen=bell(v-.235,.085)*bell(r,.98)
        val=.71+.41*L-.29*ao+.17*sheen+.062*sin(7*a+v*9)
        c=mul([160,78,42],val)
        c+=mul([53,52,34],sheen)
        c+=mul([48,40,29],bell(v-.239,.038)*bell(r-.37,.51))
        c=mul(c,1-.19*bell(v-.332+.011*cos(4*a),.027)*fade(r,.66,1.2))
        c=mul(c,1-.25*bell(v-.37,.016)+.16*bell(v-.408,.018)-.36*bell(v-.46,.017))
        toe=v-.306+.133*sat((r-.42)/1.12)
        counter=v-.287+.094*sat((pi-r-.4)/.92)
        for dist,active in [(toe,fade(r,1.76,1.22)),(counter,fade(pi-r,1.7,1.1))]:
            c=mul(c,1+active*(-.41*bell(dist,.009)+.17*bell(dist+.015,.01)))
            c=mix(c,[242,165,89],active*bell(dist+.017,.004)*fade(sin(31*a),-.46,.03)*.88)
        c=mul(c,1-.42*bell(r-.665,.055)*fade(v,.245,.365))
        # two paired crossed laces and brass eyelets
        for i in range(3):
            V=.316+.054*i; center=.412+.018*i
            d=np.hypot((r-center)*52,(v-V)*350)
            c=edge_thread(c,d,5.5,[72,32,13],[216,130,60])
            c=mix(c,[70,30,14],fade(d,4.2,3))
        for i in range(2):
            for s in [-1,1]:
                d=tube(a*52,v*350,-s*22,(.316+.054*i)*350,s*22,(.37+.054*i)*350)
                c=edge_thread(c,d,3.32,[69,28,12],[243,159,70])
        # Scuffs in the polished toes.
        for du,dv in [(.43,.196),(.54,.216),(.65,.181),(-.51,.18),(-.62,.185)]:
            c+=mul([49,40,26],bell((a-du)+15*(v-dv),.051)*bell(v-dv,.007))
        # Tied ends and knot.
        for orient in [-1,1]:
            X=orient*a*52;Y=(v-.427)*360
            oval=np.hypot((X-14)*.57,Y+.27*X-3)
            d=abs(oval-6.7)
            c=edge_thread(c,d,2.73,[70,27,10],[241,149,57])
            c=edge_thread(c,tube(X,Y,3,-2,12,-12),2.37,[72,29,14],[222,128,53])
        c=edge_thread(c,np.hypot(a*52,(v-.426)*360),5,[53,25,13],[241,151,65])
        c=edge_thread(c,abs(v-.127)*272,2.6,[69,33,19],[209,124,63])
        c=mix(c,[247,184,106],line((v-.151)*250,1)*fade(sin(38*a),-.4,.12))
        sole=mul([78,41,32],.9+.28*L+.17*bell(v-.101,.017)-.31*fade(v,.066,.045)*fade(cos(16*a),.4,.82))
        return mix(c,sole,fade(v,.116,.11))
    def limb(self,t):
        u,v,x,y,z,n,f,h,ao,L=self.p
        a=(u-.5)*2*pi
        skin=mul([251,160,113],.817+.28*L-.44*ao)
        skin+=mul([11,14,11],bell(n-.21,.39)*bell(f-.76,.33))
        if t=='digit':
            # small nails, rosy pads, soft joint creases
            skin+=mul([8,12,6],bell(v-.55,.2))
            skin=mul(skin,1-.072*bell(v-.315,.035)*(.5+.4*cos(a+.5))-.08*bell(v-.78,.1))
            nail=np.hypot((u-.618)*11,(v-.647)*8.4)
            skin=mul(skin,1-.14*bell(nail-1,.21))
            skin=mix(skin,mul([255,198,160],.84+.16*L),fade(nail,1,.79)*.71)
            skin=mul(skin,1-.065*bell(v-.39,.038))
            return skin
        # sun on knuckles, soft shadow cast by turned sleeve
        skin=mul(skin,1-.28*bell(v-.447,.044)+.045*bell(v-.875,.085))
        skin+=mul([5,13,11],bell(v-.6,.17))
        skin=mul(skin,1-.06*bell(v-.765+.008*sin(2*a),.015)-.088*bell(v-.952,.047)*cos(5*a))
        skin=mul(skin,1-.14*fade(v,.86,.98)*bell(a-.9,.8))
        val=.76+.41*L-.44*ao+.045*cos(a*6+v*23)
        d=v-.258+.015*cos(3*a)
        val+=-.33*bell(d,.025)+.12*bell(d+.045,.043)
        val+=.18*bell(v-.361,.04)-.23*bell(v-.405,.018)
        crease=v-.191-.05*sin(a-.5)-.023*cos(3*a+.6)
        val+=(.12*bell(crease+.034,.026)-.24*bell(crease,.023))*bell(a-1.4,1.1)
        val+=.062*sin(a*3+v*25)*bell(v-.15,.098)
        cloth=mul([115,130,47],val)
        cloth=mix(cloth,[200,178,78],.64*bell(v-.332,.004)*fade(sin(22*a),-.36,.27))
        # The patch across the shoulder continues into the upper sleeve.
        epaulet=self.shoulder(x,y,z)
        epaulet=mul(epaulet*[1.01,1.03,1.09],.86+.19*L-.4*ao)
        end=.049+.062*fade(h,-.1,.55)+.014*cos(a*6+.3)
        cloth=mul(cloth,1-.37*bell(v-end,.031))
        cloth=mix(cloth,epaulet,fade(v-end,.005,-.003))
        return mix(cloth,skin,fade(v,.435,.453))
    def hazel(self):
        u,v,x,y,z,n,f,h,ao,L=self.p
        a=u*pi*2
        b=a+.073*sin(32*v+a)+.014*sin(119*v+a*2)
        d=sin(7*b+sin(b*4))*.1+.062*sin(17*b+v*6)+.044*cos(188*v+b)
        c=mul([168,93,41],.73+.35*L+d-.24*ao)
        for i,j in [(.388,.291),(.654,.689),(.388,.912)]:
            r=np.hypot((u-i)*98,(v-j)*998)
            c=mul(c,1-.4*bell(r-8,2)+.32*bell(r-11,3)+.48*bell(r,4))
        # Patches rubbed down to sapwood.
        for i,j in [(.498,.19),(.65,.856),(.198,.432)]:
            e=np.hypot((u-i+.037*cos(v*122))/.061,(v-j)/.022)
            c=mix(c,[223,148,73],fade(e,1.03,.68))
        return mix(c,[229,165,76],fade(v,.97,.992))
    def make(self,t,params):
        self.p=params
        if t in ['face','ear','locks']:return self.head(t)
        if t in ['brim','crown','puff']:return self.hat(t)
        if t in ['neck','vest']:return self.body(t)
        if t.startswith('leg'):return self.leg(t[-1])
        if t=='stick':return self.hazel()
        return self.limb(t)
edge_thread=edge

def bake_atlas(o,a,boxes):
    brush=Painter()
    mask=a[:,:,7]>.5
    paint=np.zeros((1024,1024,3),'f')
    rng=np.random.default_rng(42)
    for tag,(x0,y0,x1,y1) in boxes.items():
        j,i=np.where(mask[y0:y1,x0:x1])
        u=(i+.5)/(x1-x0);v=1-(j+.5)/(y1-y0)
        j+=y0;i+=x0
        x,y,z,n,f,h,ao=a[j,i,:7].T
        x=x*1000;y=-1000*y;z=z*1000;f=-f
        L=clip(.42+.62*(-n*.49+f*.45+h*.76),-.14,1.04)
        t='ear' if tag.startswith('ear') else 'digit' if tag.startswith('digit') else tag
        col=brush.make(t,(u,v,x,y,z,n,f,h,ao,L))
        grain=rng.normal(0,1 if t in ['face','ear'] else 3.2,size=len(x))+.8*sin(3*x+1.7*z)
        paint[j,i]=clip(col+grain[:,None],1,255)
    paint=bake.expand(paint,mask,10)
    mat=bake.material(o,paint);mat.name='body';mat.use_backface_culling=True
    return mat
