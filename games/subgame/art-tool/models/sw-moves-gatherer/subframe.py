from review import *
def sample_gltf(fin,n,t):
 return fin.decode(n,len(times(n)),times(n),np.asarray(t))
if __name__=='__main__':
 fin=File(output)
 for n in duration:
  T=np.arange(0,duration[n]+.1,.25)
  V=sample_gltf(fin,n,T)
  lo=np.array([geometry(M)[:,2].min() for M in V])
  tip=np.linalg.norm(place(V,'bundle3',anchor)-anchor,axis=1)
  print(n,'floor min',round(float(lo.min()),3),'f',T[lo.argmin()],'tip',round(float(tip.max()),3),'f',T[tip.argmax()])
  if n in contacts:
   a,z=contacts[n]
   crosses=[]
   for i,t in enumerate(T):
    if a-4<t<z+2:
     hits=crossings(geometry(V[i]))
     if len(hits):crosses.append((float(t),len(hits),names[m.faces[hits[0,1],0]]))
   if crosses:print(crosses)
