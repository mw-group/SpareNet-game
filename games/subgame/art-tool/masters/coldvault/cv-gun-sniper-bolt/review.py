from motion import *
from PIL import Image
from contact import contact
names=[]
for n,f in frames.items():
 occ=[];cent=[]
 for i in range(f+1):
  img=np.asarray(Image.open('tmp/audit/'+n+str(i)+'.png'))[:,:,3]
  occ.append(np.mean(img>128))
  if img[img.shape[0]//2,img.shape[1]//2]>127:cent.append(i)
 assert max(occ)<1/3,n
 if n not in ['aim-in','aim-idle','aim-fire','fire']:assert not cent,(n,cent)
 if n=='draw':assert occ[0]==0
 if n=='away':assert occ[-1]==0
 print(n,'max',round(max(occ)*100,1),'%',int(np.argmax(occ)),'centre',cent[:4],cent[-4:])
 names.extend('audit/'+n+str(i) for i in range(0,f+1,max(1,int((f+1)/6))) if len(list(range(0,i,max(1,int((f+1)/6)))))<6)
contact(names,308,'tmp/review.png',6)
