"""Sculpt the knitted kitten's face on its existing edge loops.

Coordinates in the sculpt are millimetres in the GLB (+Y up). The action
compiler always works on the original model. This pass only replaces
attributes of the face surface and its part of the colour atlas.
"""
import sys,io,struct,json
import numpy as np
from PIL import Image
from glb import File

def sculpt(a):
    p=a.get(0).astype(float)*1000
    uv=a.get(2).astype(float)*1024
    w=a.get(4).copy()
    j=a.get(3).copy()

    def skin(i,*influences):
        tot=sum(value for bone,value in influences)
        assert 0<=tot<=1.0000001
        j[i]=w[i]=0
        for k,(bone,value) in enumerate([*influences,('head',1-tot)]):
            if value>1.e-7:
                w[i,k]=value
                j[i,k]=a.bones.index(bone)

    for s,side in [(1,'.L'),(-1,'.R')]:
        # Two concentric arcs. Match opposing lid depths at the wink.
        # The painted eye compresses between these rails. The border of
        # the upper lid lives just above them and stays visible when shut.
        lower=246+s*np.arange(3,9)
        upper=lower+27
        rim=upper+27
        hood=rim+27
        x=[74,85,110,142,167,178]
        bottom=[-11,-21,-27,-27,-19,-8]
        height=np.array([16,48,58.3,58.3,48,16])
        z=np.array([303,302,295,282,267,256])
        y=903+s*2+np.array(bottom)
        p[lower]=np.c_[np.multiply(s,x),y,z]
        p[upper]=np.c_[np.multiply(s,x),y+height,z-1.5]
        p[rim]=np.c_[np.multiply(s,x),y+height+[18,15,14,14,15,18],z-[11,10,9,9,8,6]]
        p[hood]=np.c_[np.multiply(s,[71,88,117,150,178,205]),np.array([962,969,974,973,968,951])+s*2,[273,270,265,255,239,220]]
        uv[upper,1]=108
        uv[rim,1]=93
        uv[hood,1]=76
        for k in range(6):
            skin(upper[k],('lid'+side,min(1,(height[k]-.35)/58)))
            skin(rim[k],('lid'+side,min(.90,(height[k]-.35)/58*.92)))
            skin(hood[k],('brow'+side,[.10,.16,.17,.15,.09,.04][k]),('lid'+side,[.01,.30,.39,.40,.34,.04][k]))
        # Soften the influence of the brow at the outside end so the
        # severe 19-degree running pose doesn't overpower the eyes.
        for r,fac in [(354,.64),(381,.66),(408,.62)]:
            for k in range(2,8):
                i=r+s*k
                b='brow'+side
                old=a.weights(b)[i]
                if r==354:p[i,1]+=[0,2,7,16,16,9][k-2]
                elif r==381:p[i,1]+=[0,0,1,4,8,5][k-2]
                if old:skin(i,(b,float(old*fac)))
        # Ease cheek diagonals approaching the eyes.
        for k,h in enumerate([866,864,857,857],3):
            i=219+s*k
            p[i,1]=h+s*3
            p[i,0]=s*[72,98,130,164][k-3]
        for k in (7,8):
            i=219+s*k
            p[i,1]+=2
        # Muzzle. Broad paired arcs, one dimple pulled a little higher.
        # Move the split UV copies at the edge of the mouth together.
        for k,(idx,h) in enumerate(zip(
            [[(162,126),(160,124),(158,122),(156,120),(482,474),(117,118)],
             [(162,126),(164,129),(166,131),(168,133),(488,480),(135,136)]][s==1],
            [800,792+s*1.5,790+s*2.8,799+s*5.2,812+s*7.8,829+s*12.5])):
            for i in idx:
                same=np.all(a.pos[:len(p)]==a.pos[i],axis=1)
                p[same,1]=h+(0 if k==5 else (a.pos[i,1]-a.pos[idx[0],1])*1000)
                if k>=3:
                    for v in np.flatnonzero(same):
                        if k==5:skin(v,('mouth'+side,.632))
                        if k==4:skin(v,('mouth'+side,.487),('jaw',float(a.weights('jaw')[v])))
                        if k==3:skin(v,('mouth'+side,.275),('jaw',float(a.weights('jaw')[v])))
        for i in ([474,120] if s<0 else [480,133]):
            p[i:i+2,1]+=1.
        for i in ([476,484] if s<0 else [478,486]):
            p[i:i+2,1]=795.5+s*.4
        for k,hm in enumerate([841,853,852,839],2):
            i=192+s*k
            p[i,1]=hm+s*k*1.35
        skin(192+s*4,('mouth'+side,.61))
        for i in ([116,155] if s<0 else [138,170]):
            p[i,1]+=8
    # A gentle crease up the middle of the muzzle when the inner brows
    # bunch together. Symmetric weights avoid pulling the nose sideways.
    # The paired upper and lower lip borders must move together at rest.
    for i,(x,y,z) in enumerate(p[:490]):
        if z<299 or y>844 or y<765 or abs(x)>87 or i in (191,192,193):continue
        fac=np.interp(abs(x),[0,26,50,72,86,87],[.110,.121,.135,.074,.033,0])*np.interp(y,[765,785,821,852,862],[0,1,1,.35,0])
        if fac<.001:continue
        corner='mouth'+('.L' if x>0 else '.R')
        pull=float(w[i,j[i]==a.bones.index(corner)].sum())
        lower=a.weights('jaw')[i]
        if lower>.2 and y>785:
            # Keep both lips sealed through the small, closed-mouth frown.
            skin(i,('jaw',1-pull-fac),(corner,pull),('brow.L',fac*.5),('brow.R',fac*.5))
        elif lower:
            continue
        else:
            skin(i,(corner,pull),('brow.L',fac*.5),('brow.R',fac*.5))
    # Place the dominant joint first and leave empty slots at the end.
    active=np.any(w!=a.get(4),axis=1)
    order=np.argsort(-w[active],axis=1,kind='stable')
    w[active]=np.take_along_axis(w[active],order,axis=1)
    j[active]=np.take_along_axis(j[active],order,axis=1)
    pos=(p/1000).astype('<f')
    # Rebuild area-weighted normals only on the affected faces' vertices.
    n=a.get(1).copy()
    tri=a.get(5).reshape(-1,3)
    change=(pos!=a.get(0)).any(1)
    impacted=np.unique(tri[change[tri].any(1)])
    b,c,d=p[tri].transpose(1,0,2)
    tn=np.cross(c-b,d-b)
    _,unique=np.unique(pos,axis=0,return_inverse=True)
    unique=unique.ravel()
    tally=np.zeros_like(p)
    for v in tri.T:np.add.at(tally,unique[v],tn)
    raw=tally[unique[impacted]]
    n[impacted]=raw/np.linalg.norm(raw,axis=1)[:,None]
    return [pos,n,(uv/1024).astype('<f'),j,w]

def sat(t):
    return np.clip(t,0,1)
def ramp(t):
    t=sat(t)
    return t*t*(3-2*t)
def mix(a,b,t):
    return a+(np.asarray(b)-a)*np.asarray(t)[...,None]

def surface(a,attrs,u,v):
    # Inverse UV rasterisation. Paint in the sculpt's frontal plane so
    # circles stay round across the diagonal edges of the UV lattice.
    uv=attrs[2]*1024
    points=np.zeros(u.shape+(3,))
    for tri in a.get(5).reshape(-1,3):
        q=uv[tri].astype(float)
        x,y=q.min(0);X,Y=q.max(0)
        if X<58 or x>438 or Y<12 or y>180:continue
        A,B,C=q
        p=np.c_[attrs[0][tri,:2]*1000,a.uv[tri,1]*1024]
        rows=np.where((v[:,0]>=y)&(v[:,0]<=Y))[0]
        cols=np.where((u[0]>=x)&(u[0]<=X))[0]
        if not len(rows) or not len(cols):continue
        r=np.ix_(rows,cols)
        U,V=u[r]-A[0],v[r]-A[1]
        inv=np.linalg.inv(np.array([B-A,C-A]).T)
        b=inv[0,0]*U+inv[0,1]*V
        c=inv[1,0]*U+inv[1,1]*V
        take=(b>=-1e-6)&(c>=-1e-6)&(b+c<=1.000001)
        points[r]=np.where(take[...,None],p[0]+(p[1]-p[0])*b[...,None]+(p[2]-p[0])*c[...,None],points[r])
    return points.transpose(2,0,1)

def paint(a,attrs):
    src=Image.open(io.BytesIO(a.tex))
    base=np.array(src)
    # Four subpixels per direction for tiny curved catches of sunlight.
    ss=4
    v,u=(np.mgrid[16*ss:176*ss,64*ss:432*ss]+.5)/ss
    X,Y,ov=surface(a,attrs,u,v)
    def tex(x,y):
        x=x-.5;y=y-.5
        i=x.astype(int);j=y.astype(int)
        return mix(mix(base[j,i].astype(float),base[j,i+1],x-i),mix(base[j+1,i].astype(float),base[j+1,i+1],x-i),y-j)
    original=base[v.astype(int),u.astype(int)].astype(float)
    s=np.where(u>248,1,-1)
    t=abs(u-248)
    # Warp the original golden hair around the new arches. In the
    # extension of the eyelid use fur from just above the old lashes.
    ink=mix(tex(u,np.minimum(ov,114-np.maximum(0,ov-114)*.6)),
            tex(u,np.maximum(ov,160+np.maximum(0,160-ov)*.42)),ramp((v-120)/38))
    mask=ramp((t-43)/15)*ramp((188-t)/15)*ramp((v-57)/14)*ramp((170-v)/9)
    rgb=mix(original,ink,mask)
    # Retouch the golden fur around each brow. Closely spaced strokes
    # across the arch follow the eyebrow's taper.
    x=abs(X)
    fresh=tex(u,62+(v-31)*.43)
    amt=ramp((t-22)/10)*ramp((132-t)/15)*ramp((v-20)/12)*ramp((76-v)/15)
    fresh=mix(fresh,tex(u+8*s,64+.44*(v-28)),.33)
    fresh*=np.interp(v,[20,32,47,70],[.65,.79,.94,1])[...,None]
    rgb=mix(rgb,fresh,amt)
    ax=(x-119)/(38+s)
    ay=(Y-1020-s*3.2+7.7*ax**2+4.3*ax)/10.6
    noise=.52*np.sin(23*ax+3*ay)+.44*np.sin(15*ax-2*ay)+.35*np.cos(34*ax-4*ay)
    br=np.hypot(ax,ay/np.clip(1-.21*ax,.6,1.3))+.031*noise
    tuft=.6*np.sin(15*ax+5*ay+1.2*np.cos(7*ax))+.36*np.cos(32*ax+7*ay)
    rgb*=1-.18*np.exp(-((br-.84)/.5)**2)[...,None]
    brow=mix(np.array([108.,44,19]),[198,105,37],sat(.9-.57*br+.26*ay+.20*tuft+.11*noise))
    rgb=mix(rgb,brow,ramp((1.12-br)/.26))
    # Soften the tiny fan of fur at each corner of the eye.

    uu=248+s*np.where(t>115,179+(t-162)*.62,45+(t-60)*.6)
    corner=tex(uu,np.minimum(v,144+(v-144)*.25))
    rgb=mix(rgb,corner,ramp((abs(t-111.375)-48)/13)*ramp((v-91)/17)*ramp((168-v)/15)*ramp((86-abs(t-111.375))/14))
    # Brush the short tufts radiating from the outer canthus in 3-D
    # instead of stretching a few texels of fur along the cheek.
    yy=Y-(868+s*11)-.15*(x-192)
    Xf=x-196
    f=yy+.095*Xf+Xf**2*.002
    hairs=3.2*np.sin(.93*f+.06*x)+3.6*np.sin(.42*f+.09*x+.45*np.cos(.13*yy))+2.6*np.cos(.23*f+.07*x)
    honey=mix(np.array([255.,195,112]),[211,112,41],sat(.38+.32*s+yy*.0015-.16*np.cos(.071*f)))
    cheek=mix(np.array([255.,193,166]),[249,176,152],.5+.5*s)
    patch=mix(cheek,honey,ramp((yy+19+1.2*hairs)/57))
    patch+=hairs[...,None]
    rgb=mix(rgb,patch,ramp((x-156)/29)*ramp((268-x)/37)*ramp((yy+26)/32)*ramp((78-yy)/34)*ramp((v-70)/24)*ramp((175-v)/15))
    # Hand-shaped eye contours in physical space. Solid upper chocolate
    # sweep, finer lower edge, apricot reflected light on the lower rim.
    cx=126
    cy=903+s*2
    dx=x-cx;dy=Y-cy
    q=dx/51
    arc=np.sqrt(np.maximum(0,1-q*q))
    top=-3+q*2+36.7*arc
    bot=-3+q*2-25*arc
    dist=np.maximum.reduce([abs(dx)-51,dy-top,bot-dy,(108-v)*1.05,(v-156.7)*1.05])
    outer=np.sqrt((dx/57)**2+((dy-4)/42)**2)
    light=1+.13*np.exp(-((outer-1.28)/.2)**2)-.14*np.exp(-((outer-1.02)/.13)**2)
    rgb=mix(rgb,rgb*light[...,None],ramp((1.57-outer)*5)*mask)
    # A broad chocolate line that tapers towards both corners.
    edge=np.sqrt((dx/55.5)**2+((dy-q*2-7.8)/39.7)**2)
    rimcol=mix(np.array([143.,68,36]),[60,25,23],ramp((dy+25)/37))
    rgb=mix(rgb,rimcol,ramp((1.024-edge)/.052))
    # A little warm white showing at the outside, dark under the lashes.
    white=mix(np.array([255.,239,209]),[167,101,67],.75*np.exp(-np.maximum(0,top-dy)/9)+.19*(q*q))
    white=mix(white,[255,249,230],.25*ramp((-dy+3)/18))
    # Dark limbal ring, radial amber threads, and a double window light.
    ix=(dx+8.5)/1.02
    iy=(dy-2.4)*.974
    rad=np.hypot(ix,iy)
    theta=np.arctan2(iy,ix)
    iris=np.zeros_like(rgb)+[55,22,14]
    gleam=np.exp(-((iy+23)/18)**2)
    thread=(np.sin(41*theta+.23*rad)+np.sin(68*theta-.1*rad)+np.sin(93*theta+.1*rad))/3
    band=(ramp((rad-14)/13)*(.75+.22*thread)+.23)*gleam
    iris=mix(iris,[253,146,25],sat(band))
    iris=mix(iris,[48,18,15],ramp((rad-34)/3))
    iris=mix(iris,[30,14,21],ramp((27-np.hypot(ix,iy-3))/2.6))
    iris=mix(iris,[88,54,68],.39*np.exp(-((iy-15)/8)**2))
    iris=mix(iris,[255,219,119],.75*np.exp(-((rad-31)/3.1)**2)*ramp((-iy-6)/20))
    eye=mix(white,iris,ramp((39-rad)/2))
    eye=mix(eye,[63,26,23],.33*ramp((9-(top-dy))/10))
    for xx,yy,radius,color in [(-10,9,8.65,[255,255,249]),(14,-10,3.3,[255,241,204])]:
        d=np.hypot(s*ix-xx,iy-yy)
        eye=mix(eye,color,.26*np.exp(-(d/(radius*1.5))**2))
        eye=mix(eye,color,ramp((radius+1.2-d)/2.2))
    rgb=mix(rgb,eye,ramp((.5-dist)/2.3))
    # Soft, shaded flecks in the fur at the outer corners.
    d=np.hypot((dx-53)/11,(dy+1-.17*(dx-53))/3.8)
    rgb=mix(rgb,[100,42,19],.48*np.exp(-d*d)*ramp((q-.9)*10))
    base[16:176,64:432]=np.clip(rgb.reshape(160,ss,368,ss,3).mean((1,3))+.5,0,255).astype(np.uint8)
    buf=io.BytesIO()
    im=Image.fromarray(base)
    im.save(buf,'JPEG',qtables=src.quantization,subsampling=2)
    from atlas_blocks import merge
    return merge(a.tex,buf.getvalue(),(np.asarray(src)!=base).any(axis=2))

def build(before,after):
    a=File(before)
    attrs=sculpt(a)
    tex=paint(a,attrs)
    doc=a.doc
    payload=bytearray()
    for i,view in enumerate(doc['bufferViews']):
        data=attrs[i].tobytes() if i<5 else tex if i==6 else a.view(i)
        view.update(byteLength=len(data),byteOffset=len(payload))
        payload.extend(data)
        payload.extend(bytes(-len(payload)%4))
    doc['buffers'][0]['byteLength']=len(payload)
    js=json.dumps(doc,separators=(',',':')).encode()
    js+=b' '*(-len(js)%4)
    with open(after,'wb') as out:
        out.write(struct.pack('<4s4I',b'glTF',2,len(js)+len(payload)+28,len(js),0x4E4F534A))
        out.write(js);out.write(struct.pack('<I4s',len(payload),b'BIN\0'));out.write(payload)
if __name__=='__main__':build(*sys.argv[1:3])
