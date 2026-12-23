plates=[
('lantern',(-10,7),(112,17)),
('hand',(26,16),(-116,17)),
('key',(24,72,-13),(-40,35,6)),
('watch',(-4,64,0),(145,38,10)),
('glove',(26,64,-1),(-54,28,8)),
('train',(52,19),(-133,31)),
('glasses',(-18,62,1),(132,26,1)),
('score',(-8,68),(149,33)),
('ticket',(12,64),(-34,31)),
('photo',(-9,6),(143,14)),
('sign',(8,6),(-43,16)),
('ball',(-16,13),(101,25)),
('shoes',(18,46),(-131,21)),
('hat',(41,21),(-130,29))]
start(1600,2650)
scene.cycles.samples=24
rect(0,0,1600,159,dark)
rect(0,151,1600,3,ochre)
def folio(x,y,s):
    for i in range(-3,4):
        a=i*.324
        w=.15
        points=[(0,0,0)]+[(s*r*sin(q),s*r*cos(q),0) for r,q in [(1-.081*abs(i),a-w), (1.024-.081*abs(i),a),(1-.081*abs(i),a+w)]]
        data=bpy.data.meshes.new('Ray')
        data.from_pydata(points,[],[[0,1,2,3]])
        place(data,x,y,100,ochre)
    rect(x-s*.55,y+4,s*1.1,3,ochre,110)
folio(86,102,60)
label(163,67,'NIGHT PORTER',51,silk,1.17)
label(165,111,'THE HOTEL BELVEDERE',20,silk,1.36)
label(1539,66,'PERSONAL EFFECTS',27,silk,1.18,'RIGHT')
label(1539,105,'14 MODELS    /    UNLIT COLOUR',18,silk,1.11,'RIGHT')
rect(0,159,1600,2491,card)
for i,(name,a,b) in enumerate(plates):
    x=48+i%2*777;y=180+i//2*349
    if i%2==1:rect(x-26,y+18,1.8,309,paper,20)
    if i>=2:rect(x,y,726,2,paper,20)
    label(x+7,y+32,'%02d'%(i+1),21,chalk,1.05)
    rect(x+47,y+22,2,19,ochre,50)
    label(x+64,y+32,'np-'+name,27,dark,1.04)
    for j,p in enumerate((a,b)):show(name,x+183+j*365,y+191,332,264,*p)
rect(50,2627,1500,2,ochre,20)
render('out/sheet.png')
