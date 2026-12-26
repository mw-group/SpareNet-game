"""Greyscale atlas. The charts follow the cuts of the cloth and the turning of the metal."""
import numpy as np
from math import sin,cos,tau,floor
def pack(zones):
    for sc in np.arange(1.,.74,-.01):
        dims={k:(max(6,round(w*sc))+10,max(6,round(h*sc))+10) for k,(w,h) in zones.items()}
        for method in (0,1,2):
            free=[(0,0,1024,1024)]
            atlas={}
            for k,(w0,h0) in sorted(dims.items(),key=lambda e:-(max(e[1]) if method==1 else np.prod(e[1]))):
                options=[]
                for x,y,l,b in free:
                    for w,h,flip in [(w0,h0,False),(h0,w0,True)]:
                        a=l-x-w;c=b-y-h
                        if min(a,c)>=0:
                            options.append(((min(a,c) if method!=2 else (l-x)*(b-y),max(a,c)),(x,y,x+w,y+h),flip))
                if not options:break
                _,(x,y,l,b),flip=min(options)
                atlas[k]=(x+5,y+5,w0-10,h0-10,flip)
                cells=[]
                for i,j,r,t in free:
                    if i>=l or j>=b or r<=x or t<=y:cells.append((i,j,r,t));continue
                    if i<x:cells.append((i,j,x,t))
                    if j<y:cells.append((i,j,r,y))
                    if l<r:cells.append((l,j,r,t))
                    if b<t:cells.append((i,b,r,t))
                free=[(i,j,r,t) for i,j,r,t in set(cells) if min(r-i,t-j)>=16 and not any(a<=i and c<=j and d>=r and e>=t and (a,c,d,e)!=(i,j,r,t) for a,c,d,e in cells)]
            if len(atlas)==len(zones):
                print('packed',len(zones),'charts, area %',sum(w*h for x,y,w,h,f in atlas.values())/10485.76)
                return atlas
    raise ValueError('Could not pack atlas')
def uvs(a,k,uv):
    x,y,w,h,flip=a[k]
    q=np.array(uv)*[w,h]
    return ((q[...,::-1] if flip else q)+[x,y])/1024
def clip(x):return np.clip(x,0.,1.)
def sm(x):
    q=clip(x);return q*q*(3-2*q)
def blend(a,b,t):return a+(b-a)*clip(t)
def sample(pic,x,y):
    Y,X=pic.shape
    x=np.clip(x,0,X-1.001);y=np.clip(y,0,Y-1.001)
    i=x.astype(int);j=y.astype(int)
    return blend(blend(pic[j,i],pic[j,i+1],x-i),blend(pic[j+1,i],pic[j+1,i+1],x-i),y-j)
noise=np.random.default_rng(36).random((512,512))*2-1
def n(x,y):
    return sample(noise,x%510,y%510)
def warp(x,y):
    return .48*n(x*8,y*7)+.32*n(x*25,y*27)+.18*n(x*89,y*74)+.11*n(x*230,y*190)
def stripe(x,w,r):return sm((w+r*.5-abs(x))/r)
def interp(x,K):
    return np.interp(x,np.arange(len(K))/(len(K)-1),K)
def paint(a,mesh,photos):
    im=np.full((1024,1024),39.)
    wool,face,concept=photos
    def color(k,u,v):
        i=sum(map(ord,k))*.59
        q=u+i;r=v+.094*i
        S=warp(q,r);A=warp(2*q,r*.59);T=n(q*143,r*37);J=n(q*73,r*123);G=n(q*392,r*212)
        dry=8*S+6*T+3*G+3*J
        # light is tufted at the edges and cut away in long, irregular dry slivers
        def rim(d,w,t,b=0):
            br=warp(t*1.3+i,10*d)+.4*G+.15*J
            return sm((1-abs(d)/w+br*.51)*3.2)*sm((n(t*15+i,d*3)+.37*br+.44+b)*2.7)
        if k in ('chest','skirt','neck','lining'):
            t=(u-.5)*tau
            rad=np.sin(t);side=abs(rad);l=np.cos(t)
            if k=='neck':
                return 26+dry+sm((v-.5)*3)*35+stripe(v,.09,.04)*106
            if k=='lining':return 13+dry*.6+v*8
            folds=sample(wool,427+395*(.5-.49*np.cos(q*24+v*1.7)),44+1060*v)
            c=sample(wool,430+390*((2*u+.051+S*.024)%1),12+1234*v)
            if k=='chest':
                a=sample(wool,218-rad*251+3*S,np.interp(v,[0,.07,.49,.95,1],[12,113,494,998,1053]))
                c=blend(.44*folds+.55*c,a,sm((.87-side)*7)*sm(l*6))
                c=blend(c,28+dry+15*side,sm((.12-v)*18))
                c*=.90+.23*rad+.2*side-.37*sm((-l-.4)*3)
                c+=7*sm((.46-v)*5)
                c+=sm((a-74)*.051)*34*sm((.8-side)*12)*sm(l*8)
                c+=12*stripe(v-.026,.011,.008)
                e=rim(v,.022,u,.14)+rim(v-.143,.017,u,-.2)*sm((-l+.2)*2)
                e+=rim(abs(u-.5)-.224,.007,v,-.15)*sm((v-.46)*9)*sm((.87-v)*10)*.55
                c=blend(c,32+dry+7*rad,sm((v-.98)*50))
                return blend(c+dry*.44,224+dry,e)
            c=blend(c,folds,(1-v)*.37)*1.04+dry*.4
            c+=10*rad+5*side
            c*=.83+.23*sm(v*3)+.13*np.cos(t*7+v*.65+S*.34)
            c*=1-.53*stripe(u-.5-v*.006,.005,.006)
            c+=14*stripe(u-.508-v*.006,.003,.007)
            c+=sm((v-.84+.1*S+.11*A+.035*T)*12)*21
            e=rim(abs(u-.5)-.228,.007,v,-.19)*(.73+.09*rad)*sm((.52-v)*8)
            e+=rim(1-v,.02,u,-.24)*.74
            c=blend(c,32+dry+7*rad,sm((.073-v)*14))
            return blend(c,234+dry,e)
        if k.startswith('sleeve'):
            h=tau*(u-.5);s=1 if k[-1]=='R' else -1
            a=sample(wool,856+365*((u*1.6+.33)%1),9+1225*v)
            b=sample(wool,860+363*(.5+.49*np.sin(h-1.3)),4+1229*v)
            c=blend(b,a,.37)+dry*.6
            c*=.88+.22*np.cos(h)+.07*s
            c*=.78+.28*sm(v*4)+.16*np.cos(5*h-v*9+.9*A)
            c+=sm((v-.72+.073*A)*4)*33
            c+=stripe(v-.899-.008*S,.009,.007)*-39+stripe(v-.881,.005,.005)*-24
            e=rim(u-.592-.022*np.sin(8*v),.03,v,-.10)*(.94-.17*np.cos(24*v))*sm((abs(v-.42)-.08)*16)*sm((v-.05)*17)*sm((.95-v)*12)
            e+=rim(v-.045,.017,u,.01)*sm((.34-abs(u-.47))*11)
            e+=rim(1-v,.021,u,-.25)
            e+=rim(u-.623,.031,v,-.11)*sm((v-.69)*19)*sm((.92-v)*27)
            return blend(c,222+dry,e)
        if k.startswith('hose'):
            t=(u-.5)*tau
            c=sample(wool,430+389*(.5+.49*np.sin(1.6*t+v*2)),48+808*v)
            c=(c*.81+dry*.64+9+8*np.sin(t))* (.54+.48*sm((v-.35)*5))
            fold=v-.022*np.cos(t*2)-.012*S
            c+=18*stripe(fold-.45,.01,.019)-14*stripe(fold-.477,.017,.019)
            e=rim(u-.695-.021*np.sin(13*v),.048,v,-.16)*sm((v-.36)*15)*(.26+.74*sm((abs(v-.663)-.034)*26))
            return blend(c,228+dry,e)
        if k.startswith('shoe'):
            t=(u-.5)*tau
            c=44+dry+20*np.cos(t)+13*np.sin(t)+14*A
            c+=15*np.cos(38*v-np.cos(t)*6+S)*sm((.71-v)*12)
            c+=23*stripe(v-.825,.021,.016)
            c*=1-.67*sm((v-.85)*27)
            return blend(c+9,218+dry,rim(v-.48,.07,u,-.12)*sm((np.sin(t)+.34)*4))
        if k=='face':
            # Warp the two portraits to the actual facial planes
            x,y,z=project(mesh,k,u,v)
            h=(2.50-z)/.00049+18
            xx=359-x/.00049;yy=1030+(.717-y)/.00049
            front=sample(face,xx,h)
            side=sample(face,np.clip(yy,886,1354),h)
            c=blend(front,side,sm((abs(u-.5)-.147)/.099))
            hair=sample(face,1136+278*(.5-.49*np.cos(15*(u-.5)))+S*18,216+164*np.sin(v*4-1.12)+A*14)
            c=blend(c,hair,sm((abs(u-.5)-.293)*15)*sm((v-.12)*11)*sm((.8-v)*8))
            c=blend(c,47+dry+15*A,sm((abs(u-.5)-.293)*15)*sm((v-.57)*7))
            whisk=sample(face,np.clip(xx,246,481),np.minimum(689,530+(h-518)*.92))
            whisk=blend(whisk,sample(face,348-126*np.sin((u-.5)*9.8),np.minimum(690,547+(h-546)*.9)),sm((abs(u-.5)-.153)*13))
            c=blend(c,whisk,sm((h-543)*.039)*sm((.56-abs(u-.5))*18))
            c=blend(c,71+dry,sm((h-686)*.053))
            c=blend(c,219+dry,sm((.069-v)*13))
            c+=29*stripe(v-.52,.021,.015)*stripe(abs(u-.5)-.083,.017,.022)
            c=blend(c,22+dry*.44,sm((abs(u-.5)-.13)*140)*sm((.245-abs(u-.5))*90)*stripe(v-.554+(.5-abs(u-.5))*.076,.012,.009))
            return blend(c+dry*.31,246,rim(abs(u-.5)-.226,.012,v,-.035)*sm((.49-v)*9))
        if k in ('bridge','bill'):
            h=(346+v*56 if k=='bridge' else 402+107*v)
            return sample(face,359+(u-.5)*87,h)+dry*.43
        if k=='nose':
            c=sample(face,359+(u-.5)*(78-46*v),512+v*417)
            return blend(c,83+dry,sm((abs(u-.5)-.16)*5)) +dry*.41
        if k=='pate':return 228+dry
        if k.startswith('bow'):return 12+dry*.61
        if k.startswith('specs'):
            return 13+dry*.45+stripe(u,.14,.084)*sm((np.sin(v*tau)+.35)*3)*185+stripe(v-.78,.035,.027)*68
        if k in ('palm','digits0','digits1','thumb','thumbtip') or k.startswith('nail'):
            c=137+17*A+dry+39*np.cos(tau*u+.64)
            c+=14*np.cos(tau*u*5+v*3+A)
            if k=='palm':
                c*=.48+sm(v*3)*.52
                c+=24*sm((v-.43)*6)*np.sin(53*u+v*2+S)
                c+=23*stripe(v-.746-.036*np.cos(51*u),.046,.05)-26*stripe(v-.893+.026*A,.021,.014)
                c+=19*stripe(u-.63,.084,.05)*sm((v-.5)*5)
            if k=='digits1':
                c=128+dry*1.3+22*np.cos(6.28*u+2.7)
                c*=.85+.12*np.sin(v*6)
                l=u-.02*np.sin(6*v)+.005*T
                for h in (.057,.245,.534,.702):
                    c-=76*stripe(l-h,.015,.018)
                    c+=27*stripe(l-h-.038,.021,.02)
                c+=28*stripe(v-.449+.031*S,.063,.04)-33*stripe(v-.552+.032*S,.024,.026)
                c-=27*stripe(v-.79+.032*S,.02,.02)
            if k=='digits0':
                c+=19*np.sin(5*u+3.61)+16*A
                c-=36*stripe(v-.46+.03*S,.024,.015)+27*stripe(v-.74+.016*T,.013,.035)
                c+=22*stripe(v-.402+.026*S,.039,.028)
                c+=48*stripe(u-.201,.131,.032)*stripe(v-.842,.106,.08)
            if k=='thumb':c+=13*np.cos(16*v+u+S)
            return blend(c,218+dry,rim(u-.769,.043,v,-.08))
        if k=='hook':
            c=15+10*np.cos(tau*u+v*2)+dry*.66
            a=u+.019*S
            c+=stripe(a-.364,.069,.042)*(76+dry*2)+stripe(a-.819,.03,.039)*88
            c=blend(c,243+dry,rim(a-.39,.042,v,.28)+rim(a-.77,.037,v,.2))
            c+=stripe(v-.094,.016,.015)*(97+dry*2)
            return c
        if k.startswith('scale') or k=='tray':
            pan=k!='tray'
            g=1-2*abs(u-.5);w=v if pan else 1-v
            edge=.516 if pan else .507
            top=sm((w-edge)*94)
            # Hammered metal. Black undercuts, quiet blossoming washes inside.
            patina=sample(concept,1314+np.sin(u*tau)*41+S*3,330+21*np.cos(w*6+i)+A*5)
            c=18+39*np.sin(w*np.pi)+18*top+dry*1.33+patina*.35
            c+=-29*sm((w-.61)*6)+6*A+12*np.sin(24*u+i)+10*n(q*25,v*2)
            c*=.61+.42*sm(g*1.2) if pan else 1
            c-=24*stripe(w-.393,.016,.019)+17*stripe(w-.589,.021,.027)
            c+=52*stripe(w-.435,.012,.012)
            c=blend(c,177+52*np.sin(q*26)+dry*1.7,stripe(w-edge+.011*S,.051,.021))
            c=blend(c,247+dry*.5,rim(w-edge+.012,.032,u,.38))
            return c
        if k.startswith(('panwell','traytop','panfoot','traybtm')):
            d=np.sqrt((u-.5)**2+(v-.5)**2)
            return (50 if 'well' in k else 22 if 'top' not in k else 91)+dry+12*A+6*np.cos(27*d+S)+14*stripe(d-.385,.02,.01)
        if k=='wood':
            d=u+.013*S
            c=interp(u,[217,233,196,159,82,58,123,149,217])+dry*1.65+23*n(84*q+S,12*r)+9*A+9*J
            c-=24*stripe((u+.004*S+.013*np.sin(15*v))% .116-.044,.002,.004)
            ticks=((v-.045)*28)%1
            notch=stripe(ticks-.5+.14*S,.066,.062)*sm((.273+.03*S+.064*np.cos(v*58)-np.minimum(d,1-d))*52)
            c=blend(c,25+dry,notch)
            band=(v<.047)|(v>.949)|(abs(v-.45)<.025)
            c=blend(c,44+dry*1.45+78*stripe((u+.009*S)% .25-.066,.018,.016),band)
            c+=109*stripe(abs(v-.45)-.018,.002,.002)
            return blend(c,241+dry,rim(u-.13,.036,v,.22))
        if k.startswith('chain'):
            return 36+dry+np.sin(32*tau*v+u*6)*24+81*stripe(u-.5,.153,.1)+65*stripe((v*16)%1-.5,.084,.075)
        if k.startswith('lead'):
            c=43+dry+9*A+14*np.cos(u*tau)+27*np.cos(11*u+v*.9)+12*n(q*19,v*7)
            c+=37*stripe(v-.34,.04,.02)+26*stripe(v-.847,.073,.014)
            c+=102*stripe(v-.826,.014,.01)+91*stripe(v-.221,.012,.014)
            return blend(c,209+dry,rim(u-.912,.02,v,-.13)+rim(v-.85,.017,u,.02))
        if k.startswith('end'):
            return 55+dry+40*stripe(np.hypot(u-.5,v-.5)-.35,.042,.036)
        return 31+dry
    for k,(x,y,w,h,flip) in a.items():
        v,u=np.mgrid[-5:h+5,-5:w+5]
        C=color(k,clip((u+.5)/w),clip((v+.5)/h))
        if flip:C=C.T
        im[y-5:y-5+C.shape[0],x-5:x-5+C.shape[1]]=C
    return np.clip(im,6,251).astype(np.uint8)
def project(mesh,key,u,v):
    q=np.zeros(u.shape+(3,))
    P=np.array(mesh.verts)
    for ids,k,t in mesh.faces:
        if k!=key:continue
        a,b,c,d=np.array(t)
        m=(u>=a[0])&(u<=b[0])&(v>=a[1])&(v<=c[1])
        y=((v[m]-a[1])/(c[1]-a[1]))[:,None];x=((u[m]-a[0])/(b[0]-a[0]))[:,None]
        p,r,s,t=P[ids]
        q[m]=blend(blend(p,r,x),blend(t,s,x),y)
    return q.transpose(2,0,1)
