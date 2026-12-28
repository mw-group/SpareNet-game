import json, struct, numpy as np
def read(p):
 b=open(p,"rb").read()
 n=struct.unpack_from("<I",b,12)[0]
 j=json.loads(b[20:20+n])
 return j,b[28+n:]
def acc(j,b,i):
 a=j["accessors"][i];v=j["bufferViews"][a['bufferView']]; n=a['count']
 return np.frombuffer(b,{5126:'<f4',5123:'<u2',5121:'u1',5125:'<u4'}[a['componentType']],n*dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)[a['type']],v.get("byteOffset",0)+a.get("byteOffset",0)).reshape(n,-1)
if __name__=='__main__':
 j,b=read("refs/sp-moves.glb")
 print(j.keys())
 for i,n in enumerate(j['nodes']):print(i,n["name"],np.round(n.get("translation",[]),3),n.get("children",[]),np.round(n.get("rotation",[]),2))
 print('joint coords')
 s=j['skins'][0]
 for k,m in zip(s["joints"],acc(j,b,s["inverseBindMatrices"])):print(k,j['nodes'][k]['name'], np.round(np.linalg.inv(m.reshape(4,4).T)[:3,3]*[1,1,-1],4)[[0,2,1]])
 for a in j['animations']:
  t=acc(j,b,a['samplers'][0]['input']);print(a['name'],len(a['channels']),len(t),t.min(),t.max())
