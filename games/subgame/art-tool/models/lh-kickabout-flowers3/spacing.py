import numpy as np,sculpt as m
P,F,U=m.create()
P*=1.65012254/920*1000
A,B,C=P[F].transpose(1,0,2)
n=np.cross(B-A,C-A);n/=np.linalg.norm(n,axis=1)[:,None]
# orient by adjacency
from collections import defaultdict
adj=defaultdict(list);sgn=np.zeros(len(F));sgn[0]=1
for i,f in enumerate(F):
 for j,k in zip(f,np.roll(f,-1)):adj[tuple(sorted((j,k)))].append((i,1 if k>j else -1))
graph=defaultdict(list)
for pair in adj.values():
 (i,a),(j,b)=pair;graph[i].append((j,-a*b));graph[j].append((i,-a*b))
front=[0]
while front:
 i=front.pop()
 for j,c in graph[i]:
    if not sgn[j]:sgn[j]=sgn[i]*c;front.append(j)
n*=sgn[:,None]
print('components',np.sum(abs(sgn)))
t=[];
for e,((i,_),(j,_)) in adj.items():
 if n[i]@n[j]<-.66:t.append((round(n[i]@n[j],3),m.T[i],m.T[j],e))
print('folded',len(t),sorted(t)[:27])
D=U[:,1:]-U[:,:1]
print('uv degenerate',np.where(abs(D[:,0,0]*D[:,1,1]-D[:,1,0]*D[:,0,1])<1e-8))
def dot(a,b):return (a*b).sum(axis=-1)
def segment(x,a,b):
 e=b-a
 return np.linalg.norm(x-a-(dot(x-a,e)/dot(e,e)).clip(0,1)[:,None]*e,axis=1)
low=P[F].min(1);high=P[F].max(1)
near=[]
for row in np.array_split(np.arange(len(F)),60):
 i,j=np.where(np.all((high[row,None]+4>low)&(high>low[row,None]-4),axis=2))
 i=row[i];mask=(j>i)&(dot(n[i],n[j])>0.0)&~np.any(F[i,:,None]==F[j,None,:],axis=(1,2))
 i=i[mask];j=j[mask]
 for t in range(2):
    for q in range(3):
        X=P[F[i,q]]
        sign0=dot(np.cross(B[j]-A[j],X-A[j]),n[j])
        sign1=dot(np.cross(C[j]-B[j],X-B[j]),n[j])
        sign2=dot(np.cross(A[j]-C[j],X-C[j]),n[j])
        d=np.where(((sign0>=0)&(sign1>=0)&(sign2>=0))|((sign0<=0)&(sign1<=0)&(sign2<=0)),abs(dot(X-A[j],n[j])),1e5)
        for a,b in [(A,B),(B,C),(C,A)]:
            d=np.minimum(d,segment(X,a[j],b[j]))
            Y=P[F[i,(q+1)%3]];v=Y-X;w=b[j]-a[j];u=a[j]-X
            k=np.cross(v,w);h=dot(k,k)+1e-10;f=dot(np.cross(u,w),k)/h;g=dot(np.cross(u,v),k)/h
            d=np.minimum(d,np.where((f>1.e-7)&(f<.9999999)&(g>1.e-7)&(g<.9999999)&(h>1e-5),abs(dot(k,u))/np.sqrt(h),1e8))
        for r in np.where(d<4)[0]:near.append((round(d[r],2),round(dot(n[i[r]],n[j[r]]),2),m.T[i[r]],m.T[j[r]],m.F[i[r]],m.F[j[r]]))
    i,j=j,i
print(len(near))
for row in sorted(set(near)):
 if row[2]<row[3] or row[2]==row[3] and row[4]<row[5]:print(float(row[0]),float(row[1]),*row[2:])
print(near)
