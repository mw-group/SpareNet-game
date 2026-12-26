# Rasterize the tailored panels directly in UV space. Paint the original
# portrait, chalk resist, and shadowed pleats into the same sRGB atlas.
def reuse(path,first,last,changes):
    data=open('refs/'+path+'.py').read()
    data=data[data.index(first):data.index(last)]
    for a,b in changes:data=data.replace(a,b)
    exec(compile(data,'refs/'+path+'.py','exec'),globals())
reuse('paint','def packUV','art=loadart',[('1024','768')])
art=loadart('concept.png')
hero=loadart('tmp/original.jpg')
sourcepart('paint','def sample','def patch')
def bell(d,w):return np.exp(-(d/w)**2)
def wash(x,z):
    return (noise(x/15,z/44)+.55*noise(x/7,z/17)+.27*noise(x/3,z/6)+.14*noise(x/1.7,z/3))
def brush(k,P,N,uv,F):
    x,y,z=P.T;nx,ny,nz=N.T;u,t=uv.T
    a=u*islands[k][0];b=t*islands[k][1]
    grain=noise(a/1.57,b/1.7)
    f=noise((a-.08*b)/2.35,b/9)
    br=wash((a-.15*b+.8*f)*2.2,b*2.3)
    dry=br*.51+.53*f+.61*grain
    n=br*5+f*2.8+grain*2
    L=N@unit(v(.66,.22,.86))
    shade=sat(.44+.61*L+.06*br)
    sky=sat(.44+.56*nz)
    fl=F@unit(v(.6,.3,1.1))
    paper=240+9*grain+4*f
    def rim(val,mask,strength=1):
        ink=sm(-1.23,-.18,dry+.44*br)*.69+.31
        etch=sat(mask+.082*dry-.026)*ink*strength
        return mix(val,paper,sat(etch))
    value=20+n*.36
    if k in copyUV:
        xy=copyUV[k][0]+copyUV[k][1]*uv
        value=sample(hero,xy[:,0]-.5,1023.5-xy[:,1])
        if k=='face':
            value*=.48+.52*sm(1530,1572,z)
            value*=1-.22*sm(1649,1691,z)
        if k.startswith('fist'):value+=9*sm(.3,.96,nx)
        return value.clip(10,247)
    if k in ('cowl','bight'):
        # Light runs over the bias from the peak to the loose, compressed folds at the nape.
        h=abs((u-.5)*2)
        fold=t+.032*np.sin(7*u+.6)+.009*dry
        hood=sample(art,np.clip(766-y*.43,707,823),np.clip(21+(1794-z)*.496,29,149))
        back=sample(art,np.clip(1213+x*.48,1158,1271),np.clip(26+(1794-z)*.467,36,146))
        value=mix(hood,back,sm(-62,-134,y))*.59+12+26*shade+n*.65+6*fl
        value+=7*np.sin((h+t*.38)*18+br*.5)-15*bell(fold-.36+.24*h,.044)
        value-=11*sm(.62,1,h)
        value+=sm(.77,.96,h)*(17*np.cos(36*t+1.7*h+.44*br)-10)
        value+=10*sm(.45,.8,nz+.07*br)
        value-=21*bell(t-.125-.022*np.sin(14*u+1)+.005*br,.027)
        value+=17*bell(t-.085+.01*f,.024)
        # 8 degree bias over the crown measured in the transverse plane
        seam=x-np.tan(np.deg2rad(8))*y+3+1.2*dry
        value-=25*bell(seam,9)+21*bell(seam+5,5)
        value+=47*bell(seam-6,4)+17*bell(seam-10,7)
        value+=32*bell(seam+8,3)*sm(.2,.5,np.sin(t*165))
        # Hood: diagonal ink strokes from the seam to each rolled edge
        value=12+(value-19)*.74
        value-=14*bell(h-.83-.061*np.cos(8*t+u*6.3),.048)
        value+=12*bell(h-.89-.074*np.cos(8*t+u*6.3),.046)
        value-=14*sm(.84,1,h)
        # Broken diagonal folds run into a soft fan at the back, across the UV seam.
        r=abs(x)
        diag=z-.73*r-.11*x-4*br
        backwash=sample(art,np.clip(1210+x*.41,1167,1261),np.clip(158-(z-1550)*.504,26,153))
        dark=backwash*.72+7+5*fl+5*br
        dark+=21*bell(diag-1543,17)-24*bell(diag-1526,12)+14*bell(diag-1581,29)
        dark+=25*bell(seam-5,4)-31*bell(seam+3,6)
        dark+=6*np.cos((diag-.3*np.abs(y))*0.083+.18*dry)
        value=mix(value,dark,sm(-86,-150,y))
        ribbon=z+.32*y-4*br-11*np.cos(y*.024)
        value+=sm(90,142,r)*(21*bell(ribbon-1615,13)-18*bell(ribbon-1599,9)+13*bell(ribbon-1575,13))
        m=sm(110,138,abs(x)+.39*(z-1638)+4*br)*sm(.93,.57,h)
        m*=sm(.64,.92,np.abs(nx)+.18*nz+.052*dry)*sm(69,25,np.abs(y+24))*.44
        m=np.maximum(m,sm(1750,1799,z+.49*x+6*br)*.78)
        m=np.maximum(m,sm(.073,.012,t)*(.17+.63*sm(.06,.72,L))*(k=='cowl'))
        m=np.maximum(m,sm(8,2,abs(seam-6))*sm(.44,.75,nz)*.62)
        m=np.maximum(m,sm(1563,1684,z)*bell(y+56,26)*sm(.68,.9,abs(nx)+.055*br))
        m=np.maximum(m,sm(119,139,r+np.maximum(0,z-1641)*.52+.04*x+3*br)*sm(-143,-92,y)*sm(82,35,y)*sm(1572,1632,z)*.94)
        m=np.maximum(m,sm(1592,1650,z)*bell(y+70,15)*sm(84,128,r+3*br))
        m=np.maximum(m,sm(1754,1793,z+5*br)*sm(-129,-81,y))
        if k=='bight':value=dark-7
        value=rim(value,m)
    elif k in ('lining','temple1','temple-1','nape','ends','bight','turn'):
        value=14+n*.25
        if k=='lining':value+=sm(.25,.98,t)*(11+8*shade+n*.8)
        if k=='bight':value=29+n*.5+6*shade
    elif k in ('habit','chalk'):
        # The warp runs down from the sash. A few large strokes hold at phone distance.
        back=k=='chalk';E=abs(2*u-1);q=(u-.5)*16
        s=q+.053*br+.027*f+.142*np.sin(z*.009+2*u)
        shade=sat(shade+.07*fl)
        pl=sample(art, (1210+np.clip(q,-5,5)*16.8 if back else 331-np.clip(q,-5,5)*17.5), np.clip(846-(z-265)*.564,419,824))
        frontref=sample(art,332-np.clip(q,-5,5)*17.2,np.clip(846-(z-265)*.56,418,816))
        broad=np.cos(s*2.71-.44)+.53*np.cos(s*4.14+.7)
        value=94+37*shade+12*fl+10*sky+n*.74+12*broad
        value+=.86*(np.clip(frontref,59,180)-127)
        contour=sm(.42,.72,E)
        value-=contour*(21+13*sm(1210,1325,z))
        value-=33*sm(.93,1,t)*(.82+.21*br)
        if not back:
            # softened fly, angular tucks at the waist
            valley=q+.21*np.sin(.005*z+1)-.14+.031*dry
            for h,w,j in [(-5.4,.6,44),(-2.65,.43,52),(.25,.18,55),(2.94,.5,38),(5.11,.52,48)]:
                value-=j*bell(valley-h,w)*(.62+.52*sm(465,1014,z))
                value+=22*bell(valley-h-.35,w*.65)
            chest=sm(1084,1111,z)
            crease=q-.0058*(z-1160)+.09*br
            value=mix(value,135+10*br+17*fl+17*np.cos(2.4*crease)+12*shade-49*sm(.88,1.01,t)-27*sm(.93,.15,E)*sm(.92,1,t),chest*.87)
            value+=chest*(19*bell(crease+1.04,.4)-42*bell(crease+1.32,.29)-33*bell(crease-2,.53))
            value-=chest*27*sm(.46,.79,E)
            value-=36*sm(.938,.998,t)
            value-=45*sm(1110,1240,z)*bell(valley+.22,.105)
            value+=sm(1150,1230,z)*bell(valley+.10,.079)*42
        else:
            # Soft paired pressure marks broken into thumb-sized slashes of dry chalk
            h=x+.055*(z-1075);r=abs(h)
            upper=1-((r-69)/93)**2-((z-1204+9*np.sign(x))/131)**2
            lower=1-((r-29)/113)**2-((z-964+r*.72)/200)**2
            rub=noise((x+.79*z)/21,z/36)+noise((x+.82*z)/5,z/17)*.55+.21*grain
            daub=sm(-.55,.47,np.maximum(upper,lower)+.27*rub+.16*dry)
            daub*=sm(80,127,pl+14*br)*.27+.73
            glaze=(.65*pl+95+16*rub+7*f+5*grain)
            chalk=glaze+41*sm(.29,.77,rub+.25*dry)+12*fl
            value=mix(value, np.clip(chalk,148,248),daub)
            value+=11*sm(.93,1.45,rub)*sm(664,990,z)
            for side in (1,-1):
                d=side*q-1.99+.032*dry+.058*np.sin(z*.017+side*1.09)+.13*side*np.sin(z*.006)
                w=.17+.13*sm(638,1080,z)+.026*br
                width=sat(.24+.78*sm(415,826,z))*(1-.63*sm(1152,1305,z))
                value=mix(value,33+9*shade+8*br,width*sm(w+.14,w*.34,abs(d)))
                value-=38*bell(d-.33,.21)*width
                value+=34*bell(d+.38,.14)*width
                value-=36*bell(side*s-4.5,.48)
        value-=47*bell(t-.662,.021)+39*bell(t-.765,.014)
        # A worn flat, twice wound sash
        c=(t-.681)/.065
        sag=c+.16*np.sin(q*.65+1.6)+.11*q+.018*dry
        belt=165+42*shade+n+11*np.sin(sag*11)
        belt-=35*bell(sag-.52,.069)+17*bell(sag-.5,.15)
        belt+=32*bell(sag-.61,.064)
        belt-=20*bell(c-.07,.084)+23*bell(c-.97,.073)
        belt+=22*bell(c-.88,.062)
        value=mix(value,belt,sm(-.04,.03,c)*sm(1.05,.99,c))
        value-=22*bell(t-.023,.005)
        value+=18*bell(t-.013,.003)+16*sm(.04,.0,t)
        edge=sm(.665,.795,E+.024*br)*sm(.947,.853,E+.03*br)
        edge*=.71+.26*sm(-.2,.62,nx+.3*br)+.17*sm(.9,.62,t)
        edge=np.maximum(edge,sm(.036,.005,t+.007*dry)*(.62+.34*br))
        edge*=1-.44*sm(.83,.97,t)
        edge*=sm(.95,.77,E)
        edge=np.maximum(edge,sm(.015,.002,abs(E-.792+.007*br))*sm(.28,.5,t))
        value=rim(value,edge)
    elif k.startswith('gore'):
        value=79+16*shade+14*fl+n+22*np.cos(u*9+t*3+br*.22)
        value+=29*sm(.58,.91,t)
        value-=29*sm(.74,.995,u)
        value+=sm(.94,.57,t)*8*br
        value=rim(value,.68*sm(.054,.003,t)+.82*sm(.936,1,u)+.68*bell(u-.465+.025*br,.112))
    elif k in ('collar','fall'):
        angle=np.arctan2(x,y)
        d=np.minimum(abs(u-.25),abs(u-.75))*4
        if k=='fall':
            dd=t+.054*np.sin(angle*3+.74)+.016*dry
            base=lerpkeys(dd,[(0,19),(.24,15),(.38,21),(.455,57),(.535,81),(.64,54),(.76,40),(.94,18),(1,26)])
            value=base+13*shade+n*.84+9*fl
            value+=13*bell(dd-.54,.038)-27*bell(dd-.77,.064)
            value+=9*np.sin(11*angle+2*t+br*.22)
            value=mix(value,47+n*.5+15*shade,sm(.39,.27,t))
            value=value*.77
            value+=13*sm(.35,.60,t)*sm(.80,.67,t)
            value+=16*bell(dd-.565,.075)-12*bell(dd-.68,.056)
            m=sm(.74,.91,d+.02*br)*sm(.29,.52,t)*sm(.815,.63,t+.022*br)*(.56+.24*nx)
            m=np.maximum(m,sm(1471,1512,z+5*br)*sm(.64,.86,d+.029*dry))
            value=rim(value,m)
        else:
            dd=t+.044*np.sin(3*angle+t*7)+.019*dry
            value=lerpkeys(dd,[(0,19),(.11,17),(.263,37),(.37,62),(.423,85),(.56,21),(.672,45),(.741,77),(.855,46),(.9,84),(1,12)])
            value+=n*.61+8*fl+6*shade+8*np.sin(7*angle+3*t)
            value+=22*bell(dd-.41,.035)+14*bell(dd-.747,.034)
            value-=21*bell(dd-.546,.055)
            stand=49+9*br+22*shade-32*bell(x+3,4)+34*bell(x-4,4)+38*bell(t-.886,.016)-12*sm(.91,.96,t)
            value=mix(value,stand+7*shade,sm(.36,.526,t)*sm(54,95,y))
            lip=sm(.12,.07,abs(t-.57+.013*dry))
            value+=35*lip*sm(53,110,y)
            value-=34*bell(x+.5,5)*sm(103,150,y)*sm(.27,.4,t)
            value+=28*bell(x-5,4)*sm(103,150,y)*sm(.27,.4,t)
            value+=sm(.2,.4,t)*sm(.69,.52,t)*(17*bell(dd-.386,.04)-24*bell(dd-.476,.051))
            value=rim(value,sm(.64,.96,nz+.08*br)*(.19+.55*sm(.3,.8,nx))*sm(.9,.6,t)+sm(.049,.01,abs(t-.572+.012*dry))*sm(126,171,abs(x))*.89)
    elif k.startswith('sleeve'):
        a=u*2*pi
        wave=4*a+1.2*t+.17*br
        value=71+61*shade+13*np.sin(wave)+11*fl+n+14*np.cos(7*a-.55*t+.16*br)
        value-=41*sm(.56,.87,-np.cos(5*a+.85*t+.14*br))
        value+=27*sm(.55,.91,np.sin(wave+.46))
        value-=25*sm(.33,.01,t)
        value=mix(value,17+n*.45,sm(.813,.86,t))
        value-=26*bell(t-.74,.023)
        value=rim(value,np.maximum(sm(.73,.95,nz+.096*br)*.84,sm(.034,.007,abs(t-.803))*.57)*sm(.9,.814,t))
    elif k.startswith('cuff'):
        A=u*2*pi
        wave=t+.031*np.sin(A*2+t*7)+.006*dry
        value=139+52*shade+9*fl+n+11*np.cos(3*A+4*t)
        value-=43*bell(wave-.29,.026)+29*bell(wave-.39,.031)+24*bell(wave-.863,.032)
        value+=26*bell(wave-.329,.021)+17*bell(wave-.83,.021)
        value-=51*sm(.26,.05,t)
        value-=36*sm(.893,.952,t)
        if k=='cuffR':
            ink=sm(.228,.306,t+.038*br+.038*f+.024*grain)
            gloss=sm(.63,.94,L+.18*f+.17*br)
            black=14+9*shade+11*fl+5*br+4*grain+28*gloss
            black+=sm(.964,1.3,dry)*sm(.36,.97,L+br*.24)*43
            value=mix(value,black,sat(ink+sm(1.04,1.6,dry)))
        placket=.448+.032*np.sin(4*t)
        value-=sm(.22,.38,t)*23*bell(u-placket+.041,.012)
        for ti in [.395,.55,.705,.851]:
            h=(u-placket)*.91;j=t-ti
            r=np.hypot(h,j)
            value=mix(value,19,sm(.041,.024,r))
            value=mix(value,(168 if k=='cuffL' else 64)-1540*j+640*h+9*br,sm(.024,.016,r))
            value+=117*bell(np.hypot(h-.008,j+.014),.009)
        m=sm(.55,.76,np.sin(A-pi/2)+.068*br)*sm(1,.79,np.sin(A-pi/2)+.046*br)
        m=np.maximum(m,bell(u-.598-.019*np.sin(t*8)+.011*br,.071)*sm(.94,.79,t))
        value=rim(value,sm(.06,.25,t)*m*(1+.09*L))
    elif k.startswith('trouser'):
        A=u*2*pi
        cuff=sm(449,231,z)
        value=24+19*shade+7*fl+n*.75+8*np.cos(4*A-.02*z+.3*br)
        fold=z+14*np.cos(2*A+z*.024)+2*f
        value+=cuff*(12*np.sin(fold*.119)+6)
        value-=21*bell(fold-182,13)+16*bell(fold-244,13)
        m=sm(.54,.83,nx*np.sign(x)+.074*br)*sm(1,.87,nx*np.sign(x)+.03*br)*(.44+.59*cuff)
        value=rim(value,np.maximum(m,bell(u-.61-.02*np.sin(t*21)+.012*f,.043)*cuff))
    elif k.startswith('shoe'):
        cuff=t+.031*np.sin(4*pi*u+1)+.01*dry
        value=26+n*.76+21*shade+13*fl+5*np.sin(u*26+11*t+.23*br)
        value-=28*bell(cuff-.09,.048)+17*bell(cuff-.69,.028)
        value+=31*bell(cuff-.168,.048)
        value+=9*np.cos(y*.14+u*9)*sm(.22,.86,nz)
        value=mix(value,20+5*br,sm(.755,.80,t))
        value+=38*bell(t-.81,.017)
        if k=='shoeL':
            h=z+.43*dry
            cork=186+19*shade+9*br+4*grain
            for height in (3,12,22,31):
                cork-=114*bell(h-height,1.7)+25*bell(h-height-1,2.7)
                cork+=37*bell(h-height-3,1.32)
            value=mix(value,cork,sm(31.7,29,h)*sm(36,23,y-z*.65))
        edge=sm(.74,.99,nx*np.sign(x)+.16*br)
        value=rim(value,(.83*edge+.39*sm(.25,.8,nz))*sm(.79,.53,t)+.67*bell(u-.65+.01*f,.032)*sm(.8,.51,t))
    return np.clip(value,10,248)
reuse('paint','def paint(objects','paint(models.values',[])
paint(models.values(),768,'tmp/reader.jpg')
def material(meshes,name,file):
    mat=bpy.data.materials.new(name)
    mat.use_nodes=True
    tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(os.path.abspath(file))
    mat.node_tree.nodes.active=tex
    mat.node_tree.links.new(tex.outputs['Color'],mat.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
    for m in meshes:m.obj.data.materials.append(mat)
material(models.values(),'Chalk','tmp/reader.jpg')
