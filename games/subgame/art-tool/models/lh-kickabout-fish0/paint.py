import numpy as np, bpy, math, os, shape as geo
from collections import Counter
def save(pic,name,jpg=False):
    sc=bpy.context.scene
    h,w,_=pic.shape
    im=bpy.data.images.new('art',width=w,height=h,alpha=False,float_buffer=False)
    im.pixels.foreach_set(np.concatenate([np.clip(pic[::-1]/255,0,1),np.ones((h,w,1))],axis=-1).astype('f').ravel())
    im.update()
    path=os.path.abspath('tmp/'+name+('.jpg' if jpg else '.png'))
    if jpg:
        sc.render.image_settings.quality=98
        sc.render.image_settings.file_format='JPEG'
        sc.render.image_settings.color_mode='RGB'
        sc.view_settings.view_transform='Standard'
        im.save_render(path,scene=sc)
    else:
        im.filepath_raw=path; im.file_format='PNG'; im.save()
    bpy.data.images.remove(im)
    return path
def bake(ob,attr,finish):
    me=ob.data
    uv=np.array([l.uv[:] for l in me.uv_layers.active.data])
    uv[:,1]=1-uv[:,1]
    me.calc_loop_triangles()
    tris=np.array([t.vertices[:] for t in me.loop_triangles])
    faces=np.array([t.polygon_index for t in me.loop_triangles])
    tuv=uv[[t.loops[:] for t in me.loop_triangles]]
    N=1024
    def raster(n):
        pix=np.full((n,n),-1,'i')
        bc=np.zeros((n,n,3),'f')
        error=[]; areas=[]
        for ix,(a,b,c) in enumerate(tuv*n-.5):
            x,y=np.floor(np.minimum(np.minimum(a,b),c)).astype(int).clip(0,n-1)
            u,v=np.ceil(np.maximum(np.maximum(a,b),c)).astype(int).clip(0,n-1)
            dx,dy=b-a; ex,ey=c-a
            area=dx*ey-dy*ex
            if area>=0: areas.append(geo.I[faces[ix]])
            if abs(area)<.000001:continue
            px=np.arange(x,u+1)-a[0];py=np.arange(y,v+1)[:,None]-a[1]
            i=(px*ey-py*ex)/area; j=(py*dx-px*dy)/area
            good=(i>=0)&(j>=0)&(i+j<=1)
            q=pix[y:v+1,x:u+1]
            if ((q>=0)&good).any():
                double=(q>=0)&good&(i>.00001)&(j>.00001)&(i+j<.99999)
                if double.any():error.append((geo.I[faces[ix]],int(faces[ix]),int(faces[q[double][0]]),int(double.sum())))
            q[good]=ix
            bc[y:v+1,x:u+1][good]=np.column_stack((1.-i[good]-j[good],i[good],j[good]))
        print('UV',np.round((pix>=0).mean(),4),'flipped',Counter(areas),'overlaps',len(error),error[:30])
        if finish and (areas or error):raise ValueError('Invalid UV layout')
        return pix,bc
    pix,bc=raster(N)
    good=pix>=0
    if not finish:
        out=np.zeros((N,N,3))
        colors={k:np.random.default_rng(i).uniform(45,240,3) for i,k in enumerate(dict.fromkeys(geo.I))}
        out[good]=np.array([colors[geo.I[i]] for i in faces])[pix[good]]*(.3+.7*np.minimum(1,bc[good].min(1)*20))[:,None]
        save(out,'uv')
        return
    if not good.any(): raise ValueError('Missing UV coverage')
    return texture(ob,pix,bc,attr,faces,tris)
def sat(t):return np.clip(t,0.,1.)
def smooth(a,b,t):
    f=sat((t-a)/(b-a))
    return f*f*(3-2*f)
def g(x):return np.exp(-x*x)
def lerp(a,b,t):return a+(b-a)*t
def blend(a,b,t):return a+(b-a)*np.asarray(t)[...,None]
def mul(c,s):return c*np.asarray(s)[...,None]
def add(c,s):return c+np.asarray(s)[...,None]
def col(x):return np.array(x,dtype='f')
def art_read():
    global art
    im=bpy.data.images.load(os.path.abspath('concept.png'))
    art=np.empty(2048*768*4,'f')
    im.pixels.foreach_get(art)
    art=art.reshape(768,2048,4)[::-1,:,:3]*255

def art_sample(u,v):
    u=np.asarray(u);v=np.asarray(v)
    i=u.astype(int);j=v.astype(int)
    return blend(blend(art[j,i],art[j,i+1],u-i),blend(art[j+1,i],art[j+1,i+1],u-i),v-j)
def shade(tag,p,n,a,oc):
    x,y,z=p.T
    nx,ny,nz=n.T
    h=np.abs(x);sg=np.sign(x)
    t,u,v,r,_,_=a.T
    cos=np.cos;sin=np.sin
    sample=art_sample
    # Warm zenith and reflected light, cooler occluded recesses
    key=-ny*.29+nz*.83-nx*.18
    bright=.97+.20*key+.085*g((key-.7)/.38)-.055*ny
    rim=.25*g((ny-.44)/.2)
    base=col([255,0,110])+x[:,None]*0
    light=1.
    if tag in ('face','ear','nose','band','crown','knot','tail','nape'):
        X=x/2.66;H=h/2.66;Y=y/2.41-2;Z=24+(1694.42492-z)/2.38
        if tag in ('face','nose','ear','nape'):
            # controlled reprojection of the expression, both profile and front
            right=np.interp(Z,[92,110,135,150,160,176,190,202,213,220,226,230],[61,60,53,51,51,51,56,54,43,26,9,4])
            left=np.interp(Z,[92,110,135,150,160,176,190,202,213,220,226,230],[65,64,53,51,51,54,56,54,43,26,9,4])
            xf=516.65+np.clip(X,-left,right)
            vf=Z-1.6*smooth(112,97,Z)
            vf=np.clip(vf,98.5,225.)
            face=sample(xf,vf)
            # Blend to a clean temple beyond the eyebrow tails.
            beard=sample(973+np.clip(Y*.34,-18,18),np.clip(195+(Z-175)*.51,196,217))
            face=blend(face,beard,smooth(212,228,Z)*smooth(-81,-43,Y))
            # tapered hair at the nape
            vh=np.clip((Z-133)*.90+130,128,188)
            wh=np.interp(vh,[119,136,152,166,187,201],[57,58,54,45,27,12])
            back=sample(1525+np.clip(-X*.89,-wh,wh),vh)
            hair=sample(1525-X*.67,np.clip(138+.56*(Z-140),131,165))
            # Continuous sideburn behind ear root and distinct jawline
            sideburn=sample(1510+np.clip((Y+25)*.73,-18,13),np.clip(136+.91*(Z-115),131,171))
            sideburn=blend(sideburn,hair,smooth(-18,12,Y))
            beard0=sample(975+np.clip((Y+54)*.64,-15,25),np.clip(187+(Z-174)*.62,190,210))
            clear=sample(560+np.clip(.15*(Y+43),-.8,1.1),np.clip(Z,104,172))
            clear=blend(clear,col([225,115,57]),.27)
            clear=blend(clear,beard0,smooth(167,176,Z))
            temple=-46-6*smooth(131,103,Z)+1.1*sin(Z*.27)
            side=blend(clear,sideburn,smooth(temple-3,temple+1,Y))
            side=blend(side,beard0,smooth(162,183,Z)*smooth(11,-31,Y))
            face=blend(face,side,smooth(-57,-44,Y))
            face=blend(face,sideburn,smooth(50,53,H)*smooth(152,144,Z)*smooth(-61,-50,Y))
            face=blend(face,back,smooth(-12,38,Y))
            face=blend(face,beard0,smooth(168,192,Z)*smooth(-74,-53,Y)*smooth(10,-19,Y))
            face=blend(face,hair*.79,smooth(182,200,Z)*smooth(-25,6,Y))
            face=blend(face,beard0,smooth(173,191,Z)*smooth(-72,-48,Y)*smooth(4,-18,Y)*.6)
            face=blend(face,col([62,30,31]),.29*smooth(118,110,Z)*smooth(-56,-3,Y))
            if tag=='ear':
                ear=sample(578+np.clip((H-62)*.94,-7,8),np.clip(Z,141,173))
                ea=sample(1033+np.clip((H-64)*1.07,-10,12),np.clip(Z,139,172))
                rim=face
                face=blend(ear,ea,.73)
                face=blend(face,col([219,111,62]),smooth(-.14,.73,ny)*.93)
                falloff=np.sqrt(((Y+25)/19)**2+((Z-158)/20)**2)
                face=blend(face,rim,smooth(.69,.99,falloff)*smooth(63,55,H))
                face=blend(face,rim,smooth(61,55,H)*.46)
                light=.95+.22*key-.08*g((H-58)/2)
            elif tag=='nose':
                tip=sample(517+X*.90,np.clip(Z,144,167))
                face=blend(face,tip,smooth(-73,-87,Y)*smooth(143,148,Z))
                light=.96+.11*key
            elif tag=='nape':
                face=blend(col([168,81,48]),col([66,32,29]),smooth(1,25,u+H*.7-Y*.8-14)+0*X)
                face=blend(face,hair*.75,smooth(219,206,Z))
                light=.95+.12*key
            else:
                light=.99+.09*key-.1*smooth(195,221,Z)-.15*g((u-12)/1.2)
            base=face
        if tag in ['knot','band','tail']:
            a0=np.arctan2(X,-Y)
            ht=sat((u-13)/3)
            band=.5+np.sin(12*a0+.77+.42*np.sin(2*a0)+.5*ht)*6
            if tag=='tail':
                ht=(Y+42)/15
                band=(2.12-u+.13*sin(t*1.3))*5
            if tag=='knot':
                ht=sat((102-Z)/19)
                band=sin((Y+30)/6)
            base=blend(col([253,239,209]),col([83,145,207]),sat(band))
            grain=1.8*sin(42*ht+2*cos(12*a0))
            light=.74+.205*ht+.18*nz-.09*ny+.08*g((ht-.71)/.21)-.1*g(ht/.18)
            if tag=='tail':light=1+.13*key-.2*g(u/.9)
            if tag=='knot':light=.87+.19*key
            base=add(base,grain+3*sin(Y+Z*.65))
        if tag=='crown':
            # Highlights and shadow valleys follow the sweep of the sculpt
            front=sample(511+np.clip(X*.95,-46,47),np.clip(49+(Z-48)*.66+X*.045,43,71))
            back=sample(1525-X*.78,np.clip(56+(Z-56)*.64,51,95))
            side=sample(1521+Y*.65,np.clip(60+(Z-60)*.61+Y*.26,52,91))
            base=blend(front,back,smooth(-26,26,Y))
            base=blend(base,side,.92*smooth(38,64,H))
            base=blend(base,side,smooth(75,119,base[:,2]))
            cap=sample(1524-X*.69,65+Y*.29)
            base=blend(base,cap,smooth(.28,.92,nz)*smooth(67,34,Z))
            # slender brush strokes across locks
            strand=np.arctan2(X,-Y)+Z*.008
            light=.94+.26*key+.058*cos(strand*19+sin(strand*6))+.025*sin(strand*76)-.25*smooth(1.3,0,u)
    if tag in ['collar','neck']:
        base=blend(col([194,94,57]),col([244,162,92]),.2+.4*key-.25*ny)
        light=.94-.21*smooth(1186,1223,z)
        strap=smooth(-71,-41,y)
        cord=blend(col([203,139,81]),col([255,229,183]),.3+.7*g((z-1188)/8))
        base=blend(base,cord,strap*smooth(1204,1199,z))
        if tag=='collar':
            base=blend(base,col([182,97,58]),(1-strap)*.87)
            light-=.12*g((z-1195)/8)
    if tag in ['shirt','belt','bib','pants']:
        # Bib seam and adjustable straps
        w=np.interp(z,[760,809,850,887,947,998,1058],[132,131,128,125,120,116,113])
        v0=np.interp(z,[750,782,824,1058,1071,1158,1190],[434,417,386,283,278,236,222])
        f=np.interp(v0,[282,337,389,420,435],[51,56,62,65,67])
        xb=517+x/w*f
        bib=sample(517+np.clip(xb-517,-f+1,f-1),np.minimum(v0,422))
        if tag=='bib':
            base=bib;light=1+.08*key-.14*smooth(.92,1,h/w)
            # brighten the two inks in the printed badge
            ink=g((v0-372)/33)*smooth(51,85,base[:,0])
            base=add(base,ink*22)
            base=blend(base,col([40,42,60]),smooth(3.9,2.4,((v0-369.5)**2+(xb-489)**2)**.5))
            base=blend(base,col([255,251,226]),smooth(1.7,.54,((v0-368.7)**2+(xb-488.2)**2)**.5))
        if tag=='shirt':
            side=sample(1525+np.clip(-x*.31,-62,62),np.clip(v0,242,383))
            front=sample(517+np.clip(x/2.36,-73,73),np.clip(v0,234,278))
            front=blend(front,col([230,150,35]),smooth(147,188,front[:,2])*smooth(73,38,h))
            golden=sample(1526+np.clip(x*.34,-64,64),np.clip(v0,244,380))
            front=blend(front,golden,smooth(276,283,v0))
            front=blend(front,bib,smooth(279,283,v0)*smooth(1.08,.99,h/w))
            front=blend(front,col([131,51,28]),.28*g((h-w-3)/5)*smooth(278,284,v0))
            base=blend(front,side,smooth(-115,12,y))
            base=blend(base,golden,smooth(-130,-56,y)*smooth(8,0,y)*.5)
            cord=abs(h-np.interp(y,[-145,-98,-44,-12,36,56,78],[95,84,77,77,70,58,0]))
            cord=np.where(y>57,abs(np.sqrt(x*x+y*y)-82),cord)
            mask=smooth(1110,1156,z)*smooth(-126,-82,y)
            base=mul(base,1-.32*g((cord-14)/6)*mask)
            base=blend(base,blend(col([211,161,109]),col([255,233,191]),g(cord/8)),smooth(14,10,cord)*mask)
            light=.97+.14*key-.19*smooth(143,180,h)*smooth(862,962,z)*smooth(1120,980,z)
            light-=.16*g((z-827)/15)
            light-=.09*g((z-1146)/44)*g(x/98)
            light-=.18*g((z-1180)/28)*smooth(134,64,h)
            base=blend(base,col([244,149,20]),.48*g((z-1005)/38)*smooth(101,140,h))
        if tag=='belt':
            strap=sample(1460+23*(.5+.5*cos(x*.017)),np.clip(405-(z-775)*.38,386,405))
            strap=blend(strap,col([233,175,119]),.24)
            strap=mul(strap,1-.105*g((z-789-2*sin(y*.041))/6)+.093*g((z-805)/8))
            base=blend(strap,bib,smooth(-121,-138,y))
            base=blend(base,sample(517+np.clip(xb-517,-64,64),np.clip(v0,389,422)),smooth(-90,-144,y)*smooth(1.03,.98,h/w))
            light=1+.17*key
        if tag=='pants':
            V=np.interp(z,[315,360,391,473,605,771],[605,586,571,533,469,404])
            dx=h-102
            U=1487+np.clip((-dx)*.34,-31,30)
            base=sample(U,np.clip(V,474,602))
            base=blend(base,sample(1479+dx*.23,510+sin(dx*.02)*20),.9*smooth(438,403,V))
            knee=np.sin((z-340+13*sin(dx*.035+sg)+y*.18)/12)*g((z-376)/53)
            light=1.06+.16*key+.1*knee-.17*g((h-19)/37)
            light-=.3*smooth(0,-90,y)*smooth(350,415,z)
            light-=.3*g((z-324)/15)
            light-=.22*g((y+3)/4)*smooth(120,166,h)
            light-=.22*g((y+109)/13)*smooth(363,447,z)
        if tag in ['belt','shirt','pants']:
            vb=396-(z-797)/2.38
            ub=1525-x/2.38
            bow=sample(np.clip(ub,1461,1587),np.clip(vb,366,479))
            # mask bow and shadows
            mask=smooth(13,62,y)*smooth(120,99,h)*smooth(376,383,vb)*smooth(474,465,vb)
            mask*=np.maximum(smooth(427,416,vb),smooth(93,57,h))
            mask*=smooth(476,466,vb)
            if tag=='pants':
                mask*=smooth(395,405,vb)
            if tag=='shirt':
                mask*=smooth(371,384,vb)
            base=blend(base,bow,mask)
            if tag=='belt':
                light+=.085*g((z-778)/7)-.108*g((z-786)/5)
                light-=.13*smooth(809,824,z)
            if tag=='shirt':
                light-=.12*g((z-825)/10)
    if tag in ['flap','lap']:
        if tag=='lap':
            w=np.interp(z,[527,595,654,714,751,768,782],[158,161,161,152,145,137,132])
            inside=np.interp(z,[527,595,654,742],[11,6,0,0])
            t=sat((h-inside)/(w-inside))
        vf=np.interp(z,[385,472,584,681,741,782],[557,518,479,454,434,417])
        left=445+np.clip((557-vf)*.13,0,20)
        right=601-np.clip((557-vf)*.13,0,20)
        gap=2+sat((vf-477)/80)*8
        xf=np.where(x<0,lerp(522-gap,left,t),lerp(522+gap,right,t))
        base=sample(xf,vf)
        rev=smooth(-.42,.5,ny) if tag=='flap' else 0
        base=blend(base,col([37,60,103]),rev*.82)
        if tag=='flap':
            base=blend(base,col([37,34,57]),smooth(-126,-105,y)*smooth(425,516,z))
            base=blend(base,col([36,34,59]),smooth(-96,-81,y))
        light=1.045+.18*key-.18*rev+.062*sin(t*9+z*.014)+.05*cos(t*15+sg)
        seam=np.minimum(t+smooth(627,715,z),1-t)
        light-=.39*g(t/.04)*smooth(726,650,z)
        light-=.2*g((seam-.074)/.024)
        light+=.15*g((seam-.034)/.035)
        base=blend(base,col([221,177,113]),.68*g((seam-.052)/.015)*smooth(-.61,-.12,sin(z*.46))*(1-rev))
    if tag in ['sleeve','roll','forearm','glove','digit']:
        # soft cotton, roll and skin tones
        if tag=='sleeve':
            T=((h-199.5)*.594+(1101.6-z)*.804)
            U=((h-199.5)*.804-(1101.6-z)*.594)
            sx=598+T*.235+U*.322;sy=266+T*.304-U*.233
            sy=np.clip(sy,251+np.maximum(0,sx-601)*1.12,329-.60*(sx-610))
            cloth=sample(np.clip(sx,595,642),np.clip(sy,259,309))
            cloth=blend(cloth,col([255,173,31]),smooth(108,155,cloth[:,2]))
            cloth=blend(cloth,col([255,182,18]),smooth(610,581,sx)*.82)
            base=blend(cloth,col([255,175,29]),.41)
            base=blend(base,col([255,181,24]),smooth(91,58,T)*.39)
            light=.96+.24*key+.08*sg*nx-.2*g((T-231)/32)
            light-=.16*g((T+U*.24+4)/6)
            light-=.17*g((T-215)/22)
            light-=.1*g((U+87)/26)
            light+=.06*g((T+U*.24-3)/5)
            light-=.085*g((T-190-U*.19)/16)
            light+=.065*g((T+U*.28-5)/7)
            light-=.15*g((T-154+U*.48+16*sin(y*.03))/16)
            light+=.12*g((T-177+U*.48+16*sin(y*.03))/19)
            light-=.08*g((T-138-U*.27+8*sin(y*.05))/12)*smooth(18,69,U)
            light-=.08*g((T-82+U*.15)/8)*smooth(-40,-80,U)
        if tag=='roll':
            f=sat((t-232)/63)
            base=blend(col([251,178,62]),col([255,226,141]),sin(f*math.pi))
            light=bright-.18*g(f/.17)-.102*g((f-.43+.06*sin(y*.044))/.075)+.08*g((f-.58+.06*sin(y*.044))/.09)
        if tag=='forearm':
            base=blend(col([204,101,56]),col([255,181,111]),.66+.4*key)
            light=.98-.31*g((t-300)/22)-.16*g((t-397)/14)+.095*g((v+33)/21)*g((t-337)/46)
        if tag in ['glove','digit']:
            orange=blend(col([194,63,13]),col([255,134,21]),sat(.7+.5*key+.12*cos(v*.07)))
            base=orange
            seam=1-.18*g((t-454)/5)-.12*g((t-396)/5)+.13*g((t-445)/5)+.12*g((t-404)/4)
            light=seam*(1+.08*key+.05*nz)
            light-=.11*g((t-422-.09*v)/4)*g((u-43)/28)
            light-=.105*g((v+66)/7)*g((t-505)/35)
            light-=.16*g((t-468+u*.31)/6)*g(v/52)
            light+=.095*g((t-476+u*.31)/8)*g(v/52)
            if tag=='digit':
                light+=.065*g((t-562)/7)-.1*g((t-568)/4)
                light-=.13*(1-abs(nx))
            else:
                light+=.13*g((t-519-v*.18)/14)*sat(sg*nx)
                light-=.135*g((t-522)/13)*g(sin(.095*(v+23))/.43)
                light+=.08*g((t-501)/13)*g(sin(.095*(v+38))/.63)
                light-=.21*g((t-455)/4)
                light+=.085*g((t-440)/4)
                light+=.13*g((t-412)/8)*g((v+48)/12)
    if tag in ['boot','sole']:
        dx=h-105
        if tag=='sole':
            base=col([61,37,41])+x[:,None]*0
            light=.84-.26*g(np.sin((y-.42*np.abs(dx))/9)/.38)
        else:
            if len(p)==0:return base
            sky=sample(553+np.clip(dx*.338,-30,30),np.clip(608+(.292*(309-z)),610,631))
            V=np.interp(z,[27,51,81,115,176,243],[728,719,705,689,667,637])
            U=557+np.clip(dx*.303,-22,22)
            rubber=sample(U,V)
            side=sample(np.clip(1017+y*.43,934,1047),np.clip(V,638,725))
            rubber=blend(rubber,side,.88*smooth(.32,.85,np.abs(nx))*smooth(145,63,z))
            base=blend(rubber,sky,smooth(11,10.5,v))
            base=blend(base,col([72,44,43]),smooth(16.2,16.9,v))
            light=.975+.16*key-.17*g((z-239)/12)-.16*g((z-323)/22)
            light-=.20*g((v-17.8)/.44)
            light-=.19*g((y-5)/4)*smooth(250,175,z)*smooth(30,55,z)
            light-=.15*g((z-49+.067*y)/3)
            light+=.07*g((z-43+.067*y)/3)
            toe=y+127-(z-60)*.23+np.maximum(z-125,0)
            light-=.16*g(toe/4)*smooth(40,65,z)
            light+=.1*g((toe+6)/4)*smooth(40,65,z)
            light-=.06*g((z-159+12*sin(y/33))/6)
    base=mul(base,light)
    if tag in ['sleeve','shirt']:
        # Shade the seam in space so both sides receive the same painted folds.
        mask=smooth(.36,1.,r)
        if tag=='shirt':mask*=1-smooth(-84,-116,y)*smooth(119,102,h)
        shoulder=blend(col([219,122,17]),col([255,204,38]),sat(.43+.64*key+.17*sg*nx))
        shoulder=mul(shoulder,1-.14*g((z-1004)/32)+.055*g((z-1150)/54))
        T=((h-199.5)*.594+(1101.6-z)*.804)
        U=((h-199.5)*.804-(1101.6-z)*.594)
        shoulder=mul(shoulder,1-.15*g((T+U*.24+4)/6)+.1*g((T+U*.24-5)/7))
        base=blend(base,shoulder,.94*mask)
    base=mul(base,1-oc*(.47 if tag in ['face','nose','ear'] else .69))
    base+=np.column_stack([oc*6,oc*1.3,oc*6])
    # Light brush grain, with finer tooth for woven canvas
    base=add(base,1.45*sin(x*.81+sin(z*.16)+y*.07)*cos(z*.62+sin(x*.24)+y*.43))
    return np.clip(base,0,255)
def occlusion(ob):
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    me=ob.data
    tree=BVHTree.FromPolygons([v.co for v in me.vertices],[f.vertices[:] for f in me.polygons])
    out=[]
    for vert in me.vertices:
        n=vert.normal
        a=n.orthogonal().normalized(); b=n.cross(a)
        pos=vert.co+n*.002
        result=0.
        samples=64
        for i in range(samples):
            r=math.sqrt((i+.5)/samples)
            d=n*math.sqrt(1-r*r)+r*(a*math.sin(2.39996*i)+b*math.cos(2.39996*i))
            hit=tree.ray_cast(pos,d,.182)
            if hit[-1]!=None: result+=1.-math.sqrt(hit[-1]/.182)
        out.append(result/samples)
    return np.array(out)
def texture(ob,pix,bc,attr,faces,tris):
    art_read()
    me=ob.data
    oc=occlusion(ob)
    cloth={i for f in me.polygons if geo.T[f.index]=='shirt' for i in f.vertices}
    sleeve={i for f in me.polygons if geo.T[f.index]=='sleeve' for i in f.vertices}
    attr[list(cloth.intersection(sleeve)),3]=1
    vdata=np.column_stack((np.array([v.co[:] for v in me.vertices])*1000,np.array([v.normal[:] for v in me.vertices]),attr,oc))
    mat=np.array(geo.T)[faces]
    painted=np.zeros((*pix.shape,3),'f')
    val=pix>=0
    for tag in dict.fromkeys(geo.T):
        ids=(mat[pix]==tag)&val
        if not ids.any():continue
        data=np.einsum('nji,nj->ni',vdata[tris[pix[ids]]],bc[ids])
        norm=data[:,3:6]
        norm/=np.linalg.norm(norm,axis=1,keepdims=True)
        color=shade(tag,data[:,:3],norm,data[:,6:-1],data[:,-1])
        painted[ids]=color
    for rep in range(12):
        old=val.copy()
        for d in ((1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)):
            ok=np.roll(old,d,(0,1)) & ~val
            if d[0]>0:ok[0]=False
            elif d[0]<0:ok[-1]=False
            if d[1]>0:ok[:,0]=False
            elif d[1]<0:ok[:,-1]=False
            i,j=np.nonzero(ok)
            painted[i,j]=painted[i-d[0],j-d[1]]
            val|=ok
    blur=painted
    for i in range(3):
        blur=sum(np.roll(blur,d,(0,1)) for d in [(0,1),(1,0),(0,-1),(-1,0),(0,0)])*.20
    painted+=.56*(painted-blur)
    painted=painted*1.045-6
    path=save(painted,'paint',True)
    im=bpy.data.images.load(path)
    mat=bpy.data.materials['wax']
    mat.use_nodes=True
    nodes=mat.node_tree.nodes
    nodes.clear()
    tx=nodes.new('ShaderNodeTexImage')
    tx.image=im
    surf=nodes.new('ShaderNodeBsdfPrincipled')
    out=nodes.new('ShaderNodeOutputMaterial')
    mat.node_tree.links.new(tx.outputs['Color'],surf.inputs['Base Color'])
    mat.node_tree.links.new(surf.outputs[0],out.inputs[0])
    nodes.active=tx
    me.materials.clear();me.materials.append(mat)
