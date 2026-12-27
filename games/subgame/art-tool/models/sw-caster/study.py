import sys
sys.path.insert(0,'refs')
from studio import *
def islands(F):
 a=np.arange(F.max()+1)
 for f in F:
  for i in a[f]:
   if i!=a[f[0]]: a[a==i]=a[f[0]]
 return [np.where(a[F[:,0]]==i)[0] for i in np.unique(a[F[:,0]])]
GL=np.array([[-1,0,0],[0,0,1],[0,1,0]])
if __name__=='__main__':
 for file in sys.argv[1:] or ['sw-hero']:
  h=GLB('refs/'+file+'.glb')
  print(h.g['materials'], np.linalg.inv(h.ibm)[-1])
  for m in h.models[:4]:
   P=m['POSITION']@GL*1000;F=m['f'];UV=m['TEXCOORD_0']*h.pic.width
   print(m['name'],len(P),len(F))
   for f in sorted(islands(F),key=min):
    ix=np.unique(F[f]);p=P[ix];uv=UV[ix]
    print('%4d-%4d %4d  P'%(f.min(),f.max(),len(f)),np.rint(p.min(0)).astype(int),np.rint(p.max(0)).astype(int),'UV',np.rint(uv.min(0)).astype(int),np.rint(uv.max(0)).astype(int))
