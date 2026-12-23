# Parametric colour projection directly into the BMesh UV charts.
# Colour grading and brush layers are authored in perceptual space.
def sat(v):return np.clip(v,0,1)
def lerp(a,b,t):return a+(b-a)*np.asarray(t)[...,None]
def scale(a,t):return a*np.asarray(t)[...,None]
def mirror(t):return 1-abs(t%2-1)
def shade(t):return np.exp(-np.maximum(0,t))
def sample(im,u,v):
    x=np.clip(u,0,im.shape[1]-1.001);y=np.clip(v,0,im.shape[0]-1.001)
    i=x.astype(int);j=y.astype(int)
    return lerp(lerp(im[j,i],im[j,i+1],x-i),lerp(im[j+1,i],im[j+1,i+1],x-i),y-j)
def board(u,v,k=0):
    starts=[628,743,860,983,1108,1250]
    b=sample(S,630+620*mirror(u),starts[k]+(starts[k+1]-starts[k])*sat(v))
    return (b*[.84,.867,.93]+[.5,4,10])
def stone(u,v):
    m=sample(S,2+622*mirror(u),628+622*mirror(v))
    return m*[.91,.954,1.072]+[1,0,3]
def beam(col,b,u,thickness=.1,k=0):
    tex=board(u,.5+b/(thickness*2),k)
    shadow=shade((abs(b-.034)-thickness)*14)
    col=scale(col,1-.43*shadow)
    return lerp(col,scale(tex,.77+.19*sat(1-abs(b)/thickness)),sat(.52+76*(thickness-abs(b))))
def window(col,x,z):
    dx=abs(x)
    edge=np.maximum(dx-1.23,abs(z-1.568)-.64)
    col=scale(col,1-.30*shade(edge*13)-.20*shade((np.maximum(dx-1.209,abs(z-1.48)-.62))*6))
    # map dark bevels & shutter edges under the painted moulding
    u=np.interp(dx,[0,.397,.495,.605,1.137,1.184,1.23],[0,102,130,147,278,285,290])
    y=np.interp(z,[.93,.969,.994,1.05,1.95,2.058,2.15,2.207],[451,438,422,388,148,120,94,87])
    yy=np.interp(z,[.93,.969,.99,2.12,2.155,2.207],[435,429,416,119,111,108])
    w=sample(J,909+np.sign(x)*u,np.where(dx>.574,yy,y))
    return lerp(col,scale(w,.73+.265*sat(-edge*19)),sat(.6-edge*110))
def entry(col,x,z):
    d=np.sqrt(x**2+(np.maximum(0,z-1.468)/1.023)**2)
    e=np.maximum(d-.976,.163-z)
    col=scale(col,1-.365*shade(10*e)-.10*shade(5*e))
    u=308+278*x
    v=np.where(z<1.468,316+(1.468-z)*373,316-(z-1.468)*271)
    door=sample(J,u,v)
    door=scale(door,.755+.26*sat((.98-d)*12))
    col=lerp(col,door,sat(.5-e*110))
    return scale(col,1-.4*shade((np.maximum(abs(x)-1.072,z-.16))*24)*sat((.165-z)*60))
def vine(col,x,z,s):
    d=growth(s,x,z)
    # Cropped, staggered clumps from the ivy study
    a=2.7 if s==3 else 3.5
    f=a-abs(x)
    phase=s
    if s==3:
        phase=np.where(x>0,0,2)
        meet=sat((.45-f)*3.15)
        around=np.where(x>0,growth(0,-3.5+f,z),growth(2,3.5-f,z))
        d+=meet*(around-d)
    q=d+.125*np.sin(z*12+phase)+.065*np.cos(f*22)
    col=scale(col,1-.47*shade(-q*6)*sat((z-.22)*2))
    if s==0: u=1648-f*271+(z-2)*47
    if s==2: u=1465-f*225+79*np.sin(z*3.76)
    if s==3:
        u=np.where(x>0,1648+f*271+(z-2)*47,1465+f*225+79*np.sin(z*3.76))
    v=(2.935-z)*225+58
    b=sample(J,1250+478*mirror((u-1250)/478),41+472*mirror((v-41)/472))
    b2=sample(J,1320+359*mirror((u+4)/375),52+167*mirror(v/179))
    b=lerp(b2,b,sat((b[:,:,1]-34)*.038))
    # silhouette of heart leaves along the trailing edge
    b3=sample(J,1544+117*mirror((q*225+45)/117),295+135*mirror((z*227+25)/135))
    mask=sat(10*q+.44)
    B=lerp(b3,b,mask)
    B=(B*[.92,1,.82]+[8,5,13])
    cover=sat((q+.085)*23)*sat((z-.48)*6)
    col=lerp(col,scale(B,.79+.235*sat((2.73-z)*1.7)),cover)
    # a few hanging sprigs
    cx=0.26 if s==0 else .52
    for i,(p,h,w) in enumerate([(.235,1.05,.76),(.47,1.69,.81),(.87,2.31,.65),(.12,.70,.5)]):
        if s==2:p+=.56*sin(h*3.56)+.165
        if s==3:continue
        u=1560+(f-p)*360/w
        v=510+(h-z)*331/w
        tip=sample(J,u,v)
        m=sat((tip[:,:,1]-31)*.066)*sat((v-319)/49)*sat((523-v)/12)*sat((104-abs(u-1560))/16)
        if s==0:m*=sat(f*5)*(x<0)
        if s==2:continue
        col=lerp(col,tip*[.9,.944,.87]+[5,5,9],m)
    if s==2:
        for i in range(7):
            h=.094+i*.232
            f=.89+.25*np.cos(3.33*h)
            u=1554+(3.5-x-f)*(307+46*np.sin(i))
            v=512+(h-z)*294
            tip=sample(J,u,v)
            m=sat((tip[:,:,1]-33)*.056)*sat((v-263)/33)*sat((523-v)/17)*sat((124-abs(u-1554))/16)
            col=lerp(col,tip*[.91,.933,.83]+[4,7,12],m)
    if s==3:
        # keep the trailing edges against the post
        col=scale(col,1-.11*sat((.26-f)*3.89))
    return col
def facade(s,x,z):
    a=2.7 if s%2 else 3.5
    f=a-abs(x)
    # scumbled lime, amber bounce and cool eave shadow
    plaster=sample(S,629+621*mirror(.282*x+.157*s+.424),3+617*mirror((3.025-z)*.37))
    grain=(plaster[:,:,1]-183)/205
    col=plaster*[.837,.951,1.01]+[43,24,25]
    col=scale(col,1-.105*sat(.38-z*.36)+.054*np.sin(1.67*x+1.4*z+s)-.08*sat((1.12-f)*.72))
    zz=z+grain*.085
    # Curved knee braces, post and top plate
    br=(np.sqrt((f-1.747)**2+(2.707-z-1.308)**2)-1.376)+grain*.051
    col=lerp(col,beam(col,br,.117+.405*(z-f),.122,2),sat((z-1.342)*12)*sat((1.61-f)*15))
    if s==3:
        dx=abs(x)
        col=scale(col,1-.41*shade(np.maximum(dx-.966,abs(z-1.51)-.54)*10))
        shield=sample(J,1490+x*217,671-(z-1.58)*243)
        col=lerp(col,shield,sat((shield[:,:,0]-63)*.047)*sat((1.023-dx)*60)*sat((.622-abs(z-1.58))*40))
    elif s in [0,1,2]:
        xv=x-(1.47 if s==0 else 0)
        col=window(col,xv,z)
        col=scale(col,1-.52*shade(8*np.maximum(abs(xv)-.683,abs(z-.611)-.246)))
    d=.415+.041*np.cos(2.6*z-.21)+.069*sat((z-2)*1.56)+grain*.033
    col=scale(col,1-.37*shade((f-d)*14))
    beamtex=board(.924-z*.328+s*.133,(d-f)/(d*1.1),s)
    beamtex=scale(beamtex,.78+.24*sat(f*3.2))
    col=lerp(col,beamtex,sat((d-f)*80))
    zbase=.464+.025*np.sin(x*4.21+s)+grain*.143
    b=stone((x+.06*np.sin(9*z))/(2.84+s*.057)+s*.083,(.458-z)*.584+.009*np.cos(5*x))
    # Paint continuous stones across both sides of each bevel
    t=np.where(x>=0,1,-1)
    k=(s+(t>0))%4
    around=stone(k*.294-t*f/2.944,(.458-z)*.584+.012*np.sin(k*4-t*f*4))
    b=lerp(b,around,sat((.492-f)*3.47))
    b=scale(b,.71+.374*sat(z*2.61)-.184*shade((.48-z)*17))
    col=scale(col,1-.26*shade((zz-zbase)*12))
    col=lerp(col,b,sat(.5+(zbase-z)*76))
    if s==0:col=entry(col,x+1.47,z)
    if s%2:
        # Timber sunburst under both gables
        Y=446-(z-2.683)*89
        X=892+x*62.5
        section=sample(C,X,Y)
        col=lerp(col,section,sat((z-2.704)*65)*sat((2.356-abs(x))*62))
    col=beam(col,2.86-zz+.029*np.sin(.94*x),.25+x*.233,.151,3)
    col=scale(col,1-.48*shade((2.906-z+.051*np.cos(x*1.92))*3.69))
    if s!=1:
        col=lerp(col,vine(col,x,z,s),sat((2.896-z)*13))
    col=scale(col,1-.14*shade((2.66-z)*8))
    if s%2:
        Y=U(3.5,x)
        h=z-Y
        section=sample(C,892+x*62.5,446-(z-2.683)*89)
        fill=sat((z-3.012)*55)
        col=lerp(col,section*[.946,.93,.966],fill)
        # soffit recess, glint on the edge of walnut fascia, purple roll
        K=np.clip(abs(x)*.338,0,1)
        col=scale(col,1-.53*shade((-h-.025)*6.4))
        bar=board(K,1-sat((h-.038)/.343),1)
        bar=scale(bar,.695+.421*sat((h-.035)*4))
        # deep-set elongated gouge in the two arching verge boards
        line=.214+.028*np.sin(K*13)
        groove=np.hypot((K-.52)/.42,(h-line)/.069)
        bar=lerp(bar,bar*[.41,.388,.41],sat((1-groove)*5))
        bar=lerp(bar,bar+[69,40,23],sat((.21-abs(groove-.84))*6)*sat((line-h)*42))
        col=lerp(col,bar,sat((h-.025)*67))
        ed=board(.459+K*1.26,1-sat((h-.35)/.148),3)*[.83,.828,.83]
        col=lerp(col,ed,sat((h-.345)*64))
        purp=board(K*1.8,1-sat((h-.46)/.127),0)*[.759,.705,1.16]+[0,2,37]
        col=lerp(col,purp,sat((h-.439)*63))
        yy=380-(z-5.34)*72
        end=sample(C,892+np.clip(x*64,-20,19),np.maximum(151,176-(z-5.96)*77))
        col=lerp(col,end,sat((z-5.597)*17)*sat((.413-abs(x))*21))
    return col
def slope(s,u,v):
    # Six staggered courses. Align the bottom centreline with the carved silhouette.
    x=u*7.82-3.91
    t=mirror(u*4)
    l=np.interp(v,[8,40,68,100,140,172,194,214,242],[139,141,135,145,145,141,148,155,152])
    r=np.interp(v,[8,35,60,100,140,170,192,213,242],[492,492,495,515,542,540,541,552,544])
    a=l+(r-l)*t+10*np.sin(t*pi)*np.sin(v*.018+u*9)*sat((224-v)*.07)
    b=4+611*sat((v-5)/226)+5*np.sin(u*14+1.1)*sat((222-v)*.07)
    tex=sample(S,a,b)
    tex=tex*[.91,.984,1.025]+[2,1,7]
    tex=scale(tex,.949+.073*np.sin(14*u+v*.011+s)+.066*sat(v*.006)-.052*np.cos(u*6*pi+v*.011)+.054*np.sin(38*u+v*.073+s))
    tex=scale(tex,1-.48*shade((v-5)*.086)-.223*shade(np.minimum(u,1-u)*42))
    if s:
        d=np.maximum(abs(x-1.913)*63-26,abs(v-67)-33)
        tex=scale(tex,.955-.39*shade(d*.094))
    shine=sample(S,a,602+sat((v-227)*.077)*22)*[.936,1,1.054]+[1,4,10]
    col=lerp(tex,scale(shine,.56+.47*sat((239-v)*.149)),sat((v-228)/4))
    fascia=scale(board(.5+u*2,(v-241)*.058,2),.46+.30*sat((v-241)*.13))
    col=lerp(col,fascia,sat((v-240)*1.0))
    under=scale(board(u*3,.21+.56*mirror((v-257)/22),0),.574-.23*sat((v-257)/20))
    return lerp(col,under,sat((v-257)*.87))
def tiles(u,v):
    # Paint along arclength of cap
    x=69+546*u
    mid=np.interp(x,[64,102,164,206,246,300,347,397,445,483,533,579,615],[212,221,237,246,253,259,259,254,246,240,229,219,207])
    val=mirror((v-517)/32)
    tex=sample(C,np.clip(x,70,604),mid+14.5-26.5*val+6*sat((x-575)*.04))
    alt=sample(C,304+26*mirror(7*u),273-26*val)
    tex=lerp(tex,alt,sat((tex[:,:,1]-133)*.042))
    for join in [103,165,201,246,295,346,394,444,484,531,576]:
        a=x-join+.92*(1-val)
        tex=scale(tex,1-.26*np.exp(-(a/2.57)**2)+.095*np.exp(-((a-4)/2.32)**2))
    return scale(tex*[1.005,.976,1.08],.563+.517*sat(val*1.86))
def flue(x,y):
    u=x/212
    b=stone(.321+1.39*u+.026*np.sin(y*.063),(y-42)*.0059+.011*np.sin(x*.117))
    b=b*[1.047,.982,.905]+[53,48,18]
    b=scale(b,1-.32*shade((y-39)*.082))
    e=np.interp(x,[0,41,53,94,106,147,159,200,212],[.936,.91,1,1,.787,.787,.865,.891,.91])
    cap=sample(C,457+81*mirror(x/79),132+21*sat((y-16)/24))
    b=lerp(b,cap,sat((42-y)*1.1))
    b=lerp(b,cap*.36,sat((14-y)*.6))
    return scale(b,e)
def flowers(s,u,v):
    # wrap the ends around the cheeks of the trough
    x=909+(u-.5)*603
    y=np.interp(v,[0,.16,.31,.47,.62,.905,1],[622,506,576,650,691,774,795])
    a=sample(J,x,y)
    mask=sat((a[:,:,1]-25)/18)
    b=sample(J,1325+317*mirror(2.56*u+s*.217),89+mirror(5*v)*107)
    b=scale(b,.83-.51*sat((.206-v)*5))
    c=board(.51+u*1.3,sat((v-.614)*3.33),4)
    b=lerp(b,c,sat((v-.589)*16))
    a=lerp(b,a,mask*sat((v-.083)*25))
    if s==1:a=lerp(a,a[:,:,[0,2,1]],sat((a[:,:,0]-a[:,:,1])/92)*.53)
    elif s==2:a=lerp(a,a[:,:,[1,0,2]],sat((a[:,:,0]-a[:,:,1])/96)*.145)
    return scale(a,.59+.431*sat((.52-abs(u-.5))*7)*sat((1.04-v)*8))
def step(u,v):
    x=137+190*u
    a=sample(C,x,718+34*sat((v-.142)*1.39))
    return scale(a,.726+.321*sat(1-abs(.431-v)*2.27))
def atlas():
    A=np.full((1024,1024,3),[88,49,52],'f')
    def patch(x0,y0,x1,y1,fn):
        for y in range(y0,y1,120):
            v,u=np.mgrid[y:min(y1,y+120),x0:x1].astype('f')+.5
            A[y:y+len(v),x0:x1]=fn(u,v)
    patch(0,0,512,286,lambda x,y:slope(0,(x-7)/498,y))
    patch(512,0,1024,286,lambda x,y:slope(1,(x-519)/498,y))
    for s,limits in enumerate([(0,286,589,600),(0,600,400,1024),(589,286,1024,501),(400,600,801,1024)]):
        cx,cy=W(s,0,0);dx=W(s,1,0)[0]-cx;dy=cy-W(s,0,1)[1]
        patch(*limits,lambda u,v:facade(s,(u-cx)/dx,np.where(v<cy,(cy-v)/dy,(cy-v)/(W(s,0,-1)[1]-cy))))
    patch(589,501,804,599,lambda x,y:step((x-596)/201,(y-510)/79))
    patch(804,501,1024,599,lambda x,y:tiles((x-810)/209,y))
    patch(801,599,1024,768,lambda x,y:flue(x-805,y-605))
    patch(728,622,775,667,lambda x,y:stone(x/112,y/112)*.14)
    for s,(x,y,w) in enumerate([(11,611,68),(313,611,60),(418,611,60)]):
        patch(x-5,y-5,x+w+5,y+int(w*1.11)+5,lambda a,b:sample(J,805+205*(a-x)/w,149+237*(b-y)/int(w*1.11)))
    for s,(y,w) in enumerate([(773,192),(857,164),(941,164)]):
        patch(806,y-5,812+w+5,y+79,lambda a,b:flowers(s,(a-812)/w,(b-y)/74))
    return A
base=atlas()
image=save('tmp/colour',base)
for name in ['Mulberry','lit_shine']:near.data.materials.append(mat(name,image))
