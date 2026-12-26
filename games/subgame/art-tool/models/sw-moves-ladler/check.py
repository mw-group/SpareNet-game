from motions import *
from verify import Read
from proof import *
def diagnose(n,steps=None,collide=True):
    print(n,'frame   cup x y z     fork                 lo   excess  speed   hits')
    p=None;last=0
    for t in steps if steps is not None else range(int(lengths[n])+1):
        f=animate(n,t);P=vertices(f)
        lo=P[:,2].min()
        cp=f.p('bowl')+Y*travel(n,t)
        speed=mag(cp-p)*30/(t-last) if p is not None else 0
        p=cp;last=t
        i,j=hits(skin,P) if collide else ([],[])
        problems=Counter('/'.join(sorted([skin.labels[a],skin.labels[b]])) for a,b in zip(i,j))
        print('%4g '%t,' '.join('%5.2f'%x for x in [*f.p('bowl'),*f.p('handle1'),lo,max(f.excess.values()),speed]),dict(problems) or '')
def setup(gl):
    pos,T,uv=[],[],[]
    for i,(p,t,j,w,u) in enumerate(gl.meshes):
        pos.append(p)
        T.append(t[:,::-1]+(len(pos[0]) if i else 0))
        uv.append(u[t[:,::-1]]*1024)
    return np.vstack(T),np.vstack(uv)
def arr(gl,n,t,final=False):
    if final:
        pose=gl.pose(n,t)
        return np.vstack([gl.deform(pose,i) for i in range(2)])
    f=animate(n,t) if n not in ['holds','hollow'] else init(load_pose(n,0))
    ps=palettes(f)
    M=ps[[list(bones).index(k) for k in gl.names]]
    out=[]
    for p,tri,j,w,u in gl.meshes:
        pts=np.c_[p[:,[0,2,1]],np.ones(len(p))]
        out.append(np.einsum('nij,nj->ni',np.einsum('nk,nkij->nij',w,M[j]),pts))
    return np.vstack(out)
def panel(gl,rows,path,w=220,h=220,aa=2,final=False):
    T,U=setup(gl)
    sheet=Image.new('L',(max(len(seq) for n,seq,ang,el in rows)*w,h*len(rows)),190)
    for r,(n,seq,ang,el) in enumerate(rows):
        frames=[arr(gl,n,t,final) for t in seq]
        Q=np.vstack(frames)@camera(ang,el)
        lo,hi=Q[:,:2].min(0),Q[:,:2].max(0)
        ppm=np.min(v(w-7,h-12)/(hi-lo))
        for i,p in enumerate(frames):
            im=draw(p,T,U,gl.tex,ang,el,(w,h),bg=191 if r%2==0 else 167,aa=aa,ppm=ppm,centre=(lo+hi)*.5)
            ImageDraw.Draw(im).text((4,3),n+' '+('%g'%round(seq[i],2)),fill=34,font=ImageFont.load_default(12))
            sheet.paste(im,(i*w,r*h))
    sheet.save('tmp/'+path+'.png')
if __name__=='__main__':
    for n in sys.argv[1:]:diagnose(n)
