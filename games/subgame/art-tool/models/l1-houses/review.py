# Comparison at 60 m, equivalent to the central crop of a 1080p
# viewport with a vertical field of view of 60 degrees.
rows=[]
for j,n in enumerate(names[:4]):
    q=[]
    mid=[3.65,2.65,3.01,2.][j]
    for a in [17,144,254]:
        for lod in (n,n+'-far'):
            e=np.degrees(np.arcsin((1.7-mid)/60))
            tag='sixty-'+lod+str(a)
            q.append(view(lod,tag,a,e,203,145,203*60*2/1080*np.tan(pi/6),(0,0,mid),True,7))
    rows.append(np.concatenate(q,1))
show('sixty',np.concatenate(rows,0))
for j,n in enumerate(names):
    a=[7,-13,12,29,-8][j];w=[3.85,4.14,4.2,4.05,2.98][j]
    x=[-.72,-1.31,1.48,.44,0][j];y=-[2.5,2.6,2.8,2.2,.48][j]
    show(n+'-walk',view(n,'walk-'+n,a,0,880,632,w,(x,y,1.7),True,5))
cam.data.type='ORTHO'
