saved=wt.copy()
def footbind(f,g):
 wt[:]=saved
 for s in [1,-1]:
  sel=mark('foot'+side(s))
  x,y,z=xyz.T
  a=(f-.03*np.clip((.125-abs(x))/.095,0,1))*sel*np.clip(1.03+y*1.19+z*.41,.66,1.15)
  b=(g-.04*np.clip((.115-abs(x))/.095,0,1))*sel
  wt[:]*=(1-a-b)[:,None]
  wt[:,bones.index('leg1'+side(s))]+=a;wt[:,1]+=b
 limit()
footbind(.24,.29)
