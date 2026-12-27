# Dry pigment layered over pieces of the turnaround, in surface coordinates.
# Pixel values are sRGB. Chart padding is filled before JPEG compression.
from cut import copy as originals
def read_image(name):
    im=bpy.data.images.load(os.path.abspath(name))
    im.colorspace_settings.name='Non-Color'
    W,H=im.size
    buf=np.empty(W*H*4,'f');im.pixels.foreach_get(buf)
    return buf.reshape(H,W,4)[::-1,:,:3].copy()*255
Path('tmp/source.jpg').write_bytes(hero.jpg)
oldink=read_image('tmp/source.jpg')
study=read_image('concept.png').mean(2)
def at(img,x,y):
    x=np.clip(x,0,img.shape[1]-1.01);y=np.clip(y,0,img.shape[0]-1.01)
    a=x.astype(int);b=y.astype(int)
    u=x-a;v=y-b
    if img.ndim==3:u=u[...,None];v=v[...,None]
    return blend(blend(img[b,a],img[b,a+1],u),blend(img[b+1,a],img[b+1,a+1],u),v)
def transfer(key,x,y):
    lo,d=originals[key]
    return at(oldink,lo[0]+x*d[0]-.5,lo[1]+y*d[1]-.5)
def C(x):return np.clip(x,0,1)
def S(x):
    q=C(x)
    return q*q*(3-2*q)
def G(x):return np.exp(-x*x)
def ramp(x,a,b):return S((x-a)/(b-a))
def wrap(x):return x-np.floor(x)
def edge(x):return x-np.floor(x+.5)
def cv(x,xx,yy):return np.interp(x,xx,yy)
sn=np.sin;cs=np.cos
def noise(x,y,n=0):
    a=np.floor(x).astype(int);b=np.floor(y).astype(int)
    # Interrupted brush strokes with a rough, stepped edge
    def f(i,j):return grain[(b+j+47*n)%256,(a+i+21*n)%256]
    t=np.round((x-a)*6)/6
    h=np.round((y-b)*5)/5
    return blend(blend(f(0,0),f(1,0),t),blend(f(0,1),f(1,1),t),h)
grain=np.random.default_rng(68).normal(size=(256,256)).astype('f')
def cloth(x,y):
    # Large fields, soft pooling, and a few sharp dry strokes
    return (10*noise(x/15,y/17)+6*noise((x+y*.34)/3.1,y/9,1)+
            4.2*noise((x+y*.43)/1.1,y/4,2)+3.3*noise(x,y,7))
def drag(x,y,seed):
    # Flatten the dry dabs into small broken planes. A second brush
    # turns across the first, lifting flecks of the charcoal wash.
    gouache=noise((x+.36*y)/6.4,y/9.2,seed)+.47*noise((x-.38*y)/2.8,y/4.7,seed+1)
    edges=noise((x-.67*y)/1.7,y/5.6,seed+8)+.35*rough
    return 13*(np.round(1.45*gouache)/1.45-gouache*.4)+6*edges+13*ramp(gouache+edges*.23,1.12,1.42)
def tear(d,width=1.,seed=0):
    return G((d+rough*.51)/width)*C(.43+noise(X/4,Y/4,4+seed)*.54+rough*.26)
def scuff(d,w=1):
    return (tear(d,w)+.48*tear(d+2*w,.36*w,3)+.34*tear(d-.9*w,.33*w,9))
def warm(c):
    c=np.clip(c,9,248)
    return np.stack([c*1.014+1.4,c,c*.969-.25],2)
def leather(col,d,along,width,tone):
    d=d+noise(along/7,d/20,6)*.67+rough*.37
    a=abs(d)-width
    shadow=G((a-1.8)/3.6)
    col=blend(col,9+rough*2,.75*shadow)
    g=tone+9*noise(d/2,along/22)+5*noise(d/1.1,along/7,4)+rough*5-16*d/width
    g+=15*noise(d/7,along/10,3)+8*G((d+width*.75)/1.5)
    g-=47*G((a+1.5)/1.35)
    g+=79*tear(a+.32,.74)+38*tear(a+2,.55,8)
    stitch=G((a+3.25)/.66)*ramp(abs(edge((along+d*.35)/6)),.38,.19)
    g+=stitch*(70+rough*15)
    return blend(col,g,C(.65-a))
def draped_space(u,v):
    """Rasterise positions on the relaxed yoke to paint across UV distortion."""
    m=parts[1]
    pick=m.tag=='yoke'
    p=m.pose(stand())
    q=np.zeros(u.shape+(3,),dtype='f')
    w,h=u.shape[::-1]
    for f,uv in zip(m.f[pick],m.uv[pick]):
        a,b,c=uv
        x0,y0=(uv.min(0)*[w,h]).astype(int)
        x1,y1=np.ceil(uv.max(0)*[w,h]).astype(int)
        r=np.s_[y0:y1,x0:x1]
        x=u[r]-a[0];y=v[r]-a[1]
        (dx,dy),(ex,ey)=b-a,c-a
        inv=1/(dx*ey-ex*dy)
        i=(x*ey-y*ex)*inv;j=(y*dx-x*dy)*inv
        mask=(i>=-1e-5)&(j>=-1e-5)&(i+j<=1.00001)
        A,B,C=p[f]
        q[r][mask]=A+i[mask,None]*(B-A)+j[mask,None]*(C-A)
    assert q[:,:,1].min()>1000
    return q.transpose(2,0,1)
def yoke(u,v):
    back=u>.5
    n=(wrap(2*u)-.5)*22 # transverse station, centre at front or rear
    h=abs(n)
    x=np.sign(n)*cv(h,np.arange(12),[0,30,61,92,122,152,181,207,228,237,240,241])
    # Each band of the painting follows the crest of the corresponding mesh fold.
    f=abs(x)
    def span(values):return cv(f,[0,52,104,153,201,241],values)
    lo=span([202,199,207,210,214,216])+np.where(back,-3,0)
    mid=span([243,243,247,251,258,267])
    hem=span([284,284,291,295,302,310])
    top=np.where(back,span([146,151,159,172,163,160]),span([184,149,158,171,165,156]))
    y=blend(top,lo,C((v-.36)/.196))
    y=blend(y,mid,C((v-.556)/.195))
    y=blend(y,hem,C((v-.751)/.209))
    xx=np.where(back,1359,415)+x*(1-.112*ramp(v,.751,.94))
    a=at(study,xx,y)
    # Side of the stack, brought in at the turn of the shoulders
    px=(11-h)*np.where(n<0,1,-1)*np.where(back,-1,1)
    sx=915+22*px
    sy=cv(v,[.365,.556,.751,.96],[151,207,253,289])-4.3*px
    side=at(study,sx,sy)
    # Take brush direction from the rolled cloth in the drawing. Paint
    # the volume separately so contact lines stay at the physical creases.
    a=blend(a,side,ramp(h,7.1,9.6))
    a=blend(a,77+brush*.55,ramp(a,128,180))
    speck=noise((X+.45*Y)/4,Y/12,8)
    fleck=noise((X-.29*Y)/7,Y/17,11)
    wool=brush*.48+3*speck+5*fleck+drag(X,Y,5)
    # Broad, low-contrast strokes on the rounded sides of the rolls.
    level=cv(v,[.3,.36,.414,.465,.507,.556,.604,.65,.687,.721,.751,.793,.832,.871,.92,.96,1],
               [100,103,94,86,69,47,62,76,80,72,45,60,69,72,59,43,23])
    col=level+.52*(a-73)+.82*wool
    col+=8.5*cs(n*.63+v*7.8)+6*sn(1.7*n-v*19)-10*ramp(h,8.2,11)
    col+=11*noise((X-.45*Y)/12,Y/17,9)
    col-=14*G((h-3.25)/1.31)*ramp(v,.27,.71)
    # Brush the worn seats across the physical surface. Two shallow cups,
    # each entirely outside the broad band which bears the tension.
    px,py,pz=draped_space(u,v)
    ax=abs(px)
    d1=(ax-266+5*sn(pz*.021))/104
    d2=(pz-6*sn(px*.03))/116
    pocket=np.sqrt(d1*d1+d2*d2)
    grain1=noise(px/27,(pz-px*.32)/18,9)
    grain2=noise(px/14,(pz+px*.4)/5.5,6)
    pocket+=grain1*.042+grain2*.028+.015*rough
    felt=88+.41*wool+10*grain1+7*grain2+4*noise(px/4,pz/9,8)
    felt-=57*ramp(pocket,1.08,.49)
    felt+=10*G((pocket-1.08)/.26)
    felt+=19*tear((pocket-.73)*29,1.8)
    felt+=6*noise(px/53,(pz+px*.19)/8,12)*G((pocket-.73)/.47)
    # A continuous dark folded facing, plain on the top, with a
    # turned edge. The ink pools against the neck and at the back seam.
    radius=np.sqrt(px*px+pz*pz*.76)+1.45*sn(1.7*n)+.72*rough
    fold=radius-79
    facing=74+.69*brush+16*G(fold/10)-37*G((fold-12)/4)
    facing+=51*tear((fold-3)*.5,1.27)+10*noise(X/20,Y/3,9)
    facing-=48*ramp(v,.04,.0)
    felt=blend(facing,felt,ramp(fold,12,26))
    a=blend(felt,col,ramp(v,.296,.4))
    # Short scuffs at the outside of the load mark. Broad torn brush heads
    # break into narrow gaps at both ends, never a white ring around it.
    lip=.359+.01*sn(n)-.016*G((h-8)/1.4)
    upper=(v-lip)*224+1.8*noise(X/17,Y/9)
    dash=ramp(noise(X/18,Y/11,1)+.6*sn(X/31),-.66,.45)
    light=ramp(h,3.3,6.3)*ramp(h,10,8.1)
    a+=light*(12*G(upper/6)+114*scuff(upper-1,2.23)*(.31+.69*dash))
    a+=light*G((upper+6)/7)*tear((pocket-1.16)*33,2.6)*68
    a+=ramp(v,.34,.45)*5*noise((X-.3*Y)/4,Y/10,8)
    # Thumb-wide chips of light lie across the turn of the shoulder.
    # Leave most of the outer roll matte even on the lit side.
    a+=light*G((upper-.6)/5.7)*C(.6+dash)*C(.26+noise(X/8,Y/7,13)+.36*rough)*64
    a+=light*38*tear(upper-4,1.52)*C(.4+fleck)
    for l in [.556,.751,.98]:
        d=(v-l)*224+noise(X/14,Y/8)*1.56+rough*.54
        a=blend(a,17+rough*3,G((d-1)/4.1)*.8)
        a-=12*G((d-5)/5)
        a+=26*tear(d+6.4,1.1)+14*tear(d+8.2,.83)
        # Loose running stitches worked into the bottom of each pad.
        q=d+10+1.4*sn(.16*X)+.5*rough
        seam=G(q/.8)*ramp(abs(edge((X+d*.42)/6.8)),.30,.11)
        a+=seam*(91+rough*13)*C(.54+.44*noise(X/19,Y/8))
    a*=1-.57*ramp(v,.94,1)
    a+=ramp(v,.35,.44)*scuff((h-8.64)*16+sn(Y/7)*3,1.82)*dash*74
    a+=6*G((h-8)/1.21)*G((v-.46)/.41)
    # Grip straps: each runs up the front, round the load bed and down across
    # the opposite scapula. Tension and the overlap cast their own ink shadows.
    c=cv(v,[0,.10,.205,.30,.36,.46,.556,.75,.96,1],[225,169,111,101,97,100,101,101,102,107])
    bc=cv(v,[0,.10,.205,.30,.36,.42,.556,.683,.75,.96,1],[225,169,111,101,92,79,48,5,-13,-75,-88])
    cross=ramp(v,.322,.439)
    # Match the coordinates through the turn at the crest. At the back,
    # each band crosses the whole way to the opposite armpit.
    sx=blend(np.where(back,-px,px)*.61,x,cross)
    # Keep both straps taut across the three rounded fronts and the
    # fold between each pair of pads, with a soft turn under the base.
    tension=ramp(v,.423,.507)*ramp(v,.974,.914)
    bc=blend(bc,(py-1424)*.869,tension*.73)
    sx=blend(sx,np.where(back,-px,px)*.61,tension*.82)
    centre=blend(93+.04*pz,np.where(back,bc,c),cross)
    for s in [-1,1]:
        width=blend(13.8,np.where(back,18.0,13.8),cross)
        d=sx-s*centre
        shade=np.where(back,115,110)+9*sn(v*14+1)-20*ramp(v,.48,.91)+8*G((v-.34)/.06)
        path=blend((pz+160)*.46,Y,cross)
        shade+=5*noise(Y/10,X/17,16)-26*ramp(v,.85,1)
        a=leather(a,d*.77,path,width*.82,shade)
        a+=29*tear(d*.77-width*.58,.76)*ramp(v,.86,.43)
        a-=22*G((d*.77+width*.57)/1.1)
        # Folded leather keepers at front
        mask=(v>.555)&(v<.69)&(abs(d)<18)&~back
        buckle=np.maximum(abs(d)*.74-10,abs(v-.619)*210-10)
        keeper=79+brush+41*G((buckle+2)/4)-54*G(buckle/1.2)+106*tear(buckle+1.9,.94)
        a=blend(a,keeper,mask*C(2-buckle))
    return a
def quilt(u,v):
    # Five square courses, gathered at the corners. Vary the depth of the
    # stitch valley so the cloth flattens at worn patches.
    h=wrap(u*2);side=abs(h-.5)*2
    T=2*pi*u
    i=12*u+.039*sn(v*9+T*3)+.045*sn(v*15-7*T)+noise(X/20,Y/14)*.022
    j=cv(v,[0,.22,.474,.725,.915,1],[0,1,2,3,4,4.33])+.057*sn(T*4+v*7)+.031*sn(T*9+v*2)+noise(X/9,Y/22,3)*.036
    a=edge(i)*37;b=edge(j)*43
    n=noise(np.floor(i),np.floor(j),5)
    # Slightly matted wadding, shallow thread channels and uneven corner
    # tacks. Let the wash carry across each square without a hard border.
    col=76+brush*.62+drag(X,Y,8)*.62+6*n+7*cs(T*2+2.6)
    col+=8*noise((X+.32*Y)/7,Y/14,14)+6*noise((X-.19*Y)/5,Y/10,13)
    col+=7*G((b-7)/7)+4*G((a-5)/7)
    pull=.82+.28*noise(X/15,Y/23,5)
    col-=10*G((a+2)/5)+11*G((b+2)/4)
    col-=(20*G(a/1.12)+19*G(b/1.09))*pull
    col-=23*G(a/4.3)*G(b/5.6)
    col+=17*tear(a-1.6,.65)+17*tear(b-1.7,.77)
    col+=28*G((a-1)/.72)*ramp(abs(edge(j*7+a*.08)),.30,.12)
    col+=23*G((b-1)/.75)*ramp(abs(edge(i*6-b*.068)),.26,.11)
    col+=11*noise((X-.32*Y)/13,Y/22,4)
    col-=16*ramp(side,.51,.99)
    col-=9*G((v-.14)/.102)
    col*=.42+.58*ramp(v,0,.27)
    # One broad hem swept with pale, broken warp ends.
    bottom=(v-.969)*190+.55*sn(41*u)
    col+=11*ramp(v,.913,.955)-26*G((bottom+8)/1.3)
    col+=13*tear(bottom+6,1.2)+33*tear(bottom+.7,1.4)
    col+=66*scuff(bottom,1.42)*C(.6+noise(X/9,Y/7,12))
    col=blend(col,24+brush*.45,ramp(v,.979,1))
    col+=81*scuff((side-.833+.026*sn(v*13+u*9))*110,1.87)*ramp(v,.3,.94)*C(.45+noise(X/10,Y/13,5))
    col-=34*G((1-side)*18)*ramp(v,.68,.93)
    # Off-centre line of the cloth overlap down the breast
    d=(u-.25)*440+.78*sn(v*12)+rough*.31
    col-=25*G(d/1.53)+10*G((d-2)/2)
    col+=33*tear(d+2,1)
    # The two free strap ends disappear under the arms
    for s in [-1,1]:
        l=np.where(u>.5,.213,.265)+v*.87
        dx=(h-.5-s*l)*216
        col=blend(col,leather(col,dx*.78,Y,11.4,66-19*ramp(v,.01,.18)),ramp(v,.225,.108))
    return col

def roll(u,v):
    # Broad strands laid diagonally, with a few fibres catching paper light.
    phase=u*12+v*.85+.046*sn(u*2*pi*4+v*8)+noise(X/10,Y/10)*.029
    f=wrap(phase);d=edge(phase)*27
    local=wrap(u*3+.45)
    tex=at(study,1319+87*local,cv(v,[0,.31,.55,.83,1],[56,57,68,80,82]))
    base=147+.67*brush+(tex-175)*.24+17*G((v-.32)/.24)-42*ramp(v,.58,1)
    fibre=noise(phase*22,v*5,4)
    base+=fibre*6+12*G((f-.28)/.30)
    base-=38*G((d+.6)/2.27)+22*G((d+3.2)/5)+29*G((d+.3)/1.05)
    base+=32*tear(d-1.65,1)+19*tear(d-5,1.2)
    base+=23*G((f-.61+.13*sn(phase*4+v*3))/.049)*C(fibre*.5+.5)
    base+=48*scuff((v-.31)*70,1.98)*C(.65+sn(u*37))
    base+=11*noise(phase*11,v*5,7)+8*noise(phase*4,v*6,3)
    base+=25*tear(edge(phase*3.0+.3*sn(v*7))*9,1.17)
    base-=17*G((v-.91)/.1)
    base+=10*noise(phase*9,v*9,9)
    return base-2-25*ramp(v,.22,0)

def sleeve(u,v,s):
    a=(u-.5)*2
    t=a*pi
    # Fold at elbow, turned band. Shadow falls across the arm from the
    # low shoulder, the unbleached cuff has a narrow worn lower edge.
    col=76+brush*.61+.69*drag(X,Y,9)+7*noise((X-.3*Y)/14,Y/20,8)
    col+=6*noise(X/11+v,Y/9,7)-17*abs(a)+8*cs(t*2+1.3)
    i=4*u+sn(v*7+u*9+s)*.042
    j=1.6*v+.081*sn(t*2+s+v*6)
    for b in (edge(i)*37,edge(j)*64):
        col-=9*G(b/5)+13*G((b+1)/1.7)
        col+=16*tear(b-2.8,1)
    f=(v-.59)*108+5*sn(2*t+s)+4*sn(t+.62)
    col+=14*G((f+7)/6)-18*G((f-.2)/3)
    col*=.36+.64*ramp(v,0,.61)
    cuff=(v-.727+.015*sn(2*t+v))*132+rough*.42
    col+=16*ramp(cuff,0,4)-29*G(cuff/1.22)
    col+=47*tear(cuff-2,1.2)+37*scuff(cuff-18,1.3)
    col+=71*scuff((a+.043*sn(v*13))*75,2.35)*C(.15+noise(X/19,Y/13,8))*ramp(v,.38,.83)
    return blend(col,21+brush*.4,ramp(v,.878,.97))

def mitt(u,v,h):
    s=1 if h=='L' else -1
    a=u-.5;t=a*2*pi
    d=abs(a)
    # A few low diagonal creases on the undersleeve, then the overlapping
    # strips of dull, tar-dark linen. Their grain follows the winding.
    body=68+.61*brush+.54*drag(X,Y,3)+7*cs(t)-5*sn(t*3+v*7)
    for i,yy in enumerate([.178,.275,.397]):
        b=(v-yy)*156+4*sn(t*2+1.6*i)+3*cs(t+s*3*i)+.6*rough
        body+=11*G((b+4)/4.5)-19*G(b/2.2)
    body*=.49+.51*ramp(v,.11,.22)
    cuff=.465+.028*sn(2*t+1)+s*.015*cs(4*t)
    m=(v-cuff)*155
    turns=43+brush*.64+6*cs(t)+5*sn(t*3+1)+6*noise(X/11,Y/3.4,4)
    for i,yy in enumerate([.523,.581,.646,.746,.814]):
        b=(v-yy)*156+4*sn(t+1.4*i)+2*cs(t*2+s*2*i)+.42*rough
        turns+=10*G((b+2.5)/1.7)-23*G(b/1.3)+14*tear(b+1.4,.7)
    turns+=13*G((m-4)/2.6)-20*G(m/1.3)+27*tear(m-2,1.2)
    cuffedge=(v-.692)*156+rough*.23
    turns+=13*G((cuffedge+3)/2.6)+32*tear(cuffedge+1.4,1.1)
    turns-=29*G((cuffedge-1)/1.65)
    col=blend(body,turns,ramp(m,-1,1))
    # The hole is on the back of the hand. A couple of yarns still span
    # the opening. Keep the old fingers and the skin of the knuckles.
    skin=transfer('fist'+h,u,C(1-(v-.72)/.28)).mean(2)
    y=Y-125
    x=X-57+s*2.4-y*.28
    rag=(np.sqrt((x/10.8)**2+((y+1)/10.7)**2)-1)*12+noise(X/4,Y/3,4)*2.1+noise(X/2,Y/5)*1.2+rough*.71
    rag+=1.42*noise(X/2.7,Y/6,6)+1.18*sn(x*.87+Y*.38)
    col=blend(col,skin*.90+4*rough-4,C(-rag))
    col+=tear(rag-1,1.26)*67+33*G(rag/1.6)
    col+=35*tear(rag-4,.57)
    for q1,z1 in [(-6,.11),(-1,.21),(5,.27)]:
        t1=y-q1-z1*x-.6*sn(.3*x)-.25*rough
        col-=44*G((t1-1)/.85)*ramp(rag,1,-2.5)
        col+=72*G(t1/.62)*ramp(rag,3,0)
    col-=32*G((rag-3)/1.63)
    col+=G((rag+4)/5)*ramp(sn(1.88*X+.37*y+rough*.5),.48,.95)*29
    tips=(v-.889+.044*G((u-.197)/.096))*156+cs(4*t)-1.7*sn(t+1)+rough*.48
    col=blend(col,skin*.93,ramp(tips,0,1))
    col+=29*tear(tips+1.8,.92)-31*G((tips-.33)/1.23)
    return col

def leg(u,v,h):
    s=1 if h=='L' else -1
    k=wrap(u*2)
    t=(u-.25)*pi*2
    rear=u>.5
    a=(k-.5)*2
    # Mottled linen trouser with broad changes of plane taken from the study
    x=np.where(rear,1360-s*43,409+s*46)
    y=cv(v,[0,.13,.235,.292,.36,.457],[520,553,587,606,630,657])
    norm=sn(a*1.52)
    shade=at(study,x+norm*cv(v,[0,.22,.34,.44],[26,23,26,25]),y)
    shade=blend(shade,58+.25*brush,ramp(shade,93,126))
    fold=sn(t*3+v*19+s)
    col=shade*.92+10+brush*.51+4*fold-6*abs(a)+drag(X,Y,1)*.51
    f0=edge(v*12.5+.31*sn(2*t+v*23)+.075*sn(t*4))*26
    col+=ramp(v,.18,.32)*(12*G((f0-4)/4)-24*G(f0/2.1)+14*tear(f0-2,.76))
    col+=11*G((a+.4+.16*sn(v*25))/.29)*ramp(v,.43,.19)
    col*=.61+.39*ramp(v,.037,.22)
    col+=43*scuff((u-.559)*150-3*fold,2.06)*ramp(v,.10,.22)*C(noise(X/13,Y/15,13)+.23)
    col-=11*G((u-.5)*26)
    col+=23*tear(f0-1.7,.99)*ramp(v,.18,.38)
    col+=6*noise((X+Y*.67)/6,Y/14)*G((v-.24)/.11)
    col+=8*G((v-.31)/.023)*noise(X/21,Y/9,8)
    # Cloth strips change direction halfway down, low light under every turn
    knot=.459+.004*sn(t*2+1)
    yy=cv(v,[.454,.515,.601,.736],[663,692,740,807])
    bandphoto=at(study,np.where(rear,1359-s*45,410+s*47)+norm*cv(v,[.46,.60,.743],[18,15,11]),yy)
    linen=149+.65*brush+.25*(bandphoto-175)+11*sn(t*2+.65)+10*noise(X/8,Y/8,6)
    linen+=13*G((a+.23)/.39)-25*abs(a)**3
    linen-=31*ramp(v,.62,.753)
    linen-=57*G((v-knot)*65)
    for i,colv in enumerate([.481,.519,.554,.594,.635,.682,.717]):
        q=(v-colv)*323+sn(t+.46*s)*[2,6,10,9,6,-7,-6][i]+noise(X/12,Y/13,2)*1.14+.4*rough
        linen-=45*G((q-1)/.97)+21*G((q-2.5)/2.97)
        linen+=18*G((q+1.7)/1.45)+42*tear(q+.7,1)
    linen+=67*scuff((u-.44)*151+sn(v*42)*2,2.7)
    linen-=87*G((u-.75)/.054)*G((v-.54)/.067)
    col=blend(col,linen,ramp(v-knot,-.005,.005))
    # soft toe, welt and nearly black sole
    boot=51+brush*.58+.47*drag(X,Y,4)+12*cs(t)+12*sn(t*3+v*6)
    boot+=G((v-.9)/.041)*G((u-.25)/.14)*(67+brush)
    boot+=10*noise(X/19,Y/4,6)
    boot+=65*tear((v-.92)*325+.45*sn(t*3),.9)*G((u-.25)/.15)
    boot+=43*scuff((u-.66)*153-sn(Y*.22),1.24)
    for i,y in enumerate([.766,.817,.866,.938]):
        D=(v-y)*323+2.8*sn(t+i*2)+.5*rough
        boot+=40*tear(D+1.3,1.2)-22*G(D/1.8)
    boot+=47*scuff((u-.483)*150+sn(Y*.2),1.35)
    boot+=59*tear((v-.956)*323,1.55)-54*ramp(v,.956,.976)
    return blend(col,boot,ramp(v+.005*cs(t*3),.733,.739))

def fill(key,u,v):
    if key in originals:
        return transfer(key,u,v)
    if key=='yoke':c=yoke(u,v)
    elif key=='quilt':c=quilt(u,v)
    elif key=='roll':c=roll(u,v)
    elif key.startswith('leg'):c=leg(u,v,key[-1])
    elif key.startswith('mitt'):c=mitt(u,v,key[-1])
    elif key.startswith('sleeve'):c=sleeve(u,v,1 if key[-1]=='L' else -1)
    elif key=='seat':c=33+brush*.73
    elif key.startswith('tie'):
        f=wrap(8*u)
        c=135+12*noise(X/2,Y/12,8)+brush*.86
        c+=26*sn(f*3.8+sn(v*8)) +38*tear(f*9-2,1.1)
        c-=67*G((v-.459)/.092)+31*G((v-.86)/.036)
        c+=77*tear((v-.84)*48,1.3)
        knot=126+brush*1.12+42*cs(u*7*pi-v*8)+27*sn(17*v)
        knot-=81*G((v-.343-.063*sn(u*8*pi))/.032)
        knot+=78*tear((v-.282-.063*sn(u*8*pi))*47,1.25)
        c=blend(knot,c,ramp(v,.36,.413))
    else:c=19+brush*.36
    return warm(c)

atlas=np.full((768,768,3),37.,dtype=np.float32)
for key,(x,y,w,h) in charts.items():
    # Oversample the jagged marks, then bleed 4 pixels into the gutter.
    ss=2 if key not in originals else 1
    Y,X=(np.mgrid[0:h*ss,0:w*ss].astype('f')+.5)/ss
    rough=noise(X*1.25,Y*1.34,10)+.5*noise(X*.63,Y*.87,1)
    brush=cloth(X,Y)+1.7*rough
    rgb=fill(key,X/w,Y/h)
    col=rgb.reshape(h,ss,w,ss,3).mean((1,3))
    if key in ['roll','yoke','quilt']:
        half=5
        for r in range(half):
            mid=(col[:,r]+col[:,-r-1])*.5
            f=smooth((r+.11)/half)
            col[:,r]=blend(mid,col[:,r],f)
            col[:,-r-1]=blend(mid,col[:,-r-1],f)
    atlas[y-4:y+h+4,x-4:x+w+4]=np.pad(col,((4,4),(4,4),(0,0)),mode='edge')
def jpeg():
    im=bpy.data.images.new('Ash linen',768,768,alpha=False)
    im.colorspace_settings.name='Non-Color'
    data=np.ones((768,768,4),'f');data[:,:,:3]=np.clip(atlas[::-1]/255,0,1)
    im.pixels.foreach_set(data.ravel())
    im.update()
    im.filepath_raw=os.path.abspath('tmp/bearer.jpg')
    im.file_format='JPEG'
    im.save(quality=97)
    im.colorspace_settings.name='sRGB'
    im.reload()
    mat=bpy.data.materials.new('Ash linen')
    mat.use_nodes=True
    N=mat.node_tree;N.nodes.clear()
    o=N.nodes.new('ShaderNodeOutputMaterial');e=N.nodes.new('ShaderNodeEmission')
    t=N.nodes.new('ShaderNodeTexImage');t.image=im;N.nodes.active=t
    N.links.new(t.outputs['Color'],e.inputs[0]);N.links.new(e.outputs[0],o.inputs[0])
    for m in parts:m.ob.data.materials.append(mat)
jpeg()
