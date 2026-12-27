"""Read the delivered buffers, including their embedded maps, and rasterise the
emission colour with backface culling, perspective UVs, depth and supersampling."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from math import *
import numpy as np
import io,json,struct,hashlib,sys
from functools import lru_cache
paper=(229,222,210)
ink=(48,43,40)
parts=['eaves','sinkfloor','deadwall','chimney','crossbeam','firstcasts','firstlead']
sha=lambda b:hashlib.sha256(b).hexdigest()
checksum=sha(Path("refs/low.jpg").read_bytes())
mips=[]
@lru_cache(None)
def load(name):
    f=Path('out/sw-'+name+'.glb').read_bytes()
    sig,ver,size,n=struct.unpack_from('<4s3I',f)
    assert (sig,ver,size)==(b'glTF',2,len(f))
    g=json.loads(f[20:20+n])
    def blob(i):
        v=g['bufferViews'][i];st=v['byteOffset']+n+28
        return f[st:st+v['byteLength']]
    def accessor(i):
        a=g['accessors'][i]
        return np.frombuffer(blob(a['bufferView']),'<f4' if a['componentType']==5126 else '<u2').reshape(a['count'],-1)
    pic=blob(g["images"][0]['bufferView'])
    assert sha(pic)==checksum
    if not mips:
        im=Image.open(io.BytesIO(pic))
        for i in range(8):mips.append(np.array(im.resize((1024>>i,1024>>i),Image.Resampling.BOX),dtype=np.float32))
    p=g['meshes'][0]['primitives'][0]; A=p['attributes']
    indices=accessor(p['indices']).reshape(-1,3)
    pos=accessor(A['POSITION'])[:,(0,2,1)]*(1,-1,1)
    tex=accessor(A['TEXCOORD_0'])*1024.
    return pos[indices],tex[indices]
def unit(a):return np.array(a)/np.linalg.norm(a)
def camera(look):
    z=unit(look);x=unit(np.cross(z,[0,0,1]));y=unit(np.cross(z,x))
    return np.array([x,y,z]).T
def tri(target,depth,xyz,uv,ortho=True,cull=True,flat=None,flags=0):
    h,w=depth.shape
    x,y,z=xyz.T
    a,b,c,d=x[1]-x[0],x[2]-x[0],y[1]-y[0],y[2]-y[0]
    det=a*d-b*c
    if abs(det)<1e-6 or (cull and det>0):return
    x0=max(0,int(ceil(min(x))));x1=min(w,int(max(x))+1)
    y0=max(0,int(ceil(min(y))));y1=min(h,int(max(y))+1)
    if x1<=x0 or y1<=y0:return
    dy,dx=np.ogrid[y0:y1,x0:x1]
    i=((dx-x[0])*d-(dy-y[0])*b)/det
    j=((dy-y[0])*a-(dx-x[0])*c)/det
    hit=(i>=-1e-7)&(j>=-1e-7)&(i+j<1.0000001)
    r,q=np.where(hit)
    if not len(q):return
    I=i[r,q];J=j[r,q]
    r+=y0;q+=x0
    if not ortho:
        Z=1/((1-I-J)/z[0]+I/z[1]+J/z[2])
        I*=Z/z[1];J*=Z/z[2]
    else:Z=z[0]+(z[1]-z[0])*I+(z[2]-z[0])*J
    closer=depth[r,q]>Z
    if not np.any(closer):return
    r=r[closer];q=q[closer];Z=Z[closer]
    depth[r,q]=Z
    if flat is None:
        I=I[closer];J=J[closer]
        u,v=uv.T
        factor=abs((u[1]-u[0])*(v[2]-v[0])-(u[2]-u[0])*(v[1]-v[0]))/abs(det)
        level=min(6,max(0,int(log2(max(1.,factor))*.5)))
        U=(u[0]+I*(u[1]-u[0])+J*(u[2]-u[0]))/(1<<level)-.5
        V=(v[0]+I*(v[1]-v[0])+J*(v[2]-v[0]))/(1<<level)-.5
        m=mips[level];X=U.astype(int).clip(0,len(m)-2);Y=V.astype(int).clip(0,len(m)-2)
        f=(U-X)[:,None];g=(V-Y)[:,None]
        color=(m[Y,X]*(1-f)+m[Y,X+1]*f)*(1-g)+(m[Y+1,X]*(1-f)+m[Y+1,X+1]*f)*g
    else:color=flat
    target[r,q]=color
    if flags!=0:flags[0][r,q]=flags[1]
def direction(view):
    a,b=map(radians,view)
    return (sin(a)*cos(b),-cos(a)*cos(b),sin(b))
def render(name,view,w,h,aa=2,scale=None,ret=False):
    pos,uv=load(name)
    verts=pos@camera(-np.array(direction(view)))
    mn=verts.min((0,1));mx=verts.max((0,1))
    if scale is None:scale=min(w/(mx[0]-mn[0]),h/(mx[1]-mn[1]))*.957
    verts-=(mx+mn)*.5
    verts[:,:,:2]*=scale*aa
    verts[:,:,:2]+=[w*aa*.5-.5,h*aa*.5-.5]
    img=np.full((h*aa,w*aa,3),paper,dtype='uint8')
    depth=np.full(img.shape[:2],1.e4)
    for v,t in zip(verts,uv):tri(img,depth,v,t)
    if ret:return img,depth<100
    return Image.fromarray(img).resize((w,h),Image.Resampling.LANCZOS)
def compare(picture,name,sz=820):
    board=Image.new('RGB',(sz+570,1100),paper)
    pic=picture.copy();pic.thumbnail((sz,1100));board.paste(pic,((sz-pic.width)//2,0))
    ref=Image.open('refs/sheet.jpg').resize((550,1097),Image.Resampling.LANCZOS)
    board.paste(ref,(sz+15,0));board.save('tmp/'+name+'.png')
def proof(names):
    wd=350;ht=227;grid=Image.new('RGB',(wd*4,len(names)*ht),paper)
    for i,p in enumerate(names):
        for j,v in enumerate([(13,17),(215,30),(-60,54),(-32,-25)]):
            grid.paste(render(p,v,wd-16,ht-16),(wd*j+8,ht*i+8))
    grid.save('tmp/proof.png')
    compare(grid,'board',1160)
if __name__=='__main__' and 'proof' in sys.argv:proof(sys.argv[2:] or parts)

views={
'eaves':[(-14,33),(21,-21)],
'sinkfloor':[(11,57),(-134,23)],
'deadwall':[(5,5),(-47,17)],
'chimney':[(23,15),(-132,26)],
'crossbeam':[(-12,12),(151,-16)],
'firstcasts':[(7,8),(46,30)],
'firstlead':[(27,18),(-136,35)]}
def rule(s,x,y,w,name,far):
    k=3
    image=Image.new('RGB',(w*k,45*k),paper);pen=ImageDraw.Draw(image)
    size=(19 if far else 23)*k
    font=ImageFont.load_default(size=size)
    lengths=[pen.textlength(i,font=font)+2*k for i in name]
    start=(w*k-sum(lengths)+2*k)*.5
    for a,b in ((7*k,start-18*k),(w*k-start+18*k,(w-7)*k)):
        pen.line([(a,22*k),(b,22*k)],fill=(171,160,143),width=k)
    for i,dx in zip(name,lengths):
        pen.text((start,21*k),i,font=font,anchor='lm',fill=ink)
        start+=dx
    s.paste(image.resize((w,45),Image.Resampling.LANCZOS),(x,y-22))
def sheet(scene,quality=2):
    rows=[
        (228, [('eaves',1064),('firstlead',456)]),
        (362, [('sinkfloor',771),('deadwall',749)]),
        (192, [('crossbeam',1540)]),
        (349, [('chimney',615),('firstcasts',905)]),
        (0,[]),
        (164, [('eaves',472),('sinkfloor',336),('deadwall',330),('chimney',342)]),
        (185, [('crossbeam',647),('firstcasts',479),('firstlead',374)])]
    h=scene.height+32+sum(r+74 if r else 39 for r,l in rows)
    page=Image.new('RGB',(1600,h),paper);page.paste(scene)
    y=scene.height+16;far=False
    pen=ImageDraw.Draw(page)
    pen.line([(0,930),(1600,930)],(62,55,52),width=3)
    for height,row in rows:
        if height==0:
            pen.line([(0,y+17),(1600,y+17)],(94,83,72),width=3)
            y+=39;far=True
            continue
        x=(1600-sum(w for name,w in row)-20*(len(row)-1))//2
        for p,w in row:
            name=p+('-far' if far else '')
            for j,angle in enumerate(views[p]):
                if p=='firstcasts':
                    # The low and high views have wide, shallow silhouettes.
                    # Keep the three shapes of each view together on one line.
                    split=round(height*.445)
                    offset=split if j else 0
                    pane=render(name,angle,w-8,(height-split if j else split)-8,quality)
                    page.paste(pane,(x+4,y+offset+4))
                else:
                    pane=render(name,angle,w//2-8,height,quality)
                    page.paste(pane,(x+j*(w//2)+4,y))
            rule(page,x,y+height+30,w,'sw-'+name,far)
            x+=w+20
        y+=height+74
    return page
def distant():
    strip=Image.new('RGB',(1190,400),paper)
    for i,part in enumerate(parts):
        for j,(metres,tail) in enumerate([(45,''),(45,'-far'),(90,'-far')]):
            r=render(part+tail,(24,20),164,116,aa=3,scale=1100/metres)
            strip.paste(r,(i*170,130*j))
    strip.save('tmp/game.png')
if __name__=='__main__' and 'proof' not in sys.argv:
    if 'draft' in sys.argv:scene=Image.open('tmp/street.png')
    else:
        import street
        scene=street.compose(2)
        scene.save('tmp/street.png')
    full=sheet(scene,1 if 'draft' in sys.argv else 2)
    full.save('out/sheet.png')
    full.resize((1000,round(full.height*1000/1600)),Image.Resampling.LANCZOS).save('tmp/index.png')
    compare(full,'all',700)
    distant()
