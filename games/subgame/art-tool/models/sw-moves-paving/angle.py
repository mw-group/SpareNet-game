"""Additional perspective check, actor origin to camera 6 m along the street.
Sightline clears a 1.8 m figure standing 2.5 m downstage.
"""
from strips import *
def shot(p,n,focal=486,w=272,h=326,black=False):
    aa=2;W=w*aa;H=h*aa
    rgb=np.full((H,W),215,np.float32);depth=np.full((H,W),-10000,np.float32)
    eye=V(0,6000,3425);target=V(0,0,1660)
    R=pitch(np.degrees(np.arctan2(eye[2]-target[2],eye[1])))
    def project(v):
        x,d,z=((v-eye)@R.T).T
        return np.c_[W*.5-aa*focal*x/d,H*.5+aa*focal*z/d,d]
    assert project(V(0,2500,1800))[0,1]>H/2
    for mesh in [B,S]:
        v=p.skin(mesh)
        q=np.concatenate([project(v)[mesh.f],mesh.uv,v[mesh.f,2,None]],axis=2)
        q=np.ascontiguousarray(q,np.float32)
        draw(rgb.ctypes.data,depth.ctypes.data,W,H,tex.ctypes.data,len(q),q.ctypes.data,road(n),black)
    return Image.fromarray(rgb.astype('uint8')).resize((w,h),Image.Resampling.LANCZOS)
def camera():
    w=272;h=326
    for j,group in enumerate([list(duration)[:5],list(duration)[5:9],list(duration)[9:]]):
        im=Image.new('L',(12*w,len(group)*h))
        for a,n in enumerate(group):
            for i,p in enumerate(poses(n)):
                im.paste(shot(p,n,focal=310 if n=='slab' else 456),(i*w,a*h))
        im.save('tmp/hero%d.png'%j)
    im=Image.new('L',(w*4,h*2))
    for i,(p,n) in enumerate([(idle,'edge'),(game.pose('heave',0),'heave'),(game.pose('slab',24),'slab'),(game.pose('edge',14),'edge')]):
        for j in range(2):im.paste(shot(p,n,black=bool(j)),(i*w,j*h))
    im.save('tmp/hero-warnings.png')
if __name__=='__main__':camera()
