from sizes import *
import sys
D={}
def tile(key,x,y,w,h,fn=None):
 D[key]=(x,y,w,h or 104)
S=J=Q=R=None
for l in open("paint.py"):
 if l.startswith("tile(") or l.startswith("for i in range(2):tile") or l.startswith("for i in (0,1):tile"):exec(l.split(",")[0]+","+l.split(",")[1]+","+l.split(",")[2]+","+l.split(",")[3]+","+l.split(",")[4]+",None)")
def unpack(f):
 b=open(f,'rb').read();L=struct.unpack_from('<I',b,12)[0];d=json.loads(b[20:20+L]);data=b[28+L:]
 for n,v,i in read(f):
  p=d['meshes'][n['mesh']]['primitives'][0];a=d['accessors'][p['attributes']['TEXCOORD_0']];buf=d['bufferViews'][a['bufferView']]
  t=np.frombuffer(data,dtype='f',offset=buf['byteOffset'],count=a['count']*2).reshape(-1,2)*1024
  yield n,v[i],t[i]
if __name__=='__main__':
 for f in sys.argv[1:]:
  for n,P,T in unpack('out/'+f+'.glb'):
   e,g=(P[:,1:]-P[:,:1]).transpose(1,0,2)
   h,k=(T[:,1:]-T[:,:1]).transpose(1,0,2)
   area=np.linalg.norm(np.cross(e,g),axis=1)
   px=np.sqrt(abs(h[:,0]*k[:,1]-h[:,1]*k[:,0])/np.maximum(1e-8,area))
   under=(px<69.99)&(P[:,:,2].max(1)>0)
   print(f,n, 'lowest density',min(px),'bad',sum(under))
   counts={}
   for i in np.where(under)[0]:
    a,b=T[i].mean(0)
    k=next((key for key,(x,y,w,t) in D.items() if x<=a<x+w and y<=b<y+t),'?')
    counts[k]=counts.get(k,0)+1
    if counts[k]>3:continue
    print(k,round(float(px[i]),1),P[i].mean(0).round(2),T[i].round().astype(int).ravel())
