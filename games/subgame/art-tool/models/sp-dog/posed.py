from review import *
def painted(jpg=True):
    m=scene()
    m.img=np.array(Image.open('tmp/biscuit.jpg' if jpg else 'tmp/map.png'))[::-1]
    loadmoves(m)
    return m
if __name__=='__main__':
    m=painted()
    poses(m)
    poses(m,[('idle',2,-22,11),('walk',20,60,10),('run',7,55,10),('carry',44,68,11),('carry-run',7,-45,16),('aim',8,-40,10),('throw',8,34,10),('throw-big',37,-31,12),('fall-back',7,32,10),('fall-front',10,52,10),('glad-2',32,-28,10),('glad',6,40,10),('sad',46,20,6),('sad-2',11,-15,4),('hit',2,10,6)],'tmp/p2.png')
