"""Orthographic tangent and horizon bake from full resolution reliefs.
All dimensions of the high surface are in texel units. Map coordinates in file order.
"""
import math,random,json,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
import numpy as np
from atlas import cells
rng=np.random.default_rng(963);R=random.Random(97)
src=np.array(Image.open('hd/metal.png').convert('RGB'),np.float32)
sw=np.array(Image.open('hd/swatches.png').convert('RGB'),np.float32)
lab=np.array(Image.open('hd/lab.png').convert('RGB'),np.float32)
swatches=[sw[j:j+604,i:i+604] for j in [10,639] for i in [10,639]]
def sat(a):return np.clip(a,0.,1.)
def lerp(a,b,t):return a+(b-a)*t
def over(rgb,t):
    global c
    c=lerp(c,np.asarray(rgb,dtype='f'),sat(t)[:,:,None])
def sq(x):return x*x
def gaussian(d,s):return np.exp(-sq(d/s))
def cloud(k,ky=0):
    ky=ky or k
    # Continuous cubic value noise, sampled directly on the master grid.
    u=x[0]/k;v=y[:,0]/ky
    i=u.astype(int);j=v.astype(int);u=u-i;v=v-j
    u=(u*u*(3-2*u)).astype('f');v=(v*v*(3-2*v)).astype('f')[:,None]
    a=rng.standard_normal((j[-1]+2,i[-1]+2),dtype='f')
    a=lerp(a[:,i],a[:,i+1],u)
    return lerp(a[j],a[j+1],v)
def field(im,ix=0,iy=0):
    ny,nx,_=im.shape
    return im[(np.arange(h)+iy)[:,None]%ny,(np.arange(w)+ix)[None,:]%nx]
def scrape(n):
    s=Image.new('L',(w,h));d=ImageDraw.Draw(s)
    for i in range(n):
        X=R.randint(-20,w);Y=R.randint(-20,h)
        a=R.random()*6.28
        for k in range(R.randint(1,4)):
            l=R.uniform(7,134)
            d.line((X,Y,X+l*math.cos(a),Y+l*math.sin(a)),R.randint(40,215),R.choices([1,2,3],[.8,.15,.05])[0])
            X+=R.uniform(-6,6);Y+=R.uniform(-8,8);a+=R.uniform(-.05,.05)
    return np.array(s,'f')/255
def box(X,Y,rx,ry,r=0):
    a=abs(x-X)-rx+r;b=abs(y-Y)-ry+r
    return np.hypot(np.maximum(a,0),np.maximum(b,0))+np.minimum(0,np.maximum(a,b))-r
def plate(d,colour,high=0,metal=None,rough=None,width=1):
    global H,M,G
    mask=sat(.5-d/width)
    over(colour,mask)
    H+=high*mask
    if metal!=None:M=lerp(M,metal,mask)
    if rough!=None:G=lerp(G,rough,mask)
def fastener(xx,yy,r,a):
    global H
    dx=x-xx;dy=y-yy;t=np.hypot(dx,dy)
    plate(t-r-2,[42,32,22],-.8)
    plate(t-r,[162,149,123],2.0,.86,.35,1.6)
    H+=1.15*sat(1-sq(t/r))
    plate(np.maximum(t-r*.8,abs(dx*np.sin(a)+dy*np.cos(a))-r*.15),[42,32,21],-1.9)
def imprint(d,dep):
    global H,ao
    H-=dep*sat(.5-d/5)
    ao*=1-.29*gaussian(d,6)
def print_strip():
    img=Image.new('L',(w,h));d=ImageDraw.Draw(img)
    # Abstract service markings, bars, crossed diamonds and three pictorial sections.
    for i in range(3):
        X=round(w*(.407+.093*i)); Y=round(h*.514)
        d.regular_polygon((X,Y,26),8,22,fill=223)
        d.polygon([(X+2,Y-19),(X-14,Y+3),(X-3,Y+3),(X-6,Y+19),(X+14,Y-5),(X+4,Y-5),(X+8,Y-19)],fill=0)
        for j in range(9):
            d.line((X-26,Y+42+j*7,X+R.randint(8,24),Y+42+j*7),R.randrange(170,230),3)
        d.rectangle((X-9,Y+144,X+7,Y+157),fill=230)
    return np.array(img,'f')/255
base={'sea':(98,130,119),'enamel':(94,126,117),'shade':(60,86,80),'edge':(120,144,130),'lip':(95,126,115),'iron':(49,48,45),'top':(57,56,54),'bone':(201,185,149),'steel':(164,155,141),'rim':(183,172,152),'nickel':(140,134,125),'rubber':(32,33,31),'void':(21,20,17),'band':(98,47,20),'bark':(113,75,48),'brass':(170,126,64),'ochre':(213,148,35),'redrim':(154,37,23),'key':(223,198,141),'lamp':(141,46,18),'seal':(29,44,39),'paper':(193,168,124),'grill':(37,38,34),'slate':(42,57,50),'pot':(151,82,51),'soil':(58,43,32),'leaf':(143,102,53),'red':(159,36,23),'vinyl':(40,73,61),'back':(40,73,61)}
maps=['BaseColor','Normal','ORM']
canvas=[Image.new('RGB',(4096,4096)) for _ in maps]
hi=Image.new('I;16',(4096,4096))
curv=Image.new('L',(4096,4096))
for name,(left,top,w,h) in cells.items():
    y,x=np.mgrid[0:h,0:w].astype('f')
    u=x/(w-1);v=y/(h-1)
    D=np.minimum(np.minimum(x,w-1-x),np.minimum(y,h-1-y))
    E=np.minimum(y,h-1-y)
    rad=np.hypot(u-.5,v-.5);ang=np.arctan2(v-.5,u-.5)
    grit=rng.standard_normal(x.shape,dtype='f')
    fine=cloud(2.3);stain=cloud(37);pit=cloud(6);mottle=cloud(105)
    speck=fine*.54+pit*.64+stain*.42+grit*.25
    enamel=field(src,R.randint(0,max(1,1253-w)),R.randint(0,max(1,1253-h)))
    pat=(enamel-enamel.mean((0,1)))
    tones=pat[:,:,1]
    H=tones*.005+.018*grit+.022*fine+.06*pit+.2*stain
    G=.56+.035*stain+.034*fine+.023*grit
    M=np.zeros_like(x)
    ao=np.ones_like(x)
    c=np.array(base.get(name,(96,126,116)),'f')+pat*1.10+(mottle*3+stain*4+pit*2+grit*1.3)[:,:,None]
    if name in ('iron','top','rubber','slate','void','grill','seal','band','soil'):
        # De-correlate repeated worktop scratches by using independent offsets.
        tex=field(swatches[3],R.randint(0,603),R.randint(0,603))[:,:,1]-54
        if name=='top':
            tex2=field(np.rot90(swatches[3]),138,96)[:,:,1]-54
            tex=lerp(tex,tex2,sat(.45+.4*stain+.5*mottle))
            tex=lerp(tex,0,sat(.26+.26*cloud(103)))
            H+=.1*stain
        c+=(tex*(.58 if name in ('top','iron') else .25))[:,:,None]
        H-=.004*tex
        G+=.045
        if name=='iron':M+=.27
    if name in ('bone','key','ochre','redrim','red','pot','paper'):
        wear=field(swatches[2])
        c+=(wear-[218,198,164])*(.82 if name=='bone' else .32)
        H+=.006*(wear[:,:,1]-200)
    if name in ('sea','enamel','drawer','file','shade','lip','edge','bone','ochre','red','redrim','iron','pot'):
        # Spalled enamel, flaked chips concentrated at folds, and rubbed-through exposed steel.
        e=E if name in ('red','lip','edge','ochre','redrim','pot') else D
        stress=gaussian(e,6)*1.26+gaussian(e,27)*.66+gaussian(h-y,84)*.47
        dmg=stress+speck+.25*cloud(16)+.07*mottle
        rust=sat((dmg-2.26)*3)
        over([76,42,21],rust*.95)
        over([155,88,41],sat((dmg-2.65)*3)*.69)
        H-=rust*.8
        bright=sat((dmg-1.94)*7)*(1-rust)
        over([191,175,143],bright*.72)
        M=np.maximum(M,.78*bright)
        G+=.13*rust-.10*bright
        H+=.29*bright
        wash=cloud(5,105)
        c+=((wash-1)*gaussian(y,225)*4)[:,:,None]
        ao*=1-.33*gaussian(e,7)-.12*gaussian(e,38)-.135*gaussian(h-y,49)
    if name in ('sea','enamel','drawer','file','shade','bone','top','red','iron','steel','rim','nickel','slate','pot','lip','edge'):
        scars=sat(scrape(round(w*h/18500))*(.6+.22*grit+.3*fine))
        over([184,164,133],scars*.84);H-=.42*scars
        M+=scars*.48
    if name in ('sea','enamel','file','drawer','lip','bone','top','edge','iron','red','shade'):
        e=D if name not in ('lip','edge','red') else E
        H+=2.3*np.sqrt(sat(e/6))
        c+=(gaussian(e-3,2.1)*31)[:,:,None]
    if name in ('file','drawer'):
        imprint(box(w*.5,h*.50,w*.5-11,h*.5-11,12),1.5)
        if name=='file':
            d=box(w/2,h*.282,126,43,5)
            plate(d,[36,29,22],-.7);plate(d+4,[165,150,118],3,.82,.38)
            plate(d+11,[54,43,34],-1.8,.1,.61)
            plate(d+15,[215,198,163]+(grit*4+stain*8+pit*4)[:,:,None],.1,.02,.77)
            for k in (-1,1):fastener(w/2+118*k,h*.282,4,k)
    if name=='enamel':
        for i,j in [(24,24),(w-25,24),(24,h-25),(w-25,h-25)]:fastener(i,j,9,R.random()*4)
    if name in ('rim','steel','nickel','brass','hub','gauge','drain','lock','reel'):
        material=field(swatches[1],11,22)[:,:,1]-146
        c+=material[:,:,None]*.60
        H+=.003*material
        M+=.85;G-=.185+material*.001
        if name in ('steel','nickel','rim','brass'):
            brush=cloud(120,1)
            c+=(brush*4+12*np.cos(9*v))[:,:,None]
            H+=brush*.03;G+=.04*brush
            if name=='rim':
                c+=(gaussian(v-.26,.14)*49-gaussian(v-.88,.1)*54)[:,:,None]
                H+=2*np.sqrt(sat(E/14))
        else:
            lathe=np.sin(rad*1530+grit*.3)
            c=[180,168,149]+(19*np.cos(ang*3)+lathe*6+material*.6+grit*4)[:,:,None]
            H+=.041*lathe
            if name=='reel':
                for a in [0,.142,.471,.487]:
                    H-=gaussian(rad-a,.002)*.45
                    c-=(gaussian(rad-a,.002)*42)[:,:,None]
                ao*=1-.65*gaussian(rad-.129,.028)
                for i in range(3):
                    a=i*math.tau/3+math.pi/6
                    fastener(w*(.5+.207*math.cos(a)),h*(.5+.207*math.sin(a)),7,1.1+i)
            else:
                for t,col in [(.45,[48,40,30]),(.424,[192,169,129]),(.373,[39,34,26]),(.32,[149,133,109])]:
                    plate((rad-t)*w,col,1.1)
                if name=='lock':
                    plate(box(w*.5,h*.5,6,32,4),[22,18,14],-3)
                    plate((np.hypot(x-w*.5,y-h*.39)-10),[22,18,14],-1)
                if name=='hub':
                    plate((rad-.237)*w,[42,38,30],.6)
                    fastener(w/2,h/2,21,.6)
                if name=='gauge':
                    plate((rad-.399)*w,[231,212,170],.1,.04,.28)
                    plate((abs(rad-.307)-.047)*w,np.where((abs(ang+1.57)<.54)[:,:,None],[59,112,69],[177,49,24]),0)
                    plate(np.maximum(abs(x-w*.5+(h*.5-y)*.43)-2.5,abs(y-h*.41)-33),[21,21,18])
                    plate((rad-.061)*w,[32,29,19],.3)
                if name=='drain':
                    for i in range(10):
                        a=i*math.pi/5
                        plate(np.hypot(x-w*(.5+.27*np.cos(a)),y-h*(.5+.27*np.sin(a)))-6,[12,14,11],-2.4)
                    fastener(w/2,h/2,14,1.)
    if name in ('vinyl','back'):
        tex=field(swatches[0] if name=='vinyl' else np.rot90(swatches[0],2),0,0)
        c=[35,68,56]+(tex-[43,53,33])*.94+(stain*3+grit*2)[:,:,None]
        G=.52+fine*.04-.0012*(tex[:,:,1]-50)+.03*stain
        H+=.011*(tex[:,:,1]-50)
        H-=sat((tex[:,:,0]-tex[:,:,1]-8)/14)*2
        ao*=1-.4*gaussian(D,19)
    if name=='diagram':
        # Original scan stays 1:1 in the middle of a larger chalk-smeared board.
        a=field(lab[:617],-(w-1254)//2,-265)
        c=[41,61,51]+(4*mottle+stain*3+cloud(111,7)*1.6+grit*2+tones*.35)[:,:,None]
        f=sat((627-abs(x-w/2))/58)*sat((308-abs(y-573))/35)
        over(a,f)
        H+=sat((a[:,:,1]-74)/70)*.28*f
        G+=.16;ao*=1-.43*gaussian(D,21)
    if name=='glass':
        a=field(lab[635:1243],-(w-1254)//2,-60)
        f=sat((627-abs(x-w/2))/96)*sat((304-abs(y-364))/65)
        c=[42,58,54]+(3*stain+grit*1.6+cloud(2,136)*1.6)[:,:,None]
        over(a,f)
        wire=np.minimum(abs((x+y)%68-34),abs((x-y)%68-34))
        over([161,153,126],sat(1.1-wire*.78)*.41)
        G-=.295;H=H*.21+sat(1.1-wire*.78)*.28
        ao*=1-.64*gaussian(D,44)-.34*gaussian(h-y,150)
    if name=='crt':
        rr=((abs(u-.5)/.5)**5+(abs(v-.5)/.5)**5)**.2
        c=[43,59,50]+(stain*1.5+grit*1.5+11*(1-rr))[:,:,None]
        for i in [0,1]:
            d=box(w*.52,h*(.119+i*.048),w*.27,2,2)+sq((x-w*.52)/62)
            over([184,194,167],gaussian(np.maximum(d,0),2+i*1.5)*(.5-i*.23))
            over([171,179,151],gaussian(d,20)*.12)
        for i in range(3):
            for j in range(2):
                d=box(72+17*i,120+35*j,6,14,1)+sq((x-99)/29)
                over([175,174,145],gaussian(np.maximum(d,0),3.4)*.17)
        ao*=1-.8*sat(rr)**5;G-=.37;H=H*.15
    if name=='red':
        ao*=1-.39*gaussian(y-h,64)
        d=box(w*.5,h*.518,w*.161,h*.294,4)+fine*.5+grit*.3
        plate(d,[67,37,24],.1);plate(d+4,[222,205,162],.6,0,.68)
        plate(box(w*.5,h*.303,w*.145,29),[155,39,23])
        for j in range(3):plate(box(w*.40+j*10,h*.303,2,18),[230,204,149])
        plate(box(w*.5,h*.773,w*.145,15),[50,45,34])
        over([41,40,31],print_strip())
        c+=(stain*4+pit*4+grit*4)[:,:,None]
    if name in ('leaf','bark','pot','soil','paper','grill'):
        if name=='leaf':
            G+=.21
            H+=.22*cloud(72,1)
            c+=(10*cloud(41,9)+5*pit)[:,:,None]

            veins=cloud(96,1.6);mid=gaussian(v-.5,.014)
            c+=(veins*11+mid*31+fine*4+stain*7-49*sat(1-u*5)-24*abs(v-.5))[:,:,None]
            over([69,46,22],sat(speck-1.18));H+=.18*veins+.93*mid
        if name=='paper':
            c+=(cloud(45,2)*27+19*np.sin(89*v)-34*v)[:,:,None]
        if name=='bark':
            c+=(cloud(4,65)*19+pit*8)[:,:,None]
        if name=='soil':
            G+=.32
            c+=(pit*13+grit*7+fine*8)[:,:,None];H+=pit*1.2+fine*.52
            ao*=sat(1.29-rad)
        if name=='pot':c+=(cloud(5,96)*8+cloud(82,1)*3)[:,:,None]
        if name=='grill':
            z=gaussian(y%21-10,5);H-=z*4;c+=((.4-z)*44)[:,:,None]
    if name in ('iron','slate','rubber'):
        ao*=1-.25*gaussian(E,27)
    if name in ('lamp','key','redrim','ochre'):
        c+=(30*gaussian(v-.25,.14)-39*gaussian(v-.94,.22))[:,:,None]
        G-=.23
    # Orthographic transfer from sculpt. Horizon angles along cardinal and diagonal rays;
    # outward slope in image rows is the positive green channel in Blender.
    if Path('tmp/high_'+name+'.npy').exists():
        H+=.54*np.load('tmp/high_'+name+'.npy')
    gy,gx=np.gradient(H)
    cv=(np.gradient(gx,axis=1)+np.gradient(gy,axis=0))*.48
    d=127.5/np.sqrt(1+gx*gx+gy*gy)
    normal=np.stack([127.5-gx*d,127.5+gy*d,127.5+d],2)
    occ=np.zeros_like(H)
    for ax in (0,1):
        for sign in (-1,1):
            horizon=np.zeros_like(H)
            for step in (1,3,6,13,27):
                diff=(np.roll(H,sign*step,ax)-H)/step
                if ax:diff[:,:step] = diff[:,-step:] = 0
                else:diff[:step] = diff[-step:] = 0
                np.maximum(horizon,diff,out=horizon)
            occ+=np.arctan(horizon)
    ao*=np.exp(-.155*occ)
    if Path('tmp/cast_'+name+'.npy').exists():
        ao*=np.load('tmp/cast_'+name+'.npy')
    ao=np.clip(ao,.12,1)
    c=(c-np.clip(cv,-.48,.55)[:,:,None]*36)*ao[:,:,None]**.8
    orm=255*np.stack([ao,sat(G),sat(M)],2)
    hi.paste(Image.fromarray(np.clip(32768+H*1500,0,65535).astype(np.uint16)),(left,top))
    curv.paste(Image.fromarray(np.clip(128+cv*184,0,255).astype('B')),(left,top))
    for target,data in zip(canvas,[c,normal,orm]):
        arr=np.pad(np.clip(data+.5,0,255).astype('B'),((10,10),(10,10),(0,0)),mode='edge')
        target.paste(Image.fromarray(arr),(left-10,top-10))
    print('baked',name,flush=True)
for im,n in zip(canvas,maps):im.save('hd/'+n+'.jpg',quality=95,subsampling=0)
hi.save('tmp/relief.png');curv.save('tmp/curvature.png')
json.dump(cells,open('tiles.json','w'))
