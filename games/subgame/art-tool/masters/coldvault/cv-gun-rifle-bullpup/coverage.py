# Sanity check camera clearance with a conservative projected hull of each moving part.
from rig import *
import pickle
from PIL import Image, ImageDraw
P=pickle.load(open('tmp/uv.pkl','rb'))
def hull(p):
 if len(p)<3:return []
 v=sorted(set(map(tuple,p)));ans=[]
 for vs in [v,v[::-1]]:
  stack=[]
  for x,y in vs:
   while len(stack)>1:
    x1,y1=stack[-2];x2,y2=stack[-1]
    if (x2-x1)*(y-y1)-(y2-y1)*(x-x1)>0:break
    stack.pop()
   stack.append((x,y))
  ans+=stack[:-1]
 return ans
def project(v):
 p=v[v[:,1]>.005]
 if not len(p):return []
 xy=p[:,[0,2]]/p[:,1:2]
 xy=xy*[180/1.27414,-180/1.27414]+[160,90]
 return hull(np.unique(np.clip(np.rint(xy),-2000,2000).astype(int),axis=0).tolist())
def test():
 import itertools
 for a in g['animations']:
  n=a['name'];ps=keys(n)
  mask=[];center=[]
  for j,row in enumerate(ps):
   im=Image.new('L',(320,180),0);dr=ImageDraw.Draw(im)
   w=fk(row);m=A@w@inv(R)@bind
   for d in P:
    poly=project(trans(m[d['bone']],d['v']*.001))
    if len(poly)>2:dr.polygon(poly,1)
   mask.append(np.asarray(im).mean());center.append(im.getpixel((160,90)))
  print(n,'maximum weapon coverage',round(100*max(mask),2),'center frames',sum(center),flush=True)
if __name__=='__main__':test()
