actions=['idle','walk','run','knead','carry','carry-run','aim','throw','throw-big','hit','fall-back','fall-front','up','up-front','dizzy','dodge','slide','glad','glad-2','sad','sad-2']
mf=[]
for name in actions:
    for fr,az,el in zip([.09,.28,.49,.68,.9],[10,59,-28,167,-75],[10,3,7,32,1]):
        mf.append((name,round(fr*acts[name].frame_range[1]),az,el))
for j in range(3):proof('motion%d'%j,mf[j*35:j*35+35],5,245,244)
proof('play',[('run',f,a,33) for f,a in [(1,180),(5,200),(10,130),(14,152)]]+[('aim',1,168,31),('throw',9,196,35),('walk',10,-6,27),('carry-run',4,182,28)],4,194,180,102)
