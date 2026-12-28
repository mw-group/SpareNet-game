from poses import sequence
from PIL import Image,ImageDraw
im=Image.new('RGB',(300*9,331*7),(243,218,198));d=ImageDraw.Draw(im)
for j,key in enumerate(sequence):
    for i in range(3):
        ob=Image.open('tmp/'+key+str(i)+'.png').resize((300,327),Image.Resampling.LANCZOS)
        x=(j%3*3+i)*300;y=j//3*331
        im.paste(ob,(x,y),ob);d.text((x+4,y+4),key,fill=(65,35,25))
im.resize((1800,1545)).save('tmp/poses.jpg',quality=95)
