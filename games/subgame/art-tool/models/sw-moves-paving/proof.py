import io,ctypes,subprocess
from PIL import Image,ImageDraw,ImageFont
from source import *
if not os.path.exists('tmp/proof.dylib') or os.path.getmtime('tmp/proof.dylib')<os.path.getmtime('raster.c'):
    subprocess.run(['clang','-O3','-dynamiclib','-o','tmp/proof.dylib','raster.c'],env=dict(os.environ,TMPDIR=os.path.abspath('tmp')),check=True)
draw=ctypes.CDLL(os.path.abspath('tmp/proof.dylib')).draw
ptr=ctypes.c_void_p
draw.argtypes=[ptr,ptr,ctypes.c_int,ctypes.c_int,ptr,ctypes.c_int,ptr,ctypes.c_float,ctypes.c_int]
draw.restype=None
texture=Image.open(io.BytesIO(src.raw(src.g['images'][0]['bufferView'])))
tex=np.asarray(texture.convert('L'),np.float32).copy()
b=body();st=stone()
def view(p,a=0,e=0,size=(280,300),bg=204,scale=None,center=None,road=-5000,black=False,aa=2):
    w,h=[x*aa for x in size]
    image=np.full((h,w),0 if isinstance(bg,tuple) else bg,np.float32);depth=np.full((h,w),-10000,np.float32)
    R=pitch(e)@yaw(-a)
    v=np.vstack([p.skin(b),p.skin(st)])
    r=v@R.T
    xy=r[:,[0,2]]*[1,-1]
    sel=v[:,2]>=road
    if scale is None:sc=.92*min(np.array([w,h])/np.maximum(1,np.ptp(xy[sel],0)))
    else:sc=scale*aa
    origin=(xy[sel].max(0)+xy[sel].min(0))*.5 if center is None else (R@center)[[0,2]]*[1,-1]
    pos=np.c_[(xy-origin)*sc+[(w-1)/2,(h-1)/2],r[:,1],v[:,2]]
    for mesh,off in [(b,0),(st,len(b.v))]:
        arr=pos[mesh.f+off]
        t=np.ascontiguousarray(np.concatenate([arr[:,:,:3],mesh.uv,arr[:,:,3:]],axis=2),np.float32)
        draw(image.ctypes.data,depth.ctypes.data,w,h,tex.ctypes.data,len(t),t.ctypes.data,road,black)
    if isinstance(bg,tuple):
        rgb=np.repeat(image.astype('uint8')[:,:,None],3,axis=2)
        rgb[depth==-10000]=bg
        return Image.fromarray(rgb).resize(size,Image.Resampling.LANCZOS)
    return Image.fromarray(image.astype('uint8')).resize(size,Image.Resampling.LANCZOS)
def grid(name,poses,angles,wh=(300,320),**kw):
    w,h=wh
    im=Image.new('L',(w*len(poses),h*len(angles)))
    for j,(a,e) in enumerate(angles):
        for i,p in enumerate(poses):im.paste(view(p,a,e,wh,**kw),(w*i,h*j))
    im.save('tmp/'+name+'.png')
if __name__=='__main__':
    print(texture.mode,tex.mean(),np.ptp(np.array(texture),axis=2).max())
    grid('ref',[idle,flat,testpose('knee'),testpose('lift'),testpose('slam')],[(0,4),(90,4),(35,20)])
