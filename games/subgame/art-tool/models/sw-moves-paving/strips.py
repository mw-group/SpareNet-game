from proof import *
from choreography import *
from functools import lru_cache
path='out/sw-moves-paving.glb'
game=File(path)
@lru_cache(None)
def poses(n):return [game.pose(n,t) for t in np.linspace(0,duration[n],12)]
def road(n):return 0 if n in ('heave','tremble','pinned','shell','die','hurt-lies') else -4000
def linefilm(n,a,e,w,h,aa=2,paper=203):
    P=poses(n)
    R=pitch(e)@yaw(-a)
    vs=[np.vstack([p.skin(B),p.skin(S)]) for p in P]
    box=[(v[v[:,2]>=road(n)]@R.T)[:,[0,2]] for v in vs]
    xmax=max(np.ptp(v[:,0]) for v in box)
    zmin=min(v[:,1].min() for v in box)
    zmax=max(v[:,1].max() for v in box)
    scale=min(.95*w/xmax,.94*h/(zmax-zmin))
    sheet=Image.new('RGB' if isinstance(paper,tuple) else 'L',(w*12,h))
    for i,(p,v) in enumerate(zip(P,box)):
        x=.5*(v[:,0].min()+v[:,0].max())
        c=R.T@V(x,0,.5*(zmax+zmin))
        im=view(p,a,e,(w,h),bg=paper,center=c,scale=scale,aa=aa,road=road(n))
        sheet.paste(im,(i*w,0))
    return sheet
def sheets():
    for n in duration:
        w,h=224,264
        sheet=Image.new('L',(w*12,h*3))
        for j,(a,e) in enumerate([(0,2),(90,2),(0,22)]):
            sheet.paste(linefilm(n,a,e,w,h,paper=[218,198,181][j]),(0,h*j))
        sheet.save('tmp/strip-'+n+'.png')
    for i,group in enumerate([list(duration)[:5],list(duration)[5:9],list(duration)[9:]]):
        im=Image.new('L',(1440,420*len(group)))
        for j,n in enumerate(group):
            im.paste(Image.open('tmp/strip-'+n+'.png').resize((1440,420),Image.Resampling.LANCZOS),(0,j*420))
        im.save('tmp/review%d.png'%i)
    warnings()
def warnings():
    m=Image.new('L',(1600,760))
    for i,p in enumerate([idle,game.pose('heave',0),game.pose('slab',25),game.pose('edge',14)]):
        for j,e in enumerate([12,22]):
            im=view(p,0,e,(400,380),bg=230,scale=.099,center=V(0,0,1740) if i!=3 else V(-380,0,1740),road=0 if i==1 else -1500,black=True)
            m.paste(im,(400*i,380*j))
    m.save('tmp/warnings.png')
if __name__=='__main__':sheets()
