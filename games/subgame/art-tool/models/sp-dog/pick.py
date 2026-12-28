from posed import *
m=painted(True)
sheet=Image.new("RGB",(1680,8*205),(255,240,220))
for j,(name,fs,ang,up) in enumerate([
 ('knead',[5,9,14,17,21,24,27,30,33],-25,12),
 ('throw',[2,4,6,7,8,9,10,12,15],-28,10),
 ('fall-back',[4,6,8,10,12,14,16,18,21],32,16),
 ('fall-front',[2,4,6,8,10,12,14,16,20],55,12),
 ('dizzy',[1,6,11,17,22,28,35,44,53],-14,10),
 ('run',[0,1,3,5,7,9,11,13,14],-56,11),
 ('glad',[0,4,6,8,11,13,17,21,39],21,9),
 ('sad',[0,5,12,23,27,35,47,61,75],-8,8)]):
    for i,f in enumerate(fs):
        pic=draw(m,pose(m,name,f),ang,up,186,205,tint=(243,46,51))
        sheet.paste(pic,(i*186,j*205),pic)
        ImageDraw.Draw(sheet).text((i*186,j*205),str(f),fill='#523124')
sheet.save('tmp/choices.png')
