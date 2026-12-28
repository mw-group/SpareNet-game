"""Bespoke albedo painting and contact-light bake. All atlas charts include edge bleed."""
import numpy as np, random, json, math
from PIL import Image,ImageDraw,ImageFilter,ImageOps,ImageFont
np.random.seed(17)
random.seed(15)
rng=np.random.default_rng(345)
def im(x):return Image.fromarray(np.clip(x,0,255).astype('uint8'))
def pix(x):return np.array(x,dtype='f')
def field(w,h):return np.meshgrid(np.linspace(0,1,w,dtype='f'),np.linspace(1,0,h,dtype='f'))
def c(x):return np.asarray(x)[...,None]
def g(x):return np.exp(-x*x)
def R(x,y):return np.sqrt(x*x+y*y)
def sat(x):return np.clip(x,0,1)
def noise(w,h,a=1,b=1):
    t=Image.fromarray(rng.normal(size=(max(2,int(h/b)),max(2,int(w/a)))).astype('f'))
    return pix(t.resize((w,h),3))
def fit(p,w,h):return pix(p.resize((w,h),Image.Resampling.LANCZOS))
def tint(p,amt):return p*amt+p.mean(2,keepdims=True)*(1-amt)
def bottom(a):return np.minimum(a,1-a)
def edge(x,y):return np.minimum(bottom(x),bottom(y))
def glint(x):
    return .12*np.cos(x*15)+.23*g((x-.22)/.14)+.57*g((x-.23)/.018)+.24*g((x-.82)/.09)+.67*g((x-.858)/.024)+.4*g((x-.57)/.039)
def blend(p,q,f):return p+c(sat(f))*(q-p)
port,mat,rug,sun=[Image.open('art/'+a+'.png').convert('RGB') for a in ['port','material','rug','sun']]
plaque=mat.crop((2,1,625,625))
emblem=mat.crop((629,2,1252,624))
grain=mat.crop((632,633,1248,1246))
tuft=mat.crop((6,641,621,1237))
def wood(w,h,level=1,satn=.74):
    # length of grain runs along U
    a=random.randrange(5,386)
    p=fit(grain.crop((0,a,615,a+random.randrange(80,227))),w,h)
    x,y=field(w,h)
    v=1.5*noise(w,h)+2.5*noise(w,h,55,2)+1.8*np.cos(y*95+noise(w,h,75,14)*2)
    return tint(p,satn)*level+c(v)+[1,0,5]
def pack(key,imgs,sz=2048):
    # split free rectangles on each placement, prefer shortest residual side
    rects=[(0,0,sz,sz)]
    canvas=Image.new('RGB',(sz,sz),(60,27,23));info={}
    area=0
    for name,p in sorted(imgs.items(),key=lambda q: -max(q[1].shape[:2])**1.2*min(q[1].shape[:2])**.8):
        p=im(np.pad(p,((6,6),(6,6),(0,0)),mode='edge'))
        opt=[]
        for a,b,r,t in rects:
            for i in [0,1]:
                w,h=p.size[::1-2*i];dx=r-a-w;dy=t-b-h
                if dx>=0 and dy>=0:opt.append((min(dx,dy),max(dx,dy),a,b,w,h,i))
        if not opt:
            raise RuntimeError((key,name,p.size,area/sz**2,sum((pp.shape[0]+12)*(pp.shape[1]+12) for pp in imgs.values())/sz**2))
        _,_,x,y,w,h,i=min(opt)
        area+=w*h
        canvas.paste(p.transpose(Image.Transpose.ROTATE_270) if i else p,(x,y))
        info[name]=(x+6.5,y+6.5,p.width-13,p.height-13,i)
        new=[]
        for a,b,r,t in rects:
            if a>=x+w or b>=y+h or r<=x or t<=y:new.append((a,b,r,t));continue
            if a<x:new.append((a,b,x,t))
            if b<y:new.append((a,b,r,y))
            if r>x+w:new.append((x+w,b,r,t))
            if t>y+h:new.append((a,y+h,r,t))
        rects=[v for v in new if not any(A<=v[0] and B<=v[1] and C>=v[2] and D>=v[3] and v!=(A,B,C,D) for A,B,C,D in new)]
    print(key,len(imgs),round(100*area/sz**2,1),'%')
    canvas.save('tmp/'+key+'.jpg',quality=97,subsampling=0)
    json.dump(info,open('tmp/'+key+'.json','w'))
def trims(out):
    w,h=636,76
    x,y=field(w,h)
    for name,val in [('timber',.81),('shadow',.45),('rail',1.03),('rim',1.18)]:
        a=wood(w,h,val)
        a*=c(.69+.25*y+.19*np.sin(y*3)+.17*glint(x))
        if name=='rim':
            a+=c(.4*g((y-.76)/.112)+.22*g((y-.84)/.023)+.11*g((y-.18)/.058))*[236,155,78]
        if name=='rail':
            a*=c(1-.34*g((y-.27)/.045)-.38*g((y-.94)/.035))
            a+=c(g((y-.81)/.034)*.63+.38*g((y-.16)/.032))*[235,145,69]
        out[name]=a
    w,h=418,88
    x,y=field(w,h)
    k=y+.012*noise(w,h,55,13)
    b=(.15+.25*k+.28*g((k-.26)/.075)+.72*g((k-.78)/.14)+.33*g((k-.84)/.04)+.26*g((k-.04)/.025)-.12*g((k-.43)/.05))
    v=(glint(x)+.17*g((x-.42)/.07)+.10*np.cos(x*49))
    out['gold']=c((b*(.92+.67*v)+.26*v))*[241,171,67]+c((b+v*.55)**3)*[20,23,35]+[48,20,12]+c(noise(w,h)*2)
    w,h=244,164
    x,y=field(w,h)
    v=.26+.35*y+.26*np.cos(x*12+.2)+.11*np.cos(x*31-.6)+.66*g((x-.73)/.049)+.66*g((x-.25)/.02)+.45*g((x-.94)/.019)+.45*g((x-.49)/.034)+.62*g((x-.155)/.07)
    out['brass']=[39,12,13]+c(v)*[222,149,57]+c(v**4)*[8,16,31]+c(noise(w,h)*2)
def shadow(x,y,x0,y0,dx,dy,r):
    return g(R(np.maximum(abs(x-x0)-dx,0),np.maximum(abs(y-y0)-dy,0))/r)
def floor(out):
    w,h=1280,976
    x,y=field(w,h);x=x*8.4-4.2;y=y*6.4-3.2
    a=np.zeros((h,w,3),dtype='f')
    for j in range(32):
        b=round(j*h/32);d=round((j+1)*h/32)-b
        s=-random.randrange(0,305)
        while s<w:
            length=random.randrange(218,458)
            p=wood(length,d,.97+random.uniform(-.1,.155),.58)
            u,v=field(length,d)
            f=np.minimum(bottom(v)*d,bottom(u)*length)
            p=p*c(1-.68*g(f/.67))+c(g((v-.96)*39)*.24+g((u-.004)*375)*.17)*[228,176,119]+[3,4,5]
            a[b:b+d,max(0,s):max(0,min(w,s+length))]=p[:,max(0,-s):min(length,w-s)]
            s+=length
    ao=1-.49*g((4.2-abs(x))/.26)-.45*g((3.2-abs(y))/.28)
    light=.66+.21*g(y/2)+.059*noise(w,h,90,95)
    glow=np.zeros_like(x)
    for xx,yy in [(-3.5,-1.12),(-3.6,1.35),(3.6,-1.4),(3.5,1.75),(-1.6,2.48),(1.2,2.48)]:
        glow+=g((x-xx)/.62)*g((y-yy)/.71)
    cool=0
    for xx in [1.9,-1.9]:
        cool+=g((x-xx)/.65)*g((y+2.79)/1.56)
        for sign in (-1,1):ao*=1-.55*shadow(x,y,xx+sign*.81,-3.09,.105,.065,.10)
    def cast(x0,y0,dx,dy,rad,strength):
        nonlocal ao
        ao*=1-strength*shadow(x,y,x0,y0,dx,dy,rad)
    for cx in (-1.25,-.42,.42,1.25):
        r=R(x-cx,y-1.65)
        ao*=(1-.65*g(np.maximum(0,r-.162)/.028))*(1-.37*g(r/.34))
    for cx,cy in ((3.75,-2.7),(-3.75,2.7)):
        ao*=1-.79*g(np.maximum(R(x-cx,y-cy)-.125,0)/.146)
    cast(0,0,2.25,1.55,.04,.41)
    for area in [(0,2.35,1.78,.232,.19,.68),(3.7,.2,.33,1.08,.23,.81),(2.85,.3,.17,.32,.24,.49),(-4.15,-1.95,.05,.56,.11,.59)]:
        cast(*area)
    for cx in (2.63,3.07):
        for cy in (-.08,.68):cast(cx,cy,.028,.028,.04,.61)
    for cx in (3.415,4.01):
        for cy in (-.736,1.136):cast(cx,cy,.042,.042,.055,.71)
    # warm reflection streaks across the worn floor
    shine=(.77+.17*noise(w,h,31,3))
    a=a*c(light)+c(glow*shine)*[75,55,29]+c(cool*shine)*[21,34,73]
    out['floor']=a*c(np.clip(ao,.13,1))+[4,3,6]
    w,h=933,648;x,y=field(w,h)
    q=fit(rug,w,h)
    q=(q*c(.94-.38*g((x-.5)/.29)*g((y-.5)/.37)+noise(w,h,65,57)*.035-.23*g(edge(x,y)/.005)) + [8,1,6])
    for xi in (-1.25,-.42,.42,1.25):
        q*=c(1-.4*g((4.5*x-2.25-xi)/.19)*g((3.1*y-3.2)/.22))
    out['rug']=q
    w,h=178,618
    x,y=field(w,h)
    a=.83+.065*np.cos((y-.5)*7)+.13*g((x-.5)/.4)+.015*noise(w,h,11,11)+.008*noise(w,h)
    a*=1-.37*g(bottom(x)/.12)-.32*g(bottom(y)/.052)
    a+=.066*g((bottom(x)-.125)/.02)-.07*g((bottom(x)-.102)/.013)
    out['cream']=c(a)*[223,166,110]+[0,0,9]
def wall(out):
    # A two-colour fan damask drawn once at 4x sampling
    tile=Image.new('L',(240,336),0)
    dr=ImageDraw.Draw(tile)
    for i in range(-1,4):
        for j in range(-1,3):
            a,b=i*120,336*j+(i%2)*168
            for sign in [1,-1]:
                for k in [0,1,2]:
                    x0,y0=a,b+25*k
                    tt=np.arange(0,1.02,.02)
                    def leaf(side):
                        return [(x0+sign*((88-19*k)*t**1.78+(1 if side else -1)*np.sin(t*3.14)**2*t*11),y0-158*t+37*t*k) for t in tt]
                    dr.polygon(leaf(0)+leaf(1)[::-1],196)
                    dr.ellipse((x0+sign*(85-19*k)-4,y0-159+37*k-4,x0+sign*(85-19*k)+4,y0-159+37*k+4),248)
                dr.line([(a,b-41),(a+sign*4,b-129)],125,2)
            dr.polygon([(a,b-110),(a+10,b-136),(a,b-157),(a-10,b-136)],230)
            dr.ellipse((a-4,b-100,a+4,b-92),220)
    for name,l,w,lights,areas in [
        ('north',8.4,964,[-1.54,1.54],[(0,1.03,1.53,.88,.16)]),
        ('south',8.4,964,[],[(0,.89,.694,.51,.115),(-1.9,.94,.86,1.075,.195),(1.9,.94,.86,1.075,.195)]),
        ('west',6.4,748,[-1.12,1.35],[(-1.95,.61,.566,.79,.12),(2.1,.96,.39,.52,.128),(0,.35,.62,.3,.11),(0,1.51,.115,.12,.095)]),
        ('east',6.4,748,[-1.75,1.40],[(-2.35,.914,.345,.45,.11),(-.2,1.01,.805,.47,.139),(2.2,.94,.39,.52,.13)])]:
        h=248
        x,y=field(w,h);x=(x-.5)*l;y=.14+y*2.085
        mask=pix(Image.fromarray(np.tile(np.asarray(tile),(5,int(l/.38)+1))).resize((w,h),1))/255
        n=.033*noise(w,h,14,19)+.019*noise(w,h)
        pat=[31,63,54]+c(mask)*[59,40,15]
        sh=(1+n-.53*g((l/2-abs(x))/.29)-.4*g((2.225-y)/.21)-.25*g((.14-y)/.09))*(.89+.13*np.cos((y-1)*3))
        for a,b,rx,ry,r in areas:
            sh*=1-.5*shadow(x,y,a,b,rx,ry,r)
        glow=0;warm=0
        for xx in lights:
            d=R((x-xx)*1.16,y-1.19)
            if name=='north':d=R((x-xx)*.91,(y-1.19)*.63)
            cone=(x-xx)/(.21+.52*abs(y-1.12))
            glow+=g(d/.37)*.8+.31*g(d/1.11)+.5*g(cone)*g((y-1.6)/.48)
            warm+=g(d/.232)
        if name=='north':
            glow*=.82
            warm*=.42
        out[name]=(pat*(1+c(glow)*[1.1,.65,.02])+c(glow)*[94,54,10]+c(warm)*[70,42,16])*c(sh)+[3,0,6]
    for name,light in [('panel',.69),('darkpanel',.45),('litpanel',.89)]:
        x,y=field(222,197)
        out[name]=tint(fit(plaque,222,197),.65)*c((1-.29*g(y/.138)-.46*g((1-y)/.134)+.15*g((x-.4)/.37))*light)+[3,0,4]
def hall():
    a={};floor(a);wall(a);trims(a);a['rail']*=.74;a['gold']*=.77;a['rim']*=.8;pack('hall',a)
if __name__=='__main__':hall()
def pictures(a):
    def painting(name,src,w,h,light=.92):
        x,y=field(w,h)
        v=1-.41*g(bottom(x)*22)-.45*g(bottom(y)*23)+.08*np.cos(x*7)
        a[name]=fit(src,w,h)*c(v*light)+[2,1,3]
    painting('vista',sun.crop((5,2,1250,561)),681,350)
    for j,name in enumerate(['moon','bird','fruit']):painting(name,port.crop((512*j+4,515,512*j+508,1020)),278,374)
    a['clock']=fit(sun.crop((6,569,618,1215)),195,195)*[.94,.91,.84]
    a['book']=fit(sun.crop((628,571,1251,1251)),225,259)
    for j,name in enumerate(['left','right']):
        w,h=444,678
        x,y=field(w,h)
        t=fit(port.crop((240+690*j,1,677+690*j,508)),w,h)
        sheen=.35*g((x-y*.76-.27)/.066)+.26*g((x-y*.76-.17)/.02)+.21*g((x-y*.76+.39)/.12)
        t=t*[.91,.94,1.02]+c(sheen)*[74,85,111]
        t*=c(1-.5*g(bottom(x)*12)-.3*g(bottom(y)*21)-.23*g((x-.51)*31)-.19*g((y-.38)*36)-.19*g((y-.68)*36))
        a[name]=t
    w,h=445,255;x,y=field(w,h)
    p=tint(wood(w,h),.35)
    slate=im([23,44,42]+c(3*noise(w,h)+4*noise(w,h,57,16)+3*noise(w,h,36,32)+19*g((x-.6)/.5)*g((y-.63)/.48))+p*.043)
    d=ImageDraw.Draw(slate)
    ink=(207,198,147)
    for b in [9,14]:
        d.rounded_rectangle((b,b,w-b,h-b),9,outline=ink,width=2 if b==9 else 1)
    for xx in (w*.5,):
        d.line((xx,15,xx,h-15),ink,2)
    for yy in [70,180]:
        d.line((15,yy,w-15,yy),ink,2)
    for xx in [w*.25,w*.75]:
        for j in range(3):
            u=xx-18+j*18;v=38 if j!=1 else 47
            d.ellipse((u-9,v-9,u+9,v+9),outline=ink,width=2,fill=ink if xx<w*.5 else None)
            if xx>w*.5:d.line((u-7,v,u+7,v),ink,5)
        marks=3 if xx<w*.5 else 2
        for j in range(marks):
            u=xx+(j-(marks-1)*.5)*13-4
            d.line((u+random.randrange(3,11),194,u,223+random.randrange(4)),ink,3)
    # hand drawn score
    for line in [[(88,106),(95,94),(109,90),(127,94),(132,103),(129,113),(116,121),(108,123),(120,122),(132,128),(134,142),(126,154),(112,159),(96,156),(86,145)],[(309,103),(321,92),(342,91),(355,99),(356,111),(351,120),(323,143),(310,157),(359,156)]]:
        d.line(line,(246,232,193),6,joint='curve')
    a['score']=pix(slate)*c(.91+.077*noise(w,h)-.52*g(edge(x,y)/.042))
def furnishings(a):
    w,h=256,250
    for name,level in [('panel',.81),('crest',.88)]:
        t=tint(fit(plaque,w,h),.75)
        if name=='crest':
            e=fit(emblem,166,155);base=t[48:203,45:211]
            base[:]=blend(base,e,(e[:,:,1]-60)/40)
        x,y=field(w,h)
        a[name]=t*c(level-.39*g((y-1)/.15)-.19*g(y/.12)+.09*g((y-.52)/.36))+[4,1,5]
    a['inlay']=fit(emblem,213,180)*[.96,.94,.91]
    w,h=728,148
    x,y=field(w,h)
    spec=sum(g((x-i)/.069) for i in [.09,.34,.89])
    sh=1-.28*g(bottom(y)/.05)-.26*g(bottom(x)/.01)
    for xx in (-1.6,1.15):
        sh-=(.55*g(R((x-.5)*3.76-xx,(y-.5)*.66+.1)/.055))
    a['counter']=(wood(w,h,.94)+c((.79+.21*noise(w,h,25,1.5))*spec)*[65,49,25])*c(sh)
    w,h=405,144
    x,y=field(w,h)
    theta=np.arctan2(y*.27,x-.5)
    rad=R(x-.5,y*.27)
    ang=(theta*15/np.pi)%1-.5
    lines=abs(ang)*rad
    t=wood(w,h,.44,.52)+[0,0,7]
    t=blend(t,[253,191,88],g(lines/.013))
    t=blend(t,[255,243,162],g((lines-.007)/.004))
    t=blend(t,[206,68,17]+c(g(rad/.071))*[101,180,65],sat((.085-rad)*310))
    a['fan']=blend(t,[255,198,104],g((rad-.084)/.006)+g((rad-.109)/.003))

    # turned brass and leather
    w,h=332,176;x,y=field(w,h)
    d=bottom(x)
    a['hide']=[54,10,16]+c(.44+.1*noise(w,h,65,53)+.42*y+.075*noise(w,h,34,7)+.031*noise(w,h)-.26*g(y/.13))*[117,38,21]+c(.19*g((y-.8)/.07)+.28*g((y-.94)/.025)+.32*glint(x)*g((y-.83)/.17))*[179,104,54]
    w,h=225,225;x,y=field(w,h);r=R(2*x-1,2*y-1)
    a['leather']=[55,11,18]+c(.94-.59*g((r-1)/.13)+.06*noise(w,h,19,15)+.027*noise(w,h))*[133,44,25]+c(.39*g((x-.36)/.37)*g((y-.7)/.27)+g((r-.885)/.012)*.44)*[203,135,83]
    a['patina']=a['leather']*[.74,1.26,.96]+c(.29*glint(x))*[99,111,23]
    w,h=442,194
    x,y=field(w,h)
    a['tuft']=fit(tuft.crop((0,0,615,560)),w,h)*c(.93+.09*g((y-.67)/.22)-.5*g(y/.16)-.32*g(bottom(x)/.08))+[2,0,6]
    

    # Nailhead tape, dark oxblood with a single line of brass tacks
    w,h=366,40;x,y=field(w,h);a['studs']=fit(im(a['hide']),w,h)*.75
    rr=R(((x*22)%1-.5)*2.44,(y-.5)*6.1)
    a['studs']=blend(a['studs'],[46,21,12]+c(g(rr*.98))*[224,163,64]+c(g(R((x*22%1-.39)*4,(y-.56)*13)))*[142,129,99],sat((1.15-rr)*8))
    w,h=173,542
    x,y=field(w,h)
    fold=np.sin(x*8*np.pi+.12*np.cos(y*14))
    s=.48+.4*fold+.28*g((fold-.7)/.46)+.15*noise(w,h,6,49)+.1*g((x-.16)/.17)
    s*=.93-.47*g((y-.353)/.07)-.5*g((y-1)/.075)-.39*g(y/.08)
    a['curtain']=[45,7,18]+c(s)*[122,26,22]+c(.41*g((fold-.5)/.15)*g((y-.49)/.35))*[86,42,22]+c(noise(w,h)*1.7)
    # botanical foliage
    w,h=132,290
    x,y=field(w,h)
    for j,name in enumerate(['leaf','fern']):
        mid=abs(x-.5)
        v=.34+.38*x+.34*y+.15*np.sin(11*x)+.31*g((x-.69)/.15)+.17*g((x-.05)/.064)+.48*g(mid/.025)
        v+=.05*np.cos((y-mid*(.17-.1*y))*177+np.sin(13*y))+.022*noise(w,h)
        v*=.34+.74*y
        a[name]=[8,20,16]+c(v)*([95,139,51] if j==0 else [48,107,61])+c(g((y-.78)/.38)*g((x-.89)/.055))*[55,42,12]
    w,h=191,102;x,y=field(w,h)
    s=np.cos(x*20*np.pi)
    a['lamp']=c(.5+.39*y+.33*np.cos((y-.46)*4)+s*.17)*[17,102,143]+[248,155,56]+c(g((s-.98)/.15))*[0,9,31]
    w,h=89,355;x,y=field(w,h)
    a['cue']=c(.69+.24*np.cos((x-.23)*6)+.11*g((x-.21)/.045)+.015*noise(w,h,1,21))*[251,200,127]
    for i,rgb in enumerate(([102,29,20],[25,64,61],[139,77,29])):
        w,h=84,170;x,y=field(w,h)
        area=abs((x*5)%1-.5)
        val=1+.36*np.cos(6*x-1.4)+.4*g((x-.14)/.044)+.06*noise(w,h,3,13)
        r=[8,7,13]+c(val)*rgb
        for m in [.04,.135,.64,.94]:
            r=blend(r,c(val)*[218,154,73],g((y-m)/.025))
        a['grip'+str(i)]=blend(r,c(val)*[228,176,108],(1-area*2-abs(y-.79)/.108)*11)
def shelfpaint(a):
    import cabinet
    for j in range(3):
        w,h=576,60
        x,y=field(w,h)
        tex=wood(w,h,.71,.75)
        sh=1-.62*g((1-y)/.26)-.56*g(bottom(x)/.042)
        xx=(x-.5)*2.932
        yy=y*.231+2.935
        for cx,cy,ht,r,col,s in cabinet.row(j):
            sh*=(1-.51*g(R((xx-cx)/(1.3*r),(yy-cy)/(.077))))*(1-.72*g(np.maximum(R(xx-cx,yy-cy)-r*.8,0)/.011))
        a['shelf%d'%j]=tex*c(np.clip(sh,.11,1))
        w,h=587,86
        x,y=field(w,h);xx=(x-.5)*2.932
        # warmly backlit shelving, the middle section is mirrored
        spec=R(bottom(x)/.25,(y-.8)/1.2)
        q=wood(w,h,.61,.66)+c(g(spec))*[56,32,4]
        win=((xx/.55+1)*.5).clip(0,1)
        t=fit(port.crop((32,12,1464,506)),310,300)
        t=pix(im(t).filter(ImageFilter.GaussianBlur(2.2)))
        v=(j+y)/3
        t=t[((1-v)*299).astype(int),(win*309).astype(int)]
        stripe=win-v*.29
        illum=g((stripe-.38)/.061)+.51*g((stripe-.47)/.013)+.47*g((stripe-.63)/.18)
        m=t*[.37,.37,.43]+[28,14,11]+c(illum)*[55,47,42]
        sh=1-.6*g(bottom(y)*5)-.34*g(bottom(x)*18)
        q=blend(q,m,(abs(xx)<.55))
        for cx,cy,ht,r,col,style in cabinet.row(j):
            projection=(xx-cx+.012+cx*.018)/(r*1.53)
            sh*=1-.57*g(projection)*g(np.maximum(y-ht*1.42,0)/.224)
        a['shelfback%d'%j]=(q*c(sh))+c(g((abs(xx)-.552)/.012))*[167,97,38]

def more(a):
    shelfpaint(a)
    w,h=348,264
    x,y=field(w,h)
    v=(.72+.26*g((y-.59)/.44)-.42*g(bottom(y)/.14)-.39*g(bottom(x)/.137)+noise(w,h)*.037+.025*noise(w,h,19,17))
    for i in [-.54,-.36,0,.18,.36,.54]:
        v*=1-.42*g(((x-.5)*1.178-i+.022)/.024)
    a['rack']=c(v)*[34,83,68]+[4,4,6]
    # door leaf
    w,h=177,402;x,y=field(w,h)
    q=fit(plaque,w,h)
    e=fit(emblem,102,91)
    q[80:171,38:140]=blend(q[80:171,38:140],e,(e[:,:,1]-55)/49)
    a['door']=tint(q,.68)*c(.84-.19*g(y/.19)+.22*g((x-.9)/.37)*g((y-.78)/.24))
    # fluted urn with painted highlight
    w,h=363,100
    x,y=field(w,h)
    s=.25+.51*g((y-.71)/.39)+.11*np.sin(32*np.pi*x)+.75*glint(x)
    a['vase']=[42,17,9]+c(s)*[156,83,34]+c(s**3)*[8,13,20]

    w,h=290,175;x,y=field(w,h)
    # velvety layered dye, cross-grain creases at the piping
    weave=noise(w,h,9,2)*.012+noise(w,h)*.017+noise(w,h,36,30)*.055
    def red(t):
        return [41,6,13]+c(t+weave)*[118,32,21]+c(sat(t-.64)**2)*[133,98,63]
    v=.92-.16*g(bottom(x)/.069)-.52*g((y-1)/.24)-.15*g(y/.068)+.076*g((y-.17)/.07)+.097*glint(x)
    a['cushion']=red(v)+c(.28*g((edge(x,y)-.051)/.008))*[124,72,45]
    a['roll']=red(.31+.38*y+.27*g((y-.772)/.086)+.12*glint(x)+.1*g((y-.67)/.31)+.08*g((y-1)/.042)-.16*g(y/.18))
    a['arm']=red(.38+.29*y+.34*g((x-.49)/.108)+.21*g((x-.545)/.032)+.19*g((y-.19)/.19)-.23*g(bottom(y)/.078))
    a['button']=red(.24+.52*g((x-.48)/.41)*g((y-.51)/.47)+.25*g((x-.42)/.18)*g((y-.8)/.19))
    # scarlet pillow with a single embroidered device
    p=red(.85-.34*g(bottom(x)/.13)-.49*g(bottom(y)/.21)+.23*g((y-.76)/.19))
    e=fit(emblem,201,141)
    p[16:157,46:247]=blend(p[16:157,46:247],e,(e[:,:,1]-80)/83)
    a['pillow']=p
    w,h=274,144;x,y=field(w,h)
    q=wood(w,h,.89)
    sh=shadow(x,y,.275,.58,.149,.21,.046)
    a['coffee']=q*c(.85-.61*sh+.27*g((x-.74)/.19)+.15*g((y-.32)/.25))

def bottles(a):
    more(a)
    for i,rgb in enumerate([[23,100,65],[155,55,21],[37,78,121],[180,98,17],[125,21,38],[67,98,28],[87,40,28]]):
        w,h=130,156
        x,y=field(w,h)
        r=.33+.22*np.sin(x*5*np.pi)+.28*y+.44*g((y-.13)/.11)+.6*g((y-.69)/.07)
        p=c(r)*rgb+[9,8,14]
        label=[[181,152,97],[206,149,89],[134,156,160],[186,82,35],[239,199,128],[100,115,57],[173,97,63]][i]
        l=R((x-.25)*5.4,(y-.34)*(7.8+i*.53))
        if i%3==0:l=np.maximum(abs(x-.25)*5,abs(y-.34)*7.6)
        p=blend(p,label,(1-l)*55)
        p=blend(p,rgb,g((l-.83)/.047)+sat((.42-l)*19))
        p=blend(p,[238,182,52],sat((.22-l)*20)+g((y-.82)/.023)+sat((y-.94)*120))
        v=(.14*g((x-.25)/.16)+.64*g((x-.112)/.022)+.28*g((x-.39)/.027)+.25*g((x-.68)/.055)+.25*g((x-.93)/.019))*(.74+.27*np.cos(y*18))
        v+=1.23*g((x-.16)/.047)*g((y-.64)/.035)+.55*g((y-.96)/.018)+.39*g((y-.06)/.028)
        a['b'+str(i)]=(p+c(v)*[215,183,128])*c(1-.72*g(y/.047))
if __name__=='__main__':
    a={};trims(a);pictures(a);furnishings(a);bottles(a);pack('things',a)
