from collections import Counter
import numpy as np
def smooth(f):
 t=min(max(f,0),1);return t*t*(3-2*t)
def add(w,k,t):
 if t<=0:return w
 c=Counter({i:v*(1-t) for i,v in w.items()});c[k]+=t
 c=dict(c.most_common(4));a=sum(c.values())
 return {i:v/a for i,v in c.items()}
def adjust(V,W,F,tags):
 parts=[set() for p in V]
 for tri,key in zip(F,tags):
  for i in tri:parts[i].add(key.split('.')[0])
 for i,(p,w,a) in enumerate(zip(V,W,parts)):
  x,y,z=p;X=abs(x);side='.L' if x>0 else '.R';s=np.sign(x)
  if 'arm' in a or 'thumb' in a:
   # Accommodate the high throw and raised paws with broad falloff across the elbow
   t=smooth((X-169)/104)*smooth((z-291)/107)
   w=add(w,'chest',.197*t)
   w=add(w,'shoulder'+side,.068*t)
   p[0]+=s*11*smooth((z-294)/132)*smooth((X-164)/86)
   p[1]-=4*smooth((X-256)/67)
   if z<386:
    w=add(w,'arm2'+side,.073*smooth((386-z)/100))
  if 'leg' in a:
   # compress padding inboard of the folded hock
   t=smooth((z-54)/82)*smooth((239-z)/59)
   w=add(w,'hips',(.14+.23*smooth((112-X)/84))*t)
   if y>0 and X<137:
    p[1]-=9*smooth(y/100)*smooth((145-X)/58)*smooth((z-40)/81)
  if 'brush' in a and 'coat' not in a:
   t=smooth((y-221)/294)
   # retain volume through the sweep
   w=add(w,'hips',.21*t)
   p[1]+=64*t
   p[0]-=20*t
  W[i]=w
  # local thumb, heel and trouser cuff fitting
  if 'arm' in a or 'thumb' in a:
   t=smooth((X-352)/56)*smooth((z-236)/68)
   p[0]+=s*9*t
   p[1]+=8*t-.064*(y+47)*smooth((X-312)/76)
   p[2]-=8*t
   if 'thumb' in a:
    t=smooth((367-z)/74)
    p[0]+=s*25*t
    p[2]-=7*t
   if z>372:
    p[1]+=8*smooth((z-372)/80)*smooth((X-165)/76)
  if 'arm' in a and z<376:
   p[1]-=6*smooth((376-z)/65)
   p[2]+=6*smooth((376-z)/58)
  if 'leg' in a:
   t=smooth((130-z)/57)
   p[0]-=.062*(x-s*115)*t
   p[1]-=t*(.11*(y+73)+10)
   p[2]+=5*smooth((24-z)/24)*smooth((abs(y+56)-71)/49)
   t=.21*smooth((102-X)/46)*smooth((z-21)/58)*smooth((175-z)/44)
   W[i]=add(w,'hips',t)
  if 'brush' in a and 'coat' not in a:
   p[1]+=24*smooth((z-467)/310)
   p[0]-=38*smooth((z-525)/267)
   if z>534:
    t=smooth((z-534)/220)
    l=W[i].get('hips',0.)
    W[i]={k:(v-t*.116 if k=='hips' else v*(1+t*.116/(1-l))) for k,v in w.items()}
