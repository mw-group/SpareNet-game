"""Face poses shared between approval and production renders."""
from render import printsheet
samples=[
 ('',0,0,1), ('',0,-32,3), ('',0,61,4), ('',0,90,1),
 ('idle',1,0,4),('idle',26,-15,3),('idle',51,4,5),('idle',20,-4,4),
 ('walk',0,6,3),('walk',16,3,5),('run',2,4,6),('run',12,-10,7),
 ('aim',0,-23,4),('glad',18,-11,5),('glad-2',8,3,16),('carry',2,-12,2),
 ('dizzy',1,6,13),('dizzy',14,6,4),('sad',0,0,0),('sad',12,3,7),
 ('sad',24,-7,14),('sad-2',14,4,9),('fall-back',5,6,4),('slide',5,6,8),
 ('knead',6,0,10),('knead',29,-24,0),('up-front',15,23,9),('hit',8,32,0)]
def review(draft):
    printsheet(draft,samples,4,460,380,'tmp/details',5,props=False,portrait='face')

pairs=[('idle',4,-9,5),('walk',20,6,6),('run',3,-16,9),('aim',4,-27,5),
       ('sad',11,7,5),('dizzy',5,-7,7)]
def proof(base,path):
    for prefix,file in [('before',base),('after',path)]:
        printsheet(file,[('',0,0,1)],1,1420,1600,'tmp/'+prefix+'-face',12,props=False,portrait='face')
        printsheet(file,pairs,3,720,650,'tmp/'+prefix+'-poses',9,props=False,portrait='face')
