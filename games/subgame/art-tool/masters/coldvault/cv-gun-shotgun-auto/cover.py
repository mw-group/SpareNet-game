from playback import *
import ctypes as ct
def cover():
 import subprocess
 env=os.environ.copy();env.update(TMPDIR=os.path.abspath('tmp'),CLANG_MODULE_CACHE_PATH=os.path.abspath('tmp'))
 subprocess.check_call(['clang++','-std=c++17','-O3','-dynamiclib','cover.cpp','-o','tmp/cover.dylib'],env=env)
 lib=ct.CDLL(os.path.abspath('tmp/cover.dylib'));lib.cover.argtypes=[ct.c_void_p,ct.c_void_p,ct.c_int,ct.c_void_p]
 arms=list(arrays(B,C));gun=list(arrays(view,V))
 idx=[];m=0
 for a,i in gun+arms:idx.append(i+m);m+=len(a['POSITION'])
 ix=np.hstack(idx).astype('i');c=ct.c_int()
 for k in clips:
  count=len(clips[k][0,'translation']);r=[]
  for f in range(count):
   b=skeleton(k,f)
   v=[pose(a,b)[0] for a,i in gun+arms];p=np.vstack(v).astype('f')
   z=lib.cover(p.ctypes.data,ix.ctypes.data,len(ix),ct.byref(c))
   r.append((z/576,f,c.value))
  print(k,'max%',round(max(r)[0],2),'f',max(r)[1],'closest',min(x[2] for x in r),'occ',[(f,c) for x,f,c in r if c<6 and f%4==0],flush=True)
if __name__=='__main__':cover()
