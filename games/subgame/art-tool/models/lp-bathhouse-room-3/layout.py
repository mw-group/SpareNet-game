# Atlas pixel coordinates from upper left. Each panel is authored from v=0 to 1.
N=2048
panels={'deck':(7,7,1062,2034)}
for i in range(9):panels['t'+str(i)]=(1083+(i%3)*320,7+(i//3)*338,306,324)
panels.update({
 # roof rolls / kiln stamp / granite / cast end-grain
 'tile':(1083,1021,158,654), 'medal':(1083,1689,158,90),
 'rock':(1083,1793,158,86), 'foot':(1083,1893,158,148),
 'wood':(1255,1021,174,600), 'rail':(1443,1021,132,600),
 'cross':(1589,1021,118,288), 'rope':(1589,1323,54,298),
 'trim':(1657,1323,50,298),
 'bucket':(1721,1021,320,204), 'clay':(1721,1239,320,174),
 'soil':(1721,1427,86,86), 'hems':(1821,1427,103,96),
 'brass':(1938,1427,103,96), 'cap':(1721,1527,86,94),

 'fascia':(1255,1635,456,76), 'band':(1725,1635,316,76),
 'leaf':(1255,1725,107,174), 'leaf2':(1376,1725,107,174),
 'green':(1255,1913,100,128), 'shade':(1369,1913,114,128),
})
for i in range(3):
 panels['roll'+str(i)]=(1497+182*i,1725,166,148)
 panels['flower'+str(i)]=(1497+182*i,1887,166,154)
for i in range(3):panels['rolled'+str(i)]=(1821+78*i,1537,64,84)
for k,(x,y,w,h) in panels.items():
 assert x>=5 and y>=5 and x+w<=N-5 and y+h<=N-5,(k,x,y,w,h)
 for l,(a,b,c,d) in panels.items():
  assert k==l or x+w+12<=a or a+c+12<=x or y+h+12<=b or b+d+12<=y,(k,l)
def uv(k,u,v):
 x,y,w,h=panels[k]
 return ((x+.5+(w-1)*u)/N,1-(y+.5+(h-1)*v)/N)
X0,X1=-3.396,3.496
OUTBOARD=-3.454
Y=6.596
poles=[-5.6,-1.9,1.9,5.6]
# each row in reference order
racks=[ [(-5,0),(-4.3,4),(-2.7,5),(-1.2,3),(-.55,2),(.3,0),(2.5,6),(3.2,8),(4.1,1),(4.9,2)],
        [(-5,0),(-4.3,7),(-3.4,6),(-2.7,8),(-.55,0),(.3,2),(1.1,4),(2.5,0),(4.1,3),(4.9,6)] ]
