"""UV-space underpainting, broad directional bristles, scuffing and light.
The three original reference paintings supply the grain, the features and
the larger folds. All colours resolve to the same warm neutral ramp."""
import bpy,os
from layout import charts
import numpy as np
from numpy import sin,cos,pi,exp,abs,minimum,maximum,clip,where,interp
def gray(n):
    img=bpy.data.images.load(os.path.abspath(n+'.png'))
    w,h=img.size
    p=np.empty(w*h*4,'f');img.pixels.foreach_get(p)
    a=p.reshape(h,w,4)[::-1,:,:3].mean(2)*255
    bpy.data.images.remove(img)
    return a.copy()
def read(a,x,y):
    x=clip(x,0,a.shape[1]-1.001);y=clip(y,0,a.shape[0]-1.001)
    u=x.astype('i');v=y.astype('i');dx=x-u;dy=y-v
    return (1-dy)*((1-dx)*a[v,u]+dx*a[v,u+1])+dy*((1-dx)*a[v+1,u]+dx*a[v+1,u+1])
def lin(x):return clip(x,0,1)
def spot(x):return exp(-x*x)
def inkpaint():
    wood=gray('panels');fig=gray('portrait');con=gray('concept')
    canvas=np.zeros((1024,1024))+26
    rng=np.random.default_rng(270)
    for n,(x0,y0,w,h) in charts.items():
        sy,sx=np.mgrid[0:h*2,0:w*2]
        u=(sx+.5)/(2*w);t=(sy+.5)/(2*h)
        U=u*2*pi;T=t*2*pi
        def noise(wx,hy):
            return read(rng.normal(size=(int(h/hy)+3,int(w/wx)+3)),u*w/wx,t*h/hy)
        gritty=noise(.69,1.2)
        blot=noise(4,7)
        flick=noise(.8,12)
        ink=gritty*4+flick*4+blot*5+noise(13,18)*6
        tooth=lin(.68+.26*blot+.23*flick+.22*gritty)
        s=1 if n.endswith('L') else -1
        def dry(d,br=1):
            return lin(1.6-abs(d+br*(gritty*.12+.19*flick+.12*blot)))*tooth
        def stroke(d):return lin(1.5-abs(d+gritty*.08+blot*.09))
        def gr(a,b):return read(wood,462+231*a,18+1721*b)
        mid=gr(u,t)
        c=mid
        if n.startswith(('door','board','side','inside')):
            edge=minimum(u,1-u)
            c=mid*.96+ink*.65
            if n.startswith('board'):c=read(wood,446+439*u,t*1773)*1.02+.4*ink
            if n.startswith('side'):
                c=mid*(1.13 if s<0 else .91)+ink*.72+13*spot((u-.42)/.28)
                c-=15*spot((edge-.09)*140)
                c+=44*dry((edge-.105)*152)
            if n.startswith(('door','inside')):
                inside=n.startswith('inside')
                if not inside:
                    c=read(wood,(224 if s==1 else 0)+u*219,t*1773)*1.13-5+ink*.53
                else:
                    c=mid*.89+ink*.43
                    c*=.77+.26*lin(t*8)*lin((1-t)*8)
                d=minimum(edge*.502,minimum(t,1-t)*1.852)
                bevel=lin((d-.068)*350)*lin((.093-d)*350)
                light=where(edge*.502<minimum(t,1-t)*1.852,u>.5,t>.5)
                c+=bevel*where(light,41*tooth,-21)
                c+=dry((d-.064)*350)*where(light,12,58)
                c-=stroke((d-.09)*470)*25
                for z in (.969,1.153):
                    dx=(u if s>0 else 1-u)*.502-.110
                    dz=1.971-1.852*t-z
                    dist=np.hypot(dx,dz)
                    if inside:c+=48*dry((dist-.021)*300)-34*stroke(dist*53)
                    else:
                        c+=160*dry((dist-.012)*438)*(.34+.66*lin((dx-dz)*72+.4))
                        c=c*(1-stroke(dist*103))+5*stroke(dist*103)
                if inside:
                    dx=(u if s>0 else 1-u)*.502-.13
                    c-=29*spot(dx/.02)*spot((1.971-1.852*t-1.057)/.113)
                    for q in (.13,.82):
                        j=abs(t-q);a=(u if s<0 else 1-u)
                        c+=stroke(j*49)*lin((.058-a)*180)*(44-61*spot((a-.03)*90))
                else:
                    for q in (.128,.838):
                        b=abs(t-q);a=u if s<0 else 1-u
                        c+=lin((.055-a)*230)*(stroke(b*39)*(4+54*spot((a-.02)*110))-45*spot((b-.021)*380))
            # interrupted reflections on the cabinet frame
            if not n.startswith('inside'):
                c+=dry(u*w/2.95)*234+dry((1-u)*w/2.3)*173
                c+=dry((u*w-3.9)/.7)*68+dry((t*h-1)/1.7)*93
            else:c+=dry(u*w/2.9)*222+dry((1-u)*w/2.9)*218
            c*=.7+.3*lin(t*14)
        elif n in ('base','cornice','reveal','edgeR','edgeL','threshold','under','rimL','rimR','lining','roof','lid','returns','dark'):
            c=gr(t,u)*.94+ink*.44
            if n=='base' or n=='cornice':
                if n=='cornice':keys=[0,.18,.21,.25,.44,.5,.74,.79,.94,1];val=[95,72,19,143,67,25,42,20,37,8]
                else:keys=[0,.094,.16,.25,.73,.81,.87,1];val=[83,48,17,72,52,26,18,8]
                c=.85*(c-45)+interp(t,keys,val)
                c+=lin(.73+noise(6,.7)*.49+gritty*.3)*(130*stroke((t-.04)*28)+76*stroke((t-.27)*43))
                for j in (0,.33,.50,.83,1):c+=94*dry((u-j)*200)
            if n.startswith('edge'):c=mid+dry(u*3)*218+ink
            if n.startswith('rim'):c=gr(t,u)*.47+dry(t*17)*61+dry((1-t)*11)*20
            if n in ('dark','roof','returns','under','lining','threshold'):
                c=mid*.17+4+ink*.23
                if n=='dark':
                    c+=27*spot((t-.032)*180)*tooth
                    for p in [.14,.23,.77,.86]:
                        c+=42*stroke((np.hypot(u-p,(t-.049)*2)-.037)*178)*lin((.059-t)*300)+28*stroke((p-u)*210)*lin((t-.05)*88)*lin((.14-t)*40)
        elif n=='rebate':c=where(t<.25,9+ink*.25,gr(t,u)*.72+ink*.35+dry((t-.52)*27)*79)
        elif n.startswith('pull'):
            c=88+ink+196*dry((u-.29)*16)+86*dry((u-.52)*22)+32*spot((u-.4)*6)
        elif n.startswith('coat'):
            a=u/.64
            c=22+ink*.67+28*spot((a-.28)*6)
            for j in range(5):
                d=a-.1-j*.2+.026*sin(T*.8+j*.9)+.009*blot
                c-=17*spot(d*21);c+=26*dry((d-.065)*44)
            line=abs(a-.5)-.19+t*.5
            c+=58*dry(line*56)*lin((.42-t)*35)-22*spot((line-.044)*22)*lin((.39-t)*35)
            c+=spot((t-.195)*22)*33+dry((a-.06)*20)*48
            c+=33*dry((a-.73+.14*sin(T))*31)-12*spot((a-.60+.14*sin(T))*14)
            c=where((t<.055)|(t>.94),14+ink*.43,c)
        elif n=='face':
            # Wide front arc; sample plane landmarks, not a spherical projection
            q=abs(u-.5)
            zz=interp(t,[0,.045,.086,.17,.269,.379,.474,.556,.674,.738,.799,.85,.916,.969,1],[68,75,90,134,193,250,310,402,478,526,569,607,671,714,786])
            span=interp(t,[0,.13,.34,.55,.72,.86,.97,1],[.49,.88,1,.99,.94,.74,.54,.48])
            fx=345+(u-.5)*1050*span+9*lin((t-.55)*7)
            p=read(fig,fx,zz)
            c=p*1.09-4+ink*.16
            border=lin((q-.226)*13)+lin((q-.195)*12)*lin((t-.56)*7)
            hair=read(fig,155+abs(u-.5)*280,167+300*t+25*sin(U*4+T*2))
            c=c*(1-lin(border))+lin(border)*((hair*.79+ink*.72)*(1-.71*lin((t-.39)*1.59)) +28*spot((t-.33)*6))
            c+=dry((t-.15-.42*q)*81)*38+dry((q-.288+.025*sin(8*T))*55)*47*lin((.72-t)*5)
            c+=dry((t-.067)*36)*115
            for x,z in [(252,396),(430,387)]:c+=130*spot(np.hypot(fx-x,zz-z)/6)
            c+=lin((.258-t)*6)*maximum(0,hair*.74+56+ink-c)
        elif n=='gown':
            q=abs(u-.5);a=(u-.5)/.37
            y=lin((t-.204)/.80)
            px=963+interp(y,[0,.32,.65,1],[205,241,263,332])*a-57*y*y
            py=92+y*1051+68*lin(abs(a)*5-3.45)*(1-y)
            gown=read(fig,px,py)*1.05+ink*.23
            folds=(84+23*cos(61*u+4*sin(6*t+u*9))+ink)*(.75+.21*cos(U+2.9))
            collar=read(fig,349+(u-.5)*(600+880*t),747+t*1630)*1.07+ink*.58
            c=where(t<.208,collar,gown)
            c-=spot((t-.198)*37)*43
            c=c*(1-lin((q-.29)*12))+folds*lin((q-.29)*12)
            c+=dry((q-.336+.009*sin(T))*71)*98+dry((t-.219-.013*cos(14*U))*103)*45
            c*=1-.49*lin((t-.88)*9)
        elif n.startswith('sock'):
            q=abs(u-.5); y=t+.012*sin(U+2*T)+.003*gritty
            r=(y*9.73+(.33 if s>0 else -.086))%1
            shade=.68+.27*cos(U+pi-.49*s)+.055*sin(6*U+t*3)
            c=(where(r<.49,187,87)+ink*1.12-22*spot((r-.54)*12)+14*sin(U*18))*shade
            c*=lin(.05+(t-.092)*5.7)
            # two coarse linen patches, uneven darning following the warp
            for x1,y1 in [(.58,.46 if s==1 else .58),(.275,.57 if s>0 else .37)]:
                a=(u-x1)*6.5;b=(t-y1+.12*s*(u-x1))*13
                d=maximum(abs(a),abs(b))
                c=where(d<.46,(129+ink+13*cos(42*a)+9*sin(41*b))*shade,c)
                c+=where(d<.70,where(abs(a)>abs(b),spot(sin(16*b)*2.2),spot(sin(18*a+.3)*2.2))*spot((d-.48)*6)*118,0)
            leather=37+ink+18*spot((q-.09)*9)+15*cos(U*3+T*4)
            leather+=54*spot((t-.874)*20)*spot(q*5)*tooth+70*dry((y-.81-.018*cos(2*U))*103)+64*dry((t-.939)*174)
            leather-=25*spot((t-.83-.016*cos(2*U))*114)
            leather+=where(t>.947,-20+12*sin(U*27),0)
            leather+=54*dry((t-.767)*167)+42*dry((q-.24)*37)
            leather-=16*spot((t-.853)*37)+18*lin((t-.94)*90)
            leather+=44*spot((t-.818-.016*cos(U*2))*114)*lin(cos(U*26)*3)
            c=where(t<.724,c-.6*c*lin((t-.683)*28),leather)
            c+=dry((q-.243-.007*sin(T*4))*26)*where(t>.749,48,where(t>.23,205,75))+dry((t-.892)*92)*spot(q*5)*144
        elif n.startswith('sole'):
            c=32+ink*.5+10*cos(19*T)
        elif n.startswith('arm'):
            # Cut linen sleeves, cuffs bleached at the fold
            a=u+.02*sin(T*2+u*6);p=t+.012*sin(U*3+T)
            light=.83+.177*cos(U+2.66)
            linen=read(fig,201+230*u,943+185*lin(t*2.3))
            c=(linen*.85+46+ink-19*sin(a*44))*light
            c-=61*spot((p-.313)*43)+70*spot((t-.439)*46)
            c+=52*dry((p-.365)*80)
            c=where(t>.429,(192+ink+14*sin(3*U+T)+8*cos(U*5+3*t))*light-37*spot((t-.56)*28)-19*spot((t-.939+.01*sin(U))*70),c)
            c+=163*dry((a-.238)*16)+155*dry((a-.69)*17)+112*dry((t-.10-.041*sin(U))*73)
            c+=spot((t-.16)*6)*(11*sin(9*U+1.3*T)+7*cos(13*U+8*t))
            c=c*(.8+.2*lin(t*25))
        elif n.startswith('palm'):
            c=(172+ink+28*sin(2*U+.5)+14*sin(U*6+t))*1.02+dry((u-.476)*24)*93
            c+=17*sin(8*U+.4*T)*spot((t-.73)*4)-29*spot((t-.41-.08*cos(U*3))*21)
        else:
            c=189+ink*.65+26*sin(U+1.7)-30*spot((t-.55)*23)-22*spot((t-.247)*17)+34*dry((u-.71)*8)
            c+=48*spot((t-.77)*8)*tooth-32*spot((t-.48)*41)+30*dry((u-.2)*19)
        # Extend chart colours under mip footprints.
        a=c.reshape(h,2,w,2).mean((1,3))
        canvas[y0-5:y0+h+5,x0-5:x0+w+5]=np.pad(a,5,mode='edge')
    q=clip(canvas,7,249)
    rgb=np.stack([q*1.018+1,q,q*.96,255+q*0],2)
    img=bpy.data.images.new('Winter linen',width=1024,height=1024,alpha=False)
    img.pixels.foreach_set((clip(rgb[::-1]/255,0,1)).astype('f').ravel())
    img.filepath_raw=os.path.abspath('tmp/ink.jpg');img.file_format='JPEG'
    img.save(quality=98)
    bpy.data.images.remove(img)
def material():
    if not os.path.isfile('tmp/ink.jpg') or os.path.getmtime('tmp/ink.jpg')<max(os.path.getmtime(n) for n in ['ink.py','layout.py','portrait.png','panels.png']):inkpaint()
    mat=bpy.data.materials.new('Linen & walnut')
    mat.use_nodes=True
    nodes=mat.node_tree.nodes
    tx=nodes.new('ShaderNodeTexImage')
    tx.image=bpy.data.images.load(os.path.abspath('tmp/ink.jpg'))
    nodes.active=tx
    mat.node_tree.links.new(tx.outputs['Color'],nodes.get('Principled BSDF').inputs['Base Color'])
    return mat
