# Colours here are in sRGB (0..255). The two original design paintings are
# sampled directly at features, with gradients in between and around seams.
def source(fn):
    a=bpy.data.images.load(path(fn))
    out=np.empty(a.size[0]*a.size[1]*4,dtype='f')
    a.pixels.foreach_get(out)
    return out.reshape(a.size[1],a.size[0],4)[::-1,:,:3]*255
portrait=source('portrait.png')
turn=source('concept.png')
def col(v):return np.asarray(v,dtype='f')
def A(t):return np.asarray(t)[...,None]
def clamp(x):return np.clip(x,0,1)
def sm(l,h,x):
    x=clamp((x-l)/(h-l))
    return x*x*(3-2*x)
def ga(x):return np.exp(-x*x)
def lerp(a,b,t):return a+(col(b)-a)*A(clamp(t))
def mult(c,l):return col(c)*A(l)
def sample(image,x,y):
    x=np.clip(x,0,image.shape[1]-1.01);y=np.clip(y,0,image.shape[0]-1.01)
    i=x.astype(int);j=y.astype(int)
    return lerp(lerp(image[j,i],image[j,i+1],x-i),lerp(image[j+1,i],image[j+1,i+1],x-i),y-j)
def repeat(u):return (u+.5)%1-.5
def shade(c,f):return col(c)*A(1+f)+A(f)*[6,8,3]
def paint(name,x,y,z,nx,ny,nz,ao,u,v):
    sn=np.sin;cs=np.cos;ar=np.arctan2
    phi=ar(x,-y)
    ax=abs(x)
    grain=sn(x*1.314+y*2.21+z*.113)*sn(y*1.524+z*2.451+x*.213)
    weave=sn(x*1.37+y*.67+z*1.49)*sn(z*1.21-x*1.71-y*1.35)
    brush=sn(x*.219+y*.138+z*.118)*sn(y*.068-z*.172+x*.014)
    speck=.014*grain+.009*brush
    sun=clamp(.54+.45*nz-.23*ny-.21*nx)
    lit=(sun-.59)*.47+.05*sn(z*.024+x*.008+y*.018)
    skin=[189,88,50];pink=[248,120,165];plum=[125,40,79];berry=[189,31,80]
    ochre=[255,182,43]
    fabric=.021*weave+speck
    factor=lit+fabric
    occ=.76
    if name.startswith('tack'):
        c=mult([184,110,20] if name.startswith(('tackTie','tackCloth')) else [144,17,56],.91+lit)
    elif name=='face':
        yy=953-697*v
        xx=633+x*2.125
        yy=yy+sm(480,255,yy)*37*(ax/132)**2
        yy=np.minimum(yy,948-85*(ax/115)**2.4)
        c=sample(portrait,xx,yy)
        # continue the swept curl underneath the kerchief edge
        # Paint away the reference pin. Extend hair under the actual relief.
        capmask=sm(455,432,yy)*sm(65,94,c[:,1])*sm(.526,.606,c[:,1]/(1+c[:,0]))
        rmask=sm(402+(xx-813)*.43,378+(xx-813)*.43,yy)*sm(699,788,xx)
        rmask=np.maximum(rmask,sm(-18,-1,c[:,2]-c[:,1])*sm(696,820,xx)*sm(491,416,yy))
        c=lerp(c,shade([57,27,21],.086*sn(.7*x+.1*yy)),np.maximum(capmask,rmask))
        c=lerp(c,[42,20,18],sm(296,255,yy)*.7)
        c=lerp(c,[54,24,19],sm(420,390,yy)*sm(.30,.49,c[:,1]/(1+c[:,0]))*sm(1.8,2.4,c[:,1]/(1+c[:,2]))*sm(52,91,ax))
        factor=(sun-.67)*.103+speck*.37+.018*ny
        occ=.35
    elif name=='jaw':
        c=lerp([143,62,36],[46,20,24],sm(.55,1.08,abs(phi))*sm(60,87,np.hypot(x,y)))
        factor=lit*.5-.03
    elif name=='locks':
        # Alternating velvet ribbons of warm and cool highlight follow locks
        t=np.minimum(u,1-u)*22
        f=t+.30*sn(v*10+t*.74)+.17*sn(v*16+t*.4)+.6*v
        swirl=sn(2.32*f+sn(t*.64+v*3))
        groove=ga((swirl+1)*4)
        ribbon=clamp(.52+.41*swirl+.17*cs(5*f+v*3))
        shine=ga((v-.35+.09*sn(f*1.4))/.134)+.83*ga((v-.676+.06*sn(f*1.31))/.123)
        c=lerp([40,17,24],[119,56,41],ribbon*(.42+.64*shine))
        c+=mult([28,17,11],(sn(11*f)+.56*sn(f*27+v*2)+.26*sn(f*47+sn(v*5)))*(.15+.43*shine)*ribbon)
        c=lerp(c,[36,15,20],groove*.54)
        # ear within the soft recess of the side waves
        eu=(t-4.51)/1.04
        ev=(v-.551)/.128
        rad=eu**2+(ev+.12*eu)**2
        ear=sample(portrait,1040+eu*43,683-ev*65)
        c=lerp(c,[35,12,18],ga(rad*.52)*.84)
        c=lerp(c,ear,sm(1.03,.85,rad))
        factor=speck+lit*.64-.16*ga((v-1)/.14)
        occ=.46
    elif name=='wrap':
        # sunshine on cloth, pinched radial folds, printed dots
        a=phi
        s=v+.008*sn(a*6)
        pleat=cs(12*a+v*4+sn(6*a-3*v))*sm(.36,2.8,abs(a))
        fold=ga((s-.277)/.04)
        c=lerp([218,130,23],[255,206,55],clamp(.25+.75*sun+v*.12))
        c=lerp(c,[255,235,146],ga((s-.173)/.049)*.32)
        c=lerp(c,[164,82,13],.38*fold+.37*sm(.12,.01,s))
        c=lerp(c,[255,238,164],.50*ga((z-1505)/52))
        c=lerp(c,[176,82,12],((1-pleat)*.5)**3*.51*ga((v-.41)/.29))
        c+=mult([20,14,6],ga((s-.457)/.18)*pleat)
        # Project the repeat on the cap as seen from above
        b=(x+y*.28)/54;d=(y-x*.28)/54
        dots=repeat(b)**2+repeat(d)**2
        c=lerp(c,[255,252,195],.72*sm(.013,.004,dots)*sm(.42,.54,v))
        factor=fabric+.024*sn(z*.15+2*phi)+.021*cs(a*28+v*17)
    elif name.endswith('bloom'):
        dx=(u-.5)*196;dy=(v-.5)*196
        r=np.hypot(dx,dy)
        f=ar(dy,dx)-pi/2-.09
        a=repeat(f*3/pi)
        value=.48+.54*ga(a/.34)-.36*ga((r-32)/19)
        c=lerp([131,8,51],[255,59,115],value)
        c=lerp(c,[255,140,166],.45*ga((r-78)/16)*ga((a+.10)/.31))
        c+=mult([9,8,6],sn(a*72+sn(.2*r))*.75+sn(a*49+.14*r)*.49)
        core=sample(portrait,955+dx*2,248-dy*2)
        c=lerp(c,core,sm(31,25,r))
        factor=fabric+lit*.36-(.32 if name=='underbloom' else 0)
    elif name.startswith(('knot','tie')):
        c=lerp([213,128,20],[255,205,47],sun)
        c=lerp(c,[255,233,141],ga((u-.18+.08*v)/.10)*.58)
        factor=fabric+lit*.52+.045*cs(u*pi*6+v*3)
        if 'tie' in name:
            c=lerp(c,[255,245,182],.75*sm(.014,.004,repeat((x+z*.22)/31)**2+repeat(z/34)**2))
    elif name in ('bodice','collar'):
        # pink blouse and piped collar
        c=lerp([208,65,117],[255,144,182],sun)
        a=phi
        fold=sn(9*a-4+z*.038+sn(a*4))*.68+sn(4*a-z*.064)*.32
        c=lerp(c,[148,36,80],ga((z-704)/57)*(.18+.4*sm(.1,.98,fold)))
        c=lerp(c,[185,45,101],.26*ga((z-846+23*cs(2*a)-45*sn(a)**2)/12)*sm(60,104,y))
        c=lerp(c,[255,196,224],.2*ga((z-867+23*cs(2*a)-45*sn(a)**2)/15)*sm(60,104,y))
        c=lerp(c,[255,194,211],ga((z-715)/55)*sm(-.06,-1,fold)*.28)
        c=lerp(c,[161,38,79],ga((z-683)/7)*.46)
        if name=='bodice':
            trouser=lerp([92,26,67],[151,48,88],sun)
            trouser=shade(trouser,-.13*ga((z-625)/38))
            c=lerp(c,trouser,sm(641,637,z))
            c=lerp(c,[102,25,65],ga((z-630)/14)*.45)
            waist=lerp([144,17,61],[207,46,92],sun)
            waist=shade(waist,.08*sn((z-645)*.2)-.17*ga((z-643)/6))
            c=lerp(c,waist,sm(632,642,z)*sm(685,676,z))
            fax=ax*(.92+.08*sm(730,870,z))
            bib=sample(turn,617+fax*.415,288+(911-z)*.431)
            c=lerp(c,[102,19,60],ga((fax-123)/9)*sm(-40,-91,y)*sm(947,875,z)*sm(664,713,z)*.49)
            c=lerp(c,bib,sm(-36,-83,y)*sm(914,906,z)*sm(122,116,fax)*sm(679,699,z))
            # over-the-shoulder apron straps
            b=abs(ax-(94+9*cs((z-916)*.016)))
            strap=lerp([140,18,59],berry,sm(20,12,b))
            strap=lerp(strap,[255,147,164],ga((b-13)/1.28)*sm(-.54,-.01,cs(z*.76))*.67)
            c=lerp(c,[130,32,68],ga((b-18)/7)*sm(883,914,z)*sm(-38,-84,y)*.56)
            c=lerp(c,strap,sm(19,16,b)*sm(887,912,z)*sm(-38,-81,y))
            # properly drawn shirt collar from the front painting
            top=sample(turn,617+x*.422,247+(1012-z)*.402)
            c=lerp(c,top,sm(-56,-80,y)*sm(100,81,ax)*sm(910,924,z))
            factor=fabric+lit*.53
        else:
            c=lerp(c,[163,46,88],.47*ga((v-.19)/.067))
            c=lerp(c,[255,190,204],.44*ga((v-.29)/.037))
            c=lerp(c,[168,74,40],sm(.56,.64,v))
            c=lerp(c,[249,123,167],sm(60,87,ax)*sm(-47,-75,y)*sm(.49,.1,v))
            c=lerp(c,[175,73,38],sm(58,42,ax)*sm(-15,-47,y))
            # Extend the lapels and neck through the shoulder seam
            front=sample(turn,617+x*.422,247+(1012-z)*.402)
            c=lerp(c,front,sm(-56,-80,y)*sm(100,81,ax)*sm(.3,.09,v))
            factor=lit*.53+fabric
        lapel=sample(portrait,627+x*2.35,1070+(1026-z)*1.83)
        c=lerp(c,lapel,sm(930,946,z)*sm(95,84,ax)*sm(-41,-72,y)*sm(1053,1039,z))
    elif name.startswith('sleeve'):
        f=sn(16*u+1.2*sn(v*18)+v*4)
        b=.293+.033*sn(u*15)+.017*sn(u*8+.6)
        c=lerp([201,64,110],[255,145,181],sun)
        c=shade(c,.056*f*ga((v-.28)/.137)-.14*ga((v-b)/.021)+.095*ga((v-b+.033)/.022)-.16*ga((v-.4)/.048))
        c=lerp(c,[158,37,89],ga((v-.098)/.009)*.47)
        c=lerp(c,[255,206,210],ga((v-.115)/.009)*.32)
        s=sm(.42,.426,v)
        cuff=lerp([218,157,143],[255,247,226],sun)
        cuff=shade(cuff,-.14*ga((v-.425)/.011)-.08*ga((v-.49+.005*f)/.01)+.032*ga((v-.52)/.029)-.18*ga((v-.593)/.038))
        cuff=lerp(cuff,[163,104,89],ga((v-.539)/.005)*sm(.48,.28,abs(repeat(36*u)))*.33)
        c=lerp(c,cuff,s)
        c=lerp(c,shade(skin,lit*.39-.24*ga((v-.586)/.085)+.027*sn(u*20)),sm(.58,.588,v))
        factor=lit*.57+fabric-.087*ga((v-.405)/.039)+.063*ga((v-.339)/.058)
    elif name.startswith(('palm','digit','web')):
        c=lerp([156,64,37],[213,108,64],sun)
        factor=lit*.47+speck
        if name.startswith('digit'):
            nail=((u-.117)/.095)**2+((v-.66)/.22)**2
            c=lerp(c,[248,147,99],sm(1.13,.53,nail)*.63)
            c=lerp(c,[143,51,29],ga((v-.29)/.039)*.30)
            c=lerp(c,[235,124,81],sm(.56,1,v)*.39)
    elif name.startswith('leg'):
        c=lerp([92,26,67],[151,48,88],sun)
        seam=ga((u-.50)/.009)
        c=lerp(c,[70,14,47],seam*.59)
        c=lerp(c,[195,80,114],ga((u-.515)/.009)*.31)
        g=v-.332+.027*cs(8*u+.6)
        c=shade(c,-.16*ga(g/.023)+.12*ga((g-.03)/.026)-.25*ga((v-.50)/.034)+.042*cs(32*u+27*v))
        # rolled ribbed sock tops
        rib=cs(24*pi*2*u+.28*sn(39*v))
        sock=lerp([214,142,92],[255,226,173],sun)
        sock=shade(sock,.055*rib-.069*sm(-.63,-1,rib)-.18*ga((v-.515)/.024)-.135*ga((v-.642)/.016)+.045*ga((v-.58)/.044))
        c=lerp(c,sock,sm(.504,.512,v))
        boot=lerp([202,112,15],[255,201,45],clamp(sun+.09))
        boot=shade(boot,-.20*ga((v-.65)/.025)-.18*ga((v-.921)/.023)+.037*sn(u*24+v*11))
        toe=ga((u-.23)/.071)*ga((v-.846)/.022)
        boot=lerp(boot,[255,249,169],toe*.72)
        boot=lerp(boot,[255,234,120],ga((u-.171)/.024)*ga((v-.712)/.062)*.57)
        boot=lerp(boot,[150,65,13],ga((v-.807+.008*sn(u*17))/.003)*.26)
        boot=lerp(boot,[254,224,111],ga((v-.815+.008*sn(u*17))/.004)*.54)
        c=lerp(c,boot,sm(.641,.649,v))
        sole=lerp([56,24,25],[106,55,37],sun)
        sole=shade(sole,.24*ga((v-.949)/.005)-.28*ga((v-.962)/.004)-.42*sm(.96,.994,v)*sm(.24,.49,abs(repeat(u*24))))
        c=lerp(c,sole,sm(.93,.937,v))
        factor=lit*.52+fabric+.055*sm(.52,.46,v)*ga((v-.398)/.11)
    elif name.startswith('tread'):
        c=lerp([46,23,25],[102,51,36],sm(.4,.12,abs(repeat(8*v-abs(u-.5)*1.18))))
        factor=lit*.37+speck
    elif name.startswith('apron'):
        c=lerp([144,17,64],[213,36,100],sun)
        if 'end' not in name:
            a=u/.615
            fold=.025*cs(23*a+4*v)+.048*sn(9*a+v*4)
            c=shade(c,fold-.12*ga((a-.028)/.011)-.12*ga((a-.974)/.011)-.15*ga((v-.965)/.009))
            c=lerp(c,[255,195,187],.73*sm(.48,.27,abs(repeat(v*27)))*(ga((a-.052)/.009)+ga((a-.946)/.009)))
            c=lerp(c,[255,222,190],sm(.024,.017,abs(v-.84)))
            c=lerp(c,[255,181,44],sm(.024,.017,abs(v-.898)))
            c=lerp(c,[255,190,173],.59*sm(.4,.28,abs(repeat(15*a)))*ga((v-.958)/.006))
            p=sample(turn,617+(a-.5)*128,370+v*164)
            c=lerp(c,p,sm(.029,.102,a)*sm(.964,.89,a)*sm(.004,.06,v)*sm(.58,.50,v))
            c=lerp(c,[122,21,55],sm(.62,.667,u)*sm(.972,.958,u)*.62)
            # A brushed arc of flour on her working side
            if name=='apronL':
                d=(a-.57)*.78
                e=(v-.662+.113*d)*2.36
                patch=ga(d/.265)*ga(e/.138)
                dust=.17+.16*sn(111*e+34*d)*sn(56*d-37*e)+.11*sn(151*d+64*e)+.10*cs(e*47)
                c=lerp(c,[255,228,201],patch*clamp(dust*1.45))
                for q,r,m in [(.22,.744,.015),(.81,.59,.018),(.70,.67,.021),(.65,.612,.012),(.91,.544,.019),(.14,.736,.009),(.39,.77,.013),(.85,.632,.009)]:
                    c=lerp(c,[255,225,197],.42*ga((a-q)/m)*ga((v-r)/(.52*m)))
            factor=fabric+lit*.37-.21*ga(v/.057)
        else:factor=lit*.53-.11
    else:
        c=lerp([138,18,57],[211,41,88],sun)
        if name=='bow':
            # fold highlights and shadows pull towards the central knot
            sx=(v-.5)*210
            sy=sn((u-.5)*2*pi)*(.55+.44*sm(22,69,abs(sx)))
            b=sample(turn,1539+sx*.443,375-sy*21)
            c=lerp(c,b,sm(.2,.33,u)*sm(.8,.67,u))
        if name in ('ribbonR','ribbonL'):
            c=shade(c,.11*cs(u*19+v*2)-.17*ga((v-.044)/.24))
            c=lerp(c,[255,129,151],ga((u-.05)/.016)*sm(-.3,.2,sn(v*70))*.75)
        factor=fabric+lit*.7
    if name.startswith(('apron','bodice','bow','ribbon','leg')):
        c=c+A(sm(1.48,2.35,c[:,0]/(1+c[:,1]))*sm(1.21,1.81,c[:,2]/(1+c[:,1])))*[4,3,13]
    c=shade(c,factor)
    return np.clip(c*(1-A(ao)*[occ,occ*1.19,occ*1.10]),3,255)
