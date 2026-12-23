import json,struct
def read(path):
 data=open(path,'rb').read()
 size=struct.unpack_from('<I',data,12)[0]
 return json.loads(data[20:20+size]),data[28+size:]
if __name__=='__main__':
 g,b=read("refs/hero.glb")
 print(g.keys())
 for i,n in enumerate(g['nodes']):print(i,n)
 for m in g['meshes']:
  print(m['name'],len(m['primitives']))
  for p in m['primitives']:
   a=g['accessors'][p['attributes']['POSITION']]
   print(p,a)
 print(g['materials'],g['skins'])
 for a in g['animations']:
  print(a['name'],len(a['channels']),g['accessors'][a['samplers'][0]['input']])
