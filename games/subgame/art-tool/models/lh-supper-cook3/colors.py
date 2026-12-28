# Base tints, occlusion, brushed cloth and subtle reflected warmth.
def paint(key,x,y,z,nx,ny,nz,u,t):
    rng=np.random.default_rng(871)
    noise=rng.standard_normal(len(x))
    a=np.abs(x)
    lambert=np.clip(.69*nz-.48*ny-.22*nx,-1,1)
    wraplight=np.clip(.4*nz-.5*ny-.2*nx,-1,1)
    tooth=1.7*noise+.75*np.sin(x*2.15+z*.61)*np.sin(y+z*.83)
    highlight=(s(.37,1,lambert)*.11)
    def leaf(l):
        col=tint([173,192,48],l)
        col[:,2]+=7*s(.8,1.3,l)
        col[:,1]-=20*s(.95,.5,l)
        return col
    if key in ('face','nape','brow','chin'):
        # a light band across the eyes and cooler soft green towards the nape
        value=.893+.182*lambert+.135*G((z-815)/137)+.045*G((z-755)/54)
        value-=.215*s(660,549,z)+.26*s(914,990,z)+.12*G((z+(.325*y+.163*x)-995)/38)
        col=leaf(value)
        col=blend(col,[107,106,20],.26*s(-165,-38,y))
        col+=tint([16,10,1],s(-112,-220,y))
        # bilateral olive temple markings
        angle=np.arctan2(a,-y)
        for b,c,r,h in [(1.16,784,28,29),(1.40,815,25,24),(1.17,853,20,16),(1.55,761,16,17),(1.91,822,29,27),(2.2,845,17,16),(2.20,785,17,22),(2.00,760,12,14)]:
            dz=z-c-x*.028
            D=np.hypot(((angle-b)*236+dz*.24)/r,dz/h)
            col=blend(col,tint([89,115,18],value+.04),s(1.08,.94,D)*.71)
        # cheeks, brow, muzzle and glaze on the corneas
        sx=473+x/1.716
        sy=687-z/1.69+5.4*s(658,594,z)*s(88,48,a)
        paintmask=s(-80,-125,y)*s(231,206,a)*s(553,590,z)*s(923,896,z)
        paintmask*=1-s(850,872,z)*s(71,46,a)
        projected=sample(sx,sy)
        # Avoid transferring the outline of the concept onto the curved head
        paintmask*=s(130,152,sy+s(150,114,a)*14)
        paintmask*=s(377,358,sy+np.maximum(0,a-64)**2*.00165)
        browmask=s(832,866,z)*s(914,896,z)*s(149,126,a)*s(56,76,a)*s(-62,-115,y)
        paintmask=np.maximum(paintmask,browmask)
        col=blend(col,[235,185,90],s(246,189,a)*s(-72,-162,y)*s(708,648,z)*s(551,608,z)*.87)
        col=blend(col,projected,paintmask)
        col=blend(col,[154,171,33],s(187,215,a)*s(-53,-140,y)*s(731,779,z)*.31)
        col+=tint([15,20,3],s(124,213,y)*G((z-757)/148))
        col*=1-(.2*G((x-12)/61)*G((z-899)/52)*s(-60,-118,y))[:,None]
        col+=tint([30,16,6],G((z-653)/47)*s(-92,-165,y)*(1-paintmask))
        tooth*=.69
    elif key=='vest':
        l=.97+.16*lambert-.12*G((z-471)/46)-.28*s(212,109,z)-.13*s(0,83,y)
        l-=.066*G((a-175)/48)*G((z-381)/95)
        col=leaf(l)
        front=s(-53,-132,y)
        col=blend(col,tint([247,207,98],l+.04),front*s(164,90,a)*s(145,186,z))
        # rounded apron skirt and shoulder tapes
        width=183-.215*np.maximum(0,z-238)-.009*np.maximum(0,198-z)**2
        low=133+29*(a/179)**2
        apron=np.minimum(np.minimum(np.minimum(width-a,z-low),408-z+7*(a/142)**2),-y-50)
        strap=15-np.abs(a-(110-.275*(z-391)))
        strap=np.minimum(np.minimum(strap,z-365),-y-63)
        ribbon=17-np.abs(z-296-6*(a/200)**2)
        edge=np.maximum(np.maximum(strap,apron),ribbon)
        L=.85+.17*lambert+.08*G((a-75)/93)-.22*s(235,102,z)
        L+=.054*np.cos(x*.067+.009*z)*s(239,129,z)+.047*np.sin(x*.101+z*.039)*G((z-354)/50)
        L-=.25*G((z-480)/54)+.22*s(-88,30,y)
        cloth=tint([90,165,41],L)
        cloth+=tint([22,17,6],G((edge-5)/3)-.9*G(edge/2)-.72*G((apron-14)/2))
        cloth+=tint([29,26,5],band(apron-16,1.5,.95)*s(-.36,.2,np.cos(.52*(z+a))))
        col*=1-(.27*s(-20,-4,edge))[:,None]
        cloth+=tint([23,23,5],G((edge-6)/4.7)-.72*G((edge+1)/2.3))
        col=blend(col,cloth,s(-1,2,edge))
        px=476+x/1.614
        py=537-(z-267)/1.64
        # white canvas pocket with embroidered fouled anchor, placket shadows
        alpha=s(141,117,a)*s(164,186,z)*s(359,351,z)*s(-107,-159,y)
        col=blend(col,sample(px,py),alpha)
        col*=1-(.32*G((x-92+.52*(z-430))/50)*G((z-435)/80))[:,None]
        tooth+=np.sin(x*1.84+z*1.42)*np.cos(x*1.38-z*1.91)*3
    elif key=='carapace':
        r=np.hypot(x/242,(z-285)/221)
        c=sample(1700-x*.604,489-(z-285)*.658)
        # fine bands of chestnut and amber at the lip
        col=blend(c,tint([104,51,25],.89+nz*.18),s(.844,.949,r))
        col*=1+(.081*nz-.04*nx-.12*s(139,64,z))[:,None]
        col*=1-(.29*G(x/49)*G((z-103)/34))[:,None]
    elif key=='binding':
        val=.96+.13*nz-.07*nx-.13*G((t-.96)/.044)-.47*s(.62,.33,t)+.13*G((t-.81)/.046)
        col=tint([244,173,76],val)
        col+=tint([22,19,10],G((t-.92)/.016)+.4*G((t-.60)/.02))
        col=blend(col,tint([103,48,22],.86+.18*nz),s(.94,.983,t))
        col=blend(col,tint([149,132,43],.86+.15*nz),s(.52,.35,t))
        col+=tint([9,8,5],np.sin(t*48+.6*np.cos(44*u))*s(.49,.7,t))
    elif key in ('cap','pom','pombase'):
        if key=='cap':
            ph=u*18*pi+.21*np.sin(6*pi*u)
            pleat=np.maximum(0,np.cos(ph))**7
            shade=.961+.081*nz-.028*nx-.02*ny+.045*np.cos(ph+pi-.68)-.124*pleat
            shade-=.14*G((t-.2)/.09)+.195*s(.84,1,t)
            col=tint([267,248,221],shade)
            col+=tint([1,12,21],s(.84,1,shade))
            val=.98+.19*nz-.08*nx-.09*ny+.105*G((t-.066)/.018)-.17*G((t-.118)/.013)-.18*G((t-.025)/.025)
            green=tint([94,158,33],val)
            green+=tint([37,38,12],G((t-.089)/.006)*s(-.42,.0,np.cos(110*pi*u)))
            col=blend(green,col,s(.149,.164,t))
            tooth+=2*np.cos(380*u*pi+20*t)*np.sin(256*t)
        else:
            knit=np.cos(u*36*pi+1.6*np.sin(t*36))*np.cos(t*38)
            col=tint([116,164,21],.93+.24*lambert+.10*knit-.2*s(.23,0,t))
            if key=='pombase':col=col*.73
            tooth*=2.2
    elif key in ('scarf','knot','knotface','tie','curl'):
        L=.96+.32*lambert
        if key=='scarf':
            L+=.11*G((t-.455)/.075)-.205*G((t-.57)/.054)-.16*G((t-.88)/.122)
            L+=.055*np.sin(t*27+u*18)-.105*G((t-.24)/.045)+.046*G((t-.41)/.06)
            L-=.24*G((x-30)/69)*s(-105,-158,y)
            L-=.14*s(.32,.12,t)
        if key=='knotface' or key=='knot':
            L+=.16*np.sin(.105*x-.045*z+2.4)+.08*G((x-18)/12)-.12*s(533,474,z)
            L-=.19*s(-214,-172,y)
        if key=='tie':
            L+=.18*np.sin(6*pi*u+.84*t)+.1*np.sin(2*pi*u)-.134*G(np.sin(3*pi*u+.25*t+1)/.28)-.34*s(.44,0,t)+.074*G((t-.61)/.25)
        col=tint([85,148,28] if key=='scarf' else [113,178,27],L)
        col[:,1]-=s(.95,.5,L)*15
        if key=='curl':
            stroke=u*6*pi+.57*np.sin(6*t)
            col=tint([154,175,30],.955+.22*lambert+.083*np.cos(stroke)-.13*G(np.sin(stroke*.5)/.24)-.19*s(.35,0,t))
            col+=tint([10,10,4],np.cos(stroke*4+.42*np.sin(12*t))+.5*np.cos(stroke*9))
        tooth+=1.58*np.sin(.69*x+.82*z)*np.cos(1.73*x-.62*z)
    else:
        L=.962+.275*lambert-.086*s(326,162,z)+.055*G((z-261)/69)
        if key.startswith(('arm','digit','thumb')):
            L-=.09*s(229,168,a)+.13*s(204,135,a)*s(425,485,z)
            L-=.064*G((z-194)/21)*s(-.15,-.74,nz)
            if key.startswith('arm'):L-=.19*G((z-221)/36)*G((y+93)/27)*s(318,267,a)
            if key.startswith('digit'):L+=.10*G((t-.54)/.31)-.08*G(t/.28)
            if key.startswith('thumb'):L-=.11*G(t/.32)
            col=leaf(L)
            if key.startswith('arm'):
                match=paint('vest',x,y,z,nx,ny,nz,u,t)
                col=blend(col,match,s(.19,.025,t))
                L2=.8+.12*lambert-.17*G((z-469)/54)
                strap=np.minimum(15-np.abs(a-(110-.275*(z-391))),-y-63)
                tape=tint([87,160,38],L2)
                col=blend(col,tape,s(-1,2,strap)*s(366,380,z))
                for yy,zz,r,h in [(-76,353,23,25),(-88,399,15,17),(-37,412,17,18),(-35,370,12,14),(-63,307,9,11)]:
                    d=np.sqrt(((y-yy+.19*(z-zz))/r)**2+((z-zz)/h)**2+((a-294+.51*(zz-353))/r*.71)**2)
                    col=blend(col,tint([101,137,24],L),s(1.12,.88,d)*s(197,247,a)*.84)
        else:
            L-=.27*s(55,124,z)+.16*s(67,9,a)+.2*s(23,0,z)
            if key=='tail':L+=.21*s(.18,.72,t)-.17*s(.32,0,t)
            col=leaf(L)
            if key.startswith('boot'):
                arc=(a-120)/48
                line=G((np.abs(arc)-.52-.001*(z-36))/.088)*s(-95,-147,y)*s(64,28,z)
                col+=tint([24,20,3],G((z-41)/22)*s(-98,-150,y)*(.26+.75*np.cos(tau*arc)))
                col*=1-(.34*line)[:,None]
    warm=s(77,178,col[:,0])*s(220,185,col[:,0])
    if key not in ('face','carapace','vest'):
        col+=tint([6,-3,1],warm)
        tooth+=np.sin(x*.35+y*.08)*np.sin(z*.39+x*.16)*2.1+1.3*np.cos(y*.27-z*.64)+.85*noise
    if key=='tail':
        edge=s(.28,.06,t)
        stain=s(63,21,z)
        col=blend(col,tint([105,48,23],.87+.18*nz),edge*s(49,96,z))
        col=blend(col,tint([245,163,71],.92+.12*nz),edge*s(90,52,z))
        rim=s(34,55,a)
        blendvalue=s(95,72,z)
        base=tint([231,151,64],.96+.13*nz)
        col=blend(col,base,np.maximum(rim*blendvalue,s(.31,.10,t)*s(87,56,z)))
        col=blend(col,[98,46,22],s(74,87,z)*s(35,56,a))
    if key in ('binding','tail','carapace'):
        # carry the lower edge uninterrupted around the root of the tail
        level=z-39-.0018*x*x
        rimtint=tint([238,158,65],.85+.2*G((level-14)/9)+.08*G((level-23)/3))
        rimtint=blend(rimtint,tint([109,52,26],.92+.11*nz),s(24,30,level))
        col=blend(col,rimtint,s(112,61,a)*s(102,54,level)*s(115,166,y)*s(235,206,y))
        if key=='tail':
            col=blend(col,leaf(.91+.21*nz-.14*s(226,201,y)),s(210,242,y)*s(43,23,a))
    return col+tooth[:,None]
