"""Hand fit the concept paintings to the sculpt. All calculations here in display RGB."""
import numpy as np, bpy,os
from math import pi
from bake import expand
def loadimage(p):
    im=bpy.data.images.load(os.path.abspath(p),check_existing=False)
    a=np.empty(im.size[0]*im.size[1]*4,'f')
    im.pixels.foreach_get(a)
    a=a.reshape(im.size[1],im.size[0],4)[::-1,:,:3]*255
    bpy.data.images.remove(im)
    def sample(x,y):
        x=np.clip(x,0,a.shape[1]-1.01);y=np.clip(y,0,a.shape[0]-1.01)
        l=x.astype(int);t=y.astype(int)
        u=(x-l)[...,None];v=(y-t)[...,None]
        return ((1-u)*a[t,l]+u*a[t,l+1])*(1-v)+((1-u)*a[t+1,l]+u*a[t+1,l+1])*v
    return sample
def lerp(a,b,s):return a+(b-a)*s[...,None]
def sat(t):return np.clip(t,0,1)
def fade(t,a,b):
    f=sat((t-a)/(b-a));return f*f*(3-2*f)
def bell(x,w):return np.exp(-(x/w)**2)
def bend(x,*values):return np.interp(x,values[::2],values[1::2])
def skin(c):
    return c*[.957,.995,1.035]+[4,3,6]
def silver(c):return c*[.93,1,1.065]+[0,3,9]
def locks(base,x,d,z):
    y=(d-12)/.62
    t=10+(1704-z)/.62
    sx=1274+y*.75
    sy=380+.63*(t-351)-.07*y+11*np.sin((y-30)*.025)
    sy=sy-fade(sy,438,486)*25
    hair=silver(H(sx,sy))*(.919-.17*fade(t,418,334)-.145*fade(t,423,480))[:,None]
    upper=fade(t,480,453)*fade(y,197,103)*fade(y,-170,-31)
    base=lerp(base,hair,upper)
    # Bring the same patch of jaw across the ear loops. Fade under the lobule.
    edge=fade(t,633,670)*fade(t,760,721)*fade(y,178,115)*fade(y,18,76)
    cheek=skin(H(1420+(y-94)*.86,688+(t-677)*.74))*(.68+.20*fade(y,54,147))[:,None]
    return lerp(base,cheek,edge)
def auricle(x,d,z):
    t=10+(1704-z)/.62
    h=np.abs(x)/.62
    y=(d-12)/.62
    sx=1392+(y-78)*.944-(h-223)*.59-66*fade(y,0,-44)*fade(h,294,258)
    sy=550+(t-552)*.956
    raw=H(sx,sy)
    c=skin(raw)
    c=lerp(c,silver(raw)*.78,fade(raw[:,0]-raw[:,2],68,35))
    # The narrow return behind the helix faces the shadow inside the bob
    rear=fade(h,298,255)*fade(y,12,-19)
    c=lerp(c,H(1182+y*.58,520+(t-493)*.86)*.55,rear)
    return c
def colour(name,u,v,x,d,z,nx,ny,nz):
    if name=='face':
        r=x/.62;h=abs(r);t=10+(1704-z)/.62;y=(d-12)/.62
        R=r+3
        # Relax the medial ends of the eyebrows, leave the eyes level.
        q=t+31*bell(h-62,65)*bell(t-351,42)+4*bell(h-105,89)*bell(t-385,26)
        q-=14*bell(t-599,44)*bell(r+101,62)
        q+=3*bell(t-595,48)*bell(r-96,55)
        R-=9*bell(t-595,43)*bell(h,125)
        # Align the irises and bring a pinpoint of sky into the waterline
        q+=2*bell(r+92,51)*bell(t-456,27)
        a=H(454+np.clip(R,-216,213),q)
        # lift black pigment on far tips of lids
        a+=((fade(h,128,159)*bell(t-440,24)+.47*bell(t-414,10))*fade(a[:,0],120,40))[:,None]*[43,25,20]
        iris=bell(h-94,27)*bell(t-450,25)
        a+=iris[:,None]*[0,9,14]
        a+=bell(t-474,2.1)[:,None]*bell(h-107,12)[:,None]*[33,38,40]
        # shift from frontal flesh into the painted plane behind the cheek
        sideX=1385+.585*(y-113)+32*fade(t,436,560)*fade(y,107,221)
        sideT=t+1-20*fade(t,528,432)
        sideX=sideX+fade(t,615,683)*.7*(y-35)+fade(y,141,44)*(42+fade(t,601,650)*38)
        sideT=sideT-fade(t,683,756)*fade(y,220,100)*35
        c=H(sideX,sideT)
        f=fade(y,269,195)*fade(h,140,194)
        a=lerp(a,c,f)
        a=lerp(a,H(451+r*.64,np.maximum(778,779+t-764)),fade(t,734,763)*fade(y,315,179))
        a=skin(a)*(1-.17*fade(y,175,64)-.20*fade(t,330,265))[:,None]
        sweep=H(1365+(y-100)*.53,t-23)
        a=lerp(a,silver(sweep)*.93,fade(t,496,439)*fade(y,281,209))
        q=386+(t-361)*.735+.17*(126-y)
        a=lerp(a,silver(H(1323+(y-96)*.8,q))*.89,fade(y,198,105)*fade(t,485,451))
        a=lerp(a,silver(H(1289+(y-117)*1.03,438+(t-483)*.691+.38*(108-y)))*.73,fade(y,114,78)*fade(t,548,493)*fade(t,405,447))
        shadow=fade(t,641,674)*fade(y,62,17)
        fluff=silver(H(1222+y*.54,650+(t-650)*.4))
        a=lerp(a,fluff*.48,shadow)*(1-.28*fade(y,135,44)*fade(t,526,651))[:,None]
        a=lerp(a,auricle(x,d,z),fade(y,178,109)*fade(t,446,510)*fade(t,686,645))
        a=lerp(a,skin(H(1472+(y-98)*.78,691+(t-680)*.63))*.82,fade(t,622,665)*fade(t,746,702)*fade(y,191,117))
        return locks(a,x,d,z)
    if name.startswith('ear'):
        r=np.hypot(u-.5,v-.5)
        c=auricle(x,d,z)
        c=lerp(c,H(1210-62*u,508+134*v)*.55,fade(u,.74,.89)*fade(r,.405,.461))
        return locks(c,x,d,z)
    if name=='bob':
        # Follow S-shaped locks, rather than projecting through the ears.
        t=np.minimum(u,1-u)*16
        a=bend(t,0,1403,1,1359,2,1194,3,1117,4,1036,5,953,6,929,8,916)
        a+=fade(v,.57,.18)*bend(t,0,28,1,48,2,80,4,66,6,67,8,60)
        h=bend(v,0,347,.25,434,.46,516,.72,652,.86,706,1,730)+(t-2)*10
        h=np.maximum(h,310+(1480-a)*.36)
        h=np.minimum(h,745-64*fade(a,1117,1235))
        a-=fade(v,.115,.33)*fade(v,.849,.65)*fade(t,1,1.88)*42
        c=H(a,h)
        # back: fluted locks
        l=1271+np.sign(.5-u)*bend(t,0,141,4,124,5,98,6,72,7,35,8,0)
        w=bend(v,0,167,.28,184,.55,210,.8,239,1,252)-13*fade(t,6,3)
        rear=C(l,w)
        c=lerp(c,rear,fade(t,3.6,5.25))
        c=lerp(c,H(1152-74*t+46*np.sin(v*5),454+v*246),fade(t,2.35,1.76)*fade(v,.19,.34)*fade(v,.88,.73))
        upper=H(1322-74*t,381+274*v+15*t)*(.976-.165*fade(v,.24,0))[:,None]
        c=lerp(c,upper,fade(v,.347,.202)*fade(t,4.35,2.95))
        c=lerp(c,H(1185-64*(t-1.42),488+361*(v-.28)+22*t)*.94,fade(t,1.1,1.78)*fade(t,3.96,2.6)*fade(v,.31,.48)*fade(v,.87,.67))
        c=silver(c)*((.89+.24*bell(v-.43,.33)-.26*fade(v,.85,1))*(.69+.31*fade(t,1.05,2.6)+.13*fade(v,.35,.2))*(1-.077*nx))[:,None]
        side=fade(np.abs(x),179,123)*fade(d,-65,-22)*fade(z,1255,1301)
        side*=fade(z,1449,1407)
        c=lerp(c,auricle(x,d,z),side)
        return locks(c,x,d,z)
    if name=='helmet':
        # scalloped dome panels taken from the leather on back of helmet
        a=(u-.5)*2*pi
        p=(a/pi*4+.5)%1-.5
        h=bend(v,0,14,.146,24,.321,57,.53,104,.689,137,.846,168,.89,174,1,154)
        l=1268+(.5-abs(p))*bend(v,0,10,.32,63,.689,77,1,82)
        c=C(l,h)
        c=lerp(c,H(394+47*np.cos(u*44),214+(v-.844)*686),fade(v,.831,.855)*fade(v,.91,.89))
        c=lerp(c,H(221+np.sin(a*4)*78,283+23*np.sin(a*4)),fade(v,.883,.9))
        c=lerp(c,np.array([57,27,25]),fade(v,.878,.904))
        c*= (1-.16*np.sin(a)+.17*np.cos(a)*bell(v-.36,.24)-.31*fade(v,.916,1))[:,None]
        return c
    if name=='lamp':
        a=u-.5;b=v-.5;r=np.hypot(a,b)
        s=bend(r,0,0,.271,78,.355,102,.41,110,.5,122)/np.maximum(r,.001)
        c=H(450+a*s,109+b*s*.916)
        c+=bell(r,.165)[:,None]*[27,19,-13]
        c=lerp(c,H(1602+245*(r-.37)-b*35,120+np.clip(114*b,-47,47)),fade(r,.341,.358))
        c=lerp(c,H(300+a*67,139+b*126)*.76,fade(r,.41,.466))
        return c
    return clothes(name,u,v,x,d,z,nx,ny,nz)
def ambient(m):
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    import math
    tree=BVHTree.FromPolygons([v.co for v in m.vertices],[p.vertices[:] for p in m.polygons],all_triangles=True)
    seq=[]
    for i in range(92):
        z=(i+.5)/46-1
        a=i*2.39996323
        w=math.sqrt(1-z*z)
        seq.append(Vector((w*math.cos(a),w*math.sin(a),z)))
    vals=[]
    for v in m.vertices:
        n=v.normal
        p=v.co+n*.002
        occ=total=0
        for ray in seq:
            d=ray.dot(n)
            if d<.025:continue
            w=d*(1+.51*ray.z-.24*ray.x)
            q,no,k,dist=tree.ray_cast(p,ray,.186)
            if q:occ+=w*(1-dist/.186)**1.43
            total+=w
        vals.append(occ/(total+.001))
    return np.array(vals)
def bake(obj,boxes,scale=1):
    global H,C,G
    H=loadimage('head.png');C=loadimage('concept.png');G=loadimage('gloves.png')
    m=obj.data
    uv=np.array([l.uv[:] for l in m.uv_layers.active.data]).reshape(-1,3,2)*[1024,-1024]+[0,1024]
    indices=np.array([p.vertices[:] for p in m.polygons])
    attr=np.array([(*v.co,*v.normal) for v in m.vertices])*[1000,-1000,1000,1,-1,1]
    ao=ambient(m)
    labels=np.array([k.value for k in m.attributes['cloth'].data])
    img=np.zeros((1024,1024,3),'f')
    mask=np.zeros((1024,1024),bool)
    for j,(key,(l,t,w,h)) in enumerate(boxes.items()):
        pick=labels==j
        corners=(uv[pick]-[l,t])*scale
        vtx=indices[pick]
        buf=np.zeros((h*scale,w*scale,7),dtype='f')
        for pts,ix in zip(corners,vtx):
            L,T=np.maximum(np.floor(pts.min(0)).astype(int),0)
            R,B=np.minimum(np.ceil(pts.max(0)).astype(int),[w*scale,h*scale])
            a,b=pts[1:]-pts[0]
            det=a[0]*b[1]-a[1]*b[0]
            if abs(det)<.00001:print('zero UV',key,ix);continue
            Y,X=np.mgrid[T:B,L:R]
            dx=X+.5-pts[0,0];dy=Y+.5-pts[0,1]
            u=(dx*b[1]-dy*b[0])/det
            v=(dy*a[0]-dx*a[1])/det
            good=(u>=-1e-6)&(v>=-1e-6)&(u+v<=1.000001)
            p,q,r=np.column_stack((attr[ix],ao[ix]))
            buf[Y[good],X[good]]=p+u[good,None]*(q-p)+v[good,None]*(r-p)
        yy,xx=np.where(buf[:,:,2]!=0 if key=='face' else np.any(buf!=0,axis=2))
        rgb=colour(key,(xx+.5)/(w*scale),(yy+.5)/(h*scale),*buf[yy,xx,:6].T)
        # Spend the deepest shadows inside curls and under folded cloth.
        k=.30 if key in ['face','bob'] else .56
        rgb*=1-k*buf[yy,xx,6:]*[.975,1.057,1.08]
        canvas=np.zeros((h*scale,w*scale,4),'f');canvas[yy,xx,:3]=rgb;canvas[yy,xx,3]=1
        rows=canvas.reshape(h,scale,w,scale,4).mean((1,3))
        img[t:t+h,l:l+w]=rows[:,:,:3]/np.maximum(.001,rows[:,:,3:])
        mask[t:t+h,l:l+w]=rows[:,:,3]>0
    print('atlas use',round(mask.mean(),4))
    return expand(img,mask,9)
def material(obj,arr,quality=92):
    im=bpy.data.images.new('Berthe',width=1024,height=1024,alpha=False)
    im.colorspace_settings.name='sRGB'
    rgba=np.ones((1024,1024,4),'f')
    rgba[:,:,:3]=np.clip(arr[::-1]/255,0,1)
    im.pixels.foreach_set(rgba.ravel())
    im.filepath_raw=os.path.abspath('tmp/berthe.jpg')
    im.file_format='JPEG'
    path=im.filepath_raw
    for q in range(quality,65,-1):
        im.save(quality=q)
        if os.stat(path).st_size<259990:break
    print('jpeg',q,os.stat(path).st_size)
    bpy.data.images.remove(im)
    im=bpy.data.images.load(path,check_existing=False)
    mat=bpy.data.materials.new('body')
    mat.use_nodes=True
    mat.use_backface_culling=True
    tree=mat.node_tree
    tex=tree.nodes.new('ShaderNodeTexImage');tex.image=im
    tree.links.new(tex.outputs[0],tree.nodes.get('Principled BSDF').inputs['Base Color'])
    tree.nodes.active=tex;obj.data.materials.append(mat)
def cloth(c):
    return c*[.89,1.06,1.19]+[1,6,12]
def leather(c):
    return c*[1.04,1.029,1]+[5,1,3]
def clothes(name,u,v,x,d,z,nx,ny,nz):
    light=(.966-.096*nx+.057*ny+.102*nz)
    sign=-1 if name.endswith('-1') else 1
    if name=='scarf':
        a=abs(u-.5)*2
        # skin under chin and bob
        neck=skin(H(460+np.sin((u-.5)*pi*2)*143,770+v*171+6*np.cos(4*pi*u)))
        neck*=((.52+.46*fade(v,.09,.32))*(.65+.35*fade(a,.63,.22)))[:,None]
        # scarf. cut on bias
        t=a*2
        l=bend(t,0,0,.26,61,.51,100,.75,111,1,129,1.25,119,1.55,88,1.78,50,2,0)
        h=bend(v,.304,274,.46,282,.64,307,.856,347,1,375)
        h-=fade(v,.47,1)*bend(t,0,0,.24,38,.42,65,.78,86,1,94,1.25,85,1.69,62,2,44)
        fl=282+(l*(.89+.11*fade(v,.59,.82)))*np.sign(u-.5)
        h=np.maximum(h,282-13*fade(t,.15,.47))
        fr=C(fl,h)
        rear=C(1279+l*np.sign(u-.5)*.78,np.maximum(265,h-3))
        silk=C(275+36*np.sin(t*11),289+v*27)
        fr=lerp(fr,silk,fade(t,.69,.935))
        rear=lerp(rear,silk,fade(t,1.41,1.16))
        scarf=lerp(fr,rear,fade(t,.957,1.12))
        scarf*=([1.12,1.104,1.06]*((1-.28*fade(v,.94,1)-.4*fade(v,.46,.335))*(1+.12*nz-.13*nx))[:,None])
        return lerp(neck,scarf,fade(v,.36,.386))
    if name=='coat':
        # Separate projections of centre-front panel, intact patches and back yoke.
        a=(u%0.5-.25)*2*pi
        t=abs(a)/(pi*.5)
        T=np.sign(a)
        h=bend(v,0,298,.142,376,.282,436,.362,460,.388,466,.409,472,.503,515,.522,523,.635,570,.845,686,.965,754,.985,758,1,761)
        h+=fade(v,.145,0)*bend(t,0,96,.21,58,.39,20,.56,0,1,0)
        w=bend(h,298,146,377,141,450,134,490,138,535,162,660,194,760,205)
        width=(.93*np.sin(abs(a))+.07*t)*w
        f=280+T*width
        ref=C(np.clip(f,150,406),np.maximum(h,394-115*fade(width,0,100)))
        ref=lerp(ref,C(280+40*np.sin(a),385+v*112),fade(h,395,377)*fade(width,64,44))
        # clean the side under paper and under arms by sampling the other panel
        left=C(np.maximum(82,274-width),h)
        ref=lerp(ref,left,fade(f,349,360)*fade(h,418,428))
        ref=lerp(ref,left,fade(h,527,551)*fade(width,37,87))
        rear=C(1278+T*width,h-fade(v,.14,0)*35*fade(t,.6,0)+3-16*fade(h,700,758))
        rear=lerp(rear,C(1279+T*92+12*np.sin(a*12),np.minimum(743,h)),fade(width,106,125)*fade(h,462,471))
        # sides shaded blue cloth and belt
        twill=C(1212+35*np.sin(13*a+v*1.45),537+np.mod((h-512)*.79,147))
        denim=C(1214+34*np.sin(15*a+.61),551+np.mod(h*.79,142))
        side=lerp(twill,denim,.36+np.sin(a*6)*.21)
        side=lerp(side,C(1291+31*np.sin(13*a),bend(h,680,687,761,750)),fade(h,686,701))
        side=lerp(side,C(233+9*np.sin(a*12),h),fade(h,465,471)*fade(h,523,515))
        # prevent intrusions from the gloves
        ref=lerp(ref,side,fade(t,.52,.69)*fade(h,474,462))
        ref=lerp(ref,side,fade(t,.63,.749)*fade(h,545,526))
        rear=lerp(rear,side,fade(t,.55,.735)*fade(h,526,462))
        panel=lerp(ref,rear,fade(u,.495,.505))
        # carry patches around hips, leave a broad side gusset
        f2=C(275-bend(t,0,0,.328,91,.5,130,.715,151,.834,158,.96,164),h)
        panel=lerp(panel,f2,fade(h,536,556)*fade(h,704,694)*fade(t,.28,.4)*fade(u,.5,.49))
        panel=lerp(panel,side,fade(t,.53,.68)*fade(u,.5,.51)*fade(h,503,533))
        panel=lerp(panel,C(207+58*np.sin(a),bend(h,693,693,756,745)),fade(h,699,713)*fade(t,.456,.61))
        panel=lerp(panel,side,fade(t,.74,.85))
        panel=lerp(panel,side,fade(t,.585,.682)*fade(h,461,479)*fade(h,537,521))
        panel=lerp(panel,C(281+96*np.sin(a),383+v*121),fade(h,404,388)*fade(width,53,32)*fade(u,.5,.49))
        panel=lerp(panel,side,fade(t,.484,.575)*fade(h,434,453)*fade(h,552,524))
        panel=lerp(panel,C(1276+109*np.sin(a),313+v*331),fade(u,.5,.55)*fade(t,.299,.11)*fade(v,.18,.07))
        c=cloth(panel)
        c=lerp(c,cloth(side),fade(panel[:,1],135,179)*fade(panel[:,2],133,170)*fade(t,.55,.75))
        c=lerp(c,panel*[1.106,1.092,1.04],fade(panel[:,0]-panel[:,2],5,31))
        edge=fade(v,.966,1)
        shadow=bell(x-169-.16*(z-807),52)*fade(d,0,128)*fade(z,589,650)*fade(z,993,954)
        c*=((1-.135*t**2-.37*edge-.205*fade(v,.103,0)-.38*shadow-.15*bell(h-524,12))*(.99+.058*ny-.105*nx+.072*nz))[:,None]
        c*= (1-.09*np.sin(a*13+v*2)*fade(h,512,665)+.052*np.cos(a*27+v*3)*fade(h,524,653))[:,None]
        # Add cast shadow at the stitched armhole and under the waist.
        c*= (1-.29*fade(t,.35,.63)*bell(v-.273,.127)-.078*bell(h-517,19))[:,None]
        c=lerp(c,cloth(C(1240+22*np.sin(x/43),587+32*np.sin(z/56)))*.73,fade(t,.371,.575)*bell(v-.285,.068))
        return c*1.083
    if name.startswith('arm'):
        # rolled canvas cuffs, burnished gauntlet and fingers
        a=(u-.5)*2*pi;ang=np.sin(a);w=np.cos(a)
        h=bend(v,0,298,.074,321,.15,347,.205,374,.24,390,.26,400,.31,425,.357,454,.385,466,.445,483,.493,494,.532,513,.603,539,.63,548,.68,556,.747,594,.825,625,.89,656,.959,676,1,681)
        # sleeve cloth, includes rolled folds
        x1=719+np.sin(a-.38)*31
        sleeve=cloth(C(x1,bend(v,0,302,.074,324,.15,356,.205,371,.26,392)-8*ang))
        seam=cloth(C(1191+np.sin(a*1.45)*12,348+32*fade(v,0,.147)))
        sleeve=lerp(sleeve,seam,fade(v,.104,.013))
        sleeve=lerp(sleeve,cloth(C(691+29*np.sin(3*a),363+27*np.sin(v*16))),fade(ang,-.32,-.69)*fade(v,.123,.084)*.77)
        # piping of set-in sleeve
        sv=.055-.021*np.sin(a)+.011*np.cos(2*a)
        sleeve*= (1-.26*bell(v-sv,.007)+.119*bell(v-sv-.011,.008))[:,None]
        cuff=C(732+39*np.sin(a),bend(v,.24,407,.26,411,.31,426,.357,437,.385,442)+4*np.sin(a)**2)
        cuff*=((.76+.31*bell(v-.28,.058))*(1-.29*fade(v,.343,.38)))[:,None]
        bare=skin(C(73+24*np.sin(a-.075),bend(v,.368,448,.412,464,.493,492)))
        bare*=((.71+.35*bell(v-.426,.068))*(1-.11*fade(v,.456,.489)))[:,None]
        sleeve=lerp(sleeve,cloth(C(1240+22*np.sin(x/43),587+32*np.sin(z/56)))*.85,fade(v,.123,.005)*fade(ang,-.089,-.542))
        c=lerp(sleeve,cuff,fade(v,.246,.254))
        c=lerp(c,bare,fade(v,.372,.381))
        # painted gauntlet around wrist
        gh=bend(v,.48,23,.493,32,.532,64,.593,135,.617,159,.64,179,.68,215,.747,327,.825,413,.89,505,.959,604,1,650)
        cuff=G(824+161*np.sin(a+.63),gh+11*np.sin(a)**2)
        B=np.arccos(np.clip(np.cos(a+.24),-1,1))/pi
        l=bend(B,0,981,.12,954,.35,864,.52,789,.75,690,.92,651,1,634)
        palm=G(1791+(l-798)*.92,gh)
        back=G(l,gh)
        hand=lerp(back,palm,fade(ang,-.04,-.66))
        edge=G(276+111*np.sin(a+.42),gh-25)
        lo=G(1336+70*np.sin(a),gh)
        hand=lerp(hand,edge,fade(B,.224,.098)*fade(v,.834,.74))
        hand=lerp(hand,lo,fade(B,.839,.98))
        hand*=((1-.213*fade(ang,-.18,-.7))*(1-.19*fade(v,.9,1)))[:,None]
        hand*= (1-.34*bell(B-.308,.026)*fade(gh,405,512)-.122*fade(gh,421,442)*bell(B-.556,.022))[:,None]
        g=lerp(cuff,hand,fade(v,.621,.645))
        g*=((1.135-.30*bell(v-.634,.031))*(1-.1*fade(v,.548,.494)))[:,None]
        c=lerp(c,leather(g),fade(v,.47,.483))
        return c*((light+.036)*(1-.14*fade(v,.143,0)+.09*bell(v-.12,.052)-.275*fade(ang,-.21,-1)*fade(v,.71,.25)))[:,None]
    if name.startswith('thumb'):
        h=bend(v,0,221,.35,335,.7,454,.88,514,1,566)
        c=G(182+41*np.sin(2*pi*u+1.5)-6*v,h)
        c=lerp(c,G(167+45*np.sin(2*pi*u),483+44*v),fade(v,.681,.889))
        return leather(c)*((.77+.30*bell(v-.52,.38))*light)[:,None]
    if name.startswith('tips'):return leather(G(812-171*(u-.5),552+75*v))*.64
    if name.startswith('leg'):
        a=abs(u-.5)*2
        ang=(u-.5)*2*pi
        h=bend(v,0,758,.09,771,.178,802,.251,832,.296,841,.335,852,.475,885,.52,893,.606,905,.691,919,.765,946,.829,970,.867,978,.963,1002,1,1005)
        trouser=C(165+50*np.sin(ang),h*.79+163)
        trouser*=((1.17-.42*fade(v,.128,0)-.26*fade(v,.198,.264)))[:,None]
        cuff=C(163+61*np.sin(ang),bend(v,.251,834,.296,839,.335,847,.475,873,.52,881)+11*fade(a,.08,.41))
        rear=C(1167+58*np.sin(ang),bend(v,.251,834,.296,841,.335,850,.475,882,.52,891))
        cuff=lerp(cuff,rear,fade(a,.426,.64))
        cuff*=(1-.28*fade(v,.477,.517))[:,None]
        mid=C(165+42*np.sin(ang),893+fade(v,.49,.64)*23)
        roll=lerp(cuff,mid,fade(v,.484,.506))
        c=lerp(trouser,leather(roll),fade(v,.262,.279))
        # toe cap around to welt and backstay
        toe=C(148+42*np.sin(ang),bend(v,.53,888,.606,901,.691,922,.765,946,.83,970)+5*fade(a,.12,.37))
        side=C(bend(a,.09,852,.28,813,.42,758,.59,708,.81,657,.99,643),bend(v,.53,900,.606,909,.691,925,.765,948,.83,973)-10*bell(a-.55,.105))
        back=C(1160-53*np.sin(ang),np.maximum(906,h))
        toe=lerp(toe,C(147+42*np.sin(ang),941+15*np.sin(ang*3+.3)-.155*(z-108)),.35*bell(v-.721,.051))
        cap=lerp(toe,side,fade(a,.25,.368))
        cap=lerp(cap,back,fade(a,.655,.796))
        c=lerp(c,leather(cap),fade(v,.586,.666))
        # edge stitching and dust on sole
        welt=C(145+68*np.sin(ang),bend(v,.819,968,.829,972,.867,980,.961,995,1,1000))
        w=(u*18)%1
        welt*=((1-.45*fade(v,.873,.942)*fade(abs(w-.5),.19,.08)-.19*fade(v,.961,1)))[:,None]
        c=lerp(c,welt,fade(v,.815,.84))
        stitch=bell(v-.454,.0048)*fade(np.sin(u*2*pi*31),-.57,.04)
        c+=stitch[:,None]*[81,59,36]
        c*= (1-.2*bell(v-.475,.009)-.12*bell(v-.686,.039)*fade(a,.482,.23))[:,None]
        return c*((light+.016)*(1-.13*fade(v,.607,.511)*fade(v,.445,.531)))[:,None]
    if name.startswith('sole'):
        return C(137+53*(u-.5),985+10*v)*(.49+.19*fade(np.cos(v*38+abs(u-.5)*6),0,.24))[:,None]
    if name=='plan':
        t=(u-.5)*2*pi
        h=bend(v,0,441,.05,452,.382,514,.411,524,.548,545,.585,553,.951,613,1,618)
        c=C(403+16*np.sin(t)-.173*(h-440),h+4*np.sin(t))
        # leather strap around map
        ox=389+25*np.sin(t)
        strap=C(ox,522+np.sin(t)*4+24*fade(v,.395,.57))
        c=lerp(c,strap,fade(v,.379,.401)*fade(v,.583,.56))
        return c*((1.05-.21*nx+.14*ny-.16*fade(ny,.4,-.45)-.31*bell(v-.583,.028)))[:,None]
    if name.startswith('paper'):
        f=u-.5;g=v-.5
        t=np.hypot(f,g);r=(t*4.9+np.arctan2(g,f)/(2*pi))%1
        return C(387+u*13,469+v*16)*((.52+.5*fade(t,.036,.179))*(1-.44*fade(r,.73,.942)+.17*fade(r,.31,.06)))[:,None]
    raise KeyError(name)
