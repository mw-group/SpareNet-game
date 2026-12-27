"""Review the posed source skin or the new glTF in the supplied CPU renderer."""
from motion import *
from draw import render,view,raster,sample
from verify import File
from PIL import Image
from proof import write,human
from PIL import ImageDraw
def preview(n,t):
    return motion(n,t).skin(m)[order],*mesh[1:]
pale=(208,208,194)
def hero_views(samples,w,h,bg):
    # Real perspective, elevated just behind the player's right shoulder.
    # The line figure gives height and distance without adding geometry.
    eye=a(.86,-6.,3.45)
    theta=degrees(atan2(eye[0],-eye[1]))
    M=view(theta,degrees(atan2(eye[2]-.52,length(eye[:2]))))
    def project(p):
        q=(p-eye)@M
        q[:,2]=-1/q[:,2]
        q[:,:2]*=q[:,2:3]
        return q
    ref=project(np.array([[0,-2.5,0],[0,-2.5,1.8]]))
    bound=np.concatenate([project(m[0]) for m in samples]+[ref])
    ss=2
    W,H=w*ss,h*ss
    center=(bound.max(0)+bound.min(0))*.5
    scale=.932*min(W/np.ptp(bound[:,0]),H/np.ptp(bound[:,1]))
    def pixels(q):
        q[:,:2]=(q[:,:2]-center[:2])*scale+[W*.5-.5,H*.5-.5]
        return q
    ref=pixels(ref)
    for p,f,uv,tex in samples:
        q=pixels(project(p))
        idx,t,b,z=raster(q,f,W,H)
        b*=q[f[t],2];b/=b.sum(1)[:,None]
        ok=(p[f[t],2]*b).sum(1)>=0
        idx=idx[ok];t=t[ok];b=b[ok]
        rgb=np.empty((W*H,3),np.uint8);rgb[:]=bg
        rgb[idx]=sample(tex,(uv[t]*b[:,:,None]).sum(1)).clip(0,255)
        out=Image.fromarray(rgb.reshape(H,W,3))
        over=out.copy()
        human(over,ref[:,0].mean(),ref[0,1],ref[0,1]-ref[1,1],(115,112,93))
        yield Image.blend(out,over,.52).resize((w,h),Image.Resampling.LANCZOS)
def proof(snap,version,names):
    # fixed scale per view, including the tips
    for n in names:
        ts=np.linspace(0,T[n],12)
        samples=[snap(n,t) for t in ts]
        w=384
        sheet=Image.new('RGB',(6*w,6*242),pale)
        hero=list(hero_views(samples,w,215,pale))
        for j,(ang,el) in enumerate([(0,4),(90,7),(-6,27)]):
            P=np.concatenate([q[0] for q in samples])
            Q=P@view(ang,el)
            center=(Q.min(0)+Q.max(0))/2@view(ang,el).T
            scale=.914*min(w/np.ptp(Q[:,0]),215/np.ptp(Q[:,1]))
            for i,mesh in enumerate(samples):
                back=[(168,174,162),(197,192,177),pale][j]
                img=hero[i] if j==2 else render(mesh,w,215,ang,el,scale,center,ss=2,back=back,clip=True)
                x=i%6*w;y=(j*2+i//6)*242
                sheet.paste(img,(x,y))
                write(ImageDraw.Draw(sheet),x+10,y+228,n+'    '+['front','side','hero'][j]+'     '+str(round(ts[i],2)),13,(32,37,32))
        sheet.save(f'tmp/{version}-{n}.jpg',quality=93)
        sheet.resize((1344,847),Image.Resampling.LANCZOS).save(f'tmp/{version}-{n}-s.jpg',quality=92)
    black=Image.new('RGB',(1600,680),pale)
    for j,(ang,el) in enumerate([(0,18),(83,10)]):
        for i,(n,t) in enumerate([('notice',0),('mows',35),('mows2',35),('beats',25)]):
            black.paste(render(snap(n,t),400,340,ang,el,ss=2,clip=True,sil=(0,0,0),back=pale),(400*i,j*340))
    black.save('tmp/'+version+'-sil.png')
if __name__=='__main__':
    gl=File('refs/sw-planted.glb')
    m=build();order=gl.order(m);mesh=gl.mesh()
    proof(preview,sys.argv[1],sys.argv[2:] or T)
