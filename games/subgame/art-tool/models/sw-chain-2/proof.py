"""Unlit, supersampled triangle proofs made entirely from the written GLBs.
Run python3 proof.py after node blender.mjs make.py. No scene or Blender data is used here.
"""
from pathlib import Path
from io import BytesIO
from math import sin,cos,radians,sqrt
from PIL import Image, ImageDraw, ImageFont
from collections import Counter
import numpy as np, json, hashlib, struct, sys, os, time
os.chdir(Path(__file__).resolve().parent)
atlas=Path('refs/chainset.jpg').read_bytes()
sha=hashlib.sha256(atlas).hexdigest()
cache={}
def load(name):
    global levels
    if name in cache:return cache[name]
    raw=Path('out',name+'.glb').read_bytes()
    magic,ver,n,jlen,typ=struct.unpack('<4sIII4s',raw[:20])
    assert (magic,ver,n,typ)==(b'glTF',2,len(raw),b'JSON')
    doc=json.loads(raw[20:20+jlen])
    b=raw[28+jlen:]
    def block(k):
        v=doc['bufferViews'][k]
        o=v.get('byteOffset',0)
        return b[o:o+v['byteLength']]
    picture=block(doc['images'][0]['bufferView'])
    assert picture==atlas and len(doc['images'])==len(doc['materials'])==len(doc['meshes'])==1
    assert doc['meshes'][0]['name']=='hard' and doc['materials'][0]['name']=='set'
    if not cache:
        jpg=Image.open(BytesIO(picture)).convert('RGB')
        levels=[np.asarray(jpg.resize((1024>>i,1024>>i),Image.Resampling.BOX),dtype=np.float32) for i in range(7)]
    def attr(i):
        a=doc['accessors'][i]
        return np.frombuffer(block(a['bufferView']),{5126:'<f4',5123:'<u2'}[a['componentType']]).reshape(a['count'],-1)
    prim=doc['meshes'][0]['primitives'][0]
    ids=attr(prim['indices']).reshape(-1,3)
    pos,tc,norm=[attr(prim['attributes'][k])[ids] for k in ('POSITION','TEXCOORD_0','NORMAL')]
    assert np.all(np.isfinite(tc)) and np.all((tc>0)&(tc<1))
    assert np.allclose(np.linalg.norm(norm,axis=2),1,atol=1e-4)
    geom=pos[:,:,[0,2,1]]*np.array([1,-1,1])
    cache[name]=[(p,uv*1024) for p,uv in zip(geom,tc)]
    return cache[name]
def normalize(a):return a/np.linalg.norm(a)
def view(az,el):
    a=radians(az);e=radians(el)
    return np.array([[cos(a),sin(a),0],[-sin(a)*sin(e),cos(a)*sin(e),cos(e)],[sin(a)*cos(e),-cos(a)*cos(e),sin(e)]])
def sample(u,v,mip):
    tex=levels[mip];n=len(tex)
    x=np.clip(u/2**mip-.5,0,n-1.01);y=np.clip(v/2**mip-.5,0,n-1.01)
    i=x.astype(np.int32);j=y.astype(np.int32)
    f=(x-i)[:,None];g=(y-j)[:,None]
    return (tex[j,i]*(1-f)+tex[j,i+1]*f)*(1-g)+(tex[j+1,i]*(1-f)+tex[j+1,i+1]*f)*g
def render(scene,w,h,az=0,el=0,bg=(232,225,211),ss=2,pad=.91,cam=None,fog=None,mask=False):
    W,H=ss*w,ss*h
    pts=np.array([p for p,*_ in scene])
    if cam is None:
        proj=pts@view(az,el).T
        m=proj.min(axis=(0,1));M=proj.max(axis=(0,1))
        factor=min(W/(M[0]-m[0]),H/(M[1]-m[1]))*pad
        proj[:,:,:2]=(proj[:,:,:2]-(m+M)[:2]*.5)*np.array([factor,-factor])+[W*.5,H*.5]
        zs=proj[:,:,2].copy()
        proj[:,:,2]=1
    else:
        eye,focus,lens=cam
        d=normalize(np.subtract(focus,eye))
        x=normalize(np.cross(d,[0,0,1]))
        y=np.cross(d,x)
        proj=(pts-eye)@np.array([x,y,d]).T
        proj[:,:,2]=1/np.where(proj[:,:,2]==0,.001,proj[:,:,2])
        proj[:,:,:2]=proj[:,:,:2]*proj[:,:,2:]*lens*W+[W*.5,H*.5]
        zs=proj[:,:,2].copy()
    pixels=np.full((H,W,3),bg,dtype=np.uint8)
    depth=np.full((H,W),-1e6,np.float32)
    for k in np.argsort(-zs.mean(axis=1)):
        (x0,y0,p0),(x1,y1,p1),(x2,y2,p2)=proj[k]
        if min(p0,p1,p2)<=0:continue
        a=max(0,int(min(x0,x1,x2)));b=min(W,int(max(x0,x1,x2)+1))
        c=max(0,int(min(y0,y1,y2)));e=min(H,int(max(y0,y1,y2)+1))
        if b<=a or e<=c:continue
        x1-=x0;x2-=x0;y1-=y0;y2-=y0
        det=x1*y2-y1*x2
        if abs(det)<1e-6:continue
        uvs=scene[k][1]
        if np.ndim(uvs)==2:
            du=uvs[1]-uvs[0];dv=uvs[2]-uvs[0]
            dx=(y2*du-y1*dv)/det;dy=(x1*dv-x2*du)/det
            lod=min(6,max(0,int(np.log2(max(1,min(np.linalg.norm(dx),np.linalg.norm(dy))))+.35)))
        xx=np.arange(a,b)+.5-x0
        for row in range(c,e,max(24,260000//(b-a))):
            end=min(e,row+max(24,260000//(b-a)))
            yy=np.arange(row,end)[:,None]+.5-y0
            u=(xx*y2-yy*x2)/det;v=(yy*x1-xx*y1)/det
            z0,z1,z2=zs[k]
            z=z0+u*(z1-z0)+v*(z2-z0)
            sub=depth[row:end,a:b]
            use=(u>=-1e-7)&(v>=-1e-7)&(u+v<=1.0000001)&(z>sub)
            if not use.any():continue
            sub[use]=z[use]
            target=pixels[row:end,a:b]
            if np.ndim(uvs)==1:target[use]=uvs;continue
            u=u[use];v=v[use];div=p0+u*(p1-p0)+v*(p2-p0)
            tc=uvs[0]+(u*p1/div)[:,None]*du+(v*p2/div)[:,None]*dv
            rgb=sample(tc[:,0],tc[:,1],lod)
            if len(scene[k])>2:
                wash=scene[k][2]
                rgb=rgb*(1-wash)+np.array(bg)*wash
            target[use]=rgb
    if mask:return depth>-10000,pixels
    return Image.fromarray(pixels).resize((w,h),Image.Resampling.LANCZOS)
def review(names):
    ref=Image.open('refs/sheet.jpg')
    paper=(232,225,211)
    im=Image.new('RGB',(1560,len(names)*660+280),paper)
    im.paste(ref.crop((15,1815,785,2095)),(0,0))
    im.paste(ref.crop((15,1290,805,1570)),(770,0))
    for i,k in enumerate(names):
        scene=load('sw-'+k)
        for j,(az,el) in enumerate([(0,0),(90,0),(180,0),(32,18),(-125,28),(-90,-10)]):
            xx=(j%3)*520;yy=280+660*i+j//3*330
            im.paste(render(scene,520,330,az,el,paper,2,.88),(xx,yy))
    im.save('tmp/look.png')
if __name__=='__main__':review(sys.argv[1:])
