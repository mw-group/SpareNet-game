from topology import *
# UV rectangles in texels, origin at top left
rect={'mask':(7,7,685,342),'coat':(7,354,685,676)}
for i,k in enumerate('LR'):
    rect['leg'+k]=(697,7+209*i,1017,204+209*i,1)
    rect['boot'+k]=(697,425+131*i,1017,544+131*i)
    rect['sleeve'+k]=(7+345*i,688,340+345*i,872,1)
    rect['hand'+k]=(7+i*176,884,171+i*176,1017)
    rect['sole'+k]=(697+i*166,688,851+i*166,755)
    rect['drop'+k]=(697+i*90,767,775+i*90,876)
    for j in range(5):
        rect['digit'+k+str(j)]=(359+j*65,884+i*73,412+j*65,945+i*73)
        x=697+33*j
        rect['end'+k+str(j)]=(x,888+32*i,x+20,908+32*i)
    rect['tip'+k]=(865+33*i,888,885+33*i,908)
rect.update({'dish':(697,958,908,1017),'wick':(876,767,932,875),'ember':(865,920,885,940),
             'light-1':(944,767,1017,840),'light1':(944,852,1017,925)})
atlas=np.empty_like(uv)
for i,k in enumerate(CH):
    x,y,r,b,*rot=rect[k]
    atlas[i]=(x,y)+(uv[i][:,::-1] if rot else uv[i])*(r-x,b-y)
def sat(t):return np.clip(t,0,1)
def sm(a,b,t):
    f=sat((t-a)/(b-a))
    return f*f*(3-2*f)
def mix(a,b,t):
    return a+(np.asarray(b)-a)*np.asarray(t)[...,None]
def rgb(x):return np.asarray(x)[:,None]
def gauss(x):return np.exp(-x*x)
def tex(im,x,y):
    x=np.clip(x,0,im.shape[1]-1.001);y=np.clip(y,0,im.shape[0]-1.001)
    u=x.astype(int);v=y.astype(int)
    return mix(mix(im[v,u],im[v,u+1],x-u),mix(im[v+1,u],im[v+1,u+1],x-u),y-v)
def prepare(reader):
    global h,c,headbounds
    c=reader('concept.png')
    h=reader('head.png')
    # traced outer boundaries protect against background contribution on the profiles
    headbounds=[]
    for a,b in [(30,606),(600,1170),(1170,1730)]:
        mask=(h[:,a:b,1]>h[:,a:b,2]+2)&(h[:,a:b,1]>63)
        left=mask.argmax(1)+a+5;right=b-mask[:,::-1].argmax(1)-6
        headbounds.append((left,right))
def headpaint(q,idx):
    xf,yf,xs,ys,xb,yb,m=q.T
    def scan(n,x,y):
        y=np.clip(y,94,817)
        l,r=headbounds[n]
        lo=l[y.astype(int)];hi=r[y.astype(int)]
        mid=(lo+hi)*.5
        at=(hi-lo)*.5
        # compress near-silhouette strokes smoothly so the crown carries a clean highlight
        d=(x-mid)/np.maximum(at,1)
        compressed=mid+at*.98*np.tanh(d*1.14)
        resize=sm(343,231,y)
        x=x+(compressed-x)*resize
        return tex(h,np.clip(x,lo,hi),y)
    xc=np.interp(yf,[90,250,384,475,580,720,817],[330,328,337,341,344,344,344])

    fr=scan(0,xf+xc,yf)
    rr=np.hypot((abs(xf)-60)/14,(yf-482)/14)
    fr=mix(fr,np.array([25,41,48])+rgb(gauss(rr*.55))*[28,95,116],1-sm(.76,1.53,rr))
    # avoid projecting the profile's far eye onto the near temple
    sd=scan(1,np.maximum(xs,780-55*sm(410,295,ys)),ys)
    ba=scan(2,xb+1445,yb)
    t=np.where(m>0,sm(.09,.91,m),sm(-.06,-.89,m))
    # use side locks over ears and ridge of curls
    color=mix(sd,np.where(rgb(m)>0,fr,ba),t)
    return color
def coatpaint(q):
    xf,yf,xb,yb,m=q.T
    # stay inside the jacket seam, project the lapel creases and darts
    fw=np.interp(yf,[255,268,278,302,338,363,395,423,449,468,481,506,548],[47,75,83,82,66,60,52,50,52,57,57,57,61])
    bw=np.interp(yb,[255,269,300,340,375,420,440,470,480,511,551],[45,77,81,65,56,50,52,58,56,57,62])
    xf=np.clip(xf,-fw,fw)
    xb=np.clip(xb,-bw,bw)
    fr=tex(c,309+xf,yf)
    ba=tex(c,1226+xb,yb)
    color=mix(ba,fr,sm(-.36,.36,m))
    under=(1-sm(.31,.71,abs(m)))*sm(287,342,yf)*(1-sm(400,448,yf))
    # Pull the shadow tight along the outer lip of the two raised drops
    shoulder=sm(306,339,yf)*(1-sm(352,379,yf))*sm(.17,.48,m)
    under=np.maximum(under,shoulder*sm(60.3,64.4,xf))
    return mix(color,np.array([35.,57.,58.])+rgb(gauss((yf-397)/15))*[16,16,13],under)
def sleevepaint(q,s,u,v):
    x,y,bx,by,m=q.T
    # follow the sleeve centreline so the wax flows all the way over the arm
    t=np.interp(v,[0,.17,.299,.385,.446,.493,.542,.689,.732,.78,.825,.88,.924,1],[-9,45,77,98,113,128,140,170,177,183,193,207,214,218])
    mid=np.interp(t,[-9,12,40,60,92,126,150,170,193,220],[0,-6,-11,-14,-16,-17,-17,-18,-18,-18])
    r=np.interp(t,[-9,12,40,60,92,126,150,170,178,193,205,220],[15,19,18,18,18,18,20,18,18,28,25,21])
    w=mid-np.cos(u*2*pi)*r
    sx=74+.566*t+.824*w
    sy=291+.824*t-.566*w
    fr=tex(c,309+s*sx,sy)
    ba=tex(c,1227-s*sx,sy)
    painted=mix(ba,fr,sm(-.37,.37,m))
    # shoulder cap and folded cuff returns
    root=coatpaint(q)
    mask=sm(.004,.106,v)
    return mix(root,painted,mask)
def legpaint(q,s,k,u,v):
    x,y,sx,m=q.T
    pl=[551,600,653,676,704,760,813,843,876,900,922,937,950,972]
    center=np.interp(y,pl,[32,33,34,34,33,32,31,30,30,31,33,38,40,40])
    fr=tex(c,309+s*(center+x),np.minimum(973,y))
    ba=tex(c,1226-s*(center+x),np.minimum(973,y))
    # profile study supplies folds on the side and three brass shoe studs
    scx=np.interp(y,pl,[732,740,742,738,743,736,733,736,738,734,740,744,745,745])
    scw=np.interp(y,pl,[29,24,22,24,22,23,20,26,19,18,25,46,63,63])
    sd=tex(c,scx+np.clip(-sx,-scw,scw),np.minimum(973,y))
    sd=mix(sd,tex(c,scx+np.clip(-sx,-15,15),np.maximum(y,612)),1-sm(609,635,y))
    t=sm(.08,.77,np.abs(m))
    if k.startswith('boot'):
        t*=1-.46*sm(921,951,y)
    leg=mix(sd,mix(ba,fr,sm(-.45,.45,m)),t)
    return leg
def bakecolor(k,uvs,p,n,info):
    u,v=uvs.T
    x,y,z=p.T
    nx,ny,nz=n.T
    side=1 if 'R' in k else -1
    main=True
    if k=='mask':
        a=headpaint(info,k)
        # merge lock ends into the wax on the collar, all the way around the neck
        collar=coatpaint(np.array([x*.49,256+0*x,-x*.47,255+0*x,-y/82]).T)
        a=mix(collar,a,sm(1298,1337,z))
        # reflected sea light under the bangs
        a=a*[.99,1.015,1.038]
    elif k=='coat':
        a=coatpaint(info)
        # Melted lining and soft side seam above the breeches
        seam=sm(900,829,z)*(1-sm(.31,.67,np.abs(info[:,4])))
        glazing=tex(c,738-y*.145,615+(845-z)*.17)
        a=mix(a,glazing,seam)
    elif k.startswith('leg') or k.startswith('boot'):
        a=legpaint(info,side,k,u,v)
        if k.startswith('boot'):
            gleam=sm(64,165,a[:,1])*sm(86,58,z)
            a+=rgb(gleam)*[36,31,16]
            a+=rgb(gauss((x*side-92)/26)*gauss((z-54)/7)*gauss((y+177)/20))*[53,60,54]
            a-=rgb(gauss((z-19)/4))*[13,15,11]*(1-rgb(gleam))
    elif k.startswith('sleeve'):
        a=sleevepaint(info,side,u,v)
    elif k.startswith('light'):
        d=np.hypot(u-.5,v-.5)*2
        a=mix(np.array([236.,255,253]),np.array([76.,226,255]),sm(.07,.98,d))
        return a+rgb(gauss(np.hypot(u-.39,v-.29)*7))*[105,63,42]
    elif k=='dish':
        a=mix(np.array([255.,241,187]),np.array([121.,77,40]),sm(.11,1.12,v))
        a+=rgb(gauss((v-.19)/.17))*[48,52,64]
    elif k=='wick' or k=='ember':
        if k=='ember':return np.tile([76,42,26],(len(x),1))
        a=mix(np.array([48.,32,27]),np.array([225.,151,60]),sm(.51,.95,v))
        a+=rgb(np.sin(pi*(u*6+v*2)))*[19,11,7]
    elif k.startswith('sole'):
        a=mix(np.array([21.,35,38]),np.array([52.,66,58]),sm(.25,.43,abs(v-.5)))
    else:
        # modeled value on the wax fingers, knuckles and trailing cuff ends
        key=sat(nz*.68-ny*.68-nx*.25)
        edge=sm(.52,.98,abs(nx))
        a=mix(np.array([78.,110,97]),np.array([214.,226,184]),key**.75)
        a+=rgb(sat(ny*.87+nx*.23+nz*.47)**3)*[46,50,34]
        a+=rgb(edge*.39)*[76,62,36]+rgb(key**10)*[44,37,28]
        if k.startswith(('drop','tip')):
            a=a*[.84,.91,.91]
            a+=rgb(gauss((z-704)/10)*gauss((y+47)/10))*[98,108,89]
            a+=rgb(gauss((z-704)/9)*gauss((y+16)/9))*[63,84,59]
            a+=rgb(gauss((z-734)/34)*gauss((y+43)/5))*[43,40,19]
        if k.startswith('digit'):
            groove=(.13+.04*np.sin(6*v))
            a+=rgb(gauss((u-groove)/.056)*gauss((v-.53)/.27))*[23,29,24]
            a-=rgb((1-np.abs(np.sin(u*4*pi)))**2*sm(.06,.54,v))*[13,15,10]
            a+=rgb(gauss((v-.56)/.12))*[29,26,18]-rgb(gauss((v-.39)/.055))*[16,15,11]+rgb(gauss((u-.16)/.1))*[19,17,14]
            a+=rgb(gauss((v-.84)/.17)*gauss((u-.15)/.115))*[60,56,40]
            a-=rgb(gauss(v/.16))*[17,16,9]
            nail=((u-.119)/.078)**2+((v-.827)/.12)**2
            a+=rgb(gauss((nail-1)/.44)*sat((v-.84)*13))*[29,27,22]
            a-=rgb(gauss((nail-1)/.45)*sat((.84-v)*16))*[39,32,18]
        if k.startswith('hand'):
            a+=rgb(gauss((u-.21-.04*np.sin(7*v))/.053)*gauss((v-.65)/.32))*[28,27,22]
            a+=rgb(gauss((u-.665-.04*np.sin(7*v))/.08)*gauss((v-.6)/.29))*[39,37,22]
            a*=rgb(.53+.47*sm(0,.43,v))
            # follow the four knuckles and run glossy ridges back towards the wrist
            width=(abs(x)-142)*.8131+(z-1233)*.5821
            t=(abs(x)-142)*.5821-(z-1233)*.8131
            a-=rgb(gauss((t-599)/51))*[24,23,14]
            for j,at in enumerate([-35,-12,12,35]):
                d=(width-at*(.57+.43*sm(552,627,t)))
                dt=t-[621,630,633,618][j]
                a+=rgb(gauss((d+2)/7)*gauss((dt+17)/34))*[35,33,25]
                a-=rgb(gauss((d-9)/5)*gauss((dt+4)/25))*[25,23,17]
                a+=rgb(gauss((d+2)/6)*gauss((dt+3)/5))*[38,35,30]
            a+=rgb(gauss((t-571+width*.52)/6)*gauss((width+12)/18))*[32,34,25]
            a+=rgb(gauss((v-.68)/.12)*gauss((u-.28)/.17))*[35,36,26]
            a+=rgb((np.cos(u*8*pi)**3)*sm(.62,1,v))*[21,20,14]
        main=False
    if k=='coat' or k.startswith('leg'):
        # Common paint along the hip loop, including the crotch bridge
        sy=551+(770-z)*.54
        sx=np.clip(x*.49,-60,60)
        cloth=mix(tex(c,1226-sx,sy),tex(c,309+sx,sy),sm(32,-32,y))
        cloth=mix(cloth,tex(c,738-y*.145,615+(845-z)*.17),sm(83,119,np.abs(x)))
        a=mix(a,cloth,sm(721,766,z)*sm(834,796,z))
    if main:
        # brass and cream ridge accents, brushed blue-green bounce under the folds
        lit=sat(.66*nz-.56*ny-.43*nx)
        a=a*rgb(.844+.167*lit+.09*sm(-.93,.26,nz))
        a+=rgb(np.maximum(nz,0)**4)*[12,10,6]
        a+=rgb(sat(-nx*.83+ny*.22+nz*.28)**7)*[22,19,10]
        a+=rgb(sat(nx*.89+ny*.21+nz*.15)**6)*[6,13,15]
    # A narrow cool reflected light, so the shaded edges read against night skies
    edge=sat(nx*.92+ny*.19+nz*.12)**8+sat(-nx*.90+ny*.15+nz*.17)**8
    a+=rgb(edge)*[13,22,22]
    if k.startswith(('coat','sleeve','leg','boot')):
        cloth=1-sm(80,152,a[:,1])
        a+=rgb(cloth*sm(16,90,a[:,1]))*[7,15,16]
        a+=rgb((1-cloth)*gauss((a[:,1]-177)/60))*[6,8,7]
    if k.startswith(('hand','digit','end','drop','tip')):
        a=(a-[147,158,134])*1.04+[141,156,131]
    return (a-94)*1.055+94
def bake(reader):
    prepare(reader)
    out=np.zeros((1024,1024,3),np.float32)
    fill=np.zeros((1024,1024),bool)
    for k in rect:
        tris=[i for i in range(len(F)) if CH[i]==k]
        yy=[];xx=[];ff=[];bb=[]
        if not tris:continue
        for i in tris:
            t=atlas[i]
            x,y=t.min(0).astype(int)
            r,b=t.max(0).astype(int)
            py,px=np.mgrid[y:b+1,x:r+1]
            l,m=(np.stack([px+.5-t[0,0],py+.5-t[0,1]],axis=2)@np.linalg.inv(t[1:]-t[0])).transpose(2,0,1)
            bc=np.stack([1-l-m,l,m],axis=2)
            used=bc.min(2)>-1e-7
            yy.append(py[used]);xx.append(px[used]);bb.append(bc[used]);ff.append([i]*used.sum())
        py,px,bcs,inds=[np.concatenate(a) for a in (yy,xx,bb,ff)]
        inds=inds.astype(int)
        ids=faces[inds]
        def interp(z):return np.einsum('ij,ijk->ik',bcs,z)
        coords=interp(uv[inds]);p=interp(verts[ids]);n=unit(interp(normals[ids]))
        det=H if k=='mask' else B if k=='coat' else A if k.startswith('sleeve') else L if k.startswith(('leg','boot')) else None
        if det:
            data=np.zeros((len(V),len(next(iter(det.values())))))
            for j,d in det.items():data[j]=d
            info=interp(data[ids])
        else:info=None
        if fill[py,px].sum()>0:print('OVERLAPPED',k,fill[py,px].sum())
        out[py,px]=np.clip(bakecolor(k,coords,p,n,info),0,255)
        fill[py,px]=True
    print('coverage',fill.mean())
    for step in range(10):
        old=fill.copy()
        for delta in [(0,1),(0,-1),(1,0),(-1,0),(1,1),(1,-1),(-1,1),(-1,-1)]:
            msk=np.roll(old,delta,(0,1)) & ~fill
            py,px=np.where(msk)
            out[msk]=out[(py-delta[0])%1024,(px-delta[1])%1024]
            fill[msk]=True
    out[~fill]=(36,58,63)
    # final enamel and cloth edge accents
    blur=np.zeros_like(out)
    for i in [-2,-1,0,1,2]:
        for j in [-2,-1,0,1,2]:
            blur+=np.roll(out,(i,j),axis=(0,1))*.04
    out=np.clip(out+.32*(out-blur),0,255)
    return out
