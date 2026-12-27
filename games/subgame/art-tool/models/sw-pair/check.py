import sys
sys.path.insert(0,'refs')
from action import *
from forms import Figure
def within(p,n,s):
 for t in range(0,lengths[n],s):
    f=pose(p,n,t)
    if n.startswith('walk'):
        print(t,'leg',float(max(f.errors['legL'],f.errors['legR'])),f.pos('legR').round(2),f.pos('footR').round(2))
    elif n in ('stand','held','hangs'):
        print(n,t,p.name,'hips',np.round(f.pos('hips')*p.scale,3),'hands',*[np.round(f.pos('grip'+k)*p.scale,3) for k in sides],'cuff',np.round((f.pos('hand'+('L' if p.L else 'R'))-.025*f.rot('fore'+('L' if p.L else 'R'))@rest['fore'+('L' if p.L else 'R')][1][:,0])*p.scale,3))
if __name__=='__main__':
 for p in [Figure(True),Figure(False)]:
    within(p,'walk',2);within(p,'stand',60);within(p,'hangs',60)
