# Pixel storage rectangles, including 4px extrusion on each side.
R=dict(wall=(0,0,492,400),crag=(492,0,758,286),bank=(758,0,1024,286),
 horn=(492,286,654,448),moss=(654,286,812,448),slab=(812,286,1024,448),
 thicket=(0,400,428,828),end=(428,400,492,448),vine=(428,448,790,648),
 rose=(790,448,1024,680),deck=(428,648,790,828),leaf=(790,680,908,828),
 bud=(908,680,1024,764),fern=(908,764,1024,828),
 beam=(0,828,362,902),rail=(0,902,362,956),edge=(0,956,362,1024),
 rope=(362,828,564,898),letter=(362,898,564,966),rim=(362,966,564,1024),
 shaft=(564,828,688,1024),fgate=(688,828,904,938),fwall=(904,828,1024,914),
 fend=(904,914,960,1000),frock=(960,914,1024,976),
 fdeck=(688,938,840,976),fpost=(840,938,874,1024),fside=(874,1000,1024,1024),
 fwood=(688,976,840,1024),ftop=(874,938,904,1000),fstone=(960,976,1024,1000))
def uv(key,x,y):
 a,b,c,d=R[key]
 return (a+4.5+(c-a-9)*x,b+4.5+(d-b-9)*y)
# Keep distance shells in the lower left. The thicket repeats across shorter
# sections, freeing a wider base colour projection for the 30 m gate.
for k in ('beam','rail','edge','rope','letter','rim','shaft'):
 a,b,c,d=R[k];R[k]=(a+336,b,c+336,d)
for k in ('fdeck','fpost','fside','fwood','ftop','fstone'):
 a,b,c,d=R[k];R[k]=(a-688,b,c-688,d)
R.update(thicket=(0,400,428,646),fgate=(0,646,428,828),fwall=(0,828,164,938),fend=(164,828,244,938),frock=(244,828,336,908),frtop=(244,908,336,938))
