# Suggested viewing directions in Blender. Zero is -Y, 180 is +Y.
WIDTH,HEIGHT=1600,2500
views={}
labels={}
def panel(k,x,y,w,h,angles,stack=False):
    labels[k]=(x+w/2,y+h-42)
    body=h-82
    if stack:
        pair=[(x+w*.5,y+body*.27+13,w-64,body*.47),(x+w*.5,y+body*.774+8,w-68,body*.442)]
    else:
        pair=[(x+.28*w,y+body*.5+13,w*.503,body*.911),(x+.767*w,y+body*.515+16,w*.38,body*.735)]
    views[k]=[(xy,ab) for xy,ab in zip(pair,angles)]
panel('arch',25,135,862,560,[(180,7),(-29,20)],True)
panel('gate',890,135,680,560,[(178,9),(-39,18)])
def row(y,h,cols):
    w=1536/len(cols)
    for i,(n,angles) in enumerate(cols):panel(n,32+i*w,y,w,h,angles)
row(716,312,[('arrow-l',[(185,6),(32,24)]),('sticky',[(14,9),(142,18)]),('arrow-r',[(175,6),(-32,24)])])
row(1035,312,[('stamp',[(180,77),(218,33)]),('star',[(19,10),(231,21)]),('parcel',[(-25,21),(136,34)])])
row(1375,293,[('windup',[(16,12),(209,29)]),('axle',[(-51,17),(104,12)])])
row(1671,294,[('flyer',[(36,50),(217,27)]),('crane',[(-29,16),(118,19)])])
panel('lens',30,2000,542,455,[(133,51),(42,23)],True)
for j,n in enumerate(['pan','pan2','pan3']):
    panel(n,579+j*331,2000,331,455,[(9,43),(192,18)],True)
