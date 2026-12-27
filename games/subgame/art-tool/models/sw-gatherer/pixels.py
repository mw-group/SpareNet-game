from form import *
import ctypes as ct,os,subprocess
if not os.path.isfile('tmp/brush.dylib') or os.stat('tmp/brush.dylib').st_mtime<os.stat('brush.cpp').st_mtime:
 subprocess.run('TMPDIR="$PWD/tmp" clang++ -std=c++17 -O3 -fPIC -dynamiclib brush.cpp -o tmp/brush.dylib',shell=True,check=True)
lib=ct.CDLL(os.path.abspath('tmp/brush.dylib'))
ptr=lambda a:ct.c_void_p(a.ctypes.data) if a is not None else None
def f32(a):return np.ascontiguousarray(a,dtype=np.float32)
def i32(a):return np.ascontiguousarray(a,dtype=np.int32)
def draw(p,f,z,ids=None,uv=None,st=None,image=None):
 h,w=z.shape;ih,iw=(0,0) if image is None else image.shape
 p=f32(p);f=i32(f)
 lib.draw(w,h,len(f),ptr(p),ptr(f),ptr(z),ptr(ids),ptr(uv),ptr(st),iw,ih,ptr(image))
def crosses(m,b=None,p=None,q=None,details=False):
 P=m.p if p is None else p;F=m.f;labels=m.parts
 if b is not None:
  F=np.vstack([F,b.f+len(P)]);P=np.vstack([P,b.p if q is None else q]);labels=np.r_[labels,b.parts]
 T=f32(P[F]);F=i32(F);lo=T.min(1);hi=T.max(1);pairs=np.empty((50000,2),np.int32)
 n=lib.intersections(len(T),ptr(F),ptr(T),ptr(lo),ptr(hi),ptr(pairs))
 pairs=pairs[:n]
 hits=defaultdict(list)
 for i,j in pairs:hits[(str(labels[i]),str(labels[j]))].append((i,j))
 if details:
  for key,sub in hits.items():
   print(*key,len(sub),np.array(sub).min(0),np.array(sub).max(0),T[np.array(sub)[:,1]].mean((0,1)).round(3))
 return {k:len(q) for k,q in hits.items()}
def image(p,f,uv,atlas,size,angle=0,el=0,scale=126,centre=v(0,0,1.95),dist=None):
 w,h=size
 R=rot(Z,angle)@rot(X,-el)
 u=(p-centre)@R;u[:,1]*=-1
 if dist:
  d=1/np.maximum(.025,dist-u[:,1]);sc=d*dist*scale
  pp=np.stack([u[:,0]*sc+w/2,h/2-u[:,2]*sc,d,d],1)
 else:pp=np.stack([u[:,0]*scale+w/2,h/2-u[:,2]*scale,u[:,1],np.ones(len(u))],1)
 z=np.full((h,w),-100,'f');out=np.full((h,w),-1,'f')
 draw(pp,f,z,None,out,f32(uv),f32(atlas))
 return out
def view(m,b,atlas,path,p=None,q=None,angles=(0,45,90,135,180,-100),width=800,height=620,scale=140,ncol=2):
 from PIL import Image
 ps=np.vstack([m.p if p is None else p,b.p if q is None else q]); f=np.vstack([m.f,b.f+len(m.p)]);uv=np.vstack([m.uv,b.uv])
 canvas=Image.new('L',(width*ncol,height*((len(angles)+ncol-1)//ncol)),162)
 for i,a in enumerate(angles):
  frame=image(ps,f,uv,atlas,(width*2,height*2),a,3,scale*2)
  im=Image.fromarray(np.where(frame<0,162,frame).clip(0,255).astype('uint8')).resize((width,height),Image.Resampling.LANCZOS)
  canvas.paste(im,(i%ncol*width,i//ncol*height))
 canvas.save(path)
if __name__=='__main__':
 from control import bind
 r=bind();m=build_body(r);b=build_bundle(r)
 crosses(m,b,details=True)
 print(b.uv.min((0,1)),b.uv.max((0,1)))
