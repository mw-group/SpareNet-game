import numpy as np
# One 1024 atlas. Hand-allocated gutters include dilation at every seam.
boxes={'face':(5,5,468,271),'coat':(479,5,1018,271),'neck':(5,282,200,324),'crown':(211,282,274,324),
       'coil':(5,890,1018,1018),'rope':(0,0,511,63),'line':(832,812,1018,879),
       'span':(5,812,456,879),'drape':(5,623,490,801)}
maps=['breast','waist','field','backmap']
for i,k in enumerate(maps):
    x=467+i*91
    boxes[k]=(x,812,x+80,879)
    x=501+130*i
    boxes['tab'+k]=(x,734,x+119,801)
    x=285+47*i
    boxes['side'+k]=(x,282,x+36,324)
for i,s in enumerate('RL'):
    x=5+i*248
    boxes['leg'+s]=(x,335,x+237,567)
    boxes['lining'+s]=(x,578,x+169,612)
    boxes['gusset'+s]=(x+180,578,x+237,612)
    x=501+i*264
    boxes['arm'+s]=(x,335,x+253,612)
    boxes['hand'+s]=(x,623,x+174,723)
    boxes['thumb'+s]=(x+185,623,x+253,684)
    boxes['tip'+s]=(x+185,695,x+220,723)
    boxes['nail'+s]=(x+231,695,x+253,723)
    x=749+i*140
    boxes['tie'+s]=(x,282,x+129,324)
    x=473+i*138
    boxes['sole'+s]=(x,282,x+127,324)
def uvmap(tag,uv):
    a,b,c,d=boxes[tag]
    u,v=np.array(uv).T
    if tag in ['coil','span','rope','line','tieL','tieR']:u,v=v,u
    if tag=='rope':u=np.interp(u,[0,.48,.52,1],[0,.45,.55,1])
    if tag.startswith('leg'):v=(v-(.315 if tag=='legR' else .205))/(.685 if tag=='legR' else .795)
    if tag=='coat':v/= .79
    return np.stack([a+(c-a)*u,b+(d-b)*v],axis=-1)
if __name__=='__main__':
    from PIL import Image
    from numpy import sin,cos,abs,pi,interp as ip,clip,where as wh,exp
    rnd=np.random.default_rng(544)
    def read(path):
        return np.array(Image.open(path+'.png').convert('L'),float)
    A,B,C=read('paint'),read('cloth'),read('detail')
    D=read("weathered")
    def sample(a,x,y):
        x,y=clip(x,0,a.shape[1]-2.01),clip(y,0,a.shape[0]-2.01)
        i,j=x.astype(int),y.astype(int)
        return mix(mix(a[j,i],a[j,i+1],x-i),mix(a[j+1,i],a[j+1,i+1],x-i),y-j)
    def mix(x,y,t):return x+(y-x)*t
    def sat(t):return clip(t,0.,1.)
    def bell(d,r):return exp(-(d/r)**2)
    def grit(x,y):
        return sin(x*112+y*27+sin(y*79))+sin(y*224-x*108)+sin(y*90+x*533)*.4
    def slash(x,y,r=.5):
        return sat((sin(y*22+4*x)+sin(14*y+57*x)*.61+grit(x,y)*.4+noise*.2+r)*2)
    def white(val,dist,t,width=.035,power=1):
        stroke=sat(1.46-dist/width+noise*.22+.14*grit(dist,t))*slash(dist,t,.53)
        return mix(val,245+noise*8,power*stroke)
    def panel(u,v):
        s=(u-.5)*16;k=abs(s)
        front=sample(D,344+np.sign(s)*ip(k,[0,1,2,3,4,5,6,8],[0,41,91,147,184,214,244,263])-v*1.1,ip(v*560,[0,118,257,336,411,504,560],[5,115,246,328,412,503,555]))
        y=ip(v*560,[0,127,257,336,418,500,560],[9,123,248,314,383,469,522])
        x=ip(k,[0,1,2,3,4,5,6,7,8],[688,698,736,785,880,982,1109,1171,1186])
        side=sample(D,x+sin(v*6)*8,y-clip(k-5,0,3)*sat((v-.46)*2)*32)
        val=mix(front,side,sat((k-3.36)*1.16))
        val=mix(val,sample(A,1072+42*sin(k*4+v*2),132+v*269),sat((k-6.2)*.89))
        val=mix(val,42+grit(u,v)*4,sat((v-.917)*18))
        val=wh(v<.12,mix(val,60+grit(u,v)*12,sat((.12-v)*7)),val)
        val=val*1.025+1
        val+=18*bell(k-3.1,.75)*bell(v-.7,.15)
        # Leave a single decisive lock of silver and the glint in the eye.
        val+=sat((val-141)/50)*sat((-s-.16)*3)*sat((.42-v)*14)*42
        val+=bell(s+2.06,.115)*bell(v-.443,.009)*68
        val=white(val,abs(k-5.98-.22*sin(v*6.1))*.05,v,.014,.57)
        val=white(val,v+.022*sin(27*u),u,.052,.66)
        val=white(val,abs(k-4.82+v*3),v,.22,.73*sat((.36-v)*9))
        val=white(val,abs(k-3.911+v*1.22),v,.108,.31*sat((v-.59)*7)*sat((.904-v)*18))
        val=wh((v<.046)&(k<3),val*.80,val)
        val=white(val,v+.026*sin(28*u+1),u,.039,.50)
        return val
    def coat(u,v):
        v=v*.79
        k=abs(u-.5)
        x=clip(336+(u-.5)*1330,33,598)
        y=ip(v,[0,.107,.27,.51,.735,1],[635,703,813,1003,1180,1251])
        front=sample(D,x,y)
        front=wh(v>.791,sample(A,clip(935+(u-.5)*1340,741,1161),664+437*(v-.79)),front)
        back=sample(D,clip(945+(k-.5)*np.sign(u-.5)*1020,690,1186),659+500*v)
        back=wh(v<.4,sample(A,842+(k-.5)*475,1045+392*v),back)
        back=wh(abs(v-.39-.045*sin(u*17))<.009,165+noise*17,back)
        val=mix(front,back,sat((k-.176)/.081))*(1-.46*bell(k-.232,.045))
        val=wh((v<.062)&(k>.063),50+noise*6,val)
        val=white(val,abs(k-.246+.022*sin(15*v)),v,.018,.67)
        val=white(val,abs(v-.192+.053*cos(15*u)),u,.021,.81*sat((k-.14)*28))
        val=white(val,abs(v-.184+.067*cos(14*u)),u,.008,.48*sat((k-.143)*20))
        val*=1-.44*bell(v-.654,.069)*sat((k-.016)*13)
        val*=1-.29*bell(u-.395,.062)*bell(v-.49,.13)
        val*=1-.49*bell(v-.756,.04)*sat((k-.22)*14)
        return white(val,abs(v-.147+.04*sin(k*9)),u,.013,.52*sat((k-.125)*22))
    def drape(u,v):
        # A split across the thigh and one over the heel. Follow the individual
        # flutes out from the belt rather than projecting the strokes vertically.
        t=u*31
        x=ip(t,[0,2,8,13,16,17.4,22,26,31],[889,931,1181,780,895,948,1123,719,889])
        x+=13*sin(2*pi*u*13+.4*v)*(1.2-v)
        y=651+v*ip(t,[0,2,6,15,17,22,26,31],[551,553,547,570,580,570,565,551])
        val=sample(D,clip(x,660+118*(1-v),1228-129*(1-v)),y)
        val=mix(val,sample(D,840+75*sin(17*u-v),673+476*v),.22)
        val=val*(1-.30*bell(v,.18))*(1.03+.115*sin(t*4.36-.6*v))
        val*=1-.43*bell(t-17.31,.14+.15*v)-.4*bell(t-1.99,.27*v+.06)
        val*=1-.28*bell(v-.71,.12)*bell(t-11,.9)
        val*=1-.44*bell(v-.05,.04)*sat((.22-abs(u-.46))*12)
        # Broad occlusion below the belt and around the packet seams.
        val*=1-.41*bell(t-11.5,1.07)*bell(v-.79,.17)-.30*bell(t-14.9,1.51)*bell(v-.31,.17)
        val*=1-.32*bell(t-27.97,.99)*bell(v-.74,.17)
        val=white(val,abs(v-.976-.014*sin(t*2.31)),u,.013,.79)
        for i in (7.84,10.12,16.96,25.86,28.31):
            val=white(val,abs(t-i-.12*sin(9*v+i)),v,.131,.63)
        return val
    def paper(u,v):
        # A torn map edge, inked tributaries and two old fold shadows.
        x=clip(u/.7,0,1)
        y=clip(v/.69,0,1)
        t=maps.index(tag)
        a=x if t%2==0 else 1-x
        val=sample(C,766+a*268,746-36*a+86*y)
        val=clip((val-154)*1.55+201,125,249)
        val-=bell(x-.31,.012)*36+bell(y-.56,.014)*23
        val+=bell(x-.29,.008)*34+bell(y-.54,.012)*20
        if t%2:a=1-a
        path=.5+.14*sin(a*8+t)+.036*sin(22*a+t)+.018*sin(a*68)
        val-=108*bell(y-path,.019)+81*bell(a-.62+.31*(y-.38)+.04*sin(y*11+t),.013)
        if t in (0,3):
            val-=94*bell(abs(((x-.53)**2+(y-.45)**2)**.5-.083),.013)
        if t==1:val-=92*bell(abs(x-.78-.18*sin(4*y)),.016)
        if t==2:val-=84*bell(y-.77-.06*sin(x*18)-.19*x,.014)
        # Separate the edges of the staggered leaves with ink.
        leaf=y-.136+.13*(x-.4)*(-1 if t%2 else 1)
        val=wh(leaf<0,207+noise*5+18*sin(45*y),val)
        val-=90*bell(leaf,.014)
        val+=33*bell(leaf-.027,.02)
        val-=71*bell(x-.049,.011)+55*bell(x-.931,.011)
        val+=bell(y-.03,.023)*32
        val-=bell(y-.958,.08)*81
        val=wh(u>.70,183+sin(u*183)*18+grit(u,v)*8,val)
        val=wh((u>.76)&(u<.96),202+14*sin(125*u)+grit(u,v)*6,val)
        val=wh(v>.78,179+sin(v*158+sin(x*7))*44+grit(u,v)*6,val)
        val=wh((v>.78)&(v<.85),234+noise*8,val)
        return val
    def pocket(u,v):
        val=sample(C,715+405*u,832+156*v-44*u+13*sin(u*5))
        val*=.62+.51*sat((v-.26)*14)
        return white(val,abs(v-.342),u,.024,.76)
    def leg(u,v):
        v=.315+.685*v if tag=='legR' else .205+.795*v
        a=abs(u-.5);s=2*a
        x=(u-.5)*500
        fabric=sample(B,clip(935+sin((u-.5)*pi*2)*115,808,1065),clip(27+((v-.3)*1917+15*sin(u*23))%589,22,614))
        val=clip((fabric-44)*.68+47,15,100)
        val*=.62+.41*sat((v-(.315 if tag=='legR' else .205))*13)
        boot=sample(B,clip(316+x*1.67,238,392),ip(v,[.607,.66,.795,.834,.889,.923,1],[639,733,986,1035,1119,1149,1194]))
        shoeY=ip(v,[.607,.664,.756,.797,.834,.889,.923,1],[697,781,914,966,1018,1084,1128,1183])
        toe=sat((v-.769)*8)
        shoeX=ip(a,[0,.1,.2,.3,.45,.5],[356,379,426,482,524,529])-(1-sat((a-.02)*2.9))*toe*337
        boot=mix(boot,sample(C,shoeX,shoeY)*.94,sat((a-.109+toe*.035)*11))
        boot=wh(v>.95,boot*(.92-.57*(cos(u*100)>.7)),boot)
        boot=clip((boot-45)*.67+47,15,102)
        val=wh(v>=.607,boot,val)
        val*=1-.27*sat((a-.235)*6)
        # Dry dark serge and scuffed hide. Only the outside of the silhouette
        # catches a little broken backlight.
        val=white(val,abs(u-.235+.015*sin(16*v)),v,.011,.75*sat((.645-v)*12))
        val=white(val,abs(u-.246-.014*sin(42*v)),v,.008,.43*sat((.891-v)*15))
        if tag=='legL':
            val=white(val,abs(u-.322-.016*sin(25*v)),v,.018,.87*sat((.89-v)*16)*sat((v-.382)*18))
            val=white(val,abs(u-.319),v,.024,.87*sat((.43-v)*32))
            val=white(val,abs(v-.339+.022*cos((u-.41)*17)),u,.012,.87*sat((.24-abs(u-.43))*16))
            val=white(val,abs(u-.393+.024*sin(18*v)),v,.015,.66*bell(v-.842,.061))
        else:
            val=white(val,abs(u-.313+.023*sin(v*37)),v,.019,.70*bell(v-.472,.077))
        return val
    def skin(u,v):
        n=sin(29*u+sin(v*5.2)*.53)
        return 129+44*cos((u-.34)*6.28)+9*n+sample(A,441+u*40,324+v*81)*.56-69+3*grit(u*.52,v*.68)
    def arm(u,v):
        a=abs(u-.35)
        d=abs((u-.35+.5)%1-.5)
        x=310+107*sin((u-.35)*pi*2)
        y=ip(v,[0,.16,.26,.34,.40,.423,.50,.52],[26,170,274,367,472,497,561,590])
        sleeve=sample(B,x,clip(y,14,567))
        sleeve*=1.09-.46*sat((d-.235)*5)
        fskin=sample(C,937+sin((u-.35)*2*pi)*(94-38*sat((v-.52)*3.1)),clip((v-.52)*1560,3,619))
        val=wh(v<.52,sleeve,(fskin*1.03+16)*(.94+.17*cos((u-.35)*pi*2)))
        val*=1-.59*bell(v-.523,.016)
        val*=1-.21*bell(v-.899,.016)
        val=white(val,abs(v-.428),u,.009,.50)
        val=white(val,abs(v-.099+.047*sin(9*u)),u,.013,.47)
        val=white(val,abs(u-.523+.082*sin(11*v)),v,.016,.76*sat((.245-v)*15))
        return white(val,abs(d-.237-.035*sin(6*v)),v,.018,.75)
    def hand(u,v):
        val=skin(u,v)*1.12
        f=((u-.35)*9.65+.49+sin(v*5)*.13)%1-.5
        val-=sat((v-.37)*2.7)*bell(abs(f)-.5,.10)*100
        val+=bell(f,.31)*34*bell(v-.54,.094)
        val-=bell(v-.676+f*.042,.016)*32
        val+=bell(v-.858,.063)*bell(f,.286)*44
        p=sample(C,clip(321+(u-.35)*606,220,427),clip(19+v*540-(u-.32)*134,6,575))
        val=mix(val,p*1.18+11,sat((.235-abs(u-.35))*14))
        return white(val,abs(u-.58),v,.035,.73)
    def yarn(u,v):
        # Running S lay tiled across the length with a painted strand and a frayed edge.
        loop=(u+.53*v+.095*sin(v*6.28))%1
        val=sample(B,1037+loop*66+v*43,901+v*80)
        return val*.83+26+19*sin((loop+.06)*pi*2)-56*bell(loop-.94,.049)
    def cable(u,v,tag):
        n={'coil':5,'span':1,'rope':1,'line':1}[tag]

        q=v*n+.08*sin(u*26)*int(tag=='coil')
        f=q%1
        g=(u*dict(coil=72,span=48,rope=71,line=10)[tag]+np.floor(q)*.31)
        val=yarn(g,f)
        val*=.72+.38*sin(f*pi)**.5
        val-=77*bell(f-.98,.046)+13*bell(f-.05,.096)
        if tag=='coil':
            val=val*(.79+.26*cos((v-.12)*6.28))
            x=((u*5+.5)%1-.5)
            y=(v+.25)% .5-.25
            # Turns of tarred twine binding the coil
            d=(x%.999-.5)+sin(v*12)*.019
            val=wh(abs(d)<.052,31+9*sin(d*178)+27*cos(v*6.28)**2+9*noise,val)
            val=wh(abs(d-.051)<.006,156+noise*21,val)
            c=x/.18;h=y/.224
            knot=sample(B,930+c*74,935+h*93)
            val=mix(val,knot*1.14-6,sat(7-6*(c*c+h*h*.75)))
            val=white(val,abs((v+.5)%1-.5),u,.036,.66)
        else:
            val*=.98+.15*sin(2*pi*v)
            for where,width in ([(.5,.021)] if tag=='rope' else [(.288,.026),(.368,.026)] if tag=='span' else []):
                c=(u-where)/width
                # Wrap the underpass around both the crown and the sides of the knot.
                phi=2*pi*v
                bend=sin(phi-.63)
                skein=sample(B,931+c*74+6*sin(phi*2),938+88*bend)
                skein=(skein*1.23-27)*(.86+.18*sin(phi))
                val=mix(val,skein,sat(6-abs(c)*6))
        return val
    output=np.full((1024,1024),48.)
    for tag,(a,b,c,d) in boxes.items():
        if tag=="rope":continue
        xx,yy=np.meshgrid(np.arange(a-5,c+6),np.arange(b-5,d+6))
        u=clip((xx-a)/(c-a),0,1);v=clip((yy-b)/(d-b),0,1)
        noise=rnd.normal(size=u.shape)
        if tag in maps:val=paper(u,v)
        elif tag.startswith('tab'):val=pocket(u,v)
        elif tag.startswith('side'):val=35+16*cos(u*6.28)+21*bell(v-.21,.195)+6*grit(u,v)
        elif tag=='drape':val=drape(u,v)
        elif tag.startswith(('lining','gusset')):val=20+10*sin(u*18)+noise*3
        elif tag.startswith('leg'):val=leg(u,v)
        elif tag.startswith('arm'):val=arm(u,v)
        elif tag.startswith('hand'):val=hand(u,v)
        elif tag=='coat':val=coat(u,v)
        elif tag=='face':val=panel(u,v)
        elif tag=='neck':val=sample(A,344+116*sin((u-.5)*5),535+v*88)*(.38+.54*sin(v*3.14))
        elif tag=='crown':val=sample(A,244+u*150,12+v*55)
        elif tag in ('line','rope','span','coil'):val=cable(u,v,tag)
        elif tag.startswith('tie'):val=yarn(4*u,v)*(.78-.31*bell(v-.6,.25))
        elif tag.startswith('sole'):val=29+17*sin(24*u)**6+noise*6
        else:val=sample(C,clip(180+24*sin(u*6.28),155,195),184+204*v)*1.14
        output[yy,xx]=val+noise*2.3
    # The standalone asset is a 512 x 64 cut from the same rope painting,
    # with its two cut faces drawn at precisely the same phase.
    # Paint the running length once at 4x. Crop its middle two metres
    # for the tile and sample the free tail from this very same strip.
    yarn_x,yarn_y=np.meshgrid((np.arange(2560)-256)/2047,np.arange(256)/255)
    uv=wh(yarn_x<0,yarn_x*.48/.45,wh(yarn_x>1,1+(yarn_x-1)*.48/.45,ip(yarn_x,[0,.45,.55,1],[0,.48,.52,1])))
    painting=cable(uv,yarn_y,'rope')
    length=painting[:,256:2304].reshape(64,4,512,4).mean((1,3))
    a,b,c,d=boxes['line']
    xx,yy=np.meshgrid(np.arange(a-5,c+6),np.arange(b-5,d+6))
    # End on the same phase as the repeat piece.
    output[yy,xx]=sample(painting,2303-(1-clip((xx-a)/(c-a),0,1))*11*2047/71,255*clip((yy-b)/(d-b),0,1))
    length[:,0]=length[:,-1]=.5*(length[:,0]+length[:,-1])
    rgb=clip(length[...,None]*np.array([1.029,1.001,.962])+[1,0,0],3,255)
    Image.fromarray(rgb.astype('uint8')).save('tmp/rope.jpg',quality=96,subsampling=0,optimize=True)
    rgb=clip(output[...,None]*np.array([1.029,1.001,.962])+[1,0,0],3,255)
    Image.fromarray(rgb.astype('uint8')).save('tmp/paper.jpg',quality=97,subsampling=0)
