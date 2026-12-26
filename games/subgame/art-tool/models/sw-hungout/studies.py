"""Close and distant tests, from the current pattern and JPEG proof."""
from proof import *
from PIL import Image
import cloth,rig
def studies():
    m=cloth.make()
    f=np.array([t[0] for t in m.faces])
    t=np.array([t[1] for t in m.faces])
    atlas=np.array(Image.open('tmp/ink.jpg'),float)
    bg=Image.new('L',(1640,1170),116)
    def add(x,y,w,h,scale,center,az,el,p=None,c=None):
        if c is not None:bg.paste(c,(x,y,x+w,y+h))
        paste(bg,plot(m.P if p is None else p,f,t,atlas,(w,h),scale,center,az,el), (x,y))
    add(0,0,725,610,1350,[0,0,2.277],0,0)
    add(725,0,283,610,1180,[-.224,0,1.211],-18,-10,c=211)
    add(1008,0,293,610,1180,[.24,0,1.222],52,0,c=211)
    add(1301,0,339,610,820,[.015,0,.969],157,-5)
    add(0,610,730,555,1270,[0,0,.309],5,-24,c=210)
    for i in range(3):
        add(730+245*i,610,245,555,214,[0,0,1.3],0,0,c=[4,128,237][i])
        add(1465,610+185*i,175,185,69,[0,0,1.3],0,0,c=[4,128,237][i])
    bg.save('tmp/details.png')
    bg=Image.new('L',(1620,920),99)
    for i,(p,a,e) in enumerate(zip(rig.testposes().values(),[59,164,-19,0,-44],[12,5,-12,0,55])):
        add(i*324,0,324,605,0,None,a,e,p.deform(m))
    for i,T in enumerate([0,21,45,53,70,84,99,114,130,150]):
        add(162*i,605,162,315,118,[0,0,1.28],14,0,rig.hangs(T).deform(m),210)
    bg.save('tmp/testposes.png')
if __name__=='__main__':studies()
