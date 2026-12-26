"""Local unlit mesh proofs for quick sculpture changes between Blender runs."""
from wash import *
from PIL import Image
import sys
def raster(meshes,imgs,key,angle,pitch,focus,h,size,dist=1100):
    # Perspective ray depth. Interpolate atlas coordinates in homogeneous space.
    W,H=size
    camera=rot(Z,-angle)@rot(X,90-pitch)
    if key=='lamp' and angle==-10:camera=camera@rot(Z,-2.34)
    depth=np.full((H,W),np.inf);rgb=np.full((H,W,3),119.)
    rgb-=v(0,5,9)
    frame=pose(key)
    for m in meshes:
        xyz=(frame.skin(m)-focus)@camera
        scale=1-xyz[:,2]/dist
        xy=xyz[:,:2]*v(1,-1)*H/h/scale[:,None]+v(W,H)*.5
        tr=xy[np.array(m.f)]
        lo=np.maximum(np.floor(tr.min(1)),0).astype(int)
        hi=np.minimum(np.ceil(tr.max(1)),v(W,H)).astype(int)
        ids=np.flatnonzero((hi>lo).all(1))
        for i in ids:
            x,y=lo[i];r,b=hi[i]
            a1,a2,a=tr[i]
            u=a1-a;v2=a2-a
            det=u[0]*v2[1]-v2[0]*u[1]
            if abs(det)<1e-5:continue
            J,I=np.ogrid[y:b,x:r]
            dx=I+.5-a[0];dy=J+.5-a[1]
            A=(v2[1]*dx-v2[0]*dy)/det
            B=(u[0]*dy-u[1]*dx)/det
            jj,ii=np.where((A>=-1e-6)&(B>=-1e-6)&(A+B<=1.000001))
            if not len(ii):continue
            aa,bb=A[jj,ii],B[jj,ii]
            weights=np.stack((aa,bb,1-aa-bb),1)/scale[m.f[i]]
            d=1/weights.sum(1)
            ii+=x;jj+=y
            keep=d<depth[jj,ii]
            if not keep.any():continue
            uv=(weights[keep]@np.array(m.uv[i]))*d[keep,None]-.5
            ii,jj,d=ii[keep],jj[keep],d[keep]
            col=sample(imgs[m.tex[i]],*uv.T)
            if m.tex[i]:
                good=col[:,3]>127
                col,ii,jj,d=col[good,:3],ii[good],jj[good],d[good]
            rgb[jj,ii]=col;depth[jj,ii]=d
    return Image.fromarray(np.clip(rgb,0,255).astype('uint8'))
def panel(meshes,imgs,path,views,size,n):
    W,H=size
    canvas=Image.new('RGB',(n*W,H*((len(views)+n-1)//n)))
    for j,view in enumerate(views):
        im=raster(meshes,imgs,*view,size)
        canvas.paste(im,((j%n)*W,(j//n)*H))
    canvas.save('tmp/'+path+'.jpg',quality=95)
if __name__=='__main__':
    ms=sculpt()
    if 'all' in sys.argv:images=paint(ms)
    else:
        atlas=xyz_img('tmp/wash.jpg')
        images=[atlas,paint_hair(atlas,ms[2])]
    if 'head' in sys.argv:
        views=[('lamp',-10,-6,v(7,-59,1548.5),245),('you',0,0,v(0,-48,1580),295),('you',-45,0,v(0,-30,1580),295),
               ('you',-90,0,v(0,6,1580),295),('lamp',180,0,v(0,0,1570),340),('lamp',-18,30,v(0,0,1583),338)]
        panel(ms[:3],images,'trial',views,(460,560),3)
    if 'drape' in sys.argv:
        views=[('lamp',a,0,v(0,0,1330),840) for a in [0,-43,-90,180]]
        panel(ms,images,'drape',views,(555,600),2)
    if 'feet' in sys.argv:panel(ms,images,'feet',[(key,a,0,v(0,0,118),310) for key,a in [('lamp',0),('lamp',-62),('stand',0),('stand',90)]],(390,370),2)
