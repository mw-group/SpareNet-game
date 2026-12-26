"""Albedo bake in the skin's section coordinates. All intensities are sRGB grey."""
from forms import *
def sat(x):return np.clip(x,0,1)
def sm(x):x=sat(x);return x*x*(3-2*x)
def G(x):return np.exp(-x*x)
def interp(x,a,b):return np.interp(x,a,b)
def sample(im,x,y):
    x=np.clip(x,0,im.shape[1]-1.01);y=np.clip(y,0,im.shape[0]-1.01)
    i=x.astype(int);j=y.astype(int);a=x-i;b=y-j
    return mix(mix(im[j,i],im[j,i+1],a),mix(im[j+1,i],im[j+1,i+1],a),b)
def fract(x):return x-np.floor(x)
def tile(x):return 1-abs(2*fract(x*.5)-1)
def bake(pigment,concept):
    rng=np.random.default_rng(667)
    pattern=rng.normal(size=(512,512))
    def noise(x,y):
        return sample(pattern,x%510,y%510)
    def pigment_cloth(u,v,b):
        return sample(pigment,(630 if b else 4)+617*tile(u),633+614*tile(v))
    def ink(key,u,v,b):
        sign=1 if key.endswith('L') else -1
        x=u*6;y=v*8
        jitter=noise(8*x,3*y)*.006+noise(28*x,11*y)*.004
        fiber=noise(8*x-y,3*y)*5.4+noise(28*x,13*y)*6
        drag=noise(x*3-v*3,y*1.5)*9
        def rim(value,dist,gate,width=1):
            # A stroke thins at its broken ends. All distances are normal
            # to the specified top or outside ridge in metres.
            br=sm(.84+noise(2.5*x+1,3.45*y)*.82+noise(x*13,y*8)*.39)
            weight=sm((.014*width+.31*jitter-abs(dist))/.0045)*gate
            return mix(value,244+fiber*.35,weight*br)
        # coat sheets with diagonal grain and a patched back
        if key=='coat':
            back=u<.5
            U=np.where(back,2*u,2-2*u)
            Vv=1.006*v+.018*np.cos(9*U)
            val=pigment_cloth(U,Vv,b)
            val=np.where(back,val, .70*val+.3*pigment_cloth(U,.8*v,b))
            shade=sm((v-.02)*4)*.88+.12
            seam=abs(U-.461-.08*np.sin(v*5)-jitter)
            val*=1-(~back)*(.66*G(seam/.023)+.17*G(seam/.062))
            val*=.74+.26*np.sin(U*pi)+.10*np.cos(U*2*pi*3+v)
            val*=1-.29*G((v-.63)/.15)
            val*=1-.64*(1-shade)
            val+=drag*.7+fiber*.6
            val=val*(1-.47*sm((abs(U-.5)-.31)*6)*sm((.76-v)*6))
            val*=1-.4*sm((v-.951)*63)
            val=rim(val,(v-.089)*1.61,sm((abs(U-.5)-.21)*12)*sm((.419-abs(U-.5))*14))
            val=rim(val,(u-.417)*1.7,sm((v-.75)*15)*sm((.89-v)*32),.82)
        elif key.startswith('head'):
            h=abs(u-.5)*16
            # Sculpted cheek planes carry a compensated frontal projection.
            ty=interp(v,([0,.12,.232,.35,.444,.56,.67,.79,.9,1] if b else [0,.13,.256,.361,.451,.577,.69,.806,.91,1]),
                    ([-95,-56,35,135,202,300,371,434,479,582] if b else [-155,-77,52,114,171,361,432,493,581,611]))
            aw=interp(v,[0,.35,.45,.56,.68,.8,.905,1],[1,1,1,.91,.80,.74,.49,.54] if b else [1,1,1,.89,.8,.64,.36,.4])
            tx=(965 if b else 328)+np.sign(u-.5)*interp(h,[0,1,2,3,4],[0,48,114,162,225] if b else [0,55,139,189,275])*aw
            face=sample(pigment,tx,ty)
            if b:
                # Crown, temple locks and pale swept streaks on both sides
                hair=sample(pigment,650+tile((u-.25)*4+.22*np.sin(6*v+2*u))*119,11+456*v)
                hair=hair*.54+10+14*np.sin(u*115+v*3.4+1.7*np.sin(v*5+u))+drag*.54
                hair+=81*G((h-4-.36*np.sin(v*9))/.62)*sm((.81-v)*6)
                face*=.975+.05*np.cos(u*pi*5)
                cut=sm((3.74-h)*2.1)*sm((v-.16)*16)
                cut*=sm((.952-.093*sm((h-2)*1.4)-v)*22)
                val=mix(hair,face,cut)
                val-=22*G((v-.89)/.09)*sm(h-3.2)
            else:
                hood=sample(concept,184+111*tile(u*3+.2*v),115+73*tile(1.27*v))
                hood=hood*.8+drag*.8+fiber*.58
                # mouth of the hood
                edge=.258+.024*np.minimum(4,h)+.011*np.sin(u*65)+jitter
                border=sm((v-edge)*63)*sm((4.01-h)*2.6)
                val=mix(hood,face*sm((3.91-h)*1.67),border)
                val+=33*G((v-edge+.015)/.014)*sm((4.08-h)*3)
                val*=1-.46*G((h-4.22)/.47)*sm((v-.4)*6)
            val*=1-.34*sm((v-.896)*11)
            val=mix(43+fiber*.5 if not b else 32+fiber*.5,val,sm((v-.028)*10))
            val=rim(val,(v-.069)*.65,sm((h-2.05)*1.1)*sm((7.9-h)*1.8)*.79,.68)
            val=rim(val,(h-5.18)*.072,sm((v-.196)*21)*sm((.37-v)*15)*.82,.88)
            if not b:val=rim(val,(v-.255)*.56,sm((3.26-h)*4)*.70,.70)
        elif key.startswith('leg'):
            # start inside thigh, negative Y at quarter turn
            a=u*2*pi
            out=-np.cos(a)
            drape=pigment_cloth(np.where(u<.5,.01+1.23*u,1.25-1.23*u),.33+1.79*v,b)
            shade=.72+.19*out+.09*np.sin(a*2.3+v*5)+.14*np.sin(a*5+v*11)*np.sin(v*4)
            val=drape*shade+drag+fiber*.56
            if (sign>0 and not b) or (sign<0 and b):
                patch=sample(pigment,482+1210*(u-.41),1053+1270*(v-.172)) if not b else sample(pigment,1133+1227*(u-.67),939+1170*(v-.201))
                d=np.maximum(abs(u-(.41 if not b else .67))/.094,abs(v-(.172 if not b else .201))/.106)
                val=mix(val,patch*(1.19 if not b else .88),sm((1.02-d)*4.3))
            val*=.58+.42*sm(v*8)
            fold=.334+jitter+.017*np.sin(19*u+2)
            val=mix(val,12+fiber*.6,sm((v-fold)*59))
            pants=51+19*out+11*np.cos(3*a-16*v)+fiber+drag
            pants+=30*G((v-.515-.043*np.cos(a))/.043)-29*G((v-.55-.036*np.sin(a))/.017)
            pants+=21*G((v-.636+.031*np.sin(a))/.024)-27*G((v-.682-.021*np.cos(a*2))/.016)
            if b:pants+=28
            val=mix(val,pants*sm((v-.357)*16),sm((v-.351)*57))
            # bare feet, tightly wound old strips of cloth on the other
            skin=148+28*out+fiber+drag+18*np.sin(a*2)-29*G((v-.83)/.024)
            skin*=.48+.48*sm((v-.691)*14)
            skin-=50*sm((v-.935)*14)
            if b:
                band=fract(v*26+np.cos(a+.8)*.34+np.sin(a*2+v*31)*.22+jitter*3)
                skin+=6+37*band-74*G((band-.09)/.118)
                skin-=21*G((v-.872+.047*np.sin(a))/.013)
            else:
                foot=u-.249
                toes=(foot+.16)*15.62
                painted=sample(concept,163+np.clip(foot*280,-39,41),925+np.clip((v-.788)*430,0,85))
                skin=mix(skin,painted,sm((.157-abs(foot))*31)*sm((v-.895)*22)*.73)
                skin-=sm((.155-abs(foot))*55)*sm((v-.929-jitter*.76)*25)*(52*G((fract(toes)-.5)/.091)+19*G((fract(toes)-.5)/.25))
                skin-=52*G((v-.958+.019*np.sin(foot*13))/.008)*sm((.153-abs(foot))*49)
                skin+=34*G((v-.946-.01*np.cos(foot*18))/.018)*sm((.163-abs(foot))*40)
            val=mix(val,skin,sm((v-.694+jitter)*89))
            val=rim(val,(u-.494)*1.03,sm((v-.103)*16)*sm((.307-v)*18))
            val=rim(val,(u-.492)*.65,sm((v-.592)*34)*sm((.669-v)*37)*.69,.91)
            val=rim(val,(v-.322)*1.25,sm((u-.323)*18)*sm((.522-u)*15)*.83,.69)
        elif key.startswith('arm'):
            # contour seam at inner rear. shoulder, elbow bulge and broken cuffs
            a=2*pi*(u-.375)
            out=np.cos(a)
            val=pigment_cloth(.051+u*.88,.034+.686*v,b)
            val*=.68+.23*out+.19*sm((.3-v)*6)+.11*np.sin(a*3+v*13)
            val+=drag+fiber*.63
            val+=13*G((v-.465-.062*np.sin(a))/.034)
            val-=23*G((v-.542-.051*np.sin(a+1))/.024)
            val*=1-.81*sm((v-.746+jitter)*36)
            skin=150+23*out+drag+fiber+16*np.sin(2*a+5*v)
            skin+=.51*(sample(concept,153+9*np.sin(a+.4+v*5),661+305*(v-.8))-156)+9*np.sin(5*a+v*16)
            skin-=31*G((v-.924-.023*np.sin(a))/.013)
            val=mix(val,skin*(.33+.66*sm((v-.79)*9)),sm((v-.799)*48))
            val=rim(val,(u-.353)*.94,sm((v-.096)*36)*sm((.178-v)*33)*.56)
            val=rim(val,(u-.365)*.79,sm((v-.636)*24)*sm((.735-v)*26)*.74)
            val=rim(val,(v-.065)*1.1,sm((u-.191)*18)*sm((.528-u)*17),.73)
        elif key.startswith('palm'):
            val=147+34*np.cos((u+.11)*2*pi)+fiber*.7+drag*.58
            val+=27*np.sin(16*pi*u+1.8*v+2.2*np.sin(4*u))*sm(v*2)+15*G((v-.87)/.061)+drag*.47+fiber*.53
            val-=24*G((v-.29-.093*np.sin(u*8))/.027)
        elif key.startswith('digit'):
            val=142+44*np.cos((u-.135)*pi*2)-v*31+fiber*1.32+drag*.76
            val-=37*G((v-.49+.048*np.cos(u*6))/.033)+22*G((v-.618)/.022)+27*G((v-.011)/.053)
            val+=36*G((v-.733)/.078)*G((u-.886)/.093)
            val-=17*G((v-.795)/.022)*G((u-.886)/.101)
        elif key.startswith('sole'):
            val=64+fiber*.8+drag*.66+46*G((u-.51)/.32)
            pad=G((u-.25)/.24)*G((v-.79)/.23)
            heel=G((u-.75)/.16)*G((v-.20)/.15)
            val+=29*pad+25*heel-27*G((v-.43-.75*(u-.5))/.08)
            if b:val+=9-26*G((fract((v+.6*u)*4.9+jitter*2)-.5)/.108)
        else:
            # burnished edge of the hide, repairs at irregular intervals
            q=np.where(v<.5,v,.905-v)/.405
            val=sample(concept,1160+tile(u*2)*195,201-24*np.sin((u*2)*pi)+q*34)
            val=val*.47+13+fiber*.52+drag*.51
            val-=14*G((q-.62)/.32)
            val+=67*G((q-.066)/.036)+52*G((q-.927)/.04)
            val+=92*G((fract(93*u+.24*q)-.49)/.26)*G((q-.18)/.023)
            val+=102*G((fract(93*u-.24*q)-.49)/.26)*G((q-.828)/.023)
            val*=np.where((q<0)|(q>1),.47,1)
        return np.clip(val,8,248)
    out=np.full((1024,1024),36.,float)
    taken=np.zeros_like(out,dtype=bool)
    for m in build():
        for key,(x,y,w,h) in m.charts.items():
            pad=5
            a,b=max(0,x-pad),min(x+w+pad,1024)
            d,e=max(0,y-pad),min(y+h+pad,1024)
            vv,uu=np.mgrid[2*d:2*e,2*a:2*b]
            u=sat(((uu+.5)*.5-x)/w);v=sat(((vv+.5)*.5-y)/h)
            z=ink(key,u,v,m.name=='b').reshape(e-d,2,b-a,2).mean((1,3))
            assert not taken[y:y+h,x:x+w].any(),key
            taken[y:y+h,x:x+w]=1
            out[d:e,a:b]=z
    print('chart fraction',round(taken.mean(),3))
    from wash import shadows
    return np.clip(shadows(build(),out),4,251).round().astype(np.uint8)
if __name__=='__main__':
    from PIL import Image
    def read(filename):return np.asarray(Image.open(filename).convert('L'),float)
    Image.fromarray(bake(read('pigment.png'),read('concept.png'))).convert('RGB').save('tmp/ink.jpg',quality=98,subsampling=0)
