from proof import render, saveimg
from wash import *
ms=sculpt()
atlas,cut=paint(ms)
saveimg('tmp/atlas.jpg',atlas)
def take(n,a=0,z=860,h=1900,res=(452,750),x=0,y=0,el=0):
    return render(ms,atlas,v(x,y,z),h,res,angle=a,elev=el,pose=pose(n),cut=cut)
def row(fn,*shots):
    saveimg('tmp/'+fn+'.jpg',np.hstack(shots))
row('fig',take('lamp'),take('you',-50),take('you',-90),take('you',180))
row('poses',take('give'),take('stand'),take('rest',0,860,1900,(568,750)))
row('hands',take('lamp',0,1160,327,(585,510),y=-320),take('lamp',-48,1150,347,(540,510),y=-330,el=-24),take('give',-32,1240,290,(470,510),x=-171,y=-590,el=-22))
row('portrait',take('lamp',-8,1573,244,(500,642),y=-58,el=-4),take('you',0,1581,273,(500,642),y=-58),take('you',-44,1581,273,(500,642),y=-50))

