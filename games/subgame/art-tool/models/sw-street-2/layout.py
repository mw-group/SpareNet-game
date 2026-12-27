# The two angles per GLB share a panel.
rows=[
(495,[('sheet',380,4,4,152,7),('sheet-short',585,6,9,141,-14),('sheet-small',635,5,3,147,12)]),
(491,[('housescale',900,68,12,231,23),('bell',700,78,5,243,-15)]),
(406,[('horn',785,23,8,127,8),('board',320,7,2,144,12),('chute',495,20,51,217,-35)]),
(355,[('landgate',830,4,6,51,20),('lasts',770,3,11,151,24)]),
(351,[('grindstone',800,15,27,201,13),('hand',800,52,54,258,20)])]
def boxes(far):
    y=0
    for h,items in rows:
        h=round(h*.72) if far else h
        x=0
        for name,w,*ang in items:
            yield name+('-far' if far else ''),x,y,w,h,ang
            x+=w
        y+=h
def height(far):return sum(round(h*.72) if far else h for h,it in rows)
def cells(far):
    for name,x,y,w,h,ang in boxes(far):
        for j in range(2):
            stack=name.split('-far')[0] in ('sheet-small','lasts','grindstone','hand')
            if stack: yield name,x+w/2,y+(h-44)*(.25+.5*j)+9,w-35,(h-44)*.46,*ang[2*j:2*j+2]
            else:yield name,x+w*(.25+.5*j),y+(h-44)*.5+8,w*.46,h-60,*ang[2*j:2*j+2]
