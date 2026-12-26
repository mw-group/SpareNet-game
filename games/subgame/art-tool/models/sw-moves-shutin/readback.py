from asset import *
from actions import *
class File:
    def __init__(self):
        self.g,self.b=load('out/sw-moves-shutin.glb')
        self.clips={a['name']:a for a in self.g['animations']}
    def __call__(self,n,t):return decode(channels(self.clips[n],t,self.g,self.b))
if __name__=='__main__':
    movie=File()
    for n,d in DUR.items():
        mx=0
        for t in range(0,d+1,2):
            f=movie(n,t); e=act(n,t)
            mx=max(mx,*[np.linalg.norm(m.skin(f)-m.skin(e),axis=1).max() for m in meshes])
        print(n,mx)
    from speeds import test
    test(movie)
