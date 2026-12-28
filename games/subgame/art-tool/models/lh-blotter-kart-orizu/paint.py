from form import *
def main(tris,nor,tex,names,tree,rect):
    data=np.zeros((1024,1024,9))
    for j,(uv,t,n) in enumerate(zip(tex,tris,nor)):
        a,b,c=uv.astype(float)*1024-.5
        lo=np.ceil(np.minimum(a,np.minimum(b,c))).astype(int)
        hi=np.floor(np.maximum(a,np.maximum(b,c))).astype(int)
        y,x=np.mgrid[lo[1]:hi[1]+1,lo[0]:hi[0]+1]
        ab,ac=b-a,c-a
        det=ab[0]*ac[1]-ac[0]*ab[1]
        if abs(det)<1e-5:print('flat uv',names[j]);continue
        w1=((x-a[0])*ac[1]-(y-a[1])*ac[0])/det
        w2=((y-a[1])*ab[0]-(x-a[0])*ab[1])/det
        w=np.stack([1-w1-w2,w1,w2],-1)
        mask=w.min(-1)>=-1e-6
        v=w[mask]
        if not len(v):continue
        pos=(y[mask],x[mask])
        data[pos]=np.column_stack([v@t,v@n,np.ones(len(v)),x[mask],y[mask]])
    occ=occlusion(data,tree)
    tex=np.zeros((1024,1024,3))
    for name,(x,y,w,h,r) in rect.items():
        dat=data[1024-y-h:1024-y,x:x+w]
        mask=dat[:,:,6]>0
        vert=dat[mask]
        if not len(vert):continue
        u=(vert[:,7]+.5-x)/w;v=(1024-vert[:,8]-.5-y)/h
        if r:u,v=v,u
        N=vert[:,3:6]
        N/=np.maximum(np.linalg.norm(N,axis=1)[:,None],1e-8)
        tex[1024-y-h:1024-y,x:x+w][mask]=paint(name,vert[:,:3],N,u,v,occ[1024-y-h:1024-y,x:x+w][mask])
    mask=data[:,:,6]>0
    for j in range(5):
        total=np.zeros_like(tex);count=np.zeros_like(mask,dtype=float)
        for a,b in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(-1,-1),(1,-1),(-1,1)]:
            total+=np.roll(tex,(a,b),(0,1))
            count+=np.roll(mask,(a,b),(0,1))
        use=(~mask)&(count>0)
        tex[use]=total[use]/count[use,None]
        mask|=use
    return np.clip(tex,0,255)
def blur(a,d):
    for axis in (0,1):
        a=sum(np.roll(a,i,axis) for i in range(-d,d+1))/(2*d+1)
    return a
def occlusion(data,tree):
    import hashlib,os
    # ambient contact in the bind pose, with a short falloff for moving parts
    fn='tmp/occlusion-'+hashlib.sha256(data).hexdigest()[:12]+'.npy'
    if os.path.exists(fn):return np.load(fn)
    k=44
    q=np.arange(k)
    z=1-2*(q+.5)/k
    phi=2.399963*q
    a=np.stack((np.sqrt(1-z*z)*np.cos(phi),np.sqrt(1-z*z)*np.sin(phi),z),-1)
    valid=data[:,:,6]>0
    mask=np.zeros_like(valid)
    mask[1::3,1::3]=valid[1::3,1::3]
    p=data[mask]
    n=p[:,3:6]
    n/=np.maximum(np.linalg.norm(n,axis=1)[:,None],1e-8)
    start=p[:,:3]+n*1.7
    occ=np.zeros(len(p))
    for d in a:
        weights=n@d
        for i in np.flatnonzero(weights>.07):
            dist=tree.ray_cast(start[i],d,325)[3]
            if dist is not None:
                occ[i]+=weights[i]*(1-dist/325)**2
    result=np.zeros_like(valid,dtype=float)
    result[mask]=occ*4/k
    result=blur(blur(result,2),2)/np.maximum(blur(blur(mask*1.,2),2),.001)
    np.save(fn,result)
    return result
def clamp(x):
    return np.clip(x,0,1)
def smooth(a,b,x):
    t=clamp((x-a)/(b-a))
    return t*t*(3-2*t)
def gauss(x):return np.exp(-x*x)
def mix(a,b,t):
    t=clamp(t)[...,None]
    return a*(1-t)+t*b
def bands(t,keys,colors):
    return np.stack([np.interp(t,keys,values) for values in zip(*colors)],-1)
def inside(d,aa=1.35):
    return smooth(aa,-aa,d)
def light(k,c):return np.array(c)*k[...,None]
def ellipse(x,y,w,h):return (np.hypot(x/w,y/h)-1)*min(w,h)
def diamond(x,y,w,h):return (abs(x)/w+abs(y)/h-1)*min(w,h)
def petal(x,y,r,phase=0):
    a=np.arctan2(x,y)+phase
    t=(a+pi/5)%(2*pi/5)-pi/5
    l=np.hypot(x,y)/r
    u=abs(np.sin(t))*l
    v=np.cos(t)*l
    d=ellipse(u,v-.513,.312,.51)
    d=np.maximum(d,.125-u*1.38-(1-v))
    return d*r
def paint(name,pts,N,u,v,ao):
    tag=tags[name];x,y,z=pts.T;nx,ny,nz=N.T
    side=np.sign(x)
    X=abs(x)
    # Painted lights: warm upper left wash, secondary cool light from behind
    l=clamp(.54+.44*nz-.16*nx-.075*ny)-.45*ao
    t=clamp(l)
    def ramp(dark,mid,top,h=t):
        return bands(h,[0,.52,1],[dark,mid,top])
    paper=ramp([147,93,114],[250,220,213],[255,254,240])
    robe=ramp([147,65,94],[255,179,190],[255,238,226])
    red=ramp([103,11,43],[232,36,48],[255,85,49])
    pink=ramp([113,24,72],[227,58,114],[255,141,164])
    plum=ramp([32,16,40],[65,36,60],[133,73,98])
    gold=ramp([132,47,29],[250,153,42],[255,233,125])
    snow=np.array([255,251,221])
    ink=np.array([77,19,41])
    shine=gauss((nx+.51)*5)*gauss((nz-.71)*5)
    c=paper.copy()
    def dab(mask,col):
        nonlocal c
        c=mix(c,col,mask)
    def add(mask,col):
        nonlocal c
        c+=light(mask,col)
    def gilt(d,width,aa=2):
        # Raised foil or metal inlay. d is signed distance from the center.
        dab(inside(abs(d)-width-4,aa+1),[112,39,40])
        dab(inside(abs(d)-width,aa),gold+[9,14,15])
        dab(inside(abs(d+width*.49)-width*.27,aa),snow)
    def seam(d,w,bright=True,aa=1.8):
        add(gauss(d/w),[-44,-51,-46])
        if bright:add(gauss((d-w*1.25)/w),[34,39,33])
    def blossom(px,py,size,rot=0,petals=None,heart=None,aa=1.7):
        petals=paper if petals is None else petals
        heart=pink if heart is None else heart
        d=petal(px,py,size,rot)
        dab(inside(d,aa),petals)
        a=(np.arctan2(px,py)+rot+pi/5)%(2*pi/5)-pi/5
        r=np.hypot(px,py)/size
        dab(inside((r*(.56-abs(a))-.085+.12*r)*size,aa)*smooth(.78,.24,r),heart)
        dab(inside((r-.117)*size,aa),heart)
    if tag=='head':
        # Keep eyes legible across the cheek plane in profile as well as head-on.
        f=abs(u-.5)*2*pi
        H=z
        # origami fold from crown around temple
        seam((f-1.072)*266+(H-1310)*.25,2.3)
        seam((f-2.38)*240-(H-1310)*.28,2.5)
        add(gauss((H-1236-20*np.sin(f))/4)*smooth(.59,1,f),[17,20,16])
        add(gauss((H-1232-20*np.sin(f))/5)*smooth(.59,1,f),[-8,-14,-11])
        add(gauss((f-.36)/.5)*gauss((z-1240)/140),[15,9,7])
        add(gauss((z-1423)/29)*gauss((x+91)/84)*smooth(60,-6,y),[11,16,16])
        # Two strokes of vermilion lacquer meet at the bridge of the beak.
        b=H-1325-X*1.12
        d=np.maximum(np.maximum(-b,b-85),y-113+X*.18)
        add(gauss((d-2)/6),[-8,-40,-32])
        dab(inside(d,2),red)
        dab(inside(d+7,2),ramp([178,24,53],[254,38,40],[255,75,49]))
        add(gauss((d+6)/2.6),[16,66,55])
        add(gauss(x/2.7)*inside(d),[28,57,26])
        # Back has a smaller painted feather chevron
        q=H-1210-X*.68
        back=smooth(235,340,y)
        add(gauss(q/4)*back,[22,23,20])
        add(gauss((q+5)/7)*back,[-14,-15,-9])
        # cheeks
        a=(f-.918)*250
        b=z-1233-.07*a
        dab(gauss(a/72)*gauss(b/48)*.62,[255,124,131])
        dab(inside(ellipse(a,b,54,26),3)*.78,[255,106,124])
        for k in [-1,0,1]:
            add(gauss((a-k*13-b*.3)/3)*gauss(b/8),[14,52,53])
        # Inked eyes, arched upper lid and reflected amber under the pupil
        a=(f-.61)*259
        b=H-1297+a*.065
        d=ellipse(a,b,47.5,59)
        dab(inside(d-3,7)*.65,[177,76,74])
        dab(gauss((d-3)/2.5)*smooth(0,-48,b),[255,250,208])
        dab(inside(d,1.9),[43,19,37])
        dab(inside(ellipse(a,b+4,40,50),2),bands(b,[-56,-34,4,25],[[255,161,52],[144,67,31],[65,28,33],[32,19,39]]))
        dab(inside(ellipse(a,b-10,33,42),2),[34,19,37])
        dab(gauss(ellipse(a,b+8,31,33)/4)*smooth(-28,-42,b),[255,188,68])
        dab(inside(ellipse(a+side*14,b-22,12,14),1.8),[255,255,249])
        dab(inside(ellipse(a-side*18,b+19,5,5),2),[255,226,199])
        # calligraphic brows, rounded low inner point and wider outer end
        a=(f-.625)*245
        b=H-1365-.465*a+.0016*a*a-4*side
        path=np.maximum(abs(b)-(12+.068*a),np.maximum(-a-69-b*.48,a-65+b*.32))
        path=np.minimum(path,ellipse(a+64,b,9,8))
        dab(inside(path-3,5)*.5,[147,60,62])
        dab(inside(path,1.9),[48,19,35])
        dab(inside(path+4,2)*smooth(-10,10,b),[119,55,39])
        add(gauss((b-6)/2)*inside(path+5),[16,8,3])
    elif tag=='hinge':
        c=paper
        q=(v-.32)*85+21*np.cos((u-.375)*pi*4)
        add(gauss(q/5),[-72,-91,-67])
        dab(inside(-q,2),red)
        add(gauss((q-4)/4),[49,34,11])
    elif tag=='bill':
        c=ramp([167,27,19],[248,68,29],[255,146,45])
        r=abs(u-.4)
        add(gauss(r*63),[25,89,65])
        dab(inside(ellipse((r-.229)*168,(v-.19)*142,3.5,8)),[148,37,16])
        add(gauss((r-.37)*40),[41,50,17])
        dab(inside(.81-u,.009),[91,14,36])
        add(gauss((v-.03)*23),[-10,-35,-15])
    elif tag=='mouth':
        c=ramp([143,25,34],[247,62,25],[255,136,39])
        dab(inside(.61-u,.012)*inside(u-.99,.009),[99,9,40])
        tongue=ellipse(x,z-1197,28,17)
        dab(inside(tongue,1.6)*inside(.61-u,.01)*inside(u-.99,.01),[255,83,103])
        add(gauss((x+8)/13)*gauss((z-1204)/6)*inside(.61-u,.01),[38,31,22])
        add(gauss((u-.2)*38),[43,27,23])
    elif tag=='crest':
        q=v-.54-.065*np.cos(4*pi*u)
        dab(inside(-q,.008),red)
        add(gauss((q+.025)*93),[18,19,25])
        add(gauss(q*95),[-24,-44,-52])
        add(gauss((q-.024)*73),[37,67,48])
        seam(((u-.125)% .5-.25)*411,3)
        add(gauss(((u-.125)%.5-.25)*8),[16,11,14])
    elif tag=='neck':
        d=z-0.11*(y-220)
        dab(smooth(1016,1012,d),red)
        add(gauss((d-1017)/3),[37,23,21])
        add(gauss((d-1008)/3),[34,53,22])
        seam((d-988+nx*9),3.5)
        dab(inside(d-974,2),pink)
    elif tag in ('ribbon','knot'):
        c=red
        add(gauss((u%.5-.24)*36),[37,67,36])
        add(gauss((u%.5-.305)*12),[-22,-15,-12])
        if tag=='ribbon':
            dab(gauss((v-.72+.09*np.cos(u*pi*4))*100),[255,178,63])
    elif tag=='robe':
        c=robe
        a=(u-.5)*2*pi
        # Crossing lapels on kimono, and obi.
        d=(z-795)-abs(x+9)*1.12
        front=smooth(213,162,y)
        dab(inside(-d)*front,paper)
        dab(inside(abs(d)-31)*front,pink)
        seam(d+32,4)
        gilt(np.where(y<176,d-27,200),5)
        dab(inside(z-751),pink)
        seam(z-751,5)
        gilt(z-730,4)
        dab(inside(z-657),robe)
        seam(z-656,4)
        seam((z-738-abs(x)*.48),5)
    elif tag=='sleeve':
        c=robe
        add(gauss((u-.64)/.055)*gauss((v-.545)/.28),[12,9,5])
        seam((v-.083)*385,4)
        # gathered elbow with tapered wrinkle
        for i in range(3):
            q=(u-.24-i*.22)
            r=(v-.4-i*.108-.08*np.sin(q*12))*491
            m=gauss(q*8)
            add(m*gauss(r/6),[-36,-59,-53])
            add(m*gauss((r-12)/10),[23,27,17])
        d=(v-.812)*550
        dab(inside(-d-20,2),pink)
        dab(inside(-d+25,2),ramp([63,16,48],[148,40,68],[229,81,98]))
        seam(d+23,4)
        gilt(d-10,7)
        add(gauss((d+11)/4),[29,46,39])
        blossom((u-.756)*595,(v-.648)*520,48,.3,pink,robe)
    elif tag in ('hand','thumb'):
        c=ramp([142,26,66],[244,71,111],[255,152,163])
        if tag=='hand':
            tt=(z-820)*.8-(y+200)*.6+3*np.sin(v*14)
            active=smooth(.38,.65,v)*smooth(.42,.65,u)
            for i in [-20,19]:
                d=tt-i+7*np.sin(v*7)
                add(active*gauss(d/3.6),[-113,-74,-42])
                add(active*gauss((d+6)/6),[22,39,21])
            add(gauss((v-.7)/.1)*gauss((u-.73)/.08),[32,24,23])
            for finger in (-36,2,40):
                add(gauss((tt-finger)/10)*gauss((u-.754)/.091)*gauss((v-.69)/.16),[30,46,40])
            gilt((v-.073)*205,5,1.4)
        else:add(gauss((v-.78)*11),[16,15,14])
    elif tag=='tail':
        c=pink
        e=((u-.1+.25)%.5-.25)*412
        add(np.sign(e),[4,15,9])
        seam(e,3)
        add(gauss(e/5),[32,41,16])
        gilt((v-.75)*684+abs(e)*.68,6)
        add(gauss((v-.99)*7),[14,25,17])
        edge=abs((u-.1+.5)%1-.5)*425
        # inverse folds where the tail opens out from the sash
        a=(v-.42)*610+edge*1.84
        dab(inside(a,2)*.64,pink+[18,29,21])
        add(gauss((a+4)/7),[34,46,30])
        add(gauss((a-5)/7),[-19,-24,-24])
        gilt((v-.68)*695+abs(e)*.73,3.8)
        da=diamond(e,(v-.59)*618,11,32)
        dab(inside(da,2),gold)
        add(gauss(e/5)*gauss((v-.43)/.38),[28,38,25])
    elif tag in ('wing','lining','fore','return'):
        # angular pink paper shades, dark underside, folded lip with warm foil
        if tag=='wing':
            c=bands(v,[0,.052,.072,.17,.28,.30,.76,.87,.96,1],
              [[101,32,64],[166,36,77],[235,57,105],[242,66,110],[247,91,126],[255,131,151],[240,49,100],[222,36,86],[253,95,131],[255,131,135]])
            add((u-.48),[-12,-27,1])
            add(nx,[8,6,6])
            # reflected triangular planes
            q=(v-.28-(1-u)*.23)
            add(smooth(.006,-.006,q)*smooth(.15,.28,v),[-9,-22,-13])
            add(gauss(q*140)*smooth(.15,.28,v),[26,38,35])
            d=(v-.93)*510
            gilt(d,11,2.35)
            add(gauss((v-.96)*125),[31,54,41])
            add(gauss((u-.94)*115),[29,35,39])
            # Fold line and tiny piping along back diagonal edge
            add(gauss((u-.994)*147),[31,46,29])
            add(gauss((u-.98)*91),[-11,-26,-14])
            add(gauss((u-.11)*8)*gauss((v-.45)*4),[12,22,13])
            # scattering of sakura
            for px,py,r,rot in [(465,620,113,.18),(190,543,64,-.5),(312,660,24,.1)]:
                a=y-px;b=z-py
                dab(inside(petal(a-2,b+6,r,rot),3)*.52,[161,18,76])
                blossom(a,b,r,rot,bands(b/r,[-1,1],[[255,185,195],[255,243,215]]),[216,40,83],2.6)
                if r>55:
                    dab(inside(np.hypot(a,b)-r*.071,2.2),[255,192,51])
            for px,py,w in [(32,578,19),(105,625,11),(634,663,17),(376,477,15)]:
                a=y-px;b=z-py
                dab(inside(ellipse(a*.83-b*.54,a*.54+b*.83,w,w*.55),2.3),[255,211,188])
        elif tag=='lining':
            c=bands(v,[0,.05,.08,.2,.88,1],[[255,140,135],[215,47,80],[145,22,70],[255,118,141],[189,41,85],[114,14,51]])
            gilt((v-.042)*620,12,4)
        elif tag=='return':
            c=bands(u,[0,.12,.26,.55,.94,1],[[255,146,156],[255,111,135],[246,58,91],[198,46,84],[130,28,61],[218,39,79]])
            add(gauss((u-.145)*28),[54,69,62])
            gilt((v-.921)*482,13,3)
        else:
            c=mix(pink,red,.35)
            add(gauss((u-.1)*24),[45,63,42])
            gilt((v-.925)*454,12,3)
    elif tag=='fan':
        # cream reverse folds emerging from the deeply pink wing
        c=paper
        a=u%.25
        add(gauss((a-.012)*78),[34,45,43])
        add(gauss((a-.23)*27),[-12,-21,-13])
        d=(v-.55)*440+(a-.12)*147
        add(gauss((d+5)/7),[-14,-22,-12])
        gilt(d,6,2)
        dab(inside(-d+10,2),mix(paper,pink,.16))
    elif tag in ('hood','nose','dash'):
        # subtle cream centre facets
        a=X/(.6*(y+1071)+22)
        add(smooth(.64,.656,a)*smooth(-980,-790,y),[-4,-12,-13])
        add(gauss((a-.65)*73),[29,43,39])
        add(gauss(x/7),[22,33,33])
        add(smooth(.03,.01,u)+smooth(.97,.99,u),[-18,-24,-17])
        add(gauss((y+398)*.068),[25,29,22])
        # folded dart on the bonnet
        h=y+948
        d=np.maximum(X-.535*h,np.minimum(.72*(h-474)+X,.95*(h-367)-.46*X))
        d=np.maximum(d,h-466)
        dab(inside(d-11,6)*.67,[111,26,49])
        dab(inside(d-4,3),gold)
        dart=bands(x,[-224,-140,-9,0,10,139,210],[[207,33,89],[251,79,113],[255,119,132],[255,193,157],[241,48,91],[213,35,84],[242,70,88]])
        dart+=light(inside(abs(X-.245*h)-4,2),[22,47,36])
        dab(inside(d,2),dart)
        add(gauss((d+7)/4),[34,69,45])
        if tag=='dash':
            dab(smooth(.69,.93,v),plum)
            gilt((v-.758)*159,6,2)
    elif tag in ('seat','deck'):
        a=np.minimum(289-X,np.minimum(555-y,y+213))
        dab(inside(-a-11,4),[100,32,60])
        dab(inside(-a-2,3),gold)
        mat=bands(a,[5,13,26,56,180],[[99,39,58],[237,81,106],[208,49,90],[148,36,74],[79,29,55]])
        dab(inside(-a+6,4),mat)
        add(gauss((a-21)/6),[24,42,46])
        seam((a-44),5)
        if tag=='seat':
            d=np.hypot(x,(y-247)*1.05)
            add(smooth(225,100,d),[-32,-19,-13])
        add(gauss((y-636)/8),[27,37,26])
        seam((y-701),5)
    elif tag=='sill':
        add(smooth(.2,.34,u),[-9,-17,-9])
        add(gauss((u-.09)/.046),[18,34,26])
        add(gauss((u-.57)/.05),[-15,-19,-18])
    elif tag=='envelope':
        # folded envelope, gold leaf edging, lacquered wax impression with a sakura
        b=z-607
        q=b-abs(x)*.705+89
        r=b+abs(x)*.61-41
        c=bands(z,[409,605,813],[[221,167,165],[255,233,212],[255,239,221]])
        add(x/369,[-10,-20,-16])
        add(gauss((r-7)/20),[-60,-66,-44])
        dab(inside(r,2),bands(z,[410,681],[[241,200,191],[255,240,223]]))
        add(gauss((r+6)/4.5),[25,42,30])
        add(gauss((q+13)/24),[-71,-89,-73])
        dab(inside(-q,2.3),bands(q,[0,260],[[247,187,171],[255,250,233]]))
        gilt(q+1,8)
        add(gauss((q-18)/7),[16,36,25])
        add(gauss((X-377)/6),[38,43,42])
        add(gauss((z-798)/7),[21,24,22])
        add(gauss((z-416)/6),[29,39,45])
        r=np.hypot(x,b)
        a=np.arctan2(b,x)
        d=r-146+3*np.cos(a*6)+2.7*np.sin(11*a+.6)
        dab(inside(np.hypot(x-4,b+15)-152,16)*.84,[98,37,54])
        hi=np.sin(a-.34)
        wax=bands(d,[-145,-58,-38,-30,-25,-12,-4,0],[[221,46,32],[194,22,25],[153,10,32],[118,8,33],[217,36,39],[232,31,30],[190,19,20],[125,18,33]])
        wax+=light(hi*gauss((d+10)/9),[62,87,60])
        wax+=light(gauss((d+11)/3)*gauss((a-1.94)/.75),[35,135,124])
        wax-=light(hi*gauss((d+34)/4),[44,60,40])
        wax+=light(gauss((a+1.31)/.67)*gauss((d+37)/4),[68,74,60])
        dab(inside(d,2.2),wax)
        p=petal(x,b,101)
        dab(inside(petal(x-2,b+6,101)-5,2),[110,22,22])
        dab(inside(p-4,2),bands(b,[-105,-60,27,80,105],[[157,42,13],[255,218,87],[220,103,18],[255,212,62],[255,247,188]]))
        blossom(x,b,97,0,bands(b,[-96,72],[[255,177,72],[255,247,185]]),[223,82,22])
        dab(inside(r-14,2),[184,29,23])
        dab(inside(r-8,2),[255,200,45])
    elif tag in ('base','bumper','top','lip','floor','bottom'):
        c=bands(z,[230,239,249,265,304,328,352,365],[[17,13,33],[37,31,51],[68,54,69],[44,39,62],[46,39,60],[55,50,70],[93,83,106],[46,36,56]])
        if tag in ['lip','bottom']:c[:]=[49,30,52]
        if tag in ['bumper','base','top']:
            # brushed nickel with a sharp studio reflection
            stripe=gauss((X-351)/64)+.49*gauss((X-99)/147)+.9*gauss((X-416)/12)
            silver=bands(z,[230,239,252,273,294,314,340,355,365],[[79,58,79],[127,126,151],[228,212,211],[132,125,148],[152,146,163],[240,221,216],[250,246,222],[181,163,164],[101,87,115]])
            silver+=light(stripe,[52,56,59])
            steel=smooth(744,752,abs(y))
            if tag=='top':
                silver=np.tile([179.,167.,174.],(len(y),1))+light(stripe,[60,62,66])
            dab(steel,silver)
            add(gauss((abs(y)-749)/7),[-49,-40,-38])
            add(gauss((abs(y)-821)/6),[18,28,25])
            if tag=='bumper':
                r=np.hypot(X-411,z-300)
                dab(inside(r-19,3),[255,244,233])
                dab(inside(r-16,2),[72,61,73])
                dab(inside(r-11,2),silver)
                add(gauss((z-301-x*.0)/2)*inside(r-8),[-42,-36,-49])
    elif tag in ('rim','hub','post','shaft','grommet'):
        c=plum*.86
        add(gauss((nz-.8)/.17),[28,18,32])
        if tag=='rim':
            add(gauss((u-.707)/.034),[36,37,44])
            add(gauss((u-.274)/.04),[35,22,29])
            gilt((np.minimum(v,1-v)-.045)*900,7,2)
        if tag=='hub':
            gilt((v-.7)*177,8,3)
        if tag=='grommet':
            c=gold
    grain=np.random.default_rng(499).normal(0,1.38,len(x))
    add(grain,[1,1,.94])
    add(shine,[14,14,14])
    # occlusion tint and ink bleed
    c*=1-ao[:,None]*[.32,.38,.25]
    return c
