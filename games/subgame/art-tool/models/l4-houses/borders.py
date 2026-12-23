from proof import *
p,n,u,f,m=data(sys.argv[1])
v,inv=np.unique(p.round(4),axis=0,return_inverse=True);vv=inv.reshape(-1)[f];edges=defaultdict(list)
for i,(a,b,c) in enumerate(vv):
 for x,y in [(a,b),(b,c),(c,a)]:edges[x,y].append(m[i])
for (x,y),mat in edges.items():
 if (y,x) not in edges and (len(mat)>1 or (len(sys.argv)>2 and min(v[x][2],v[y][2])>float(sys.argv[2]))):print(' '.join(mat),v[x].round(2),v[y].round(2))
