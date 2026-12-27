"""Verify all channels by decoding the finished binary, then render its skin."""
from audit import *
def readback(dense=False):
 fin=File(output)
 assert list(fin.anim)==list(duration)
 nbytes=original.g['bufferViews'][14]['byteOffset']
 assert fin.bin[:nbytes]==original.bin[:nbytes]
 for k in original.g:
  if k not in ['accessors','bufferViews','animations','buffers']:assert fin.g[k]==original.g[k]
 for k,n in [('accessors',13),('bufferViews',14)]:assert fin.g[k][:n]==original.g[k][:n]
 data={name:fin.decode(name,len(times(name)),times(name)) for name,L in duration.items()}
 controls=np.load('tmp/dense.npz')
 for n,d in data.items():
  error=np.max(abs(d-controls[n]))
  a=data['noose'][78] if n=='snapped' else guard if n=='tether' else idle
  z=guard if n=='tether' else idle
  match=max(abs(a-d[0]).max(),abs(z-d[-1]).max())
  print(n,'matrix',round(error,7),'seams',round(match,7))
  assert error<.00005 and match<.00001
 return data if dense else {n:d[np.mod(times(n),1)==0] for n,d in data.items()}
if __name__=='__main__':
 tag=sys.argv[1] if len(sys.argv)>1 else 'finished'
 D=readback()
 strips(D,tag)
 checkeyes(D)
 debug(D)
