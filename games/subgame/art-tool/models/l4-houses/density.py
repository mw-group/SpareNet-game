from proof import *
for name in sys.argv[1:]:
 p,n,u,f,m=data(name)
 m=np.array(m)
 a,b,c=p[f].transpose(1,0,2)
 A=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2
 a,b,c=u[f].transpose(1,0,2)*1024
 D=np.sqrt(abs((b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b[:,1]-a[:,1]))/2/A)
 print(name,np.round(A[D<70].sum()/A.sum(),3), 'Zero',sum(D<.001),'UV range',u.min(),u.max())
 print(' '.join(str(g)+':'+str(round(A[(D<70)&(m==g)].sum(),1))+'('+str(len(D[(D<70)&(m==g)]))+')' for g in set(m[D<70]) if A[(D<70)&(m==g)].sum()>.1))
