import sys
sys.dont_write_bytecode=True
sys.path.insert(0,'refs')
from studio import *
from catalogue import text,place,paper,WHITE,INK,DARK
from rig import motions,GL
OUT='out/sw-caster.glb'
S=Studio(OUT)
n,t,D=motions()
plate=GLB('refs/sw-plate.glb')
S.tex[id(plate.tex)]=(plate.tex.astype('f')/255)**2.2
def pose(clip,i):
 a=D[n==clip][i].copy()
 a[:,:3,:3]=GL@a[:,:3,:3]@GL
 a[:,:3,3]=a[:,:3,3]@GL*.001
 S.scene=meshdata([(S.robe,j) for j in range(4)],a)
keys=['ready','run','roll','heavy','drink','down','sit-down','climb','great-heavy','maul-heavy','pole-walk','guard','die']
def study():
 for h,sel in enumerate([keys[:7],keys[7:]]):
  page=Image.new('RGB',(7*235,5*245),paper(168))
  for j,key in enumerate(sel):
   for k,idx in enumerate((1,2,3,4,5)):
    pose(key,idx)
    im=S.view(232,222,[-32,146,77,-146,31][k],10,margin=1.06,aa=2)
    place(page,im,118+j*235,245*k)
   text(page,key,118+j*235,228)
  page.save('tmp/pose%d.png'%h)
def swaps():
 page=Image.new('RGB',(4*342,4*338),paper(184))
 for mask in range(16):
  S.scene=meshdata([(S.robe if (mask>>i)&1 else S.hero,i) for i in range(4)],S.stand)
  for j,ang in enumerate([-24,146]):
   place(page,S.view(170,330,ang,6,1.93,aa=2),mask%4*342+j*170+85,mask//4*338)
 page.save('tmp/mix.png')
if __name__=='__main__':
 if 'motion' in sys.argv:study()
 if 'mix' in sys.argv:swaps()
 if 'turn' in sys.argv:turnaround(OUT,'tmp/turn.png')
