if 'check' in args:
 slots=[]
 for b,m in enumerate(['wreck','wreck-far','jetty','jetty-far']):
  for a,(az,el) in enumerate([(24,13),(-79,18),(51,40)]):
   slots.append((m,a*430+5,b*285+5,416,269,az,el))
 render(slots,1290,1140,'compare')
# The proof board is laid out in orthographic views, with space for labels.
rows=[
 [410,('rowboat',1480,[(65,19),(-118,39)])],
 [388,('jetty',1032,[(62,25),(-134,27)]),('jetty-far',448,[(62,25),(-134,27)])],
 [378,('wreck',1032,[(27,18),(-136,22)]),('wreck-far',448,[(27,18),(-136,22)])],
 [370,('net',980,[(14,8),(-145,17)]),('buoy',500,[(-19,6),(148,16)])],
 [335,('trap',816,[(39,18),(-131,26)]),('roll',664,[(32,16),(-152,23)])],
 [438,('tidepost',383,[(-11,6),(138,14)]),('stake',380,[(16,5),(147,12)]),('oar',717,[(70,28),(-113,26)])]]
cells=[];slots=[];y=138
for h,*items in rows:
 x=60
 for name,w,views in items:
  cells.append([name,x,y,w,h,len(meshes[name].polygons)])
  if name=='oar':
   for i,(az,el) in enumerate(views):slots.append((name,x+48,y+74+(h-95)*i/2,w-85,(h-115)/2,az,el))
  else:
   for i,(az,el) in enumerate(views):
    cut=42 if name.endswith('far') else 0
    slots.append((name,x+16+i*w*.5,y+68+cut,w*.5-36,h-104-cut*2,az,el))
  x+=w
 y+=h
H=y+56
json.dump([cells,slots,H],open('tmp/board.json','w'))
render(slots,1600,H,'views',2)
external('sheet.py')
if 'check' in args:
 # Approximate the 60 m swap at 900 display pixels high, 60 degree vertical field of view.
 game=[]
 for i,m in enumerate(['jetty','jetty-far','wreck','wreck-far']):
  for j,(az,el) in enumerate([(5,6),(-71,14),(137,24)]):
   game.append((m,j*210,i*125,208,120,az,el,13.0))
 render(game,630,500,'sixty')
