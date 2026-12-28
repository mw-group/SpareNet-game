# Atlas, pixels from top left. Each reservation includes a five texel gutter on all sides.
tiles={}
for i in range(4): tiles['paper'+str(i)]=(256*i,0,256,224)
for i in range(3):
    tiles['silk'+str(i)]=(340*i,224,340,224)
    tiles['mat'+str(i)]=(246*i,448,246,246)
    tiles['strap'+str(i)]=(738+64*i,448,64,246)
    tiles['bow'+str(i)]=(488+178*i,694,178,76)
    tiles['tail'+str(i)]=(488+178*i,770,110,98)
    tiles['knot'+str(i)]=(598+178*i,770,68,80)
    tiles['mark'+str(i)]=(488+178*i,868,158,156)
    tiles['lip'+str(i)]=(646+178*i,868,20,156)
for i in range(2):
    tiles['lid'+str(i)]=(244*i,694,244,244)
tiles.update(cord=(930,448,40,246),gold=(970,448,54,154),
             fringe=(970,602,54,92),underside=(0,938,212,86),welt=(212,938,156,86),bottom=(368,938,120,86))
def uv(name,x,y):
    a,b,w,h=tiles[name]
    return ((a+5+(w-10)*x)/1024,1-(b+5+(h-10)*y)/1024)
