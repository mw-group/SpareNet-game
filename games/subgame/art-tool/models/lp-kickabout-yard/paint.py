# Builds the sRGB color atlas, including the painted lighting pass.
from shared import *
from PIL import Image,ImageDraw,ImageFilter
import json
rng=np.random.default_rng(54)
def grid(w,h):
    y,x=np.mgrid[0:h,0:w].astype('f')
    return (x+.5)/w,(y+.5)/h
def clamp(x):return np.clip(x,0,1)
def rgb(c):return np.array(c,dtype='f')
def C(x):return x[...,None]
def mix(a,b,p):return a+(b-a)*C(clamp(p))
def spot(x):return np.exp(-x*x)
def pixels(a):return Image.fromarray(np.clip(a+.5,0,255).astype('uint8'))
def noise(u,s,sy=0):
    h,w=u.shape
    vals=(rng.random((max(2,round(h/(sy or s))),max(2,round(w/s))),dtype='f')-.5)*2
    return np.asarray(Image.fromarray(vals).resize((w,h),Image.Resampling.BICUBIC))
def brush(u):return noise(u,11,6)*.35+noise(u,4,2)*.25+noise(u,1)*.27+noise(u,27,19)*.45
bank={}
info={}
def put(key,a):
    bank[key]=a if isinstance(a,Image.Image) else pixels(a)
def sample(art,box,w,h):
    return np.array(art.crop(box).resize((w,h),Image.Resampling.LANCZOS),dtype='f')
def floor(w,h):
    # Trapezoidal tumbled limestone, mixed with worn terracotta cobbles.
    u,v=grid(w,h)
    x=(u-.5)*30
    y=(.5-v)*20
    X=abs(x)
    n1,n2,n3=noise(u,7),noise(u,3),noise(u,1)
    n4,n5=noise(u,39),noise(u,130)
    xx=x+.017*n1+.009*n2+.003*n3+.025*n4+.065*n5
    yy=y+.026*noise(u,32)+.008*noise(u,6)+.004*n2+.002*n3
    rows=yy/.475+30
    iy=np.floor(rows).astype('i')
    cols=(xx/.817+27+.49*(iy%2)+.18*rng.uniform(-1,1,64)[iy])
    ix=np.floor(cols).astype('i')
    def rn():return rng.uniform(-1,1,(65,65)).astype('f')
    a=rn()*.135
    ix+=((cols-ix)>1+a[iy,ix+1]).astype('i')-((cols-ix)<a[iy,ix]).astype('i')
    l=(cols-ix-a[iy,ix]).astype('f')*.817
    r=(1+a[iy,ix+1]+ix-cols).astype('f')*.817
    b=(rows-iy)*.475
    t=.475-b
    rad=.052+.031*rn()[iy,ix]
    ex=np.minimum(l,r)-rad
    ey=np.minimum(b,t)-rad
    d=rad+np.minimum(np.minimum(ex,ey),0)-np.sqrt(np.minimum(ex,0)**2+np.minimum(ey,0)**2)
    d-=.003+.008*np.maximum(0,n1+n2)
    light=(rn()[iy,ix]*9+3*n1+3*n2+1.6*n3+n4*5+n5*5+(t-.22)*-14+(l-r)*-6)
    col=rgb((182,137,114))+C(rn()[iy,ix])*rgb((8,-2,-7))+C(light)
    # golden accents where the worn shoulders catch light
    lit=clamp(.28+(l<r)*.15+(t<b)*.4+n1*.39+n4*.4+(ey>ex)*.2)
    col+=C(spot((d-.035)/.017)*lit)*rgb((32,29,24))
    col-=C(spot((d-.009)/.012)*(1-lit))*rgb((30,26,20))
    col=mix(rgb((127,91,78))+C(n2*7+n4*9),col,d/.014+.45)
    col+=C(clamp(n2+n3-.95))*rgb((17,15,11))
    # Chalk dust, worn through on joints
    arc=np.sqrt((11-X)**2+y*y)
    center=np.hypot(x,y)
    dist=np.minimum(np.minimum(abs(center-1.7),abs(x)),np.maximum(abs(arc-3.1),X-11.0))
    dist=np.minimum(dist,center-.06)
    dist=np.minimum(dist,np.maximum(abs(X-11),abs(y)-1.64))
    paint=clamp((6.42-abs(y))*25)*clamp((.074+.007*n1+.006*n3-dist)*55)*clamp(1.02+n3*.13+n2*.11+n1*.08-np.maximum(.018-d,0)*4)
    col+=C(paint)*rgb((83,92,99))
    col=mix(col,rgb((244,220,188)),paint*.52)
    # Evening sky fill in the surrounding passages
    soft=clamp(np.maximum((X-9.6)*.22,(abs(y)-4.9)*.235)+.07*n5)
    col=mix(col,col*rgb((.32,.4,.57))+rgb((15,12,24)),soft*.95)
    col+=C(np.exp(-.5*((x/8)**2+(y/5)**2)))*rgb((8,10,13))
    glow=np.zeros_like(u)
    for c in lamps:
        glow+=np.exp(-((x-c)**2+(y-5.24)**2)/2.96)+.46*np.exp(-((x-c)**2+(y-5.06)**2)/.57)
    glow+=np.exp(-((X-10.13)**2+(abs(y)-3.2)**2)/2.94)*1.17
    col+=C(glow)*rgb((81,50,13))
    col+=C(spot((X-13)/2)*spot(y/3.4))*rgb((34,18,5))
    # Contact and cast shadows in world coordinates
    shade=np.zeros_like(u)
    def shadow(dx,dy,w,d,pen=.4,depth=.4):
        ds=np.hypot(np.maximum(abs(dx)-w/2,0),np.maximum(abs(dy)-d/2,0))
        np.maximum(shade,(.41*spot(ds/.095)+.59*spot(ds/pen))*depth,out=shade)
    shadow(x,y-7.6,22.1,2.4,.86,.82)
    shadow(x,y+6.71,22.8,.595,.59,.79)
    shadow(X-11.33,abs(y)-4.10,.635,4.64,.65,.78)
    shadow(X-12.55,y,.63,3.39,.55,.91)
    for yy,_,h0 in sidestacks:shadow(X-12.7,y-yy,.96,.88,.32*h0,.73)
    shadow(X-12,abs(y)-3.2,.24,.26,.3,.72)
    shadow(X-11,abs(y)-1.71,.105,.092,.29,.78)
    shadow(X-11.53,abs(y)-1.71,.83,.026,.07,.4)
    shadow(X-11.9,y,.038,3.34,.08,.48)
    shadow(X-14.97,y,.13,25,1.1,.78)
    shadow(x,y-9.35,33,.22,.8,.85)
    col=mix(col,col*rgb((.18,.15,.25))+rgb((16,11,21)),shade)
    return col
def grain3d(p,scale,salt=0):
    # Interpolated 3d value noise, sampled in object space so the leather
    # has no visible cube-chart borders.
    v=(p+1)*np.array(scale)
    cell=np.floor(v).astype(int)
    f=v-cell
    f=f*f*(3-2*f)
    n=0
    for i in range(8):
        key=[(i>>j)&1 for j in range(3)]
        weight=np.prod(np.where(key,f,1-f),axis=-1)
        val=np.sin((cell+key)@np.array([.754877,2.32331,5.14579])+salt)*44549.01
        n+=weight*(2*(val%1)-1)
    return n
def football(w):
    u,v=grid(w,w)
    for k in range(6):
        p=xyz(k,u,v)
        x,y,z=np.moveaxis(p,-1,0)
        i,d,t=patches(p)
        coarse=grain3d(p,8)
        grain=noise(u,1)*6+grain3d(p,[28,33,84])*4+coarse*3
        rubbed=grain3d(p,17)
        scratch=grain3d(p,[21,31,93],1.37)
        # Matched seams and saddle stitches on adjacent hand cut leather panels
        ruffle=.0016*np.sin(t*137+i*2)+.0007*grain
        a=d+ruffle*.48
        heat=np.sin(i*24.31)*4+grain
        base=mix(rgb((253,238,206)),rgb((226,51,29)),(i<12).astype('f'))
        wear=clamp(.33+coarse*.77+rubbed*.28+noise(u,1)*.19)
        col=base+C(heat)
        # Scrubbed, broken-in edges and small scratches in the dye
        patina=clamp(coarse*1.14+scratch*.76+noise(u,1)*.48-.41)
        col-=C(patina*(i>=12))*rgb((20,31,36))
        col+=C(patina*(i<12))*rgb((12,26,17))
        col-=C(spot(a/.069))*rgb((39,32,29))
        col+=C(clamp(.4+wear)*spot((a-.069)/.026))*rgb((16,13,10))
        col+=C((.4+.6*wear)*spot((a-.039)/.017))*rgb((29,32,28))
        col+=C(spot((a-.054)/.024)*wear**3)*rgb((20,32,28))
        col=mix(col,rgb((82,29,23)),.38*spot(a/.026)+.72*spot(a/.01))
        T=np.abs(np.mod(abs(t)+.043,.086)-.043)
        T+=.0015*np.sin(t*20+i*4)
        hole=np.hypot(T,d-.033)
        col=mix(col,rgb((63,22,18)),.96*spot(hole/.016))
        D=np.hypot(T,np.maximum(0,d-.026))
        col=mix(col,rgb((83,36,19)),.8*spot(D/.019))
        thread=rgb((246,202,135))+C(24*spot(T/.005)-42*clamp(D/.014)**2+grain)
        col=mix(col,thread,clamp((.012-D)*260))
        # A soft amber key and cool bounce. There is no lighting in the runtime.
        shine=-.38*x-.58*y+.72*z
        L=clamp(.52+.51*z+.24*shine)
        col=col*C(.53+.561*L)+C((1-L)**2)*rgb((10,6,16))
        col+=C(clamp(shine)**13)*rgb((18,23,24))
        put('ball'+str(k),col)
def facade():
    a=Image.open('windows.png').convert('RGB')
    for i in range(2):
        w,h=358,248
        u,v=grid(w,h)
        c=sample(a,(768*i,0,768*(i+1),494),w,h)
        c=mix(c,rgb((78,43,66)),.1+.11*spot((u-.5)/.55)*v**3)
        put('window'+str(i),c)
    w,h=340,258
    u,v=grid(w,h)
    c=sample(a,(6,514,764,1023),w,h)
    c*=C(.9-.37*v**4-.2*spot((v-.235)/.08))
    put('door',c+rgb((3,4,14)))
    for i in range(3):
        w,h=[(320,206),(286,214),(180,132)][i]
        u,v=grid(w,h)
        c=sample(a,(769,514,1536,1024),w,h)
        L=1-.3*(u**10+(1-u)**10)-.41*(1-v)**10-.26*v**8+.038*noise(u,26)
        col=c*C(L)*rgb((.81,.93,1.04))+rgb((10,2,15))
        col=col*C(1-.26*v**5)+C(v**4)*rgb((6,3,14))
        if i==1:
            # long upper bays, shadow under cornice
            col=col*rgb((.79,.84,.96))+rgb((3,3,8))
        if i==2:col=c*rgb((.30,.38,.53))+rgb((6,6,20))
        put('brick'+str(i),col)
    a=Image.open('plaques.png').convert('RGB')
    for i,(x,y,r,b) in enumerate([(9,25,616,346),(633,25,1246,347),(10,358,615,697),(630,359,1246,697)]):
        src=np.asarray(a.crop((x,y,r,b)),dtype='f')
        outside=src.min(axis=2)>202
        # Contour for the shaped wooden sign and the matching planar UVs.
        mask=np.nonzero(~outside)
        X=(mask[1]+.5)/(r-x)-.5
        Y=.5-(mask[0]+.5)/(b-y)
        ang=np.arctan2(Y,X)
        radius=np.hypot(X,Y)
        poly=[]
        for t in np.arange(64)*pi/32:
            R=np.max(radius[np.cos(t-ang)>.99991])-.004
            poly.append([float(cos(t)*R+.5),float(.5-sin(t)*R)])
        info['crest'+str(i)]=poly
        src[outside]=rgb((149,70,28))
        put('crest'+str(i),pixels(src).resize((232,122),Image.Resampling.LANCZOS))
        x=12+626*(i%2)
        y=748+259*(i//2)
        u,v=grid(284,66)
        c=sample(a,(x,y,x+603,y+204),284,66)
        c*=C(.97-.29*(1-v)**5-.4*v**5-.12*(2*u-1)**4)
        put('panel'+str(i),c)
def timber():
    oak=Image.open('oak.png').convert('RGB')
    w,h=224,138
    u,v=grid(w,h)
    c=sample(oak,(0,515,766,1023),w,h)
    put('wood',c)
    for k in range(3):
        U,V=grid(214,61)
        X,Y=(U-.5)*4.776,(.5-V)*1.239
        light=.88-.16*(1-V)**3
        if k==0:
            for j in range(6):
                d=np.hypot(X-(j-2.5)*.706,(Y+.112)*.94)
                light-=.5*spot(d/.23)+.2*spot(d/.105)
        else:
            for j in range(2+k):
                pitch=4.35/(2+k)
                xx=X-pitch*(j-(1+k)/2)
                dx=np.hypot(np.maximum(abs(xx)-pitch/2+.07,0),np.maximum(abs(Y+.03)-.441,0))
                light-=.55*spot(dx/.072)+.16*spot(dx/.168)
        put('counter'+str(k),sample(oak,(6,517,767,1022),214,61)*C(light)+rgb((7,1,6)))
    put('planks',c*C(.78-.37*(abs(2*u-1)**6+abs(2*v-1)**7)) +rgb((0,0,6)))
    put('back',c*C(.47-.19*(2*u-1)**4-.2*abs(2*v-1)**3)+rgb((9,3,11)))
    w,h=226,101
    u,v=grid(w,h)
    c=sample(oak,(771,514,1535,1022),w,h)
    put('barrel',c*C(.72+.28*np.sin(2*pi*u+.34)+.1*np.sin(4*pi*u)-.31*v**3)+rgb((4,1,6)))
    w,h=112,112
    u,v=grid(w,h)
    c=sample(oak,(94,515,683,1023),w,h)
    r=np.hypot(u-.5,v-.5)*2
    put('lid',c*C(.89-.45*r**4)+C(spot((r-.79)/.019))*rgb((33,23,10)))
    w,h=142,94
    u,v=grid(w,h)
    sx=(2*u-1)
    shade=1-.32*v**4-.15*sx**8+.06*sx
    for i in range(5):
        c=sample(oak,(771,0,1536,511),w,h) if i%2==1 else sample(oak,(6,0,761,510),w,h)
        put('box'+str(i),c*rgb([(.88,.93,1),(.8,.92,1),(.67,.74,.97),(.71,.73,1),(.97,.82,.77)][i])*C(shade)+rgb((3,1,7)))
    for i,col in enumerate([(195,56,43),(27,123,157),(228,145,29),(100,144,60)]):
        w,h=90,69
        u,v=grid(w,h)
        c=sample(oak,(771,0,1536,511),w,h)
        a=mix(c,C(c[:,:,0]/178)*rgb(col),clamp(.94+noise(u,6)*.12+noise(u,1)*.1)*clamp((.4-abs(u-.5))*130))
        put('team'+str(i),a*C(.88-.38*v**3)+rgb((5,2,8)))
    w,h=130,64
    u,v=grid(w,h)
    sink=1-.3*abs(u*2-1)**6-.25*abs(v*2-1)**6
    put('sack',(rgb((208,161,101))+C(brush(u)*13-35*spot((u-.27)/.023)-31*spot((u-.2)/.015)))*C(sink))
    produce=Image.open('produce.png').convert('RGB')
    for i in range(8):
        top,bottom=[1,304,594,899,1253][i//2:i//2+2]
        x=3+(i%2)*627
        w,h=166,91
        u,v=grid(w,h)
        tile=sample(produce,(x,top,x+622,bottom-1),w,h)
        if i<4:
            put('crop'+str(i),sample(produce,(x+11,top+12,x+364,bottom-14),132,104)*C(.95-.16*(1-grid(132,104)[1])**3))
        else:put('tray'+str(i),tile*C(.97-.17*(1-v)**3))
def fabric():
    for i,tint in enumerate([(194,40,80),(244,128,28),(86,162,61),(37,122,184)]):
        w,h=360,216
        u,v=grid(w,h)
        # Each stripe runs from the crown to the tip of one scallop
        x=u*11
        s=x%1
        c=mix(rgb((251,219,157)),rgb(tint),clamp((np.cos(x*pi-pi*.5)+.03)*16+.5))
        q=2*s-1
        dis=1-v
        hem=spot((dis-.045)/.007)+.46*spot((dis-.073)/.005)
        fold=np.sin(x*2*pi-.7)*.06+np.sin(x*4*pi)*.024+.055*np.cos(x*.6-.5)
        r=.04*noise(u,11,66)+.025*noise(u,3,34)+.018*noise(u,1)
        L=1.04+.14*spot((v-.67)/.23)-.36*spot((v-.03)/.26)+fold+r
        L-=.22*spot((v-.96)/.14)+.1*abs(q)**8+.048*np.sin(x*5+v*3)
        L+=.11*spot((v-.797)/.019)
        L-=.17*spot((v-.839)/.037)
        L+=.012*np.sin(v*658+u*50)+.02*np.cos(u*888+v*40)
        L+=.045*spot((abs(q)-.89)/.03)
        L-=.24*spot((v-.17)/.36)*(2*u-1)**4
        L-=.4*spot((u-.5)/.205)*spot((v-.717)/.235)
        L-=.11*spot((v-.50+.21*(u*2-1)**2)/.022)
        c=c*C(L)+C(hem)*rgb((61,60,40))+C(spot((v-.936)/.09))*rgb((12,4,4))
        c+=C((2*u-1)**8*spot((v-.82)/.22))*rgb((49,35,18))
        put('canvas'+str(i),c)
    u,v=grid(172,100)
    x=u*12
    L=spot((v-.44)/.36)
    r=abs(x%1-.5)
    yellow=mix(rgb((205,66,8)),rgb((255,211,42)),np.sin(v*pi)**.6)
    yellow+=C(L**1.8+(1-r*2)*.16)*rgb((95,66,144))
    yellow-=C((.27+.73*(1-L))*spot((r-.5)/.066))*rgb((120,78,27))
    yellow+=C(spot((r-.405)/.05))*rgb((27,19,16))
    put('lamp',yellow)
    # Horizontal swatches for swept profiles. Texture includes sky and warm ground bounce.
    colors={'iron':(43,66,70),'brass':(207,125,36),'gold':(255,179,51),'pine':(138,67,34),'shadow':(81,37,29),'stone':(143,89,66),'border':(104,59,50),'line':(63,46,50),'red':(195,36,25),'ivory':(238,210,165),'pot':(187,71,27),'leaf':(86,117,21),'pink':(229,68,111),'blue':(35,99,143),'green':(62,126,43),'amber':(241,112,17),'plum':(122,40,92)}
    # Glazed pier fillets and gently weathered lengthwise bands
    u,v=grid(248,39)
    col=rgb((141,88,70))+C(brush(u)*7+noise(u,27,3)*7)
    L=.91-.16*v+.22*spot((v-.08)/.05)-.17*spot((v-.89)/.055)
    L-=.23*(2*u-1)**8
    put('rail',col*C(L))
    u,v=grid(79,146)
    col=rgb((142,88,68))+C(brush(u)*8+noise(u,5,31)*4)
    L=1.04-.22*v-.41*v**6-.27*(1-v)**8+.13*spot((u-.82)/.11)-.15*(2*u-1)**8
    put('pier',col*C(L)+rgb((4,1,11)))
    for key,tint in colors.items():
        w,h=(86,74) if key in ('stone','pine','border','iron','shadow','brass','gold') else (52,44)
        u,v=grid(w,h)
        metal=key in ['iron','brass','gold']
        L=1-.48*np.sin(2*pi*u+.7)+.12*np.cos(4*pi*u)-.23*v-.24*v**6
        L+=.25*spot((u-.825)/.044)+.1*spot((u-.865)/.01)
        if key in ('pine','shadow'):
            L+=noise(u,2,19)*.12+noise(u,7,15)*.09
        a=C(L+.077*brush(u))*rgb(tint)+rgb((5,2,6))
        if key in ('leaf','green','pot','amber','ivory','pink'):
            a*=C(1-.32*v**2-.36*spot(u/.4))
        if key=='stone':
            a*=C(.98-.35*v**4-.17*(1-v)**5+.044*noise(u,3))
            a+=rgb((2,2,9))
        if metal:a+=C(spot((u-.8)/.038)+.61*spot((u-.47)/.038))*rgb((55,43,27))
        put(key,a)
        if key in ('red','ivory'):
            # Scuffed and banded paint for the two goal frames
            band=clamp(spot(v/.041)+spot((1-v)/.051)+.28*clamp(noise(u,3)-.5))
            a=mix(a,rgb(tint)+C(brush(u)*8),.49+.23*spot(u/.32))
            put('bar'+key,mix(a,a*.7+rgb((4,0,0)),band))
def pack():
    area=sum((a.width+10)*(a.height+10) for a in bank.values())
    print('area',area/2048**2)
    out=Image.new('RGB',(2048,2048))
    for order in (lambda w,h:max(w,h),lambda w,h:w*h,lambda w,h:h,lambda w,h:w):
        slots=[(0,0,2048,2048)]
        rect={}
        for key in sorted(bank,key=lambda k:-order(*bank[k].size)):
            a=bank[key]
            w,h=a.width+10,a.height+10
            candidates=[(min(W-w,H-h),max(W-w,H-h),y,x) for x,y,W,H in slots if W>=w and H>=h]
            if not candidates:break
            _,_,y,x=min(candidates)
            rect[key]=[x+5,y+5,w-10,h-10]
            new=[]
            for X,Y,W,H in slots:
                if X+W<=x or X>=x+w or Y+H<=y or Y>=y+h:
                    new.append((X,Y,W,H))
                    continue
                if X<x:new.append((X,Y,x-X,H))
                if Y<y:new.append((X,Y,W,y-Y))
                if X+W>x+w:new.append((x+w,Y,X+W-x-w,H))
                if Y+H>y+h:new.append((X,y+h,W,Y+H-y-h))
            slots=[(X,Y,W,H) for X,Y,W,H in set(new) if not any(i<=X and j<=Y and i+s>=X+W and j+t>=Y+H and (i,j,s,t)!=(X,Y,W,H) for i,j,s,t in new)]
        else:break
    else:raise ValueError('Packing failed')
    for k,(x,y,w,h) in rect.items():
        out.paste(Image.fromarray(np.pad(np.asarray(bank[k]),((5,5),(5,5),(0,0)),mode='edge')),(x-5,y-5))
    out.save('tmp/ClosingTime.jpg', quality=97, subsampling=0,optimize=True)
    out.resize((1024,1024)).save('tmp/map.png')
    json.dump(dict(uv=rect,shape=info),open('tmp/atlas.json','w'))
if __name__=='__main__':
    put('floor',floor(1614,1076))
    football(278)
    facade()
    timber()
    fabric()
    pack()
