"""Contact prints made directly from the skinned triangles, in unlit sRGB."""
from motions import *
import sheet as draft
from view import raster
from sheet import save,stroke,words
PAPER=(227,223,211);INK=(27,34,35);GOLD=(177,107,42);TEAL=(53,90,89)
def canvas(w,h,bg=PAPER):
 im=np.empty((h,w,3),'uint8');im[:]=bg;return im
class Book:
 def __init__(self,models,tex,poses):
  self.models=models;self.tex=tex;self.poses=poses
  self.F=np.vstack((models[0].F,models[1].F+len(models[0].P)))
  self.U=np.vstack([m.U for m in models])
 def render(self,f,w,h,angle=0,tilt=0,span=6.9,ctr=None,persp=None,ss=2,black=False,fit=True,body=False):
  q=np.vstack([m.pose(f) for m in self.models]);l=len(self.models[0].P)
  R=Rx(tilt)@Rz(-angle)
  if ctr is None:ctr=(0,0,3.2)
  p=(q-ctr)@R.T
  if persp:
   p[:,[0,2]]*=persp/np.maximum(.25,persp+p[:,1,None])
  proj=p[:,[0,2,1]]*[1,-1,-1]
  if fit:
   focus=proj[:l if body else len(q),:2]
   lo=focus.min(0);hi=focus.max(0)
   span=max(span,(hi[0]-lo[0])*h/(w-9),(hi[1]-lo[1])/(.936 if fit=="base" else 1.-8/h))
   proj[:,:2]-=(hi+lo)/2
   if fit=='base':proj[:,1]+=span*.47-(hi[1]-lo[1])*.5
  proj=proj*h/span+[w*.5,h*.5,0]
  im=raster(proj,self.F,self.U,self.tex,(w,h),ss)
  if black:im[:,:,:3]=0
  return im
 def imprint(self,im,x,y,pic):
  h,w=pic.shape[:2];win=im[y:y+h,x:x+w]
  win[:]=np.clip(pic[:,:,:3]+win*(1-pic[:,:,3:]),0,255)
 def strip(self,n,angle,w=224,h=402,hero=False,ss=2,frames=None,compact=False):
  N=lengths[n]
  if frames is None:frames=np.linspace(0,N,12)
  im=canvas(w*len(frames),h+24,(209,206,195))
  for j,t in enumerate(frames):
   f=self.poses[n][round(t)]
   col=im[:,j*w:(j+1)*w]
   if j%2==0:col[:]=(218,215,204)
   if hero:
    # Looking over a 1.80 m player standing at y=-2.5. Keep his head on the near plane.
    pic=self.render(f,w,h,0,0,6.4,ctr=(0,0,2.7),persp=8.75,ss=ss,fit='base')
    draft.man(col,w*.14,h*.47+h/6.4*2.7*1.4,h/6.4*1.8*1.4,(149,146,135))
   elif compact:
    if 'look3' in n:
     pic=self.render(f,w,h,angle,-6,1.58,ctr=f.p['head']+.07*Z,ss=ss,fit=False)
    elif 'hurt' in n:
     pic=self.render(f,w,h,angle,0,3.5,ctr=f.p['chest']-.06*Z,ss=ss,fit=False)
    elif n=='killed':
     pic=self.render(f,w,h,angle,10,3.8,ctr=(0,-.957,1.1),ss=ss,fit=False)
    else:
     pic=self.render(f,w,h,angle,2 if n!='die' else 24,6.8,ctr=(.0,0,2.4),ss=ss,fit='base')
   else:
    pic=self.render(f,w,h,angle,0,6.82,ss=ss,fit='base')
   self.imprint(im,j*w,0,pic)
   words(im,(j+.5)*w,h+4,'%03d'%round(t),10,INK,.5,1.25)
  return im
 def warnings(self):
  im=canvas(1600,416,PAPER)
  for i,n in enumerate(['brace','up-brace2']):
   for j,t in enumerate([14,23,31]):
    x=800*i+248*j+28
    self.imprint(im,x,4,self.render(self.poses[n][t],248,366,0,0,6.75,ss=3,black=True))
    words(im,x+124,381,('HOLD' if j<2 else 'HIT')+'   /   %02d'%t,12,INK,.5)
  im[:,798:801]=GOLD
  return im
 def sheet(self):
  W=1600
  im=canvas(W,91+796+60+416+16*(48+310)+396+58+452+374)
  im[:91]=INK
  words(im,31,30,'THE STRAIGHTENER',29,PAPER,0,2.45)
  words(im,1567,39,'02   /   BODY     +     30 FPS',14,PAPER,1)
  for i,(a,lab) in enumerate([(0,'FRONT'),(90,'PROFILE'),(180,'BACK'),(38,'THREE QUARTER')]):
   p=self.render(A,289,724,a,ss=3)
   self.imprint(im,12+i*292,100,p)
   words(im,156+i*292,843,lab,12,TEAL,.5)
  im[91:887,1188:]=(157,165,157)
  self.imprint(im,1188,91,self.render(U,412,401,-16,-4,.858,U.p['head']+.168*Z,ss=3,fit=False))
  im[492:887,1188:]=TEAL
  self.imprint(im,1188,500,self.render(A,412,333,-12,-6,6.94,persp=9,ss=3))
  draft.man(im,1490,813,87,PAPER)
  words(im,1394,843,'GAME    /    1.80 M',12,PAPER,.5)
  y=887;im[y:y+60]=INK
  words(im,30,y+22,'01    BRACE     /     HIS LEFT',14,PAPER)
  words(im,830,y+22,'02    UP-BRACE2     /     HIS RIGHT',14,PAPER)
  im[y+60:y+476]=self.warnings()
  y+=476
  for i,(n,N) in enumerate(lengths.items()):
   im[y:y+48]=TEAL if i%2==0 else INK
   words(im,29,y+17,'%02d    %s'%(i+1,n.upper()),14,PAPER)
   words(im,1571,y+17,'%03d F    /    %.2f S'%(N,N/30),13,PAPER,1)
   angle=-23 if 'look3' in n else 22 if 'look' in n else 0 if 'brace' in n or n=='stand' else 53 if n=='killed' else 13 if n=='die' else 34
   row=self.strip(n,angle,132,286,ss=3,compact=True)
   im[y+48:y+358,8:-8]=row;y+=358
   if n=='stand':
    im[y:y+45]=GOLD
    words(im,29,y+16,'03    STAND     /    THE PLUMB LINE',13,PAPER)
    words(im,1571,y+16,'DETAIL',13,PAPER,1)
    for j,t in enumerate([0,6,16,41,63,90]):
     f=self.poses[n][t]
     x=2+j*266
     im[y+45:y+452,x:x+266]=(189,187,178) if j%2==0 else (200,198,188)
     self.imprint(im,x,y+45,self.render(f,266,372,33 if t==90 else -6,0,1.82,f.p['chest']+Z*.54,ss=3,fit=False))
     words(im,x+133,y+424,'%03d'%t,11,INK,.5)
    y+=452
  im[y:y+46]=GOLD
  words(im,29,y+16,'16    DIE     /    THE FOLD',13,PAPER)
  words(im,1571,y+16,'PROFILE',13,PAPER,1)
  for j,t in enumerate([79,91,101,111,118,124,130,138]):
   x=j*200
   im[y+46:y+374,x:x+200]=(214,210,200) if j%2==0 else (197,195,185)
   f=self.poses['die'][t]
   self.imprint(im,x,y+46,self.render(f,200,295,87,4,5.26,ss=3,fit='base',body=True))
   words(im,x+100,y+350,'%03d'%t,11,INK,.5)
  y+=374
  im[y:y+48]=TEAL
  words(im,29,y+17,'16    DIE     /    FINAL POSITION',14,PAPER)
  words(im,1571,y+17,'180 F    /    6.00 S',13,PAPER,1)
  self.imprint(im,18,y+53,self.render(self.poses['die'][-1],1564,340,90,68,1.84,ss=3))
  y+=396
  im[y:]=INK
  words(im,29,y+22,'THE STRAIGHTENER     /     ACTION STUDIES',12,PAPER)
  words(im,1571,y+22,'16   +   36 JOINTS',12,PAPER,1)
  save('out/sheet.png',im)
 def proofs(self):
  save('tmp/warnings.png',self.warnings())
  for n in lengths:
   im=np.vstack([self.strip(n,0),self.strip(n,90),self.strip(n,0,hero=True)])
   save('tmp/'+n+'.png',im)
  for n,frames in [('die',[69,78,89,99,105,110,115,120,125,130,135,142]),('brace',[1,7,14,23,27,29,32,36,43,51,61,68]),('up-brace2',[1,7,14,23,27,29,32,36,43,51,61,68]),('open',[1,17,26,36,44,52,56,60,66,71,77,90])]:
   im=np.vstack([self.strip(n,ang,242,366,frames=frames,compact=True) for ang in (0,64,137)])
   save('tmp/'+n+'-study.png',im)
