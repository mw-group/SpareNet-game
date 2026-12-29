# Each cell reserves ten texels of edge dilation on all four sides.
cells={}
def row(x,y,h,s):
    for tok in s.split():
        key,w=tok.split('/');w=int(w)
        cells[key]=[x+10,y+10,w-20,h-20];x+=w
    assert x<=4096 and y+h<=4096,(x,y)
row(0,0,1200,'diagram/1984')
row(0,1200,988,'top/1984')
row(0,2188,860,'glass/1584')
row(1584,2188,410,'pot/400')
row(1584,2598,220,'soil/400')
row(1584,2818,230,'leaf/400')
row(0,3048,1048,'sea/1016 shade/968')
row(1984,0,1192,'enamel/1096 iron/1016')
row(1984,1192,848,'bone/1096 slate/1016')
row(1984,2040,680,'steel/860 reel/668')
row(3512,2040,284,'drawer/584')
row(3512,2324,396,'file/584')
row(1984,2720,604,'vinyl/624 back/576 red/740')
row(3924,2720,166,'gauge/172')
row(3924,2886,150,'hub/172')
row(3924,3036,146,'lock/172')
row(3924,3182,142,'drain/172')
row(1984,3324,394,'crt/548 rubber/584 nickel/564 paper/416')
row(1984,3718,152,'rim/896 edge/700 grill/516')
row(1984,3870,114,'ochre/690 redrim/436 void/582 band/404')
row(1984,3984,112,'lip/808 bark/410 key/310 brass/292 lamp/146 seal/146')
