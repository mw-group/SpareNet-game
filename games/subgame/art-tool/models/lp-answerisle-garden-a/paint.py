# Surface paintings are authored in local pattern coordinates. V goes up.
from numpy import sin as sn, cos as cs, exp, maximum as mx, minimum as mn
def sat(x):return np.clip(x,0,1)
def rgb(c):
    if type(c)==str:return np.array(list(bytes.fromhex(c)),float)
    return np.asarray(c)
def vec(x):
    return np.asarray(x)[...,None]
def mix(a,b,t):
    return rgb(a)+(rgb(b)-rgb(a))*vec(sat(t))
def grad(x,*cols):
    xs=[i[0] for i in cols]
    return np.stack([np.interp(x,xs,[rgb(c)[i] for k,c in cols]) for i in range(3)],axis=-1)
def smooth(x):
    y=sat(x)
    return y*y*(3-2*y)
def ss(a,b,x):return smooth((x-a)/(b-a))
def g(d,w):return exp(-((d/w)**2))
def line(d,w=.005):return ss(w,-w,d)
def frac(x):return x-np.floor(x)
def repeat(x):return frac(x+.5)-.5
def rand2(a,b):
    return frac(sn(a*127.1+b*311.7)*43758.5453123)*2-1
def noise(x,y):
    a,b=np.floor(x),np.floor(y)
    u,v=smooth(x-a),smooth(y-b)
    return ((1-u)*rand2(a,b)+u*rand2(a+1,b))*(1-v)+((1-u)*rand2(a,b+1)+u*rand2(a+1,b+1))*v
def speck(u,v):
    return noise(65*u,65*v)*2+noise(140*u,136*v)*3+noise(27*u,31*v)*2
def weave(u,v):
    return sn(tau*u)*2+sn(tau*v)*2+sn(pi*u)*cs(pi*v)*3+noise(u*.17,v*.17)*4+noise(u,v)*5
def grain(x,y):
    t=x+noise(x*6,y*3)*.015+sn(tau*(y+x))*.01
    return (noise(t*10,y*2)*9+noise(t*34,y*4)*10+noise(t*62,y*8)*8+
            sn(t*75)*3+sn(t*172)*4+sn(t*238+sn(t*43))*2+speck(x,y))
def roll(x):
    return 13*cs(tau*(x-.4))+5*cs(2*tau*(x-.36))+8*g(x-.33,.06)-17*g(repeat(x),.14)
def gold(x,y):
    return grad(y,(0,'8c432a'),(.13,'d06c24'),(.27,'ffad31'),(.6,'ffcd43'),(.76,'fff5a7'),(.86,'ffe079'),(1,'c6611c'))+vec(roll(x)*.67)
def daisy(c,x,y,n=8,angle=0):
    # Coordinates in units of one flower radius
    th=np.arctan2(x,y)+angle
    r=np.hypot(x,y)
    t=repeat(th*(n/tau))*tau/n
    a,b=r*sn(t),r*cs(t)
    d=np.hypot(a/.221,(b-.609)/.405)
    c=mix(c,'763624',g(mx(d-.84,0),.39)*.59)
    tint=grad(d,(0,'fffefa'),(.45,'fff7d8'),(.78,'ffe8b7'),(.95,'f7be78'),(1.05,'bc5a33'))+vec(-g(a,.031)*9*g(b-.47,.21)+12*y-35*g(r-.304,.13)+17*g(d-.72,.08))
    c=mix(c,tint,line(d-1,.049))
    c=mix(c,'8c4220',.63*g(r-.29,.08))
    mid=grad(r,(0,'ffcf24'),(.177,'ffb40d'),(.264,'e66b0d'),(.306,'ae4517'))+vec(g(x+.092,.082)*g(y-.103,.072)*101+66*y)
    return mix(c,mid,line(r-.30,.027))
def blade(c,x,y,theta,length=1,width=.36,light=0):
    a=(x*math.cos(theta)+y*math.sin(theta))/length
    b=(-x*math.sin(theta)+y*math.cos(theta))/width
    d=a*a+np.abs(b)**1.65
    c=mix(c,'733622',.52*g(mx(d-.87,0),.45))
    tint=grad(b,(-1,'705318'),(-.5,'84902a'),(-.08,'778227'),(.026,'dee66a'),(.12,'b0bc40'),(.63,'b8c646'),(.92,'838423'),(1,'71511e'))+vec(16*a+light)
    return mix(c,tint,line(d-1,.09))
def spray(c,x,y):
    a=abs(x)
    c=mix(c,'856021',line(abs(y-.055*a*a+.24)-.042,.032)*ss(2.72,2.4,a))
    for xp,yp,t,l,w in [(1.03,.231,.89,.49,.188),(1.42,-.439,-.49,.53,.21),(1.82,.238,.79,.4,.162),(2.37,.005,.01,.547,.23)]:
        c=blade(c,a-xp,y-yp,t,l,w)
    return daisy(c,x,y)
def piping(c,d,w,bright='fff1b0',base='ffc059',edge='9e4624'):
    c=mix(c,edge,.56*g(d+w*.6,w*1.28))
    return mix(c,grad(d,(-w,edge),(-w*.5,base),(w*.39,bright),(w*.85,base),(w,edge)),line(abs(d)-w,w*.21))
def bath(u,v):
    # Cuts at .09 / .18 / .25 / .37 / .48 / .57 / .62 / .69 / .78 / .84 / .89 / .945
    tint=grad(v,(0,'a27560'),(.028,'dbc2a2'),(.078,'e7cfaf'),(.092,'fff5d8'),(.13,'efdfbd'),(.165,'ba8b6b'),(.18,'a9785e'),(.197,'d8b88f'),(.24,'ecd8b7'),(.276,'f8e9c9'),(.36,'e7ceae'),(.475,'d8b298'),(.552,'aa7761'),(.57,'8a574b'),(.60,'c19b78'),(.62,'f5dfba'),(.634,'9e6854'),(.689,'ca9b7a'),(.762,'efd5b3'),(.82,'e2bd99'),(.84,'fff0bf'),(.895,'fff1cc'),(.945,'fffae6'),(.96,'efdabc'),(1,'947767'))
    x=repeat(6*u);a=abs(x)
    r=cs(tau*x)
    tint+=vec(8*cs(tau*(u-.41))+speck(u,v)+noise(35*u,28*v)*4+noise(9*u,16*v)*3)
    tint+=vec((6*r-19*g(a-.49,.049)+10*g(a-.406,.046)+6*sn(tau*x))*ss(.169,.25,v)*ss(.589,.48,v))
    tint+=vec((6*r-29*g(a-.49,.043)+19*g(x+.393,.037))*ss(.653,.73,v)*ss(.846,.785,v))
    tint=piping(tint,v-.125,.014,'fff5d5','dac097','aa8266')
    tint=piping(tint,v-.61,.014)
    tint=piping(tint,v-.848,.023)
    tint=piping(tint,v-.88,.007,'fffae0','ffeabe','df9e53')
    tint=mix(tint,'774334',.64*g(u-.84,.077)*g(v-.949,.049))
    return spray(tint,(u-.5)*7.0,(v-.277)*12.8)
def bird(u,v,red):
    x=u-.5
    a=abs(x)
    hue=('9a3440','e3412d','ff7151','ffad71') if red else ('1c4168','18739c','31afc9','74d9ec')
    c=grad(v,(0,hue[0]),(.22,hue[1]),(.47,hue[2]),(.62,hue[1]),(.77,hue[2]),(.97,hue[3]))
    c+=vec(roll(u)*.7+noise(u*40,v*15)*3+speck(u,v)+g(x,.23)*15)
    bib=np.hypot(a/.208,(v-.314)/.284)
    c=mix(c,grad(v,(0,'c66845'),(.13,'faa653'),(.34,'ffe8a5'),(.51,'fff3c9'),(.61,'fffbee'))+vec(-20*(a/.2)**2),line(bib-1,.04))
    # cheek, catchlight and crescent shaped smiling eye
    c=mix(c,'ff7861',.93*g(a-.117,.047)*g(v-.598,.051))
    eye=np.hypot((a-.093)/.024,(v-.697)/.053)
    c=mix(c,'803639',.35*g(eye,1.4))
    c=mix(c,grad(v,(.64,'663345'),(.68,'352237'),(.748,'211929')),line(eye-1,.135))
    c=mix(c,'fff9e6',line(np.hypot((a-.089)/.0075,(v-.72)/.015)-1,.27))
    c+=vec(53*g(a-.107,.01)*g(v-.608,.009)+23*g(a-.138,.006)*g(v-.587,.008))
    # raised side wing, three rows of feather edges
    y=(v-.345)*4.88-(a-.263)*1.71
    xx=(a-.25)*7.5
    d=np.hypot(xx*(1+.17*xx),y)
    c=mix(c,hue[0],.73*g(mx(d-.75,0),.54))
    wing=grad(y,(-1,hue[0]),(-.72,hue[1]),(.17,hue[2]),(.8,hue[3]),(1,hue[1]))
    for i in range(3):
        z=y+(.68-i*.49)-.57*(xx-.14)**2
        wing+=vec((27*g(z-.083,.088)-47*g(z,.065))*g(xx,.6))
    c=mix(c,wing,line(d-1,.045))
    c=mix(c,'ae3e26' if red else '10395e',.57*g(x,.045)*g(v-.601,.061))
    c+=vec(g(v-.829,.037)*g(x,.15)*(-10-9*cs(68*x)))
    for i in range(3):
        c+=vec(36*g(x+.081-.032*i,.017)*g(v-.865-.017*i,.015))
    c+=vec((12*cs(12*tau*u)+7*cs(6*tau*u))*ss(.375,.46,a)*g(v-.43,.207))
    return c
def water(u,v):
    x,y=u*2-1,v*2-1
    t=np.arctan2(y,x)
    r=np.hypot(x,y)
    c=grad(r,(0,'abf3e4'),(.43,'80e2da'),(.80,'55c5cb'),(.916,'38a4b6'),(1,'32879c'))
    c+=vec(6*sn(22*y+2*sn(5*x))+3*noise(15*x,y*20))
    for cx,cy in [(-.88,.34),(.86,-.34)]:
        c=mix(c,'186278',g(x-cx,.27)*g(y-cy,.28)*.69)
    for i,(k,wd) in enumerate([(.26,.028),(.55,.023),(.65,.009),(.89,.019)]):
        d=r-k+.021*sn(4*t+i)+.021*sn(3*t-i)
        c=mix(c,'f2fff6',g(d,wd)*ss(.16,.88,cs(t*3+i*2))*.86)
    for px,py,sz in [(-.55,-.236,.081),(-.43,-.32,.03),(.276,.43,.086),(.428,.536,.038),(.54,.04,.031),(-.23,.7,.033),(.11,-.74,.048)]:
        c=mix(c,'ffffff',line((abs((x-px)/sz)**.69+abs((y-py)/sz)**.69)-1,.154))
    return c
def atlas():
    result=np.zeros((1024,1024,4),dtype='f')
    for name,(x,y,w,h) in rects.items():
        S=2
        v,u=np.mgrid[:h*S,:w*S]
        v=np.clip(((v+.5)/S-5)/(h-10),0,1)
        u=np.clip(((u+.5)/S-5)/(w-10),0,1)
        col=paint(name,u,v)
        result[y:y+h,x:x+w,:3]=sat(col.reshape(h,S,w,S,3).mean(axis=(1,3))/255)
    result[:,:,3]=1
    im=bpy.data.images.new('Island',width=1024,height=1024,alpha=False,float_buffer=False)
    im.pixels.foreach_set(result.ravel())
    im.filepath_raw=str(ROOT/'atlas.jpg')
    im.file_format='JPEG'
    im.save(quality=98)
def wood(u,v):
    return grad(u,(0,'753c29'),(.15,'b45e32'),(.35,'e69854'),(.46,'ecaa67'),(.61,'cf8242'),(.86,'974327'),(1,'753c29'))+vec(grain(u,v)+noise(u*8,v*11)*3)
def post(u,v):
    c=wood(u,v)
    c+=vec(-21*g(v-.166,.089)-16*g(v,.026)-25*g(v-.767,.12)+9*g(v-.248,.21))
    c=piping(c,v-.138,.042)
    c=piping(c,v-.191,.009,'ffedae','d79345','8f3c1f')
    c=piping(c,v-.79,.013,'ffd491','ca7434','743120')
    # braided tie
    twist=frac((v-.798)*20+.16*sn(tau*u))
    rope=grad(twist,(0,'9c4c27'),(.29,'e59847'),(.58,'ffcf80'),(.78,'ffe2a0'),(.92,'f2aa55'),(1,'9c4c27'))+vec(roll(u)*.84+sn(u*129+v*67)*6)
    c=mix(c,rope,line(abs(v-.846)-.049,.004))
    c+=vec(-43*g(v-.898,.012)+42*g(v-.939,.011)-36*g(v-.914,.01))
    c=mix(c,gold(u,(v-.921)/.093)+vec(sn(u*8*tau)*4),ss(.917,.924,v))
    return c
def lantern(u,v,k):
    a,b,c,d={'sun':('bc4924','ef8a19','ffcf3d','fff397'),'melon':('a42435','e8402e','ff7550','ffb37d'),
                'mint':('17686a','42a795','87d5ae','cff9c1')}[k]
    t=.98-((v-.50)*2)**2*.93-((u-.5)*2)**2*.265
    col=grad(t,(-.03,a),(.29,b),(.66,c),(1,d))
    rib=repeat(v*16)
    col+=vec(roll(u)*.35+13*g(rib-.1,.118)-35*g(rib+.071,.087)
             +speck(u,v)*.74+7*cs(u*5*tau)-21*g(repeat(u*5),.045))
    col+=vec((g(u-.28,.055)+g(u-.72,.055))*g(v-.58,.26)*17)
    for l in [-.294,.294]:
        col=mix(col,'fff2b5',.86*line(np.hypot(u-l-.5,v-.462)-.022,.008))
        col=mix(col,'ffffe0',.78*line(np.hypot(u-l-.5,v-.552)-.012,.005))
    col=daisy(col,(u-.5)*4.57,(v-.507)*4.25)
    col=piping(col,v-.134,.023)
    col=piping(col,v-.878,.02)
    col=mix(col,gold(u,(v-.021)/.083),ss(.115,.095,v))
    return col
def rope(u,v):
    t=frac(v*11-u*2)
    return grad(t,(0,'ae5e31'),(.26,'d9924a'),(.55,'ffd282'),(.8,'ffe7aa'),(.94,'f6c77c'),(1,'ae5e31'))+vec(roll(u)+speck(u,v)-16*cs(tau*v))
def sling(u,v):
    a,b=abs(u-.5)*2,abs(v-.5)*2
    c=mix('229ec2','ffedc9',ss(-.01,.01,-sn(9*pi*u)))
    c+=vec(-28*a**4-18*b**3+12*cs(6.4*v-3.2)+12*sn(5.5*u)+weave(u*195,v*113)+
        ((sn(37*v+2*u)+.66*cs(62*v-2*u)+.33*sn(112*v))*14-6)*a**2-25*g(a-.979,.021))
    # selvedges and thin double stripes
    stripe=abs(repeat(u*4.5-.25))
    c=mix(c,'c6f4e7',.77*g(stripe-.21,.0065))
    c=mix(c,'087493',.83*g(stripe-.238,.01))
    c=mix(c,'f3b349',.96*g(stripe-.285,.009))
    c+=vec(-31*g(b-.831,.032)+27*g(b-.87,.019)+18*g(b-.936,.025)-31*g(b-.995,.022))
    c=mix(c,'ffffd9',.94*line(abs(b-.906)-.011,.008)*line(abs(repeat(u*81))-.305,.074))
    c+=vec(-53*g(a-.93,.016)*g(repeat(v*3.55-.26),.064))
    c=mix(c,'753830',.49*g(mx(abs(u-.214)-.086,0),.043)*g(mx(abs(v-.5)-.126,0),.084))
    return c
def pillow(u,v):
    x,y=(u-.5)*2,(v-.5)*2
    t=(abs(x)**4+abs(y)**4)**.25
    c=grad(t,(0,'ff7851'),(.61,'ff6041'),(.85,'dc3a26'),(.96,'a92c29'),(1.06,'ffab61'))
    c+=vec((sn(21*x+10*y)*7+sn(31*y)*5)*t**2+13*y+weave(116*u,92*v))
    c=piping(c,t-.966,.023)
    c=mix(c,'fff4be',line(abs(t-.788)-.019,.011)*ss(-.25,.2,cs(np.arctan2(x,y)*43)))
    return daisy(c,x*2.38,y*2.02)
def planter(u,v,end):
    # inlaid panel with softened corners and dark endgrain
    aspect=2.3 if end else 8.9
    d=(abs(u-.5)-(.432 if end else .478))*aspect
    e=abs(v-.48)-.31
    s=np.hypot(mx(d+.071,0),mx(e+.071,0))+mn(mx(d,e)+.071,0)-.071
    c=grad(v,(0,'6d3324'),(.046,'bb692e'),(.16,'d98743'),(.7,'ec9944'),(.815,'c27237'),(.922,'ffbe68'),(.97,'ffda8f'),(1,'ecac58'))
    c+=vec(grain(v,aspect*u*.48)*.72)
    c=mix(c,grad(v,(.13,'a7562d'),(.375,'bf6531'),(.68,'aa552e'),(.79,'71301e'))+vec(grain(v*.83,u*aspect*.57)*.8-21*g(d,.053)),line(s,.009))
    c+=vec(-47*g(s+.009,.019)+42*g(s-.025,.014)+11*g(s-.049,.014))
    c+=vec(-16*g(v-.81,.016)+19*g(v-.944,.016))
    if end:return daisy(c,(u-.5)*6.25,(v-.468)*3.5)
    return spray(c,(u-.5)*20.5,(v-.455)*3.27)
def edge(u,v):
    c=grad(v,(0,'954927'),(.08,'cd7736'),(.15,'ffd077'),(.36,'ffde93'),(.51,'f5b960'),(.76,'dc8746'),(.84,'9e4a29'),(1,'65301e'))
    return c+vec(grain(v*.57,u*6)*.72+noise(10*u,v*3)*4)
def soil(u,v):
    c=grad(v,(0,'48241b'),(.47,'643524'),(1,'522a23'))+vec(10*noise(u*47,v*9)+17*noise(124*u,28*v)+speck(u,v))
    c+=vec(-29*g(repeat(8*u-.5-.16*np.sign(v-.5)),.334)*g(repeat(2*v-.5),.46))
    c+=vec(17*g(abs(v-.5)-.4,.056))
    return c
def bloom(u,v,i):
    x,y=(u-.5)*2,(v-.5)*2
    r=np.hypot(x,y)
    t=repeat(np.arctan2(y,x)*6/tau-.5)
    a,b,c,d,e=[
        ('9d2c2e','db2728','ff583a','ff9973','ffd585'),
        ('b34b12','f8800c','ffb913','ffe83b','fff991'),
        ('c77a53','f8c69b','fff0d3','fffcf7','ffffff'),
        ('aa2b4b','e24a6e','ff759b','ffafba','ffebca')][i]
    dist=np.hypot((r-.651)/.4,t*r/.319)
    col=grad(r,(0,a),(.247,a),(.359,b),(.57,c),(.826,d),(.916,d),(1,b))
    col+=vec(-51*g(abs(t)-.5,.067)*ss(.18,.58,r)+
        13*g(abs(t)-.333,.08)*g(r-.55,.31)+13*g(t+.16,.106)*g(r-.66,.25)
        -13*g(t,.048)*g(r-.52,.166)+speck(u,v)+7*y)
    col=mix(col,e,g(dist-.714,.061)*ss(.5,.81,r)*.84)
    col=mix(col,'9d3920',g(r-.302,.054)*.79)
    col+=vec(-14*g(r-.835,.05)+10*g(r-.72,.035))
    ball=grad(r,(0,'ffcf22'),(.154,'ffaf0e'),(.244,'f7840a'),(.295,'bf4814'))
    ball+=vec(80*g(x+.088,.061)*g(y-.096,.054)+51*y+5*noise(x*42,y*42))
    ball+=vec(43*g(r-.199,.019)*g(repeat(np.arctan2(y,x)*10/tau),.132))
    col=mix(col,ball,line(r-.29,.022))
    return col
def leaf(u,v):
    t=abs(u-.5)*2
    col=grad(v,(0,'174125'),(.23,'32602b'),(.52,'649322'),(.8,'9cc92a'),(1,'d6eb55'))
    col+=vec(27*sn(tau*u)-36*t**3+speck(u,v)+9*cs((v-.26*t)*tau*4)*g(t-.4,.34))
    col+=vec(42*g(t,.053)+16*g(t-.89,.061)-18*g(u-.575,.056))
    return col
def canopy(u,v,k):
    x=u-.5
    a=abs(x)
    red=k=='coral'
    under=k=='lining'
    c=grad(v,(0,'8e422a'),(.115,'bc6e37'),(.15,'e7b46d'),(.27,'e24731' if red else 'edd4ad'),
        (.498,'fc5b40' if red else 'fff2cd'),(.733,'fe7352' if red else 'fff7de'),
        (.895,'ff7e57' if red else 'fff1c3'),(1,'ac3425' if red else 'd49358'))
    c+=vec(weave(152*u,195*v)*.64+noise(20*u,3*v)*5-31*g(a-.5,.058)
        +11*g(x+.346,.055)+8*cs(6*x)+4*sn(6*v+3*u)+5*cs(27*u+4*v))
    c+=vec(-28*g(a-.49,.012)+24*g(a-.47,.011))
    c+=vec(12*g(a-.449,.009)*ss(.99,.827,v)*ss(.214,.36,v))
    if under:
        c=mix(c,'8f462a',.306+g(a-.5,.082)*.37+.33*g(v-1,.27))
        c=mix(c,wood(u,v),ss(.449,.49,a))
        c+=vec(-16*g(v-.217,.041)+14*g(a-.451,.012))
        return c
    c=piping(c,v-.103,.081)
    c=piping(c,v-.187,.013,'fff2bc','ffbf34','95442b')
    c=mix(c,'ffe6af' if red else 'd08036',.92*line(abs(v-.243)-.006,.0036)*line(abs(repeat(18*u))-.33,.062))
    c=mix(c,'ffcc80' if red else 'e6a755',.64*line(abs(v-.227)-.004,.0036))
    c+=vec(9*sn(24*u+v*3)*g(v-.284,.13))
    taper=1+(v-.425)*1.72
    px=(u-.5)*3.32/taper;py=(v-.428)*7.01
    if red:
        c=daisy(c,px,py)
    else:
        c=mix(c,'8f792a',line(abs(px-.04*py)-.048,.018)*line(abs(py+.24)-.65,.035))
        for i in [-1,1]:
            c=blade(c,px*i-.473,py+.22,.592,.563,.231)
        c=blade(c,px-.03,py-.532,1.45,.489,.235)
    return c
def chair(u,v,k):
    a=abs(u-.5)
    if k=='slats':
        slat=frac(v*12)
        c=grad(slat,(0,'542419'),(.063,'853d22'),(.126,'be7038'),(.78,'d98c48'),(.902,'ffbe6d'),(.97,'9c4625'),(1,'6a3219'))
        c+=vec(grain(v*3,u*1.3)*.84-45*g(a-.5,.106)-33*g(v-.493,.126)-32*ss(.5,.18,v))
        return c
    blue=k=='lagoon'
    c=grad(v,(0,'1c4666' if blue else 'a04415'),(.099,'46c2d2' if blue else 'ffdf55'),(.318,'269fb6' if blue else 'ffbd26'),
           (.543,'146b88' if blue else 'dc7114'),(.675,'2091a8' if blue else 'ef9c18'),
           (.94,'41bacb' if blue else 'ffdb42'),(1,'176488' if blue else 'eb811b'))
    c+=vec(weave(93*u,172*v)+sn(33*u+sn(5*v))*5+12*cs(tau*(.5-u))-19*a-25*g(a-.5,.061)
               -18*g(v-.55,.021)+8*g(v-.513,.021)-22*g(v-.976,.012)+21*g(v-.947,.023))
    c=piping(c,a-.436,.015,'d0f5e8' if blue else 'fff3af','8ddedb' if blue else 'ffdd62','136178' if blue else 'b45517')
    c=mix(c,'fff4c6',.91*line(abs(a-.393)-.006,.006)*line(abs(repeat(v*49))-.3,.083))
    c+=vec(10*g(a-.36,.013)+12*g(a-.34,.065))
    c=mix(c,'fcf1bd',.81*line(abs(v-.074)-.005,.004)*ss(.394,.362,a)*line(abs(repeat(u*26))-.28,.08))
    return c
def grit(u,v,ratio=1):
    t=0
    for s,weight in [(27,.86),(52,.65)]:
        x,y=s*u*ratio,s*v
        a,b=np.floor(x),np.floor(y)
        px=frac(x)-.5-.21*rand2(a,b)
        py=frac(y)-.5-.29*rand2(a-12,b)
        seed=rand2(b,a)
        r=.128+seed*.032
        d=np.hypot(px,py)
        t+=weight*(29*g(d,.173)*seed+(-32*g(d,r)+44*g(np.hypot(px,py+.153),r))*ss(.19,.87,seed))
    return t+noise(9*u,6*v)*4+noise(31*u,23*v)*6+noise(103*u,81*v)*12+speck(u,v)*.94
def recess(c,x,y,door=False):
    d=mx(np.hypot(x,mx(y,0))-1,-y-1.12)
    c+=vec(41*g(d-.146,.076)-36*g(d-.024,.059))
    shade=grad(y,(-1.1,'f9cf7a'),(-.91,'d29954'),(-.45,'bd7136'),(.26,'9e5225'),(1,'70372a'))+vec(-24*g(d-.03,.26))
    if door:
        c+=vec(31*g(d-.284,.057)-36*g(d-.362,.047)+18*g(d-.223,.087))
        c=mix(c,'ad642c',g(d-.2,.125)*ss(-.23,.14,y)*g(repeat(np.arctan2(x,y)*3.14),.049))
        shade=grad(y,(-1.1,'6d3020'),(-.59,'ad5124'),(.117,'c27933'),(.81,'a6582b'),(1,'692920'))+vec(grain(x*.49,y*.56)-46*g(d,.144))
        shade+=vec(-27*g(repeat(x*2.56),.041)+22*g(repeat(x*2.56-.08),.037))
        shade+=vec(-31*g(x,.035)+13*g(x-.059,.022))
        knob=np.hypot(abs(x)-.214,y+.416)
        shade=mix(shade,'612514',.84*g(knob,.152))
        shade=mix(shade,gold(x,(y+.513)*4.74),line(knob-.113,.03))
    return mix(c,shade,line(d,.043))
def sandcastle(k,u,v):
    if k=='keep':
        c=grad(v,(0,'ac6432'),(.034,'d88b49'),(.17,'ebac61'),(.378,'f1b967'),(.459,'c7813c'),(.478,'a05227'),(.505,'e49c4e'),(.553,'ffce70'),(.57,'ffe199'),(.587,'eea347'),(.62,'ffc963'),(.846,'ffe78d'),(.946,'ffcf66'),(1,'bd7537'))
        c+=vec(roll(u)+grit(u,v)+ss(.553,.591,v)*(7*cs(u*6*tau)+sn(12*u*tau)*4))
        c+=vec(-22*g(v-.236,.018)*ss(.44,.59,abs(u-.5)))
        c=recess(c,(u-.5)*12.7,(v-.256)*11.8)
        c+=vec(26*g(v-.612,.005)+12*ss(.832,.781,v)*g(repeat(u*6),.044))
        return c
    if k=='tower':
        c=grad(v,(0,'b97137'),(.03,'d99144'),(.14,'e3a453'),(.36,'f5bd67'),(.49,'f8bd63'),(.55,'c17c3f'),(.584,'a25b32'),(.607,'d89149'),(.648,'ffbb5b'),(.774,'ffda82'),(.808,'ffe397'),(.884,'ffdf88'),(.905,'d28841'),(.932,'da9049'),(.982,'ffde85'),(1,'f8ca73'))
        c+=vec(roll(u)+grit(u,v,1.19))
        c+=vec((23*g(v-.798,.014)+27*g(v-.639,.007)-11*g(v-.686,.012)))
        c+=vec((-39*g(u-.335,.064)+24*g(u-.247,.018))*ss(.695,.823,v)*ss(.974,.891,v))
        return c
    if k=='sand':
        c=grad(v,(0,'b46b37'),(.091,'d78b45'),(.245,'efb264'),(.297,'ffda88'),(.363,'f9bc61'),(.43,'d78c4b'),(.515,'b87339'),(.634,'ce8142'),(.831,'eab059'),(.878,'edab4b'),(.896,'b86d2b'),(.923,'fed075'),(.983,'ffdb81'),(1,'eeb666'))
        c+=vec(grit(u,v,1.84)+9*sn(u*tau))
        return c
    if k=='deck':
        r=np.hypot((u-.5)/.86,v-.542)
        return grad(r,(0,'9b5830'),(.242,'9c5129'),(.302,'de9f4d'),(.38,'ffce70'),(.48,'ffdc83'))+vec(grit(u,v)*1.14-49*g(mx(np.hypot(abs(u-.5)/.86-.49,abs(v-.5)-.381)-.174,0),.049))
    if k=='gate':
        c=grad(v,(0,'93552d'),(.19,'bf713b'),(.694,'e29442'),(.771,'e19a4c'),(.815,'b26a2a'),(.856,'fcbd5d'),(.96,'ffd778'),(1,'ffdf83'))
        c+=vec(-35*g(abs(u-.5)-.5,.14)+grit(u,v,1.6))
        return recess(c,(u-.5)*5.7,(v-.298)*4.26,True)
    if k=='pail':
        c=grad(v,(0,'114664'),(.07,'146e91'),(.42,'24accc'),(.51,'2486a6'),(.56,'15506e'),(.592,'2c96b5'),(.658,'60e1f1'),(.692,'aefffc'),(.73,'2ca1bc'),(.767,'146689'),(.89,'164569'),(1,'297596'))
        c+=vec(roll(u)+speck(u,v)*.76+31*g(u-.246,.029)*g(v-.333,.221))
        ropeH=.204+.31*((u-.5)*2)**2
        c=mix(c,'063750',.566*g(v-ropeH+.019,.041))
        c=mix(c,gold(u,(v-ropeH)*12+.5)+vec(sn(99*u)*7),line(abs(v-ropeH)-.04,.009))
        c=daisy(c,(u-.5)*5.96,(v-.251)*6.54)
        return c
    if k=='shell':
        r=np.hypot(u-.5,v*.5)
        c=grad(v,(0,'c57951'),(.165,'ffe7c4'),(.462,'fce7ce'),(.841,'fff9eb'),(1,'ffd6ae'))
        f=repeat(np.arctan2(u-.5,v+.18)*3.483)
        return c+vec(-37*g(v-.95,.051)+22*cs(f*tau)-44*g(abs(f)-.47,.094)+speck(u,v))
    if k=='flag':
        c=grad(v,(0,'ac281b'),(.091,'de3527'),(.62,'ff5d36'),(.889,'ff7748'),(1,'ffa754'))
        c+=vec(sn(u*9)*18-33*g(u,.077)+weave(u*74,v*63))
        c=piping(c,abs(v-.5)-.411,.022)
        c=daisy(c,(u-.401)*5.99,(v-.499)*3.82)
        return c
    raise KeyError(k)

# Atlas dispatch
def paint(k,u,v):
    if k=='bath':return bath(u,v)
    if k=='water':return water(u,v)
    if k in ['robin','bluebird']:return bird(u,v,k=='robin')
    if k=='post':return post(u,v)
    if k=='timber':return wood(u,v)
    if k in ['sun','melon','mint']:return lantern(u,v,k)
    if k=='pillow':return pillow(u,v)
    if k=='sling':return sling(u,v)
    if k=='rope':return rope(u,v)
    if k in ['box','end']:return planter(u,v,k=='end')
    if k=='edging':return edge(u,v)
    if k=='soil':return soil(u,v)
    if k=='leaf':return leaf(u,v)
    if k.startswith('bloom'):return bloom(u,v,int(k[-1]))
    if k in ['coral','milk','lining']:return canopy(u,v,k)
    if k in ['lemon','lagoon','slats']:return chair(u,v,k)
    return sandcastle(k,u,v)
