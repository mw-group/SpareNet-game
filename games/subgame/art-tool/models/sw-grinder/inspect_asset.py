import struct,json
def glb(path):
 f=open(path,'rb');f.seek(12); n,t=struct.unpack('<II',f.read(8)); g=json.loads(f.read(n)); f.read(8);return g,f.read()
if __name__=='__main__':
 g,b=glb('refs/sw-hero.glb');print(g['skins'])
 for i,n in enumerate(g['nodes']):print(i,n)
