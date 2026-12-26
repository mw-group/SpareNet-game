from choreo import *
def maxrot(f,g):
    return max((angle((f.rot(p).T@f.rot(n)).T@g.rot(p).T@g.rot(n)),n) for n,(p,*_) in bones.items() if p and n in f.d)
def record(n,t):
    f=Frame()
    if n in loops:cycle(f,n,t)
    else:globals()[n.replace('-','_')](f,n,t)
    return f
def report(n,dt=.02):
    g=None
    print(n,'  feet R/L  arm R/L  blade centre  lowest  angle')
    for t in np.arange(0,duration[n]+.00001,dt):
        f=record(n,t)
        M=axe(f)[0]
        print('%4.3f'%t,'%3d %3d %3d %3d'%tuple(round(f.errors.get(i,0)*1000) for i in ['legR','legL','armR','armL']),np.round(edge(f),2),round(M[:,2].min(),3),('%3d %s'%maxrot(f,g) if g else ''))
        g=f
if __name__=='__main__':
    for n in sys.argv[1:]:report(n)
