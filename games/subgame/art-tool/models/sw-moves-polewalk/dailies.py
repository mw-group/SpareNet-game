"""Rasterize the exported triangles using the actual unlit base colours."""
from motionio import *
from PIL import Image, ImageDraw, ImageFont
import functools
SALT=(239,238,230)
INK=(25,42,55)
PAPER=(247,246,240)
STEEL=(55,81,96)
orange=(178,76,43)
def typeface(size):
    return ImageFont.load_default(size)
def drawtext(im,xy,txt,sz,fill=INK,anchor='la'):
    ImageDraw.Draw(im).text(xy,txt,fill,font=typeface(sz),anchor=anchor)
def camera(deg,alt=0):
    return yaw(deg)@pitch(-alt)@np.array([[-1.,0,0],[0,0,1],[0,-1,0]])
def colors(gl):
    if not hasattr(gl,'maps'):
        gl.maps=[np.array(Image.open(io.BytesIO(gl.image(i))).convert('RGB')) for i in range(len(gl.g['images']))]
    return gl.maps
def raster(gl,pts,w,h,scale,cx,base,bg,ss=2,weapon=False):
    H,W=h*ss,w*ss
    zbuf=np.full((H,W),-1e5)
    rgb=np.full((H,W,3),bg,np.uint8)
    for m,p in zip(gl.meshes,pts):
        if weapon and m is gl.meshes[0]:continue
        tex=colors(gl)[m['im']]
        P=(p*scale+[cx,base,0])*ss
        T=P[m['F']]
        # rasterise triangle bounding boxes in packs; take the foremost UV sample
        mn=np.maximum(np.ceil(T[:,:,:2].min(1)).astype(int),0)
        mx=np.minimum(np.floor(T[:,:,:2].max(1)).astype(int),[W-1,H-1])
        widths=np.maximum(mx-mn+1,0)
        cnt=widths.prod(1)
        A,B,D=(T[:,i] for i in range(3))
        e=A-D; f=B-D
        det=e[:,0]*f[:,1]-e[:,1]*f[:,0]
        cnt[np.abs(det)<1e-7]=0
        j=np.repeat(np.arange(len(cnt)),cnt)
        ix=np.arange(len(j))-(np.cumsum(cnt)-cnt)[j]
        x=mn[j,0]+ix%widths[j,0]
        y=mn[j,1]+ix//widths[j,0]
        dx=x-D[j,0];dy=y-D[j,1]
        a=(f[j,1]*dx-f[j,0]*dy)/det[j]
        b=(e[j,0]*dy-e[j,1]*dx)/det[j]
        keep=(a>=-1e-6)&(b>=-1e-6)&(a+b<=1.000001)
        x,y,j,a,b=(k[keep] for k in [x,y,j,a,b])
        z=D[j,2]+e[j,2]*a+f[j,2]*b
        np.maximum.at(zbuf,(y,x),z)
        keep=z>=zbuf[y,x]
        x,y,j,a,b=(k[keep] for k in [x,y,j,a,b])
        uv=m['U'][m['F'][j]]
        u,vv=((uv[:,0]*a[:,None]+uv[:,1]*b[:,None]+uv[:,2]*(1-a-b)[:,None])*tex.shape[0]-.5).T
        u=np.clip(u,0,len(tex)-1.01);vv=np.clip(vv,0,len(tex)-1.01)
        i=u.astype(int);k=vv.astype(int);r=(u-i)[:,None];s=(vv-k)[:,None]
        rgb[y,x]=mix(mix(tex[k,i],tex[k,i+1],r),mix(tex[k+1,i],tex[k+1,i+1],r),s)
    return Image.fromarray(rgb).resize((w,h),Image.Resampling.LANCZOS)
def bounds(projs,limit=0):
    mn,mx=np.inf,-np.inf
    for pp in projs:
        for k in pp:
            mn=np.minimum(mn,k.min(0));mx=np.maximum(mx,k.max(0))
    return mn,mx
def sequence(gl,n,N=12):
    seq=[]
    for t in np.linspace(0,gl.clips[n][0][-1],N,endpoint=n in ['light','hurt','roll','heavy','pole-toss']):
        f=gl.pose(n,t);seq.append((f,gl.points(f)))
    return seq
def row(gl,seq,cam,w,h,ss=2,bg=SALT,scale=None,path=False):
    projs=[[np.einsum('ni,ij->nj',p,cam) for p in points] for f,points in seq]
    assert all(np.isfinite(p).all() for frame in projs for p in frame)
    mn,mx=bounds(projs)
    span=mx-mn
    if scale is None:scale=min((w-10)/span[0],(h-10)/span[1])
    cx=(w-(mx[0]+mn[0])*scale)*.5
    base=(h-(mx[1]+mn[1])*scale)*.5
    strip=Image.new('RGB',(len(seq)*w,h),bg)
    for i,pp in enumerate(projs):
        im=raster(gl,pp,w,h,scale,cx,base,bg,ss)
        strip.paste(im,(w*i,0))
    if path:
        pts=[(w*i+cx+(tip(f)@cam)[0]*scale,base+(tip(f)@cam)[1]*scale) for i,(f,p) in enumerate(seq)]
        for x,y in pts: ImageDraw.Draw(strip).ellipse((x-3,y-3,x+3,y+3),outline=orange,width=1)
    return strip
def reference():
    for path,fn in [('sw-body','first'),('sw-moves-walk','legs'),('sw-moves-pole','poles')]:
        a=File('refs/'+path+'.glb')
        w,h,N=178,181,10
        sheet=Image.new('RGB',(N*w,len(a.clips)*(h+22)),SALT)
        for j,n in enumerate(a.clips):
            y=j*(h+22)
            drawtext(sheet,(8,y+2),n,17)
            sheet.paste(row(a,sequence(a,n,N),camera(122 if 'strafe' in n else 82,5),w,h,ss=2),(0,y+22))
        sheet.save('tmp/'+fn+'.jpg',quality=95)
if __name__=='__main__' and 'refs' in sys.argv:reference()
def review(tag,source,wh=188,select=None):
    if source=='anim':
        from controls import control,keys,pole,dur
        gl=pole
        def get(n):
            fs=[control(n,t) for t in np.linspace(0,dur[n],12,endpoint=n=='toss')]
            return [(f,gl.points(f)) for f in fs]
        names=list(dur)
    else:
        gl=File(out_path)
        get=lambda n:sequence(gl,'pole-'+n)
        names=[n[5:] for n in gl.clips]
    names=select or names
    for start in range(0,len(names),3):
        group=names[start:start+3]
        w,h=wh,wh
        sheet=Image.new('RGB',(w*12,(h*3+25)*len(group)),SALT)
        for j,n in enumerate(group):
            seq=get(n)
            top=j*(h*3+25)
            drawtext(sheet,(8,top+3),n,18)
            for i,view in enumerate([(90,0),(0,3),(142,10)]):
                sheet.paste(row(gl,seq,camera(*view),w,h,ss=2,bg=PAPER if i==1 else SALT,path=True),(0,top+25+h*i))
        sheet.save('tmp/%s-%d.jpg'%(tag,start//3),quality=94)
        print(tag,group,flush=True)
if __name__=='__main__' and 'review' in sys.argv:review(*sys.argv[2:4])

def spaced(im,x,y,caption,size=13,fill=STEEL,gap=1,center=False):
    font=typeface(size)
    w=sum(font.getlength(c)+gap for c in caption)-gap
    if center:x-=.5*w
    d=ImageDraw.Draw(im)
    for c in caption:
        d.text((round(x),y),c,fill=fill,font=font,anchor='lm')
        x+=font.getlength(c)+gap
def sheet():
    # View stations are Cycles emission proofs from the Blender armature.
    # Each film row is rasterized directly from the exported, interpolated GLB.
    from controls import speeds
    g=File(out_path)
    ice=(219,229,231);light=(249,248,244);sand=(241,241,234)
    rust=(169,70,38);small=(68,88,102);rule=(188,198,197)
    head=628
    heights=[162,205,198,164,164,162,162,162,162,162,162]
    W=1600;H=head+sum(heights)+20
    im=Image.new('RGB',(W,H),light)
    d=ImageDraw.Draw(im)
    d.rectangle((0,0,W,head-1),fill=ice)
    d.rectangle((0,0,W,7),fill=INK)
    d.rectangle((0,0,190,7),fill=rust)
    spaced(im,43,40,'CHARACTER MOTION     /     POLEWALK',14,rust,2)
    drawtext(im,(40,56),'Hand scale',59,INK,anchor='lt')
    drawtext(im,(383,103),'11 actions    /    30 fps',21,STEEL,'ls')
    # inset weapon in its true local coordinates, y along the shaft
    b=File('refs/sw-pole.glb')
    coords=b.arr(0)[:,[1,0,2]]*[1,1,-1]
    inset=raster(g,[None,coords],474,76,199,127,38,ice,4,True)
    im.paste(inset,(1094,27))
    spaced(im,1024,65,'2.30 m',15,STEEL,1)
    d.line((42,138,1558,138),fill=(164,183,188))
    for file,mid,label in [('front',169,'FRONT'),('side',569,'RIGHT SIDE'),('back',970,'BACK'),('angle',1330,'REAR THREE QUARTERS')]:
        obj=Image.open('tmp/'+file+'.png').convert('RGBA')
        obj=obj.resize((int(obj.width*.476),int(obj.height*.476)),Image.Resampling.LANCZOS)
        im.paste(obj,(mid-obj.width//2,145),obj)
        spaced(im,mid,596,label,14,small,2,True)
    y=head
    for j,(n,(ts,data)) in enumerate(g.clips.items()):
        h=heights[j]
        bg=light if j%2==0 else sand
        d.rectangle((0,y,W,y+h-1),fill=bg)
        d.line((0,y,W,y),fill=rule)
        drawtext(im,(30,y+27),f'{j+1:02}',17,rust,'lm')
        drawtext(im,(71,y+26),n,24,INK,'lm')
        if n[5:] in speeds:
            meta=f'{norm(speeds[n[5:]]):.1f} m/s'
        elif n=='pole-toss':
            meta='Release at 0.30 s'
        else:
            meta=''
        drawtext(im,(1324,y+27),meta,16,small,'rm')
        drawtext(im,(1446,y+27),f'{ts[-1]/30:.2f} s',18,INK,'rm')
        spaced(im,1512,y+27,'LOOP' if j<10 else 'ONCE',14,rust,2,True)
        seq=sequence(g,n)
        strip=row(g,seq,camera(90),130,h-54,ss=5,bg=bg)
        im.paste(strip,(20,y+42))
        for k in range(1,12):
            x=20+130*k
            d.line((x,y+53,x,y+h-21),fill=tuple(int(.94*l+.06*m) for l,m in zip(bg,INK)))
        y+=h
    d.rectangle((0,H-10,W,H),fill=INK)
    im.save('out/sheet.png')
if __name__=='__main__' and 'sheet' in sys.argv:sheet()
