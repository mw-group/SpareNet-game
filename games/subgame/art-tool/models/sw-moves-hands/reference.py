from reader import *
import io
from PIL import Image
# Small unlit orthographic preview of the original published skin.
def preview(frame,objects,tex,cam,scale,w,h,cx,cz):
    mat=yaw(cam)@pitch(4)
    img=np.full((h,w,3),[43,55,65],np.uint8)
    depth=np.full((h,w),-100.)
    for ob in objects:
        V=points(ob,frame)@mat
        V=V[:,[0,2,1]]*v(scale,-scale,1)+v(cx,cz,0)
        tri=V[ob['F']]
        a,b,c=tri.transpose(1,0,2)
        ab,ac=b-a,c-a
        det=ab[:,0]*ac[:,1]-ab[:,1]*ac[:,0]
        lo=np.maximum(0,np.ceil(tri[:,:,:2].min(1)).astype(int))
        hi=np.minimum([w-1,h-1],tri[:,:,:2].max(1).astype(int))
        dx,dy=np.maximum(0,hi-lo+1).T
        count=dx*dy*(abs(det)>1e-6)
        ii=np.arange(len(a)).repeat(count)
        k=np.arange(len(ii))-(count.cumsum()-count)[ii]
        x=lo[ii,0]+k%dx[ii]; y=lo[ii,1]+k//dx[ii]
        u=x-a[ii,0];vv=y-a[ii,1]
        t=(u*ac[ii,1]-vv*ac[ii,0])/det[ii]
        p=(vv*ab[ii,0]-u*ab[ii,1])/det[ii]
        keep=(p>=0)&(t>=0)&(p+t<=1)
        ii,x,y,t,p=[i[keep] for i in [ii,x,y,t,p]]
        z=a[ii,2]+t*ab[ii,2]+p*ac[ii,2]
        np.maximum.at(depth,(y,x),z)
        keep=z==depth[y,x]
        ii,x,y,t,p=[i[keep] for i in [ii,x,y,t,p]]
        uv=(np.stack([1-t-p,t,p],1)[:,:,None]*ob['U'][ii]).sum(1)
        tx,ty=(uv*len(tex)).astype(int).T
        img[y,x]=tex[ty%len(tex),tx%len(tex)]
    return img
if __name__=='__main__':
    gl=File('refs/sw-body.glb');tex=np.array(Image.open(io.BytesIO(gl.image)))
    rows=[]
    for n,(ts,_) in gl.clips.items():
        rows.append(np.concatenate([preview(gl.pose(n,t),gl.meshes,tex,-67,145,236,338,96,315) for t in np.linspace(0,ts[-1],10)],axis=1))
    Image.fromarray(np.concatenate(rows)).resize((1770,1521),Image.Resampling.LANCZOS).save('tmp/reference.png')
    w=File('refs/sw-moves-walk.glb');f=w.pose('ready',0)
    for n in ['gripL','handL','cape1','cape2','skirtF','skirtB']:print(n,f.pos(n).round(4),end(f,n).round(4),f.world[n].T.round(3),f.rot(n).round(3))
    print('same meshes and jpg',gl.bin[:307868]==w.bin[:307868])
