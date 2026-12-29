import struct,json,sys
def read(path):
 f=open(path,'rb')
 f.seek(12); n=struct.unpack('<I',f.read(4))[0]; f.read(4)
 g=json.loads(f.read(n)); f.read(8)
 return g, f.read()
if __name__=='__main__':
 for path in sys.argv[1:]:
  g,b=read(path)
  print(path,g.keys(),g['scenes'])
  print('skins',[(s.get('name'),s['joints']) for s in g['skins']][:2])
  for i,n in enumerate(g['nodes']):
   if i<5 or i>=38 or 'mesh' in n: print(i,n)
  print([(m['name'],[g['accessors'][p['indices']]['count']//3 for p in m['primitives']]) for m in g['meshes']])
  for a in g.get('animations',[]):
   print(a['name'], len(a['channels']),g['accessors'][a['samplers'][0]['input']])
