from portrait import *
from hair import *
from silk import *
from anatomy import *
from relics import *
def sculpt():
    b,e,h,l,knot=meshes=[Mesh(n) for n in ('body','eyes','hair','lamp','cord')]
    end,temple=portrait(b,e)
    neck=throat(b,end,temple)
    b.snapshot("throat")
    T=bodice(b,neck)
    skirt(b,T[-1])
    for k,s in sides.items():
        inner=sleeves(b,T,k,s)
        hands(b,k,s,inner)
        feet(b,k,s)
    ribbons(b);hair(h,b);lantern(l);seal(knot)
    from finish import relax
    relax(b)
    for m in meshes:
        # Blender's glTF writer drops weights below 0.0001. Match its
        # normalisation before evaluating the motion and making the proofs.
        m.w=[weights({k:w for k,w in ws.items() if w>.0001}) for ws in m.w]
        m.snapshot()
    print('total',sum(len(m.f) for m in meshes))
    return meshes

