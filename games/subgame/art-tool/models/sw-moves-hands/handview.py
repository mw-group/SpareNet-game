from PIL import Image
im=Image.open('tmp/hands.png')
o=Image.new('RGB',(1920,6*142),'#273846')
for i in range(12):
 for j in range(6):
    x,y=420*i+210,462*j+231
    tile=im.crop((x-120,y-106,x+120,y+106)).resize((159,141),Image.Resampling.LANCZOS)
    o.paste(tile,(160*i,142*j),tile.getchannel('A'))
o.save('tmp/view-hands.png')
