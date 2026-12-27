"""Check the decoded intermediate poses with all chart splits welded."""
import numpy as np
import verify as gl
import form,examine,io
from contextlib import redirect_stdout
m=form.make()
lookup={tuple(a):i for i,a in enumerate(gl.P[:,[0,2,1]]*[1,-1,1])}
ix=np.array([lookup[tuple(a)] for a in m.p.astype('f')])
for anim in gl.g['animations']:
    clip=gl.Clip(anim)
    bad=[]
    for t in (clip.t[1:]+clip.t[:-1])/2:
        xyz=clip.skin(t)[ix][:,[0,2,1]]*[1,-1,1]
        with redirect_stdout(io.StringIO()):
            j,k=examine.hits(m,xyz)
        if len(j):
            bad.append((round(float(t)*30,3),len(j),str(m.names[j[0]]),str(m.names[k[0]])))
    print(anim['name'],'intermediate collisions',bad)
