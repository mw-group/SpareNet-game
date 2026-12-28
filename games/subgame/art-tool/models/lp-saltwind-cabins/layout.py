# Pixel cells shared between the UV writer and the texture bake, upper left origin.
cells={'dash':(0,0,560,244),'map':(560,0,464,130),'crank':(560,130,464,130),'oak':(560,260,464,130)}
for i in range(3):
    cells['wing'+str(i)]=(0,244+260*i,512,260)
    cells["rail"+str(i)]=(512,244+260*i,48,260)
    cells['root'+str(i)]=(824,658+44*i,200,44)
    cells['cap'+str(i)]=(824,390+56*i,200,56)
for i in range(4):
    cells['motor'+str(i)]=(560,390+158*i,264,158)
cells.update(fan=(824,558,100,100),tail=(924,558,100,100),
    leather=(824,790,200,50),bronze=(824,840,200,52),cream=(824,892,200,44),
    wood=(938,936,86,88))
for i in range(3):cells["hinge"+str(i)]=(824+38*i,936,38,88)
padding=6
def uv(tag,u,v):
    if tag.startswith("rail"):u,v=v,u
    x,y,w,h=cells[tag]
    assert -0.001<=u<=1.001 and -.001<=v<=1.001,(tag,u,v)
    return ((x+padding+u*(w-2*padding))/1024,1-(y+padding+v*(h-2*padding))/1024)
# Photo-space coordinates for the dial board
def panel(x,y):
    return uv('dash',(x-278)/980,(y-150)/430)
