"""Optional standalone readback, run with python3 validate.py."""
from asset import *
def check(path=output):
 s=GLB(path);source0=GLB()
 assert list(s.anim)==list(lengths)
 assert s.buf[:669092]==source0.buf[:669092]
 for k in ('meshes','nodes','skins','textures','images','materials'):
  assert s.g[k]==source0.g[k]
 for n in lengths:
  t=times(n);ts=s.frames[n]
  assert np.max(abs(t-ts))<2e-5 and np.diff(ts).min()>0
  assert abs(ts[-1]/30-lengths[n]/30)<1e-6
  assert all((b,'rotation') in s.anim[n] for b in Bones)
  ds=[]
  for (b,p),v in s.anim[n].items():
   assert np.isfinite(v).all()
   if p!='rotation':continue
   assert np.max(abs(norm(v,axis=1)-1))<1e-5
   d=np.sum(v[:-1]*v[1:],axis=1)
   idx=np.argmin(d)
   ds.append((round(2*degrees(np.arccos(min(1,d[idx])))),b,float(t[idx+1])))
  print(n,len(ts),'keys. Peak joint turn',max(ds))
  def state(time):
   i=np.argmin(abs(ts-time))
   assert abs(ts[i]-time)<2e-5
   return s.pose(n,i)
  def end(time):
   f=state(time)
   return f.p['ruler']+6.4*f.r['ruler'][:,2]
  if 'rule' in n:
   for h in events[n]:
    print('  landing',h/30,end(h).round(4))
    assert abs(end(h)[2]-.031)<1e-4
   assert norm(end(events[n][0])-V(0,-9.5,.031))<.0001
   if n=='rule':assert norm(end(66)-end(45))<.0001
  if 'level' in n:
   assert norm(end(13.5)-end(26.4))<.0001
   assert abs(norm(end(34.5)[:2])-5.4)<.0001
   for j,target in [(13.5,105),(34.5,-28)]:
    v=state(j).r['ruler'][:,2];a=degrees(atan2(v[0],-v[1]))
    print('  yaw',round(a,4),'tip',end(j).round(3))
    assert abs(a-(1 if n.startswith('up-') else -1)*target)<.001
   for j in t[(t>=13.5)&(t<=34.5)]:assert abs(end(j)[2]-1.2)<.0001
  if n.endswith('plumb'):
   assert norm(end(9)-end(20.4))<.0001
   assert norm(end(27.3)-V(0,-6.4,1.2))<.0001
   print('  thrust',end(27.3).round(4))
   for key,v in s.anim[n].items():
    assert np.array_equal(v[np.argmin(abs(ts-26.4))],s.anim[n+'-parried'][key][0])
 print('Verified',len(s.anim),'actions.')
if __name__=='__main__':check()
