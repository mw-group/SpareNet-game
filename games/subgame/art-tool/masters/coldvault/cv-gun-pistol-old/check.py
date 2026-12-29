import numpy as np
t=np.fromfile('tmp/low.bin','f').reshape(-1,29)
im=np.zeros((4096,4096),int)-1
lst=[]
for j,row in enumerate(t):
 a,b,c=row[19:25].reshape(3,2)
 p=b-a;q=c-a;det=p[0]*q[1]-q[0]*p[1]
 if abs(det)<1.e-7:continue
 x,y=np.mgrid[int(min(a[0],b[0],c[0])):int(max(a[0],b[0],c[0]))+1,int(min(a[1],b[1],c[1])):int(max(a[1],b[1],c[1]))+1]
 dx=x+.5-a[0];dy=y+.5-a[1];u=(dx*q[1]-dy*q[0])/det;v=(dy*p[0]-dx*p[1])/det
 m=(u>1e-6)&(v>1e-6)&(u+v<.999999)
 cc=im[x[m],y[m]];cc=cc[cc>=0]
 if len(cc):lst.append((len(cc),j,cc[0]))
 im[x[m],y[m]]=j
print(len(lst),sum(x[0] for x in lst))
for n,a,b in sorted(lst,reverse=True)[:14]:print(n,t[a,0],t[a,25],t[b,25],t[a,1:10].round(2),t[b,1:10].round(2))
