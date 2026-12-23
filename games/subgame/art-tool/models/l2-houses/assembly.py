from preview import *
bg=Image.new('RGB',(1420,850),'#f2e9d9')
for i,(k,angle,tilt,W,H,pts,L,pos) in enumerate([('winder',18,13,570,850,[('wheel',(0,-3.35,14.3))],None,(0,0)),('pump',64,12,615,428,[('beam',(0,.10,4.3))],None,(665,0)),('house-a',0,0,852,410,None,(-2.62,2.87,0,2.65),(565,433))]):
 a=draw(k,angle,tilt,W,H,parts=pts,limits=L);bg.paste(a,pos,a)
bg.save('tmp/join.png')
