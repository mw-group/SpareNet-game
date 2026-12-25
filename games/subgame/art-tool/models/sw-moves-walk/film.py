"""Unlit review renderer. Decode the actual game channels and skin on the CPU.
Orthographic projection, two-sided triangles and one bilinearly sampled sRGB atlas.
"""
import sys, json, struct, io
from pathlib import Path
sys.path.insert(0,'refs')
from rig import *
# Controls +X right, +Y forward. Game data is Y up, -Z forward.
C=np.array([[-1.,0,0],[0,0,1],[0,1,0]])
def read(path):
    b=Path(path).read_bytes()
    off=20+struct.unpack_from('<I',b,12)[0]
    return json.loads(b[20:off]),b[off+8:]

def orient(q):
    x,y,z,w=unit(np.asarray(q))
    return I+2*np.array([[-y*y-z*z,x*y-z*w,x*z+y*w],[x*y+z*w,-x*x-z*z,y*z-x*w],[x*z-y*w,y*z+x*w,-x*x-y*y]])

def transform(q,t,s=(1,1,1)):
    a=np.eye(4);a[:3,:3]=orient(q)*s;a[:3,3]=t
    return a

class Game:
    def arr(self,i):
        a=self.g['accessors'][i];b=self.g['bufferViews'][a['bufferView']]
        return np.frombuffer(self.bin,offset=b.get('byteOffset',0)+a.get('byteOffset',0),dtype={5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']],count=a['count']*{'SCALAR':1,'VEC3':3,'VEC4':4,'VEC2':2,'MAT4':16}[a['type']]).reshape(a['count'],-1).astype(float)
    def __init__(self,path='refs/sw-body.glb'):
        self.g,self.bin=read(path)
        g=self.g
        v=g['bufferViews'][g['images'][0]['bufferView']]
        self.jpeg=self.bin[v['byteOffset']:v['byteOffset']+v['byteLength']]
        skin=g['skins'][0]
        self.js=skin['joints']
        self.nodes=g['nodes'];self.ids={n['name']:i for i,n in enumerate(self.nodes)}
        self.names=[self.nodes[i]['name'] for i in self.js]
        self.bind=dict(zip(self.js,self.arr(skin['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)))
        self.meshes=[]
        for m in g['meshes']:
            p=m['primitives'][0];attrs=p['attributes']
            P=np.einsum('ij,jk->ik',self.arr(attrs['POSITION']),C)
            J=self.arr(attrs['JOINTS_0']).astype(int)
            W=self.arr(attrs['WEIGHTS_0'])
            weights=np.zeros((len(P),len(self.js)))
            np.add.at(weights,(np.arange(len(P))[:,None],J),W)
            self.meshes.append((P,weights,self.arr(attrs['TEXCOORD_0']),self.arr(p['indices']).astype(int).reshape(-1,3)))
        self.clips={}
        for a in g['animations']:
            data={}
            for ch in a['channels']:
                s=a['samplers'][ch['sampler']];dest=ch['target']
                ts=self.arr(s['input']).ravel()*30
                data[dest['node'],dest['path']]=self.arr(s['output'])
            self.clips[a['name']]=(ts,data)
    def pose(self,n,t):
        ts,data=self.clips[n]
        j=max(0,min(len(ts)-2,ts.searchsorted(t)-1))
        q=sat((t-ts[j])/(ts[j+1]-ts[j]))
        def get(i,path,default):
            if (i,path) not in data:return self.nodes[i].get(path,default)
            a,b=data[i,path][j:j+2]
            if path=='rotation':
                d=a@b
                if d<0:b=-b;d=-d
                if d<.9995:
                    theta=acos(d)
                    return (a*sin((1-q)*theta)+b*sin(q*theta))/sin(theta)
            return mix(a,b,q)
        f=Frame()
        def walk(i,M):
            node=self.nodes[i]
            T=M@transform(get(i,'rotation',[0,0,0,1]),get(i,'translation',[0,0,0]),node.get('scale',[1.,1.,1.]))
            if i in self.bind:
                A=T@self.bind[i]
                f.d[node['name']]=(C@T[:3,3],C@A[:3,:3]@C)
            for k in node.get('children',[]):walk(k,T)
        walk(self.ids['sw-human'],np.eye(4))
        return f
    def points(self,f):
        mat=f.palette(self.names).reshape(-1,12)
        return [np.einsum('ijk,ik->ij',np.einsum('ij,jk->ik',W,mat).reshape(-1,3,4),np.column_stack([P,np.ones(len(P))])) for P,W,U,F in self.meshes]

def camera(az,down=0):
    # 0 is behind. From his right the figure faces screen right.
    return np.stack((X,Z,-Y))@pitch(-down)@yaw(az)
def project(points,cam):
    return np.einsum('ij,kj->ik',points,cam)
def raster(V,F,U,T,w,h):
    # Chunk triangle bounds by screen area, keeping subpixel tips and edges.
    a,b,c=V[F].transpose(1,2,0)
    x0,y0=np.maximum(0,np.ceil(np.minimum(np.minimum(a,b),c)[:2]).astype(int))
    x1,y1=np.minimum(np.array([[w-1],[h-1]]),np.floor(np.maximum(np.maximum(a,b),c)[:2]).astype(int))
    x,y,z=a-c;l,m,n=b-c;d=x*m-l*y
    nx=x1-x0+1;ny=y1-y0+1
    count=np.where((nx>0)&(ny>0)&(abs(d)>1.e-7),nx*ny,0)
    end=count.cumsum()
    i=np.repeat(np.arange(len(F)),count)
    r=np.arange(end[-1])-(end-count)[i]
    px=x0[i]+r%nx[i];py=y0[i]+r//nx[i]
    u=px-c[0,i];v=py-c[1,i]
    alpha=(m[i]*u-l[i]*v)/d[i]
    beta=(x[i]*v-y[i]*u)/d[i]
    keep=(alpha>=-1.e-7)&(beta>=-1.e-7)&(alpha+beta<=1.0000001)
    i=i[keep];alpha=alpha[keep];beta=beta[keep]
    depth=c[2,i]+z[i]*alpha+n[i]*beta
    buf=np.full(w*h,-np.inf)
    k=py[keep]*w+px[keep];np.maximum.at(buf,k,depth)
    visible=buf[k]==depth
    k=k[visible];i=i[visible];alpha=alpha[visible];beta=beta[visible]
    uv=np.einsum('ij,ijk->ik',np.stack([alpha,beta,1-alpha-beta],1),U[F[i]])
    uv=np.clip(uv*T.shape[0]-.5,0,T.shape[0]-1.00001)
    t=uv.astype(int);x,y=t.T;u,v=(uv-t).T
    col=mix(mix(T[y,x],T[y,x+1],u[:,None]),mix(T[y+1,x],T[y+1,x+1],u[:,None]),v[:,None])
    return k,col

class Studio:
    def __init__(self,gl):
        from PIL import Image
        self.gl=gl
        self.tex=np.array(Image.open(io.BytesIO(gl.jpeg))).astype('f')
        self.f=np.concatenate([gl.meshes[0][3],gl.meshes[1][3]+len(gl.meshes[0][0])])
        self.u=np.concatenate([m[2] for m in gl.meshes])
    def render(self,f,cam,scale,w,h,cx=0,ground=14,bg=(33,40,49),aa=2):
        from PIL import Image
        p=np.concatenate(self.gl.points(f))
        V=project(p,cam)*np.array([scale,-scale,1.])+[w*.5-cx*scale,h-ground,0]
        V[:,:2]=V[:,:2]*aa-.5
        W,H=w*aa,h*aa
        k,col=raster(V,self.f,self.u,self.tex,W,H)
        out=np.empty((H,W,4),'uint8');out[:]=(*bg,0)
        out.reshape(-1,4)[k,:3]=col+.5;out.reshape(-1,4)[k,3]=255
        return Image.fromarray(out).resize((w,h),Image.Resampling.LANCZOS)
    def reference(self):
        from PIL import Image,ImageDraw,ImageFont
        for az in (90,180,35):
            cam=camera(az,6 if az==35 else 0)
            W,H=182,200
            out=Image.new('RGB',(W*12,H*6),(32,39,48))
            d=ImageDraw.Draw(out)
            for row,(n,(ts,_)) in enumerate(self.gl.clips.items()):
                frames=[self.gl.pose(n,t) for t in np.linspace(0,ts[-1],12,endpoint=n not in ('ready','run'))]
                a=np.concatenate([project(np.concatenate(self.gl.points(f)),cam) for f in frames])
                left,top=a[:,0].min(),a[:,1].max();right=a[:,0].max()
                scale=min((W-6)/(right-left),(H-20)/top)
                for j,f in enumerate(frames):
                    im=self.render(f,cam,scale,W,H,(left+right)/2,16)
                    out.paste(im,(W*j,H*row),im)
                d.line((0,H*(row+1)-15,out.width,H*(row+1)-15),fill=(64,77,89))
                d.text((7,H*row+7),n,fill='white',font=ImageFont.load_default(size=15))
            out.save(f'tmp/reference{az}.png')
if __name__=='__main__':
    Studio(Game()).reference()
