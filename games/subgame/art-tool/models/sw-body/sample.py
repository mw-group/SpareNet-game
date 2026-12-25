from moves import *
def load():
    data=np.load('tmp/model.npz')
    return [{n:data[o+n] for n in 'PNWAFU'} for o in ['body','sword']]
def points(ob,f):
    if f==None:return ob['P']
    mats=(ob['W']@f.palette(list(bones)).reshape(len(bones),12)).reshape(-1,3,4)
    return np.einsum('nij,nj->ni',mats[:,:,:3],ob['P'])+mats[:,:,3]
def evaluate(objs,name,t):
    f=animate(name,t)
    if name=='roll' and 0<t<21:
        a=min(points(ob,f)[:,2].min() for ob in objs)
        f.shift(-Z*a)
    return f
def frames(name):
    return np.unique(np.r_[np.arange(lengths[name]),lengths[name]])
