from form import *
from PIL import Image,ImageDraw,ImageFont
import pickle
from wash import sample
def scene(meshes,pose=None,which=(0,1)):
    P=[];F=[];UV=[];off=0
    for i in which:
        m=meshes[i]
        P.append(m.V if pose is None else pose.skin(m))
        F.append(m.F+off);UV.append(m.UV);off+=len(m.V)
    return np.vstack(P),np.vstack(F),np.vstack(UV)
def render(scene,texture,az=0,el=0,W=500,H=600,bg=159,ss=2,scale=0,focus=None,ground=None):
    P,F,U=scene;w=W*ss;h=H*ss
    R=rz(az)@rx(-el)
    p=P@R[:,[0,2,1]]*v(1,-1,1)
    if focus is not None:cen=(np.array(focus)@R[:,[0,2,1]])*v(1,-1,1)
    else:cen=(p.min(0)+p.max(0))*.5
    s=ss*scale if scale else min(w/(np.ptp(p[:,0])+.001),h/(np.ptp(p[:,1])+.001))*.926
    p[:,:2]=(p[:,:2]-cen[:2])*s+[w*.5,h*.5 if ground is None else ground*ss+cen[1]*s]
    a=p[F]
    lo=np.maximum(0,np.ceil(a[:,:,:2].min(1))).astype(int);hi=np.minimum([w-1,h-1],np.floor(a[:,:,:2].max(1))).astype(int)
    A=a[:,:2,:2]-a[:,2:,:2]
    ok=((hi>=lo).all(1))&(np.abs(np.linalg.det(A))>1e-6)
    a=a[ok];lo=lo[ok];hi=hi[ok];A=np.linalg.inv(A[ok]);U=U[ok]
    z=np.full(w*h,np.inf);pixels=np.full(w*h,bg,dtype='uint8')
    sizes=np.prod(hi+1-lo,axis=1)
    ends=np.cumsum(sizes)
    i=0
    while i<len(a):
        end=max(i+1,ends.searchsorted(ends[i]+390000))
        ids=np.repeat(np.arange(i,end),sizes[i:end])
        xy=np.arange(len(ids))+(ends[i]-sizes[i])-(ends[ids]-sizes[ids])
        yy,xx=np.divmod(xy,hi[ids,0]-lo[ids,0]+1);xx+=lo[ids,0];yy+=lo[ids,1]
        dx=xx-a[ids,2,0];dy=yy-a[ids,2,1]
        aa=dx*A[ids,0,0]+dy*A[ids,1,0];bb=dx*A[ids,0,1]+dy*A[ids,1,1]
        ok=(aa>=-1e-6)&(bb>=-1e-6)&(aa+bb<=1.000001)
        ind=ids[ok];weights=np.stack((aa[ok],bb[ok],1-aa[ok]-bb[ok]),1)
        depth=(weights*a[ind,:,2]).sum(1)
        dest=yy[ok]*w+xx[ok]
        np.minimum.at(z,dest,depth)
        sel=z[dest]>=depth
        uv=np.einsum('ij,ijk->ik',weights[sel],U[ind[sel]])-.5
        pixels[dest[sel]]=sample(texture,*uv.T)
        i=end
    return Image.fromarray(pixels.reshape(h,w)).resize((W,H),Image.Resampling.LANCZOS)
def board(cells,width,cols,rows):
    w=width//cols;h=cells[0].height;out=Image.new('L',(width,rows*h))
    for i,c in enumerate(cells):out.paste(c,(i%cols*w,i//cols*h))
    return out
def load():
    return pickle.load(open('tmp/skin','rb')),np.array(Image.open('tmp/wash.jpg')).astype(float)
if __name__=='__main__':
    m,t=load();b=scene(m,None,(0,));h=scene(m,None,(1,))
    cells=[render(b,t,a,3,440,524,154,1) for a in (0,50,90,180)]
    cells+=[render(b,t,a,2,440,524,154,2,327,[0,-.37,3.69]) for a in (0,59)]
    cells+=[render(h,t,a,14,440,524,154,2) for a in (35,-116)]
    board(cells,1760,4,2).save('tmp/rest.png')
