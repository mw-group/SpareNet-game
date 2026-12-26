from stage import *
from PIL import Image
def show(a,n,w=1500):
    i=Image.fromarray(a)
    i.resize((w,round(i.height*w/i.width)),Image.Resampling.LANCZOS).save('tmp/'+n+'.jpg',quality=94)
def strips():
    for n in lengths:
        a=np.load('tmp/'+n+'.npz')['strip']
        show(a,n,1872)
        p=Path('tmp/'+n+'detail.npy')
        if p.exists():show(np.concatenate(np.split(np.load(p),4,axis=1)),n+'big',1120)
    show(np.load('tmp/plates.npz')['warnings'],'warn',900)
if __name__=='__main__':strips()
