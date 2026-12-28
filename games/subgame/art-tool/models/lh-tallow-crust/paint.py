"""Projection painting in object space. Samples from the design are registered
to the sculpt, then combined with analytic brush strokes and occlusion."""
from atlas import *
import math
from numpy import sin, cos, exp, arctan2, sqrt, clip, abs, maximum as mx, minimum as mn
def load_paint():
    im=bpy.data.images.load(str(Path('concept.png').resolve()))
    # The source is a byte image in sRGB.
    a=np.empty(4*im.size[0]*im.size[1],'f');im.pixels.foreach_get(a)
    global src
    a=a.reshape(im.size[1],im.size[0],4)[::-1,:,:3]
    src=a*255.
def ink(x,y):
    u=clip(x,0,src.shape[1]-2);v=clip(y,0,src.shape[0]-2)
    i=u.astype(int);j=v.astype(int)
    a=(u-i)[...,None];b=(v-j)[...,None]
    return (src[j,i]*(1-a)+src[j,i+1]*a)*(1-b)+(src[j+1,i]*(1-a)+src[j+1,i+1]*a)*b
def col(a):return np.asarray(a)[...,None]
def mix(a,b,t):return a+(b-a)*col(np.clip(t,0,1))
def bell(x,r=1):return exp(-(x/r)**2)
def step(x,a,b):
    t=clip((x-a)/(b-a),0,1)
    return t*t*(3.-2.*t)
def golden(c,fallback):
    return mix(fallback,c,step(c[:,0]-c[:,2],-14,2))
def grade(c,l):
    # A warm glaze in the shadows
    return c*col(l)+col(mx(1-l,0))*np.array([12,1,12])
def color(q):return np.array(q,dtype=float)
def vnorm(v):
    return v/mx(np.linalg.norm(v,axis=1,keepdims=True),.00001)
def glaze(n,base,shine=1.):
    nx,ny,nz=n.T
    lit=.12*nx-.53*ny-.78*nz
    c=grade(base,.87+.21*lit)
    return c+col(shine*(58*bell(lit-.96,.093)+29*bell(.72*nx+.34*ny-.55*nz-.97,.11)))*color([.54,.9,1.2])
def paint(tag,p,n,att,flat):
    x,y,z=p.T
    ax=abs(x)
    nx,ny,nz=n.T
    u,v,w=att.T
    if tag=='wick':
        return mix(color([47,24,20]),color([176,99,51]),.2-.15*ny+.55*step(z,18,10))
    if tag=='light':
        radius=sqrt(u*u+v*v)
        c=mix(color([255,251,186]),color([255,129,17]),step(radius,.12,.9))
        return mix(c,color([255,255,239]),bell(u+.23,.38)*bell(v+.32,.4))
    if tag=='head':
        # Align eye sockets, sculpted cheek planes and the pointed lip independently of the hair.
        f=step(ax,48,26)*step(z,114,145)*step(y,-34,-45)
        cx=330+4.3*f
        a=ink(cx+x*.947,z)
        b=ink(872+y*.94,z)
        d=ink(1444-x*.936,z)
        wax=glaze(n,color([238,158,78]))
        a=golden(a,wax);b=golden(b,wax);d=golden(d,wax)
        front=step(y,-13,-49)*step(ax,63,39)
        back=step(y,11,53)*step(ax,64,45)
        hair=mix(mix(b,a,front),d,back)
        # Mix in a separate crown projection and paint a recessed wick well
        crown=mix(golden(ink(327+x*.83,mx(32,z)),wax),golden(ink(870+(y+12)*.82,mx(33,z)),wax),step(abs(x),13,27))
        crown=mix(crown,golden(ink(1445-x*.8,mx(z,34)),wax),step(y,-6,11))
        r=sqrt((y+13)**2+x*x)
        crown=mix(crown,color([255,238,173]),bell(z-25,6)*step(r,17,23))
        well=mix(color([69,30,15]),color([229,137,41]),step(r,3,19))
        crown=mix(crown,well,step(r,21,15)*step(z,44,30))
        c=mix(crown,hair,step(z,72,114))
        c=grade(c,1-.26*step(z,214,225)*step(y,0,33))
        # tiny occlusion and warm light spilling onto the orbital edge
        c=mix(c,color([58,23,10]),step(sqrt(((ax-17)*.98)**2+(z-159)**2),7.1,4.2)*step(y,-38,-47))
        c=grade(c,1-.08*step(nz,.15,.84)+.06*step(nz,-.44,-.85))
        # One tear of wax under his left eye. The lower rim catches a white pin of light.
        m=x-22.-1.8*sin((z-168)*.11)
        bulb=sqrt((m/3.45)**2+((z-184)/4.55)**2)
        stream=mn(bulb,abs(m)/(1.75+.7*cos(.32*z))+step(z,183,186)*2)
        oc=step(y,-45,-55)*step(z,164,171)
        c=grade(c,1-.36*oc*bell(stream-1,.35))
        c=mix(c,color([251,174,66]),.87*step(stream,1,.52)*oc)
        c+=col((bell(m+1,1)*bell(z-183,1.7)+.38*bell(m+.55,.74)*bell(z-176,5))*oc)*color([63,114,173])
        c=grade(c,1-.12*step(z,132,152)*step(z,175,158)*bell(ax-18,14)*step(y,-35,-54))
        return c
    if tag in ['drip','backdrop']:
        cx,cy,last,rad,root=flat.T
        u=(x-cx)/rad; v=(y-cy)/rad;w=z-last
        if tag=='backdrop':v=-v
        phi=arctan2(u,-v)
        # Longitudinal brush marks wrap the return and flare around the droplet.
        phi+=.094*sin(z*.048+.056*cx)+.04*cos(w*.12)
        a=cos(phi)
        c=mix(color([140,63,19]),color([237,151,46]),.5+.5*a)
        c+=col(19*sin(phi*3+.6)+10*cos(phi*5-.2))*color([.74,1,.94])
        c+=col(55*bell(phi+.38,.23)+42*bell(phi-1.38,.2)+38*bell(abs(phi)-2.1,.24))*color([.62,1,1.54])
        c+=col(119*bell(phi+.22,.21)*bell(w+22,5.4)+43*bell(phi-.15,.43)*bell(w+18,5))*color([.41,1,1.56])
        c=grade(c,1-.21*step(w,-12,0)+.1*bell(w+4,2.4))
        c+=col(6*sin(z*.095+x*.18))
        c=grade(c,.95+.05*step(w,-11,-21)-.19*bell(w+4,3)+.08*bell(w+8,2.4))
        c+=col(28*bell(phi-.72,.24)*bell(w+28,22)+32*bell(w+12,3.5)*bell(phi+.34,.56))*color([.73,.86,1.2])
        neck=paint('shirt' if tag=='backdrop' else 'shell',p,n,att,flat)
        return mix(neck,c,step(z,root-5,root+mn(25,(last-root)*.39)))
    if tag=='shell':
        # Warp cross-sections into the painted breastplate and its curling shoulder lobes.
        sx=np.interp(x,[-197,-166,-124,-111,-104,-71,-17,2,40,84,105,111,124,166,197],[162,184,210,224,231,262,315,339,372,413,435,441,454,478,499])
        sy=np.interp(x,[-197,-166,-124,-111,-104,-71,-49,-17,2,40,61,84,105,111,124,166,197],[254,218,210,214,227,235,232,244,253,234,232,235,227,217,206,214,250])
        chest=ink(sx,mx(z,sy+5))
        chest=golden(chest,glaze(n,color([235,154,55])))
        side=ink(878+.71*y,mx(z,216+abs(y)*.26))
        chest=mix(chest,side,step(y,-61,-18)*step(ax,98,135)*step(side[:,0],167,211))
        base=glaze(n,color([238,155,52]),1.5)
        c=mix(base,chest,step(chest[:,0],141,204))
        c=mix(c,base,step(ny,.15,.68)*.91)
        shoulder=ink(1443-np.sign(x)*(112+(ax-115)*.83),clip(234+(z-228)*.74+.12*y,222,280))
        c=mix(c,shoulder,step(ny,-.17,.53)*step(ax,110,143)*.87)
        c=grade(c,1-.14*bell(ax-103,11)*step(z,225,265))
        c=mix(c,glaze(n,color([246,156,51]),1.1),step(ax,112,152)*step(c[:,0]-c[:,2],95,50)*step(c[:,1],215,145)*.82)
        # Side cap lit by long, arcing specular marks across the convex edge.
        yl=y+.24*(ax-162)
        ridge=234+.007*(yl+22)**2+.22*(ax-164)
        ribbon=z-ridge
        gloss=glaze(n,color([241,158,54]),.68)
        gloss=grade(gloss,.98+.08*sin(.19*ribbon+.4)-.21*bell(z-271,10))
        gloss+=col(61*bell(ribbon+6,5)*bell(yl+13,27)+44*bell(ribbon-7,4)*bell(yl+23,22)+26*bell(ribbon+13,2.1))*color([.55,1,1.43])
        c=mix(c,gloss,mx(step(ax,159,185)*step(y,-62,-42),step(y,-46,-17)*step(ax,118,147)))
        c+=col(37*bell(z-sy-4,3)*step(ny,.35,-.55))*color([.48,1,1.45])
        return grade(c,1-.13*step(nz,.18,.8)-.1*step(ny,.08,.9))
    if tag=='shirt':
        back=ink(1444-x*.91,clip(z,222,385))
        base=glaze(n,color([237,151,57]),1.5)
        back=mix(base,back,step(back[:,0],140,208))
        c=mix(base,back,step(y,23,87))
        cloth=ink(841+16*sin(x*.08+y*.02),clip(z,316,404))
        cloth=mix(color([103,65,41]),cloth,step(cloth[:,0],183,117)*.52)
        amount=step(z+14*cos(x*.044),350,306)
        amount=mx(amount,step(z,413,354)*step(y,47,78))
        c=mix(cloth,c,amount)
        c=grade(c,.66+.34*step(z,391,335)+.07*step(y,10,65))
        c=mix(c,base,step(y,58,85)*step(z,369,342)*.37)
        neck=ink(332+x*.82,clip(z,221,243))
        c=mix(c,neck,step(y,20,-40)*step(z,263,231))
        c=grade(c,1-.38*bell(x,27)*bell(z-227,16)*step(y,-21,-48)-.43*bell(z-355,43)*step(y,60,35))
        c=grade(c,1-.34*bell(z-405,6))
        c=mix(c,back,step(y,68,99)*step(z,384,337)*.44)
        c=grade(c,1-.21*step(y,0,38)*bell(z-230,16)*step(ax,73,40))
        return c
    if tag=='skirt':
        # Leather grain from the two unobstructed side panels. Edge burnish and stitching
        # follow the actual distorted hem, not a straight line in the illustration.
        t=arctan2(u,-v)
        k=abs(t)
        az=mx(0,z-410)
        vertical=clip(472+abs((az*.97+45)%255-127.5),474,595)
        tx=1375+abs((k*76+sin(z*.07)*1.7)%74-37)
        grain=ink(tx,vertical)
        c=mix(color([91,47,32]),grain,step(grain[:,0],190,119)*.96)
        c=grade(c,.98+.11*sin(8*t+.5*sin(z*.03))+.074*sin(17*t+z*.015)-.25*bell(z-414,15))
        d=(mn(k,math.pi-k)-1.01)*95
        c=grade(c,1-.41*bell(d-1,3)+.21*bell(d+3,3))
        c+=col(6*bell(d-5,3))
        stitch=bell(d+8,1.38)*step(cos(.33*z+.5),-.35,.15)*step(z,426,440)*step(z,609,585)
        c=mix(c,color([234,151,75]),stitch)
        dist=628+w-z+1.3*sin(x*.41+y*.46)+.8*sin(x*1.2+y*.6)
        c=grade(c,.99-.28*bell(dist-4,1.9)+.22*bell(dist-7,6)+.15*bell(dist-22,15))
        c=mix(c,color([227,130,50]),.84*bell(dist-1.5,1.75)+.28*bell(dist-6,2))
        # Fold highlights, scuffs and a burnished edge under the waist.
        lines=sin(.9*x-.32*z+.76*y)*sin(.71*z+.53*x-.82*y)
        c=grade(c,1+.072*lines*step(dist,52,9)+.13*bell(dist-11,4)*sin(t*21+sin(z*.2)))
        wline=z-419-2.5*sin(t*3.0)
        c=grade(c,1-.39*bell(wline-1,3)+.32*bell(wline+3,2)+.09*bell(wline+10,4))
        # cast contact from the golden drips
        for xx,end in [(-71,467),(-17,535),(40,582),(84,451)]:
            c=grade(c,1-.49*bell(x-xx-7,18)*step(z,end+43,end)*step(y,-6,-45))
        return grade(c,1-.53*bell(x-4,21)*step(y,29,60)*step(z,548,503))
    if tag in ('inside','sole'):
        return mix(color([43,24,23]),color([85,44,25]),.3+.22*nx)
    if tag=='pant':
        front=ink(385+u*.74,clip(z,659,714))
        rear=ink(1385-u*.74,clip(z,659,714))
        prof=ink(871+(y+5)*.81,clip(z,652,714))
        c=mix(mix(front,rear,step(y,-21,17)),prof,step(abs(u),17,35))
        c=golden(c,color([88,60,47]))
        return grade(c,.5+.49*step(z,620,672)-.20*bell(z-716,4)+.085*nx*np.sign(x))
    if tag=='boot':
        # Side view carries the toe welt around the instep.
        front=ink(387+u*.91,clip(z,716,836))
        rear=ink(1384-u*.84,clip(z,716,836))
        prof=ink(874+y*.91,clip(z,716,836))
        prime=mix(front,rear,step(y,-23,26))
        c=mix(prime,prof,mx(step(abs(u),14,33),step(z,790,803)*step(y,-91,-55)*step(y,30,10)))
        c=golden(c,color([90,50,28]))
        c=grade(c,.98+.105*bell(z-721,2)-.16*bell(z-725,2)-.11*step(nz,.4,1))
        return grade(c,1-.29*step(z,834,839))
    if tag=='sleeve':
        # Transfer sleeve folds in the local axes of the arm
        t=(ax-116)*.667+(z-264)*.745
        a=(ax-116)*.745-(z-264)*.667
        # Pick the unoccluded portion of each row across the painted folded sleeve.
        sy=clip(312+.43*(t-69)-.29*a+sin(y*.07)*2.5,302,388)
        left=np.interp(sy,[302,340,349,378,388],[489,489,467,468,476])
        right=np.interp(sy,[302,320,340,360,380,388],[496,505,523,540,553,558])
        sx=left+(right-left)*clip(.5+a/93,.01,.99)
        c=ink(sx,sy)
        mid=ink(882+clip(y*.64,-22,22),clip(330+(t-101)*.44-a*.13,306,367))
        c=mix(mid,c,step(t,85,168))
        c=mix(c,color([120,80,55]),mx(step(c[:,0]-c[:,2],76,105),step(c[:,0]-c[:,2],13,-5)))
        c=grade(c,.77+.17*step(t,41,150)+.13*nx*np.sign(x)-.25*bell(t-208,8))
        # Folds radiate from the inside of the elbow and wrap around to the back.
        crease=t-163-8*sin(a*.051)-a*.29+3*sin(y*.14)
        c=grade(c,1+(.21*bell(crease+6,5)-.32*bell(crease,4)+.18*bell(crease-20,6)-.23*bell(crease-25,5))*step(a,34,-22))
        c=grade(c,1+.028*sin(t*.75+a*.25)*cos(y*.61-z*.74))
        dst=t-227+sin(a*.046)*3
        # Sweeping creases travel around the cuff, with a thin dark underturn.
        wave=dst+2.9*sin(a*.085+dst*.05)+1.2*sin(y*.12)
        ridge=.76+.28*bell(wave-4,4)+.21*bell(wave-22,8)-.24*bell(wave-14,3)-.25*bell(wave-36,3)
        ridge+=.1*nx*np.sign(x)-.17*ny+.05*sin(wave*.68)
        cuff=grade(color([188,140,99]),ridge)
        cuff=mix(cuff,color([83,44,26]),.83*step(dst,35,40))
        c=mix(c,cuff,step(dst,-2,2))
        # Golden wax binding the sleeve cap to the pauldron.
        cap=glaze(n,color([222,138,49]),1.4)
        cap=grade(cap,1-.26*step(y,28,-41)+.08*sin(ax*.14+y*.06))
        edge=276+21*sin(y*.047+1)+16*sin(ax*.066)
        cap=grade(cap,1-.22*bell(z-edge+3,3)+.19*bell(z-edge+7,2))
        c=grade(c,1-.31*bell(z-edge,12))
        cap=mix(cap,ink(1444-x*.86,clip(z,230,286)),step(y,-4,35)*step(z,edge,edge-26)*.64)
        c=grade(c,1-.24*step(y,12,-25)*bell(ax-157,27)*bell(z-338,42))
        return mix(c,cap,step(z,edge+1,edge-2))
    if tag in ('digit','hand'):
        t=(ax-116)*.667+(z-264)*.745
        c=glaze(n,color([238,155,51]),1.22)
        span=(ax-116)*.745-(z-264)*.667
        c=grade(c,.94+.08*sin(span*.19+t*.054)+.055*cos(t*.13+span*.07)-.12*step(ny,-.1,.7))
        for r in [-21,-7,7,21]:
            c+=col(33*bell(span-r,4)*bell(t-337,6)*step(ny,-.28,-.84))*color([.4,1,1.44])
        for r in [-14,0,14]:
            c=grade(c,1-.36*bell(span-r,2.6)*bell(t-347,11))
        c+=col(40*bell(span+8*sin(t*.09)-8,4)*bell(t-313,25)*step(ny,0,-.8))*color([.46,.92,1.52])
        c=grade(c,.64+.36*step(t,267,293)-.18*bell(t-269,5))
        c+=col(21*bell(ny+.85,.19)+16*bell(nz+.44,.23))*color([.44,.91,1.04])
        c=grade(c,1-.16*bell(t-351,4)-.13*bell(t-367,2.4))
        # Break up the planes of the metacarpals and the three curling phalanges
        for a in (-21,-7,7,21):
            line=span-a*(.69+.31*step(t,306,343))-.1*(t-343)*step(t,343,380)*np.sign(a)
            c+=col((.62*bell(t-332,10)+bell(t-348,4)+.75*bell(t-364,12))*bell(line+2,2.45)*step(ny,.22,-.6))*color([38,55,79])
            c=grade(c,1-.28*bell(line-5,2.8)*bell(t-339,10))
        c=grade(c,1-.24*bell(span+21+sin(t*.14)*3,3.2)*bell(t-322,12))
        c=grade(c,1+.15*bell(t-292+2*sin(span*.16),2.8)*bell(span-9,5))
        if tag=='digit':
            c=grade(c,1-.10*bell(t-353,3)-.19*bell(t-367,1.9))
            c+=col(24*bell(t-373,3)*step(ny,-.23,-.7))*color([.52,1.,1.28])
        return c
    raise KeyError(tag)
def bake(models,res=1024,reuse=False):
    from lighting import ambient
    shade=ambient(models,reuse)
    load_paint()
    buf=np.zeros((res,res,3),np.float32)
    mask=np.zeros((res,res),bool)
    for name,m in models.items():
        i,y,x,b=texels(m.uv,res)
        norm=np.array([v.normal[:] for v in m.me.vertices])*[1,1,-1]
        faces=np.array([p.normal[:] for p in m.me.polygons])*[1,1,-1]
        fi=m.f[i]
        def interp(a):return np.einsum('ij,ijk->ik',b,a[fi])
        points=interp(m.v)
        attrs=interp(m.attrs)
        normals=vnorm(interp(norm))
        for tag in np.unique(m.part):
            ids=m.part[i]==tag
            p=points[ids]
            param=faces[i[ids]]
            if tag in ('drip','backdrop'):
                bounds=sorted(m.drops)
                params=np.zeros((len(m.f),5))
                for begin,end in zip(bounds,bounds[1:]):
                    if m.drops[begin]:params[begin:end]=m.drops[begin]
                param=params[i[ids]]
            c=paint(tag,p,normals[ids],attrs[ids],param)
            if tag not in ('light','wick'):
                occ=shade[y[ids],x[ids]]
                strength={'hand':1.1,'digit':1.26,'sleeve':.92,'shirt':1.04,'head':.78,'skirt':.68}.get(tag,.92)
                c=grade(c,1.02-strength*np.minimum(occ*.94,.58))
                c-=col(occ*strength)*color([0,18,11])
            buf[y[ids],x[ids]]=c
        mask[y,x]=True
    for j in range(12):
        s=np.zeros_like(buf);k=np.zeros(mask.shape,'f')
        for d in [(1,0),(0,-1),(0,1),(-1,0),(1,1),(-1,1),(1,-1),(-1,-1)]:
            s+=np.roll(buf,d,(0,1))
            k+=np.roll(mask,d,(0,1))
        fill=(~mask)&(k>0)
        buf[fill]=s[fill]/col(k[fill])
        mask|=fill
    buf[~mask]=[95,47,27]
    save('tmp/wax.jpg',buf,'JPEG',98)
    img=bpy.data.images.load(str(Path('tmp/wax.jpg').resolve()))
    for m in models.values():
        mat=m.me.materials[0]
        nodes=mat.node_tree.nodes
        nodes.clear()
        tex=nodes.new('ShaderNodeTexImage');tex.image=img
        bsdf=nodes.new('ShaderNodeEmission')
        output=nodes.new('ShaderNodeOutputMaterial')
        mat.node_tree.links.new(tex.outputs[0],bsdf.inputs[0])
        mat.node_tree.links.new(bsdf.outputs[0],output.inputs[0])
        nodes.active=tex
