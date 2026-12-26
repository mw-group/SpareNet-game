from view import *
from motion import *
import motion
def turns(f,g):
    return {n:angle((f.rot(p).T@f.rot(n)).T@g.rot(p).T@g.rot(n)) for n,(p,*_) in bones.items() if p and n in f.d}
def check(name,tag='wip',doprint=1):
    dur=durations[name]
    def get(t):return getattr(motion,name.replace('-','_'))(t)
    ts=np.unique(np.r_[np.arange(0,dur-.00001,1/30),dur])
    fs=[get(t) for t in ts]
    vs=[skin(body.geo[0],body.names,f) for f in fs]
    fp=[p[:,2].min() for p in vs]
    print(name,'lowest %.3f at %.3f'%(min(fp),ts[np.argmin(fp)]), 'leg errors',[(round(float(t),2),k,round(float(e),3))for t,f in zip(ts,fs) for k,e in f.errors.items() if 'leg' in k and e>.0002])
    diff=[turns(a,b) for a,b in zip(fs,fs[1:])]
    print('turns',[(round(float(t),2),k,round(e))for t,d in zip(ts[1:],diff) for k,e in d.items() if e>47])
    if doprint:
        print('  t    grip                   head                hmin  tiltcor  ext  R bend   turn    floor')
        for i,(t,f) in enumerate(zip(ts,fs)):
            if doprint==2 and i%3 and abs(f.adjust)<.01:continue
            print('%.2f'%t,('%5.2f'*3)%tuple(f.pos('gripR')),' ',('%5.2f'*3)%tuple(mass(f)), '  %5.2f %5.1f %5.2f %4.0f %4.0f %7.3f'%(mallet(f)[:,2].min(),f.adjust,f.errors['armR'],f.angles['armR'],max(diff[i-1].values()) if i else 0,fp[i]))
    F=[get(t) for t in np.linspace(0,dur,12)]
    coords=[[skin(body.geo[0],body.names,f),mallet(f)] for f in F]
    strip(coords,parts(body,weapon),[project(90),project(0),project(145,12)],w=183,h=215).save('tmp/'+tag+name+'.png')
    return fs
if __name__=='__main__':
    for name in sys.argv[1:]:check(name,os.getenv('TAG','wip'),int(os.getenv('K',2)))
