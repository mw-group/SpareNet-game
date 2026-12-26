"""Headless texture-only renderer for the checks, atlas and contact sheet.
The shader is a single bilinear texture read, sRGB out, no lighting.
"""
import numpy as np
from sculpture import unit,v
def fragments(tris,width,height,step=250):
 for start in range(0,len(tris),step):
    t=tris[start:start+step,:,:2]
    lo=np.maximum(np.floor(t.min(1)),[0,0]).astype(int);hi=np.minimum(np.ceil(t.max(1)),[width,height]).astype(int)
    size=(hi-lo).clip(min=0);counts=size.prod(1)
    ii=np.repeat(np.arange(len(t)),counts)
    o=np.arange(len(ii))-(counts.cumsum()-counts)[ii]
    x=lo[ii,0]+o%size[ii,0];y=lo[ii,1]+o//size[ii,0]
    a,b,c=t.transpose(1,0,2);u=b-a;d=c-a
    det=u[:,0]*d[:,1]-u[:,1]*d[:,0]
    inv=1/np.where(abs(det)>1.e-10,det,1.e-10)
    px=x+.5-a[ii,0];py=y+.5-a[ii,1]
    j=px*(d[:,1]*inv)[ii]-py*(d[:,0]*inv)[ii]
    k=py*(u[:,0]*inv)[ii]-px*(u[:,1]*inv)[ii]
    i=1-j-k
    m=(j>=-1.e-8)&(k>=-1.e-8)&(i>=-1.e-8)&(np.abs(det[ii])>1e-10)
    yield y[m],x[m],ii[m]+start,np.stack([i[m],j[m],k[m]],1)
def lookup(tex,x,y):
    x=np.clip(x-.5,0,tex.shape[1]-1.001);y=np.clip(y-.5,0,tex.shape[0]-1.001)
    a=x.astype(int);b=y.astype(int);x=x-a;y=y-b
    return (tex[b,a]*(1-x)+tex[b,a+1]*x)*(1-y)+(tex[b+1,a]*(1-x)+tex[b+1,a+1]*x)*y
def interp(tris,i,w):
    return np.einsum('ij,ijk->ik',w,tris[i])
def project(xyz,center,az,el,width,height,ppm,dist=0):
    az,el=np.deg2rad([az,el]);s,c=np.sin(az),np.cos(az);S,C=np.sin(el),np.cos(el)
    R=np.array([[c,s,0],[s*S,-c*S,-C],[s*C,-c*C,S]])
    q=(xyz-center)@R.T
    if dist:q[:,:2]*=(dist/(dist-q[:,2]))[:,None]
    q[:,:2]=q[:,:2]*ppm+[width*.5,height*.5]
    return q
def render(items,tex,w,h,ppm,center=(0,0,.875),az=0,el=0,bg=104,ground=None,dist=0,aa=2,clay=False,showdepth=False):
    w*=aa;h*=aa;ppm*=aa
    image=np.full((h,w),bg,float);depth=np.full((h,w),-100.,float)
    for m,P in items:
        q=project(P,center,az,el,w,h,ppm,dist)
        t=q[m.f];z=t[:,:,2];uv=m.uv
        if clay:N=m.normals(P)[m.f]
        for y,x,i,b in fragments(t,w,h,120):
            a=np.einsum('ij,ij->i',b,z[i])
            valid=a>=depth[y,x]
            if ground is not None:valid&=np.einsum('ij,ij->i',b,P[m.f,2][i])>=ground
            np.maximum.at(depth,(y[valid],x[valid]),a[valid])
            valid&=a>=depth[y,x]
            i=i[valid];b=b[valid]
            if clay:
                rgb=132+106*unit(interp(N,i,b))@unit(v(-.67,-.6,.81))
            else:rgb=lookup(tex,*interp(uv,i,b).T)
            image[y[valid],x[valid]]=rgb
    if showdepth:return image,depth
    return reduce(image,aa)
def reduce(image,aa):
    return np.round(image.reshape(image.shape[0]//aa,aa,image.shape[1]//aa,aa).mean((1,3))).clip(0,255).astype('uint8')
if __name__=='__main__':
 from PIL import Image
 from sculpture import body
 m=body();I=[(m,m.xyz)]
 im=np.hstack([render(I,None,490,850,450,az=a,clay=True) for a in (0,50,100,180)])
 Image.fromarray(im).save('tmp/clay.png')
