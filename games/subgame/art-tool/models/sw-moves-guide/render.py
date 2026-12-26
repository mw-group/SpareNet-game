from skin import *
import ctypes as ct,io,subprocess
from PIL import Image,ImageDraw,ImageFont
if not os.path.isfile('tmp/proof.so') or os.stat('tmp/proof.so').st_mtime<os.stat('proof.c').st_mtime:
    subprocess.run(['clang','-fPIC','-O3','-shared','proof.c','-o','tmp/proof.so'],check=True,env={**os.environ,'TMPDIR':os.path.abspath('tmp')})
lib=ct.CDLL(os.path.abspath('tmp/proof.so'))
def ptr(x):return ct.c_void_p(x.ctypes.data)
bg=(40,46,53)
class Model(Skin):
    def __init__(self,path='refs/sw-guide.glb'):
        super().__init__(path)
        self.images=[np.array(Image.open(io.BytesIO(self.view(im['bufferView']))).convert('RGBA')) for im in self.g['images']]
        _,ids=np.unique(self.p.round(3),axis=0,return_inverse=True)
        first=np.zeros(ids.max()+1,int);first[ids]=np.arange(len(ids))
        self.weld=first[ids]
    def pairs(self,p,faces=None):
        f=np.ascontiguousarray(self.weld[self.f if faces is None else faces],np.int32)
        a=np.empty((8000,2),np.int32)
        p=np.ascontiguousarray(p,float)
        n=lib.pairs(len(f),ptr(p),ptr(f),ptr(a),len(a))
        return np.sort(a[:n],axis=1)
    def shot(self,p,w=560,h=660,focus=(65,0,852),span=1850,angle=0,elev=0,dist=None,ss=2,bg=bg):
        W=w*ss;H=h*ss
        if isinstance(p,Pose):p=self.skin(p)
        if dist and not np.isscalar(dist):
            axis=unit(np.array(focus)-dist);right=unit(np.cross(axis,Z))
            R=np.array([right,axis,np.cross(right,axis)])
            dist=np.linalg.norm(np.array(focus)-dist)
        else:R=rot(X,elev)@rot(Z,angle)
        x,d,z=((p-focus)@R.T).T
        k=dist/(dist+d) if dist else 1
        pts=np.column_stack((x*k*H/span+(W-1)/2,-z*k*H/span+(H-1)/2,1/((dist or 6000)+d),self.uv))
        out=np.zeros((H,W,4),np.uint8);dep=np.zeros((H,W),'f')
        for name,t,f in self.parts:
            tex=self.images[t];tri=np.ascontiguousarray(pts[f],'f')
            lib.paint(W,H,ptr(out),ptr(dep),tex.shape[1],tex.shape[0],ptr(tex),len(tri),ptr(tri))
        im=Image.fromarray(out)
        if bg is not None:
            blank=Image.new('RGB',(W,H),bg)
            blank.paste(im,mask=im.getchannel(3));im=blank
        return im.resize((w,h),Image.Resampling.LANCZOS) if ss>1 else im
def grid(ims,n,bg=bg):
    w,h=ims[0].size
    a=Image.new('RGB',(n*w,h*((len(ims)+n-1)//n)),bg)
    for j,i in enumerate(ims):a.paste(i,(j%n*w,j//n*h))
    return a
if __name__=='__main__':
    from collections import Counter
    m=Model();far=Model('refs/sw-guide-far.glb')
    for model in (m,far):
        print(len(model.f),model.g['nodes'][59],len(model.p))
        for n in model.clips:
            p=model.deform(model.solve(n)[0])
            print(n,'diff',abs(p-model.skin(pose(n))).max(),'hits',Counter((model.labels[model.f[i,0]],model.labels[model.f[j,0]]) for i,j in model.pairs(p)).most_common(10))
    grid([a.shot(pose(n),460,554) for a in (m,far) for n in ['lamp','you','give','stand']],4).save('tmp/refs.png')
    grid([m.shot(pose(n),360,430,pose(n).transform('head',v(0,-60,1584)),232,dist=1100) for n in m.clips],5).save('tmp/look.png')
