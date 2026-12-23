# Colour design is done in sRGB, atlas positions are in texels from the upper left.
S=load('refs/surfaces.png')
J=load('refs/joinery.png')
C=load('concept.png')
M=load('materials.png')
def sat(x):return np.clip(x,0,1)
def mix(a,b,k):return np.asarray(a)+(np.asarray(b)-a)*np.asarray(k)[...,None]
def tint(a,k):return a*np.asarray(k)[...,None]
def mir(x):return 1-abs(x%2-1)
def fall(x):return np.exp(-np.maximum(0,x))
def sample(a,x,y):
    x=np.clip(x,0,a.shape[1]-1.001);y=np.clip(y,0,a.shape[0]-1.001)
    i=x.astype(int);j=y.astype(int)
    return mix(mix(a[j,i],a[j,i+1],x-i),mix(a[j+1,i],a[j+1,i+1],x-i),y-j)
def ramp(t,keys,pal):return np.stack([np.interp(t,keys,r) for r in zip(*pal)],-1)
def board(u,v,k=1):
    y=[628,743,860,983,1108,1250]
    return sample(S,631+617*mir(u),y[k]+(y[k+1]-y[k])*sat(v))*[.835,.835,.91]+[2,4,11]
def stone(u,v):
    return sample(S,2+621*mir(u),630+620*mir(v))*[.94,.98,1.12]+[1,1,3]
def lime(u,v):
    a=sample(S,630+620*mir(u),3+620*mir(v))
    return a*[.81,.836,.85]+[53,46,49]
def plaster(u,v):
    a=lime(u,v)
    a=tint(a,1+.032*np.sin(7*u+v*3)-.062*np.cos(8*v+2*u)**4)
    a=mix(a,[251,205,139],.31)
    return mix(a,[68,30,39],.72*fall(v*11.5)+.345*fall((1-v)*24)+.076*v**2)
def corner(u,v,ivy=False):
    # outer arris is u=0. Curved haunch and painted shadow travel with post
    a=plaster(.044+u*.48,v)
    x=u*1.42;y=v*2.5
    brace=np.hypot(x-1.436,y-1.465)-1.26
    mask=sat((1.314-x)*7)*sat((1.35-y)*6)
    a=mix(a,[59,27,31],.47*fall((np.abs(brace+.042)-.125)*9)*mask)
    a=mix(a,board((x-y)*.32,.5+brace*4,2)*.82,mask*sat(.5+(.134-abs(brace))*78))
    w=.392+.083*np.cos(v*6.3)+.036*np.sin(v*11)
    a=mix(a,[72,30,40],.52*fall((x-w)*11))
    wood=board(.33-v*.976,x/w,3)
    wood=tint(wood,.85+.16*sat(u*6)-.39*fall(y*5)-.26*fall((1-v)*18))
    a=mix(a,wood,sat((w-x)*76))
    if ivy:
        # Pin individual trailing tips to the side post, with a wash below each leaf.
        for dx,dy,s in [(.015,-.056,1.27),(.378,-.034,.815),(.603,-.022,.7),(.175,.199,.779),(.052,.346,.78),(.245,.441,.482)]:
            xx=1544+(u-dx)*710/s
            yy=37+(v-dy)*731/s
            b=sample(J,np.clip(xx,1219,1758),np.clip(yy,38,521))
            m=sat((b[...,1]-28)*.064)*sat((v-dy)*48+.03)*sat((530-yy)*.06)*sat((.987-u)*9)*sat((yy-27)*.07)
            shadow=np.zeros_like(m)
            for k in range(1,7):shadow[k:]+=m[:-k]*.091
            a=mix(a,[45,23,22],shadow)
            a=mix(a,tint(b*[.96,1.004,.846]+[1,4,11],1-.42*fall(v*11)),m)
    return a
def gable(u,v):
    # half a gable, mirrored around the king post
    x=u*2.84;z=(1-v)*2.85
    a=lime(.79-u*.82,v)
    for k,dist in enumerate([z-.18,z*.91-x*.423-.18,z*.53-x*.848-.18,x]):
        a=mix(a,[75,29,34],.49*fall((abs(dist+.043)-.118)*11))
        wood=board((x+.91*z)*.29,.5-dist/.275,k)
        a=mix(a,wood,sat((.132-abs(dist))*80))
    q=np.hypot(x,z-.145)
    disk=board(q*.53,.08+q,1)
    disk=tint(disk,1.42-.58*fall((.531-q)*26)+.41*fall(abs(q-.46)*47))
    a=mix(a,disk,sat((.557-q)*80)*sat((z-.145)*99))
    return mix(a,[57,23,37],.58*fall((2.85-2.85*u*1.19+.54*u**2-z)*5.1))
def door(u,v,k):
    x=(u-.5)*1.79;z=2.265-2.145*v
    # hardwood arch, faded paint, retain brass and chased ornament
    d=np.hypot(x,np.maximum(z-1.389,0)*1.026)
    X=308+x*357
    Y=np.where(z<1.389,316+(1.389-z)*384,316-(z-1.389)*360)
    a=sample(J,X,Y)
    paint=sat((a[...,2]-a[...,0]+8)*.08)*sat((.567-d)*88)
    t=a[...,1]*.94+.08*a[...,2]
    palettes=[[(69,32,22),(165,90,21),(239,153,24),(255,207,68),(255,235,131)],
        [(48,22,31),(105,35,32),(171,54,38),(218,82,51),(251,149,89)],
        [(65,33,27),(147,67,25),(219,109,32),(255,175,57),(255,219,123)],
        [(33,41,37),(59,86,62),(96,138,90),(153,180,108),(210,227,153)]]
    a=mix(a,ramp(t,[15,60,112,155,204],palettes[k]),paint)
    a=mix(a,[61,24,31],.12+.26*fall((.763-d)*23))
    edge=mix(mix(lime(u,v),[245,197,134],.54),[63,25,21],.91*fall((d-.747)*19))
    edge=mix(edge,[76,39,33],.29*fall(v*24)+.224*fall((1-v)*16))
    return mix(a,edge,sat((d-.756)*85))
def window(u,v):
    x=(u-.5)*2.2;z=(.5-v)*1.5
    d=np.maximum(abs(x)-.914,abs(z)-.584)
    y=np.interp(z,[-.617,-.541,-.45,.45,.55,.611],[456,431,388,149,110,85])
    xs=np.interp(abs(x),[0,.4,.504,.545,.879,.93],[0,102,132,147,278,292])
    a=sample(J,909+np.sign(x)*xs,np.where(abs(x)>.533,268-z*284,y))
    a=tint(a,.77+.246*sat(-d*16))
    sh=.72*fall(np.maximum(abs(x-.017)-.9,abs(z+.055)-.556)*12)
    base=mix(lime(u*.72,v*.67),[245,197,135],.57)
    base=mix(base,[132,78,48],.132*sat((z-.55)*5.3))
    back=mix(base,[53,22,23],sh*sat(1-np.maximum(abs(x)-.915,abs(z)-.58)*9))
    return mix(back,a,sat((.018-d)*65))
def roofing(u,v,k):
    # Four scales per strip and two courses. Use the undulation of the
    # source brushwork to straighten the joints at the two repeat edges.
    x=4*u;t=mir(x/2)
    y=204+208*v
    left=np.interp(y,[204,262,325,373,411],[142,134,136,147,139])
    right=np.interp(y,[204,262,325,373,411],[466,462,453,451,460])
    X=left+(right-left)*t
    X+=np.sin(pi*t)*np.sin(v*3+x)*6
    a=sample(S,X,y)
    lum=a[...,0]*.55+a[...,1]*.30+a[...,2]*.15
    if k==0:pal=[(48,20,24),(100,39,26),(173,70,33),(208,98,45),(239,139,67),(255,195,105)]
    if k==1:pal=[(22,27,39),(19,60,64),(32,100,94),(48,135,119),(95,170,137),(164,213,159)]
    if k==2:pal=[(27,20,48),(32,44,91),(42,74,143),(56,106,177),(92,146,205),(158,206,240)]
    return tint(ramp(lum,[29,64,107,139,166,213],pal),.996+.057*np.sin(x*4.45+v*3.6)+.04*np.cos(x*2.7))
def cap(u,v,k):
    grain=sample(S,72+450*u,51+29*v)[...,0]/185
    c=[(190,80,33),(36,111,100),(40,77,158)][k]
    a=np.array(c)+tint(np.array([46,62,55]),grain-.61)
    w=(u*3+.026*np.cos(v*4))%1
    return tint(a,.55+.53*v+.205*fall(abs(v-.796)*7)-.34*fall(np.minimum(w,1-w)*19)+.16*fall(abs(.116-w)*19))+[6,6,9]
def envelope(u,v):
    x=np.interp(u,[0,.095,.905,1],[1416,1420,1557,1560])
    y=np.interp(v,[0,.11,.89,1],[635,640,724,728])
    a=sample(J,x,y)
    return tint(a,.93+.08*(1-v)-.25*fall(np.minimum(np.minimum(u,1-u),np.minimum(v,1-v))*42))
def flue(u,v):
    a=stone(u*.914+.04,v*.866)
    a=tint(a+[37,33,14],.93-.33*fall((v-.276)*13)-.37*fall((1-v)*10)+.069*np.sin(u*5*pi))
    h=board(u*2.03,(v-.063)/.207,0)*[1.27,1.05,.94]
    h=tint(h,.95-.65*fall((v-.058)*19))
    return mix(h,a,sat((v-.261)*95))
def bloom(u,v):
    y=np.interp(v,[0,.18,.40,.65,.90,1],[618,500,576,650,753,802])
    a=sample(J,909+(u-.5)*577,y)
    b=sample(J,1300+338*mir(2.56*u),66+mir(5*v)*122)
    b=mix(b,board(.28+u,.5+v*.5,4),sat((v-.645)*23))
    a=mix(b,a,sat((a[...,1]-24)*.05)*sat((v-.08)*23))
    return tint(a,.57+.44*sat((.55-abs(u-.5))*6)*sat((1.05-v)*8))
def study(k,u,v):
    return sample(M,419*(k%3)+2+410*sat(u),418*(k//3)+2+411*sat(v))
def patch(n,u,v):
    if n.startswith('roof'):return roofing(u,v,int(n[-1]))
    if n.startswith('cap'):return cap(u,v,int(n[-1]))
    if n.startswith('door'):return door(u,v,int(n[-1]))
    if n=='wall':return plaster(u,v)
    if n=='gable':return gable(u,v)
    if n=='stone':return tint(stone(u,v*.496),1.083-.25*fall(v*22)-.367*sat((v-.17)*4))
    if n=='step':return tint(sample(C,117+179*u,822+24*mir((v-.56)*2.26)),.69+.32*sat((1-v)*3)*sat(u*9+.2)*sat((1.02-u)*9)*sat(v*6+.2))
    if n=='beam':return board(u,v,1)
    if n=='dark':return tint(board(u,v,4),.42+.255*sat(v*1.5))
    if n=='wheat':return sample(C,310+31*u,506+53*v)
    if n=='crest':return sample(J,1270+437*u,523+296*v)
    if n=='letter':return envelope(u,v)
    if n=='post' or n=='ivy':return corner(u,v,n=='ivy')
    if n=='window':return window(u,v)
    if n=='bloom':return bloom(u,v)
    if n=='stack':return flue(u,v)
    if n=='plank':return tint(study(8,u,v),.87-.24*fall(v*13)-.27*fall((1-v)*10))+[0,0,7]
    if n=='thatch':return tint(study(0,u,v),.992-.33*fall(v*6)-.598*fall((1-v)*10)+.049*np.cos(9*u+2*v))+[1,0,7]
    if n=='logs':return tint(study(1,mir(.06+u*1.986),mir(v*1.124)),.815-.28*fall((1-v)*9))+[4,0,10]
    if n=='rose':
        a=study(2,mir((u-.465)*1.32+.5),mir(v*2.24+.049))
        b=study(2,mir((u-.59)*1.21+.46),mir(v*2.13-.072))
        a=mix(a,b,sat((v-.397)*21))
        return tint(a,.979-.32*fall((1-v)*8)-.113*np.cos(v*14)**8)
    if n=='weave':return tint(study(6,u,v*.66),.91-.34*fall((1-v)*7))
    if n=='cloth':return tint(study(7,u,v),.982-.2*fall(abs(v-.865)*18)-.14*fall(v*13))
    if n in ('apple','orange','pear'):
        a=study(3+['apple','orange','pear'].index(n),u,v)
        return tint(a,1.04-.364*fall((.987-v)*11)-.134*fall(v*9))
    raise KeyError(n)
atlas=np.full((1024,1024,3),[100,55,42],np.float32)
def paste(x,y,im,p=5):
    h,w=im.shape[:2]
    atlas[y-p:y+h+p,x-p:x+w+p]=np.pad(im,((p,p),(p,p),(0,0)),mode='edge')
for n,(a,b,w,h) in rect.items():
    if n=='far':continue
    v,u=np.mgrid[0:h,0:w].astype('f')
    paste(a,b,patch(n,(u+.5)/w,(v+.5)/h))
save('tmp/paint.jpg',atlas)
