"""Project the painted studies into the UV charts. Values are in paper-space (sRGB)."""
import sys,json
sys.path.insert(0,'refs')
from carve import *
from PIL import Image,ImageDraw
def pack(rects):
    for frac in [.92,.90,.88,.86,.84,.82,.8]:
        boxes=[(0,0,1024,1024)]
        layout={}
        for name,(w,h) in sorted(rects.items(),key=lambda it:-max(it[1])):
            if name not in ['mask','lapels']: w,h=round(w*frac),round(h*frac)
            sizes=[(w+10,h+10),(h+10,w+10)]
            cand=[(min(a-c,b-d),max(a-c,b-d),i,x,y,c,d) for x,y,a,b in boxes for i,(c,d) in enumerate(sizes) if a>=c and b>=d]
            if not cand:break
            _,_,i,x,y,c,d=min(cand)
            layout[name]=(x+5,y+5,w,h,i)
            new=[]
            for u,v,a,b in boxes:
                if x+c<=u or y+d<=v or x>=u+a or y>=v+b:new.append((u,v,a,b));continue
                if u<x:new.append((u,v,x-u,b))
                if u+a>x+c:new.append((x+c,v,u+a-x-c,b))
                if v<y:new.append((u,v,a,y-v))
                if v+b>y+d:new.append((u,y+d,a,v+b-y-d))
            boxes=[r for r in new if not any(r!=q and r[0]>=q[0] and r[1]>=q[1] and r[0]+r[2]<=q[0]+q[2] and r[1]+r[3]<=q[1]+q[3] for q in new)]
        if len(layout)==len(rects):
            print('atlas',frac,sum(w*h for x,y,w,h,i in layout.values())/1024**2)
            return layout
    raise RuntimeError('full')
def load(path):
    return np.array(Image.open(path+'.png').convert('L'),float)
coat,concept,study=map(load,['coat','concept','studies'])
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
    elif tag=='occiput':
        a=abs(x-.5)*2
        v=sample(concept,1084+136*(x-.5),102+y*94)
        val=v*(1.07-.36*y)
        val=mix(val,44+brush*19,soft((a+y*.76-.86)*7))
        val=rim(val,1.25-y*12)
    elif tag=='pate':val=rim(185+12*brush,1.35-2*y)
    elif tag=='jaw':val=58+21*brush+56*spot(x-.5,.31)*(1-y)
    elif tag.startswith('ear') and 'end' not in tag:
        val=portrait(139-np.minimum(1,x/.47)*(42+9*np.sin(pi*y)),201+106*y)
        val=mix(val,116+brush*24+30*np.cos(y*4),soft((x-.46)*14))
        val=rim(val,1.35-abs(x-.49)*16-y*.85)
    elif tag=='wisp':val=85+45*np.cos(2*pi*x)+brush*16+82*spot(x-.32,.11)
    elif tag.startswith('curl'):
        u=x+.08*np.sin(y*5+seed)
        val=sample(concept,1358+u*50,278-y*40)*.66+6*brush
        val=rim(val,1.36-abs(x-.29)*14-(1-y)*.76)
        val=rim(val,1.08-abs(x-.57)*13-(1-y)*1.4)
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
        val=rim(val,1.45-abs(y-.143)*28-4*(.5-abs(x-.5)))
        val=rim(val,(abs(x-.5)-.448)*22-.55*y)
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
        val=sample(coat,425+x*(96-66*y),131+289*y)+18
        val=rim(val,1.36-23*y)
        val=rim(val,1.17-32*abs(y-.25))
        val-=86*spot(y-.193,.041)
        val*=1-.42*y
    elif tag.startswith('cord'):
        val=28+168*spot(x-.44,.34)+47*spot(x-.25,.15)+brush*15
        val+=24*np.sin((x+y*5)*5)
        if tag=='cord6':val=40+141*spot(abs(x-.5)-.32,.15)
    elif tag.startswith('vent'):
        val=sample(coat,706+158*x,402+y*348) + 15*np.cos(x*18+y*2)
        val*=.91-.28*x
        val=rim(val,1.38-x*18)
        val=rim(val,1.18-17*abs(x-.379)-.52*spot(y-.57,.21))
        val=rim(val,1.05-(1-y)*18)
    elif tag=='collar':
        val=sample(coat,794+x*233,34+81*y)*1.02-24*y
        val=rim(val,1.32-7*y)
    elif tag.startswith('sleeve'):
        a=2*x%1
        c=np.interp(y,[0,.19,.42,.64,.81,1],[1400,1368,1355,1352,1357,1350])
        u=np.where(x>.5,c,c+261)+(a-.5)*np.interp(y,[0,.08,.33,.46,.65,.8,1],[54,112,124,121,112,129,149])
        val=sample(coat,u,59+y*651)*(.97+.12*np.cos(x*2*pi+pi))
        val*=.69+.43*np.sin(x*pi)
        val=rim(val,1.24-18*abs(x-.485))
        val=rim(val,1.12-28*abs(y-.964))
    elif tag.startswith('trouser'):
        a=2*x%1
        v=162+748*y
        ctr=np.interp(v,[160,320,500,795],[156,160,160,158])
        width=np.interp(v,[160,320,500,795],[131,113,94,85])
        val=sample(study,np.where(x>.5,ctr+396,ctr)+(a-.5)*width,v)*.94-3
        val=mix(val,38+16*brush,soft((.157-y)*23))
        val*=.78+.4*np.sin(pi*x)
        val+=22*spot(y-.48,.06)*np.cos(2*pi*x-.4)
        skin=sample(study,949+x*74,22+83*(y-.95)/.05)*(.63+.36*np.sin(pi*x))
        val=np.where(y>.95,skin,np.where(y>.935,21,val))
        val=rim(val,1.18-37*abs(x-.37-.018*np.sin(32*y))-.16*n-.58*spot(y-.635,.105))
        val=rim(val,1.07-36*abs(x-.203+.019*np.sin(y*21))-.8*spot(y-.36,.36))
        val=rim(val,1.06-40*abs(x-.105-.012*np.sin(y*24))-.49*spot(y-.29,.15))
        val=rim(val,.96-29*abs(y-.876)-abs(x-.35)*1.5)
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
    rgb=np.stack([plate*1.025,plate,plate*.965],axis=-1)
    Image.fromarray(np.clip(rgb,0,255).astype('uint8')).save('tmp/washi.jpg',quality=98,subsampling=0)
if __name__=='__main__':
    if 'bake' in sys.argv:
        from PIL import ImageFilter
        shade=Image.fromarray(np.load('tmp/occlusion.npy')).resize((1024,1024),Image.Resampling.BILINEAR).filter(ImageFilter.GaussianBlur(1.2))
        base=np.array(Image.open('tmp/washi.jpg'),float)
        tone=np.array(shade,dtype=float)[:,:,None]/255
        ink=base*(1.-tone*(1.-.83*soft((base[:,:,1:2]-182)/53)))
        Image.fromarray(ink.astype('uint8')).save('tmp/washi.jpg',quality=98,subsampling=0)
    else:make()
