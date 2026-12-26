# Atlas chart rectangles in texels, including a separate chart for each glove.
boxes=dict(rag=(907,900,108,116),breast=(6,24,294,618),tail=(310,24,232,618),
 visage=(552,6,466,251),neck=(552,279,198,37),crown=(760,279,46,37),
 armR=(552,326,109,365),armL=(671,326,109,365),
 bootR=(790,326,109,365),bootL=(909,326,109,365),
 gloveR=(555,701,140,144),gloveL=(705,701,140,144),
 thumbR=(855,701,76,92),thumbL=(941,701,76,92),
 linen=(6,653,176,363),
 paper=(192,653,182,125),lid=(192,788,182,125),
 rear=(384,653,153,112),under=(384,775,153,112),
 side1=(192,923,115,94),side2=(317,923,115,94),
 tipsR=(855,803,42,42),tipsL=(907,803,42,42),nailR=(959,803,24,30),nailL=(993,803,24,30),
 soleR=(816,279,93,37),soleL=(919,279,93,37),
 lining=(552,855,465,36),forkR=(552,901,166,49),forkL=(728,901,166,49))
import bpy,os
from test import geometry
import numpy as np
from numpy import sin,cos,pi,exp,abs,minimum as low,maximum as high
from motion import mix
def sat(t):return np.clip(t,0,1)
def sm(t):
    t=sat(t);return t*t*(3-2*t)
def stop(x,*data):
    return np.interp(x,*zip(*data))
def splat(ctx,x,y):
    u=np.clip(x,0,ctx.shape[1]-1.001);v=np.clip(y,0,ctx.shape[0]-1.001)
    i,j=u.astype(int),v.astype(int)
    return mix(mix(ctx[j,i],ctx[j,i+1],u-i),mix(ctx[j+1,i],ctx[j+1,i+1],u-i),v-j)
def source(name):
    img=bpy.data.images.load(os.path.abspath(name+'.png'))
    a=np.empty(img.size[1]*img.size[0]*4,'f')
    img.pixels.foreach_get(a)
    return a.reshape(img.size[1],img.size[0],4)[::-1,:,1]*255
def load():
    global portrait,kit,concept,livery,rng
    portrait,kit,concept,livery=map(source,['portrait','kit','concept','livery'])
    rng=np.random.default_rng(871).random((1024,1024))
def noise(x,y):
    return splat(rng,(x+327)%1022,(y+213)%1022)-.5
def glint(c,x,y,seed,level=1):
    # x is distance into the form in mm. Pulled bristles and broken strokes.
    grain=noise(x*.46,y*.047+seed*3)+.46*noise(x*.93,y*.15-seed)
    lay=noise(x*.056,y*.014+seed)
    fleck=noise(x*.84,y*.68)
    edge=sm(.47+(22-x+22*lay+grain*13+fleck*4)/9)
    ink=sm(.64+noise(x*.034+seed,y*.011)*1.3+grain*.84)
    return mix(c,high(c,240+15*grain+20*fleck),edge*ink*level)
def paintAt(n,u,t,P):
    x,y,z=P.T*1000
    if n=='visage':
        a=24*(u-.5);b=abs(a)
        H=t*755+12
        h=(1804-z)/.3
        blend=sm((b-4.65)/1.64)
        xx=stop(H,(20,361),(140,380),(310,397),(420,404),(560,407),(765,410))+(-x/.282)
        fx=stop(H,(10,52),(120,170),(215,209),(335,236),(427,227),(550,202),(678,163),(754,45))
        xx=np.clip(xx,390-fx,400+fx)
        fh=mix(H,h,sm((H-555)/95)*sm((b-3)/4))
        c=splat(portrait,xx,low(746,fh))
        sy=1190-(y-8)/.30
        sh=h+stop(h,(0,9),(260,0),(375,13),(420,6),(500,30),(620,15),(750,7))
        smx=stop(sh,(30,1180),(80,1320),(145,1385),(245,1460),(323,1483),(405,1495),(472,1477),(555,1430),(662,1344),(790,1319))
        sy=low(sy,smx)
        profile=splat(portrait,sy,sh)
        # opposite temple without the pencil
        cut=(sy-1070)*.72+274
        side=sm((24-abs(sh-cut))/6)*((sy<1200)|(sy>1305))*(a<0)
        profile=mix(profile,splat(portrait,sy,sh-33),side)
        profile=mix(profile,splat(portrait,sy,low(700,sh+34)),sm((sh-560)/44)*sm((1140-sy)/90)*.55)
        profile=mix(profile,splat(portrait,sy-56,sh-9),sm((sh-525)/47)*sm((666-sh)/53)*sm((103-abs(sy-1086))/66)*.84)
        c=mix(c,profile,blend)
        jaw=635+110*sm((6.7-b)/3.6)
        c=mix(c,high(48,c*.59),sm((H-jaw+2)/29)*sm((b-3)/1.7))
        rear=splat(concept,1217+np.clip(x*.51,-36,36),np.clip(9+h*.139,14,104))
        c=mix(c,rear,sm((b-8.3)/1.7))
        c=mix(c,64+17*noise(x/14,y/13),sm((H-750)/33))
        c+=sm((380-h)/100)*sm((b-4)/2)*14
        return glint(c,(h+27*sin(a*.76)-21)*.36,x,30,.53)
    if n=='crown' :return 201+splat(portrait,385+(u-.5)*170,29+38*t)*.19
    if n=='neck':
        c=splat(portrait,390-x*3,809-t*55+abs(x)*.3)
        return mix(low(126,c)*(.75+.13*cos((u-.5)*6.28)),65+17*noise(x/14,y/13),sm((.42-t)/.32))
    if n in ['breast','tail']:
        a=(u-.5)*pi;d=abs(a)
        h=t*945+52
        fr=n=='breast'
        if fr:
            h+=sm((.07-t)/.05)*(abs(sin(a))*-6+max0(cos(a))**6*8)
        wid=stop(h,(8,43),(50,41),(73,51),(95,91),(124,151),(185,147),(242,132),(346,97),(396,91),(495,131),(651,179),(810,223),(944,264),(1008,270))
        if fr:
            h=mix(h,98+(1498-z)*.913,sm((.97-d)/.47)*sm((t-.004)/.068)*sm((1.03-t)/.09))
        h-=sm((h-883)/114)*74*sin(a)**4
        w=wid*(1 if fr else .99)
        ax=sin(a)
        q=(421 if fr else 1115)+w*ax
        if fr:q=mix(q,421-.92*x,sm((1.02-d)/.49)*sm((t-.002)/.05))
        if fr:
            # cant each tag independently
            for j,cy in enumerate([100,175,235,296,369,451,533,618,706,792,889]):
                q+=sm((q-431)/13)*sm((510-q)/16)*sm((h-cy)/56)*sm((cy+83-h)/19)*[0,-3,3,-4,3,-4,3,5,-4,4,-5][j]
        c=splat(livery,q,h)
        c=high(9,c*1.10-5)
        if fr:
            c=mix(c,high(c,low(250,c*1.175)),sm((c-124)/76)*sm((h-93)/18))
        c*=1-.43*sm((d-1)/.5)
        c*=1-.53*sm((.29-t)/.065)*sm((t-.07)/.073)*sm((d-1)/.3)
        if fr:c*=1-.21*sm((.16-abs(t-.52))/.14)*sm((1.17-d)/.6)
        c=mix(c,29+15*noise(z/39,y/15),sm((d-1.09)/.43)*.88)
        c=glint(c,abs(d-1.261-.036*sin(z*.031))*w*.98,z,17+(u>.5)*12,sm((t-.265)/.085)*(.90 if fr else .85))
        # continues around the neck with the linen aligned to the folded edge
        if fr:
            coll=183+13*sin(4*d)+24*noise(x/14,y/13)+29*noise(y/5,z/18)
        else:coll=splat(livery,1116+36*sin(a),28+11*sin(a)*sin(z/13))
        coll=mix(mix(160,coll,.78),177+18*noise(y/6,z/13),sm((d-1.22)/.31))+20*sm((.01-t)/.025)
        c=mix(c,25+24*noise(y/8,z/11),sm((d-1.14)/.38)*sm((.071-t)/.024))
        border=.019-.014*sm((d-.42)/.94) if fr else .005
        c=mix(c,coll,(sm((d-.44)/.45) if fr else 1)*sm((border-t)/.004))
        c=glint(c,abs(t-.052)*1260+41*max0(1-d),x,43,sm((d-.56)/.57)*sm((t-.021)/.023))
        c=glint(c,abs(1-t)*1190+7+5*cos(a*9),x,33,sm((d-.66)/.71)*.72)
        return c
    if n.startswith('arm'):
        a=(u-.5)*pi*2
        h=stop(t,(0,55),(.12,117),(.505,426),(.58,492),(.916,722),(.938,745),(1,766))
        h+=sin(a)*6+sin(4*a+1)*3
        w=stop(h,(20,45),(110,84),(220,80),(410,59),(465,63),(520,51),(705,49),(771,43))
        cx=stop(h,(35,176),(119,155),(220,147),(371,122),(428,113),(532,120),(720,125),(771,129))
        c=splat(kit,cx+w*(abs(a)/1.58-1)*(-1 if n=='armL' else 1),h)
        c=high(9,c*1.06-5)*(.84+.19*cos(a))
        c=mix(c,43+13*cos(a)+11*noise(u*9,t*17),sm((.099-t)/.09))
        c=mix(c,(204+42*cos(a)+15*noise(u*30,t*70))*(.84+.16*sm((t-.92)/.04)),sm((t-.918)/.011))
        c*=1-.61*sm((.042-abs(t-.916))/.030)
        c=glint(c,abs(a+.10)*39+3,t*610,31+12*(n=='armL'),sm((.93-t)/.046)*.83)
        c=glint(c,abs(t-.048)*590+6*abs(a)+5*sin(a*3),a*51,67,sm((2.36-abs(a))/.87)*.80)
        return glint(c,abs(a-.4)*50+7,t*610,17,sm((.93-t)/.09)*.57)
    if n.startswith('boot'):
        a=(u-.5)*pi*2
        h=stop(t,(0,54),(.14,162),(.48,522),(.62,639),(.69,717),(.75,782),(.77,790),(.82,855),(.88,910),(1,988))
        h+=sm((t-.71)/.08)*sm((1-t)/.14)*14*(1-cos(a))
        c=splat(kit,393+np.clip(sin(a)*54,-48,48),h)
        c=mix(c,23+11*noise(u*13,t*10)+12*noise(u*32,t*5),sm((-a-.98)/.53)*sm((.78-t)/.1))
        c*=.83+.18*cos(a)
        c*=1-.70*sm((.25-t)/.16)
        shoe=splat(kit,1399-1.45*y,946-z*1.42+(1-sm((y-18)/144))*2)
        c=mix(c,shoe,sm((t-.742)/.04)*sm((abs(a)-.39)/.78))
        c=mix(c,20+noise(y*.06,z*.27)*18,sm((t-.945)/.02))
        c=glint(c,abs(a-1.54)*39,t*615,61+(n=='bootL')*12,sm((t-.13)/.14)*sm((.977-t)/.09)*(.96-.35*sm((t-.77)/.1)))
        c=glint(c,abs(a-1.95)*54+7,t*607,23,sm((t-.53)/.13)*sm((.976-t)/.043)*.64)
        return glint(c,abs(t-.857)*990,a*40,60,sm((abs(a)-2.1)/.86)*.6)
    if n.startswith('glove'):
        a=(u-.5)*pi*2
        width=sin(a)
        h=778+200*t
        c=splat(kit,128+width*47,h)
        c*=.87+.17*cos(a)
        c*=.78+.22*sm(t/.18)
        # dark web creases opening between the long fingers
        g=abs(((width*2+2.5+.07*sin(t*10))%1)-.5)
        c*=1-.28*sm((.125-g)/.105)*sm((t-.51)/.2)*sm((.94-abs(width))/.14)
        return c
    if n.startswith('thumb'):return 142+57*cos((u-.285)*2*pi)+noise(u*12,t*6)*32+25*t-40*exp(-((t-.66)/.043)**2)
    if n.startswith(('tips','nail')):return 157+35*t+noise(u*9,t*9)*16
    if n=='rag':
        return splat(kit,1190+u*75,377+t*85)*(.94+.13*sin(5*t))*(1-.32*sm((.05-abs(u-.2))/.03))
    if n=='linen':
        h=54+t*(420+88*u)
        c=splat(kit,1219-44*t+u*(146+84*t),h)
        c*=.89+.155*cos(u*15.4+.5*t)+.049*sin(u*24.7-t*3)+.038*noise(u*44+t,t*6)
        c*=.65+.35*sm(t/.25)
        return c
    if n in ('paper','rear','side1','side2','under','lid'):
        if n=='lid':return splat(kit,570+445*u,565+362*t)
        c=splat(kit,568+453*u,137+t*345)
        if n!='paper':c=splat(kit,568+453*low(u,1-u),137+t*345)*.79
        return c*(.83+.22*sm((1-t)*1.75))*(1-.27*sm((u-.935)/.05))
    return 19+7*noise(x/8,y/7)
def max0(x):return high(0,x)
def paint(obs):
    load()
    atlas=np.zeros((1024,1024))
    m=np.zeros_like(atlas,bool)
    for ob in obs:
        P,W,F,UV=geometry(ob)
        data={}
        for n,tri,uv in zip(ob['labels'].split(),F,UV):
            a,b,c=uv*[1024,-1024]+[-.5,1023.5]
            T=np.array([a-c,b-c]).T
            if abs(np.linalg.det(T))<1e-8:continue
            x0,y0=np.ceil(np.min([a,b,c],0)).astype(int);x1,y1=np.floor(np.max([a,b,c],0)).astype(int)
            j,i=np.mgrid[y0:y1+1,x0:x1+1].reshape(2,-1)
            ab=np.linalg.inv(T)@(np.stack([i,j])-c[:,None])
            w=np.array([*ab,1-ab.sum(0)])
            ok=(w>=-1e-6).all(0)
            if not ok.any():continue
            data.setdefault(n,[]).append((i[ok],j[ok],w[:,ok].T@P[tri]))
        for n,group in data.items():
            i,j,q=map(np.concatenate,zip(*group))
            x,y,w,h=boxes[n]
            atlas[j,i]=paintAt(n,(i+.5-x)/w,(j+.5-y)/h,q)
            m[j,i]=True
    print('UV fill',m.mean())
    atlas+=noise(*np.indices(m.shape))*6
    for _ in range(7):
        mask=m.copy()
        for a in (0,1):
            for d in (1,-1):
                use=~m & np.roll(mask,d,a)
                atlas[use]=np.roll(atlas,d,a)[use];m[use]=True
    atlas[~m]=52
    img=bpy.data.images.new('Ledger',width=1024,height=1024,alpha=False)
    img.pixels.foreach_set(np.stack([np.clip(atlas[::-1]*l/255,0,1) for l in (1.026,1,.96)]+[np.ones_like(atlas)],axis=2).astype('f').ravel())
    img.filepath_raw=os.path.abspath('tmp/ledger.jpg');img.file_format='JPEG';img.save(quality=98)
    mat=bpy.data.materials.new('Ledger');mat.use_nodes=True
    nodes=mat.node_tree.nodes
    tex=nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(img.filepath_raw)
    mat.node_tree.links.new(tex.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
    for o in obs:o.data.materials.append(mat)
