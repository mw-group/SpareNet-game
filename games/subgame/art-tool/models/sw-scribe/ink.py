from motion import *
from meshwork import bary
from pigments import wet_paper,dark_hair,cloth_edge
import numpy as np
def sat(q):return np.clip(q,0,1)
def lrp(a,b,q):return a+(b-a)*sat(q)
def sample(im,x,y):
    return im[np.clip(np.rint(y).astype(int),0,im.shape[0]-1),np.clip(np.rint(x).astype(int),0,im.shape[1]-1)]
def paint(ms,load):
    global C,F,S,WASH
    C=load('concept.png'); F=load('portrait.png');S=load('swatches.png')
    WASH=wet_paper(S)
    canvas=np.zeros((1024,1024));mask=np.zeros_like(canvas,bool)
    for m in ms:
        use={}
        P,light=glints(m)
        for k,(tri,uv,local,tag) in enumerate(zip(m.T,m.UV,m.uv,m.tag)):
            res=bary(uv-.5,1024,1024)
            if res is None:continue
            j,i,w=res
            if len(i):
                use.setdefault(tag,[]).append(np.c_[j,i,w@local,w@m.V[tri],w@m.N[tri],w@P[tri]])
        for key,blocks in use.items():
            block=np.concatenate(blocks)
            j,i=block[:,:2].astype(int).T
            value=wash(key,*block[:,2:10].T)
            value=light(key,block[:,10:],value,block[:,2],block[:,3])
            canvas[j,i]=value
            mask[j,i]=True
    print('uv coverage',mask.mean())
    for _ in range(6):
        old=mask.copy()
        for axis in (0,1):
            for step in (1,-1):
                q=(~mask)&np.roll(old,step,axis)
                canvas[q]=np.roll(canvas,step,axis)[q]
                mask[q]=True
    return np.stack([canvas*1.02,canvas,canvas*.963],axis=2)
def wash(key,u,v,x,y,z,nx,ny,nz):
    normal=np.sqrt(nx*nx+ny*ny+nz*nz)+.0001
    nx/=normal;ny/=normal;nz/=normal
    l=-.52*nx-.32*ny+.785*nz
    spec=(np.sign(l)*np.floor(abs(l)*6)/6*.26+l*.22)
    ax=abs(x)
    robe=key in ('skirts','robe','train') or key.startswith('sleeve')
    cloth=sample(WASH if robe else S,8+604*abs((2*u+.27)%2-1),10+598*(1-v))
    scarf=sample(S,639+600*abs((u*1.7)%2-1),5+(1-v)*609)
    hair=sample(S,5+614*u,635+(1-v)*610)
    dry=sample(S,5+609*(u*2%1),635+610*(v*.4))*.012
    noise=sample(F,318+(x+z*.2)%110,240+(y+.32*x)%80)-178
    if robe:
        # Dry bristles and the tooth of the paper on the darker wash.
        r=sample(S,12+593*abs((u*3.8-.26)%2-1),23+548*(1-v))
        cloth+=.63*noise+.16*(r-103)
    ink=96+spec*86
    bright=0
    if key in ('train','tie') or key.startswith('strings'):
        ink=cloth*.62+29-22*v+30*np.sin(13*u+4*v)+spec*36
        if key!='train':ink=scarf*.79+30+spec*46
        ink+=(26 if key=='train' else 62)*sat((abs(u-.5)-.43+noise*.001)/.06)+45*sat((v-.935+noise*.002)/.04)
        ink*=.68+.32*sat(v*5)
    elif key in ('face','hair','jaw','top') or key.startswith(('ear','shell')):
        p=(np.stack([x,y,z],axis=1)-base['face'][:3,3]-vec(-2,-9,-9))@base['face'][:3,:3]
        a,b,c=p.T; side=abs(a)
        head=sample(F,393+a*3.31,684-c*3.45)
        profile=sample(F,1274+b*3.65,684-c*3.4)
        if key.startswith(('ear','shell')):return sample(F,1280+b*3.6,680-c*3.4)
        hairline=lrp(profile,hair,((b+8)/42)+sat((c-141)/31))
        ink=lrp(head,hairline,(b+73)/36)
        ink=lrp(ink,hair*.65,(c-144)/25)
        ink=lrp(ink,87+32*l,(-c-16)/19)
        if key=='jaw':ink=86+27*l+noise*.51+16*(1-v)+17*sat((-b-57)/21)
        if key=='top':ink=hair
        if key!='jaw':return dark_hair(key,u,v,x,y,z,ink,hair,noise,l,S)
    elif key.startswith(('lock','bun')):
        return dark_hair(key,u,v,x,y,z,0,hair,noise,l,S)
    elif key=='throat':
        ink=lrp(131+spec*77+noise*.88,102+19*l+noise*.51,(v-.43)/.57)
        ink-=22*sat((.06-abs(abs(u-.5)-.18+.05*v))/.05)
    elif key=='cowl':
        ink=160+spec*62+(scarf-162)*1.03+noise*.7
        bright=.81
    elif key=='sash':
        ink=11+scarf*.167+spec*30+noise*.46+13*np.sin(18*v+np.sin(u*12)*2)
        ink-=16*sat((.08-abs(v-.41-.15*np.sin(u*19)))/.08)
        ink+=17*sat((.086-abs(v-.52-.15*np.sin(u*19)))/.07)
        ink*=.53+.47*sat((v-.02)/.13)
    elif key=='robe':
        ink=cloth*.59+32+spec*77-32*sat((z-806)/40)
        # back braces and wrap collar
        dist=abs(ax-(46+(z-667)*.27 if False else abs(z-758)*1.1))
        dist=np.where(y>0,dist,abs(x+(z-690)*.79-10))
        ink=lrp(ink,ink*.35,(32-dist)/11)
        ink=lrp(ink,np.where(y>0,178,97)+.65*(scarf-170)+spec*42,(21-dist)/4)
        return ink
    elif key=='skirts':
        ink=cloth*.66+35+67*spec
        fold=np.cos(12*u*pi+.9*np.sin(v*5))
        ink+=16*fold-52*sat((.94-abs(x)/36))*sat((-y-302)/100)
        ink-=35*sat((.1-abs(v-.45-.061*np.sin(u*15)))/.07)*sat((ax-122)/34)
        ink*=.62+.38*sat((z-60)/213)
        roll=(v-.224-.13*np.sin(8*u+1.63)-.06*np.sin(22*u))
        ink-=43*sat((.07-abs(roll))/.06)*sat((ax-58)/96)
        ink-=30*sat((.05-abs(roll+.15))/.032)*sat((ax-80)/55)
        ink+=33*sat((.018-abs(roll-.075))/.018)*sat((ax-85)/67)
        ink*=.69+.31*sat((v-.045)/.029)
        ink-=25*sat((.092-abs(v-.42+.095*np.sin(u*18)))/.07)*sat((ax-124)/30)
        ink*=1-.45*sat((z-480)/50)*sat((-y-124)/98)

        ink+=sat((.013-abs(v-.038))/.009)*25
        return np.maximum(ink,15+cloth*.12+noise*.32)
    elif key.startswith('sleeve'):
        ink=cloth*.6+33+spec*78-16*(1-u)
        ink=lrp(ink,ink*.44,(.057-abs(v-.413))/.014)
        ink=lrp(ink,scarf+18+spec*62,(.037-abs(v-.411))/.007)
        ink*=1-.88*sat((v-.88)/.1)
        ink-=35*sat((.064-abs(v-.26+.06*np.sin(u*9)))/.06)
        return ink
    elif key.startswith(('wrist','palm','thumb','digit')):
        ink=147+spec*112+noise*.94+10*np.sin(4*pi*u+v*6)
        if key.startswith('wrist'):
            ink*=.54+.46*sat(v*2)
            bright=.55
        if key.startswith(('digitR0','digitR1','thumbR')):
            ink=lrp(ink,13+spec*17+noise*.46,1 if '_' in key else (v-.174+noise*.004)/.081)
        if key.startswith('digit'):
            ink-=23*sat((.042-abs(v-.62))/.034)
            ink-=35*sat((.125-abs((u*2+.5)%1-.5))/.115)
        if key.startswith('palm'):
            ink-=31*sat((.12-abs(((u+.015*np.sin(v*5))*8)%1-.5))/.09)*v**2
        if key.startswith('thumbL'):ink-=12
    elif key.startswith('feet'):
        k=key[-1]
        s=1 if k=='L' else -1
        a,b,c=((np.stack([x,y,z],1)-worldpt('foot'+k))@rz(s*7)).T
        ink=(143+spec*89+noise*.5)*(.5+.5*sat((z-42)/39))
        ink=lrp(ink,137+spec*91+noise*.46,sat((85-z)/40))
        band=abs(b+139-.95*abs(a))
        ink=lrp(ink,36+23*np.sin(.39*a+.18*b)+34*spec+noise,sat((23-band)/5)*sat((z-20)/3))
        ink=lrp(ink,59+35*np.sin(161*u+v*43)+spec*31+noise,(24-z)/5)
        ink-=sat((-b-136)/18)*sat((z-19)/4)*sat((.6-np.abs(np.sin((a+9)*.162)))/.47)*87
        ink*=1-.42*sat((v-.31)*-6)
        # Bare toes beyond the braided strap.
        toes=sat((-b-152)/18)*sat((z-17)/9)
        phase=((a+12)/17)%1
        ink+=toes*(24*np.sin(phase*pi)-34*sat((abs(phase-.5)-.29)*7))
        ink=lrp(ink,183+noise*.8,toes*sat((.187-abs(phase-.48))/.083)*sat((6-abs(b+171))/4))
        ink+=(26 if key=='train' else 62)*sat((4-abs(band-12))/3)*sat((z-25)/6)
        ink=lrp(ink,26+.38*cloth+19*l,sat((.16-v)/.055))
        ink=lrp(ink,41+.26*cloth+spec*46,sat((.208-v)/.06)*sat((ax-94)/23))
    elif key=='chest':
        q=(u*4)%1
        ink=sample(S,629+620*sat((q-.5)*2),628+622*(1-v))*(.87+.19*l)
        ink*=.64+.36*sat((ax-110)/110+abs(y-100)*.0022)
    elif key.startswith(('board','chestlid','base','sole')):
        ink=sample(S,706+459*v,753+352*u)+spec*34
        if key=='boardedge':
            ink+=56*sat((v-.83)/.12)
        if key=='board':
            ink=lrp(ink,181+noise*.62,((.46-abs(v-.5))/.02)*sat((.421-abs(u-.5))/.01))
    elif key.startswith(('slip','tuck','page')):
        ink=201+spec*33+noise*.76+9*np.sin(5*v)
        if key=='page':
            for i in range(14):
                col,row=i%5,i//5
                a=u-.146-col*.144-.026*np.sin(i*5)
                b=v-.268-row*.188-.016*np.cos(i*3)
                bold=.014+.007*np.sin(i*32)
                p=sat((bold-abs(b-.026*np.sin(60*a+i*6)-a*.4))/.012)*sat((.053-abs(a))/.018)
                p+=sat((.016-abs(a-.27*b+.021*np.cos(i*2)))/.012)*sat((.062-abs(b))/.013)*(i%3>0)
                p+=sat((.009-abs(a+.014+b*.68))/.007)*sat((.049-abs(b+.023))/.018)*(i%4==0)
                ink=lrp(ink,18+noise*1.1,p)
        else:
            for i in range(3+int(key[-1])%2):
                a=u-.43-.06*np.sin(i*3+int(key[-1]))
                b=v-.23-i*.175
                ink=lrp(ink,34+noise*2,sat((.032-abs(b-.029*np.sin(24*a+i*8)-.19*a))/.03)*sat((.21-abs(a))/.09)+sat((.04-abs(a+.56*b))/.028)*sat((.077-abs(b))/.03))
    elif key.startswith(('reed','pin')):
        ink=27+38*spec+noise*.67+104*sat((.053-abs(u-.688))/.039)
        ib=key=='pin'
        ink=lrp(ink,184+65*spec+noise,(v-.62)/.19 if ib else (.52-v)/.17)
        ink=lrp(ink,14+spec*25,(v-.9)*10 if ib else (.345-v)*6)
        ink+=114*sat((.032-abs(v-.605))/.018)
    elif key=='cord':ink=147+64*spec+45*np.sin(v*122+u*6*pi)
    elif key.startswith('inkstone'):
        r=((ax-220)/32)**4+((z-258)/44)**4
        ink=16+22*spec+noise*.42+119*sat(1-abs(r-.92)*1.46)+46*sat((z-295)/13)+107*sat((5-abs(ax-202))/4)*sat((z-236)/29)
    edge=sat((abs(nx)+.47*np.maximum(0,nz)-.967+noise*.0033)*13)
    if key=='cowl':
        edge=np.maximum(edge,sat((nz-.82+.05*nx+noise*.003)*10))
    if key=='pin':
        ink+=95*sat((.12-abs(u-.06))/.08)
        bright=.52
    return lrp(ink,239+noise*.48,edge*bright*sat((dry-.14)*6))
def worldpt(n):return (base[n]@np.r_[P[n],1])[:3]
def glints(m):
    """Distance from the silhouette in the listener's stance, at millimetre scale."""
    tags=np.array(m.tag).astype(str)
    which={}
    for k in set(tags):
        if k.startswith(('sleeve','wrist')):which[k]=k[-1]
        if k in ('skirts','robe','cowl'):which[k]=k
    frame=pose('stay',0)
    P=m.posed(frame)
    outlines={}
    for part in set(which.values()):
        take=np.isin(tags,[k for k,v in which.items() if v==part])
        T=m.T[take]
        seg=np.vstack([T[:,[i,(i+1)%3]] for i in range(3)])
        lo=np.full(1500,999.);hi=-lo
        for a,b in P[seg]:
            if a[2]>b[2]:a,b=b,a
            h=np.arange(math.ceil(a[2]),math.floor(b[2])+1)
            if not len(h):continue
            x=a[0]+(b[0]-a[0])*(h-a[2])/max(.001,b[2]-a[2])
            lo[h]=np.minimum(lo[h],x);hi[h]=np.maximum(hi[h],x)
        outlines[part]=(lo,hi)
    def light(k,p,ink,u,v):
        if k not in which:return ink
        part=which[k]
        lo,hi=outlines[part]
        x,y,z=p.T
        j=z.round().astype(int)
        a=x-lo[j];b=hi[j]-x
        q=np.minimum(a,b)
        if part in ('L','R'):q=b if part=='L' else a
        sweep=np.sin(z*.052+x*.006)+.48*np.sin(z*.089+x*.013)
        salt=sample(S,14+((x*.9+z*.51)%585),657+(z*.78)%570)
        grain=sample(F,299+(x*.84+z*.27)%135,230+(z*.83)%76)-174
        width=16+4*sweep+grain*.145
        brush=sat((salt-23)/17+.52*sweep+.25)
        factor=np.where(a<b,.94,.76)
        if k.startswith('sleeve') or k in ('robe','skirts'):
            return cloth_edge(k,u,v,p,q,ink,grain,brush)
        if part in ('R','L'):
            factor*=sat((abs(x)-185)/63)*sat((z-407)/99)*.72
        return lrp(ink,239+grain*.4,sat((width-q)/6)*factor*(.12+.88*brush))
    return P,light
