"""Atlas coordinates, absolute pixels. Positive V goes down the design board."""
families=['clover','pepper','walnut']
panels={}
for i in range(3):
    y=i*266
    for k,x,v,w,h in (('nose',6,6,332,254),('wing',350,6,380,149),('under',350,167,380,93),
                      ('taper',742,6,276,108),('rudder',742,126,134,134),
                      ('plane',888,126,130,76),('low',888,214,130,46)):
        panels[k+str(i)]=(x,y+v,w,h)
    panels['blade'+str(i)]=(592,804+i*75,426,63)
panels.update(bulk=(6,804,170,170),rib=(6,986,170,32),wheel=(188,804,170,170),rubber=(188,986,170,32),
              hub=(370,804,148,148),leg=(370,964,210,54),cuff=(530,804,50,148))
def uv(key,u,v):
    x,y,w,h=panels[key]
    return ((x+u*w)/1024,1-(y+v*h)/1024)
