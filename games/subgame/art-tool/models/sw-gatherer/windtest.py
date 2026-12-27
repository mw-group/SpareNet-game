from control import *
from pixels import *
def test(r,m):
 for k in ['R','L']:
  for d in [.8,1.15]:
   for angle in [-25,-12,-5,0,5,12,25]:
    M=np.tile(np.eye(3,4),(len(bones),1,1))
    a,R=r.t['wind'+k];u=R@arms[k][3];A=rot(u,angle)@(I*d+(1-d)*np.outer(u,u))
    M[list(bones).index('wind'+k)]=np.column_stack([A,a-A@a])
    P=deform(m,M);h=crosses(m,None,P)
    if h:print(k,d,angle,h)
if __name__=='__main__':
 r=bind();m=build_body(r);test(r,m)
