"""Paint the common trim sheet and spot illustrations in sRGB."""
import numpy as np,math
from PIL import Image,ImageDraw,ImageFilter
from layout import table
from functools import lru_cache
rng=np.random.default_rng(52)
S=3
atlas=Image.new('RGB',(1024,1024),(129,84,68))
sin,cos,pi,exp=np.sin,np.cos,np.pi,np.exp
clip=lambda a:np.clip(a,0,1)
def rgb(s):
    if isinstance(s,str):return np.array(list(bytes.fromhex(s)),dtype='f')
    return np.array(s,dtype='f')
def G(t,m,w):return exp(-((t-m)/w)**2)
def grad(t,colors):
    colors=colors.split()
    xp=np.arange(len(colors))/(len(colors)-1)
    return np.stack([np.interp(t,xp,v) for v in np.array([rgb(k) for k in colors]).T],axis=-1)
def mix(a,b,t):return rgb(a)+(rgb(b)-rgb(a))*clip(t)[...,None]
def mask(k):return np.asarray(k,dtype='f')/255
def noise(sx=1,sy=1):
    a=rng.normal(0,1,(max(2,int(H/sy/S)),max(2,int(W/sx/S)))).astype('f')
    return np.asarray(Image.fromarray(a).resize((W,H),Image.Resampling.BICUBIC))
def start(name):
    global x,y,W,H,X,Y,R,A,B,D,N,idx
    idx=name
    _,_,w,h,_=table[name];W,H=w*S,h*S
    y,x=np.mgrid[0:H,0:W].astype('f')
    x=(x+.5)/W;y=(y+.5)/H
    X=x*2-1;Y=y*2-1;R=np.hypot(X,Y);A=np.arctan2(Y,X);D=np.minimum(1-abs(X),1-abs(Y))
    N=noise();B=np.zeros((H,W,3))
def tint(c,a=1):
    global B
    B=mix(B,c,np.asarray(a))
def add(a,c=(1,1,1)):
    global B
    B=B+a[...,None]*rgb(c)
def draw(c,opacity=1,blur=0):
    global layer,color,drawopt
    layer=Image.new('L',(W,H))
    color=ImageDraw.Draw(layer)
    drawopt=(c,opacity,blur)
def apply():
    c,opacity,blur=drawopt
    tint(c,mask(layer.filter(ImageFilter.GaussianBlur(blur*S)) if blur else layer)*opacity)
def pts(p):return [(int(a*W),int(b*H)) for a,b in p]
def poly(p):color.polygon(pts(p),255)
def line(p,w=1):color.line(pts(p),255,max(1,round(S*w)),joint='curve')
def box(l,t,r,b,radius=0):
    if radius:color.rounded_rectangle(pts([(l,t),(r,b)]),radius*S,255)
    else:color.rectangle(pts([(l,t),(r,b)]),255)
def oval(a,b,rx,ry=None):
    if ry==None:ry=rx*W/H
    color.ellipse(pts([(a-rx,b-ry),(a+rx,b+ry)]),255)
def sp(a,b,r,n=4,q=.26):
    poly([(a+r*(q if i%2 else 1)*sin(i*pi/n),b-r*W/H*(q if i%2 else 1)*cos(i*pi/n)) for i in range(n*2)])
def bolt(a,b,s):
    poly([(a+u*s,b+v*s*W/H) for u,v in [(-.02,-.53),(.35,-.53),(.074,-.084),(.35,-.084),(-.23,.57),(-.07,.08),(-.35,.08)]])
def badge(a,b,s,c='ffce47',back='233443',wings=True):
    r=s*W/H
    for dy,cc in [(.055*r,'50241f'),(0,c)]:
        draw(cc,.85 if dy else 1)
        if wings:
            for i in (-1,1):
                for j in range(3):
                    u=1.47-.21*j
                    poly([(a+i*s*p,b+r*q+dy) for p,q in [(.36,-.29+.17*j),(u,-.45+.21*j),(u-.1,-.29+.21*j),(.36,-.16+.17*j)]])
        oval(a,b+dy,s*.57);apply()
    draw(back);oval(a,b,s*.48);apply()
    draw(c);bolt(a,b,s*.73);apply()
    draw('fffae2',.8);oval(a-s*.365,b-r*.382,s*.048);apply()
def screw(a,b,r):
    dx,dy=(x-a)/r,(y-b)*H/W/r
    d=np.hypot(dx,dy)
    tint('472022',.8*G(np.hypot(dx,dy-.18),.9,.32))
    tint(grad(dy*.44+.54,'fffebb ffd043 b3651b 934113 ffb62d'),d<1)
    add(G(d,.87,.065)*(d<1)*64)
    tint('8f421a',(abs(dx+dy)<.16)&(d<.59))
    tint('fffff4',G(dx,-.36,.21)*G(dy,-.45,.15))
def wear(amount=30,edges=True):
    draw('fff3bd',.64)
    for _ in range(amount):
        a,b=rng.random(2);r=.6+rng.random()*2
        if edges:b=rng.choice([.03,.97])+rng.normal(0,.015)
        line([(a,b),(a+r*S/W,b-r*.24*S/H)],rng.uniform(.35,1))
    apply()
def finish(grain=2.5):
    a,b,w,h,swap=table[idx]
    add(N*grain+noise(3,3)*grain*.45)
    tile=Image.fromarray(B.clip(0,255).astype('uint8')).resize((w,h),Image.Resampling.LANCZOS)
    img=Image.fromarray(np.pad(np.array(tile),((5,5),(5,5),(0,0)),mode='edge'))
    atlas.paste(img.transpose(Image.Transpose.TRANSPOSE) if swap else img,(a-5,b-5))
def bevel(d,w=1): # inward distance, pixels
    add(-54*G(d,0,1.2*w)+44*G(d,2.2*w,.85*w)+10*G(d,3.8*w,1.9*w))
def roundbox(r):
    a,b=abs(X)*W/S/2-W/S/2+r,abs(Y)*H/S/2-H/S/2+r
    return r-np.hypot(a.clip(0),b.clip(0))-np.minimum(0,np.maximum(a,b))
def strip(p,t=None):
    tint(grad(y if t is None else t,p))
def shine(t,amount=1):
    add((G(t,.15,.034)*54+G(t,.19,.006)*95+G(t,.3,.075)*16+G(t,.82,.023)*44)*amount)
gold='86421e ffac24 fff887 ffc02c e07a13 91411b c06815 ffca42 95411e'
metal='424456 afb2b8 ffffe9 c8d5e6 5f657c 35394d 838497 fff3d1 626276'
cream='d2965d fffbee fff8e3 fce8c6 f7e6c7 f1d5a6 b48165'
red='812032 f13530 ff6950 ff3825 ef2c22 b31529 8a1b28 ed473b 811827'
blue='13296c 1c65de 54b3ff 2586f2 1855ce 1d3283 1b296b 356edc 182954'
for k,p in [('blue',blue),('red',red),('yellow','a74714 ffa611 ffe348 ffb507 fa9608 e06a04 ad450e f99100 ae430f')]:
    start(k);strip(p)
    # rounded enamel facet glints, chipped paint and longitudinal grain
    t=y+noise(26,2)*.003
    add(14*cos(t*pi*12)+37*G((t*6+.5)%1,.5,.06)+noise(24,1)*3)
    shine(t,.78)
    add(-48*G(x,0,.055)-22*G(x,1,.024))
    if k!='yellow':
        add(-64*G(y,.51,.154)*G(x,.769,.129)-20*G(x,.019,.016)+20*G(x,.032,.008))
    else:
        add(-39*G(y,.75,.111)*G(x,.905,.107))
    draw('ffd894',.87)
    for _ in range(14):
        a,b=rng.uniform(.06,.97),rng.integers(1,6)/6
        u,v=rng.uniform(.003,.018),rng.uniform(.003,.018)
        poly([(a,b),(a+u,b+v),(a+u*2.3,b+v*.7),(a+2*u,b),(a+u*.45,b-v*.25)])
    apply()
    if k=='yellow':
        draw('ffe66d',.83)
        for j in range(6):
            line([(.02,j/6+.012),(.034,j/6+.012)],1)
            line([(.046,j/6+.012),(.08,j/6+.012)],1)
        apply()
        for b in [.25,.75]:
            draw('9d4213',.94)
            for a,l in [(.29,.12),(.44,.18),(.67,.1)]:
                line([(a,b),(a+l,b)],1.4)
            for i in range(4):sp(.8+.024*i,b,.007)
            apply();badge(.2,b,.031,'ffdf67','ac4d20')
    finish()
start('wood');strip('bc7142 efaa62 ffe6aa f7c37f f5ca91 e79b50 b65d2c e8a363 c48042')
add(noise(18,.7)*9+noise(50,3)*6+6*cos(y*12*pi));shine(y,.36);finish(3)
for k,p in [('pink','9a3f4f ff7782 ffb39e ff8076 f46c66 db5553 ad3645 c75258 8d3144'),('ferrule',metal),('handle','3e1921 813929 d4773c 994329 733221 50201e 3c1920 702c21 48191a')]:
    start(k);strip(p);shine(y,.8)
    if k=='ferrule':
        for a in [.07,.16,.29,.68,.81,.92]:
            add(-71*G(x,a,.016)+54*G(x,a-.026,.013))
        add(28*sin(y*pi*54)*(x>.33)*(x<.64))
    else:
        add(noise(14,1)*5-44*G(x,1,.038)-25*G(x,0,.045))
        if k=='handle':
            add(7*sin((y+.016*sin(x*12+y*32)+noise(54,5)*.01)*130))
            for a in [.045,.1,.88,.925]:
                tint(grad(y,gold),abs(x-a)<.012);add(-36*G(x,a+.018,.011))
            for a,b in [(.24,.27),(.24,.76)]:badge(a,b,.061,'ffc457','5b2021')
    finish()
start('ruler')
t=y+noise(80,8)*.04
strip('ffd456 ffd06c ffb942 fdc263 ffb145 eb8a32 b04c1b',y**1.6)
add(noise(30,1)*5+noise(45,4)*4+sin(t*34)*3)
bevel(roundbox(10),1)
# lacquer bevel and debossed measuring ticks
for off,c in [(.018,'ffea91'),(0,'5a3020')]:
    draw(c,.97)
    for i in range(61):
        a=.057+i*.886/60
        b=(.35 if i%5==0 else .252 if i%2==0 else .206)
        line([(a,.06),(a,b+off)],2.35 if i%5==0 else 1.55)
        if i%5==0:oval(a,b+.043+off,.0023)
    apply()
draw('853814',.89,1.5);box(.126,.396,.874,.906,4);apply()
draw('512723');box(.129,.391,.871,.884,4);apply()
draw('fff5ce');box(.134,.417,.866,.855,2);apply()
for j in range(2):
    draw('172c42')
    for i in range(22):
        if (i+j)%2==0:box(.136+i*.728/22,.42+j*.215,.136+(i+1)*.728/22,.42+(j+1)*.215)
    apply()
add(21*G(y,.46,.068)+9*G(y,.81,.015))
for a in [.062,.938]:screw(a,.624,.038)
wear(86);finish(3.2)
for k,p,c in [('greenfoot','11423f 00897d 04b49a 007661 104039','ffca32'),('goldfoot','a44911 f79802 ffc422 f39506 843823','006556')]:
    start(k);strip('f7ce95 fffbee fff4da fbdfa9 d49570')
    d=roundbox(10)
    add(-46*G(x,.002,.08)+24*G(x,.12,.045)-38*G(x,.99,.1)+noise()*1.8)
    tint('6a3016',G(y,.8,.038)*.76)
    tint(grad(y,p),(y>.18)&(y<.802))
    for z in [.224,.755]:
        tint(c,abs(y-z)<.014)
        add(41*G(y,z-.031,.009))
    badge(.5,.486,.272,c,'153449' if k[0]=='g' and k[1]=='r' else 'fff3bb')
    add(19*G(x,.1,.045)-36*G(y,.99,.06));wear(17,False);finish(3)
for k,p in [('gold',gold),('rod',metal),('rim',gold),('cream',cream),('ribbon',red),('edge','79301f d1853e ffd76b ffe698 ffd654 ee8c1a b44819')]:
    start(k);strip(p)
    if k in ['gold','rod','rim']:
        shine(x,1.65)
        add(32*sin(6*pi*x)+74*G(x,.604,.015)+31*G(x,.636,.008)+20*G(x,.43,.03))
        if k=='rim':
            for a in [.11,.35,.79]:add(-70*G(y,a,.017)+60*G(y,a+.028,.012))
    if k=='ribbon':
        for a in [.115,.89]:
            tint('ffd783',abs(y-a)<.019)
        add(-77*G(x,0,.09)-68*G(x,1,.11)+22*G(x,.7,.17))
    finish(2)
# Library bindings, gold blocking and deckle
books=['112443 205397 3382c4 2862a5 19305b','64182a ae292e e24b3e b92832 66172b','754114 cf750e ffb523 e08412 873810','0c343d 136953 26a470 1d735e 142e3d','37214c 603d84 8b62b4 62488b 351743']
for i,p in enumerate(books):
    start('book'+str(i))
    strip(p,.64*y+.36*y*y+.11)
    add(noise(3,2)*4+18*G(y,.16,.052)-28*G(x,1,.04))
    foil=grad(y,'c56013 ffdf55 fffeaf ffc248 c06927 ffde60')
    for u in [.135,.865]:
        add(-50*G(x,u+.032,.01)+20*G(x,u-.034,.013))
        tint(foil,(abs(x-u)<.019)|(abs(abs(x-u)-.034)<.004))
        add(33*G(x,u-.014,.007))
    for b in [.12,.87]:
        add(-31*G(y,b,.028)+22*G(y,b+.037,.02))
    draw('1a1429',.47);box(.233,.22,.767,.8,6);apply()
    draw(foil)
    for w in [0,.018]:
        a=.25+w;b=.234+w*2.45
        line([(a+.03,b),(1-a-.03,b),(1-a,b+.075),(1-a,1-b-.075),(1-a-.03,1-b),(a+.03,1-b),(a,1-b-.075),(a,b+.075),(a+.03,b)],1 if w else 1.6)
    for u in [.065,.935,.315,.685]:
        sp(u,.5,.024)
    apply()
    badge(.5,.5,.09,'ffd755','342539')
    add(-24*G(y,.99,.09)+22*G(x,.03,.025))
    wear(20,False);finish(4)
    start('cover'+str(i));strip(p,.23+.32*(x+y));bevel(roundbox(5),.8)
    add(-25*G(y,.104,.024)+21*G(y,.136,.018)+noise(2,3)*4)
    draw('ffd064',.8)
    for z in [.105,.143]:
        line([(z,.08+z),(1-z,.08+z),(1-z,1-z),(z,1-z),(z,.08+z)],1)
    for a in [.14,.86]:
        for b in [.213,.863]:sp(a,b,.06)
    apply()
    badge(.5,.54,.21,'ffcb4c','2d2742');wear(18)
    if i in (2,4):
        taper=1 if i==2 else clip(1.42-1.47*x)
        add(-56*G(y-.096*(x-.5),.492,.112)*taper)
    else:
        add(-42*G(x,.5,.42)*G(y,.5,.43))
    finish(4)
start('pages');strip('7f4534 e4ae71 f8ce8f ffe5ac ffe8bc ffe1ac d79c69 89442f')
add(noise(50,.5)*9+noise(25,3)*4-34*G(x,.01,.045)-28*G(x,.986,.04))
for i in range(18):
    a=rng.uniform(.03,.97)
    t=a+.011*sin(x*pi*2+i)
    add(-22*G(y,t,.008)+18*G(y,t+.012,.004))
finish(3)
# drawing pad stock
start('side');strip('c4844f f6d492 ffe999 fff8b7 ffe682 fed16a e39036')
add(24*G(x,.016,.025)-15*G(x,.99,.07));bevel(roundbox(8))
tint('eda83f',(y<.155)*.42)
draw('ad621e',.49)
for i in range(12):
    line([(.061+.074*i,.158),(.106+.074*i,.158)],1.0)
line([(.575,.805),(.923,.805)],1);line([(.672,.856),(.925,.856)],1);apply()
badge(.224,.818,.104,'ca7a28','ffdc78')
add(-34*G(y,.112,.024)*G(x,.5,.018)+32*G(y,.132,.009)*G(x,.5,.018))
finish()
for k in ['arrow','sticky']:
    start(k)
    strip('ffcb36 fff973 fff47b ffe462 ffcd40 eb8e23',y*.86+.035)
    add(27*G(x,.02,.023)-22*G(y,.988,.021)+noise(8,8)*2)
    bevel(roundbox(6),.7)
    # adhesive strip
    add(-19*G(y,.174,.008)+24*G(y,.189,.006)-8*(y<.18))
    if k=='arrow':
        for shift,c,blur,alpha in [(.042,'c26c13',1.7,.66),(.026,'81202b',0,1),(-.014,'fffec3',0,1),(0,'e8262b',0,1)]:
            draw(c,alpha,blur)
            for a in [.07,.467]:
                poly([(a+u,b+shift) for u,b in [(.354,.217),(.171,.217),(-.02,.49),(-.02,.515),(.17,.787),(.355,.787),(.16,.502)]])
            apply()
        add(21*G(y,.257,.09))
        draw('ff9f5b')
        for a in [.07,.467]:line([(a+.022,.49),(a+.19,.239),(a+.31,.239)],2)
        apply()
        draw('ffeeb5',.9)
        for i in range(8):
            a=.085+i*.107
            if i not in (3,4):line([(a,.115),(a+.065,.115)],1.3)
            line([(a,.902),(a+.065,.902)],1.3)
        apply()
        tint('9f3914',G(x,.5,.084)*G(y,.109,.075)*.94)
    else:
        draw('cd8e25',.6)
        for a in [.08,.92]:
            for b in [.094,.327,.56,.793]:oval(a,b,.013)
        apply()
        for a in [.32,.68]:
            tint('ff915d',.74*G(x,a+(a-.5)*.38,.073)*G(y,.556,.049))
        for c,b in [('fffca3',.014),('263585',0)]:
            draw(c)
            for a in [.33,.67]:box(a-.052,.314+b,a+.052,.502+b,8)
            line([(u,.58+.124*(1-((u-.5)/.209)**2)+b) for u in np.linspace(.29,.71,72)],6.9)
            for a in [.29,.71]:oval(a,.58+b,.023)
            apply()
        draw('fffdf2')
        for a in [.313,.653]:oval(a,.352,.018)
        sp(.792,.293,.043);apply()
        # dog-ear
        z=x+y
        add(-50*G(z,1.584,.041));tint(grad((z-1.584)*6,'c67a25 fffdd3 ffe479 ffad2a'),z>1.606)
    finish(3.7)
start('pin')
tint(grad(R,'64d6ff 3398ff 1873db 1c428b 228de4 16366d'));add(-Y*38+47*G(R,.84,.035))
draw('edfeff');oval(.34,.21,.118,.06);oval(.191,.332,.037);apply();finish()
# perforated miniature landscape
start('stamp')
strip('fff9e5 fff6db e8c9ac')
d=np.maximum(abs(X)/.806,abs(Y)/.847)
tint('aa6449',G(d,1.01,.019))
tint(grad(y,'1a5289 268cde 76dbff fff1ab f4985f'),d<1)
l=np.hypot(x-.596,(y-.412)*H/W)
tint('fff49b',.52*G(l,.29,.12)*(d<.996));tint(grad(y*2,'fffdb8 fff789 ffb830'),l<.234)
tint('fffae0',(abs(l-.26)<.006)&(d<.995))
draw('fff7df')
for a,b,r in [(.242,.254,.06),(.34,.356,.04),(.793,.187,.039),(.747,.31,.055)]:
    oval(a,b,r,r*.47);oval(a+r*.82,b+r*.18,r*.77,r*.28);box(a-r*1.57,b+r*.22,a+r*2,b+r*.46)
for a,b in [(.29,.16),(.69,.151),(.46,.232),(.834,.402),(.214,.415)]:sp(a,b,.023)
apply()
draw('4289ab');poly([(.098,.459),(.242,.413),(.385,.55),(.64,.339),(.9,.506),(.9,.71),(.098,.71)]);apply()
draw('245780');poly([(.42,.618),(.64,.339),(.9,.506),(.9,.68)]);apply()
draw('ffefe1');poly([(.521,.437),(.64,.339),(.78,.429),(.67,.393),(.638,.421),(.622,.386)]);apply()
draw('39ae82');poly([(.098,.535),(.329,.313),(.619,.598),(.82,.468),(.901,.522),(.901,.739),(.098,.739)]);apply()
draw('156260');poly([(.329,.313),(.619,.598),(.515,.686),(.295,.604),(.367,.487),(.298,.46)]);apply()
draw('fff5cb');poly([(.24,.4),(.329,.313),(.44,.423),(.354,.39),(.342,.421),(.311,.377)]);apply()
tint(grad((y-.585)*4,'9bf0d8 46c5c9 1387ad 065b80'),(y>.585)&(d<1))
draw('fff1b4',.9)
for a,b in [(.63,.61),(.54,.644),(.61,.687),(.42,.724),(.43,.63),(.63,.781)]:
    line([(a-.05,b),(a+.05,b)],1.54)
apply()
for c,q in [('298555',0),('094d54',.064)]:
    draw(c)
    for a,b in [(.103,.38),(.17,.51),(.235,.568),(.765,.557),(.828,.469),(.894,.414)]:
        for j in range(4):
            u=(.032+.013*j);t=b+j*.061+q
            poly([(max(a-u,.097),t+.106),(a,t),(min(.902,a+u),t+.106)])
    poly([(.098,.7+q),(.436,.79+q),(.634,.8+q),(.9,.642+q),(.9,.921),(.098,.921)]);apply()
badge(.5,.81,.133,'ffdf74','06445c')
tint('fff4dc',abs(d-.972)<.009)
bevel(roundbox(5),.6);finish(4.4)
# convex star face, true-contour distance
start('star')
def contour(n,r,q,ox=.5,oy=.5):
    p=[(ox+r*sin(pi*i/n)*(q if i%2 else 1),oy-r*cos(pi*i/n)*(q if i%2 else 1)*W/H) for i in range(n*2)]
    d=100
    for (a,b),(c,e) in zip(p,p[1:]+p[:1]):
        u,v=c-a,e-b
        f=clip(((x-a)*u+(y-b)*v)/(u*u+v*v))
        d=np.minimum(d,np.hypot(x-a-u*f,y-b-v*f))
    return d
d=contour(5,.54,.527,.5,.553)
strip('fffd89 ffe345 ffc318 ff9b05 f77006')
add(38*G(R,.44,.29)+49*G(d,.018,.016)-43*G(d,.063,.013)+46*G(d,.085,.015))
tint('fffcaa',.7*G(d,.109,.007))
draw('fffef0',.96)
for a,b,r in [(.351,.422,.081),(.62,.567,.044),(.285,.471,.018),(.52,.178,.024)]:sp(a,b,r)
apply();finish(1.4)
for k in ['key','axle','glass','redpan','goldpan','bluepan']:
    start(k)
    if k=='key':
        tint(grad((R-.38)*1.62,'86311b ffbd26 fff67d ffb001 f89c0b ffdd58 943818'))
        add(-Y*41+30*sin(A*4)+28*G(R,.63,.025)+21*G(R,.91,.026))
        add(-56*G(R,.787,.017)+28*G(R,.803,.015))
        for f in [-2.15,-2,.48,.65,2.48]:
            add(G(A,f,.068)*100)
    elif k=='axle':
        tint(grad(R,'282138 aa5c24 ffc628 624430 fff2c2 fdf6e0 888391 212133 393648 4e4c58 17172b'))
        add(-Y*21+15*sin(A*8)+24*G(R,.89,.009))
        tint('17273c',R<.301)
        tint('fbecd3',(R>.56)&(R<.661))
        add(41*G(R,.585,.02)-45*G(R,.69,.013)-26*G(R,.51,.018))
        for j in range(6):screw(.5+.218*sin(j*pi/3),.5+.218*cos(j*pi/3),.046)
        badge(.5,.5,.236,'ffbc28','1b293e',False)
    elif k=='glass':
        tint(grad(y,'68c4e3 c3effa e1fbff abebff 66d5f7'))
        tint(grad(y,'23649b 64c5de 96fdff'),clip((R-.7)*3.5))
        add(25*G(R,.9,.018)+39*G(R,.958,.01)-44*G(R,1,.022))
        t=x+.69*y
        tint('ffffff',(clip(1-abs(t-.639)*6)*.52+.38*G(t,.843,.032))*(R<.94))
        tint('ffffff',G(R,.838,.036)*G(A,-2.29,.44)+G(R,.875,.02)*G(A,.813,.42))
        draw('ffffff');sp(.247,.327,.083);sp(.354,.222,.028);oval(.724,.805,.038,.014);apply()
    else:
        p={'redpan':'ff7464 fc393d dc1231 890f32 51162c','goldpan':'ffda41 ffaf06 fb8806 c45409 6f2c24','bluepan':'4cc7ff 208ef9 2452d5 16248b 151957'}[k]
        tint(grad(R**2,p))
        add(noise(6,6)*3-13*Y+14*sin(16*R+2*A)*R)
        add(19*G(R,.81,.046)+55*G(R,.93,.02)*clip(sin(A*4)))
        tint('fffbe1',.8*G(R,.709,.03)*G(A,-2.34,.38)+.62*G(R,.824,.014)*G(A,.83,.34))
        draw('fff7db',.89)
        oval(.282,.27,.06,.026);oval(.216,.339,.023)
        oval(.361,.226,.021,.012);oval(.707,.784,.027,.011);apply()
        draw('ffffff',.94);sp(.32,.268,.036);apply()
    finish(1.9)
start('ceramic')
strip('b38663 fff3d7 fffcec eae0ce c5bfae f7f2ea fffdf7 caccd2 9395a3 43495d')
shine(x,.53)
for a in [.123,.376]:
    tint(grad(x,'9b5919 ffcb2a fff692 f39b29 ad521a ffe376 ad521a'),abs(y-a)<.022)
    add(26*G(y,a+.025,.011))
for j in range(2):
    draw('376c81')
    for i in range(3):sp(.25+j*.5+(i-1)*.076,.25,.035 if i==1 else .021)
    apply()
finish(1.9)
start('tire');strip('181426 3d4156 51566a 404455 414354 4d5166 353a4c 161325')
t=(x*15-abs(Y)*.74)%1
add(11*cos(x*pi*4)-26*G(t,.39,.117)+19*G(t,.567,.098)-23*G(abs(Y),.465,.049)+8*G(abs(Y),.54,.03))
finish(3)
for k in ['parcel','parcelTop']:
    start(k)
    strip('ffe8a4 ffd184 f6ba6d e8a45e c58545')
    draw('fff5c9',.42)
    for a in range(6):
        for b in range(6):
            sp(.04+a*.18+b%2*.063,.07+b*.181,.036,5,.465)
    apply()
    if k=='parcel':
        add(26*G(y,.175,.045)-74*G(y,.218,.018)-27*G(y,.244,.041))
        draw('fffadd',.8)
        for a in range(16):line([(a/16,.155),(a/16+.035,.155)],1.2)
        apply()
    else:
        add(-58*G(R,.23,.3))
    bevel(roundbox(11),1.84)
    for z in ([Y,X] if k=='parcelTop' else [X]):
        add(-51*G(z,.218,.069)-25*G(z,-.195,.039))
        tint(grad(z*2.53+.5,'b01c26 ff6f56 ff392c e9232a b31923'),abs(z)<.196)
        tint('ffc578',abs(abs(z)-.144)<.013)
    if k=='parcel':
        add(32*G(y,.049,.04)-48*G(y,.977,.044)-22*G(x,.974,.027))
        badge(.235,.42,.09,'ffecb7','b26a39')
    else:
        add(-64*G(R,.26,.21)-48*G(abs(X),.552,.284)*G(y,.557,.139))
    finish(4.2)
start('plane')
strip('ffcda3 fff3d4 fffdf4 fffffe d3d8e0 faf0e3',x)
add(-20*G(x,0,.06))
z=x-y*.55
for a,b in [(-.105,.09),(.139,.028)]:
    tint(grad(x,red),abs(z-a)<b)
tint('ffbb32',abs(z-.22)<.014)
badge(.38,.813,.19,'ffbf27','14374d',False)
finish()
start('fold')
strip('7d5154 f2b7a0 ffe6ca fff9ef e3d9ca c7b7ad 8e7975');add(noise(10,2)*2+21*G(x,.08,.02));finish()
start('crane')
strip('82aebd fff8e6 fff7ee ffd6c3 f58973 c44137',y)
add(-44*G(x,.01,.116)-38*G(y,.817,.28))
t=(1-x)*.43+y
for a in [.593,.688,.79]:add(31*G(t,a,.02)-21*G(t,a+.033,.025))
draw('e0523e',.86)
for a,b in [(.21,.53),(.342,.412),(.508,.34),(.655,.239)]:
    for i in range(5):oval(a+.041*sin(i*2*pi/5),b+.052*cos(i*2*pi/5),.026)
apply()
draw('ffcf51')
for a,b in [(.21,.53),(.342,.412),(.508,.34),(.655,.239)]:oval(a,b,.017)
apply();finish(3.1)
start('neck')
strip('e72c34 fb5d4d fff9df fffef4 fdd5c1 db795e')
add(-26*G(x,.06,.085)+21*G(x,.283,.017))
draw('22244c');oval(.518,.391,.116);apply()
draw('ffffff');oval(.486,.353,.042);apply();finish()
atlas.save('tmp/atlas.jpg',quality=98,subsampling=0,optimize=True)
