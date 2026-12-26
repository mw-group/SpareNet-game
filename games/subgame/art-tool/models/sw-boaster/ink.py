"""Project the painted studies into the UV charts. Values are in paper-space (sRGB)."""
import sys,json
sys.path.insert(0,'refs')
from carve import *
from PIL import Image,ImageDraw
def pack(rects):
    # Keep the approved UV addresses including the JPEG block boundaries.
    layout=json.load(open('atlas.json'))
    assert set(layout)==set(rects)
    mask=np.zeros((1024,1024),bool)
    for x,y,w,h,turn in layout.values():
        if turn:w,h=h,w
        box=mask[y-5:y+h+5,x-5:x+w+5]
        assert box.shape==(h+10,w+10) and not box.any()
        box[:]=True
    return layout
def load(path):
    return np.array(Image.open(path+'.png').convert('L'),float)
coat,concept,study,swatches,curls=map(load,['coat','concept','studies','swatches','curls'])
def sample(src,u,v):
    u=np.clip(u,0,src.shape[1]-1.01);v=np.clip(v,0,src.shape[0]-1.01)
    a=u.astype(int);b=v.astype(int)
    return mix(mix(src[b,a],src[b,a+1],u-a),mix(src[b+1,a],src[b+1,a+1],u-a),v-b)
def portrait(x,y):
    a=x-250;b=y-200
    return sample(concept,1533+.95106*a+.30902*b,264-.30902*a+.95106*b)
def soft(a):
    t=np.clip(a,0,1)
    return t*t*(3-2*t)
def spot(x,w):
    return soft(1-abs(x)/w)
def hair(tag,x,y,brush):
    # Height and distance from the nape are shared by all three charts.
    H=[1819,1809,1789,1762,1742,1721,1705,1687,1670,1658,1651,1639,1619,1594,1583]
    rows=[19,32,65,106,139,174,200,228,253,273,282,300,334,374,401]
    if tag=='occiput':
        u=(x-.5)*8
        z=np.interp(y*382+19,rows,H)
    else:
        u=(1 if tag.endswith('L') else -1)*(4+1.55*(1-x))
        z=1809-y*215
    a=np.abs(u)
    # The first wash runs ear to ear. A second one turns obliquely
    # at each temple and fades into the first at a natural parting.
    px=888+249*u+10*np.sin(.058*z+u*3)
    py=25+(1819-z)*4.32-37*soft((a-1.1)/1.5)+12*np.sin(3*u)
    back=sample(curls,px,py)
    back*=.96+.07*soft((z-1675)/78)
    tu=493+(a-4.1)*296+41*np.sin(.053*z)+50*np.sign(u)
    tv=320+(1760-z)*6.15+42*(a-4.18)+25*np.sin(4*u)
    tv+=60*spot(a-4.05,.82)
    sides=sample(curls,np.where(u<0,1769-tu,tu),tv)
    # Keep a few stray brush ends over the temples. Their lighter tips
    # follow the raised silhouette, with the darker root against the ear.
    light=spot(z-1774+11*np.sin(u*5),19)*spot(a-4,.83)
    sides+=light*spot(sides-167,85)*(58+22*brush)
    cross=soft((a-2.76+.12*np.sin(.11*z))/.78)
    tone=mix(back,sides,cross)
    # The portrait has a much higher lick of hair over the left brow.
    # Turn that ink back over the temple instead of cutting it off at the seam.
    sweep=5.55-u
    strand=1797-12*sweep-7*np.sin(sweep*3.2)+brush*2.7
    along=691+374*sweep
    down=434+(strand-z)*5.38-34*np.sin(6*sweep)+18*sweep
    wave=sample(curls,along,down)
    crest=soft((strand-z+4)/10)*soft((1.64-sweep+.094*brush)/.54)*soft((z-1712)/40)
    tone=mix(tone,42+.61*wave+13*brush,crest)
    tone+=spot(z-strand+2,7)*(25+brush*26)*soft((1.5-sweep)*3.)
    # A shorter strand on the other temple, swept the opposite way.
    tuft=spot(u+4.65,.85)*spot(z-1757-13*np.sin(u*3),38)
    tone=mix(tone,sample(curls,330+395*(u+5.2),439+(1762-z)*5.5),tuft*.8)
    tone=(tone-64)*1.13+39
    tone*=.56+.44*soft((z-1587)/113)
    tone+=brush*8
    tone+=spot(z-1807,39)*(18+8*brush)
    # Blend the crown into the paper white on the old portrait.
    tone=mix(tone,226+18*brush,soft((z-1792+4*brush)/23)*soft(.65+brush*1.2))
    tone=mix(tone,207+25*brush,soft((z-1805)/14))
    # The sideburn sweeps down and forward, narrowing towards the jaw.
    flow=np.interp(z,[1580,1619,1650,1684,1710,1735],[.48,.31,.39,.6,.68,.64])
    streak=(5.55-a)/1.55-flow+.046*np.sin(z*.13)
    small=sample(swatches,421+4.6*(z-1610)+u*61,np.clip(146+247*streak,8,288))
    fibre=28+small*.31+brush*8
    fibre-=spot(streak+.118,.068)*13
    fibre+=spot(streak+.048,.085)*16
    fibre+=spot(streak-.045,.04)*12
    skin=76+brush*11+17*spot(z-1648,40)
    burn=mix(fibre,skin,soft((streak-.04+brush*.026)*3.3))
    burn*=1-.47*soft((streak-.31)*4)
    val=mix(tone,burn,soft((a-3.39)*1.8)*soft((1729-z+4*brush)/49))
    if tag!='occiput':
        # Match the actual margin of the face study, including the
        # uneven sideburn and reflected light below the cheek.
        vv=np.interp(z,H[::-1],rows[::-1])
        ww=np.interp(vv,[19,32,65,135,216,280,335,374,401],[47,78,99,112,115,111,98,63,41])
        a0=ww*.897
        skin=portrait(261+np.sign(u)*a0,vv)*1.12-16
        skin=mix(skin,44+brush*14,soft((a0/248-.397)*19)*soft((vv-100)/48))
        shade=soft((1776-z)/28)*soft((z-1715)/24)*soft((.59-x)*2.8)
        val=mix(val,np.minimum(val,87+brush*12),shade*.57)
        val=mix(skin,val,soft((x+.01)*4.6)*soft((z-1594)/18)*soft((1810-z)/9))
    return val
def texture(tag,w,h):
    y,x=np.indices((h*2,w*2),float)
    x=(x+.5)/(w*2);y=(y+.5)/(h*2)
    seed=sum(ord(x) for x in tag)
    rng=np.random.default_rng(seed)
    def wash(w,h,x,y):
        return sample(rng.normal(0,1,(h+2,w+2)),(x%1)*w,(y%1)*h)
    n=wash(20,8,x+.18*y,y);n2=wash(47,21,x+.21*y,y)
    fib=wash(110,34,x+.25*y,y)
    brush=n*.55+n2*.35+fib*.25
    dry=soft(.73+1.2*brush+.4*n2)
    def rim(v,amt=1):
        return mix(v,249,soft(amt+brush*.64)*dry)
    # Dry chalk on the high edge of a fold. Use short dabs in millimetres.
    # Radial drift of the bristles breaks the stroke across its width.
    def chalk(val,across,along,marks,width=21):
        shape=0.
        for mid,length,offset,rake in marks:
            f=(along-mid)/(length*.68)
            w=(across-offset-rake*f+1.9*n2+2.2*brush)/(width*.53)
            tip=soft(1.45*(1-np.hypot(f,w)+.18*fib+.06*n))
            shape=np.maximum(shape,tip)
        # A scumble of pale grey with a few paper lights on its very edge.
        tooth=soft(.42+.56*brush+.35*fib+.14*n2)
        strength=shape*(.24+.76*tooth)
        return mix(val,242,strength)
    # Woven washes go across the body of the folds and along the grain.
    def cloth(U,V,light=True):
        def fold(q):return 1-np.abs((q%2.)-1)
        A=sample(swatches,8+1750*fold(U/1750),(306 if light else 601)+268*fold(V/268))
        return A-(170 if light else 83)
    def line(a,b,r):
        p,q=a;u,v=b
        t=np.clip(((x-p)*(u-p)+(y-q)*(v-q))/((u-p)**2+(v-q)**2),0,1)
        return soft((r-np.hypot(x-mix(p,u,t),y-mix(q,v,t)))*480)
    def cord(val,pts):
        for a,b in zip(pts,pts[1:]):
            val=mix(val,21,line(a,b,.0085))
            val=mix(val,211,line(a,b,.0032))
        return val
    if tag=='mask':
        u=x*248+137;v=y*390+14
        val=portrait(u,v)
        val=val*1.12-16
        sideburn=soft((abs(x-.5)-.402)*14)*soft((y-.29)*9)*soft((.90-y)*18)
        val=mix(val,42+15*brush,sideburn)
        # narrower flecks in the sweep behind each cheek
        val=mix(val,48+12*n+12*n2,soft((abs(x-.5)-.391+brush*.014)*19)*soft((y-.216)*9)*soft((.881-y)*14))
        val=rim(val,1.4-y*14-abs(x-.38)*2)
    elif tag in ('occiput','templeR','templeL'):
        val=hair(tag,x,y,brush)
    elif tag=='pate':val=rim(185+12*brush,1.35-2*y)
    elif tag=='jaw':val=58+21*brush+56*spot(x-.5,.31)*(1-y)
    elif tag.startswith('ear') and 'end' not in tag:
        val=portrait(139-np.minimum(1,x/.47)*(42+9*np.sin(pi*y)),201+106*y)
        val=mix(val,116+brush*24+30*np.cos(y*4),soft((x-.46)*14))
        val=rim(val,1.35-abs(x-.49)*16-y*.85)
    elif tag=='neck':
        val=sample(concept,1550+95*(x-.5),442+105*y)*.89
        val=val*(.53+.47*np.sin(x*pi))*(.55+.6*y)
        val=rim(val,1.24-20*abs(x-.22))
        val=mix(val,77+brush*17,soft((y-.79)*5))
    elif tag in ['backcoat','lapels']:
        front=tag=='lapels'
        v=45+734*y
        widths=np.interp(v,[45,100,142,205,260,363,482,587,730,790],[68,130,249,207,239,214,181,182,221,224] if front else [90,135,244,234,229,207,177,178,220,221])
        u=(318 if front else 918)+(x-.5)*2*widths
        val=sample(coat,u,v)*(1.115-.23*y)-6
        val*=1-.31*soft((abs(x-.5)-.365)*8)
        # Leave the shirt, waistcoat and the attachments on the front untouched.
        wings=soft((abs(x-.5)-.235)*15) if front else 1.
        face=mix(val,np.minimum(val,174)+.32*cloth(x*389+200*y,y*718)+brush*6,wings)
        face=chalk(face,(y-.136)*600,x*474,[(36,89,0,5),(112,43,-4,7),(347,64,5,-4),(436,91,-2,-3)],25)
        face=chalk(face,(.5-abs(x-.5))*466,y*610,[(57,52,4,-6),(123,51,7,-2),(220,62,8,7),(367,40,7,-5)])
        if front:
            val=rim(val,1.45-abs(y-.143)*28-4*(.5-abs(x-.5)))
            val=rim(val,(abs(x-.5)-.448)*22-.55*y)
            val=mix(val,face,wings)
        else:val=face
        if front:
            val=mix(val,78+24*brush,soft((.124-np.abs(x-.5)-y*.66)*99))
            for u0,v0,wx,hy in [(.247,.31,.098,.15),(.61,.7,.14,.10),(.319,.713,.084,.096),(.71,.41,.067,.17),(.76,.475,.115,.07)]:
                val*=1-.46*spot(x-u0,wx)*spot(y-v0,hy)
            val=cord(val,[(.36,.32),(.38,.41),(.319,.538),(.324,.594)])
            val=cord(val,[(.64,.29),(.673,.46),(.63,.604),(.606,.684)])
            val=cord(val,[(.66,.31),(.571,.441),(.46,.43),(.358,.37)])
            val=cord(val,[(.312,.544),(.184,.774)])
            val=cord(val,[(.622,.457),(.813,.48),(.867,.443)])
            val=cord(val,[(.409,.655),(.437,.759),(.492,.82)])
            for a,b,r in [(.36,.32,.012),(.64,.29,.015),(.4,.615,.009),(.18,.55,.018),(.79,.56,.016)]:
                R=np.hypot(x-a,(y-b)*1.3)
                val=mix(val,24,soft((r*1.6-R)*400))
                val=mix(val,225-140*(y-b)/r,soft((r-R)*400))
    elif tag.startswith('revere'):
        val=np.minimum(180,sample(coat,425+x*(96-66*y),131+289*y)+6)
        val+=.33*cloth(889+141*x,199*y)+6*brush
        val=chalk(val,y*179,x*105,[(18,36,1,3),(83,37,6,5),(71,52,41,4)],17)
        val-=86*spot(y-.193,.041)
        val*=1-.42*y
    elif tag.startswith('cord'):
        val=28+168*spot(x-.44,.34)+47*spot(x-.25,.15)+brush*15
        val+=24*np.sin((x+y*5)*5)
        if tag=='cord6':val=40+141*spot(abs(x-.5)-.32,.15)
    elif tag.startswith('vent'):
        phase=1 if tag=='ventL' else -1
        val=sample(coat,731+154*x,421+y*349)
        val=np.minimum(val,179)*(.93-.31*x)+13*np.cos(x*17+y*2)
        val+=.38*cloth(750*y+135*x+phase*179,360*x+45*y)+7*brush
        val+=28*spot(x-.40,.177)*spot(y-.49,.22)
        val-=29*spot(x-.65,.11)*spot(y-.65,.37)
        val=chalk(val,x*325,y*510,[(46,59,8,5),(155,88,8,-6),(243,54,5,6),(331,40,7,-1)])
        val=chalk(val,(x-.4)*325,y*510,[(183,65,-2,6),(254,41,3,3)])
    elif tag=='collar':
        val=sample(coat,794+x*233,34+81*y)*.88+8-24*y+brush*9
        val=chalk(val,y*62,x*547,[(24,64,5,6),(150,55,1,-4),(340,85,6,3),(462,46,4,4),(521,58,5,-2)])
    elif tag.startswith('sleeve'):
        left=tag.endswith('L')
        a=2*x%1
        c=np.interp(y,[0,.19,.42,.64,.81,1],[1400,1368,1355,1352,1357,1350])
        u=np.where(x>.5,c,c+261)+(a-.5)*np.interp(y,[0,.08,.33,.46,.65,.8,1],[54,112,124,121,112,129,149])
        val=sample(coat,u,59+y*651)
        val=(np.minimum(val,192)*.88+14)*(.58+.51*np.sin(x*pi))
        # Blend across the joins of the front and back studies.
        val=mix(val,147+16*brush-42*spot(y-.54,.205),soft((.045-abs(x-.5))/.047))
        scour=cloth(1030*y+230*x+(439 if left else 0),370*x+83*y+131*left)
        val+=.45*scour+10*brush
        val+=spot(x-.46,.112)*(16+7*brush)*spot(y-.26,.26)
        val+=15*spot(y-.08,.14)*spot(x-.56,.24)
        val-=22*spot(y-.545-.053*np.cos(x*7),.04)*spot(x-.55,.4)
        val*=1-.21*soft((y-.935)*17)
        # Light rolls round the acromion and reappears at two sleeve folds.
        xx=np.interp(y,[0,.1,.30,.61,.89,.98],[.58,.54,.49,.49,.43,.39])
        d=(x-xx)*np.interp(y,[0,.32,.72,1],[405,310,297,425])
        marks=[(22,75,2,-6),(95,49,-7,4),(142,32,-7,-1),(196,59,3,7),
               (265,38,-4,6),(349,53,1,7),(415,35,2,-4),(455,21,3,3)]
        if left:marks=[(13,59,1,-9),(65,54,1,1),(141,58,-2,5),(209,22,4,3),
                     (279,51,2,7),(339,20,-6,3),(398,53,4,-4),(451,23,2,4)]
        val=chalk(val,d,y*490,marks,24)
        edge=(x-np.interp(y,[0,.16,.49,.69,.9,1],[.49,.50,.50,.48,.423,.412]))*360
        drylight=soft(.74+.83*n2+.57*fib)*soft((11-abs(edge+brush*2.7))/5)
        exposed=soft(spot(y-.14,.113)+spot(y-.34,.073)+spot(y-.586,.053)+spot(y-.789,.118))
        val=mix(val,241,drylight*exposed*.62)
        val=chalk(val,y*490,x*395,[(191,62,19,-7),(260,78,30,3)],23)
    elif tag.startswith('trouser'):
        left=tag.endswith('L')
        # The upper seam of the thigh crosses UV zero. Paint a continuous
        # front panel centred just to the outside of the kneecap.
        U=(x+.195)%1
        f=2*U%1
        v=162+748*y
        ctr=np.interp(v,[160,320,500,795],[155,160,160,158])
        width=np.interp(v,[160,320,500,795],[110,111,90,81])
        val=sample(study,np.where(U>.5,ctr+396,ctr)+(f-.5)*width,v)
        val=np.minimum(val,114)*.93-3
        val=mix(val,48+10*brush,soft((.102-y)*23))
        val*=.67+.44*soft((np.cos((x-.025)*2*pi)+.85)*.66)
        val+=5*brush
        # Soft rubbed wool on exposed areas. Irregular caps turn around
        # the knee and carry round to the seat on the underside.
        d=(x-.042+.5)%1-.5
        dust=cloth(1540*y+174*left+164*d,412*d+97*left-67*y,False)
        scuff=cloth(570*y+200*d+670*left,68+351*d-45*y,True)
        kr=np.hypot((d+.025*np.sin(31*y))/.245,(y-.49-.034*d)/.119)
        worn=soft((1.04-kr+.10*brush+.0024*dust)*1.61)
        val+=dust*.39+brush*4
        val=mix(val,127+.58*scuff+.57*dust+19*brush+val*.14,worn*.87)
        val+=spot(y-.45-d*.11,.055)*spot(d-.04,.2)*20
        val-=spot(y-.58+.13*d,.025)*spot(d,.3)*20
        val-=spot(y-.612-.12*d,.037)*spot(d-.22,.16)*14
        backwear=soft((1.1-np.hypot((x-.428)/.249,(y-.098)/.138)+.12*brush)*1.36)
        val+=backwear*(67+.61*scuff+.43*dust)
        # The side plane of the seat and cuff are also threadbare.
        val+=spot(x-.237,.17)*spot(y-.122,.111)*(35+scuff*.41)
        val+=spot(d-.18,.125)*spot(y-.66,.24)*(14+scuff*.31)
        val+=spot(d-.09,.143)*spot(y-.265,.19)*(24+scuff*.55)
        val+=spot(y-.836,.116)*spot(d,.22)*13
        val=np.maximum(val,18+brush*4)
        val+=spot(y-.873,.009)*spot(d,.28)*34
        # The outside of the leg curves from the hip over the crossed calf.
        # Follow the high plane of the thigh and turn to the outside at the knee.
        scale=np.interp(y,[0,.41,.67,.91],[475,395,325,302])
        edge=np.interp(y,[0,.31,.43,.52,.62,.79,.92],[.022,.022,.049,.192,.228,.253,.239])
        df=((x-edge+.5)%1-.5)*scale
        marks=[(116,71,2,6),(236,96,2,-9),(360,57,-6,5),(440,47,0,-5),
               (530,54,3,6),(662,79,-3,1),(723,21,3,-4)]
        if left:marks=[(139,68,-6,3),(251,82,3,-7),(366,43,0,7),
                       (448,47,1,0),(557,51,5,8),(630,23,3,-5),(720,47,-1,-7)]
        rimlight=chalk(val,df,y*824,marks,24)
        val=mix(val,rimlight,.64+.25*soft((y-.37)*6))
        turn=(x-np.interp(y,[0,.37,.49,.59,.68,.87,.93],[.215,.214,.214,.254,.261,.269,.271]))*scale
        fade=spot(y-.22,.132)+spot(y-.481,.09)+spot(y-.626,.076)+spot(y-.819,.088)
        # On the thigh the light mostly catches the top. Pull the lateral
        # accent higher and let it disappear into the wear on the kneecap.
        fade*=.29+.65*soft((y-.48)/.14)
        val=mix(val,241,soft((10-abs(turn+3*brush))/5)*soft(.65+fib+n2*.54)*fade)
        val=mix(val,237,spot(df,13)*soft(.4+.67*fib+.35*n2)*spot(y-.264,.139)*.82)
        # Preserve the original ankle and the inside of the turned cuff.
        skin=sample(study,949+x*74,22+83*(y-.95)/.05)*(.63+.36*np.sin(pi*x))
        skin=np.where(y>.95,skin,21)
        skin=rim(skin,1.18-37*abs(x-.37-.018*np.sin(32*y))-.16*n-.58*spot(y-.635,.105))
        skin=rim(skin,1.07-36*abs(x-.203+.019*np.sin(y*21))-.8*spot(y-.36,.36))
        skin=rim(skin,1.06-40*abs(x-.105-.012*np.sin(y*24))-.49*spot(y-.29,.15))
        skin=rim(skin,.96-29*abs(y-.876)-abs(x-.35)*1.5)
        val=np.where(y>.935,skin,val)
    elif tag.startswith('oxford'):
        t=1-abs(x*2-1)
        v=np.interp(y,[0,.1,.32,.63,.78,1],[534,537,569,611,634,649])
        u=883+t*(230+202*soft((y-.14)*2.3))
        val=sample(study,u,v+184*(tag=='oxfordR'))
        val=np.where(y>.795,42+12*brush,val)
        val*=.76+.24*np.sin(pi*x)
        for i in range(4):
            q=.18+i*.091
            val=mix(val,28,line((.36-.017*i,q-.08),(.60+.014*i,q+.048),.016))
            val=mix(val,53,line((.36-.017*i,q+.048),(.60+.014*i,q-.08),.014))
        val=rim(val,1.15-14*abs(x-.474)-7*abs(y-.57))
    elif tag.startswith(('palm','wrist','fist','index','thumb','knuckle','nail','tip')):
        a=2*x%1
        v=18+80*y if tag.startswith('wrist') else 100+183*y if tag.startswith('palm') else 271+154*y
        u=(a-.5)*(124 if tag.startswith(('palm','fist')) else 69 if tag.startswith('wrist') else 25)
        val=sample(study,np.where(x<.5,976,1253)+u,v)
        val*=.63+.40*np.cos((x-.24)*2*pi)**2
        if tag.startswith('fist'):
            val*=1-.52*spot((x*6)%1-.5,.115)*soft(y*8)
        val=rim(val,1.02-23*abs(x-.32))
        val=rim(val,1.05-24*abs(x-.487))
        if tag.startswith("index"):val+=24
    elif tag.startswith(('wood','end')):
        v=125+643*y
        val=sample(study,1440+253*x,v)*.91
        if tag.startswith('end'):val*=.78
        else:
            val*=np.choose((x*4).astype(int),[1,.69,.93,.55])
            val=rim(val,1.22-35*abs(x-.25))
            val=rim(val,1.05-38*abs(x-.75))
            val*=.68+.35*soft(6*y)
    else:
        val=85+brush*16
        black=tag=='pawn'
        metal=tag.startswith(('spoon','bell','thimble','knob','key','label'))
        if tag in ['pawn','bell','thimble','knob','spoon','teacup','handle']:
            val=61+brush*10+79*np.sin(pi*x)**2+33*np.cos(5*pi*x)
            val+=spot(x-.39,.085)*80-spot(x-.72,.12)*39
            if black:val=val*.27+6
            if tag=='teacup':
                val=val*.71+83
                val=np.where(y<.25,val*.33,val)
                val=np.where((y>.22)&(y<.51),238,val)
                val-=spot(y-.82,.025)*42
                for i in range(6):
                    val-=60*spot((((x+i*.012)*7)%1)-.5,.13)*spot(y-.64-.025*sin(i),.075)
            if tag=='handle':val=120+val*.55
            if tag=='spoon':
                val=147+8*brush+87*np.cos(x*12.5)-172*spot(x-.5,.24)*spot(y-.23,.23)+114*spot(x-.69,.12)
            if tag=='thimble':val-=70*spot((x*12)%1-.5,.35)*spot((y*7)%1-.5,.32)
            for yy in {'pawn':[.14,.55,.89],'bell':[.19,.49,.9],'knob':[.69],'thimble':[.15]}.get(tag,[]):
                val=val*(1-spot(y-yy,.066)*.75)+spot(y-yy-.037,.024)*130
            val=rim(val,1.55-abs(x-.366)*29-abs(y-.6)*1.8)
            val=rim(val,1.65-abs(x-.61)*27-abs(y-.73)*5)
        elif tag.startswith('label'):
            val=186+14*brush
            if tag=='label':
                val-=109*spot(np.maximum(abs(x-.5)*2.16,abs(y-.5)*2.71)-.92,.116)
                val+=52*spot(y-.19,.041)
                for i in range(7):
                    a=.22+i*.084
                    val-=101*line((a,.49+.05*sin(i)),(a+.042,.55+.06*cos(i)),.019)
                val-=150*spot(np.hypot(abs(x-.5)-.46,y-.5),.047)
        elif tag.startswith('key'):
            val=169+30*brush+np.cos(x*11)*51
            val-=175*soft((.19-np.hypot(x-.51,(y-.21)*1.9))*32)
        elif tag=='knobInside':val=177+brush*17-68*y+spot(x-.36,.123)*65
        elif tag.endswith('Inside'):val=31+brush*11
        elif tag.endswith('Top'):val=64+brush*14
        elif tag.startswith('sole'):val=30+brush*9
    return np.clip(val+brush*6+rng.normal(0,2,x.shape),8,250)
def protected():
    mask=np.zeros((128,128),bool)
    for k,(x,y,w,h,r) in json.load(open('atlas.json')).items():
        if k.startswith('trouser'):
            mask[(y+int(h*.95))//8:(y+h+7)//8,x//8:(x+w+7)//8]=True
        if k.startswith(('occiput','temple','trouser','sleeve','vent','lapels','backcoat','revere','collar')):continue
        if r:w,h=h,w
        mask[y//8:(y+h+7)//8,x//8:(x+w+7)//8]=True
    return np.repeat(np.repeat(mask,8,0),8,1)
def make():
    a,b=build()
    layout=pack(a.tiles|b.tiles)
    json.dump(layout,open('tmp/layout.json','w'))
    plate=np.full((1024,1024),74.)
    for tag,(x,y,w,h,i) in layout.items():
        tile=texture(tag,w,h).reshape(h,2,w,2).mean((1,3))
        tile=np.pad(tile.T if i else tile,5,mode='edge')
        u,v=tile.shape
        plate[y-5:y-5+u,x-5:x-5+v]=tile
    # Keep the cuff transition and padding pixels that share an 8x8
    # JPEG block with a protected chart from the original bake.
    frozen=np.load('wash.npz')
    plate.flat[frozen['xy']]=frozen['guard']
    rgb=np.stack([plate*1.025,plate,plate*.965],axis=-1)
    Image.fromarray(np.clip(rgb,0,255).astype('uint8')).save('tmp/washi.jpg',quality=98,subsampling=0)
if __name__=='__main__':
    if 'bake' in sys.argv:
        from PIL import ImageFilter
        shade=Image.fromarray(np.load('tmp/occlusion.npy')).resize((1024,1024),Image.Resampling.BILINEAR).filter(ImageFilter.GaussianBlur(1.2))
        # Changing hair volume would otherwise re-shade the portrait, ears and
        # chair. Keep the approved wash on all unrelated JPEG blocks.
        fixed=Image.fromarray(np.load('wash.npz')['occlusion']).resize((1024,1024),Image.Resampling.BILINEAR).filter(ImageFilter.GaussianBlur(1.2))
        shade=np.where(protected(),np.asarray(fixed),np.asarray(shade))
        base=np.array(Image.open('tmp/washi.jpg'),float)
        tone=np.array(shade,dtype=float)[:,:,None]/255
        ink=base*(1.-tone*(1.-.83*soft((base[:,:,1:2]-182)/53)))
        Image.fromarray(ink.astype('uint8')).save('tmp/washi.jpg',quality=98,subsampling=0)
    else:make()
