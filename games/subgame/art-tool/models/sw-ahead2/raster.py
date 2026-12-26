"""Flat, double-sided glTF renderer for the two Ahead assets. All sampling in NumPy."""
import io
import numpy as np
from PIL import Image
from asset import read, raw, acc, mesh, mat, rot, unit

class Model:
    def __init__(self, filename):
        doc, buf = read(filename)
        self.doc = doc
        self.jpeg = raw(doc,buf,doc['images'][0]['bufferView'])
        self.texture = np.asarray(Image.open(io.BytesIO(self.jpeg)), dtype=np.float32)
        skin = doc['skins'][0]
        self.meshes = [mesh(doc,buf,i) for i in range(len(doc['meshes']))]
        self.bind = acc(doc,buf,skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
        self.joints = skin['joints']
        self.parent = {k:i for i,n in enumerate(doc['nodes']) for k in n.get('children',[])}
        self.motion = {}
        self.durations = {}
        self.rest = self.transforms()
        for anim in doc['animations']:
            keys = self.motion[anim['name']] = {}
            for c in anim['channels']:
                tgt = c['target']
                s = anim['samplers'][c['sampler']]
                ts = acc(doc,buf,s['input']).ravel()
                assert s['interpolation']=='LINEAR' and np.allclose(ts,np.arange(len(ts))/30.)
                keys[tgt['node'],tgt['path']] = acc(doc,buf,s['output'])
            self.durations[anim['name']] = float(ts[-1])

    def transforms(self, clip=None, frame=0):
        # Only integer frames from the file are sampled. 'study' is the original
        # sheet's relaxed A-pose, kept entirely outside the animation data.
        tr = {}
        c = self.motion.get(clip,{})
        for i in self.joints:
            n = self.doc['nodes'][i]
            def val(path, default):
                return c[i,path][frame] if (i,path) in c else n.get(path,default)
            m = np.eye(4)
            m[:3,3] = val('translation',[0,0,0])
            m[:3,:3] = mat(val('rotation',[0,0,0,1])) * val('scale',[1,1,1])
            if self.parent.get(i) in self.joints:
                m = tr[self.parent[i]] @ m
            if clip == 'study':
                k = n['name']
                sign = -1 if k.endswith('R') else 1
                tag = k[:-1]
                X,Y,Z = np.eye(3)
                if tag in ('arm','fore','leg','foot'):
                    if tag=='foot':
                        rotation=rot(Y,sign*7)
                    else:
                        rotation=rot(Z,-sign*dict(arm=33,fore=36,leg=-3)[tag])
                        if tag=='fore':
                            rotation=rotation@rot(X,-5)
                    m[:3,:3]=rotation@self.rest[self.joints.index(i),:3,:3]
                if k=='handR':
                    m[:3,:3]=rot(X,29)@m[:3,:3]
            tr[i]=m
        return np.stack([tr[i] for i in self.joints])

    def pose(self,clip='talk',frame=0,parts=None):
        skin = (self.transforms(clip,frame) @ self.bind)[:,:3,:]
        coords, uv, faces = [],[],[]
        for k,(v,n,u,j,w,f) in enumerate(self.meshes):
            if parts is not None and k not in parts: continue
            faces.append(f+sum(map(len,coords)))
            uv.append(u)
            coords.append(np.einsum('ni,nijk,nk->nj',w,skin[j],np.c_[v,np.ones(len(v))]))
        return np.concatenate(coords),np.concatenate(uv),np.concatenate(faces)

def axes(az,el):
    a,e = np.radians([az,el])
    return np.array([[np.cos(a),-np.sin(a)*np.sin(e),np.sin(a)*np.cos(e)],
                     [0,np.cos(e),np.sin(e)],
                     [-np.sin(a),-np.cos(a)*np.sin(e),np.cos(a)*np.cos(e)]])

def ortho(cloud,wh,az,el=0,padding=1.07,span=0):
    basis = axes(az,el)
    local = cloud @ basis
    mid = (local.min(0)+local.max(0))*.5
    scale = 1/max(span/wh[0], np.max(padding*np.ptp(local,axis=0)[:2]/wh))
    return basis, basis@mid, scale, None

def detail(wh,az,el,target,width):
    return axes(az,el), np.array(target), wh[0]/width, None

def perspective(eye,aim,focal):
    forward = unit(np.subtract(eye,aim))
    right = unit(np.cross([0,1,0],forward))
    up = np.cross(forward,right)
    return np.stack([right,up,forward],axis=1), np.array(eye), focal, True

def project(pos,cam,wh,aa):
    basis,center,scale,persp = cam
    v=(pos-center)@basis
    if persp:
        assert v[:,2].max()<0
        v[:,2]=-1/v[:,2]
        v[:,:2]*=v[:,2:]
    v[:,:2]=(v[:,:2]*[scale,-scale]+np.array(wh)*.5)*aa-.5
    return v

def buffer(points,uv,faces,w,h,persp):
    # Bin the fragment work by face to avoid huge frame-sized arrays per face.
    tris=points[faces]
    xy=tris[:,:,:2]
    lo=np.maximum(0,np.ceil(xy.min(1)).astype(int))
    dims=(np.minimum([w-1,h-1],np.floor(xy.max(1)).astype(int))-lo+1).clip(min=0)
    a,b,c=xy.transpose(1,2,0)
    d,e=a-c,b-c
    det=d[0]*e[1]-d[1]*e[0]
    valid=abs(det)>1e-10
    denom=np.where(valid,det,1)
    inv=np.stack([e[1],-e[0],-d[1],d[0]],axis=1)/denom[:,None]
    count=dims[:,0]*dims[:,1]*valid
    depth=np.full(h*w,-np.inf)
    texcoord=np.zeros((h*w,2),np.float32)
    triangle_uv=uv[faces].astype(float)
    z=tris[:,:,2]
    if persp: triangle_uv*=z[:,:,None]
    cum=np.cumsum(count)
    bounds=np.unique(np.r_[0,np.searchsorted(cum,np.arange(200000,cum[-1],200000)),len(faces)])
    for first,last in zip(bounds,bounds[1:]):
        ids=np.repeat(np.arange(first,last),count[first:last])
        if not len(ids):continue
        local=np.arange(len(ids))+(cum[first]-count[first])-(cum[ids]-count[ids])
        x=local%dims[ids,0]+lo[ids,0]
        y=local//dims[ids,0]+lo[ids,1]
        q=x-c[0,ids]
        r=y-c[1,ids]
        s=inv[ids,0]*q+inv[ids,1]*r
        t=inv[ids,2]*q+inv[ids,3]*r
        good=(s>=-1.e-8)&(t>=-1.e-8)&(s+t<=1.00000001)
        pixel=(x+y*w)[good]
        j=ids[good]
        bary=np.column_stack([s[good],t[good],1-s[good]-t[good]])
        zf=np.einsum('ij,ij->i',bary,z[j])
        np.maximum.at(depth,pixel,zf)
        front=depth[pixel]==zf
        selected=np.einsum('ij,ijk->ik',bary[front],triangle_uv[j[front]])
        if persp:selected/=zf[front,None]
        texcoord[pixel[front]]=selected
    return depth>-np.inf,texcoord

def draw(model,pose,wh,cam,aa=3,crop=False):
    pos,uv,faces=pose
    w,h=wh[0]*aa,wh[1]*aa
    v=project(pos,cam,wh,aa)
    if not crop:
        assert v[:,:2].min()>=0 and (v[:,:2]<np.array([w,h])-1).all(),(v.min(0),v.max(0),w,h)
    mask,st=buffer(v,uv,faces,w,h,cam[-1])
    color=np.zeros((h*w,4),np.uint8)
    texture=model.texture
    # Bilinear base colour in texture space. Supersample thin steel, thread
    # and silhouette together, then filter premultiplied RGBA down to print.
    fh,fw=texture.shape[:2]
    for offset in range(0,h*w,400000):
        k=np.flatnonzero(mask[offset:offset+400000])+offset
        x,y=(st[k]*[fw,fh]-.5).T
        i,j=x.astype(int),y.astype(int)
        a=(x-i)[:,None]
        b=(y-j)[:,None]
        low=texture[j,i]*(1-a)+texture[j,i+1]*a
        high=texture[j+1,i]*(1-a)+texture[j+1,i+1]*a
        color[k,:3]=np.rint(low*(1-b)+high*b).astype(np.uint8)
        color[k,3]=255
    im=Image.fromarray(color.reshape(h,w,4))
    return im.resize(wh,Image.Resampling.LANCZOS)
