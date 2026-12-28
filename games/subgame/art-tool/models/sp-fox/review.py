"""Optional software proof of the actual GLB streams at phone scale."""
from rig import *
from raster import draw
from package import inspect,verify
from PIL import Image
import io
path='out/sp-fox.glb'
g,b=glread(path);inspect(path);verify(path)
view=g['bufferViews'][g['images'][0]['bufferView']];idx=view['byteOffset']
texture=np.array(Image.open(io.BytesIO(b[idx:idx+view['byteLength']])))
assert texture.shape==(1024,1024,3)
mats=[];V=[];F=[];I=[];W=[];T=[]
ibm=data(g['skins'][0]['inverseBindMatrices'],g,b).reshape(-1,4,4).transpose(0,2,1)
joints=g['skins'][0]['joints']
for mesh in g['meshes']:
 pr=mesh['primitives'][0];att=pr['attributes']
 p,n,u,k,w=[data(att[key],g,b) for key in ('POSITION','NORMAL','TEXCOORD_0','JOINTS_0','WEIGHTS_0')]
 f=data(pr['indices'],g,b).reshape(-1,3)
 F.extend(f+len(V));V.extend(p);T.extend(u[f]*1024);I.extend(k);W.extend(w)
 mats.extend([([1,.12,.19] if pr['material']==1 else [1,1,1])]*len(f))
F=np.asarray(F);I=np.asarray(I);W=np.asarray(W);T=np.asarray(T);mats=np.asarray(mats)
V=np.c_[V,np.ones(len(V))]
def review():
 ims=[]
 for side in [0,1]:
  w=162;h=161
  im=Image.new('RGB',(w*9,h*7),(255,235,213))
  for ia,anim in enumerate(g['animations']):
   m=transforms(anim['name'])[:,joints]@ibm
   for ik,phase in enumerate([.1,.43,.74]):
    frame=round(phase*(len(m)-1))
    p=np.einsum('vjab,vj,vb->va',m[frame,I,:3,:],W,V,optimize=True)
    render=draw(p,F,T,texture,w*2,h*2,171 if side else -7,32 if side else 3,scale=173 if side else None,tint=mats)
    pic=render.resize((w,h),Image.Resampling.LANCZOS)
    im.paste(pic,((ia%3*3+ik)*w,(ia//3)*h),pic)
  im.save('tmp/glb-%d.png'%side)
if __name__=='__main__':review()
