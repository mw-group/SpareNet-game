"""Bake the painted studies into the atlas with shaped drybrush lights and ink wash."""
import numpy as np
import sculpture as m

def sample(a,x,y):
    x=x.clip(0,a.shape[1]-1.001);y=y.clip(0,a.shape[0]-1.001)
    i,j=x.astype(int),y.astype(int)
    u=x-i;v=y-j
    return ((1-u)*a[j,i]+u*a[j,i+1])*(1-v)+v*((1-u)*a[j+1,i]+u*a[j+1,i+1])
def sat(v):return np.clip(v,0,1)
def bake(load,mesh):
    import flanks
    actual=np.array([v.co[:] for v in mesh.vertices])
    concept=load('concept.png')
    study=load('study.png')
    d=np.load('tmp/cage.npz')
    points,normals,faces,uv,ids,org=[d[n] for n in ('P','N','F','U','K','D')]
    paper=np.full((1024,1024),-1.)
    base=paper.copy()
    protected=np.zeros_like(paper,dtype=bool)
    cache={}
    for tri,tuv,key in zip(faces,uv,ids):
        tag=m.tags[key]
        f=org[tri]
        a,b,c=tuv*1024-.5
        lo=np.ceil(np.minimum(np.minimum(a,b),c)).astype(int)
        hi=np.floor(np.maximum(np.maximum(a,b),c)).astype(int)
        j,i=np.mgrid[lo[1]:hi[1]+1,lo[0]:hi[0]+1].reshape(2,-1)
        w=np.linalg.inv(np.array([a-c,b-c]).T)@(np.stack([i,j])-c[:,None])
        w=np.array([*w,1-w.sum(0)])
        ok=(w>=-1e-6).all(0)
        if not np.any(ok):continue
        w=w[:,ok].T
        data=np.array([m.maps[tag].get(k,(0,0,0,0)) for k in f])
        cache.setdefault(tag,[]).append(np.column_stack((i[ok],j[ok],w@points[tri],w@normals[tri],w@data,w@flanks.rails(tag,f),w@actual[tri])))
    ink=np.random.default_rng(387).standard_normal((512,512))
    for tag,chunks in cache.items():
        i,j,x,y,z,nx,ny,nz,u,v,edge,lv,q,*final=np.vstack(chunks).T
        ln=np.maximum(.00001,np.sqrt(nx*nx+ny*ny+nz*nz))
        nx/=ln;ny/=ln;nz/=ln
        X,Y,Z=x*1000,y*1000,z*1000
        # elongated broken marks in object space, independent of the unwrap
        a=(X+.57*Y+.1*Z)
        b=Z-.56*Y
        def noise(ww,hh):
            return sample(ink,(a/ww+213)%510,(b/hh+240)%510)
        streak=noise(5,29);wash=noise(21,58)
        dry=noise(2,13)
        brush=streak*4.5+wash*6+dry*4.8
        nlight=(-.56*nx-.16*ny+.75*nz)
        use_study=tag.startswith(('face','temple','palm','thumb','digit'))
        light=sample(study if use_study else concept,u,v)
        strength=1
        c=light
        if tag in ('bib','back'):
            # Remap paper outside the frisket back into the darkest cloth
            throat=sat((Z-1612+18*ny-np.abs(X)*.14)/37)
            cut=sat((light-191)/16)
            cloth=(light-27)*1.09+13
            cloth=cloth*(1-cut)+cut*(29+brush)
            cloth=np.where((Z>1215)&(np.abs(X)>105),np.minimum(cloth,94+brush),cloth)
            skin=light*1.1-14
            if tag=='back':
                skin=sample(concept,1438+X*.35,858-Z*.43)*.74
                cloth=np.where(Z>1560,sample(concept,1438+X*.38,860-Z*.428)*.86,cloth)
            else:
                skin=np.where((Z<1700)&(light<95),126+brush,skin)
                cloth=np.where((Z>1590)&(np.abs(X)<76)&(cloth<80),125+brush,cloth)
                edge=np.where(Z>1810,np.maximum(edge,.91*sat((Z-1901)/30)),edge)
            c=cloth*(1-throat)+skin*throat
            c+=nlight*15+brush*.71
            edge+=.31*sat((1370-Z)/155)
            edge=np.where((Z>1580)&(Z<1675),np.maximum(edge,sat((Z-1612)/38)*sat(1-np.abs(Y)/60)),edge)
            if tag=='bib':
                # a deep recess below the lip of the sling
                # carry the ties round both corners of the pocket
                side=sat((abs(X)-168)/37)*sat((Z-872)/107)*sat((1175-Z)/57)*sat((-Y-17)/40)
                tie=sample(concept,263+(1120-Z)*.095+Y*.125,360+(1156-Z)*.396+13*nx)
                c=(1-side)*c+side*(tie*.91+brush*.6+12*nlight)
                c-=sat((-Y-151)/61)*sat((Z-820)/78)*sat((1110-Z)/150)*sat((nz-.1)*1.85)*55
            if tag=='back':c-=sat((150-np.abs(X))/62)*sat((Z-990)/210)*20
        elif tag.startswith(('sleeve','tricep')):
            top=sat((Z-1380)/95)
            guard=sat((c-192)/20)*sat((1450-Z)/60)
            c=c*(1-guard)+(132+brush)*guard
            c=(c-17)*1.11-11+brush*.7+nlight*23
            c-=sat((1355-Z)/131)*sat((Z-1050)/120)*11
            c-=sat((.5-nx*np.sign(x)))*sat((Z-1270)/105)*28
            # A ragged bias cut, painted continuously over both sides of the shoulder
            xx=np.abs(X)
            hem=1530-1.18*np.maximum(0,275-xx)-.68*np.maximum(0,xx-283)+13*wash+9*streak+16*np.sin(.13*X+.024*Y)
            hem=np.minimum(hem,1498+32*np.sin(.03*X+.01*Y))
            h=sat((Z-hem)/8)
            so=sample(concept,336+X*.395,np.maximum(160,854-Z*.427))
            so=np.where(so>94,44+brush,so)
            so=so*.93+brush*.53+18*nlight
            c=c*(1-h)+h*so+sat(1-np.abs(Z-hem-8)/9)*(19+brush)
            edge=np.where(Z>1500,np.maximum(edge,1-np.abs(Y)/79),edge)
            edge+=.15*sat((Z-1340)/90)+.107
        elif tag.startswith(('mane','lining')):
            c=np.where(c>194,46,c)*.99-10+brush*.8+14*nlight
            if tag=='lining':c*=.64
        elif tag.startswith(('heel','boot')):
            bandage=sample(concept,218-(375-Z)*.097+16*nx,701+(.36*(403-Z)+9*ny))
            leather=sample(concept,199+np.minimum(0,Y)*.084+nx*np.sign(X)*32,854-Z*.432)
            leather=np.where(leather>136,44+brush,leather)
            leather=np.where(ny>.0,sample(concept,913+Y*.335+nx*12,851-Z*.409),leather)
            c=np.where(Z>191,bandage,leather)
            c=np.where(c>187,72+brush,c)+brush*.8+nlight*22-12
            edge=1-np.abs(ny)*.73
            edge=np.where(Z<98,edge*.77,edge)
            c*=.55+.45*sat((456-Z)/77)
            c=np.where(Z<26,c*.48,c)
        elif tag=='face':
            c=1.17*light-26
            c+=sat((Z-1870)/60)*5
            edge=edge*.35+sat((Z-1939)/11)*.96*sat((-Y-63)/18)
            strength=.91
        elif tag.startswith('temple'):
            c=light*1.04-8+nlight*7+brush*.32
            c=np.where(Y>93, np.minimum(78+brush,c)+5*wash,c)
            edge*=.8
        elif tag=='palm':
            c=light*.945+34+14*nlight+brush*.35+sat((Z-245)/45)*9
        elif tag.startswith('digit'):
            bright=sat((Z-65)/97)
            c=light*.74+42+lv*25+18*nlight+brush*.45
            c+=bright*(sat(-ny*2)*26-18*sat(ny))
            c+=sat((Z-152)/27)*sat(-ny)*21
            edge*=.77
        elif tag=='thumb':
            c=light*.65+56+brush*.77+39*nlight
        elif tag=='dorsal':
            c=light*.75+brush*.65+22*nlight+sat((290-Z)/91)*35
        elif tag.startswith(('tip','thumbend')):c=135+brush+52*nlight
        else:c=16+brush*.4+7*nlight;strength=0
        # A dry loaded edge, allowed to skip where the grain catches
        rim=sat((edge-.60+.093*streak+.078*dry+.105*wash)*5.7)
        rim*=.43+.57*sat(wash+.25+dry*.41+streak*.7+.12*nlight)
        rim*=strength
        if tag in ('templeR','templeL','face','back','mane','lining'):
            # Tie the hairline and the crown into the long fall behind.
            a=sat((Y-101)/34)*sat((Z-1680)/85)
            grey=sample(concept,1437+X*.377,79+(1850-Z)*.23)+brush*.59-10
            c=c*(1-a)+grey*a
            rim*=1-.46*a
        if tag in ('sleeve','tricep','bib','back'):
            # Palm linen and tunic are projected in different charts, the yoke goes across both.
            ax=abs(X)
            join=sat((Z-1560)/76)*sat((ax-68)/56)
            cloth=sample(concept,336+X*.37,167+.31*(1647-Z)+.22*Y)
            cloth=np.where(cloth>99,45+brush+.46*wash,cloth)
            c=c*(1-join)+(cloth*.96+brush*.85+8*nlight)*join
            # Grazing light travels along the shoulder, fading under the hair.
            strip=sample(ink,(ax/36)%500,((Y+Z*.25)/5)%500)
            turn=sat((Z-1518)/74)*sat((ax-74)/57)
            bristle=sat((21-abs(Y+12*wash)+6*strip+4*dry)/13)*sat(.73+.22*strip+.27*wash)
            rim=rim*(1-turn)+turn*bristle
            rim*=1-.88*sat((nz-.57)*3.1)*sat((100-ax)/28)
            c-=sat((nz-.18)/.6)*sat((Z-1540)/64)*sat((152-ax)/40)*15
        if tag in ('palm','dorsal','thumb') or tag.startswith(('thumbend','digit','tip')):
            # Project over the thumb saddle and interdigital edges in the same coordinates
            # as the palm, then feather into finger-specific strokes.
            ax=abs(X)
            pu=1100+(ax-598)*1.79
            pv=163+(439-Z)*1.69
            roll=sat((-Y-195-(ax-590)**2*.003)/39)
            root=sample(study,pu,pv)
            back=sample(concept,1440+228+(ax-498)*.304,750-(Z-233)*.32)
            tone=(root*.91+48)*roll+(back*.76+21)*(1-roll)+brush*.44+18*nlight
            if tag.startswith('thumb'):
                thumb=sample(study,1305+(ax-676)*1.23+(-Y-232)*.23,320+(324-Z)*1.68+(-Y-245)*.45)
                t=sat((-Y-262)/67)
                tone=(1-t)*tone+t*(thumb*.88+22+27*nlight+brush*.5)
                c=tone
            else:
                amt=sat((Z-135)/76)
                c=(1-amt)*c+amt*tone
                if tag.startswith('digit'):
                    c-=21*sat((171-Z)/24)*sat((Z-68)/33)*abs(nx)**2
                    c+=14*sat((130-Z)/51)*sat(nz*2)
                if tag.startswith('tip'):c=154+47*nlight+brush*.73
                if tag.startswith(('tip','digit')):
                    patina=sat((-Y-348)/49)*sat((163-Z)/60)
                    nail=sample(study,1144+nx*33,941-30*nz+4*streak)
                    c=c*(1-.79*patina)+.79*patina*(nail+23*nlight+brush*.51)
            rim*=.60
        if tag in ('sleeve','tricep','bib'):
            c=np.where((Z>1610)&(Z<1680)&(np.abs(X)<66)&(c<88),142+brush,c)
        # A second broken pass of the near-dry brush on the turning edge.
        # Width is measured in millimetres across the silhouette.
        ax=abs(X)
        if tag in ('bib','back','sleeve','tricep','boot','heel','mane'):
            if tag in ('bib','back'):
                radius=np.interp(Z,[395,535,672,867,946,1090,1200,1290,1370],
                                    [349,344,310,244,220,195,165,181,207])
                dist=radius-ax+120*sat((Z-1350)/62)
            elif tag in ('sleeve','tricep'):
                radius=np.interp(Z,[439,545,650,786,899,974,1055,1200,1290,1390,1490,1550,1647],
                                     [663,631,603,575,550,532,486,411,395,365,335,305,162])
                dist=(radius-ax)*np.where(Z>1520,.58,.98)
            elif tag=='mane':
                dist=np.interp(Z,[1030,1150,1280,1420,1530,1650,1740],[78,95,122,141,142,131,107])-ax
            else:
                dist=52*(1-nx*np.sign(X))+65*sat((129-Z)/44)
            accent=sat((20-dist+3.6*streak+3.5*dry)/7)*sat(.34+.39*wash+.58*streak+.41*dry-.17*nx)
            if tag in ('bib','back','sleeve','tricep'):
                accent*=.32+.68*sat((dist+5)/14)
                rim*=.83+.17*sat(abs(ny)*1.4)
            if tag in ('boot','heel'):rim*=.85
            rim=np.maximum(rim,accent*.94)
        ij=(j.astype(int),i.astype(int))
        base[ij]=(c*(1-rim)+(250+brush*.44)*rim).clip(8,252)
        if use_study or tag.startswith(('dorsal','tip')):
            protected[ij]=True
        if tag in ('bib','back','sleeve','tricep','boot','heel','mane','lining','templeR','templeL'):
            c,rim=flanks.side(tag,c,rim,np.stack(final,axis=1),q,v,concept,ink)
        c=c*(1-rim)+(250+brush*.44)*rim
        paper[ij]=c.clip(8,252)
    # Extend padding simultaneously into all gutters before JPEG encoding
    print('coverage',np.mean(paper>=0))
    def pad(image):
        for it in range(7):
            old=image.copy()
            for a,b in [(1,0),(0,1),(-1,0),(0,-1),(1,1),(-1,-1),(1,-1),(-1,1)]:
                mask=image<0
                pixel=np.roll(old,(a,b),axis=(0,1))
                image[mask]=pixel[mask]
        image[image<0]=67
    # Retain the original gutters inside JPEG blocks shared with the
    # face and hands. Changed neighbours can otherwise affect decoded
    # pixels even if nothing inside the UV island has been touched.
    blocks=protected.reshape(128,8,128,8).any(axis=(1,3))
    reserve=blocks.repeat(8,axis=0).repeat(8,axis=1)&(paper<0)
    pad(paper)
    pad(base)
    paper[reserve]=base[reserve]
    def linen(tone):
        warm=np.sqrt(np.clip(tone/130,0,1))
        return np.stack([tone+warm*4,tone+warm,tone-warm*4],axis=2).clip(0,255)
    # The JPEG's chroma samples cover twice the width of a luma block.
    # In these blocks keep the original paper tint as well, letting
    # adjacent side strokes vary only in grey value.
    rgb=linen(paper)
    ink=np.rint(linen(base))
    shared=protected.reshape(64,16,64,16).any(axis=(1,3))
    changed=shared.repeat(16,axis=0).repeat(16,axis=1)&(paper!=base)
    lift=np.rint(paper[changed]-base[changed])
    tint=ink[changed]
    lift=lift.clip(-tint.min(1),255-tint.max(1))
    rgb[changed]=tint+lift[:,None]
    return rgb
