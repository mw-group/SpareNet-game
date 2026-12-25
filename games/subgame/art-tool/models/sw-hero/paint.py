def packUV():
    def tryfit(factor,mode):
        toplace=sorted(islands,key=lambda k:-[max(islands[k]),np.prod(islands[k]),sum(islands[k])][mode])
        free=[(0,0,1024,1024)];layout={}
        for k in toplace:
            w,h=[int(round(a*factor))+10 for a in islands[k]]
            best=None
            for x,y,a,b in free:
                for dx,dy,rot in ((w,h,False),(h,w,True)):
                    if dx>a or dy>b:continue
                    opt=(min(a-dx,b-dy),max(a-dx,b-dy),y,x,dx,dy,rot)
                    if best is None or opt<best:best=opt
            if best is None:return
            _,_,j,i,dx,dy,rot=best
            layout[k]=(v(i+5,j+5),v(dx-10,dy-10),rot)
            rem=[]
            for x,y,a,b in free:
                if x>=i+dx or x+a<=i or y>=j+dy or y+b<=j:rem.append((x,y,a,b));continue
                if x<i:rem.append((x,y,i-x,b))
                if y<j:rem.append((x,y,a,j-y))
                if x+a>i+dx:rem.append((i+dx,y,x+a-i-dx,b))
                if y+b>j+dy:rem.append((x,j+dy,a,y+b-j-dy))
            free=[(x,y,a,b) for x,y,a,b in set(rem) if min(a,b)>12 and not any(r<=x and s<=y and r+t>=x+a and s+u>=y+b and t*u>a*b for r,s,t,u in rem)]
        return layout
    for f in np.arange(1.13,.42,-.01):
        if sum((a*f+10)*(b*f+10) for a,b in islands.values())>1024**2:continue
        for i in range(3):
            layout=tryfit(f,i)
            if layout:break
        if layout:break
    print('scale',f)
    for m in models.values():
        uvs=[]
        for k,uv in zip(m.group,m.tex):
            org,scale,rot=layout[k]
            uv=np.array(uv)
            if rot:uv=np.stack([uv[:,1],1-uv[:,0]],1)
            uvs.append(org+scale*uv)
        m.uv=np.array(uvs)
        m.obj.data.uv_layers[0].data.foreach_set('uv',(m.uv/1024).astype('f').ravel())
packUV()
def loadart(path):
    img=bpy.data.images.load(os.path.abspath(path))
    w,h=img.size
    a=np.empty(w*h*4,'f');img.pixels.foreach_get(a)
    print(path,w,h)
    return a.reshape(h,w,4)[::-1,:,:3].mean(2)*255
art=loadart('concept.png');lik=loadart('likeness.png')
def sample(a,x,y,loop=False):
    h,w=a.shape
    if loop:x=(x%w)%w;y=(y%h)%h
    else:x=np.clip(x,0,w-1.001);y=np.clip(y,0,h-1.001)
    i=x.astype(int);j=y.astype(int)
    s=x-i;t=y-j
    return mix(mix(a[j,i],a[j,(i+1)%w],s),mix(a[(j+1)%h,i],a[(j+1)%h,(i+1)%w],s),t)
rng=np.random.default_rng(1587)
grain=rng.standard_normal((407,421))
def noise(x,y):return sample(grain,x,y,True)
def sat(t):return np.clip(t,0,1)
def sm(a,b,t):
    q=sat((t-a)/(b-a));return q*q*(3-2*q)
def box(x,a,r):return np.clip(1-np.maximum(abs(x)-a,0)/r,0,1)
def lerpkeys(z,points):return np.interp(z,*np.array(points).T)
def patch(val,x,y,X0,Y0,w,h,ang,shade,fuzz):
    a=(x-X0)*cos(ang)+(y-Y0)*sin(ang);b=(y-Y0)*cos(ang)-(x-X0)*sin(ang)
    dx=abs(a)+fuzz*2-w;dy=abs(b)-h+fuzz*2
    d=np.maximum(dx,dy)
    val=mix(val,15,sm(9,2,d)*.8)
    val=mix(val,shade+10*noise(a/19,b/28)+5*noise(a/3,b/16)-22*sm(-9,1,d),sm(2,-2,d))
    p=np.where(dx>dy,b,a)+d*.19+fuzz*.86
    seams=(p+8)%17-8
    val=mix(val,27,box(d,7,3)*box(seams,2,2))
    val=mix(val,212,box(d+2,6,2)*box(seams+1,1,1.4))
    return val
def rope(u,q):
    return 112+35*np.sin(u*6.283)-60*sm(.4,.49,abs((u+.3)%1-.5))+12*q
def brush(k,P,N,uv,F):
    x,y,z=P.T;nx,ny,nz=N.T;u,t=uv.T
    a=u*islands[k][0];b=t*islands[k][1]
    fiber=noise(a/1.6,b/5);rough=noise(a/6,b/17);grain2=noise(x/1.8+z/3,y/2+z/4)
    ink=rough+.43*fiber+.2*grain2
    L=N@unit(v(.62,.36,.87));shade=sat(.48+L*.57+.055*ink)
    lobe=np.maximum(nz,0)
    angle=np.arctan2(x,y)
    value=36+25*shade+7*ink
    edge=sm(.93,1.015,abs(nx)+ink*.063)*(.48+.52*sm(-.18,.48,rough))
    paper=231+13*fiber
    if k=='face':
        py=685-(z-1560)*2.74
        px=414-x*2.50
        src=sample(lik,px,py)
        side=sample(lik,1195-y*2.67,py)
        src=mix(src,side,sm(.45,.94,abs(x)/71)*sm(97,60,y))
        src=mix(src,np.minimum(167,104+(.42*src)),sm(62,14,y)*.32)
        neck=sample(lik,414-x*2.1,739-(z-1543)*2)
        src=mix(neck,src,sm(1555,1561,z)*sm(33,65,y)+sm(1555,1561,z)*sm(65,33,y)*sm(1594,1625,z))
        value=mix(65+27*shade,src,sm(-44,5,y))
        value*=.62+.38*sm(1517,1564,z)
        value=mix(value,25+ink*6,sm(1681,1643,z)*sm(-32,-75,y)*sm(1576,1595,z))
        value+=7*shade-6
        value=mix(value,70+54*shade+4*ink,sm(63,28,y)*sm(1622,1590,z)*.7)
    elif k.startswith(('ear','outer')):
        value=sample(lik,1214-2*y,437-(z-1651)*2.6)*.86
    elif k in ('crow','crest'):
        px=414-x*2.45;py=403-(z-1658)*2.46
        val=sample(lik,px,np.clip(py,86,303))
        side=sample(lik,np.clip(1170-y*2.07,952,1386),np.clip(py,110,364))
        val=mix(val,np.minimum(63,side),sm(92,20,y));val=mix(val,sample(art,1227+x*.32,60+(1718-z)*.35),sm(-23,-82,y))
        value=np.clip(val,21,85)*(.56+.64*shade)+3*ink
        value+=15*sm(.48,.95,F[:,2])*(.54+.36*rough)
        value-=9*sm(1745,1657,z)
        value+=12*sm(.94,.99,np.cos(31*angle+.085*z+.4*ink))
        # Narrow strands at the crown, well below paper white except at the broken contour
        value=14+np.clip(value-18,0,80)*.60
        lock=np.cos(23*angle+.081*z+.18*ink+np.sin(5*angle))
        rim=sm(1745,1776,z)*sm(.56,.96,nz+.11*ink)*sm(-.15,.61,nx+.17*ny+.12*rough)
        value+=rim*sm(.76,.98,lock)*144+rim*14
    elif k in ('mantle','skirt','waist','sleeveR','sleeveL','hood'):
        wave=np.sin(10*angle+.008*z+.22*ink)+np.cos(16*angle-.009*z+.15*ink)*.5
        cloth=sample(art,1226+35*np.sin(a/100+.5*np.cos(b/27)),503+59*np.sin(b*.018+1.6))
        wash=(cloth-68)*.55+4*rough+3*fiber
        if k=='mantle':
            # The right edge of the chart falls along the crest of the right arm.
            breadth=np.minimum(abs(u-.25),abs(u-.75))*4
            back=u<.5
            ridges=2*pi*(u*16+.14*np.sin(23*u+2.6*t)+.43*t)+.14*ink
            fold=np.sin(ridges)+.48*np.sin(ridges*1.5+1.2*t)
            value=23+23*shade+wash*.72+7*fold+8*F[:,2]
            value+=sm(.54,.83,fold)*9-14*sm(-.26,-.73,fold)
            value-=13*sm(.60,.98,t)*sm(.76,.14,breadth)
            # Compressed flecks inside the folds and distressed cut edges
            grit=noise(a/2.4+.44*np.sin(b*.1),b/2.9)
            mark=noise((a+.07*b)/4.7,b/13)+grit*.6
            value+=8*sm(.44,.12,t)+3*grit
            value+=sm(1.05,1.46,mark)*sm(.4,.79,fold)*26
            value+=sm(.85,.57,t)*sm(.14,.91,fold)*5
            value-=sm(-.5,-1.19,mark)*8
            value-=sm(.35,.48,t)*sm(.72,.58,t)*sm(.75,.34,breadth)*6
            value-=sm(.85,.54,breadth)*sm(.43,.2,shade)*7
            value=mix(value,16+ink*4,sm(.65,.88,t)*sm(.63,.38,breadth))
            q=patch(value,x,z,119,1245,50,46,.16,123,ink)
            q=patch(q,x,z,-152,1310,42,44,-.26,136,ink)
            q=patch(q,x,z,-106,1175,32,31,.35,116,ink)
            value=np.where(back,q,patch(value,x,z,128,1357,43,39,.28,124,ink))
            value-=13*sm(43,23,abs(abs(x)-32))*sm(-105,-160,y)*sm(1130,1180,z)*sm(1362,1300,z)
            light=sm(.942,.998,breadth+.014*ink)*sm(.12,.27,t)*sm(.96,.80,t)
            value=mix(value,paper,light*sm(.44,.82,nz+.15*ink)*.87*sm(-.4,.08,nx))
            value=mix(value,118,sm(.129,.036,t)*sat(.37+mark*.63))
            value+=sm(.17,.066,t)*sm(-.04,.42,grit)*22
            value+=box(breadth-.977+.006*fiber,.003,.014)*sm(.45,.77,t)*sm(.93,.82,t)*sat(.82+mark*.42)*63
        if k=='hood':
            # two painted layer lines in each fold of the heavy hood
            value=21+39*shade+wash*.82+9*np.cos(angle*4-.9+t*7)
            fold=lerpkeys(t+.009*ink+.022*np.sin(3*angle+t*11),[(0,0),(.21,1),(.29,16),(.35,30),(.43,-18),(.5,-13),(.63,12),(.72,27),(.78,4),(.85,-14),(1,-35)])
            value+=fold
            value+=9*sm(.95,.6,t)*sm(.57,.66,t)
            px=1226+x*.51
            py=243-104*sat((t-.18)/.61)-24*(abs(x)/152)**1.3+8*np.sin(2*angle)
            backref=sample(art,px,np.clip(py,144,232))
            frontref=sample(art,323-x*.49,np.clip(py-14,152,217))
            src=np.where(y>0,frontref,backref)
            value=value*.48+np.clip(src*1.2-18,14,104)*.82-5
            value+=18*sm(.04,.0,abs(t-.57-.12*np.sin(2*angle+1)-ink*.012))
            value-=31*sm(.05,0,abs(t-.51-.12*np.sin(2*angle+1)-ink*.012))
            value=mix(value,192,sm(.53,.87,nz+.16*ink)*sm(.13,.5,t)*sm(.72,.59,t)*sm(.7,1,abs(x)/142)*.78)
            value=mix(value,224,sm(.64,.94,nz+.17*ink)*sm(.51,.7,t)*sm(.8,.70,t)*(.42+.31*nx)*(.55+.45*sm(.3,.8,abs(x)/148)))
            value-=sm(.44,.23,t)*6
            value+=sm(.095,.018,abs(t-.265+.055*np.cos(2*angle+2)+.012*ink))*29
            value-=box(t-.371+.044*np.cos(2*angle+2)+.008*ink,.016,.031)*25
            value+=box(t-.486+.057*np.cos(2*angle+.7)+.01*ink,.013,.028)*24
            value+=noise(a/2.8,b/2.4)*4
            value-=sm(.67,.78,t)*sm(.91,.82,t)*sm(.74,.18,abs(x)/146)*40
            value-=box(t-.59+.042*np.sin(3*angle+2)+.012*ink,.012,.022)*24
            value+=box(t-.715+.052*np.sin(2*angle+2)+.009*ink,.007,.017)*36
        if k=='skirt':
            value=29+30*shade+wash+13*wave+8*F[:,2]
            fold=np.sin(14*angle+z*.017+.13*ink)
            value+=14*sm(.52,.7,fold)-16*sm(-.58,-.72,fold)
            value+=sm(.034,.001,abs(t-.67+.23*np.sin(angle*2-.2)+.014*ink))*17
            value-=19*sm(.68,.94,t)
            value=mix(value,144,sm(.135,.055,t)*sat(ink*.4+.39))
            value=mix(value,paper,edge*sat(.35+.27*rough)*sm(.66,.18,t)*.55)
            value+=sm(.24,.08,t)*noise(a/2.5,b/3)*9
        if k=='waist':
            value=37+26*shade+wash*.7+5*wave-18*sm(.39,.62,t)
            value=mix(value,11,sm(.56,.86,t))
            value=mix(value,rope(u*39+t*4.4+ink*.037,ink)*(.51+shade*.56)+21*np.cos((t-.15)*26),sm(.03,.076,t)*sm(.25,.217,t))
        if k.startswith('sleeve'):
            value=20+29*shade+wash*.97+12*np.sin(9*pi*u+2*t+.17*ink)
            value*=1-.64*sm(.74,.98,t)
            value=mix(value,paper,sm(.79,1,nz+.10*ink)*sm(.88,.64,t)*.83)
    elif k.startswith(('shin','wrap')):
        width=2*np.pi*u
        vals=sample(art,217+(.49-t)*14+15*np.sin(width+t*.56),794+119*t)
        h=t*6+.41*np.sin(width*1+1.4+t*7)+.047*ink
        val2=164-92*sm(.64,.98,h%1)+44*sm(.16,.04,h%1)
        value=(vals*.44+val2*.56+5*fiber)*(.64+.41*shade)
        value*=1-.45*sm(.18,.01,t)
        value=mix(value,paper,sm(.85,1.01,abs(nx)+.071*ink)*.84)
    elif k.startswith(('fist','palm')):
        value=92+shade*71+7*ink
        if k.startswith('fist'):
            # Dorsum, curled fingertips and the thumb crossing the index finger
            a=u*2*np.pi
            w=np.sin(a)
            back=sm(-.15,.56,-np.cos(a))
            ref=sample(art,150+11*w+6*(1-t),np.minimum(555,504+60*t))
            curl=sample(art,1385-13*w+7*(1-t),np.minimum(581,531+t*54))
            value=mix(curl,ref,back)*.53+45+42*shade+6*ink
            tg=(t-.56)*4
            separation=w+.14*tg+.12*np.sin(t*7)+.034*ink
            lines=np.maximum.reduce([box(separation-d,.02,.081) for d in [-.48,.02,.5]])
            value-=lines*(25+61*sm(.51,.82,t))*sm(.22,.7,t)
            value+=18*np.cos(4*pi*(separation+.19))*sm(.36,.67,t)
            value-=31*sm(.86,.95,t)
            value-=41*box(t-.6-.08*w,.014,.04)*(1-back)
            thumb=t-.58-.16*np.cos(13*u+1)
            value-=70*box(thumb,.018,.041)*box(u-.175,.089,.06)
            value+=19*box(thumb+.074,.021,.06)*box(u-.17,.06,.05)
            value-=35*sm(.21,.0,t)
            value=mix(value,219,sm(.66,.91,L+.12*ink)*.65)
    elif k.startswith('pant'):
        xp=lerpkeys(z,[(401,1137),(540,1155),(635,1169),(807,1189)])
        src=sample(art,xp+(x-np.sign(x)*90)*.385,1015-np.clip(z,402,722)*.555)
        px=lerpkeys(z,[(401,227),(480,237),(599,248),(710,255)])
        src=mix(src,sample(art,px+(x-np.sign(x)*90)*.35,1015-np.clip(z,402,697)*.555),sm(-11,20,y))
        value=sm(805,676,z)*(np.clip(src,22,83)*.89+shade*15+4*ink-17)+16
        value+=13*F[:,2]+5*rough
        side=sm(.85,.998,np.sign(x)*nx+.054*ink)
        value+=side*sm(782,715,z)*sat(.59+.41*ink)*21

    elif k.startswith('boot'):
        src=sample(art,np.clip(788-y*.46,701,809),np.clip(1014-z*.53,921,1006))
        value=np.clip(src,24,114)*(.53+.69*shade)+ink*4
        value+=17*sm(.01,.046,t)*sm(.16,.114,t)
        value=mix(value,20+6*ink,sm(.82,.87,t))
        value+=42*box(t-.847,.011,.02)+sm(.75,.9,nz+.15*ink)*46
        value=mix(value,191,sm(.91,1,abs(nx)+.065*ink)*sm(.68,.22,t)*.53)
    elif k.startswith(('sole','hips')):value=23+ink*3
    elif k=='plate':
        d=np.minimum(u,1-u)
        ref=sample(art,791+77*(u-.5),174+49*t)
        speck=ink*.056+noise(a/4,b/3)*.061
        value=np.clip(ref,107,210)*(.49+.51*shade)+11*ink-6
        value+=28*sm(.7,.82,shade+speck)-26*sm(.17,.01,abs(shade+speck-.49))
        value=mix(value,42,box(d-.064,.005,.014)+box(t-.77,.008,.015))
        value=mix(value,paper,sat(sm(.05,.02,d)+box(t-.859,.046,.02)+sm(.12,.06,t)))
        for x0,y0 in ((.12,.27),(.88,.27),(.11,.66),(.89,.66),(.5,.685)):
            r=np.hypot((u-x0)*1.6,t-y0)
            value=mix(value,52,sm(.052,.036,r));value=mix(value,185-93*np.sin((t-y0)*53),sm(.034,.027,r))
    elif k=='lining':value=28+14*shade+6*ink
    elif k.startswith('lip'):value=36+28*shade+7*ink+22*sm(.78,.97,t)
    elif k.startswith(('knot','ribbon','end')):
        value=152+49*shade+15*ink+24*np.cos(u*15+4*t)
        if k.startswith('ribbon'):
            value+=21*np.sin(u*19+2.6*t)-19*box(np.cos(6*u+3*t)+.3,.044,.084)
            value-=sm(.25,.096,t)*57
        if k=='knot':
            value=sample(art,1229+np.clip(x,-29,29)*.50,251-(z-1320)*.45)
            value-=32*box(x-.58*(z-1319)+4+noise(a/6,b/8),.8,2.4)+sm(1309,1293,z)*26
        value=mix(value,paper,sm(.77,.97,L+.12*ink))
    elif k.startswith(('coil','stone','tie')):
        value=rope(t*(28 if k=='coil' else 17)+3*u,ink)*(.63+shade*.66)
        if k.startswith('stone') and k[-1]!='0':
            value=mix(value,97+56*shade+32*F[:,2]+12*ink,sm(.54,.61,t))
    elif k=='rawhide':
        sel=np.minimum(abs(u-.125),abs(u-.625))*4
        value=52+43*shade+ink*8+noise(a/9,b/5)*4
        value+=box(sel-.38,.012,.025)*46-27*sm(.41,.49,sel)
        value-=sm(.22,.10,np.minimum(t,1-t))*29
        value+=sm(.35,.49,abs((t*15+ink*.03)%1-.5))*box(sel-.29,.01,.04)*39
    elif k=='handle':
        turn=t*14+u+.04*ink
        value=47+47*shade+9*ink-38*sm(.39,.49,abs(turn%1-.5))+22*box(turn%1-.12,.018,.047)
        value=mix(value,97+68*shade+22*ink,sm(.41,.435,abs(t-.5)))
    elif k.startswith('sh'):
        r=np.hypot(u-.5,t-.5);ang=np.arctan2(t-.5,u-.5)
        p=u*.81+t*.59
        h=t*.81-u*.59
        board=6.8*p+.009*ink
        value=63+8*np.sin(4.3*np.floor(board))+noise(p*88,h*4)*9+noise(p*263,h*18)*6+6*rough
        value-=46*sm(.436,.49,abs(board%1-.5))
        value+=42*box(board%1-.435,.006,.015)
        metal=114+60*np.sin(ang*2+.4)+17*ink+22*noise(a/4,b/4)
        if k=='shEdge':value=91+56*np.sin(4*pi*u)+19*ink+42*sm(.75,.9,t)
        else:
            value-=34*sm(.385,.431,r)
            value=mix(value,metal,sm(.428,.443,r))
            value+=box(r-.456,.002,.004)*53
            if k=="shBack":
                for x0,y0 in ((.5,.35),(.5,.65),(.735,.359),(.735,.641)):
                    dist=np.hypot(u-x0,t-y0)
                    value*=1-.59*sm(.089,.023,dist)
                    value=mix(value,41+42*shade+10*ink,sm(.045,.037,dist))
                    value+=44*box(dist-.046,.002,.004)
            value=mix(value,paper,sm(.48,.496,r))
            if k=='shFront':
                value=mix(value,32,sm(.16,.132,r))
                value=mix(value,99+66*np.sin(ang+.2)*sm(0,.06,r)+13*ink+68*sm(.1,.025,r),sm(.13,.118,r))
                value+=box(r-.119,.005,.008)*113
                value+=65*sm(.041,.016,np.hypot(u-.45,t-.452))
            rivet=np.hypot(r-.467,((ang+.19635)%.3927-.19635)*.46)
            value=mix(value,29,sm(.021,.013,rivet));value=mix(value,224,sm(.012,.006,rivet))
    elif k=='blade':
        w=abs(u%.5-.25)*4
        value=201+40*sm(.62,.82,w)+10*ink+14*np.sin(29*t+6*u)
        value=mix(value,36+9*ink,sm(.19,.073,w)*sm(.94,.82,t)*sm(.005,.024,t))
        value+=33*sm(.5,.25,w)*sm(.14,.19,w)
        value-=83*sm(.77,.99,w)*sm(.4,.6,u%.5*2)
    else:
        value=77+60*shade+12*ink+23*F[:,2]
        if k=='hilt':
            value=mix(value,35+19*np.sin((t-.4)*490+u*7)+8*ink,sm(.24,.31,t)*sm(.57,.51,t))
            value+=65*box(t-.89,.017,.041)+48*box(t-.15,.022,.046)
    return np.clip(value+grain2*2.2,11,248)
def paint(objects,size,path):
    val=np.zeros((size,size))
    for m in objects:
        raster=defaultdict(list)
        points=np.array(m.p)
        for tri,uv,tex,k in zip(m.F,m.uv,m.tex,m.group):
            a,b,c=uv-.5
            T=np.array([a-c,b-c]).T
            lo=np.ceil(uv.min(0)-.5).astype(int);hi=np.floor(uv.max(0)-.5).astype(int)
            j,i=np.mgrid[lo[1]:hi[1]+1,lo[0]:hi[0]+1].reshape(2,-1)
            ab=np.linalg.inv(T)@(np.array([i,j])-c[:,None])
            w=np.array([*ab,1-ab.sum(0)]).T
            ok=(w>=-1e-6).all(1)
            if not ok.any():continue
            p,q,r=points[tri]
            f=unit(np.cross(q-p,r-p));w=w[ok]
            raster[k].append(np.column_stack([j[ok],i[ok],w@points[tri],w@m.N[tri],w@tex,np.tile(f,(len(w),1))]))
        for k,l in raster.items():
            ar=np.concatenate(l)
            normals=ar[:,5:8];normals/=np.maximum(np.linalg.norm(normals,axis=1,keepdims=True),1e-6)
            val[ar[:,0].astype(int),ar[:,1].astype(int)]=brush(k,ar[:,2:5],normals,ar[:,8:10],ar[:,10:13])
    print('coverage',np.count_nonzero(val)/size**2,flush=True)
    for i in range(8):
        tmp=val.copy()
        for a in (1,0):
            for d in (1,-1):
                new=np.roll(tmp,d,a)
                val=np.where(val==0,new,val)
    val[val==0]=43
    warm=np.sin(val/255*pi)
    rgba=np.stack([val+warm*5,val+warm,val-warm*4,np.full_like(val,255)],axis=-1)
    img=bpy.data.images.new('Washi',size,size,alpha=False)
    img.pixels.foreach_set((rgba/255).astype('f').ravel())
    img.file_format='JPEG';img.filepath_raw=os.path.abspath(path);img.save(quality=98);bpy.data.images.remove(img)
paint(models.values(),1024,'tmp/washi.jpg')
mat=bpy.data.materials.new('Washi')
mat.use_nodes=True
tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(os.path.abspath('tmp/washi.jpg'))
mat.node_tree.nodes.active=tex
mat.node_tree.links.new(tex.outputs['Color'],mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
for m in models.values():m.obj.data.materials.append(mat)
