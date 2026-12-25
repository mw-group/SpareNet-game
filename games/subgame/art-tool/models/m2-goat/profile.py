from pose import *
import sculpt as S
m=getposes()['graze'][6]
allw=np.load('tmp/deform.npy')
pts=np.einsum('ib,bxy,iy->ix',allw,m,np.c_[S.verts,np.ones(len(allw))])
for j in [0,1,2,3,4,6,8]:
 group=[r[j] for r in S.B[:6]]+[r[j] for r in S.N]+[S.H[1][j+2]]
 print('row',j,[(i,*pts[i,1:].round().astype(int).tolist()) for i in group])
print('bell',[(i,*pts[i,1:].round().astype(int).tolist()) for i in [1076,1079,1082,1085,1088,1092,1096,1100,1104,1108,1112,1116,1120]])
for i in [1,176,184,192,200,208,23,341,349,357,365,373]:
 print(i,pts[i].round().astype(int))
