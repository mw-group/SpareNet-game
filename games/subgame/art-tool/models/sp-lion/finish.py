# Stabilise the palm web, fair the seam under the ear band.
for sg,off in ((1,0),(-1,310)):
    for k in range(3):
        for j in range(8):
            i=1802+off+8*k+j
            P[i,1]-=(12 if k==0 else 6)*math.exp(-((j-5.)/1.5)**2)
    for i in range(1856+off,1861+off):
        P[i]=.73*P[i]+.27*np.mean(P[sorted(adj[i])],axis=0)
for k in (2,3,4):
    arc=np.array([rings[k][j] for j in range(18,43)])
    for _ in range(5):
        q=P[arc].copy()
        q[1:-1]=(q[:-2]+2*q[1:-1]+q[2:])/4
        P[arc]=q
