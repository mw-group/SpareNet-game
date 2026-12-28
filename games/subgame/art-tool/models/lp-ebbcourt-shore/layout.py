# Rectangular swatches. Coordinates include the painted bleed, 6 pixels per side.
cells={}
def row(y,h,*items):
    x=0
    for name,w in items:
        cells[name]=x,y,w,h
        x+=w
    assert x==1024
row(0,216,('roof',454),('wall',386),('third',62),('second',60),('first',62))
row(216,94,('red',370),('leaf',304),('bark',350))
row(310,94,('aqua',370),('shade',304),('nut',96),('cask',164),('cut',90))
row(404,214,('stone',464),('sail',240),('post',160),('mast',160))
row(618,106,('deck',320),('deck2',320),('log',260),('line',124))
row(724,98,('timber',372),('cream',278),('dark',374))
row(822,102,('strake',420),('boards',376),('belly',228))
row(924,100,('keel',420),('boards2',376),('rail',228))
