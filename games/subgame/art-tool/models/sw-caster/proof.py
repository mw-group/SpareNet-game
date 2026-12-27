"""Pattern fitting proof using the same physical coordinates and atlas recipe as Blender."""
from tailor import *
from paint import atlas
from show import *
from types import SimpleNamespace
def dress(ms):
 art=np.asarray(Image.open('concept.png').convert('RGB')).astype('f')
 tex=atlas(ms,S.hero.tex.astype('f'),art)
 objs=[]
 for m in ms:
  f=m.f.ravel();p=m.p[f]@GL*.001;W=wmatrix(m)[f];js=np.argsort(-W,axis=1)[:,:4]
  objs.append(dict(POSITION=p,TEXCOORD_0=m.map.reshape(-1,2)/768,WEIGHTS_0=np.take_along_axis(W,js,1),JOINTS_0=js,f=np.arange(len(f)).reshape(-1,3)))
 S.robe=SimpleNamespace(tex=tex,models=objs);S.tex[id(tex)]=(tex/255.)**2.2;S.pose()
if __name__=='__main__':
 ms=model();adjust(ms);dress(ms)
 if 'motion' in sys.argv:study();S.pose()
 page=Image.new('RGB',(1500,1140),paper(166))
 for j,a in enumerate([0,90,180,143,-35]):
  place(page,S.view(300,676,a,4,1.94,aa=2),150+j*300,0)
 for j,a in enumerate([0,90,180]):
  place(page,S.view(500,464,a,3,.50,(0,1.59,0),aa=2),250+j*500,676)
 page.save('tmp/pattern.png')
