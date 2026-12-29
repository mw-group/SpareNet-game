from verify import *
import ctypes,os,subprocess
subprocess.run(['clang++','-std=c++17','-fno-modules','-O3','-dynamiclib','coverage.cpp','-o','tmp/raster.dylib'],check=True,env=dict(os.environ,TMPDIR=os.path.abspath('tmp')))
fn=ctypes.CDLL(os.path.abspath('tmp/raster.dylib')).raster
fn.argtypes=[ctypes.c_void_p]*4+[ctypes.c_int,ctypes.c_void_p,ctypes.c_int,ctypes.c_int]
vm=readglb('out/vm-mg-belt.glb')
models=[]
for doc,buf in [vm,readglb('refs/arms-police.glb')]:
 vs=[];js=[];ws=[];fs=[];n=0
 for attr,f in geometry(doc,buf):
  fs.append(f.astype('i')+n)
  vs.append(attr['POSITION']);js.append(attr['JOINTS_0']);ws.append(attr['WEIGHTS_0']);n+=len(vs[-1])
 models.append((np.vstack(vs),np.vstack(js).astype('i'),np.vstack(ws),np.vstack(fs)))
ibm=access(g,b,0).reshape(-1,4,4).transpose(0,2,1)
for a,seq in frames(*vm):
 samples=[]
 for w in seq:
  tr=np.ascontiguousarray((w@ibm).astype('f'))
  samples.append([fn(tr.ctypes.data,v.ctypes.data,j.ctypes.data,t.ctypes.data,len(v),f.ctypes.data,len(f),1-k)/(320*180) for k,(v,j,t,f) in enumerate(models)])
 arr=np.array(samples)
 assert arr.max()<=1/3,(a,arr.max())
 if a=='draw':assert arr[0].max()==0
 if a=='away':assert arr[-1].max()==0
 print(a,arr.max(0).round(3),arr.argmax(0),arr[0].round(3),arr[-1].round(3))
