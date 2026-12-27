from core import *
sys.path.insert(0,'refs')
from PIL import Image,ImageDraw,ImageFont
import studio as st
from catalogue import text,place,paper
studio=st.Studio(Path('out/sw-bearer.glb'))
h=studio.hero;g=studio.robe
P=st.GLB(Path('refs/sw-plate.glb'))
studio.tex[id(P.tex)]=(P.tex.astype('f')/255)**2.2
names,frames,D=np.load('tmp/poses.npz').values()
def mat(k,i):
    a=np.flatnonzero(names==k)[i]
    M=np.repeat(np.eye(4)[None],32,axis=0)
    M[:,:3]=D[a]
    M[:,:3,3]*=.001
    return M
def scene(k=None,i=0,bits=15,solo=None):
    M=mat(k,i) if k else studio.stand
    studio.scene=st.meshdata([((g if bits&(1<<j) else h),j) for j in range(4) if solo==None or solo==j],M)
def views(path,items,n=5,w=316,h=330):
    page=Image.new('RGB',(n*w,(1+(len(items)-1)//n)*(h+30)),(176,173,166))
    for j,(k,i,a) in enumerate(items):
        scene(k,i)
        x=j%n*w;y=j//n*(h+30)
        im=studio.view(w,h,a,9,aa=2)
        place(page,im,x+w//2,y)
        text(page,str(k)+' '+str(i),x+w//2,y+h+9,14)
    page.save(path)
def swaps():
    page=Image.new('RGB',(1680,1512),(178,174,169))
    for i in range(16):
        scene(bits=i)
        for j,a in enumerate([-28,154]):
            im=studio.view(210,368,a,4,1.934,aa=2)
            place(page,im,i%4*420+105+j*210,i//4*378)
    page.save('tmp/mix.png')
if __name__=='__main__':
    acts=[('ready',1,-33),('run',4,-104),('roll',3,45),('heavy',4,-33),('drink',4,14),('down',5,38),('sit-down',7,-32),('climb',3,142),('great-heavy',4,-43),('maul-heavy',3,119),('pole-walk',3,180),('guard',3,-27),('die',6,28),('great-ready',3,-29),('great-roll',2,55)]
    views('tmp/poses.png',acts)
    swaps()
