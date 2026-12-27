# Final compression at the inside of the hip, behind the hem.
def press():
    H,B,A,L=parts
    B.p[1151,2]-=1.8
    L.p[[292,293,302,303],0]-=[12,11,6,5]
    L.p[[292,293,302,303],1]+=4
    L.p[[294,304,305,314,315],2]+=[6,8,8,6,6]
    L.p[[67,68,77,78],2]+=[9,9,5,5]
    L.p[[52,53,62,63],1]-=6
    B.p[[1315,1316,1339,1340],0]+=5
    B.p[[1313,1314,1337,1338],2]+=6
    B.p[[1266,1267],2]+=4
    B.p[[1314,1315,1316,1337,1338,1339,1340],1]-=3
    for m in (B,L):
        m.len=np.linalg.norm(m.p[m.edges[:,0]]-m.p[m.edges[:,1]],axis=1)
press()


# Local corrections to the seat and the upper thigh under the padded edge.
def fit_seat(m):
    m.p=(m.p*.001).astype('f').astype(float)*1000
    m.W=m.W.astype('f').astype(float)
    m.p[68]+=[9, 0, 0]
    m.p[77]+=[12, 0, 0]
    m.p[78]+=[12, 0, 0]
    m.p[292]+=[3, 0, -6]
    m.p[293]+=[3, 0, -12]
    m.p[300]+=[0, 0, -6]
    m.p[302]+=[0, -3, -3]
    m.p[303]+=[0, 0, -3]
    m.p[306]+=[0, -3, 0]
    m.p[309]+=[0, 0, -12]
    m.len=np.linalg.norm(m.p[m.edges[:,0]]-m.p[m.edges[:,1]],axis=1)
    m.w=[{rig[j]:v for j,v in enumerate(w) if v>0} for w in m.W]
fit_seat(parts[3])

# Ease the front of the folded slit independently of the seat.
def fit_hem(m):
    m.p=(m.p*.001).astype('f').astype(float)*1000
    m.W=m.W.astype('f').astype(float)
    m.p[1316,2]-=2
    m.p[1387,1]-=4
    m.len=np.linalg.norm(m.p[m.edges[:,0]]-m.p[m.edges[:,1]],axis=1)
    m.w=[{rig[j]:t for j,t in enumerate(w) if t>0} for w in m.W]
fit_hem(parts[1])

# Finish the two front creases beside the left hip. Check the same single
# precision coordinates and weights as the runtime file.
def quantize(m):
    m.p=(m.p*.001).astype('f').astype(float)*1000
    m.W=m.W.astype('f').astype(float)
for m in parts:quantize(m)
leg=parts[3]
leg.p[[291,292],0]+=[4,-4]
quantize(leg)
hem_fit(parts)
if 'repaint' in args:
    parts[1].W=np.load('tmp/tailored1.npy')
else:relax(parts[1],D)
for m in parts:
    m.len=np.linalg.norm(m.p[m.edges[:,0]]-m.p[m.edges[:,1]],axis=1)
    m.w=[{rig[j]:t for j,t in enumerate(w) if t>0} for w in m.W]
