def paint(key,u,t,x,d,z,nx,nd,nz,side):
    sn=-np.sin(u*2*pi)
    cs=-np.cos(u*2*pi)
    diff=np.clip((nz*.6+nd*.59-nx*.44),-1,1)
    if key.startswith('light'):
        dist=((u-.5)**2+(t-.5)**2)*4
        glint=bump(u,.35,.105)*bump(t,.33,.115)
        return col([255,112,6])+tone(col([0,132,113]),np.exp(-dist*2.45))+tone(col([0,92,180]),glint)
    if key.startswith('drop'):
        c=col([210,127,43])+tone(col([47,76,62]),.42+.36*diff+.34*sn)
        c+=tone(col([68,87,85]),bump(t,.65,.15)*(bump(u,.22,.086)+bump(u,.67,.088)))
        c=tone(c,1-.16*bump(t,.92,.14))
        return tone(c,1-.27*ramp(.78,1,t))
    if key=='wick':
        c=lerp(col([50,29,20]),col([114,61,32]),.35+diff*.35+.13*np.sin(u*32))
        c=lerp(c,col([222,131,63]),ramp(.14,.04,t)*.95)
        return lerp(c,col([255,230,153])+col([0,16,28])*np.cos(u*2*pi)[:,None],ramp(.39,.69,t))
    if key=='candle':
        # The candle is painted around its circumference
        cy=37+t*52
        ca=sample(C,576+sn*15,cy)
        cb=sample(C,1612-sn*15,cy)
        cc=sample(C,1083+cs*15,cy)
        c=lerp(lerp(cb,ca,ramp(-.26,.26,cs)),cc,ramp(.68,.24,abs(cs)))
        c=lerp(c,col([255,245,197]),bump(t,.035,.054)*.86)
        return tone(c,.98+.064*diff+.04*np.cos(6*u*pi+t*2))
    if key=='head':
        yy=t*664-76
        i=(u-.5)*26
        j=abs(i)
        px=x/.56
        py=np.maximum(0.,yy)
        # project forward onto the skin and sweep the temple locks round to profile
        half=curve(py,(0,126),(64,155),(120,201),(200,214),(239,210),(274,245),(310,272),(369,242),(406,203),(478,215),(517,264),(540,268),(607,216))
        ax=np.clip(px,-half,half)
        ax=np.where(abs(i)<5,px,ax)
        ax*=1-.16*ramp(114,32,py)*ramp(3,6,j)
        c=sample(A,643+ax,py)
        ax2=(x-40*np.sign(x))/12.
        glowdist=np.sqrt(ax2*ax2+((z-1618)/12.3)**2)
        c=lerp(c,col([255,121,4])+tone(col([0,108,114]),np.exp(-glowdist**2*2.6)),ramp(1.2,.70,glowdist)*(j<3.5))
        c=lerp(c,col([255,255,241]),bump(ax2,-.24,.23)*bump(z,1622,3))
        # profile
        sy=py
        low=curve(py,(0,1425),(48,1419),(106,1353),(186,1331),(240,1343),(310,1294),(343,1298),(392,1341),(420,1325),(460,1220),(500,1203),(550,1220),(588,1217))
        high=curve(py,(0,1620),(30,1625),(67,1761),(102,1783),(171,1760),(440,1711),(518,1690),(547,1629),(590,1605))
        sx=np.clip(1471+d*1.76,low,high)
        sx=np.minimum(sx,1664+15*ramp(230,174,py))
        sc=sample(A,sx,sy)
        sc=lerp(sc,sample(A,np.maximum(sx-50,low+15),sy),ramp(5.5,7.2,j)*bump(py,393,79)*ramp(9,7.5,j))
        cheeks=ramp(260,346,py)*ramp(560,490,py)
        profileMix=ramp(4.1,7.15,j)
        profileMix+=cheeks*(ramp(135,100,d)*ramp(2.6,4.5,j)-profileMix)
        c=lerp(c,sc,profileMix)
        c=lerp(c,col([231,163,76])+tone(col([22,34,31]),np.sin(i*1.7)),ramp(35,6,c[:,0]-c[:,2])*ramp(180,131,py))
        # nape, rear curls
        bx=1610-x*.282
        by=94+py*.15
        back=sample(C,bx,by)
        c=lerp(c,back,ramp(9,11.3,j))
        c=lerp(c,col([233,162,78])+tone(col([22,31,28]),np.sin(i*1.7)),ramp(45,11,c[:,0]-c[:,2])*ramp(180,131,py))
        top=lerp(sample(C,1611-sn*18,89+yy*.097),sample(C,577+sn*18,89+yy*.097),ramp(-.34,.34,cs))
        return tone(lerp(top,c,ramp(15,126,yy)),.985+.05*diff+.025*nz)
    if key=='coat':
        # Waistcoat artwork follows the convex chest and the seam of the belt.
        y=t*890-21
        scale=curve(y,(-21,1.16),(60,1.28),(220,1.32),(360,1.42),(435,1.32),(594,1.16),(671,1.15),(869,1.14))
        a=np.clip(x*scale,-252,252)
        front=sample(B,557+a,np.maximum(0,y))
        back=sample(B,1624-a,np.maximum(0,y))
        c=lerp(back,front,ramp(-.16,.16,cs))
        c=lerp(c,col([46,43,52]),ramp(.43,.03,abs(cs))*ramp(110,263,y)*.74)
        # neckline
        hair=sample(A,643+x*1.00,592+t*780)
        hairb=sample(C,1611-x*.15,182+t*165)
        c=lerp(lerp(hairb,hair,ramp(-.5,.43,cs)),c,ramp(0,.084,t))
        c=lerp(c,col([236,170,83])+tone(col([18,41,35]),np.cos(u*68)),ramp(119,162,abs(x))*ramp(107,51,y)*ramp(104,52,c[:,0]-c[:,2]))
        yb=54+(y-671)*.69
        a=sn*(108+(y-671)*.2)
        lower=lerp(sample(D,1111-a,yb),sample(D,425+a,yb),ramp(-.28,.28,cs))
        c=lerp(c,lower,ramp(668,701,y))
        c=tone(c,1-ramp(715,862,y)*.4*ramp(.90,1.,abs(cs)))
        cool=col([1.13,1.26,1.38])
        c=lerp(c,c*cool,ramp(1.4,1.,c[:,0]/(c[:,2]+1)))
        return tone(c,.98+.06*diff)
    if key.startswith('sleeve'):
        l=curve(t,(0,0),(.136,74),(.546,304),(.755,427),(.79,437),(.9,493),(.927,502),(1,538))
        h=np.clip(((abs(x)-215)*.81915+(z-1370)*.57358)/70,-1,1)
        h=cs*.83+.04*h
        # turn of sleeve in its pattern
        cx=curve(l,(0,305),(74,275),(166,243),(266,185),(304,165),(345,143),(427,113),(437,107),(493,66),(502,66),(538,43))
        cy=curve(l,(0,110),(74,185),(166,279),(266,380),(304,436),(345,477),(427,548),(437,580),(493,641),(502,651),(538,693))
        # wrap the outer painted edge to the top of the sleeve
        edge=curve(l,(0,260),(74,247),(166,215),(266,163),(304,127),(345,105),(427,66),(437,39),(493,9),(502,8),(538,26))
        top=curve(l,(0,89),(74,165),(166,245),(266,345),(304,404),(345,445),(427,508),(437,544),(493,602),(502,617),(538,659))
        cy+=np.where(h>0,(top-cy)*h, -40*h)
        cx+=np.where(h>0,(edge-cx)*h, -54*h)
        cloth=sample(B,np.clip(cx,1,323),np.minimum(721,cy))
        cloth=lerp(cloth,col([49,46,60]),ramp(-.65,-1,h)*.63)
        cloth=lerp(cloth,col([126,106,86]),ramp(433,445,l)*ramp(32,-4,cloth[:,0]-cloth[:,2])*.75)
        c=lerp(cloth,cloth*col([1.14,1.28,1.40]),ramp(1.51,.97,cloth[:,0]/(cloth[:,2]+1)))
        wax=col([216,136,57])+tone(col([57,80,71]),nd*.52+nx*side*.56+.11)
        c=lerp(c,wax,ramp(493,512,l))
        c=lerp(c,col([39,36,46]),ramp(160,0,l)*ramp(.51,-.46,h)*.91)
        c=lerp(c,col([239,177,87])+tone(col([18,41,39]),np.cos(u*31)),ramp(42,0,l)*ramp(.23,.71,h))
        c=lerp(c,c*col([.67,.76,.95])+col([3,1,5]),ramp(84,158,l)*ramp(406,278,l)*ramp(.38,.88,h))
        return tone(c,.95+.09*diff)
    if key.startswith('tails'):
        # circumference and height of the cut panels
        j=u*16
        f=ramp(6.8,5.2,j)
        seam=ramp(.18,.0,t)
        a=147.6*np.maximum(0,np.sin(j*pi/12))
        k=curve(j,(0,65),(1,87),(2,120),(3,163),(4,185),(5,209),(6,218),(7,211),(8,186),(9,169),(10,123),(11,80),(12,47),(13,38),(14,51),(15,63),(16,65))
        k=a+(k-a)*np.clip(t/.76,0,1)
        yend=curve(j,(0,307),(1,347),(2,392),(3,424),(4,402),(5,413),(6,416),(7,404),(8,443),(9,422),(10,389),(11,447),(12,372),(13,308),(16,307))
        y=190.62+(yend-190.62)*np.clip(t/.76,0,1)
        c=lerp(sample(D,1111-side*k,y),sample(D,425+side*k,y),ramp(7,5,j))
        c=lerp(c,col([49,37,47]),ramp(12,13,j)*ramp(15.9,15,j))
        c=tone(c,1+.11*np.sin(j*3.8)*ramp(.0,.56,t)+.055*diff)
        c=lerp(c,c*col([1.13,1.26,1.38]),ramp(1.4,1,c[:,0]/(c[:,2]+1)))
        c=tone(c,1-ramp(.45,0,t)*.4*ramp(.9,1,abs(np.cos(j*pi/12))))
        amount=ramp(.05,1.1,j)*ramp(12.9,11.86,j)
        border=.72+.032*np.sin(j*2.78+side)+.018*np.sin(j*6)
        wax=col([219,142,59])+tone(col([43,74,65]),.31+diff*.39+.48*np.sin(j*4))
        c=lerp(c,wax,ramp(border-.105,border+.014,t)*amount)
        c+=tone(col([36,56,44]),bump(t,border+.025,.019)*amount)
        c=lerp(c,col([48,32,41])+tone(col([14,12,15]),diff),ramp(.77,.85,t))
        return tone(c,1-ramp(.78,.88,t)*ramp(1.07,.87,t)*.59)
    if key.startswith('boot'):
        y=curve(t,(0,562),(.08,576),(.2,619),(.34,708),(.4,733),(.43,755),(.47,784),(.59,831),(.68,867),(.78,893),(.85,924),(.91,946),(.95,960),(1,963))
        rad=curve(t,(0,42),(.34,41),(.43,45),(.59,34),(.68,37),(.78,49),(.85,60),(.95,49))
        face=sample(D,425+side*(80+rad*sn+np.clip((t-.68)*105,0,30)),y)
        back=sample(D,1111-side*(79+rad*sn),y)
        c=lerp(back,face,ramp(-.14,.28,cs))
        cy=curve(t,(0,537),(.08,547),(.2,569),(.34,607),(.4,616),(.43,622),(.47,630),(.59,651),(.68,663),(.78,675),(.85,684),(.91,691),(.95,695),(1,696))
        sidec=sample(C,curve(t,(0,1077),(.34,1065),(.47,1064),(.59,1066),(.68,1079),(.78,1088),(.95,1088))+rad*.35*cs*np.where(t>.73,2,1),cy)
        c=lerp(c,sidec,ramp(.63,.17,abs(cs))*ramp(.39,.72,t))
        c=lerp(c,col([45,28,26]),ramp(.939,.96,t))
        return tone(c,(.72+.31*ramp(0,.12,t))*(1+.15*diff))
    # amber translucent hands, honey at joints and fingertips
    shine=np.clip(.79*nd+.44*side*nx+.31*nz,0,1)
    c=col([195,111,37])+tone(col([60,88,67]),.2+diff*.48+shine*.49)
    if 'palm' in key:
        c=tone(c,1-.23*ramp(.65,1,t))
        c+=tone(col([20,27,21]),np.sin(10*pi*u+t*1.23)*t)
        c+=tone(col([38,33,26]),bump(t,.75+.04*np.sin(u*31),.075)*np.sin(10*pi*u)**2)
        c+=tone(col([25,31,32]),bump(u,.22-.065*t,.032))
    else:
        c=tone(c,.82+.18*ramp(.0,.26,t)-.17*bump(t,.46,.073))
        c=lerp(c,col([255,223,139]),bump(t,.78,.14)*shine**3)
    return c+tone(col([46,48,46]),shine**23)
