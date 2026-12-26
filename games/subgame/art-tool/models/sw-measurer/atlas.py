import numpy as np
# Layout origin top left. Coordinates describe the sampling centres, with nine clear texels.
boxes={'face':(5,5,468,291),'coat':(479,5,1018,291),'neck':(5,302,200,361),'crown':(211,302,274,361),
      'span':(285,302,462,361),'coil':(5,790,1018,934),'rope':(5,945,719,1018),'line':(730,945,1018,1018)}
for i,s in enumerate('RL'):
    x=5+i*253
    boxes['leg'+s]=(x,372,x+242,779)
    x=511+i*259
    boxes['arm'+s]=(x,372,x+248,655)
    boxes['hand'+s]=(x,666,x+172,779)
    boxes['thumb'+s]=(x+183,666,x+248,735)
    boxes['tip'+s]=(x+183,746,x+218,779)
    boxes['nail'+s]=(x+229,746,x+248,779)
    x=749+i*140
    boxes['tie'+s]=(x,302,x+129,361)
    x=473+i*138
    boxes['sole'+s]=(x,302,x+127,361)
def uvmap(tag,uv):
    a,b,c,d=boxes[tag]
    u,v=np.array(uv).T
    if tag in ['coil','span','rope','line','tieL','tieR']:u,v=v,u
    if tag=='rope':u=np.interp(u,[0,.48,.52,1],[0,.45,.55,1])
    return np.stack([a+(c-a)*u,b+(d-b)*v],axis=-1)
if __name__=='__main__':
    from PIL import Image
    from numpy import sin,cos,abs,pi,interp as ip,clip,where as wh,exp
    rnd=np.random.default_rng(544)
    def read(path):
        return np.array(Image.open(path+'.png').convert('L'),float)
    A,B,C=read('paint'),read('cloth'),read('detail')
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
        front=sample(A,344+np.sign(s)*ip(k,[0,1,2,3,4,5,6,8],[0,41,91,147,184,214,244,263])-v*1.1,clip(v*560,4,558))
        y=ip(v*560,[0,127,257,336,418,500,560],[9,123,248,314,383,469,522])
        x=ip(k,[0,1,2,3,4,5,6,7,8],[688,698,736,785,880,982,1109,1171,1186])
        side=sample(A,x+sin(v*6)*8,y-clip(k-5,0,3)*sat((v-.46)*2)*32)
        val=mix(front,side,sat((k-3.36)*1.16))
        val=mix(val,sample(A,1072+42*sin(k*4+v*2),132+v*269),sat((k-6.2)*.89))
        val=mix(val,61+grit(u,v)*5,sat((v-.917)*18))
        val=wh(v<.12,mix(val,60+grit(u,v)*12,sat((.12-v)*7)),val)
        val=val*1.13-11
        val=white(val,abs(k-5.98-.22*sin(v*6.1))*.05,v,.014,.57)
        val=white(val,v+.022*sin(27*u),u,.052,.66)
        val=white(val,abs(k-4.82+v*3),v,.22,.73*sat((.36-v)*9))
        val=white(val,abs(k-3.911+v*1.22),v,.119,.54*sat((v-.59)*7)*sat((.904-v)*18))
        val=wh((v<.046)&(k<3),val*.61,val)
        return val
    def coat(u,v):
        k=abs(u-.5)
        x=clip(336+(u-.5)*1330,33,598)
        y=ip(v,[0,.107,.27,.51,.735,1],[635,703,813,1003,1180,1251])
        front=sample(A,x,y)
        front=wh(v>.791,sample(A,clip(935+(u-.5)*1340,741,1161),664+437*(v-.79)),front)
        back=sample(A,clip(945+(k-.5)*np.sign(u-.5)*1020,690,1186),659+500*v)
        back=wh(v<.4,sample(A,842+(k-.5)*475,1045+392*v),back)
        back=wh(abs(v-.39-.045*sin(u*17))<.009,165+noise*17,back)
        val=mix(front,back,sat((k-.176)/.081))*(1-.46*bell(k-.232,.045))
        val=wh((v<.062)&(k>.063),50+noise*6,val)
        val=white(val,abs(k-.246+.022*sin(15*v)),v,.018,.67)
        val=white(val,abs(v-.192+.053*cos(15*u)),u,.021,.81*sat((k-.14)*28))
        val=white(val,abs(v-.184+.067*cos(14*u)),u,.008,.64)
        val*=1-.44*bell(v-.654,.069)*sat((k-.016)*13)
        return white(val,abs(v-.147+.04*sin(k*9)),u,.011,.63)
    def leg(u,v):
        a=abs(u-.5);s=2*a
        x=(u-.5)*500
        fabric=sample(B,clip(935+sin((u-.5)*pi*2)*115,808,1065),clip(27+((v-.3)*1917+15*sin(u*23))%589,22,614))
        fabric=(fabric-12)*.89
        p=sample(A,clip(938+np.sin((u-.08)*3.14159*2)*217,711,1160),679+clip(v/.28,0,1)*522)
        # Draw each map pocket on the side that is exposed beyond the coil.
        band=sample(C,clip(949+(u-.37+.3*(v-.14))*1835,638,1249),clip(636+(v-.014)*2255,632,1249))
        p=mix(p,band,sat((.17-abs(u-.37+.3*(v-.14)))*32)*sat((v-.003)*40))
        p=wh(u>.61,p*.64,p)
        val=wh(v<.303,p*(1.-.67*sat((v-.282)/.022)),fabric)
        val=white(val,abs(v-.278),u,.009,.59)
        val=val*(.49+.51*sat((v-.3)*52)+.51*(v<.28))
        boot=sample(B,clip(316+x*1.67,238,392),ip(v,[.607,.66,.795,.834,.889,.923,1],[639,733,986,1035,1119,1149,1194]))
        shoeY=ip(v,[.607,.664,.756,.797,.834,.889,.923,1],[697,781,914,966,1018,1084,1128,1183])
        toe=sat((v-.769)*8)
        shoeX=ip(a,[0,.1,.2,.3,.45,.5],[356,379,426,482,524,529])-(1-sat((a-.02)*2.9))*toe*337
        boot=mix(boot,sample(C,shoeX,shoeY)*.94,sat((a-.109+toe*.035)*11))
        boot=wh(v>.95,boot*(.92-.57*(cos(u*100)>.7)),boot)
        val=wh(v>=.607,boot,val)
        val*=1-.26*sat((a-.235)*6)
        val=white(val,abs(a-.256-.022*sin(8*v)),v,.014,.65)
        val=white(val,abs(u-.292-.021*sin(16*v)),v,.018,.68*sat((.705-v)*13))
        val=white(val,abs(v-.40+.042*sin(6*u)),u,.009,.45*sat((.25-abs(u-.47))*7))
        edge=abs(u-.31+.022*sin(18*v)+.006*sin(34*v))
        val=white(val,edge,v,.022,.79*sat((v-.465)*21)*sat((.936-v)*17))
        edge=abs(v-.421+.047*cos((u-.415)*13))
        val=white(val,edge,u,.012,.89*sat((.19-abs(u-.384))*16))
        val=white(val,abs(v-.863-.021*sin(19*u)),u,.006,.72*sat((.13-abs(u-.421))*17))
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
        val=white(val,abs(v-.428),u,.011,.69)
        val=white(val,abs(v-.099+.047*sin(9*u)),u,.015,.84)
        val=white(val,abs(u-.523+.082*sin(11*v)),v,.016,.76*sat((.245-v)*15))
        return white(val,abs(d-.237-.035*sin(6*v)),v,.029,.94)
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
        if tag=='rope':u=ip(u,[0,.45,.55,1],[0,.48,.52,1])
        q=v*n+.08*sin(u*26)*int(tag=='coil')
        f=q%1
        g=(u*dict(coil=72,span=11,rope=71,line=21)[tag]+np.floor(q)*.31)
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
            for where,width in ([(.5,.021)] if tag=='rope' else [(105/600,.056),(225/600,.056)] if tag=='line' else []):
                c=(u-where)/width
                val=mix(val,sample(B,930+c*64,935+cos(v*6.28)*62)*1.14-20,sat(9-abs(c)*9))
        return val
    output=np.full((1024,1024),48.)
    for tag,(a,b,c,d) in boxes.items():
        xx,yy=np.meshgrid(np.arange(a-5,c+6),np.arange(b-5,d+6))
        u=clip((xx-a)/(c-a),0,1);v=clip((yy-b)/(d-b),0,1)
        noise=rnd.normal(size=u.shape)
        if tag.startswith('leg'):val=leg(u,v)
        elif tag.startswith('arm'):val=arm(u,v)
        elif tag.startswith('hand'):val=hand(u,v)
        elif tag=='coat':val=coat(u,v)
        elif tag=='face':val=panel(u,v)
        elif tag=='neck':val=sample(A,344+116*sin((u-.5)*5),535+v*88)*(.38+.54*sin(v*3.14))
        elif tag=='crown':val=sample(A,244+u*150,12+v*55)
        elif tag in ('line','rope','span','coil'):val=cable(u,v,tag)
        elif tag.startswith('tie'):val=yarn(4*u,v)*(.95-.26*bell(v-.6,.25))
        elif tag.startswith('sole'):val=29+17*sin(24*u)**6+noise*6
        else:val=sample(C,clip(180+24*sin(u*6.28),155,195),184+204*v)*1.14
        output[yy,xx]=val+noise*2.3
    rgb=clip(output[...,None]*np.array([1.029,1.001,.962])+[1,0,0],3,255)
    Image.fromarray(rgb.astype('uint8')).save('tmp/paper.jpg',quality=97,subsampling=0)
