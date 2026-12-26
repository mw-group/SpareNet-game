from asset import File,C,skin
import ctypes as ct, subprocess,os,sys
from pathlib import Path
import numpy as np
lib=Path('tmp/geo.dylib')
if not lib.exists() or lib.stat().st_mtime<Path('geometry.c').stat().st_mtime:
    subprocess.run(['clang','-O3','-shared','geometry.c','-o',str(lib)],env={**os.environ,'TMPDIR':str(Path('tmp').resolve())},check=True)
geo=ct.CDLL(str(lib))
def ptr(a):return ct.c_void_p(a.ctypes.data)
f=File()
m,s=f.models()
F=np.vstack([m.tris,s.tris+len(m.p)]).astype(np.int32)
uv=np.concatenate([m.uv,s.uv])
zone=np.concatenate([m.zone,s.zone])
pairs=np.empty((4096,2),np.int32)
def intersections(P):
    V=np.vstack([P,s.p]).astype('d',order='C')
    n=geo.collisions(len(F),ptr(V),ptr(F),ptr(pairs))
    return pairs[:n].copy()
def details(P,detail=0):
    from collections import Counter
    a=intersections(P)
    if not len(a):return ''
    for i,j in a[:detail]:print(zone[i],F[i],zone[j],F[j])
    return ' '.join(k+':'+str(v) for k,v in Counter('/'.join(sorted(z)) for z in zone[a].tolist()).items())
