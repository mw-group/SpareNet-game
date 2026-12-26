from publish_scribe import *
from collections import Counter

def read_rgb(path):
    import bpy
    im=bpy.data.images.load(os.path.abspath(path))
    im.colorspace_settings.name='Non-Color'
    pixels=np.empty(im.size[0]*im.size[1]*4,dtype='f')
    im.pixels.foreach_get(pixels)
    return pixels.reshape(im.size[1],im.size[0],4)[::-1,:,:3].astype(float)*255

def study(ms,save,label,atlas):
    m=ms[0]
    print('Parts',Counter(map(str,m.tag)))
    A=base['face'].copy();A[:3,3]+=vec(-2,-9,-9)
    frame={n:np.linalg.inv(A)@base[n] for n in names}
    def head(a,e):
        return render([m],frame,atlas,500,470,a,e,center=(0,16,109),span=345,bg=146,ss=2)
    save('tmp/'+label+'-head.png',np.vstack([np.hstack([head(a,e) for a,e in row]) for row in [[(0,5),(89,0),(-89,0)],[(139,18),(180,10),(-144,13)]]]))
    np.savez('tmp/'+label+'.npz',V=m.V,bind=m.bind,T=m.T,uv=m.uv,tag=m.tag,W=m.weights,N=m.N,UV=m.UV)
def compare(before,m,save,atlas,label):
    def twin(angle,f,w,h,center,span):
        def one(x):
            return render([x],f,atlas,w,h,angle,8,center=center,span=span,bg=[143]*3,ss=1)
        a,b=one(before),one(m)
        changes=np.abs(a-b).mean(2)
        ac=(a!=143).any(2)
        bc=(b!=143).any(2)
        print('Changed coverage %',angle,round(np.sum(ac!=bc)/ac.sum()*100,2))
        diff=.5*a+.1*changes[:,:,None]
        diff[ac&~bc]=[255,2,2];diff[bc&~ac]=[31,255,39]
        return diff
    M=base['face'].copy();M[:3,3]+=vec(-2,-9,-9)
    f={n:np.linalg.inv(M)@base[n] for n in names}
    a=np.hstack([twin(ang,f,460,400,(0,20,108),325) for ang in [0,90,-90,180]])
    b=np.hstack([twin(ang,pose('stay',0),460,800,(0,-168,637),1390) for ang in [0,90,42,180]])
    save('tmp/'+label+'-diff.png',np.vstack([a,b]))

def views(ms,save,atlas):
    def one(a,bg=171,n='stay',t=0,el=7):
        return render(ms,pose(n,t),atlas,551,872,a,el,center=(0,-178,633),span=1450,bg=bg,ss=2)
    save('tmp/views.png',np.hstack([one(a) for a in [0,90,180,42]]))
    save('tmp/other.png',np.hstack([one(-90,178),one(-38,12),one(0,0,'talk',0,21),one(-42,230,'read',39)]))

def profile(ms,save,atlas):
    def one(ang):
        return render(ms,pose('talk',0),atlas,490,520,ang,8,center=(-38,-5,1111),span=328,bg=194,ss=2)
    save('tmp/profile.png',np.vstack([np.hstack([one(a) for a in row]) for row in [[0,41,74,118],[160,-146,-68,-25]]]))
