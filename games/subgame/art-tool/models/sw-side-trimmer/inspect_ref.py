import sys
sys.path.insert(0,"refs")
from reader import *
from proof import draw
a=GLB('refs/sw-trimmer.glb')
p=a.pose("snips",0)
G=np.array([[-1.,0,0],[0,0,1],[0,1,0]])
for i,id in enumerate(a.sk['joints']):
    n=a.nodes[id]['name']
    m=a.world[id]@a.B[i]
    print(n, np.round(a.loc(n)*1000,2),'bind',np.round(G@np.linalg.inv(a.B[i])[:3,3]*1000,3))
    if n not in ('root',):print(np.round(G@m[:3,:3]@G.T,4))
im=Image.new('RGB',(1920,1280),(204,200,191))
for i,(n,t) in enumerate([('snips',0),(None,0)]):
    p=a.pose(n,t)
    for j,ang in enumerate([(0,0),(90,0),(180,0),(12,23)]):
        tile=draw(p,a.F,a.UV,a.atlas,(480,640),ang,antialias=2)
        im.paste(tile,(j*480,i*640),tile)
im.save('tmp/ref.png')
