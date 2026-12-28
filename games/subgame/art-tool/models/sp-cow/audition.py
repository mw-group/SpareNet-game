from PIL import Image
im=Image.new('RGB',(7*264,10*268),(255,232,207))
for j,key in enumerate(['idle','aim','knead','throw','fall-back','fall-front','dizzy','run','glad','sad']):
    for i in range(7):
        ob=Image.open('tmp/choose'+key+str(i)+'.png').resize((264,268),Image.Resampling.LANCZOS)
        im.paste(ob,(i*264,j*268),ob)
im.resize((1470,2132),Image.Resampling.LANCZOS).save('tmp/choose.jpg',quality=95)
