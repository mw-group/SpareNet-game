"""Bake the winter court's unlit colour atlas from the painted swatches and the plan."""
from layout import *
import numpy as np
from PIL import Image
from numpy import sin as S,cos as C, exp, sqrt, minimum as mn,maximum as mx, abs as A
rng=np.random.default_rng(128)
rnd=random.Random(469)
def sat(a):return np.clip(a,0,1)
def smooth(a):
    t=sat(a)
    return t*t*(3-2*t)
def lerp(a,b,f):
    return np.array(a,dtype='f')+(np.asarray(b,dtype='f')-a)*np.asarray(f)[...,None]
def add(c,v,color=(1,1,1)):
    return c+np.asarray(v)[...,None]*np.array(color,dtype='f')
def mul(c,f):return c*np.asarray(f)[...,None]
def peak(x):return exp(-x*x)
def dis(x,y):return sqrt(x*x+y*y)
def rbox(x,y,w,h,r):
    dx,dy=A(x)-w+r,A(y)-h+r
    return dis(mx(0,dx),mx(0,dy))+mn(0,mx(dx,dy))-r
def halo(d,s=.05):return exp(-mx(0,d)/s)
def stops(t,seq):
    return np.stack([np.interp(t,[v[0] for v in seq],[v[1][i] for v in seq]) for i in range(3)],axis=-1).astype('f')
def load(name):return np.array(Image.open('paint/'+name+'.png').convert('RGB'),dtype='f')
def sample(im,u,v):
    return im[np.int32(sat(v)*(len(im)-1)),np.int32(sat(u)*(im.shape[1]-1))]
def noise(w,h):
    return np.asarray(Image.fromarray(rng.standard_normal((h,w)).astype('f')).resize((W,H),Image.Resampling.BICUBIC))
def tile(key):
    global X,Y,W,H,U,V
    X,Y,W,H=tiles[key]
    W-=16; H-=16
    V,U=np.mgrid[0:H,0:W].astype('f')
    U/=(W-1); V/=(H-1)
def save(c):
    pixels=np.uint8(np.clip(np.round(c),0,255))
    atlas.paste(Image.fromarray(np.pad(pixels,((8,8),(8,8),(0,0)),mode='edge')),(X,Y))
def mon(x,y):
    return mn(dis(x,y)-.43,dis(A(x)-.69,A(y)-.69)-.215)
def waves(x,y,r):
    a=999
    for j in range(3):
        v=y+j*r*.63
        d=dis((x+r*j*.5+r*.5)%r-r*.5,v)
        ink=A((d+r*.075)%(r*.15)-r*.075)
        a=np.where((d<r*.59)&(v>=0),ink,a)
    return a
atlas=Image.new('RGB',(2048,2048))
wood=load('wood');granite=load('rock')

def deck():
    tile('deck')
    x=(U-.5)*5.2;y=(.5-V)*10.8
    k=mn(19,(U*20).astype('i'))
    f=U*20-k
    ofs=np.asarray([rnd.choice([0,.9,1.8]) for i in range(20)],'f')
    for i in range(1,20):
        if ofs[i]==ofs[i-1]:ofs[i]=(ofs[i]+.9)%2.7
    long=y+5.4+ofs[k];i=(long/2.7).astype('i')
    v=long/2.7-i
    slot=k*6+i
    def pick():return rng.random(122,dtype='f')[slot]
    a=sample(wood,pick()*.79+f*(.1+.104*pick()),.02+.11*pick()+.86*np.where(pick()<.5,v,1-v))
    grain=(a[:,:,1]-99)*.66+noise(280,40)*1.2
    level=pick()-.5
    c=lerp([145,86,61],[181,119,81],level+.5)
    c=add(c,grain,[1.,.82,.61])
    # broken polish along board shoulders, cut ends and the two inset pins
    dx=(.5-A(f-.5))*.26
    dy=mn(5.4-A(y),(.5-A(v-.5))*2.7)
    d=mn(dx,dy)+noise(500,400)*.0005
    c=add(c,peak((dx-.009)/.004)*(16+12*(f<.5)+noise(150,80)*6)+peak((dy-.012)/.006)*26,(1.13,1,.79))
    c=add(c,noise(20,30)*1.6+(1-C(f*TAU))*3)
    c=lerp(c,[65,34,33],(1-smooth((d-.001)/.005))*.87+.12*halo(d,.022))
    peg=dis(dx-.047,dy-.052)
    c=lerp(c,[78,45,41],.87*sat((.011-peg)/.004))
    c=add(c,peak((peg-.009)/.0026)*15+peak((peg)/.003)*63)
    # double brass fillet and wave fans at corners, distressed along the grain
    a=2.033-A(x);b=4.28-A(y)
    line=mn(a,b)
    gold=mn(A(line+.054)-.007,A(line)-.014)
    rad=dis(a,b)
    arc=mn(A(rad-.52)-.009,A(rad-.566)-.004)
    w=waves((a-b)*.707,(a+b)*.707-.31,.234)-.006
    motifs=mn(arc,mx(w,rad-.507))
    bead=mon((a-.19)/.087,(b-.19)/.087)*.087
    m=dis(a-.19,b-.19)
    motifs=np.where(m<.114,mn(A(m-.10)-.006,bead),motifs)
    gold=mn(gold,mx(motifs,-line))
    gold=mn(gold,dis(line-.022,rad-.61)-.016)
    mask=sat((d-.002)*250)*sat(.91+noise(520,540)*.13)
    c=lerp(c,[81,39,24],mask*sat((.009-gold)*190)*.7)
    c=lerp(c,add([255,192,88],grain*.66+10*S(4*x-3*y)),mask*sat((.002-gold)*245))
    # reflected daylight, slanting fence and branch shadows
    c=add(c,peak((x+.4+.6*S(y*1.3))/1.4)*14,(1,.88,.65))
    v=2.6-A(x)
    shade=smooth((1.14-v+.24*S(y*.96)+.12*C(y*2)+noise(12,21)*.07)*1.3)
    c=lerp(c,mul(c,.65)+[0,0,15],shade*.7)
    c=add(c,peak((y+1.1*x)/2)*5)
    sun=peak((y+.62*x-1.)/1.18)+.79*peak((y+.62*x+2.6)/1.5)
    c=add(c,(sun-.38)*18,[1,1,.83])
    c=add(c,peak((x+.15)/1.12)*8,[1,.84,.53])
    side=edge(np.where(x<0,-y,y),S,C,A,sat)-A(x)
    c=lerp(c,[55,33,45],.44*halo(side,.17)+.43*halo(side,.032))
    for s in [-1,1]:
        u=x*s;t=y*s
        for l,j in lamp:
            c=add(c,peak(dis(u-l,t-j)/.8)*55,(1,.54,.10))
        near=10
        for l,j,r,h,_ in end:near=mn(near,(dis((u-l)/r,(t-j)/h)-.92)*.41)
        c=lerp(c,[38,28,47],.56*halo(near,.34)+.38*halo(near,.054))
        for l,j,r,h in [(-2.2,4.2,.16,.16),(-1.88,4.57,.17,.149),(2.2,4.50,.18,.13)]:
            D=rbox(u-l,t-j,r,h,.036 if l>0 else .134)
            c=lerp(c,[49,24,29],.6*halo(D,.028)+.34*halo(D,.167))
    save(c)
deck()
def garden_snow():
    tile('bank')
    x=2.25+3.55*U;y=8-16*V
    b=x-edge(y,S,C,A,sat)
    fl=noise(24,76)
    c=add([241,244,255],noise(7,30)*4+fl*1.9+noise(80,320)*1+noise(W,H)*1.3)
    c=lerp(c,[135,155,212],.85*halo(b,.072))
    c=add(c,8*peak((b-.156)/.07))
    for dx,dy,rr in tree:
        t=dis(x-dx+.25,y-dy-.24)
        c=lerp(c,[126,147,205],sat(1.1-t*0.64+fl*.035)*.74)
    a=mn(5.8-x,8-A(y))
    c=lerp(c,[116,139,196],.76*halo(a,.088))
    c=add(c,7*peak((a-.22)/.1))
    def ao(c,d):
        return lerp(c,[89,100,157],.5*halo(d,.28)+.42*halo(d,.035))
    c=ao(c,rbox(x-4.7,y,.065,5.21,.055))
    c=lerp(c,[134,150,207],smooth((x-4.7)*3)*sat(.5+.28*C(y*TAU/.4+(x-4.7)*6))*smooth(5.6-A(y)))
    for dx,dy,r,t,h in garden+[end[-1],[-end[0][0],-end[0][1],*end[0][2:]]]:
        c=ao(c,(dis((x-dx)/r,(y-dy)/t)-.86)*r)
    for dx,dy,r in tree:c=ao(c,dis(x-dx,y-dy)-r*.246)
    for dx,dy in lamp:
        d=dis(x-dx,y-dy)
        c=lerp(c,[255,206,141],peak(d/.69)*.76)
        c=ao(c,rbox(x-dx,y-dy,.187,.187,.038))
    # Broken tree shadows extending over the snow, a second soft reflected fringe
    for dx,dy,sc in tree:
        d=999.
        for ox,oy,r in [(-.66,-.15,.6),(.17,.56,.58),(.58,-.26,.57),(-.17,0,.74)]:
            d=mn(d,dis(x-dx-(ox+.37)*sc,y-dy-(oy+.32)*sc)-r*sc)
        c=lerp(c,[94,116,184],.34*smooth((.25-d+fl*.05)/.62))
    for dx,dy,r,h,t in garden:
        d=dis((x-dx-.16)/r,(y-dy-.12)/h)
        c=lerp(c,[108,125,182],.38*smooth((1.26-d)*3.))
    for dx,dy in lamp:
        d=dis(x-dx-.29,y-dy-.22)
        c=lerp(c,[140,126,156],peak(d/.29)*.37)
        c=add(c,peak((dis(x-dx,y-dy)-.45)/.29)*13,[1,.73,.37])
    c=add(c,peak((b-.27-.07*S(y*5))/.124)*6+S(y*5.5+.34)*6*peak((b-.33)/.28))
    # glitter flecks
    q=rng.random((H,W))
    c=add(c,sat((q-.996)*230)*64)
    save(c)
    tile('water')
    x=6.6*(U-.5);y=8.4-3*V
    c=sample(load('water'),U,V)
    d=2.6-A(x)+.98*smooth((y-7.91)*4.8)
    for l,j,r,h,_ in end:d=mn(d,(dis((x-l)/r,(y-j)/h)-.88)*.39)
    c=c*[.94,.93,1.04]+[0,-1,7]
    c=lerp(c,[30,107,133],.84*halo(d,.48)+.11*halo(d,.038))
    c=add(c,peak((d-.07+.017*noise(40,8))/.019)*56+peak((d-.14+.01*noise(35,8))/.012)*21,(.96,1,.74))
    c=lerp(c,[30,65,91],.86*halo(y-5.4,.13))
    c=lerp(c,[14,149,167],sat((y-8.347)*25)*.56)
    save(c)
garden_snow()
def wrap():
    for key in ['rocks','needles']:
        tile(key);t=1-V
        i=U*TAU
        swirl=S(i*6+.67*C(3*i)+t*3)+.52*C(i*9+t*7)
        fl=noise(22,10)*2+noise(52,18)+noise(W,H)*1.42
        if key=='rocks':
            grain=sample(granite,U,.94-t*1.65)
            tone=stops(t,[(0,[44,39,62]),(.082,[68,62,82]),(.28,[103,96,116]),(.37,[92,89,112]),(.48,[51,46,69]),(.516,[36,37,59])])
            c=add(tone+(grain-[72,71,95])*.93,12*S(3*i+1.6)+8*S(7*i+t*6)+fl)
            c=add(c,peak((t-.1)/.07)*14*(1-C(i))*.5,[0,1,1.35])
            c=add(c,peak((t-.337+.025*swirl)/.01)*mx(S(i*5),0)*18)
        else:
            a=sample(load('pine'),(U*2)%1,1-(t-.016)*1.91)
            c=lerp(a*[.80,.89,.78]+[15,13,33],[20,39,52],.14+.41*peak((t-.516)/.084))
            c=add(c,fl+7*C(i*4+t*6)+8*peak((t-.32)/.12),[1,.92,.28])
        top=t+.012*swirl+fl*.001
        milk=stops(top,[(.49,[92,108,164]),(.554,[137,156,209]),(.64,[187,202,240]),(.74,[234,237,253]),(.87,[255,251,243]),(1,[255,254,250])])
        m=add(milk,(12*C(i*2-.6)+fl+4*swirl)*sat((1-t)*3.5))
        c=np.where((t>.525)[...,None],m,c)
        save(c)
    tile('bark')
    i=U*TAU; t=1-V
    r=U+.025*S(i*2+V*6)+.018*C(i*4-V*3)
    shade=sample(wood,.18+.7*r,V)
    c=mul(shade,.71)+[0,1,16]
    c=add(c,14*S(i*3)+12*S(i*6+V*4)-26*peak(C(r*5*pi)*3)+15*peak((C(r*5*pi)-.4)*4))
    c=lerp(c,[30,21,33],.78*peak(t/.122)+.55*peak((t-.91)/.31)+.16*peak((t-.48)/.125))
    save(c)
wrap()
def fence():
    for j in range(3):
        tile('culm%d'%j)
        t=1-V;i=U*TAU
        b=(t*(4.5+j*.25)+[.15,.72,.4][j]+.018*C(i*2+t*9)+.01*S(i*5))%1
        filt=noise(16,4)*4+noise(52,12)*2.5+noise(W,H)*1.5
        col=[(134,154,75),(144,162,79),(115,143,81)][j]
        c=add(col,filt-20*(1-C(i*2+.92))+29*peak(S(i+.15)*5)-15*peak((b-.9)/.23)+9*C(b*4),(1,.96,.43))
        c=lerp(c,[50,43,29],peak((b-.918)/.026)*.77)
        c=add(c,peak((b-.957)/.032)*48+peak((b-.044)/.031)*23,(1,.81,.33))
        c=add(c,peak((b-.76)/.12)*peak((U-.36)/.037)*28)
        c=lerp(c,[38,46,49],.76*halo(mn(t,1-t),.11)+.63*halo(mn(A(t-.257),A(t-.764)),.056))
        save(c)
    tile('cross')
    # Segment of the horizontal bamboo rail with a double turk's-head lashing
    t=1-V;i=TAU*t
    base=sample(wood,.37+t*.117,U)
    c=add(base*.72+[13,19,7],34*C(i)+42*peak((C(i)-.72)/.16))
    x=(U*2)%1-.5
    c=lerp(c,[51,26,25],.82*halo(A(x)-.055,.026))
    knots=A(x+.006*C(i))
    rope=knots*79+.16*C(i*9-x*70)
    c=add(c,(peak((knots-.121)/.003)*39-peak((knots-.112)/.009)*47))
    a=add([81,43,34],25*S(rope*TAU)+28*C(i)+14*S(i*9-x*100))
    c=lerp(c,a,sat((.072-knots)*360))
    save(c)
    tile('drift')
    t=1-V
    c=stops(t+.024*noise(18,3),[(0,[99,115,169]),(.25,[162,179,223]),(.48,[229,234,253]),(.85,[255,252,247]),(1,[254,254,254])])
    c=add(c,noise(32,5)*2+noise(W,H))
    save(c)
fence()
def lantern():
    tile('toro')
    u=U-.5;t=1-V
    f=sample(granite,.22+U*.32,V)
    base=stops(t,[(0,[55,55,82]),(.11,[117,116,138]),(.147,[175,166,157]),(.174,[98,91,103]),(.203,[59,55,71]),(.26,[104,96,107]),(.54,[127,122,127]),(.655,[76,64,72]),(.73,[62,52,65]),(.78,[111,94,96]),(.813,[169,147,128]),(.84,[82,63,64]),(.867,[114,91,91]),(1,[217,154,97])])
    c=add(base+(f-[73,72,96])*1.21,noise(W,H)*4+noise(30,65)*2)
    c=add(c,peak((u+.436)/.031)*34-peak((u-.445)/.06)*25)
    # incised spa crest, ring and wave plinth
    x=u;y=(t-.462)*3.68
    r=dis(x,y);mark=mon(x/.194,y/.194)
    d=mn(mn(A(r-.286)-.014,A(r-.25)-.007),mark*.194)
    c=lerp(c,[78,55,52],halo(d,.04)*.83)
    c=add(c,peak((d-.013)/.008)*49)
    c=lerp(c,add([212,156,82],y*77+noise(W,H)*8),sat(-d*180))
    c=add(c,peak((d+.007)/.005)*32)
    d=waves(u,(t-.073)*1.48,.257)
    c=add(c,(peak((d-.009)/.004)*23-peak(d/.006)*30)*(t<.144))
    c=lerp(c,[240,178,88],peak((t-.85)/.009)*.91)
    save(c)
    tile('rim')
    t=1-V;x=U-.5
    c=stops(t,[(0,[80,54,61]),(.08,[222,140,73]),(.14,[84,58,58]),(.42,[119,94,91]),(.78,[128,97,81]),(.89,[76,57,62]),(.94,[225,158,84]),(1,[74,48,48])])
    c=add(c+(sample(granite,U,V)-[72,70,91])*.62,peak((x+.28)/.085)*42-peak((x-.28)/.072)*23+noise(W,H)*2)
    save(c)
    tile('light')
    x=U-.5;y=.5-V
    c=stops(dis(x,y),[(0,[255,255,228]),(.22,[255,238,167]),(.44,[255,184,75]),(.64,[222,95,29])])
    c=add(c,noise(W,H)*3+noise(42,42)*2+S(x*180)*2)
    # warm glowing rice paper behind muntins
    bars=mn(mn(.479-A(x),.48-A(y)),mn(A(x)-.017,A(A(y)-.183)-.013))
    c=lerp(c,[164,67,24],.28*halo(bars,.037)+.56*sat(-bars*130))
    c=add(c,peak((bars-.008)/.009)*30)
    save(c)
    tile('cap')
    t=1-V; x=U-.5
    slate=sample(granite,U,V)
    c=stops(t,[(0,[195,140,90]),(.122,[91,75,79]),(.184,[68,54,66]),(.236,[122,110,121]),(.28,[169,143,125]),(.30,[84,71,85]),(.351,[79,94,157]),(.44,[148,163,213]),(.61,[228,232,251]),(.74,[255,252,247]),(.89,[254,249,242]),(1,[164,167,205])])
    c=add(c+mul(slate-[72,70,90],sat((.43-t)*10)),(noise(13,6)*2+noise(W,H)*1.9))
    c=add(c,peak((t-.235)/.013)*28,[1.8,1,-.5])
    save(c)
lantern()
def baths():
    tile('cedar')
    t=1-V;x=TAU*U
    p=sample(wood,U,.29+V*.69)
    v=U*12%1
    c=add(p*.74+[69,54,21],14*S(x*2.0)-10*C(x*4)+14*S(x*12))
    c=lerp(c,[66,29,26],.68*halo(mn(t,.68-t),.07))
    c=add(c,peak((v-.081)/.053)*38-peak((v-.977)/.047)*64)
    # Aged hammered copper hoops
    a=mn(A(t-.13),A(t-.53))
    band=add([152,76,40],23*C(x*2)+12*S(x*5)+43*peak(S(x+.7)*7)+71*peak((a-.019)/.009)+noise(W,H)*5)
    c=lerp(c,[66,33,23],halo(a-.032,.013)*.80)
    c=lerp(c,band,sat((.032-a)*260))
    c=lerp(c,[255,213,133],smooth((t-.614)/.025))
    c=lerp(c,[161,83,38],peak((v-.988)/.034)*.65)
    lining=add(p*.74+[5,3,0],-54*peak((t-.718)/.153)+44*peak((t-1)/.046)-31*peak((v-.946)/.051)+16*S(x))
    save(np.where((t>.698)[...,None],lining,c))
    tile('linen')
    x=U;t=1-V
    def weave(c):
        blue=[51,103,171] if c[1]>200 else [255,235,197]
        u=A(x-.735)
        a=mn(A(u-.051)-.022,A(u-.101)-.006)
        return lerp(c,blue,sat((.003-a)*162))
    c=weave([255,134,112])
    for idx,col in enumerate([[255,246,222],[119,181,224],[255,246,222],[255,129,104]]):
        y=t*7.5-idx
        f=weave(col)
        f=add(f,-62*peak(y/.29)-16*peak((y-.87)/.22)+12*peak((y-.68)/.15),[1,.91,.75])
        f=add(f,-37*peak((y-.48+.044*S(x*9))/.068)+24*peak((y-.59+.044*S(x*9))/.068))
        c=np.where(((y>=0)&(y<1))[...,None],f,c)
    q=(t-.57)/.43
    border=mn(mn(q,1-q),mn(U,1-U))
    ink=waves(x,q-.08,.22)
    c=add(c,(sat((.006-ink)*140)*46-peak((border-.04)/.011)*28+peak((border-.056)/.012)*19)*(q>0))
    c=add(c,noise(55,27)*3+noise(W,H)*5+2.6*S(TAU*x*79))
    # embroidered badge on the uppermost fold
    symbol=mon((x-.225)/.076,(q-.51)/.15)
    c=lerp(c,[255,238,196],sat(-symbol*14))
    save(c)
baths()
atlas.save('tmp/atlas.jpg',quality=97,subsampling=0)
