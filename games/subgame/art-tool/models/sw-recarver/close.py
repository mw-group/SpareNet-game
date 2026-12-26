from proof import *
def crop(ms):
 p=Proof(ms,1520,1000)
 for i,(f,a,c,z,r) in enumerate([(idle(0),8,(.0,.25,1.12),112,1190),(idle(0),-65,(.04,.24,1.14),112,1160),(idle(0),-40,(.40,.51,.81),179,1650),(idle(0),20,(-.29,.55,.91),134,1380),(idle(0),180,(0,0,.93),125,847),(idle2(26),65,(0,0,1.00),122,871)]):
    x=i%3*506;y=i//3*500
    p.view(f,x+254,y+278,r,a,0,origin=c,box=(x,y,x+505,y+494))
 p.save('tmp/crop.png')
if __name__=='__main__':crop(prepare())
