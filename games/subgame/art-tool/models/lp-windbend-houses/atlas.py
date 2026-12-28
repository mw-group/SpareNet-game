"""Texture bake for the Windbend roadside kit. All coordinates in source pixels, origin at top left."""
import numpy as np
from math import *
regions={}
def chip(name,width,height,src='',rect=None,style='wall',tint=1.):
    regions[name]=(width,height,src,rect,style,tint)
def tile(n,w,h,s,x,y,style='wall',tint=1.):
    chip(n,w,h,s,(418*x+4,418*y+4,418*x+414,418*y+414),style,tint)
def layout():
    # Store elevations, side and rear walls and reusable trim only once.
    for y,names in enumerate([('shop','saloon','crate'),('log','redDoor','shutter'),('lattice','temple','pine')]):
        for x,n in enumerate(names):
            tile(n,[112,98,100,121,96,107,98,130,88][x+3*y],[128,128,106,122,122,102,106,148,86][x+3*y],'cedar',x,y,'wall' if n!='pine' else 'wood')
    for y,names in enumerate([('blue','bird','blind'),('niche','port','white'),('tileB','tileR','block')]):
        for x,n in enumerate(names):
            wh=[(96,133),(105,139),(95,115),(75,92),(88,104),(83,94),(94,83),(104,86),(108,72)][x+3*y]
            tile(n,*wh,'coast',x,y,['lime','lime','lime','lime','lime','plain','roof','roof','rock'][x+3*y])
    for y,names in enumerate([('pit','fast','vent'),('tin','sky','keg'),('jade','ice','snow')]):
        for x,n in enumerate(names):
            wh=[(155,143),(155,143),(120,112),(97,102),(87,60),(92,94),(128,113),(108,63),(133,123)][x+3*y]
            tile(n,*wh,'steel',x,y,['garage','garage','garage','roof','plain','wood','roof','rock','snow'][x+3*y])
    for n,w,h,box in [('field',114,128,(113,397,324,636)),('farmdoor',122,128,(324,397,545,636)),('fieldside',129,119,(964,399,1248,636)),('ridge',195,25,(215,152,660,181))]:
        chip(n,w,h,'concept',box,'wall' if n!='ridge' else 'wood')
    chip("pediment",179,69,'cedar',(882,865,1203,1218),'pediment')
    chip("vermilion",27,107,'cedar',(5,855,43,1237),'wood')
    chip("post",28,116,'cedar',(5,5,44,413),'wood',(.86,.78,.8))
    chip("terrace",144,118,'coast',(3,842,415,1240),'deck')
    chip("loft",207,83,'cedar',(880,868,1210,1228),'loft')
    chip("service",90,104,'steel',(842,3,1063,415),'garage',(.78,.82,.90))
    chip("bark",94,90,'cedar',(51,424,88,829),'bark')
    chip('sign' ,259,62,'trim',(1,2,1252,307),'plain')
    chip('wheat',260,124,'trim',(3,311,1251,622),'roof',(1,.95,.94))
    chip('awning',195,57,'trim',(1,628,1252,938),'cloth')
    chip('leaves',143,71,'trim',(2,941,1250,1252),'plain')
    chip('light',332,214,'coast',(844,426,1240,825),'light')
    chip('balcony',85,40,'','','balcony')
    chip('lens',61,95,'','', 'lens')
    for n,w,h in [('copper',43,104),('milk',43,104),('flag',80,83),('pot',80,51),('braid',116,19),('end',50,50),('scroll',54,54),('fan',62,62)]:
        chip(n,w,h,'','',n)
    # Strips run horizontally, from exposed to occluded edge.
    for n in ('beam','umber','cedar','red','brass','slate','cerulean','ivory','rockface','cool','patina','dark','thatch','frost'):
        chip(n,108,24,'cedar' if n in ('beam','umber','cedar','red','thatch') else 'coast',
             (886,873,1205,1226) if n in ('beam','umber','cedar','red','thatch') else (844,426,1240,825),'strip')
layout()
def pack(sc=1):
    # Best short side fit, no rotation. Five texel bleed on all sides.
    for mode in (0,1,2):
        for pick in (0,1,2):
            free=[(0,0,1024,1024)]
            uv={}
            def order(k):
                w,h=regions[k][:2]
                return [-max(w,h),-w*h,-h][mode]
            for k in sorted(regions,key=order):
                w,h=[round(v*sc)+10 for v in regions[k][:2]]
                ok=[r for r in free if r[2]>=w and r[3]>=h]
                if not ok:break
                def cost(rec):
                    x,y,a,b=rec
                    return [(min(a-w,b-h),max(a-w,b-h)),(a*b,x+y),(y,x)][pick]
                x,y,_,_=min(ok,key=cost)
                uv[k]=(x+5,y+5,w-10,h-10)
                rl=[]
                for l,t,a,b in free:
                    r=l+a; d=t+b
                    if x>=r or y>=d or x+w<=l or y+h<=t: rl.append((l,t,a,b));continue
                    if x>l:rl.append((l,t,x-l,b))
                    if y>t:rl.append((l,t,a,y-t))
                    if x+w<r:rl.append((x+w,t,r-x-w,b))
                    if y+h<d:rl.append((l,y+h,a,d-y-h))
                free=[q for q in set(rl) if not any(q!=p and q[0]>=p[0] and q[1]>=p[1] and q[0]+q[2]<=p[0]+p[2] and q[1]+q[3]<=p[1]+p[3] for p in rl)]
            else: return uv
def atlas_size():
    total=sum((w+10)*(h+10) for w,h,*_ in regions.values())
    for sc in np.arange(min(1.4,1024/sqrt(total)),.6,-.01):
        result=pack(sc)
        if result:
            print('Atlas scale',sc,'utilisation',sum(a*b for x,y,a,b in result.values())/1024**2)
            return result
boxes=atlas_size()
def saturate(a):
    return np.clip(a,0.,1.)
def blend(a,b,k):
    k=saturate(k)[:,:,None]
    return a*(1-k)+np.asarray(b)*k
def ramp(v,keys):
    return np.stack([np.interp(v,[k[0] for k in keys],[k[1][i] for k in keys]) for i in range(3)],2)
def sample(pic,x,y,rect):
    l,t,r,b=rect
    i=(l+x*(r-l)).clip(l,r-1.01)
    j=(t+y*(b-t)).clip(t,b-1.01)
    X=i.astype(int); Y=j.astype(int)
    return blend(blend(pic[Y,X],pic[Y,X+1],i-X),blend(pic[Y+1,X],pic[Y+1,X+1],i-X),j-Y)
def surface(n,w,h,data):
    _,_,src,rect,kind,tint=regions[n]
    y,x=np.mgrid[:h,:w].astype(np.float32)
    x=(x+.5)/w;y=(y+.5)/h
    def gauss(z,s):return np.exp(-np.square(z/s))
    def shade(c,f):
        f=np.array(f)
        return c*f[...,None]+np.maximum(0,1-f)[...,None]*[4,5,24]
    rng=np.random.default_rng(7)
    pat=(np.sin(73*x+1.4*np.sin(8*y))+np.sin(56*y-19*x)+rng.normal(size=x.shape))*.012
    a=sample(data[src],x,y,rect)*tint if src else None
    if kind in ('wall','garage','lime'):
        k={'wall':.42,'garage':.29,'lime':.25}[kind]
        side=.08*(gauss(x,.05)+gauss(1-x,.04)) if kind!='lime' else 0
        a=shade(a,1.04-k*np.exp(-y*7)-.16*y**6-side+.04*np.sin((1.1*x+y)*4))
    if kind=='pediment':
        a=shade(a,.64-.39*np.exp(-y*9))
        a=blend(a,[159,39,17],(abs(y-.90)<.127)|(abs(x-.5)<.04))
        a=blend(a,[255,183,69],abs(y-.781)<.024)
        d=np.hypot(x-.50,(y-.47)*.318)
        a=blend(a,[44,43,46],d<.091)
        a=blend(a,[233,134,31],d<.083)
        a=blend(a,[155,43,21],d<.072)
        a=blend(a,[255,222,112],d<.049+.011*np.cos(6*np.arctan2((y-.47)*.318,x-.50)))
        a=blend(a,[158,62,24],d<.019)
    if kind=='deck':
        a=sample(data[src],(x*3)%1,(y*2)%1,rect)
        a=shade(blend(a,[65,189,255],.39+y*.05),1-.45*gauss(np.maximum(0,x-.318),.047)*saturate(35*(.89-y))*saturate(30*(y-.10)))
    if kind=='loft':
        a=sample(data[src],(x*2)%1,y,rect)
        u=x-.5;v=y-.67
        d=np.hypot(u,v*.392)
        a=shade(a,.81-.37*y**9-.48*np.exp(-abs(y-abs(u*2))*4))
        for r,col in [(.113,[57,27,31]),(.098,[210,122,54]),(.091,[252,170,87]),(.084,[92,42,32]),(.074,[44,34,50])]:
            a=blend(a,col,d<r)
        a=blend(a,[83,109,149],(d<.064)&(v>-.11))
        a=blend(a,[180,110,53],(d<.08)&((abs(u)<.009)|(abs(v)<.024)))
        a=blend(a,[244,175,94],(d<.08)&(abs(v+.015)<.009))
        a=blend(a,[95,47,39],y>.925)
        a=blend(a,[199,116,57],(y>.93)&(y<.95))
    if kind=='bark':
        a=shade(a,.87-.39*np.exp(-y*5)-.12*y**5+.10*np.sin(x*11))
    if n in ('pit','fast','service','vent','log','crate','lattice','shutter','pine','niche','shop','saloon','redDoor','fieldside','temple','field','farmdoor'):
        a=shade(a,1.-.12*np.exp(-y*3)-.08*y**6)
    if n in ('pit','fast','shop','log','field'):
        a=shade(a,1.+.08*gauss(y-.38,.25))
    if n=='niche':
        a=blend(a,[253,237,213],.18*saturate(abs(x-.5)*4))
    if n in ('fieldside','shutter','blind','crate','lattice','niche','vent'):
        a=shade(a,.88-.16*np.exp(-y*4))
    if n=='blue' or n=='shop':a=shade(a,1-.31*saturate((.38+.13*x-y)*7))
    if kind=='rock':a=shade(a,1.08-.40*y-.15*gauss(y,.04))
    if kind=='snow':a=blend(a,[254,254,255],.41+.27*np.sin(x*3-y))
    if kind=='roof':a=shade(a,1.07-.19*np.exp(-10*y)+.07*np.sin(x*4+y*2)-.11*y**6)
    if n=='wheat':
        a=shade(a,.89+.13*np.cos((x-.30)*4.7)-.16*gauss(y,.08)+.026*np.cos(y*71+np.sin(x*8)))
    if n=='snow':
        a=shade(a,1-.11*(1-x)**1.7-.06*gauss(y-.94,.16))
    if n=='tin':
        a=shade(a,.90+.12*np.sin(4*x)-.20*np.exp(-y*6))
    if n=='tileB':
        a=blend(a,[60,165,233],.18+.15*y)
    if kind=='cloth':a=shade(a,1.04-.35*np.exp(-6*y))
    if kind=='wood':a=shade(a,1-.22*gauss(y,.16)-.25*y**4)
    if kind=='strip':
        col={'beam':[148,80,44],'umber':[73,36,32],'cedar':[214,128,57],'red':[220,54,33],'brass':[254,178,47],'slate':[76,94,130],'cerulean':[55,158,235],'ivory':[248,234,209],'rockface':[190,168,147],'cool':[148,166,200],'patina':[56,112,109],'dark':[40,35,52],'thatch':[193,107,32],'frost':[218,234,255]}[n]
        if src=='cedar':
            raw=sample(data[src],y,x,rect)
            f=1+(raw[:,:,0]/185-1)*.66
        else:f=1+(a[:,:,0]/232-1)*.38
        f*=1.03-.39*y**2+.19*gauss(y-.11,.067)-.16*gauss(y-.88,.034)+pat+.06*np.cos(x*4)
        a=shade(np.array(col),f)
        if n=='brass':a+=gauss(x-.24,.096)[:,:,None]*[65,71,107]
        if n=='thatch':a=shade(a,1+.10*np.sin(x*227+np.sin(y)))
    if kind=='light':
        # Polar unwrap with sun on the port bow, sky bounce on the starboard flank.
        raw=sample(data[src],x*3%1,y,rect)
        a=raw*.50+np.array([131,132,138])
        for j in [.20,.60]:
            a=blend(a,raw*[.97,.225,.18]+[15,4,1],((y>=j)&(y<j+.2)))
        for u,v,width,height,texture in [(.50,.90,.130,.195,'port'),(.51,.496,.077,.149,'niche'),(.25,.10,.081,.15,'niche'),(.75,.1,.083,.15,'niche'),(.17,.495,.077,.15,'niche'),(.83,.49,.077,.15,'niche')]:
            i=(x-u)/width+.5;j=(y-v)/height+.5
            window=sample(data['coast'],i,j,regions[texture][3])
            if texture=='niche':
                mask=saturate((.275-abs(i-.5))*12)*saturate((.32-abs(j-.43))*14)
            else:mask=saturate(np.minimum(i,1-i)*12)*saturate(j*12)*(j<1)
            a=blend(a,window,mask)
        L=1.025-.28*np.sin((x-.395)*pi)**2-.082*np.cos((x-.19)*pi*4)-.36*np.exp(-y*32)-.29*np.exp((y-1)*40)
        a=shade(a,L+pat)
    if kind=='balcony':
        a=ramp(y,[(0,[255,212,103]),(.078,[255,177,44]),(.12,[54,41,43]),(.18,[83,103,135]),(.84,[36,45,62]),(1,[21,24,43])])
        a=blend(a,[130,156,168],(abs(x-.1)<.025)|(abs(x-.89)<.025))
        a=blend(a,[45,51,73],(x<.1)|(x>.91))
        a=blend(a,[244,182,65],abs((abs(x-.5)+.35*y)-.34)<.04)
    if kind=='lens':
        a=ramp(y,[(0,[162,52,18]),(.12,[255,167,33]),(.49,[255,255,222]),(.57,[255,255,247]),(.83,[255,204,58]),(1,[215,93,22])])
        a=shade(a,.91+.15*gauss(x-.36,.29)+.077*np.sin(y*93))
        a=blend(a,[255,255,210],gauss(x+y*.3-.37,.07)*.53)
        a=blend(a,[62,49,47],np.minimum(x,1-x)<.055)
    if kind in ('copper','milk','flag'):
        u,v=(y,x) if kind=='flag' else (x,y)
        mask=(v>.16)&(v<.213)
        if kind=='flag':mask=abs((abs(y-.5)*.38+x)-.43)<.068
        a=blend(np.array([248,67,42]),[255,242,199],~mask if kind=='milk' else mask)
        a=shade(a,1.05-.38*v+.21*gauss(u-.16,.14)+pat-.15*gauss(u-.8,.03))
        a=blend(a,[48,46,60],(np.minimum(u,1-u)<.038)|(v<.03)|(v>.95))
        for t in (.13,.87):
            a=blend(a,[255,205,144],((u-t)**2+((v-.074)*1.9)**2)<.0019)
    if kind=='pot':
        a=ramp(y,[(0,[120,51,32]),(.08,[255,169,94]),(.19,[193,84,42]),(.22,[102,37,29]),(.29,[206,87,38]),(.64,[227,109,54]),(1,[105,45,30])])
        a=blend(a,[255,203,126],abs(y-.46-.062*np.cos(x*12*pi))<.028)
        a=shade(a,.87+pat+.19*np.sin(x*2*pi))
    if kind=='braid':
        z=(x*20+y*.55)%1
        a=shade(np.array([255,216,135]),.75+.23*np.sin(y*pi)+.25*np.sin(z*pi)-.34*gauss(z,.1)-.31*y*y)
    if kind in ('end','scroll','fan'):
        u=x-.5; v=y-.5; d=np.hypot(u,v);theta=np.arctan2(v,u)
        if kind=='end':
            a=sample(data['cedar'],x,y,(880,865,1204,1221))
            a=shade(a,.93-.35*gauss(d-.40,.03)-.56*(d>.43)+.2*gauss(d-.36,.025))
        else:
            a=ramp(d,[(0,[255,242,148]),(.175,[255,163,31]),(.21,[106,47,20]),(.24,[254,193,44]),(.26,[66,36,33]),(.38,[43,58,77]),(.39,[255,216,79]),(.43,[220,111,25]),(.49,[42,32,52])])
            a=shade(a,1.1-.32*v-.31*u)
            if kind=='scroll':a=blend(a,[255,220,123],(abs(np.sin(theta*4))<.2)&(d<.37)&(d>.225))
    return np.clip(a,0,255)
def bake():
    import bpy,os
    data={}
    for file in ['coast','cedar','steel','trim','concept']:
        im=bpy.data.images.load(os.path.abspath('paint/'+file+'.png'))
        im.colorspace_settings.name='Non-Color'
        w,h=im.size
        a=np.empty((h,w,4),np.float32)
        im.pixels.foreach_get(a.ravel())
        data[file]=a[::-1,:,:3]*255
        bpy.data.images.remove(im)
    full=np.ones((1024,1024,4),np.float32)
    full[:,:,:3]=(.37,.27,.26)
    for n,(x,y,w,h) in boxes.items():
        rgb=surface(n,w*4,h*4,data).reshape(h,4,w,4,3).mean(axis=(1,3))
        full[y-5:y+h+5,x-5:x+w+5,:3]=np.pad(rgb,((5,5),(5,5),(0,0)),mode='edge')/255
    im=bpy.data.images.new('Windbend',1024,1024,alpha=False,float_buffer=True)
    im.pixels.foreach_set(np.concatenate([np.where(full[:,:,:3]<.04045,full[:,:,:3]/12.92,((full[:,:,:3]+.055)/1.055)**2.4),full[:,:,3:]],2)[::-1].copy().ravel())
    sc=bpy.context.scene; sc.view_settings.view_transform='Standard'
    sc.render.image_settings.file_format='JPEG'
    sc.render.image_settings.color_mode='RGB'
    sc.render.image_settings.quality=98
    im.save_render(os.path.abspath('atlas.jpg'),scene=sc)
