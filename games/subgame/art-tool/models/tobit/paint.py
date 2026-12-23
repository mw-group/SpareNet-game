"""UV-space colour bake. The turnaround is the paint source. Each panel
has a separate hand-registered projection. Bake soft occlusion and an
upper left key into the same map as the stitching and pigment."""
import bpy,os,math,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import atelier,bake,portrait
def clamp(x):return np.clip(x,0,1)
def mix(a,b,r):return a+(b-a)*r[...,None]
def sample(a,x,y):
    x=np.clip(x-.5,0,a.shape[1]-1.001);y=np.clip(y-.5,0,a.shape[0]-1.001)
    i=x.astype(int);j=y.astype(int)
    return mix(mix(a[j,i],a[j,i+1],x-i),mix(a[j+1,i],a[j+1,i+1],x-i),y-j)
def raster(o,n,coords,quality):
    m=o.data
    vals=[]
    pts=[v.co.copy() for v in m.vertices]
    tree=BVHTree.FromPolygons(pts,[tuple(f.vertices) for f in m.polygons],all_triangles=True)
    di=[]
    for i in range(quality):
        z=2*(i+.5)/quality-1
        phi=2.3999632*i
        r=math.sqrt(1-z*z)
        di.append(Vector((r*math.cos(phi),r*math.sin(phi),z)))
    for v in m.vertices:
        normal=v.normal
        start=v.co+.002*normal
        oc=wt=0
        for d in di:
            w=normal.dot(d)
            if w<.02:continue
            h=tree.ray_cast(start,d,.25)
            if h[0]:oc+=w*(1-h[3]*4)**2
            wt+=w
        vals.append((*v.co,*normal,oc/max(.01,wt)))
    tri=np.array([list(f.vertices) for f in m.polygons])
    values=np.concatenate((np.array(vals)[tri],coords),axis=2)
    uv=(np.array([l.uv[:] for l in m.uv_layers.active.data])*[1024,-1024]+[0,1024]).reshape(-1,3,2)
    bounds=np.floor(uv.min(1)).astype(int)
    wh=np.ceil(uv.max(1)).astype(int)-bounds
    size=wh[:,0]*wh[:,1]
    attr=np.zeros((1024,1024,11),dtype=np.float32)
    group=np.full((1024,1024),-1)
    for start in range(0,len(n),300):
        sl=slice(start,start+300)
        ind=np.repeat(np.arange(len(n))[sl],size[sl])
        loc=np.arange(len(ind))-np.repeat(size[sl].cumsum()-size[sl],size[sl])
        x=loc%wh[ind,0]+bounds[ind,0];y=loc//wh[ind,0]+bounds[ind,1]
        d1=uv[:,1]-uv[:,0];d2=uv[:,2]-uv[:,0]
        dx=x+.5-uv[ind,0,0];dy=y+.5-uv[ind,0,1]
        det=(d1[:,0]*d2[:,1]-d1[:,1]*d2[:,0])[ind]+1e-18
        u=(dx*d2[ind,1]-dy*d2[ind,0])/det
        v=(dy*d1[ind,0]-dx*d1[ind,1])/det
        ok=(u>=-1.e-6)&(v>=-1.e-6)&(u+v<=1.000001)
        ii=ind[ok];u=u[ok,None];v=v[ok,None]
        attr[y[ok],x[ok]]=values[ii,0]*(1-u-v)+u*values[ii,1]+v*values[ii,2]
        group[y[ok],x[ok]]=n[ii]
    print('Atlas usage',round((group>=0).mean()*100,3))
    return group,attr

def canvas(o,names,ids,coords,final=False):
    source=atelier.pixels('concept.png')[:,:,:3]*255
    def sw(x,y):return sample(source,x,y)
    head=atelier.pixels('portrait-paint.png')[:,:,:3]*255
    turn=atelier.pixels('locks.png')[:,:,:3]*255
    def port(x,y):return sample(head,x,y)
    def back(x,y):return sample(turn,x,y)
    for i,key in enumerate(ids):
        name=names[key]
        p=coords[i]
        if name=='bib' and p[:,1].min()==0:
            p[:,2]=204;p[:,3]=785
    mask,attributes=raster(o,ids,coords,144 if final else 48)
    paint=np.zeros((1024,1024,3),float)
    for j,key in enumerate(names):
        use=mask==j
        x,y,z,nx,ny,nz,ao,u,v,tx,ty=attributes[use].T
        n=np.stack((nx,ny,nz),1);n/=np.linalg.norm(n,axis=1,keepdims=True)+.00001
        light=n@[-.47,-.39,.79]
        col=sw(tx,ty)
        if key in ('face','chin','hair'):
            col=portrait.face(key,x,y,z,u,v,port,back)
        if key.startswith('cap'):
            # Fine linen and soft shadow down in the two long creases
            a=u*np.pi
            U=1-u if key=='cap1' else u
            h=v+.031*np.sin(a*4+.7)*np.sin(a)
            color=sw(1225+U*111,64+39*(1-v)+12*np.sin(a*4+2*v))
            c=(.932+.055*np.sin(21*u+v*6)+.029*np.cos(a*9-4*v)
                 -.22*np.exp(-((h-.353)/.089)**2)+.12*np.exp(-((h-.57)/.095)**2)
                 -.079*np.exp(-((h-.76)/.056)**2))
            color=(color*.64+np.array([250,218,171])*.36)*np.minimum(c,1.05)[:,None]
            band=sw(1240+u*66,162+u*22-31*v)
            if key=='cap0':
                t=clamp((u-.205)*23)*clamp((.834-u)*25)
                band=mix(band,col,t)
            band*=np.interp(v,[0,.047,.13,.19,.222,.27],[.72,.98,1.1,1,.92,.67])[:,None]
            col=mix(band,color,clamp((v-.266)*50))
            col*= [1,1.057,1.117]
            if key=='cap1':
                seam=u-.56-.099*np.sin(4*v)
                col*=1-.22*np.exp(-(seam/.006)**2)[:,None]
                col*=1+.106*np.exp(-((seam+.011)/.009)**2)[:,None]
            hem=v-.05
            col*=1-.145*np.exp(-(hem/.007)**2)[:,None]
            col=mix(col,np.array([255,235,181]),np.exp(-((hem-.017)/.006)**2)*clamp(1+2*np.cos(261*u))*.68)

        if key=='back':
            c=sw(1252+np.sin(u*34+3*v)*8,590+np.cos(u*29+v*2)*25)
            c*= (.93+.084*np.cos(u*41+np.sin(7*v+u*12)))[:,None]
            t=clamp((114-np.abs(tx-1250))/10)*clamp((ty-454)/15)
            t=np.maximum(t,clamp((abs(tx-1250)-131)/11))
            col=mix(col,c,t)

            col=mix(col,sw(1318+20*np.cos(u*8),747+v*50),clamp((.035-v)*90))
            col=mix(col,sw(1215+50*u,336+v*12),clamp((v-.805)*17)*clamp((abs(u-.5)-.382)*50))
            col=mix(col,c,clamp((col[:,0]-208)/26)*clamp((v-.71)*50))
            col=mix(col,c,clamp((abs(u-.5)-.33)*45)*clamp((.387-v)*75))
            col=mix(col,sw(1114+11*np.sin(u*21+v*7),384+14*np.cos(u*34)),clamp((abs(u-.5)-.316)*48)*clamp((v-.48)*34)*clamp((.826-v)*50))
        if key=='bib':
            # turn the trim around the side of the belly. Continue the
            # blue linen at the edges, in the lee of the apron.
            t=abs(u-.5)
            # Compensate for foreshortening on the two flour handprints.
            yy=np.interp(ty,[475,490,504,527,576,614,645],[475,497,513,530,563,585,645])
            xx=tx+np.sign(tx-310)*(abs(tx-310)-88)*.127
            col=mix(col,sw(xx,yy),clamp((ty-482)/20)*clamp((648-ty)/31)*clamp((.341-t)*20))
            cloth=sw(1250+7*np.cos(u*55),585+12*np.sin(u*58+v*3))
            cloth*= (.98+.15*np.sin(u*68+.5*np.sin(v*17)))[:,None]
            r=clamp((.6-v)*30)*clamp((v-.037)*70)
            edge=clamp((t-.296)/.06)
            q=sw(310+np.sign(u-.5)*np.interp(v,[.05,.12,.28,.416,.54,.60],[173,170,145,131,117,108])*(1+2.3*(t-.322)),np.clip(ty,475,745))
            col=mix(col,q,r*edge)
            # Embroidered apron edge and the shadow just over the pleats.
            seam=t-.349+.003*np.sin(14*v)
            col*=1-.17*np.exp(-(seam/.003)**2)[:,None]*r[:,None]
            col=mix(col,np.array([255,241,195]),np.exp(-((seam+.005)/.0026)**2)*clamp(1+2*np.cos(245*v))*.84*r)
            col=mix(col,cloth,clamp((t-.359)*200)*r)
            col=mix(col,cloth,clamp((t-.337)*32)*clamp((v-.612)*55))
            # Clean turned edge of the bib where the band emerges.
            bdr=.359-.041*clamp((v-.507)*7)
            join=clamp((v-.527)*57)*clamp((.695-v)*38)
            edgecol=sw(310+np.sign(u-.5)*(99-61*(v-.515)+61*(t-.34)),np.maximum(385,ty))
            edgecol*=1-.23*np.exp(-((t-bdr+.003)/.004)**2)[:,None]
            fill=mix(edgecol,cloth,clamp((t-bdr)*260))
            col=mix(col,fill,join*clamp((t-.293)*58))

            throat=clamp((v-.808)*26)*clamp((.146-abs(u-.5))*27)
            col=mix(col,np.array([212,109,61]),throat*clamp((ty-311)*-1)*.53)
            col=mix(col,np.array([196,99,56]),clamp((v-.925)*62)*clamp((.133-abs(u-.5))*36))
            col=mix(col,cloth,clamp((t-.315)*37)*clamp((v-.902)*70))
            col*=1-.12*np.exp(-((t-.364)/.009)**2)[:,None]*clamp((.536-v)*48)[:,None]
            # the collar and leather run well under the beard
            col=mix(col,np.array([171,81,45]),clamp((v-.895)*28)*clamp((.135-abs(u-.5))*55))
            col=mix(col,sw(211+6*np.sin(u*22),301+v*6),clamp((v-.868)*33)*clamp((.044-abs(t-.30))*89))
        if key in ('bib','back'):
            # A single line for the sash around both sides of the waist.
            side=abs(u-.5)
            if key=='back':
                # Carry the folds in under the two loops.
                col=mix(col,c,clamp((v-.265)*28)*clamp((.501-v)*37))
                col=mix(col,c,clamp((v-.46)*90)*clamp((.56-v)*25)*clamp((side-.26)*60))
                h=v-.412+.01*np.cos(10*u)
                band=clamp((.032-abs(h))*146)
            else:
                h=v-.511-.012*(side-.36)
                band=clamp((.031-abs(h))*190)*clamp((side-.359)*190)
                col=mix(col,cloth,clamp((side-.37)*72)*clamp((v-.416)*50)*clamp((.652-v)*39))
            sash=sw(1115+np.cos(u*35)*12,501-np.clip(340*h,-12,12))
            sash=sash*.69+np.array([241,206,154])*.31
            sash*= (1-.135*clamp((abs(h)-.015)*70)+.095*np.sin(95*h))[:,None]
            col=mix(col,sash,band)
            # Follow the same leather across the shoulder seam.
            q=abs(x)-.145
            mask_top=clamp((z-1.129)*33)
            if key=='back':
                q=abs(x)-.145+.05*clamp((1.212-z)*13)
                mask_top=clamp((z-1.14)*19)
            else:
                skin_patch=clamp((.126-abs(x))*43)*clamp((z-1.149)*47)
                col=mix(col,np.array([175,84,51]),skin_patch)
            strap=sw(211+q*363,311+np.sin(y*54)*9)
            strap*=(1-.40*np.exp(-((abs(q)-.027)/.007)**2))[:,None]
            col=mix(col,strap,clamp((.028-abs(q))*350)*mask_top)
            # shadow from the collar, along the neckline
            col*=1-.18*clamp((z-1.148)*22)[:,None]
            col*=1-.19*clamp((z-1.153)*24)[:,None]*clamp((.15-abs(x))*18)[:,None]
        if key.startswith('sleeve'):
            a=u*2*np.pi
            f=-np.cos(a)
            X=794+f*56
            Y=np.interp(v,np.array([0,41,65,76,97,112,125,143,170,203,229])/229,[318,351,384,396,425,445,455,468,493,530,551])
            Y+=16*f*f
            C=sw(X,np.minimum(Y,448+16*f*f))
            # dart above the rolled cuff
            line=v-.194-.036*np.sin(u*15)
            C*=(1-.185*np.exp(-((line-.042)/.035)**2)+.096*np.exp(-(line/.032)**2))[:,None]
            fore=sw(74+f*26,np.clip(465+(v-.55)*158+9*f,468,539))
            col=mix(C,fore,clamp((v-.515)*100))
            col*= (1-.14*np.exp(-((v-.55)/.051)**2))[:,None]
            cuff=v-.464-.007*np.sin(6.28*u)
            col*=1-.125*np.exp(-(cuff/.009)**2)[:,None]
            col=mix(col,np.array([219,236,255]),np.exp(-((cuff+.017)/.006)**2)*clamp(1+2*np.cos(232*u))*.72)
        skin=key.startswith(('palm','digit','thumb','web'))
        if skin:
            a=u*2*np.pi
            col=sw(72+np.cos(a)*20,520+v*20)*.27+np.array([223,131,82])*.73
            if key.startswith('palm'):
                col=mix(col,sw(74-np.cos(a)*26,538-40*v),clamp(1-v*3.7))
            if key.startswith(('thumb','digit')):
                nail=clamp((1-((u-.385)/.117)**2-((v-.70)/.112)**2)*8)
                col=mix(col,np.array([250,180,139]),nail*.93)
                col*=1-.18*np.exp(-((u-.238)/.054)**2)[:,None]
                col*=1-.19*np.exp(-((u-.52)/.068)**2)[:,None]
                col*=1-.098*np.exp(-((v-.524)/.023)**2)[:,None]
                col*=1-.065*np.exp(-((v-.15)/.19)**2)[:,None]
                col*=1-.063*np.cos(u*4*np.pi)[:,None]**4
            else:
                col*=1-.047*np.cos(31*u+v*1.63)[:,None]
                col*=1-.17*clamp((v-.59)*3)[:,None]*np.maximum(0,np.cos(62.83*u))[:,None]
                palm=.119*np.cos(a*2+.4)+.64
                col*=1-.10*np.exp(-((v-palm)/.036)**2)[:,None]*clamp(np.cos(a)*2)[:,None]
                col*=1-.117*np.exp(-((v-.185)/.046)**2)[:,None]*clamp(np.cos(a)*2)[:,None]
        shirt=key in ('bib','back') or key.startswith('sleeve')
        if shirt:
            # A common field of soft folds across the shoulder seam.
            if key.startswith('sleeve'):
                t=clamp((.125-v)*12)
            else:
                t=clamp((abs(u-.5)-(.339 if key=='bib' else .306))*43)
                t*=clamp((z-.898)*27)*clamp((abs(x)-.174)*60)
                if key=='bib':
                    t=np.maximum(t,clamp((abs(u-.5)-.372)*50)*clamp((v-.547)*52))
                else:
                    t=np.maximum(t,clamp((abs(u-.5)-.376)*38)*clamp((v-.457)*49))
                t*=1-clamp((.19-abs(x))*90)*clamp((z-1.104)*27)
            panel=sw(808+y*138+np.sin(z*54)*3,354+(z-1.04)*82+np.sin(18*y)*5)*[.97,1,.99]
            crease=abs(x)-.205+.23*(z-1.05)+.038*np.sin(11*y+z*9)
            panel*=(.83+.17*clamp((z-.942)*6)-.14*np.exp(-(crease/.026)**2)+.12*np.exp(-((crease-.022)/.018)**2))[:,None]
            col=mix(col,panel,t)
            # sun-bleached cornflower linen
            amount=clamp((col[:,2]-col[:,0]+5)/20)
            col=mix(col,col*[.91,1.16,1.21]+[0,6,6],amount)
        if key.startswith('leg'):

            # tonal folds with no apron or hands on the trousers
            pant=sw(313+u*111,776+v*102+6*np.cos(u*6.2))
            crease=v+.033*np.sin(u*7+.47)
            pant*=(1+.26*np.exp(-((crease-.405)/.032)**2)-.21*np.exp(-((crease-.454)/.018)**2)+.13*np.exp(-((crease-.57)/.024)**2))[:,None]
            edge=u-.476-.029*np.sin(16*v)
            pant*=1-.31*np.exp(-(edge/.014)**2)[:,None]
            pant=mix(pant,np.array([230,166,102]),.6*np.exp(-((edge+.02)/.006)**2)*clamp(1+2*np.cos(161*v)))
            col=mix(pant,col,clamp((v-.606)*52))
            col*=1.04
            col=mix(col,np.array([255,194,114]),clamp(1+np.cos(155*u))*np.exp(-((v-.852)/.0042)**2)*.33)
            col*= (1-.15*np.exp(-((v-.595)/.03)**2))[:,None]
        power=.20
        if skin:power=.225
        if key.startswith('sleeve'):power=.21
        if key.startswith('cap'):power=.115
        shading=(.996+power*light-.56*ao)[:,None]
        if skin:
            shading+=.15*ao[:,None]
        if key in ('face','hair','chin'):
            shading=(1.005+.126*light-.36*ao)[:,None]
        col=col*shading
        col=col*1.095-col.mean(1)[:,None]*.095
        col+=np.maximum(light,0)[:,None]*[5,3,0]
        paint[use]=col
    paint=bake.expand(paint,mask>=0,12)
    return np.clip(paint,0,255)
def texture(o,p,quality=88):
    im=bpy.data.images.new('Miller',width=1024,height=1024,alpha=False)
    ar=np.ones((1024,1024,4),'f');ar[:,:,:3]=p[::-1]/255
    im.pixels.foreach_set(ar.ravel())
    sc=bpy.context.scene
    sc.view_settings.view_transform='Standard'
    fmt=sc.render.image_settings
    fmt.file_format='JPEG';fmt.quality=quality;fmt.color_mode='RGB'
    sc.render.dither_intensity=0
    # save sRGB bytes without another view transform
    path=os.path.abspath('tmp/base.jpg')
    im.filepath_raw=path;im.file_format='JPEG'
    for q in range(quality,75,-1):
        im.save(quality=q)
        if os.path.getsize(path)<=259900:break
    print('jpeg',os.path.getsize(path))
    fmt.file_format='PNG';fmt.color_mode='RGBA'
    bpy.data.images.remove(im)
    im=bpy.data.images.load(path,check_existing=False)
    mat=bpy.data.materials.new('body');mat.use_nodes=True
    bs=mat.node_tree.nodes.get('Principled BSDF')
    tex=mat.node_tree.nodes.new('ShaderNodeTexImage');tex.image=im
    mat.node_tree.links.new(tex.outputs[0],bs.inputs['Base Color'])
    mat.node_tree.nodes.active=tex
    o.data.materials.append(mat)
