"""Shared UV painting. Source studies are projected into small mirrored panels.
Coordinates in surface-length, cross-section order. RGB brush values in sRGB.
"""
import numpy as np, math
from numpy import exp,sin,cos,pi,sqrt,abs,maximum as mx, minimum as mn
import random
D={
'body':(215,245),'bell':(245,262),'gauge':(135,135),'plate':(50,85),'lens':(108,108),'lensrim':(46,96),'vial':(80,70),'foot':(35,55),'cap':(60,70),'grip':(230,130),'core':(150,70),'rail':(110,32),'braid':(210,32),'guard':(120,36),'iron':(48,32),'hammer':(76,56),'pin':(48,48),'butt':(49,90),'coil':(228,26),
'stock':(290,148),'case':(228,188),'twin':(456,148),'bore':(40,64),'bead':(22,28),'dark':(12,12),
'long':(321,100),'drum':(168,159),'heel':(101,118),'bridge':(62,110),
'base':(94,160),'dome':(126,178),'globe':(175,128),
'shell':(132,104),'crimp':(64,64),'round':(108,68),'felt':(40,28),
'redlabel':(220,114),'redside':(112,88),'greenlabel':(233,97),'greenside':(112,88),'lid':(120,186)
}
def pack(wh,margin=10):
    rng=random.Random(821)
    for i in range(150):
        rects=[(0,0,1024,1024)]
        sol={}
        order=sorted(wh,key=lambda k:max(wh[k])**(1.2+i%4)*min(wh[k])*rng.uniform(.8,1.25),reverse=True)
        for name in order:
            w,h=wh[name]
            fits=[]
            for x,y,a,b in rects:
                for turn,W,H in [(0,w+margin,h+margin),(1,h+margin,w+margin)]:
                    if a>=W and b>=H:
                        da,db=a-W,b-H
                        fits.append(((min(da,db),max(da,db)) if i%3 else (a*b-W*H,min(da,db)),x,y,W,H,turn))
            if not fits:break
            _,x,y,W,H,turn=min(fits)
            sol[name]=(x+margin//2,y+margin//2,W-margin,H-margin,turn)
            new=[]
            for u,v,a,b in rects:
                if u>=x+W or v>=y+H or u+a<=x or v+b<=y:new.append((u,v,a,b));continue
                if u<x:new.append((u,v,x-u,b))
                if v<y:new.append((u,v,a,y-v))
                if u+a>x+W:new.append((x+W,v,u+a-x-W,b))
                if v+b>y+H:new.append((u,y+H,a,v+b-y-H))
            rects=[(x,y,w,h) for x,y,w,h in new if not any(u<=x and v<=y and u+a>=x+w and v+b>=y+h and a*b>w*h for u,v,a,b in new)]
        if len(sol)==len(wh):return sol
def layout():
    for cs in range(130,70,-1):
        wh={k:(round(w*cs/100),round(h*cs/100)) for k,(w,h) in D.items()}
        if sum((w+10)*(h+10) for w,h in wh.values())>1010000:continue
        p=pack(wh)
        if p:
            print('scale',cs,'usage',sum(w*h for w,h in wh.values())/1024**2)
            return p
if __name__=='__main__':print(layout())

def sat(x):return np.clip(x,0,1)
def fac(x):return np.asarray(x)[...,None]
def mix(a,b,m):return a+(np.array(b)-a)*fac(sat(m))
def sm(x,a,b):
    v=sat((x-a)/(b-a))
    return v*v*(3-2*v)
def g(x,w=.02):return exp(-(x/w)**2)
def window(x,a,b,d=.006):return sm(x,a-d,a+d)*sm(x,b+d,b-d)
def ramp(x,colors):
    return np.stack([np.interp(x,np.linspace(0,1,len(c)),c) for c in zip(*colors)],-1)
def sample(p,x,y):
    a=images[p]
    x=np.clip(x,0,a.shape[1]-1.001)
    y=np.clip(y,0,a.shape[0]-1.001)
    i=x.astype('i');j=y.astype('i')
    return mix(mix(a[j,i],a[j,i+1],x-i),mix(a[j+1,i],a[j+1,i+1],x-i),y-j)
def study(x,y):return sample('concept',x,y)
def metal(x,y):return sample('metals',x,y)
def panel(x,y):return sample('panels',x,y)
def keyed(x,pairs):
    a,b=zip(*pairs);return np.interp(x,a,b)
def groove(c,x,w=.01,hi=1):
    c=mix(c,[31,17,22],g(x,w)*.84+g(x,3*w)*.18)
    return mix(c,[255,223,151],hi*g(x-1.67*w,w*.72)*.85)
def screw(c,x,y,r=1,slot=True):
    x=x/r;y=y/r
    d=sqrt(x*x+y*y)
    c=mix(c,[22,12,20],sm(d,1.3,1)*.88+.4*g(d-1,.6))
    gold=ramp(.49+.28*y+.12*x+.45*g(sqrt((x-.28)**2+(y-.44)**2),.36)-.26*g(d-.87,.11)+.2*g(d-.72,.09),golden)
    if slot:gold=groove(gold,y-.56*x,.103,.86)
    return mix(c,gold,sm(d,.99,.88))
def ring(c,u,a,b,color,d=.008):
    c=mix(c,[30,15,23],window(u,a-.006,b+.006,d*2.3))
    return mix(c,color*fac(.92+.48*g(u-a-d,d)+.31*g(u-b+1.4*d,d)-.26*g(u-b,d)),window(u,a,b,d*.5))
golden=[(33,16,26),(73,35,29),(143,75,32),(211,133,48),(255,192,79),(255,243,186)]
def brass(u,v):
    c=metal(1190*u+29,1249-301*v)
    return c*[1,.94,.95]+[9,3,10]
def steel(u,v):
    c=metal(1241*u+6,248-241*v)
    return c*[.88,.85,.79]+[22,14,13]
def gild(c,u,v,a,b):
    B=brass(.29+.34*u,v)
    return ring(c,u,a,b,B)
def shades(c,u,v):
    return c*fac(.8+.14*sin(pi*u)+.21*v)
def shade(c,f):return c*fac(f)

def dial(u,v):
    x,y=(u-.5)*2,(v-.5)*2
    d=sqrt(x*x+y*y)
    t=np.arctan2(x,y)
    c=ramp(.78-d**2*.27+v*.25-g(d-.94,.08)*.55,[(33,18,30),(117,57,29),(215,154,81),(248,220,161),(255,252,224)])
    c=mix(c,[140,69,33],g(d-.84,.012)+g(d-.586,.011)*window(t,-2,2,.05))
    c=mix(c,[192,54,23],window(t,.94,2.05,.025)*window(d,.60,.81,.009))
    m=(t+.125)%.25-.125
    l=np.where(abs((t+.25)%.5-.25)<.08,.568,.68)
    ticks=sm(abs(m),.034,.015)*window(d,l,.791,.014)*sm(abs(t),2.08,2)
    c=mix(c,[41,24,30],ticks)
    for a in [-1.52,-1,-.5,0,.5,1,1.52]:
        c=mix(c,[79,37,22],sm((x-.5*sin(a))**2+(y-.5*cos(a))**2,.0014,.0006))
    q=x-.465*(y+.38)
    c=mix(c,[65,24,26],window(y,-.49,.714,.01)*sm(abs(q-.022),.137-.088*y,.104-.088*y)*.64)
    c=mix(c,[165,33,23],window(y,-.49,.714,.01)*sm(abs(q),.102-.097*y,.088-.097*y))
    c=mix(c,[255,129,70],window(y,-.43,.61)*g(q+.03,.021))
    for i in (-1,1):
        c=mix(c,[144,79,40],g(y+.55,.014)*g(x-i*.4,.14))
    c=screw(c,x,y+.39,.194,False)
    return c+fac(40*g(x+y*.44+.28,.162)*g(y-.27,.48))
def drip(c,x,y):
    # pooled beeswax spreading over an edge, narrow necks & fat tips
    d=1.0-y-.14*g(x+.59,.29)-.11*g(x-.5,.29)-.055*cos(8*x)
    for a,b,w in [(-.41,.315,.104),(.01,.57,.175),(.27,.41,.09),(.684,.72,.105)]:
        neck=w*(.67+.33*g(y-b,.113)+.77*g(y-.91,.19))
        e=sqrt(((x-a+.026*sin(12*y))/neck)**2+(mx(b-y,0)/w)**2)
        d=mn(d,(e-1)*w)
    d=mx(d,mx(abs(x+.017)-.894+.07*cos(y*18),y-1.29))
    f=.48+.19*y+.23*g(d+.05,.045)+.09*sin(25*x)-.19*g(d,.019)
    f+=.26*g(y-.62,.087)*g(x-.066,.074)+.18*g(y-.92,.061)
    wax=ramp(f,[(94,47,24),(162,88,33),(218,139,45),(250,187,79),(255,226,151),(255,251,222)])
    c=mix(c,[49,22,23],.58*g(d,.069)+.18*g(d,.136))
    return mix(c,wax,sm(d,.018,-.013))
def arcpaint(name,u,v):
    gold=brass(u,v)
    iron=steel(u,v)
    if name=='gauge':return dial(u,v)
    if name=='body':
        x=keyed(u,[(.15,1061),(.25,1037),(.52,896),(.87,733),(.943,706)])
        y=358+122*cos(v*pi)
        src=study(x,np.clip(y,243,467))
        c=mix(gold,src,window(u,.195,.942,.025)*window(v,.096,.91,.07))
        c=mix(c,iron,window(u,.148,.976,.014)*(sm(v,.85,.946)+sm(v,.123,.045)))
        c=gild(c,u,.14+v*.81,.015,.132)
        c=groove(c,u-.093,.009)
        c=gild(c,u,v,.947,.99)
        for v0 in (.328,.672):
            x=(u-.515)/.1;y=(v-v0-.43)/.075
            c=shade(c,1-.42*sm(x*x+y*y,2.2,.1)*sm(v,.78,.95))
        return shade(c,1-.46*g(u,.026)-.18*g(u-1,.028))
    if name=='bell':
        x=keyed(u,[(.06,388),(.119,377),(.227,334),(.314,300),(.413,251),(.508,212),(.61,171),(.694,134),(.764,109)])
        top=keyed(x,[(104,108),(166,149),(216,196),(270,232),(334,258),(388,285)])
        bot=keyed(x,[(104,586),(160,521),(218,471),(271,466),(335,455),(385,401)])
        mid=(top+bot)/2
        y=mid+(bot-top)*.477*cos(pi*v)
        src=study(x,y)
        c=mix(gold,src,window(u,.111,.725,.024)*window(v,.066,.947,.063))
        c=gild(c,u,v,.015,.104)
        c=groove(c,u-.068,.009)
        c=gild(c,u,v,.708,.816)
        c=mix(c,shade(brass(u-.43,1-v),.91-.4*sm(u,.87,1))+fac(sm(u,.87,1))*[0,44,54],sm(u,.808,.824))
        c=groove(c,u-.799,.006)
        return c
    if name=='plate':
        c=mix(iron,gold,sm(u,.42,.48))
        return shade(groove(groove(c,u-.26,.024),u-.79,.024),.64+.39*sin(u*pi))
    if name=='braid':
        # braided lacquered cord with gold ferrules
        s=v*3+17*u
        t=(s+sin(pi*v*3)*.31)%1
        f=.24+.39*sin(v*pi)+.17*cos((t-.6)*2*pi)+.22*g(v-.62,.116)*g(t-.6,.3)
        c=ramp(f,[(27,12,28),(70,18,30),(128,28,34),(192,51,37),(255,120,83)])
        c=gild(gild(c,u,v,0,.124),u,v,.776,1)
        c=groove(groove(c,u-.82,.009),u-.93,.009)
        return shade(c,1-.44*g(1-u,.072)-.18*g(u,.055))
    if name=='coil':
        c=brass(.35+.32*u,v)*[1,.57,.71]+fac(64*g(v-.67,.084))*[1,1.17,1.33]
        return shade(c,.89+.13*cos(6*pi*u)+.11*g(v-.3,.21))
    if name=='vial' or name=='globe':
        x=2*v-1
        src=metal(314+308*v,937-307*u)
        if name=='vial':src=mix(src,study(805+47*v,198-72*u),.66)
        c=shade(src*[.83,.95,.99]+[12,5,6],.42+.60*sm(u,0,.22)*sm(u,1,.77)-.18*x*x)
        c+=fac(g(x+.52,.095)*g(u-.6,.36)*127+g(x-.6,.086)*g(u-.31,.15)*105)
        c+=fac(g(u-.11,.018)*65+g(u-.91,.016)*50+g(u-.53,.29)*17)
        return c
    if name=='core':
        src=metal(13+1200*u,914-259*v)
        return shade(mix(src,study(505+146*u,394-58*v),.57)+[24,15,2],.57+.43*window(u,.072,.93,.09))
    if name=='lensrim':
        return ramp(.23+.56*u+.125*sin(v*9)+.26*g(u-.83,.042)+.059*cos(v*44+3*u),[(8,32,51),(5,111,140),(26,193,215),(106,237,245),(219,255,255)])
    if name=='lens':
        x=u-.5;y=v-.5;d=sqrt(x*x+y*y)
        c=metal(629+305*u,937-304*v)
        return c+fac(92*g(d,.38)+63*g(d-.445,.015)-80*sm(d,.427,.53))
    if name in ('foot','cap'):
        # lobes
        src=metal(152+152*cos(pi*v*4),617-290*u)
        return mix(gold,src,.79) if name=='cap' else groove(groove(gold,u-.36,.048),u-.86,.042)
    if name=='rail':
        base=mix(iron,brass(u,v),.12)
        return groove(groove(gild(gild(base,u,v,0,.206),u,v,.788,1),u-.136,.018),u-.86,.016)+[12,7,3]
    if name=='guard':
        t=abs(v-.5)*2
        c=ramp(.20+.42*t+.34*g(t-.81,.174)+.154*sin(14*u)+.11*g(t-.14,.113),golden)
        c=groove(c,u-.078,.014,.61)
        c=groove(c,u-.91,.014,.54)
        return shade(c,.78+.26*sin(pi*u))
    if name=='iron' or name=='hammer':
        c=shade(steel(.58*u+.205,.81-.52*sin(v*pi)),.86+.24*u)+[12,10,6]
        if name=='hammer':
            c=groove(groove(c,v-.163,.024),v-.86,.026)
            c=shade(c,1-.52*window(u,.58,.97)*g(sin(46*u),.56)*sm(v,.45,.8))
            c=gild(c,u,v,.19,.26)
        return c
    if name=='butt':
        x=2*u-1;y=2*v-1;r=sqrt(x*x+y*y)
        c=shade(gold,.81+.22*sin(u*pi))
        c=mix(c,iron,sm(r,.831,.775))
        c=groove(c,r-.815,.043)
        for q in [-.554,.554]:c=screw(c,x,(y-q)*2,.204)
        t=abs(x)+1.35*abs(y)
        c=mix(c,plaque(.5+x*.232,.5+y*1.3),sm(t,.52,.42))
        return c
    if name=='pin':
        x=2*u-1;y=2*v-1;r=sqrt(x*x+y*y)
        return screw(groove(gold,r-.8,.042),x,y,.43,True)
    if name=='bead':return ramp(.45+.52*v+.18*sin(pi*u),[(77,30,26),(228,145,40),(255,225,134),(255,255,235)])
    if name=='grip':
        # Hand-shaped stock projection from the side painting
        x=keyed(u,[(.14,920),(.34,920),(.55,900),(.73,867),(.9,850)])
        y=keyed(u,[(.14,750),(.55,627),(.9,513)])
        w=keyed(u,[(.14,72),(.55,67),(.92,69)])
        c=study(x-w*sin(pi*(v-.5)),y)
        c=shade(c,.61+.46*sin(v*pi))
        c=gild(c,u,v,0,.151+.022*(v-.5))
        c=gild(c,u,v,.884+.018*cos(8*v),1)
        c=mix(c,brass(.4*u+.2,.31+.39*u),sm(abs(v-.5),.398,.416)*.8)
        c=groove(c,abs(v-.5)-.406,.011)
        return shade(c,1-.5*g(u-1,.052))
    if name=='bore':
        return shade(groove(iron,u-.295,.034),.15+1.12*sm(u,.59,.22))+[5,3,5]
    if name=='dark':return 0*gold+[12,7,14]
def plaque(x,y):
    return panel(9+1231*sat(x),1247-302*sat(y))
def wood(x,y):
    return panel(8+1234*sat(x),932-296*sat(y))
def framed(c,x,y,src):
    c=mix(c,[22,13,21],window(x,-.01,1.01,.024)*window(y,-.022,1.023,.048))
    return mix(c,src,window(x,0,1,.004)*window(y,0,1,.006))
def receiver(name,u,v):
    gold=brass(.12+.74*u,v)
    st=steel(u,v)
    edge=(v-.5)*2
    if name=='stock':
        c=wood(1-(u-.08)*1.07,.5+.48*sin(edge*1.44))
        c=shade(c,.46+.47*sin(pi*v)+.25*v)
        c=groove(c,abs(edge)-.69,.019,.54)
        c=groove(c,abs(edge)-.743,.009,.7)
        c=mix(c,gold,sm(abs(edge),.815,.837)*window(u,.074,.36)*.52)
        a=u-.046*(1-edge*edge)**2
        c=gild(c,a,v,-.1,.08)
        c=groove(c,u-.042,.009)
        c=gild(c,u,v,.928+.031*cos(7*v),1)
        return c
    if name in ('case','heel','bridge'):
        c=gold
        # scrolled spring plate
        if name=='case':
            x=(u-.123)/.827
            y=(v-.262)/.47
            src=plaque(x,y)
            c=framed(c,x,y,shade(src,.88+.19*sin(v*pi)))
            c=mix(c,st,sm(v,.786,.815))
            c=mix(c,steel(u,.32+3*(v-.79)),sm(v,.773,.81))
            c=groove(c,v-.817,.014)
            c=groove(c,v-.941,.009)
            c=screw(c,(u-.663)*.91,(1-v)*1.35,.055)
            c=gild(c,u,v,.016,.087)
            c=groove(c,v-.17,.012,.85)
            c=groove(c,v-.213,.006)
            c=groove(c,u-.97,.011)
            return drip(c,(u-.275)/.162,(v-.47)/.46)
        if name=='heel':
            c=groove(c,v-.251,.011)
            c=groove(c,v-.787,.013)
            x=(u-.26)*1.24;y=(v-.235)*1.84
            c=mix(c,plaque(.25*x+.04,y),window(x,0,.96,.058)*window(y,0,1,.03))
            c=screw(c,(u-.426)*1.03,v-.512,.068)
            c=mix(c,st,sm(v,.802,.83))
            c=groove(c,u-.19,.022)
        else:
            c=mix(c,steel(.33+.4*u,v),window(v,.315,.77,.03)*.86)
            c=screw(c,(u-.56)*.65,v-.554,.066)
            c=groove(c,v-.77,.016)
            c=gild(c,u,v,.113,.235)
        return shade(c,.87+.16*g(u-.55,.39)-.42*g(u,.036)-.4*g(1-u,.045))
    if name=='drum':
        c=steel(u,v*.87+.018)
        c=shade(c,1+.14*g(v-.61,.14))
        for j in [.324,.525,.727]:
            # gold fluting & channeled shadows
            x=mx(.0,abs(u-.503)-.218)
            d=sqrt(x*x+(v-j)**2)
            c=mix(c,c*.43+[1,0,4],sm(d,.074,.044))
            c=mix(c,brass(u,(v-j)*6+.43),g(d-.073,.004)*.7)
            c+=fac(g(d-.055,.007)*sm(v,j,j-.05)*133)
            c+=fac(g(d-.071,.006)*sm(v,j,j+.05)*68)
            c=screw(c,u-.173,v-j,.036,False)
        c=mix(c,gold,sm(v,.202,.176)+sm(v,.84,.884))
        for y in (.17,.879):c=groove(c,v-y,.009)
        for a,b in [(.012,.107),(.844,.869),(.924,.986)]:c=gild(c,u,v,a,b)
        return shade(c,1-.64*g(u,.056)-.36*g(u-1,.056))
    if name=='long':
        c=metal(14+1226*u,309-302*sat((v-.263)/.668))*[.79,.76,.72]+[28,21,20]
        c=mix(c,steel(u,.51+v*.38),sm(v,.91,.922))
        c=mix(c,steel(u,.23+v*1.61),sm(v,.29,.238))
        c=groove(c,v-.906,.009,.54)
        c=groove(c,v-.954,.01)
        ram=(sm(v,.201,.177)*sm(u,.684,.647))
        c=mix(c,brass(u*1.5,v*4.6),ram)
        c=gild(c,u,v,.008,.077)
        c=gild(c,u,v,.123,.143)
        c=gild(c,u,v,.849,.879)
        c=gild(c,u,v,.968,.998)
        c=groove(c,u-.832,.009)
        return shade(c,1-.19*g(u-.932,.04)*g(v-1,.1))
    if name=='twin':
        v1=sat((v-.21)/.613)
        c=metal(14+1228*u,311-304*v1)*[.81,.78,.71]+[29,25,25]
        c=mix(c,steel(u,1.5*v+.17),sm(v,.241,.216))
        c=mix(c,shade(steel(u,(1-v)*5),.78),sm(v,.823,.84))
        c=mix(c,brass(u,.517+v*.1),g(v-.922,.007))
        c=groove(c,v-.961,.011)
        # fore-end
        t=sat((v+.026)/.34)
        walnut=wood(1.65*u,t)
        walnut=shade(walnut,.69+.31*t)
        walnut=groove(walnut,v-.084,.011)
        walnut=groove(walnut,v-.254,.009)
        c=mix(c,walnut,sm(v,.311,.281)*sm(u,.61,.579))
        c=groove(c,u-.598,.006,.25)
        for a,b in [(0,.023),(.078,.119),(.541,.59),(.955,.969)]:
            c=gild(c,u,v,a,b)
            c=groove(c,u-a,.003,.45)
        return shade(c,1+.35*g(u-.99,.009))
    return None

def pickups(name,u,v):
    if name=='shell' or name=='round':
        gold=brass(.05+.86*u,v)
        if name=='round':
            gold=brass(.18+.56*u,.46+.384*cos((v-.643)*pi*2))
            gold=shade(gold,.9+.155*sin(pi*u)+.19*g(u-.93,.052))
            c=groove(gold,u-.56,.018)
            c=groove(c,u-.135,.014)
            c=groove(c,u-.179,.011,.62)
            c=mix(c,gold*[1,.84,.85]+fac(45*g(u-.934,.126)),sm(u,.57,.6))
        else:
            red=ramp(.45+.19*cos((v-.56)*2*pi)+.25*g(v-.658,.13)+.027*sin(125*v),[(44,17,29),(100,19,29),(172,33,29),(225,53,37),(255,126,71)])
            c=mix(gold,red,sm(u,.19,.21))
            for x in [.24,.836,.889]:
                c=groove(c,u-x,.011,.38)
            # small gilt print
            x=(u-.543)/.211;y=(v-.48)/.2
            mark=abs(x)+abs(y)
            c=mix(c,gold,sm(abs(mark-1),.063,.031)+sm(abs(mark-.806),.038,.012))
            c=mix(c,plaque(.418+.164*sat((y+.66)/1.32),sat((x+.75)/1.46)),sm(mark,.78,.66))
            c=groove(c,u-.975,.017)
        return shade(c,.23+.77*sm(u,.055,.16)-.09*g(u-.33,.23))
    if name in ('crimp','tip'):
        x=2*u-1;y=2*v-1;d=sqrt(x*x+y*y)
        if name=='crimp':
            a=np.arctan2(y,x)
            f=.45+.22*v+.14*sin(8*a+.4*d)-.25*g(d,.18)-.14*g(d-.826,.07)
            c=ramp(f,[(46,14,23),(133,24,26),(193,41,28),(251,95,64)])
            return groove(c,d-.83,.051,.65)
        return ramp(.96-.64*d+.22*y+.1*x,golden)
    if name in ('base','dome'):
        hi=name=='dome'
        h=u if hi else 1-u
        a,b=(.34,.93) if hi else (.18,.709)
        c=brass(v,.15+.61*(sin(h*pi*3-.54)*.5+.5))
        x=(v*2)%1
        src=metal(314+314*x,621-306*sat((h-a)/(b-a)))
        # central reflection over the metal chasing
        c=ring(c,h,a,b,shade(src,.64+.28*sin(v*pi)+.18*g(v-.35,.1)))
        c=groove(c,h-.134,.016)
        c=groove(c,h-.193,.009)
        if not hi:c=groove(c,h-.82,.017)
        return shade(c,.64+.36*sm(h,.02,.29)+.13*g(h-.31,.05))
    if name=='felt':
        return shade(steel(u,v),.54)
    if name in ('redside','greenside','redlabel','greenlabel','lid'):
        green=name.startswith('green')
        if name=='lid':u,v=v,1-u
        c=ramp(.4+.47*v+.048*sin(15*u)+.02*cos(40*v),[(15,19,28),(24,53,54),(39,95,82),(84,148,105),(158,188,126)] if green else [(39,14,27),(100,20,29),(169,35,28),(206,58,35),(238,114,68)])
        h=1 if name!='lid' else .6
        y=v/h
        c=groove(c,y-.829,.015,.47)
        c=groove(c,y-.073,.017,.48)
        scratches=sin(39*u+sin(v*11)+v*8)*sin(v*12)+sin(v*127+22*u+4*sin(17*u+7*v))
        c=shade(c,1+.19*g(v-.968,.027)+.026*scratches)
        c=mix(c,[255,211,136],sm(scratches,1.29,2)*.77*(sm(mn(u,1-u),.055,.0)+g(v-.89,.061)))
        gold=brass(u,v)
        a=mn(u,1-u)
        b=mn(y,1-y)
        c=mix(c,gold,sm(a+b*.68,.192,.173)*window(y,.017,.985))
        c=mix(c,[251,177,82],(g(y-.13,.009)+g(y-.778,.009)+g(a-.056,.006))*.92)
        if name.endswith('label'):
            x=(u-.053)/.894
            y=(v-.146)/.603
            src=panel(1245*sat(1-x)+4,(310 if green else 623)-305*sat(y))
            c=framed(c,x,y,src)
            c=drip(c,(u-.156)/.119,(v-.491)/.413)
        elif name=='lid':
            c=framed(c,(u-.11)/.78,(y-.167)/.6,plaque((u-.11)/.78,(y-.167)/.6))
            c=groove(c,v-.66,.025)
            c=groove(c,v-.88,.016)
        else:
            x=(u-.5)*1.45
            y=v-.45
            f=abs(x)+abs(y)
            c=mix(c,gold,g(f-.26,.014))
            c=mix(c,plaque(.5+x*.45,.5+y*1.79),sm(f,.244,.217))
        return c

def bake(images_src,places,S=2):
    global images
    images=images_src
    out=np.zeros((1024,1024,3),'f')+[43,19,25]
    rng=np.random.default_rng(4345)
    for name,(x,y,W,H,turn) in places.items():
        w,h=(H,W) if turn else (W,H)
        v,u=np.mgrid[0:h*S,0:w*S].astype('f')
        v=(v+.5)/(h*S);u=(u+.5)/(w*S)
        c=arcpaint(name,u,v)
        if c is None:c=receiver(name,u,v)
        if c is None:c=pickups(name,u,v)
        assert c is not None,name
        # Small nicks, broken brush edges & edge glints, restrained cool shadow lift
        n=rng.normal(size=u.shape)
        n2=sin(99*u+18*sin(v*13))*sin(116*v+24*u)
        c=c+fac(n*3.4+n2*1.27)
        c=mx(c,[14,10,17])
        c=mn(c,255)
        c=c.reshape(h,S,w,S,3).mean((1,3))
        if turn:c=c.transpose(1,0,2)
        out[y-5:y+H+5,x-5:x+W+5]=np.pad(c,((5,5),(5,5),(0,0)),mode='edge')
    return out
