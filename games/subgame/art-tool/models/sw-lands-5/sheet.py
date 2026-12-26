"""Unlit GLB viewer and delivery checks. Run with python3 sheet.py.
The only geometry inputs are the serialized props in out and the near GLBs.
"""
from glb_io import *
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
from collections import Counter
import hashlib,io,math

base=Path(__file__).resolve().parent
out=base/'out'
def atlas(key):
    return 'shutin.jpg' if key=='wardrobe-shut' else 'drop.jpg'

@lru_cache(None)
def load(key,far=True):
    path=out/f'sw-{key}-far.glb' if far else base/'refs'/f'sw-{key}.glb'
    p,n,uv,buf,doc=read(path)
    source=(base/'refs'/atlas(key)).read_bytes()
    if far:
        assert buf==source
        assert set(doc['meshes'][0]['primitives'][0]['attributes'])=={'POSITION','NORMAL','TEXCOORD_0'}
        assert doc['meshes'][0]['name']==('wardrobe' if key=='wardrobe-shut' else 'hard')
        assert doc['materials'][0]['name']==('Linen & walnut' if key=='wardrobe-shut' else 'set')
        assert len(doc['materials'])==len(doc['images'])==len(doc['meshes'])==len(doc['nodes'])==1
        assert len(p)<=limits[key]
        assert 'KHR_materials_unlit' in doc['materials'][0]['extensions']
    return p,n,uv,buf or source

@lru_cache(None)
def texture(blob):
    im=Image.open(io.BytesIO(blob)).convert('RGB')
    assert im.size==(1024,1024)
    return np.array(im)

def brightness(p,t,buf):
    # Stratified surface integration, sRGB luma on each face.
    x=np.arange(1,4097)[:,None]
    u,v=np.mod(x*np.array([.7548776662466927,.5698402909980532]),1).T
    u=np.sqrt(u)
    weights=np.stack((1-u,u*(1-v),u*v),axis=1)
    ar=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    avg=[]
    im=texture(buf)
    for start in range(0,len(p),24):
        uv=(weights@t[start:start+24]*1024).astype(int)
        avg.extend(np.mean(im[uv[:,:,1],uv[:,:,0]]@[.2126,.7152,.0722],axis=1))
    return [np.average(avg,weights=w) if w.sum()>0 else 0 for w in
           (np.linalg.norm(ar,axis=1),np.maximum(0,ar[:,2]),np.maximum(0,-ar[:,2]))]

def edges(p):
    ids={}
    def ident(v):
        return ids.setdefault(tuple(v),len(ids))
    return Counter((ident(v),ident(w)) for tri in p for v,w in zip(tri,np.roll(tri,-1,axis=0)))

def geometry(key,p):
    assert np.linalg.det(p).sum()>0
    # Look for non-adjacent triangles crossing at an edge, plus positive
    # area overlap in any coplanar pair. Boundary contacts are intentional.
    tri_edges=np.roll(p,-1,axis=1)-p
    normals=np.cross(tri_edges[:,0],tri_edges[:,1])
    normals/=np.linalg.norm(normals,axis=1,keepdims=True)
    for i,(a,b,c) in enumerate(p):
        for j,tri in enumerate(p):
            if i==j:continue
            if np.any(tri.min(0)>p[i].max(0)) or np.any(tri.max(0)<p[i].min(0)):continue
            if np.max(abs((tri-a)@normals[i]))<1.e-7:
                axes=np.cross(normals[i],np.vstack((tri_edges[i],tri_edges[j]))).T
                left,right=p[i]@axes,tri@axes
                overlap=np.minimum(left.max(0),right.max(0))-np.maximum(left.min(0),right.min(0))
                assert np.min(overlap)<1.e-7,(key,i,j)
                continue
            for x,y in zip(tri,np.roll(tri,1,axis=0)):
                mat=np.stack([b-a,c-a,x-y],axis=1)
                if abs(np.linalg.det(mat))<1.e-10:continue
                s,r,f=np.linalg.solve(mat,x-a)
                hit=s>=-1.e-7 and r>=-1.e-7 and s+r<=1+1.e-7 and 1.e-7<f<1-1.e-7
                assert not hit,(key,i,j)
    points=np.unique(p.reshape(-1,3),axis=0)
    if key in ('heap','heap-b'):
        rim=points[(abs(points[:,0])==2)|(points[:,1]==0)|(points[:,1]==3)]
        assert set(map(tuple,rim))=={(x,y,0) for x in (-2,2) for y in (0,3)}
        segs=edges_as_points(p)
        for x in (-2,2):assert frozenset([(x,0,0),(x,3,0)]) in segs
        for y in (0,3):assert frozenset([(-2,y,0),(2,y,0)]) in segs
    if key=='heap-top':
        left=points[points[:,0]==-2][:,1:]
        right=points[points[:,0]==2][:,1:]
        assert np.array_equal(left,right) and np.isclose(left[:,0].max(),.9)
        assert frozenset([(-2,0,0),(2,0,0)]) in edges_as_points(p)
    if key in ('gable','mirror'):
        # Cast a complete front-to-back ray through the window / looking glass.
        ray=np.array([-1.60,3.4] if key=='gable' else [0.,1.])
        for tri in p[:,:,:2]:
            a,b,c=tri
            mat=np.stack((b-a,c-a),axis=1)
            if abs(np.linalg.det(mat))>1.e-8:
                u,v=np.linalg.solve(mat,ray-a)
                assert u<0 or v<0 or u+v>1

def edges_as_points(p):
    return {frozenset((tuple(a),tuple(b))) for tri in p for a,b in zip(tri,np.roll(tri,1,axis=0))}

def check():
    table=[]
    for key in limits:
        p,n,t,buf=load(key)
        q,_,qt,qbuf=load(key,False)
        assert np.allclose(p.min((0,1)),q.min((0,1))) and np.allclose(p.max((0,1)),q.max((0,1)))
        assert t.min()>=0 and t.max()<=1
        cr=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
        assert np.min(np.sum(cr*n[:,0],axis=1))>0
        assert np.allclose(cr/np.linalg.norm(cr,axis=1,keepdims=True),n[:,0],atol=1e-5)
        assert np.linalg.norm(np.roll(p,1,axis=1)-p,axis=2).min()>=.04
        geometry(key,p)
        counts=edges(p)
        assert all(v==counts[b,a]==1 for (a,b),v in counts.items())
        verts={a for a,b in counts}
        shells=0
        while verts:
            todo={verts.pop()}
            while todo:
                x=todo.pop()
                found={b for a,b in counts if a==x and b in verts}
                todo.update(found)
                verts-=found
            shells+=1
        assert shells==1
        ref=brightness(q,qt,qbuf)
        far=brightness(p,t,buf)
        print(key,len(p),'near all / front / back',np.round(ref,2),'far',np.round(far,2),'change',round(100*(far[0]/ref[0]-1),2),'%')
        assert abs(far[0]/ref[0]-1)<.06
        table.append((key,len(p),shells,ref[0],far[0],hashlib.sha256(buf).hexdigest()))
    return table

# Direct emission rasterizer. Interpolate the glTF UVs in perspective using
# reciprocal depth. Multisample and resolve in linear light for the small views.
def linear(c):
    return np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4)
def srgb(c):
    return np.where(c<=.0031308,12.92*c,1.055*np.maximum(c,0)**(1/2.4)-.055)
@lru_cache(None)
def mip(blob):
    maps=[linear(texture(blob).astype('f')/255)]
    for i in range(8):
        m=maps[-1]
        maps.append(.25*(m[::2,::2]+m[::2,1::2]+m[1::2,::2]+m[1::2,1::2]))
    return maps
def sample(maps,uv,level):
    def bilinear(im):
        v=uv*len(im)-.5
        i=np.floor(v).astype(int)
        a,b=(v-i).T
        x,y=i.T
        x=x.clip(0,len(im)-2)
        y=y.clip(0,len(im)-2)
        a=a[:,None]
        b=b[:,None]
        return (im[y,x]*(1-a)+im[y,x+1]*a)*(1-b)+(im[y+1,x]*(1-a)+im[y+1,x+1]*a)*b
    level=min(max(level,0),len(maps)-2)
    k=int(level)
    result=bilinear(maps[k])
    if level==k:return result
    return result+(bilinear(maps[k+1])-result)*(level-k)

class Render:
    def __init__(self,w,h,bg,ss=2):
        self.ss=ss
        self.w,self.h=w*ss,h*ss
        self.rgb=np.empty((h*ss,w*ss,3),'f')
        self.rgb[:]=linear(np.array(bg)/255)
        self.depth=np.full((self.h,self.w),np.inf,'f')
    def draw(self,xy,depth,uv,blob,mist=False,flip=False):
        vertices=xy*self.ss
        a,b,c=vertices.transpose(1,0,2)
        dx,dy=(b-a).T
        ex,ey=(c-a).T
        det=dx*ey-ex*dy
        keep=det>1.e-6 if flip else det< -1.e-6
        mins=np.maximum(0,np.floor(vertices.min(1))).astype(int)
        maxs=np.minimum([self.w,self.h],np.ceil(vertices.max(1))).astype(int)
        for i in np.flatnonzero(keep):
            x0,y0=mins[i]
            x1,y1=maxs[i]
            if x0>=x1 or y0>=y1:continue
            inv=np.array([[ey[i],-ex[i]],[-dy[i],dx[i]]])/det[i]
            x=np.arange(x0,x1)+.5-a[i,0]
            y=np.arange(y0,y1)[:,None]+.5-a[i,1]
            j=inv[0,0]*x+inv[0,1]*y
            k=inv[1,0]*x+inv[1,1]*y
            iy,ix=np.nonzero((j>=-1.e-8)&(k>=-1.e-8)&(j+k<=1+1.e-8))
            if not len(iy): continue
            j,k=j[iy,ix],k[iy,ix]
            bary=np.array([1-j-k,j,k]).T/depth[i]
            d=1/bary.sum(1)
            iy+=y0
            ix+=x0
            test=d<self.depth[iy,ix]
            if not np.any(test):continue
            iy,ix,d=iy[test],ix[test],d[test]
            st=(bary[test]@uv[i])*d[:,None]
            deriv=(uv[i,1:]-uv[i,0]).T@inv
            size=1024*min(np.linalg.norm(deriv[0]),np.linalg.norm(deriv[1]))
            rgb=sample(mip(blob),st,np.log2(max(1.,size*.9)))
            if mist:
                amount=1-np.exp(-.0029*d[:,None])
                rgb+=amount*(paperlight-rgb)
            self.depth[iy,ix]=d
            self.rgb[iy,ix]=rgb
    def finish(self):
        r=self.rgb.reshape(self.h//self.ss,self.ss,self.w//self.ss,self.ss,3).mean((1,3))
        return Image.fromarray(np.uint8(np.clip(np.round(srgb(r)*255),0,255)))

paper=(238,233,220)
paperlight=linear(np.array(paper)/255)
ink=(43,40,37)
soft=(100,88,72)
line=(171,158,137)
def single(key,sz,yaw,tilt=6):
    w,h=sz
    p,n,uv,blob=load(key)
    a,b=np.radians([yaw,tilt])
    sx,cx=np.sin(a),np.cos(a)
    sy,cy=np.sin(b),np.cos(b)
    rot=np.array([[cx,0,-sx],[sx*sy,-cy,cx*sy],[sx*cy,sy,cx*cy]])
    proj=p@rot.T
    z=proj[:,:,2]
    xy=proj[:,:,:2]
    hi=xy.max((0,1))
    lo=xy.min((0,1))
    scale=min((np.array(sz)-4)/(hi-lo))
    xy=(xy-(hi+lo)/2)*scale+np.array(sz)/2
    r=Render(w,h,paper)
    r.draw(xy,2000-z,uv,blob)
    return r.finish()

def wall(dist,far):
    w,h=796,243
    r=Render(w,h,paper,3)
    # A matched, off-axis perspective pair. Eye is at 1.63 metres.
    length=865
    horizon=h*.54+length*1.9/dist
    yaw=math.radians(7)
    s,c=math.sin(yaw),math.cos(yaw)
    def cam(x,y,z):
        depth=dist-s*x-c*z
        return w*.5+length*(x*c-z*s)/depth,horizon-length*(y-1.63)/depth,depth
    ground=np.arange(r.h)[:,None,None]/r.ss-horizon
    r.rgb[:]=paperlight-np.clip((ground+72)/230,0,1)*np.array([.066,.068,.064])
    for j in range(10):
        for i in range(3):
            key='heap-top' if i==2 else 'heap-b' if (j+10*i)%4==3 else 'heap'
            p,_,t,blob=load(key,far)
            x,y,z=p.transpose(2,0,1)
            flip=j%2
            u,v,d=cam(4*j-18+(-x if flip else x),y+3*i,z)
            r.draw(np.stack((u,v),axis=-1),d,t,blob,True,flip)
    draw=ImageDraw.Draw
    manx=-12.75
    mz=4.
    # Scale silhouette in metres, with shoulders, bent elbows and a split stance.
    outline=[(-.13,0),(-.17,.025),(-.15,.08),(-.15,.35),(-.165,.49),(-.153,.61),
       (-.164,.84),(-.14,.97),(-.17,1.24),(-.206,1.09),(-.19,.90),(-.21,.80),
       (-.25,.79),(-.282,.86),(-.261,.945),(-.289,1.136),(-.25,1.329),(-.228,1.414),
       (-.194,1.464),(-.063,1.514),(-.061,1.568),(-.096,1.636),(-.103,1.735),
       (-.068,1.79),(-.011,1.8),(.064,1.785),(.092,1.738),(.094,1.636),
       (.052,1.56),(.064,1.51),(.2,1.464),(.24,1.403),(.294,1.135),(.284,.944),
       (.3,.866),(.276,.791),(.229,.81),(.218,.905),(.22,1.095),(.175,1.24),
       (.143,1.065),(.166,.921),(.142,.617),(.162,.451),(.132,.091),(.176,.042),
       (.177,0),(.046,0),(.063,.087),(.034,.34),(.029,.506),(-.003,.776),
       (-.057,.49),(-.053,.317),(-.076,.076),(-.068,0)]
    image=Image.fromarray(np.uint8(np.clip(np.round(srgb(r.rgb)*255),0,255)))
    draw(image).polygon([(round(px*r.ss),round(py*r.ss)) for px,py,d in
                         [cam(manx+x,y,mz) for x,y in outline]],fill=(42,39,37))
    return image.resize((w,h),Image.Resampling.LANCZOS)

def sheet(table):
    im=Image.new('RGB',(1600,1880),paper)
    d=ImageDraw.Draw(im)
    def label(x,y,words,size,font='Menlo.ttc',fill=ink,align='lm'):
        try:face=ImageFont.truetype(font,size)
        except OSError:face=ImageFont.load_default(size=size)
        d.text((x,y),words,font=face,fill=fill,anchor=align)
    def rule(y,x1=42,x2=1558):d.line([x1,y,x2,y],line)
    label(42,67,'The Dropfields',67,'Baskerville.ttc')
    label(1558,51,'DISTANT FORMS     /     45–120 m',21,fill=soft,align='rm')
    label(1558,84,'Furniture, wall and gable',26,'Baskerville.ttc',align='rm')
    rule(123)
    for no,(key,num,*_) in enumerate(table):
        cx=(287,800,1313)[no%3]
        y=162 if no<3 else 787
        label(cx-222,y,'0'+str(no+1),18,fill=soft)
        label(cx-172,y,'sw-'+key+'-far',19)
        label(cx+222,y,str(num)+' tri',16,fill=soft,align='rm')
        if no<3:
            a=single(key,(446,328),10 if no==1 else -10,4 if no!=2 else 4)
            b=single(key,(338,201),142,12 if no!=2 else 16)
            im.paste(a,(cx-223,y+32))
            im.paste(b,(cx-169,y+382))
        else:
            extent=(264,189,214)[no-3]
            for pos,az in enumerate([(-6,153),(13,146),(-16,144)][no-3]):
                tw=(231,214,224)[no-3]
                a=single(key,(tw,338),az,7 if pos==0 else 12)
                im.paste(a,(cx+(-tw-9 if pos==0 else 9),y+34))
    rule(756)
    rule(1198)
    label(42,1247,'The wall',43,'Baskerville.ttc')
    label(1558,1247,'10 × 2 modules   /   1.80 m figure   /   matched cameras',18,fill=soft,align='rm')
    for j,dist in enumerate((50,90)):
        y=1308+286*j
        for i,far in enumerate([True,False]):
            label(45+i*802,y,('%d m   /   '%dist)+('FAR' if far else 'NEAR'),19,fill=soft)
            im.paste(wall(dist,far),(i*804,y+21))
        d.line([800,y-10,800,y+264],line)
    im.save(out/'sheet.png')

def notes(table):
    lines=['# The Dropfields · 45–120 m','',
           '| File | Triangles | Closed shells | JPEG | Near luma | Far luma | Change |',
           '| --- | ---: | ---: | --- | ---: | ---: | ---: |']
    for key,num,shells,near,far,digest in table:
        lines.append(f'| sw-{key}-far.glb | {num} / {limits[key]} | {shells} | 1024 × 1024 | {near:.1f} | {far:.1f} | {far/near-1:+.1%} |')
    lines.extend(['','Luma is the surface-area-weighted mean of the sRGB texture on a 0–255 scale, sampled 4,096 times per triangle. All six bounds match their near forms. The heaps meet on the original 4 × 3 m rim. Both cap ends reach 0.90 m.',
                  '', '## Embedded JPEG checksums', '',
                  'Each SHA-256 below was computed on the image buffer view read back from the GLB. The build also compared every byte with the source JPEG.','',
                  '| Source | Matching GLBs | SHA-256 |','| --- | --- | --- |'])
    for source in ['drop.jpg','shutin.jpg']:
        digest=hashlib.sha256((base/'refs'/source).read_bytes()).hexdigest()
        names=', '.join('sw-'+k+'-far.glb' for k,*_,h in table if h==digest)
        lines.append(f'| refs/{source} | {names} | `{digest}` |')
    lines.extend(['','## What still shows','',
        'The mirrored wall repeats most visibly at the bedposts. The gable loses its narrow mullion, the mirror carries its arch in the paint, and the shut wardrobe uses one broad floral panel under a shallow peaked cornice.',
        '', '## Rebuild', '',
        'Run `node blender.mjs make.py` in the project folder. If macOS cannot start Blender, `python3 make.py --portable` packs the same vertices, faces and UVs using NumPy. Run `python3 sheet.py` for just the GLB checks, notes and unlit sheet.'])
    (out/'notes.md').write_text('\n'.join(lines)+'\n')

if __name__=='__main__':
    table=check()
    notes(table)
    sheet(table)
