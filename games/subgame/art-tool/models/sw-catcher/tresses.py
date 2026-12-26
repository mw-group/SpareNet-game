"""Comb the hair against the occiput after flattening its UV pattern.
All the original face loops, UVs, attachment points and weights are retained.
The first and eighth rails form the two visible edges in the front view.
"""
import numpy as np

def comb(me):
    hair=np.array([v.co[:] for v in me.vertices[-98:]])*1000
    hair=hair.reshape(7,14,3)
    # Depth in mm at each rail, from the near edge across the nape to the far edge,
    # and back over the outside. The two wings lie each side of the nape.
    hair[:,:,1]=[
        [ 83,130,173,208,208,173,128, 94,163,203,224,227,208,157],
        [ 91,130,151,189,189,149,127, 91,177,219,249,244,223,166],
        [139,138,156,179,177,163,142,134,197,230,257,254,231,194],
        [155,144,163,181,183,162,144,165,204,236,257,261,232,196],
        [164,161,167,175,172,168,162,171,205,227,247,251,236,210],
        [184,180,186,198,196,194,186,195,224,239,251,254,239,215],
        [212,202,219,218,224,208,193,219,231,261,241,238,245,228]]
    hair[1,1,0]=103
    hair[0,1,0]=88
    hair[0,6,0]=-92
    hair[0,13,0]=107
    hair[1,13,0]=123
    hair[3,6,0]=-120
    hair[3,13,0]=131
    hair[0,1:7,2]=[1743,1744,1750,1750,1744,1743]
    hair[0,8:,2]=[1768,1771,1780,1777,1772,1766]
    # Draw a few distinct points out of the hem of the fall.
    hair[-1,:,2]=[1142,1085,1125,988,1109,1135,1065,1171,1121,1056,1117,1076,1125,1093]
    hair[-1,:,0]=[94,82,57,32,6,-33,-67,-77,-60,-39,0,28,58,86]
    hair[-2,1,0]=94
    for v,co in zip(me.vertices[-98:],hair.reshape(-1,3)):
        v.co=co*.001
    me.update()
