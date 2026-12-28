if mode=='review':
 sheet(False,[(0,4),(180,4),(90,4),(-90,4)],'tmp/elevation.png',1920,1464,2,8)
 sheet(False,[(27,45),(-148,46)],'tmp/distance.png',1600,1200,4,10,True)
 sheet(False,[(0,46),(90,58)],'tmp/over.png',1440,1432,3,6)
if mode=='detail':
 names= args[1:]
 sheet(False,[(0,18),(49,42),(-135,27)],'tmp/detail.png',1440,len(names)*378,1,10)
