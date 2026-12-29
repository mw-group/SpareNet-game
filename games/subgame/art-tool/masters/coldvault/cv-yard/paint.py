"""Page-local surface masters. All construction, masks and microgeometry run
in output texels. The drawings supply colour keys and placement of hardware.
Finish and quarry plates supply 1:1 grain, patina and lamination."""
from atlas import *
import atlas,layouts,zlib,time
papers=json.load(open('tmp/pages.json'))
def seed(txt):return zlib.crc32(txt.encode())
def mix(a,b,m):return a+(np.asarray(b,dtype='f')-a)*np.asarray(clip(m))[...,None]
def bevel(x,dist=1):return clip(.5+x/dist)
def color(t,rgb):return t[:,:,None]*np.array(rgb,'f')
def ramp(x,stops,values):return np.interp(x,stops,values).astype('f')
def sample(im,x,y,wrap=False):
    # Bilinear lookup on the large-scale art direction layer.
    im=arr(im) if not isinstance(im,np.ndarray) else im
    h,w=im.shape[:2]
    x=x%(w-1.01) if wrap else np.clip(x,0,w-1.01)
    y=y%(h-1.01) if wrap else np.clip(y,0,h-1.01)
    i=x.astype('i');j=y.astype('i')
    m=(x-i).astype('f')[:,:,None];n=(y-j).astype('f')[:,:,None]
    return (im[j,i]*(1-m)+im[j,i+1]*m)*(1-n)+(im[j+1,i]*(1-m)+im[j+1,i+1]*m)*n
def patch(im,w,h):
    # Overlap-add native swatches at irregular offsets, without stretching the grain.
    a=arr(im);H,W=a.shape[:2];X=min(437,W-4);Y=min(421,H-4)
    b=np.zeros((h,w,3),'f')
    for yy in range(0,h,Y-81):
        for xx in range(0,w,X-77):
            x=rng.integers(W-X);y=rng.integers(H-Y)
            dest=b[yy:yy+Y,xx:xx+X]
            dh,dw=dest.shape[:2]
            f=clip(np.arange(dh,dtype='f')/80) if yy else np.ones(dh,'f')
            g=clip(np.arange(dw,dtype='f')/76) if xx else np.ones(dw,'f')
            dest[:]=mix(dest,a[y:y+dh,x:x+dw],f[:,None]*g)
    return b
def scratch(w,h,rate=16000):
    s=Image.new('L',(w,h));pen=ImageDraw.Draw(s)
    for i in range(w*h//rate):
        x,y=rng.uniform(0,w),rng.uniform(0,h);theta=rng.normal(0,.41)
        if i%4==0:theta+=1.57
        d=min(195,8+rng.exponential(31));dx=d*cos(theta);dy=d*sin(theta)
        for j in range(rng.choice([1,1,1,1,2,3])):
            d=j*rng.normal(3,2)
            pen.line((x,y+d,x+dx*.67,y+dy*.67+d+rng.uniform(-1.8,1.8),x+dx,y+dy+d),int(rng.integers(24,218)),1+int(i%19==0))
    return arr(s)/255
def swatch(k):return swatches[k][0]
def polish(k,w,h):
    global rng
    name=k;k=layouts.rootkey(k)
    grain=noise(w,h);fine=noise(w,h,2.3);n=noise(w,h,6.2);grit=noise(w,h,16);stain=noise(w,h,47);cloud=noise(w,h,140)
    y,x=np.indices((h,w),dtype='f');u=x/w;v=y/h
    Z=np.zeros((h,w),'f');alpha=Z+255;M=Z+.16;R=Z+.56
    lo=Z.copy();wear=Z.copy()
    sc=scratch(w,h)
    if k in layouts.bounds:
        l,t,r,b=layouts.bounds[k]
        if k in ('vf','vb','tf','tb','cf','cb'):r=2*r-l
        X=l+u*(r-l);Y=t+v*(b-t)
        def screen(a,c):return round((a-l)*w/(r-l)),round((c-t)*h/(b-t))
    def path(pts,width=1,close=False):
        m=Image.new('L',(w,h));p=ImageDraw.Draw(m)
        xy=[screen(*g) for g in pts]
        p.line(xy+[xy[0]]*close,255,width,joint='curve')
        return arr(m)/255
    def rule(pts,thick=5,close=False,depth=3.4,scale=1):
        nonlocal a,Z,wear,R
        q=path(pts,thick,close)
        broad=filt(q*255,thick*1.38)/255
        z=filt(q*255,.92)/255
        border=path(pts,thick+6,close)-q
        wear+=border*.86+broad*.55
        Z+=scale*(-depth*z-depth*1.3*broad+.43*border)
        a*=np.maximum(.22,1-.65*z-.48*broad)[:,:,None]
        a+=color(border,[11,8,5])*scale
        R+=z*.11
    def fasten(pts,rad=9,heavy=False):
        # Lathed black oxide heads, plated bearing lip, washer recess, screwdriver slot.
        nonlocal Z,a,R,M
        d=ceil(rad*2.5)
        for p in pts:
            i,j=screen(*p);g=np.s_[max(j-d,0):j+d,max(i-d,0):i+d]
            if not a[g].size:continue
            xx=x[g]-i;yy=y[g]-j;rh=np.hypot(xx,yy)/rad
            theta=rng.uniform(0,pi)
            cup=ramp(rh,[0,.36,.61,.7,.79,.89,1,1.11,1.21,1.57,2.16],[1,.91,.73,.44,.26,.43,.35,-.07,-.12,0,0])
            cut=clip((1.1-abs(xx*sin(theta)+yy*cos(theta)))*1.3)*clip((.48-rh)*18) if heavy else 0.
            Z[g]+=rad*(.66*cup-.25*cut)
            tint=ramp(rh,[0,.41,.54,.7,.77,.89,.98,1.08,1.18,1.64],[1.23,1.13,1.28,.41,.34,1.1,.78,.27,.4,1])
            al=mix(a[g],color(1+.1*grain[g]+.15*grit[g],[95,78,62] if heavy else [83,70,56]),.82*clip((1.03-rh)*10))
            a[g]=al*(tint-.57*cut)[:,:,None]
            M[g]=np.where(rh<.99,.64,M[g]);R[g]=np.where(rh<.99,.43+.04*n[g],R[g])
    def rounded(cx,cy,rx,ry,fillet):
        dx=abs(X-cx)-rx+fillet;dy=abs(Y-cy)-ry+fillet
        return np.hypot(np.maximum(dx,0),np.maximum(dy,0))+np.minimum(0,np.maximum(dx,dy))-fillet
    def window(cx,cy,rx,ry,fillet):
        nonlocal Z,a,R,M,wear
        d=rounded(cx,cy,rx,ry,fillet);inside=clip(.5-d*7)
        f=(Y-cy+ry)/(2*ry)
        haze=clip(.5+cloud*.21+stain*.09+grit*.04)
        g=clip((Y-cy+ry*.22+3*np.sin(.088*X)+1.46*stain+.33*grit)*.88)
        glass=color(.75+.22*haze+.25*(1-f)-.31*g+sc*.55+.025*fine,[58,69,76])
        if k=='vs':glass=glass*.65
        glass=mix(glass,color(1+.05*n,[19,19,18]),clip((d+2.15)*4))
        a=mix(a,glass,inside);Z+=ramp(d,[-5,-2.5,-2,-1,-.6,0,2],[-4,-4,1.4,1.6,-1,-.4,0])
        wear+=clip(1-abs(d-1))*.95
        R[:]=R*(1-inside)+(.205+.13*haze+.04*fine)*inside;M[:]=M*(1-inside)+.26*inside
    def sunburn(a,weight):
        # Local loss of enamel above pitted brown iron, two distinct exposed layers.
        nonlocal Z,R,M
        base=patch(swatch('cr'),w,h)
        crust=base[:,:,0]-base[:,:,2]
        p=(crust-26)*.014+.13*fine+.07*grain+.11*n+.13*stain+.34*cloud+.13*grit+weight
        iron=clip(6.5*p+.41)
        lip=clip(.95-abs(p+.035)*5)
        Z+=-.87*iron+.65*lip+iron*(fine*.26+grain*.12+stain*.44)
        R[:]=.55+.24*iron+.05*cloud;M[:]=.2-.134*iron
        rust=color(.85+.1*grain+.144*fine+.15*n+.09*stain+.17*grit,[117,64,35])
        rust+=color(clip(stain+.38*fine-.49)*iron,[35,26,12])
        al=mix(a,rust,iron)
        al+=color(lip,[32,25,14])
        al=mix(al,base*.88,clip(1-abs(weight)*1.65)*.43)
        return al
    vehicle=k in ['vs','cs','ts','vr','tr','cr','vf','vb','tf','tb','cf','cb','boards']
    if k in ('vs','ts','cs','vr','tr','cr'):
        style=k[0]+'r'
        mat=patch(swatch(style),w,h)
        dapple=1+.031*grit+.037*cloud+.035*stain
        if style=='cr':
            a=color(dapple,[103,136,132])+color(1.8*grain+2.8*fine+2*n,[1,1,1])
            if k=='cs':
                # Less oxidation on smooth unbroken enamel than under mouldings.
                corrosion=-.225+clip((v-.69)*4.1)*1.02+clip((.13-v)*9)*.34
                corrosion+=.22*clip(2-abs(Y-838)*.16)+.22*clip(2-abs(X-612)*.15)
                corrosion+=.31*clip(1-abs(np.hypot(X-508,Y-958)-82)*.053)
                corrosion+=.29*clip(1-abs(np.hypot(X-977,Y-958)-82)*.058)
                # Three-dimensional corrosion streaks trace water under the waist trim.
                runs=arr(Image.fromarray(rng.normal(size=(10,w//25)).astype('f')).resize((w,h),3))
                corrosion+=.17*clip((Y-830)*.12)*runs
                a=sunburn(a,corrosion)
            else:
                a=sunburn(a,-.17+.74*clip(2-np.minimum(np.minimum(v,1-v),np.minimum(u,1-u))*13))

        if style=='vr':
            a=(mat*.69+[11,10,11]).astype('f')*dapple[:,:,None];R-=.075
        if style=='tr':
            a=(mat*[.85,.773,.73]+[11,9,6]).astype('f')*(.49+.51*dapple)[:,:,None];R-=.015
            wear+=.29+.16*stain
        if k=='vs':
            # Embossed armour bands and pressed corner radii.
            line=abs(Y-171.6)+.051*n+.024*grain
            band=clip((8.72-line)*6)
            a=mix(a,color(dapple+.032*grain,[194,180,157]),band)
            Z+=.33*band;R+=.07*band
            door=[(613,134),(617,124),(657,67),(663,64),(728,64),(732,68),(732,247),(729,251),(616,251),(613,247)]
            rule(door,6,True)
            rule([(741,59),(742,248),(747,252),(906,252)],3,False,1.5)
            rule([(735,61),(1091,61),(1111,75)],4,False,1.7)
            rule([(453,157),(584,139),(604,137),(609,135)],4)
            rule([(619,261),(894,261)],4,False,2)
            rule([(598,144),(598,203)],3,False,1.7)
            rule([(753,73),(753,239)],3,False,1.35)
            for c in [531,992]:
                arch=[(c+dx,z) for dx,z in [(-95,291),(-78,223),(-50,195),(45,195),(74,224),(94,290)]]
                rule(arch,6)
                rule([(c+dx,z) for dx,z in [(-84,290),(-68,231),(-42,209),(37,209),(64,231),(85,289)]],3,False,1.4)
                fasten([(c+i,j) for i,j in [(-80,253),(-70,228),(-46,202),(-10,202),(24,202),(45,202),(67,228),(81,253)]])
                roll=path(arch,28)
                rim=path([(c+dx,z) for dx,z in [(-84,290),(-68,231),(-42,209),(37,209),(64,231),(85,289)]],19)
                a+=color(roll+rim,[18,15,12])
                wear+=.89*roll+.81*rim
                fender=ramp(np.abs(X-c),[0,40,68,88,98],[196,196,218,260,295])
                a+=color(clip((Y-fender)*.24),[13,14,14])
            for p in [(680,103,37.7,20.6,4),(932,84,35.6,12.2,2),(1065,84,33.1,12.2,2)]:window(*p)
            rule([(488,160),(568,160),(568,184),(488,184)],3,True)
            fasten([(j,h) for j in range(678,1092,33) for h in [55]]+[(j,237) for j in range(754,900,33)]+[(j,189) for j in range(764,1109,52)])
            fasten([(j,z) for j in (623,722) for z in (148,202,231)]+[(760,z) for z in (77,104,146,218)]+[(j,151) for j in (473,577)],11,True)
            wear+=clip((v-.81)*4)*1.22
            brow=[(451,160),(584,140),(599,132),(647,65),(670,56),(1098,56),(1120,72)]
            a+=color(path(brow,39),[14,13,12])
            wear+=.58*path(brow,48)
            rule(brow,4,False,1.47)
            a+=color(clip((v-.829)*5.7)*(.82+.22*fine+.2*grit+.19*cloud),[38,26,14])
            a+=color(clip((.088-v)*11),[21,18,16])
        if k=='ts':
            rule([(448,493),(464,481),(584,469),(602,468)],5)
            rule([(490,481),(490,514),(572,514)],4,False,2)
            rule([(607,475),(638,415),(649,406),(710,404),(725,410),(732,425),(733,575),(729,580),(634,580),(628,575),(614,510)],6,True)
            rule([(611,476),(731,476)],4,False,1.4)
            rule([(621,588),(739,588),(739,621),(635,621)],6)
            rule([(596,468),(599,504),(598,511),(588,515)],4)
            rule([(744,425),(745,571),(740,581),(737,585)],4)
            a*=ramp(Y,[399,482,540,574,590,629],[1,1,.98,.84,.77,.61])[:,:,None]
            bevels=path([(448,493),(464,481),(584,469),(602,468)],16)
            a+=color(bevels,[19,18,13])
            wear+=clip(1-abs(Y-579)*.12)
            window(685,439,40.8,25.8,7)
            fasten([(j,z) for j in [497,579] for z in [482,509]]+[(632,z) for z in [484,544,564]]+[(721,566),(721,484)],10,True)
            a*=ramp(Y,[393,554,582,589,608,619,622],[1.03,1,.75,.24,.21,.36,.52])[:,:,None]
            for i in [541]:
                edge=abs(np.hypot(X-i,Y-631)-107)
                wear+=.8*clip((6-edge)*.41)
            wear+=.6*clip((Y-534)/48)
        if k=='cs':
            # Rolled arch trim, doors and a separate fuel filler on the right.
            rule([(622,830),(617,857),(612,899),(618,944),(624,946),(899,946),(905,932),(927,883),(954,864),(949,825)],9)
            rule([(777,822),(777,945)],10)
            # Broken hood lip over the front wing.
            lip=[(396,868),(422,862),(479,844),(554,837),(602,835),(622,830)]
            rule(lip,12,False,6.5)
            a+=color(path([(x,y-2) for x,y in lip],12),[24,16,7])
            dent=Y-ramp(X,[394,419,453,475,498,523],[896,891,872,879,885,889])
            patchmask=clip((X-400)*.068)*clip((533-X)*.038)
            a*= (1-.38*clip(1-abs(dent)*.11)*patchmask)[:,:,None]
            Z-=14*clip(1-abs(dent)*.077)*patchmask
            if name.endswith('L'):
                a*= (1-.46*clip(1-abs(dent-1)*.32)*patchmask)[:,:,None]

            rule([(393,864),(423,860),(482,843),(554,837),(618,831)],3,False,.84)
            rule([(622,830),(939,831),(1048,843),(1147,860)],3,False,1.72)
            rule([(398,884),(577,851),(626,849),(921,848),(1109,866)],3,False,1.32)
            rule([(657,952),(887,952)],5)
            if name.endswith('R'):
                d=rounded(1042,864,17,11,2)
                a*=ramp(abs(d),[0,.4,1.5],[.29,.52,1])[:,:,None];Z-=2*clip(1-abs(d))
            for c in [508,977]:
                d=np.hypot(X-c,Y-958)-80
                Z+=ramp(d,[-7,-6,-3,0,2,4,6],[0,2,2.3,0,-1.3,0,0])
                a*=ramp(d,[-7,-6,-4,-1,1,3,5],[.6,.86,1.2,.8,.43,.75,1])[:,:,None]
                wear+=clip(1-abs(d)*.18)
            for c in [756,916]:
                g=rounded(c,856,15,4,3)
                a*=ramp(g,[-4,-2,1,4],[.31,.43,.85,1])[:,:,None];Z-=clip(-g)*3
            wear+=clip((v-.73)*5)*.73
        if k in ['vr','tr','cr']:
            edge=np.minimum(np.minimum(x,w-x),np.minimum(y,h-y))
            wear+=np.exp(-edge/18)*.92
    elif k in ('boards','wood'):
        if k=='boards':
            timber=clip((Y-486)*8)*clip((545-Y)*8)
            axis=Y
        else:
            axis=v*59+486;timber=1+Z
        z=noise(w,h,9)
        line=(axis-486)%19.67
        groove=ramp(line,[0,.35,.72,1.5,17.8,19,19.67],[-3,-2,.7,0,0,.55,-3])
        fibre=arr(Image.fromarray(rng.normal(size=(h//2,round(w/42))).astype('f')).resize((w,h),3))
        ring=np.sin(y*.27+.12*grit+.4*stain+1.3*cloud+2*np.sin(x*.008+y*.015))
        signal=.09*ring+.096*fibre+.04*grain+.043*n+.037*stain
        wood=color(1+signal+.18*groove,[103,78,59])
        samplewood=patch(swatch('wood'),w,h)
        wood+=.56*(samplewood-arr(bitmap(samplewood).filter(ImageFilter.GaussianBlur(5))))
        a=mix(color(1+.042*fine+.061*grit+.109*stain,[62,48,39]),wood,timber)
        M=.39-.36*timber;R=.58+.149*timber
        Z+=timber*(groove+signal*2.15)
        if k=='boards':
            for j in [481,548,558,603]:rule([(758,j),(1179,j)],5,False,2.4)
            for j in [762,805,900,1021,1116,1171]:
                fasten([(j,h) for h in (490,512,539)],10,True)
            wear+=.7*clip(.95-abs(Y-546)*.18)
    elif k in ('vf','vb','tf','tb','cf','cb','bo','op','post','fl','lit'):
        # The entire front and rear elevations span both sides of the centre-line.
        # Retain the approved value masses, register the finework to the cage.
        if k=='lit':im=P.crop((80,497,346,673))
        else:im=swatch(k)
        if k in layouts.bounds:
            src,xc={'vf':(V,432),'vb':(V,1101),'tf':(T,422),'tb':(T,1101),'cf':(C,391),'cb':(C,1140)}[k]
            x0,y0={'vf':(240,571),'vb':(904,571),'tf':(210,520),'tb':(879,520),'cf':(33,481),'cb':(780,481)}[k]
            l,t,r,b=swatches[k][1]
            ix=xc+(X-r)*im.width/(r-l)
            iy=y0+(Y-t)*im.height/(b-t)
            src=arr(src)
            mask=(src.min(2)>178)&(np.ptp(src,axis=2)<29)
            if k in ('vf','vb'):mask[713:754]=False
            # Neutralize the paper at the outer returns before sampling.
            src[expand(src,mask,7)]=[42,36,31]
            a=sample(src,ix,iy)
        else:
            a=sample(im,u*(im.width-1),v*(im.height-1))
        R[:]=swatches[k][2];M[:]=swatches[k][3]
        if k=='lit':
            q=np.hypot((u-.5)*1.25,v-.5)
            a=a*.38+color(clip(1.39-q*1.49),[378,263,143])
            a[(abs(u-.5)<.31)&(abs(v-.5)<.058)]=[255,255,242]
        if k in ('fl','lit'):
            rib=np.cos(.415*x)+.45*np.cos(.62*y)
            a+=color(rib+grain*.28,[6,6,5]);Z+=rib*.54
        elif k in ('cf','cb'):
            pat=patch(swatch('cr'),w,h)
            a+=.69*(pat-arr(bitmap(pat).filter(ImageFilter.GaussianBlur(6))))
            worn=clip((a[:,:,0]-a[:,:,2]-25)/35)
            R+=.16*worn;M*=1-.75*worn
            Z+=.46*(1-worn)
            if k=='cb':rule([(1186,865),(1349,865),(1349,888)],3)
        else:
            mat=patch(swatch('vr' if k[0]!='t' else 'tr'),w,h)
            a+=.74*(mat-arr(bitmap(mat).filter(ImageFilter.GaussianBlur(5))))
        if k=='bo':
            win=(u>.106)&(u<.891)&(abs(u-.5)>.024)&(v>.113)&(v<.455)
            M[win]=.22;R[win]=.246+.036*cloud[win];M[v>.932]=0;R[v>.932]=.89
            # Embedded diagonal steel wire and the rub marks at the sill.
            wire=clip(2.05-np.minimum(abs((x+1.039*y)%151-75),abs((x-1.039*y)%151-75)))*win
            a=mix(a,[122,119,104],wire*.39)
            Z+=wire*.3
            wear+=.96*clip((v-.71)*6)
        if k in ('tf','vf'):
            cool=clip((a[:,:,2]-a[:,:,0]+5)*.043)*(v<.39)
            R-=.18*cool
        if k=='vb':
            rule([(1358,58),(1358,248)],5)
            for s in [-1,1]:
                rule([(1358+86*s,250),(1358+86*s,62),(1358+82*s,56),(1358,56)],5)
                fasten([(1358+s*i,j) for i in (7,76) for j in [67,107,146,191,225]],10,True)
        if k=='vf':
            fasten([(194+s*i,j) for s in (-1,1) for i in (9,65,87) for j in [51,142,248]],9,True)
        if k=='tf':
            # Keep the cable, winch and shackle in geometry. The plate below
            # the drum has a bare rubbed-steel mounting face.
            plate=clip((Y-606)*1.8)*clip((65-abs(X-192))*.35)
            rolled=color(1+.061*grain+.09*n+.079*fine+.098*stain+.063*grit,[64,53,46])
            rolled+=color(clip((grit+.64*stain+.5*fine-.96)*1.04),[42,23,8])
            rolled*=ramp(Y,[604,607,609,612,631,633,635],[.53,.86,1.73,1,.93,1.32,.63])[:,:,None]
            a=mix(a,rolled,plate)
            M+=.45*plate
            fasten([(192+i,620) for i in (-55,-28,28,55)],12,True)
            rule([(192,400),(192,464)],6)
            fasten([(192+s*42,j) for s in (-1,1) for j in [479,495,567,584]],9,True)
        if k=='tb':
            for z in [485,502,522,542,556]:rule([(1232,z),(1500,z)],4,False,2.4)
            fasten([(1365+s*i,j) for s in [-1,1] for i in (7,109,128) for j in (489,514,539,581)],10,True)
        a*=ramp(v,[0,.13,.7,.91,.988,1],[1.02,1,1,.93,.76,.64])[:,:,None]
    elif k in ('ty','tt'):
        # Independent tyre moulding, bead ridges, tyre vents, recess and pressed dish.
        van=k=='ty';xx=2*u-1;yy=2*v-1;rad=np.hypot(xx,yy)/.972
        theta=np.arctan2(yy,xx)
        rad=ramp(rad,[0,.13,.172,.212,.262,.342,.408,.463,.534,.566,.594,.649,.757,.857,.924,1],
                         [0,.14,.186,.209,.263,.353,.402,.475,.51,.553,.577,.632,.744,.852,.924,1])
        tread=clip((rad-.831)*51)
        val=ramp(rad,[0,.15,.21,.25,.35,.375,.40,.45,.48,.505,.545,.554,.58,.62,.655,.72,.8,.85,.92,1],[79,98,47,64,83,49,36,39,69,117,68,21,64,55,41,46,57,53,41,31])
        profile=ramp(rad,[0,.155,.18,.21,.28,.305,.34,.372,.4,.42,.45,.485,.505,.535,.55,.563,.63,.73,.79,.84,1],[0,0,4,-1,0,1,2,-2,-3,-4,-3,1,5,3,1,-4,0,2,2,4,2])
        M[:]=np.where(rad<.551,.59,.02)
        R[:]=np.where(rad<.55,.48,.76)
        for r0 in [.133,.19,.224,.335,.485,.519,.551,.588,.62,.799,.815]:
            bead=clip(1.35-abs(rad-r0)*139)
            val=val+bead*(23 if r0<.56 else 11)
            profile+=2*bead
        groove=clip(.7-np.cos(theta*96+14*rad)*1.18)*tread
        profile-=2.2*groove
        val*=1-.33*groove
        crown=clip((rad-.602)*85)*clip((.727-rad)*78)
        lug=clip(.51+2.6*np.sin(theta*36+45*rad))*crown
        profile+=.54*lug
        val+=lug*6
        for j in (0,.89,2.4,3.82,5.1):
            stud=np.hypot(xx-.764*cos(j),yy-.764*sin(j))
            nib=clip((.009-stud)*420)
            val+=15*nib;profile+=1.22*nib
        if not van:
            q=np.hypot((rad-.389)*1.7,np.sin(3*theta+.78)*.22)
            val*=.21+.79*clip((q-.069)*68);profile-=clip((.075-q)*50)*5
        dust=clip(.14+.13*fine+.18*n+.15*stain+.16*cloud+.38*groove)
        a=color(val*(1+.05*grain+.04*n+.053*stain),[1.04,.97,.89])
        a=mix(a,color(1+.13*fine+.094*grain,[139,102,67]),.36*dust)
        a+=color(clip((.49-rad)*26)*clip((rad-.23)*40)*(.84+.11*grain+.15*n),[12,5,1] if not van else [4,2,0])
        Z+=profile+.47*fine*clip((.53-rad)*50);R+=.14*dust;M*=1-.68*dust
    elif k in ('cloth','burlap'):
        a=patch(swatch('cloth'),w,h)*.73+[21,12,10]
        weave=(np.sin(x*1.61+.32*grit)+np.sin(y*1.9+np.pi*(x//2%2)+.21*grit))
        seams=clip(1-abs(np.minimum(u,1-u)-.044)*160)
        stitches=seams*clip(.8+np.sin(y*.68)*2)
        fold=.084*cloud+.064*stain+.093*np.sin(23*u+2.4*np.sin(v*6)+cloud*.39)
        a*=((1+fold+.09*weave+.4*stitches-.19*seams)*(.8+.2*clip(np.minimum(u,1-u)*12)))[:,:,None]
        Z+=.31*weave+stitches*2-1.4*seams+fold*8
        R[:]=.81;M[:]=.012
    elif k=='stitch':
        # Waxed webbing. Subtle twin rows of lockstitch and the crushed tracks
        # around them have separate height, polish and thread colour.
        edge=np.minimum(x,w-x)
        margin=clip((edge-5)*.18)
        track=abs(edge-18+.43*grit+.29*n)
        thread=clip(3.03-track)*clip(5.7-abs(y%14-7))
        line=clip(5.35-track)
        ribs=np.cos(x*.83+.24*n)*np.sin(y*1.58+.21*fine)
        nap=.074*ribs+.068*grain+.074*n+.056*grit+.081*stain
        a=color(1+nap,[130,97,57])
        a*=ramp(edge,[0,3,6,9,13,18,25,31],[.34,.49,.95,1.34,1.04,.54,.89,1])[:,:,None]
        a=mix(a,color(1+.13*grain,[210,170,103]),thread)
        Z+=.4*ribs+.11*grain+.89*margin-1.45*line+2.83*thread
        M[:]=.004;R[:]=.781-.15*thread
    elif k=='bush':
        rgba=arr(Image.open('art/sprays.png'))
        assert rgba.shape==(h,w,4)
        alpha=rgba[:,:,3];a=rgba[:,:,:3].copy()
        a[expand(a,alpha<65,6)]=[114,81,54]
        a*=ramp(v,[0,.35,.7,1],[1.08,1,.77,.34])[:,:,None]
        Z+=1.2*alpha/255;M[:]=0;R[:]=.84
    elif k=='rock':
        R[:]=.85;M[:]=0
        stone=swatch('rock')
        detail=patch(stone,w,h)
        # Detailed erosion field is a native-scale mix of laminae, fresh spalls,
        # loose grains and branching mineral veins that follow bedding planes.
        a=sample(stone,u*(stone.width-1)+.34*n+.46*grit,v*(stone.height-1)+.36*n+.08*grain)
        d=detail-arr(bitmap(detail).filter(ImageFilter.GaussianBlur(16)))
        a+=d*.83
        ledge=Y0=y+95*np.sin(u*6.283+v*5)+14*cloud+4*grit+.64*fine
        sub=arr(Image.fromarray(rng.normal(size=(h//3,w//96)).astype('f')).resize((w,h),3))
        band=np.sin(ledge*.059+.46*stain)+.65*np.sin(ledge*.143+.7*grit)+.36*sub
        vein=clip((.89-abs(band+.032*grain))*7-.8)*clip(stain-.34)
        pit=clip((.42*grain+.37*fine+.51*grit+.22*stain-1.31)*3.6)
        a+=color(band+vein*1.53-3.4*pit,[4,3,2.2])
        a*=ramp(v,[0,.16,.24,.33,.57,.69,.78,.91,1],[1,1.02,.93,.81,1,.84,.89,.72,.41])[:,:,None]
        Z+=.86*band+.85*vein-1.5*pit+3.4*stain+1.15*grit+.33*n+.18*fine+.116*grain
        edge=120
        f=np.linspace(0,1,edge,dtype='f')**.63
        for data in (a,Z):
            left=data[:,:edge];right=data[:,-edge:][:,::-1]
            med=(left+right)*.5
            z=f[None,:,None] if data.ndim>2 else f[None]
            left[:]=left*z+med*(1-z);right[:]=right*z+med*(1-z)
    else:raise KeyError(k)
    if k in ('vs','ts','cs'):
        for xx,yy in {'vs':[(713,157)],'ts':[(716,491)],'cs':[(752,854),(917,854)]}[k]:
            # Rubbed lacquer and fine dragging marks under a pull handle.
            palm=clip(1.48-np.hypot((X-xx)/16,(Y-yy-1)/7)+n*.057)
            a*= (1-.31*palm)[:,:,None]
            R-=.16*palm
            for _ in range(11):
                x1=xx+rng.uniform(-8,8);y1=yy+rng.uniform(-4,4)
                scratchline=path([(x1,y1),(x1+rng.uniform(-5,5),y1+rng.uniform(.3,1.7))],1)
                a+=color(scratchline,[47,45,42]);Z-=scratchline*.35
    if k in ('ts','tr'):
        a=a*.92+[8,6,4]
    if k=='cs':
        a*=ramp(v,[0,.35,.49,.7,.86,.97,1],[.92,1,1.05,1,.9,.68,.51])[:,:,None]

    if vehicle or k in ['op','post','bo']:
        # Paint is missing first at returns and the lower rolled seam.
        danger=wear+.57*v**8+.21*cloud
        d=.46*fine+.38*n+.28*grain+.38*grit+.22*stain+danger
        chips=clip((d-1.91)*2.7)*clip((R-.3)*9)
        margin=clip((d-1.58)*3.08)*(1-chips)
        a=mix(a,color(1+.104*n+.092*grain,[160,109,62] if k[0]=='v' else [126,75,44]),.65*margin)
        a=mix(a,color(.91+.21*grain+.18*n,[81,54,36] if k[0]!='v' else [139,115,87]),chips)
        a+=color(sc*(1+.38*grit),[75,63,53])
        M=M*(1-.76*chips)+.19*sc;R+=.154*chips-.11*sc
        Z-=.61*chips+.28*sc;Z+=.232*margin
        # Vertical dust runnels with irregular feathered break-up
        if k in ('vs','ts','cs','bo','vb','op','post'):
            streak=arr(Image.fromarray(rng.normal(size=(h//118,w//6)).astype('f')).resize((w,h),3))
            dust=clip((.47*streak+.33*stain+.19*n+.71*v-.8))*.18
            a=mix(a,[151,117,81],dust)
            R+=.08*dust
            a*=ramp(v,[0,.07,.64,.87,1],[.91,1.01,1,.955,.64])[:,:,None]
            if k=='ts':a+=color(.55*clip(.51+streak*.32)*clip((Y-475)*.01),[39,31,22])
    lum=a.mean(2).astype('f');mid=filt(lum,1.3);deep=filt(lum,5)
    if k=='rock':
        Z+=.019*(lum-mid)+.039*(mid-deep)+.061*(deep-99)
    else:
        Z+=.004*(lum-mid)+.011*(mid-deep)+.013*(deep-97)
        Z+=.047*grain+.068*fine+.107*n+.16*grit+.3*stain
    if k=='bush':Z*=.52
    Z*=np.where(R<.34,.36,1)
    R+=.019*grain+.018*fine+.022*n+.026*stain+.0011*(deep-lum)
    a+=color(grain*.96+fine*.51,[1,1,1])
    return finish(a,Z,alpha,R,M)
def finish(a,Z,alpha,R,M):
    # Differentials of the full-size high frequency displacement master.
    ty,tx=np.gradient(Z)
    norm=127.5/np.sqrt(1+tx*tx+ty*ty)
    curv=-(np.gradient(ty,axis=0)+np.gradient(tx,axis=1))
    occ=np.zeros_like(R)
    for dx,dy in [(1,0),(0,1),(1,1),(1,-1)]:
        for s in (-1,1):
            horizon=0
            for r in (2,5,11,23,47):
                horizon=np.maximum(horizon,(np.roll(Z,(s*r*dy,s*r*dx),(0,1))-Z)/(hypot(dx,dy)*r))
            occ+=np.arctan(horizon)
    oc=clip(1-occ*.101)
    a*=(.64+.36*oc+.081*np.clip(curv,-.87,.87))[:,:,None]
    R+=.094*(1-oc)
    return [bitmap(np.dstack((a,alpha))),bitmap(np.stack((128-tx*norm,128+ty*norm,128+norm),2)),bitmap(np.stack([oc,clip(R),clip(M)],2)*255)]
def produce(g):
    global rng
    layers=[Image.new(format0,(4096,4096),col) for format0,col in [('RGBA',(56,47,42,255)),('RGB',(128,128,255)),('RGB',(255,162,44))]]
    special='stitch vs ts cs boards vr tr cr vf vb tf tb cf cb bo op post fl lit ty tt rock bush wood cloth burlap'.split()
    for k,(x,y,w,h) in papers[g].items():
        clock=time.time()
        rng=atlas.rng=np.random.default_rng(seed(g+'/'+k))
        if layouts.rootkey(k) in special:out=polish(k,w,h)
        else:
            im,_,rough,metal=swatches[k]
            if (w,h)!=im.size:im=Image.new('RGB',(w,h))
            out,_=plate(k,im,rough,metal)
        for im,t in zip(layers,out):add(im,t,x,y)
        print(g,k,round(time.time()-clock,2),flush=True)
    for layer,k in zip(layers,['base','normal','orm']):
        np.save('tmp/'+g+'-'+k,np.asarray(layer))
if __name__=='__main__':
    for g in sys.argv[1:] or papers:produce(g)
