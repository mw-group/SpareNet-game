import numpy as np,json,struct,glob,io
from PIL import Image
class Glb:
 def __init__(s,f):
  a=open(f,'rb').read(); n=struct.unpack_from('<I',a,12)[0]
  s.j=json.loads(a[20:20+n]);s.b=a[28+n:]
 def view(s,i):
  v=s.j['bufferViews'][i];offset=v.get('byteOffset',0)
  return s.b[offset:offset+v['byteLength']]
 def ac(s,i):
  a=s.j['accessors'][i];return np.frombuffer(s.view(a['bufferView']),{5126:'f',5123:'H',5121:'B',5125:'I'}[a['componentType']],count=a['count']*dict(SCALAR=1,VEC2=2,VEC3=3,VEC4=4,MAT4=16)[a['type']],offset=a.get('byteOffset',0)).reshape(a['count'],-1)
 def img(s,i=0):return Image.open(io.BytesIO(s.view(s.j['images'][i]['bufferView'])))
if __name__=='__main__':
 for f in sorted(glob.glob('refs/*glb')):
  g=Glb(f);j=g.j;print(f,[m['name'] for m in j['materials']],[(im['mimeType'],g.img(i).size) for i,im in enumerate(j['images'])])
  for m in j['meshes']:
   for p in m['primitives']:
    a=g.ac(p['attributes']['POSITION'])
    print(m.get('name'),len(a),len(g.ac(p['indices']))//3, a.min(0).round(4),a.max(0).round(4))
  print('anims',[a['name'] for a in j.get('animations',[])])
  for i,m in enumerate(j['nodes']):
   if 'mesh' not in m and 'hero' not in f:continue
   print(i,m.get('name',''),m.get('mesh',''),*[np.array(m[k]).round(3).tolist() for k in ['translation','rotation','scale'] if k in m])
