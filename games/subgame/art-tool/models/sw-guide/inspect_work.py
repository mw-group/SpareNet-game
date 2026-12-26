from guide import *
from wash import paint
from proof import render,overlay
import sys
from PIL import Image
def shots(meshes,img,cut,names):
    for name,group in names:
        out=[]
        for a,n,h,z,ang,elev,y,w,res in group:
            p=pose(n)
            center=p.transform('head',v(0,y,z)) if h<420 else v(0,y,z)
            im=render(meshes,img,center,h,(w,res),ang,elev,p,cut,bg=(115,109,106))
            out.append(im)
        saveimg('tmp/'+name+'.jpg',np.hstack(out))
def study(names):
    if 'face' in names:
        b,e,h=Mesh('body'),Mesh('eyes'),Mesh('hair')
        end,temple=portrait(b,e)
        throat(b,end,temple);hair(h,b)
        ms=[b,e,h]
    else:ms=sculpt()
    img,cut=paint(ms)
    saveimg('tmp/atlas.jpg',img)
    saveimg('tmp/haircut.png',cut)
    groups=[]
    if 'face' in names or 'close' in names:
        groups+=[('f1',[(0,n,276,1584,a,el,-43,515,617) for n,a,el in [('lamp',-9,-5),('you',0,0),('you',-90,0)]]),
                 ('f2',[(0,n,305,1585,a,el,-10,488,553) for n,a,el in [('you',-39,0),('you',38,30),('closed',0,0)]])]
    if 'turn' in names:
        for j,views in enumerate([[('lamp',0),('you',-39),('you',-90),('you',180)],[('give',12),('stand',0),('rest',0),('lamp',120)]]):
            groups.append(('t'+str(j),[(0,n,1890,860,a,0,0,445,600) for n,a in views]))
    if 'mane' in names:
        groups.append(('mane',[(0,n,1280,1160,a,0,0,612,740) for n,a in [('lamp',0),('you',-90),('lamp',180)]]))
    shots(ms,img,cut,groups)
if __name__=='__main__':study(sys.argv[1:])
