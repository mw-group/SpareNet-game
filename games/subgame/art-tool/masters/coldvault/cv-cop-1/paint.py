def paint(region,data):
    x,y,v,s,c,m,n,nx,ny,nz,ao,uu,vv=data.T
    X=abs(x);C=abs(c)
    sign=np.where(x>0,1,-1)
    front=c>=0
    alpha=np.ones_like(x)
    quality=1.
    if region in ('hat','face','neck'):
        z=(v-36)/.19
        dx=x/.19
        dy=(y-770)/.19+1340
        if region=='hat':
            f=sample(H,461+dx.clip(-293,293)*.975,np.maximum(17+dx**2*.00195,z.clip(0,511)))
            p=sample(H,dy.clip(1010,1691),np.maximum(17+(dy-1350)**2*.0017,z.clip(0,508)))
            back=sample(T,1200-x*.85,v.clip(51,128))
            col=blend(f,p,cubic((.91-c)/.53))
            leather=sample(H,1425+(dy-1340)*.41,360+z*.20)
            col=blend(col,leather,cubic((col[:,0]-col[:,2]-6)/11))
            col=blend(col,back,cubic((-c-.27)/.43))
            col*= (1-.27*cubic((vv-111)/16))[:,None]
            # polished edges on the visor hinges
            pin=np.hypot(dy-1347,z-350)
            plate=sample(H,1355+(dy-1347)*.79,336+(z-350)*.79)
            col=blend(col,plate,cubic((75-pin)/22))
        elif region=='face':
            u=471+dx
            f=sample(H,u.clip(259,680),z.clip(260,774))
            p=sample(H,dy.clip(983,1675),z.clip(273,743))
            # protect the lips and eyes while curving the cheeks
            q=cubic((.55-c)/.48)
            q=np.maximum(q,cubic((abs(dx)-144)/54)*.96)
            q=np.maximum(q,cubic((z-676)/74)*cubic((dy-1100)/95))
            col=blend(f,p,q)
            # hair at temples
            temples=sample(H,1159+(dy-1140)*.39,352+(z-302)*.38)
            col=blend(col,temples,cubic((abs(dx)-156)/50)*cubic((515-z)/79))
            # Nape, low knot, underside of the jaw
            hair=sample(H,1504+(dy-1540)*.60,535+np.mod((z-513)*.72,128))
            col=blend(col,hair,cubic((dy-1470)/98))
            col=blend(col,p,cubic((vv-327)/10))
            col*= (1-.29*G((vv-130)/14))[:,None]
        else:
            p=sample(H,dy.clip(1130,1550),z.clip(700,790))
            f=sample(H,463+(dx*.84).clip(-130,130),z.clip(742,806))
            col=blend(f,p,cubic((.74-c)/.68))
            # Soft submental occlusion and side tendons. Prevent streaks where
            # the collar obscures the neck in the portrait reference.
            tendon=G((abs(dx)-85+(v-177)*1.4)/19)
            tone=.81-.16*G((v-182)/6)+.11*tendon+.13*cubic((v-181)/11)
            skin=sample(H,463+(dx*.54).clip(-106,106),783+(vv-345)*1.63)
            col=blend(col,skin,cubic((c-.16)/.54)*cubic((v-176)/9))
            col*=tone[:,None]
        quality=1.
    elif region=='body':
        # Vertical parallax is restricted at the shoulders and belt, with a
        # crossfade to the lateral reference around the ribs and cummerbund.
        collar=cubic((221-v)/25)
        bound=lookup(v,170,31,188,38,202,43,213,71,250,76,324,82,399,85,411,103,451,102,468,94,531,104)
        xx=np.minimum(X,bound)
        u=np.where(front,335+sign*xx,1200-sign*xx)
        v1=np.where(front,np.maximum(199-X*.26,v),np.maximum(177.,v))
        f=sample(T,u,v1)
        # fade out the original shoulder radio where real geometry replaces it
        f=blend(f,sample(T,335-xx,v1),cubic((x-42)/12)*cubic((254-v)/20)*cubic((c-.1)/.25))
        p=sample(T,y.clip(695,821),np.maximum(209.-(y-732)*.27,v))
        # side transition, keep rear and chest bands
        k=cubic((.63-C)/.42)
        k*=1-collar*.68
        k=np.maximum(k,cubic((X-70)/18)*cubic((402-v)/12)*cubic((v-245)/35))
        col=blend(f,p,k)
        # Inner shadow and rubbed piping along the top of the collar
        roll=cubic((30-vv)/6)
        col*= (1+roll*(-.30*G((vv-9)/4)+.32*G((vv-16)/1.8)-.25*G((vv-21)/2)))[:,None]
        col*= (1-.23*G((x-62)/16)*G((v-239)/7)*cubic(c))[:,None]
        # Unwrap leather pouches in the direction of their flap
        phi=np.arctan2(abs(s),c)*20/np.pi
        for bank in (5,10,15):
            dx=phi-bank
            sy=v-(5 if bank==10 else 0)
            flap=sample(T,410+dx*12,sy.clip(400,449))
            cut=cubic((1.85-abs(dx))/.59)*cubic((sy-396)/10)*cubic((459-sy)/10)
            col=blend(col,flap,cut*.92)
            col*=(1-.45*G((abs(dx)-1.62)/.36)*cubic((v-400)/9)*cubic((459-v)/10))[:,None]
        quality=1.
        # scuffs and contrast on belt
        col*= (1-.25*G((v-402)/5)-.22*G((v-445)/4))[:,None]
    elif region[:3]=='leg':
        u=np.where(front,335+x,1200-x)
        xc=lookup(v,520,55,638,63,715,70,798,78,870,86,934,89,982,98)
        radius=lookup(v,520,48,588,47,637,45,673,33,720,35,760,34,804,39,856,34,869,23,907,20,944,22,963,24,1004,29)
        xf=xc+(X-xc).clip(-radius,radius)
        u=np.where(front,335+sign*xf,1200-sign*xf)
        f=sample(T,u,v.clip(530,999))
        bound=lookup(y,660,974,676,965,702,960,738,943,752,929,761,871,812,872,820,935,827,968)
        yf=lookup(v,500,695,651,718,679,717,712,715,766,734,799,737,853,754,870,764,919,756,940,745,960,710,972,674)
        yb=lookup(v,500,835,641,810,698,808,735,819,782,828,858,823,877,815,913,810,950,817,1003,823)
        p=sample(T,(y+18*G((v-722)/46)*cubic(c*1.7)).clip(yf,yb),np.maximum(v.clip(529,998),np.where(v>867,bound,0)))
        # Inner thigh has no cargo pocket
        p2=sample(T,335+sign*(xc-22+(y-770)*.22),v.clip(530,999))
        p=blend(p,p2,cubic((-s-.45)/.25)*cubic((686-v)/30))
        w=cubic((.79-C)/.41)
        w=lerp(w,cubic((.61-C)/.32),G((v-721)/45)*np.maximum(0,c))
        w=lerp(w,cubic((.93-C)/.22),cubic((v-925)/47))
        # smooth blend into the seat
        col=blend(f,p,w)
        if region.endswith('.R'):
            # Empty right-side leather holster. Paired loops, snaps and a worn lip
            local=y-763+.084*(v-579)
            span=27-7*cubic((v-582)/51)
            for line in [580,620]:
                dz=v-line+local*.17
                band=sample(T,264+local*.57,584+dz.clip(-7,7)+.13*local)
                col=blend(col,band,cubic((10-abs(dz))/2)*cubic((s-.30)/.25))
            edge=np.minimum(span-abs(local),np.minimum(v-543,634-v))
            bridle=sample(T,413+local*.4,411+(v-544)*.45)
            leather=tint(26+7*np.cos((local+5)*.10)+21*G((edge-1.6)/1.23)-10*G((edge-4)/1.3)+20*G((v-550)/2),1,.94,.92)
            leather+=.28*(bridle-40)
            leather*= (1+.45*G((v-565)/3)-.31*G((v-570)/2))[:,None]
            for l in (-16,16):
                dist=np.hypot(local-l,v-557)
                leather+=tint(65*G((dist-2)/.88)-22*G((dist-4)/1),1,.90,.72)
            col=blend(col,leather,cubic((edge+2)/2.5)*cubic((s-.49)/.29))
        quality=.98
    elif region.startswith('sleeve'):
        # Oriented sleeve projection from an independent croquis along the grain.
        roll=lookup(vv,374,67,402,154,424,270,457,398,479,500,504,612,532,727,568,861,603,1023,634,1129,673,1205,698,1262)
        y1=roll+13*c+9*nx
        xmid=lookup(roll,0,445,535,447,718,458,830,425,925,413,1020,391,1190,373)
        radius=lookup(roll,60,66,174,132,340,133,430,132,511,127,612,117,720,119,830,113,910,99,1010,100,1110,90,1205,84)
        armSide=sample(A,xmid-c*radius,y1)
        xc=lookup(v,212,77,244,98,298,114,340,130,380,148,424,168,455,181,486,195,513,199)
        r=lookup(v,210,6,232,11,265,17,320,23,353,23,384,24,422,20,448,20,464,13,489,10)
        xf=xc+r*s*.8
        u=np.where(front,335+sign*xf,1200-sign*xf)
        f=sample(T,u,v.clip(225,503))
        # angled warp over deltoid, following the shoulder seam
        mf=sample(T,np.where(front,335+sign*(X*.82+xc*.18),1200-sign*(X*.82+xc*.18)),v.clip(232,503))
        patch_ok=cubic((100-mf[:,0])/23)*cubic((v-232)/17)*cubic((346-v)/24)
        f=blend(f,mf,patch_ok*.78)
        col=blend(f,armSide,cubic((s-.20)/.52))
        dist=vv-374
        col*= (1-.35*G((dist-1.4)/2.6)+.19*G((dist-5)/1.8)-.17*G((dist-9)/1.6))[:,None]
        col=blend(col,armSide,cubic((vv-568)/90)*.6)
        quality=.97
    elif region.startswith(('glove','mitt')):
        if region[:4]=='mitt':
            t=(vv-806)/65
            # segmented finger leather
            u=293-13*t-20*c
            f=sample(A,u,1501+t*207)
            col=blend(f*.70,f,cubic((s+.5)/1.19))
            quality=.97
        else:
            t=(vv-708)/88
            w=lookup(t,0,77,.3,82,.6,92,1,100)
            f=sample(A,378-c*w,1254+248*t)
            pad=sample(A,367+48*c,1300+81*t)
            col=blend(pad*.76,f,cubic((s+.42)/.92))
            quality=.99
    elif region=='sole':
        col=tint(29+9*np.cos(.53*y)*np.cos(.22*x),1,.91,.85)
    elif region=='mic':
        col=sample(T,401+m*.84-n*.22,214+n*.82+m*.21)
        # recessed speaker grille, moulded borders, top switch
        slot=G(((n+2.3)%4-2)/1.)*cubic((12-abs(m))/2)*cubic((12-abs(n+2))/1.2)
        col=col*(1-.40*slot)[:,None]+tint(10*G((m+10)/2),1,1,1.1)
        rim=12.6-(abs(m)**4+abs(.9*n+2)**4)**.25
        grille=113+9*np.cos(m*.45)+15*G((m+7)/3)+36*G((rim-.9)/.62)-71*slot
        plate=tint(grille,1.,.96,.92)
        col=blend(col,plate,.74*cubic((rim+1.7)/1.6))
        col*= (1-.58*G((rim+1.65)/.78))[:,None]
        edge=43+6*np.sin(m)+4*nz+32*G((n+14)/1.4)-15*G((n+10)/1.6)
        col=blend(col,tint(edge,1.05,1,1),cubic((.61-c)/.19))
        col*= (.55+.54*cubic((c-.2)/.57)+.25*nz)[:,None]
        quality=1
    elif region=='aerial':
        col=tint(40+22*(s-.6*c)**2,1,1,1.03)
    elif region.startswith('glass'):
        # Low opacity between two polished edges, with reflected high windows
        u=m;w=n
        highlight=G((u-.32+.092*w)/.017)*.7+G((u-.77+.06*w)/.043)*.62+G((u-.16+.028*w)/.008)
        edge=np.minimum(np.minimum(w,1-w),np.minimum(u,1-u)*3)
        col=tint(124+74*w+44*highlight,.89,.978,1.055)
        alpha=.055+w*.11+highlight*.64+.085*G((w-.91)/.073)
        col=blend(col,tint(92+75*np.cos(edge*102)+61*G((edge-.025)/.018),.93,.97,1.01),cubic((.059-edge)/.02))
        alpha=np.maximum(alpha,cubic((.046-edge)/.018)*.85)
        if region=='glass1':alpha*=.34
        quality=1.
    else:
        col=tint(138+38*np.sin(vv*.052)+58*np.cos(uu*.21),.93,.97,1.)
        alpha*=.84
        quality=1.
    if region.startswith(('leg','sleeve','body','glove')):
        navy=(col[:,2]-col[:,0]+8).clip(0,18)/18
        col*=1+navy[:,None]*np.array([-.066,-.007,.092])
        if region.startswith('leg'):
            wear=.64*G((v-732)/33)*cubic(c)+.23*G((v-843)/27)+.5*cubic((v-912)/81)
            dust=.5+.5*np.sin(x*.12+np.sin(y*.3)+v*.06)
            col+=tint(wear*(4+14*dust),1,.64,.29)
    col*=np.broadcast_to(quality,len(x))[:,None]
    
    return np.column_stack((col,alpha*255))
H,T,A,skinArt,steel,fabric,cowhide,vest,design,shins=[pixels('refs/'+q+'.png') for q in ('head','turn','arm','skin','coat','twill','hide','web','study','shins')]
def tile(img,x,y):return img[np.mod(y,img.shape[0]).astype(int),np.mod(x,img.shape[1]).astype(int)]
def paintcoat(r,data,px,py):
    x,y,v,s,c,m,n,nx,ny,nz,ao,cv,u,t=data.T
    C=abs(c);X=abs(x)
    sign=np.sign(x)
    alpha=x*0+255
    metal=x*0
    rough=x*0+174
    relief=x*0
    # Three material scans, tiled at source resolution. Local scratches and
    # pore structure are registered across albedo, gloss and normal channels.
    seed=px*75.713+py*31.79
    noise=(np.mod(np.sin(seed)*43758.545312,1)-.5)
    grit=(np.mod(np.cos(px*21.22+py*18.154)*24564.714,1)-.5)
    f=tile(fabric,px,py)
    cotton=(f[:,1]-44).clip(-29,38)
    skin=tile(cowhide,px+116,py-30)
    grain=(skin[:,1]-41).clip(-26,52)
    paintchip=tile(steel,px,py)
    chip=(paintchip[:,0]-32).clip(-22,130)
    base=paint(r,np.delete(data,11,axis=1))
    col=base[:,:3]
    def silver(letter,roughness=.42):
        nonlocal metal,rough
        metal=lerp(metal,205,letter)
        rough=lerp(rough,roughness*255,letter)
    if r=='hat':
        zz=(v-36)/.19
        xx=X/.19
        col=paintchip*.95+np.array([6.,3.,4.])
        # broken edge wear without a fixed highlight
        edgewear=bell(t-98,3.4)+bell(t-110,2.5)+.26*bell(t-61,28)
        nick=band(chip+grain*.45+noise*12-24,7)
        hairline=band(1.15-abs(np.mod(px*.73-py*.51+17*np.sin(.007*py),313)-1),.75)
        worn=nick*edgewear+hairline*band(chip+grain*.63-8,14)*(.2+.8*edgewear)
        col+=tint(worn*70,1,.89,.72)
        # smooth shade along the bead and its inner return
        rim=band(t-100,2)
        scuff=bell(t-111,1.55)+.52*bell(t-103,1.65)
        col=blend(col,tint(32+.33*grain+19*scuff,1,1,1.03),rim)
        col*= (1-.45*band(t-118,9)-.25*bell(t-99,2.6))[:,None]
        rough=139+.44*chip+noise*19+30*rim
        metal=31+121*band(chip-32,16)+95*worn
        relief=.009*chip-.32*worn+.065*noise-.34*bell(t-100,1.15)
        catch=box(xx,zz-171,34.5,49,6)
        disk=np.hypot(xx,zz-154)
        mount=band(c-.68,.16)*band(catch,2.8)
        button=band(14-disk,2.2)*band(c-.7,.17)
        col=blend(col,tint(62+grain+45*bell(catch-3,2.7)-26*bell(catch-8,3.2),1.03,1,.98),mount)
        col=blend(col,tint(91+grain*.6+62*bell(disk-11,1.9),1.09,1,.92),button)
        col-=tint((30*bell(disk-16,2.8)+17*bell(catch+2,3))*band(c-.71,.2),1,1,1)
        relief+=mount*.45+button*.71
        silver(mount,.49);silver(button,.39)
        # round fasteners equally spaced around the skirt
        dlt=(np.arctan2(abs(s),-c)+.29)%.58-.29
        rivet=np.hypot(dlt*55,(t-94)*1.44)
        sel=band(-c-.02,.12)
        msk=band(3.55-rivet,.29)*sel
        col-=tint(21*sel*bell(rivet-3.7,.55),1,1,1)
        col=blend(col,tint(91+.55*grain+48*bell(rivet-2.94,.28),1.08,1,.9),msk)
        silver(msk);relief+=msk*.55
    elif r in ('face','neck'):
        zz=(v-36)/.19;dx=x/.19;dy=(y-770)/.19+1340
        if r=='face':
            # landmarks on skin.png (temple, iris, alar rim, philtrum and lips)
            xs=lookup(abs(dx),0,0,42,116,88,241,121,341,155,430,197,534,245,605)
            sy=lookup(zz,252,0,320,142,380,291,416,374,435,431,450,468,508,631,534,698,553,749,573,793,610,893,632,944,641,961,657,1006,676,1050,718,1178,749,1240)
            new=sample(skinArt,643+sign*xs,sy)
            protect=band(168-abs(dx),49)*band(1203-dy,85)*clipstep(zz,287,753,40)
            col=blend(col,new,protect*.96)
            # Lower cheek: preserve continuous skin right to the jaw strap.
            profile=sample(H,np.clip(dy,1051,1538),zz.clip(520,738))
            cheek=band(dy-1138,64)*band(zz-520,59)*band(1405-dy,87)
            col=blend(col,profile,cheek)
            col*= (1-.10*bell(zz-296,45)*band(c-.28,.6))[:,None]
            k,top,bottom,inside=ocular(dx,zz)
            eye=band(inside,2.5)*band(k-.025,.07)
            lips=band(box(dx,zz-643,64,22,18),12)
            strap=band(chinband(dy,zz,t),3.4)*clipstep(t,146,335,8)
            col=blend(col,tint(36+.53*grain+14*bell(abs(chinband(dy,zz,t))-4,1.6),1.04,.98,.94),strap*.24)
            eyelid=(bell(zz-top,2.45)+.45*bell(zz-bottom,2))*band(k-.04,.1)
            col*= (1-.13*eyelid+.025*eye)[:,None]
            relief+=.13*eyelid+.28*strap
        else:eye=lips=strap=x*0
        dermis=band(col[:,0]-col[:,2]-12,15)*band(col[:,0]-58,27)*(1-eye)
        rough=152-34*lips-89*eye+12*strap+13*noise-16*bell(dx,41)*bell(zz-505,90)
        # pores and tiny pigment spots, the skin between them is less glossy
        fleck=band(noise-.29,.18)*band(grit-.22,.2)
        relief+=(.16*noise-.21*fleck+grain*.0022)*dermis
        col+=tint((noise*6+grit*3-6*fleck)*dermis,1.,.92,.91)
        col+=tint((grain*.18+noise*4)*(1-dermis)*(1-eye),1,.93,.82)
        relief+=.006*grain*(1-dermis)*(1-eye)
    elif r in lens_tags:
        alpha=base[:,3]
        rough=x*0+49+10*noise
        if r!='rim':
            a=np.minimum(m,1-m)*N
            edge=np.minimum(n,1-n)
            mask=band(2.62-a,.13)
            dist=np.hypot(y-766.5,v-94.9)
            boss=band(10.12-dist,.45)*mask
            trim=band(.038-edge,.016)
            mat=53+grain*.68+82*bell(dist-8.9,.48)+42*bell(dist-5.69,.36)-34*bell(dist-7.1,.55)
            slot=box((y-766.5)*.82+(v-94.9)*.57,(v-94.9)*.82-(y-766.5)*.57,3.7,.75,.53)
            slot=band(slot,.32)
            mat+=boss*(18-52*slot)
            mat+=26*bell(2.38-a,.075)+21*bell(edge-.043,.009)
            col=blend(col,tint(mat,1.01,1,1.),mask)
            alpha=lerp(alpha,255,mask)
            silver(mask,.47);silver(boss,.35)
            relief+=mask*(.006*grain-.58*slot)
            rough+=trim*20
        else:
            col=tint(107+16*np.cos(u*.25)+.34*chip,.91,.98,1.)
            alpha=x*0+224
    elif r=='body':
        patch,loops,shoulder,front=panel(x,y,v,s,c)
        # local front/back texture planes with separate side returns
        proj=np.where(c>0,420+x*3.62,1257-x*3.62)
        vy=lookup(v,171,14,201,84,235,211,259,270,291,370,309,415,322,458,350,551,378,646,400,727)
        vy-=cubic((310-v)/38)*5*(X/64)**2
        vestFace=sample(vest,proj,vy)
        chosen=clipstep(t,42,241,8)*band(.78-abs(s),.24)*band(73-X,9)*band(v-217,30)
        # shoulder harness
        sx=X-(54-.23*(v-226))
        harness=sample(vest,211+sx*3.8,145+(v-218)*3.45)
        harnessMask=band(shoulder,1.2)*front*clipstep(t,40,110,10)
        col=blend(col,vestFace*np.array([.88,.92,1.04]),chosen)
        col=blend(col,harness,harnessMask)
        silver(harnessMask*band(2.5-abs(v-224-.2*sx),1))
        # Field strip follows the carrier, even over the return toward the shoulder
        mark=band(patch,.86)*band(t-93,6)*front
        clean=sample(vest,420+x*3.57,320+(v-275-1.85*(X/63)**2)*3.12)
        col=blend(col,clean*np.array([.99,1.01,1.08]),mark)
        col-=tint(bell(patch+1,1)*front*band(t-93,6)*17,1,.99,.94)
        relief+=mark*.57-.24*bell(patch-2,.4)
        # Wrap the tall collar back to the centre seam. Canvas crest,
        # twin needle stitch, zip welt and soft inner shadow.
        collar=band(44-t,4.9)
        collarY=lookup(t,6,59,13,74,16,82,21,98,36,157,42,171)
        mx=np.arctan2(s,c)*141
        cl=sample(vest,419+((mx+84)%167)-83,collarY)
        rim=bell(t-16,1.65)
        sideSeam=bell((mx+110)%220-110,2.4)
        cl=blend(cl,tint(42+.45*cotton+noise*6,1.,1.075,1.32),.33)
        cl*=np.array([.88,.94,1.13])
        cl+=tint(21*rim-14*bell(t-20,1.65)-10*sideSeam-16*bell(t-6,6.3),1,1,1)
        col=blend(col,cl,collar)
        relief+=collar*(.19*rim-.22*sideSeam)
        # belt uses the length of the gusset to place each fold and snap
        g,h,b,p,flap,stud,clasp=beltparts(x,v,s,c,t)
        leatherMask=clipstep(t,254,303,6)
        buckle=band(clasp,.84)*band(c-.77,.16)*leatherMask
        metalplate=sample(vest,441+x*3.46,829+(v-426)*3.52)
        tail=sample(vest,1258+x*3.63,829+(v-426)*3.63)
        skinbelt=sample(vest,323+np.sin(4*s)*29,829+(v-426)*3.52)
        webbing=blend(skinbelt,tail,band(-c-.95,.03))
        webbing=blend(webbing,metalplate,band(30-X,4)*band(c-.6,.14))
        gusset=sample(vest,179+h*42,729+b*3.4)
        cover=band(p+1.6,3.7)
        webbing=blend(webbing,gusset,cover)
        webbing*= (.93-.37*bell(p+1.2,2.45)-.11*bell(flap+.8,1.65)*cover)[:,None]
        col=blend(col,webbing,leatherMask)
        col+=tint((grain*.21+noise*4)*leatherMask+cotton*.26*(1-leatherMask),1,1,1)
        rough=lerp(rough+17,147+grain*.5,leatherMask)
        silver(np.maximum(buckle*band(metalplate[:,0]-68,29),band(3.3-stud,.4)*cover*leatherMask))
        relief+=.008*cotton*(1-leatherMask)+.007*grain*leatherMask+.6*buckle+.45*cover*leatherMask*band(3.25-stud,.4)
        relief+=front*(.53*band(loops,.85)+.23*bell(loops-1.75,.42))
    elif r.startswith(('leg','sleeve','glove','mitt')):
        leather=x*0;hardware=x*0
        if r.startswith('leg'):
            guard,knee,strap,pocket,flap,case=legparts(x,y,v,s,c)
            pad=band(c-.35,.21)
            under=band(knee,1)*pad
            hard=band(guard,.91)*pad
            fastening=band(strap,.98)
            i=X-(69.75+(v-710)*.127)
            g=sample(shins,208+i*3.84,269+(v-720)*3.49)
            g*=np.array([.87,.88,.9])
            g=blend(g,tint(55+grain*.47+26*bell(knee-1.8,.8),1.04,1,.96),band(1.45-guard,2))
            col=blend(col,tint(41+.4*grain+17*bell(strap-1.3,.71),1.04,1,.96),fastening)
            col=blend(col,g,under)
            col-=tint(18*bell(knee+1.2,1.53)*pad,1,1,1)
            col+=tint(bell(guard-1,.57)*16*pad,1,.96,.91)
            bolts=np.minimum(np.hypot(abs(i)-19.8,abs(v-718)-18.4),np.hypot(i,v-750.4))
            hardware=band(2.42-bolts,.52)*pad
            col=blend(col,tint(95+grain+41*bell(bolts-1.86,.46),1.14,1,.79),hardware*.32)
            cuff=sample(shins,213+np.clip(i,-30,30)*3.45,425+(v-766)*3.14)
            col=blend(col,cuff*np.array([.92,.98,1.13]),.65*clipstep(v,769,865,9)*band(c-.61,.25))
            # resole, toe welt and the line of brass eyelets
            by=lookup(t,728,757,741,788,782,888,842,1004,865,1067,905,1147,927,1170,959,1200)
            mid=87.5+(v-899)*.08+.09*(775-y).clip(0)
            off=X-mid
            boot=sample(shins,186+(off*3.11).clip(-84,84),by)
            heel=sample(shins,1076+(off*3.08).clip(-84,84),by)
            sole=sample(shins,(339+(y-668)*3.13).clip(368,806),lookup(v,865,758,915,917,937,984,959,1053,981,1138,1001,1196))
            sidehide=clipstep(t,740,956,11)*band(.69-C,.36)*band(v-lookup(y,659,980,685,968,714,962,742,946,753,920,768,871,811,872,824,951),8)
            col=blend(col,sole,sidehide*.83)
            col=blend(col,blend(heel,boot,band(c,.25)),clipstep(t,728,959,9)*band(C-.65,.31)*.89)
            col*= (1-.18*bell(t-913,3)-.23*bell(t-733,6))[:,None]
            # Pocket edging, top-stitch and flap, with an inset leather holster
            edge=np.minimum(pocket,flap)
            outer=band(s-.44,.22)
            seam=bell(flap-2,.63)+bell(pocket-2,.6)*band(v-562,3)
            sewn=seam*(np.sin(2.35*(y+v))*.45+.55)*outer
            col+=tint(37*sewn-19*(bell(flap+.4,.85)+bell(pocket+.3,.92))*outer,1,.92,.82)
            relief+=.36*sewn
            # Preserve the dark return under the cargo pocket.
            bad=band(col[:,0]-68,30)*clipstep(v,622,662,6)*band(s-.39,.24)
            col=blend(col,tint(36+.22*cotton,1.,1.07,1.35),bad)
            if r=='leg.R':
                tab=band(case,.85)*outer
                holster=31+.65*grain+24*bell(case-2,.76)-15*bell(case+1,1.8)+22*bell(v-543,1.3)
                dt=np.hypot(y-762,v-550)
                holster+=64*bell(dt-3,1.1)
                col=blend(col,tint(holster,1.04,.96,.89),tab*.81)
                relief+=tab*.57
                silver(bell(dt-3,1.2)*tab)
                # Folded lining with edge paint, retaining tab and pressed snap
                welt=bell(case-2.2,.68)*(.36+.64*np.cos(v*1.53+y*1.53)**2)
                bootedge=bell(v-559,1.6)+.7*bell(v-565,1.24)
                locking=box(y-758,v-553,8,19,6)
                col+=tint((38*welt+20*bootedge-16*bell(v-561,1.25))*tab,1,.93,.82)
                col=blend(col,tint(42+.49*grain+21*bell(locking-1.5,.64),1,.94,.86),band(locking,.63)*tab)
                col=blend(col,tint(94+grain+25*bell(dt-2.78,.4),1.08,1,.83),band(3.21-dt,.46)*tab)
                relief+=.28*welt*tab+.6*band(locking,.83)*tab
                for row in (580,620):
                    dz=v-row+(y-763)*.17
                    width=9-abs(dz)
                    tight=clipstep(v,540,649,6)*band(s+.16,.34)*band(width,1.4)*(1-tab)
                    col=blend(col,tint(37+grain*.44+18*bell(width-1.45,.59),1.01,1.,.95),tight*.41)
                    relief+=tight*.32
            relief+=.66*under+.61*hard+.42*fastening+.42*hardware
            leather=band(t-730,6)+np.maximum(under,fastening)
            if r=='leg.R':leather+=band(case,2)*band(s-.51,.24)
            leather=np.minimum(leather,1.)
            rough=lerp(rough+17,147,leather)
            rough=lerp(rough,116,hard)
            rough=lerp(rough,182,band(t-929,5))
            silver(hardware)
            rough-=22*band(29-abs(X-98),3)*clipstep(v,954,982,9)
        elif r.startswith('sleeve'):
            pc,lip=sleeveparts(s,c,t)
            rough+=18
            thread=(.64+.36*np.sin(t*2.42+c*83))
            needle=(bell(pc-2.45,.51)*band(t-424,5)+bell(lip-2.35,.52))*band(s-.51,.19)
            col+=tint(22*thread*needle-14*band(s-.4,.22)*bell(lip+.35,.98),1,.9,.75)
            relief+=.25*thread*needle
            relief+=band(s-.31,.17)*(.45*band(pc,.72)+.44*band(lip,.6))
        else:
            leather=x*0+1
            rough=x*0+140
        col+=tint((grain*.39+noise*4)*leather+(.356*cotton+noise*4)*(1-leather),1,.97,.94)
        relief+=.009*cotton*(1-leather)+.011*grain*leather
    elif r in ('aerial','mic','case'):
        sel=band(c-.8,.14)*band(box(m,n+1,12,14,3),.69)
        if r=='mic':
            gap=band(box(m,n+1,9.94,11.6,3),.68)*band(1.14-abs((n+2)%4-2),.39)
            col=tint(36+9*bell(c-.63,.12)+13*bell(abs(m)-14,.9)+.36*grain,1,1,1.03)
            grill=115+.46*grain+27*bell(abs(m)-11,1.18)-82*gap
            col=blend(col,tint(grill,1.05,1,.94),sel)
            side=band(abs(m)-14.5,1.55)
            key=box(c*12,n+2,6.4,12,2.5)
            lip=band(key,.39)*side
            col=blend(col,tint(25+11*np.cos(2*n)+25*bell(key-1,.68),1.04,1,.99),lip)
            col-=tint(side*bell(key+1,.9)*20,1,1,1)
            relief+=.8*lip
            silver(sel*(1-gap))
            relief-=.84*sel*gap
        else:col=tint(32+.24*grain+4*noise,1,1,1.03)
        relief+=.008*grain
    elif r=='lead':
        ring=np.cos(2.48*v+np.arctan2(s,c))
        ferrule=band(8-abs(v-242),1.1)+band(v-342,1.1)
        col=tint(35+16*ring+noise*6+ferrule*(34+grain*.46),1,.98,.92)
        rough=x*0+119
        relief+=.62*ring
        silver(ferrule)
    elif r=='sole':
        relief+=.009*grain
        col+=tint(.4*grain,1,1,1)
    isglass=r in lens_tags
    wear=band(cv-.07,.6)
    dirt=band(-cv-.09,.46)
    if r not in ("face","neck") and not isglass:
        d=wear*(.8+.6*noise)
        col+=tint((d-.17)*(18+np.clip(metal*.106,0,23))+grain*.11,1,.9,.77)
        rough+=11*dirt-25*wear+noise*14
    col*=((1-.61*(1-ao))*(1-.21*dirt))[:,None]
    return np.column_stack([col,alpha]),relief+.08*noise,np.column_stack([255*ao*(1-.18*dirt),rough,metal])
