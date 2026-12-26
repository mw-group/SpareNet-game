from render import *
from house import *
pic=Image.new('RGB',(1420,1510),paper)
for i,k in enumerate(['slates-a','slates-b','slates-gone','eave']):
    a=parts(k)
    pic.paste(render(a,(960,254),localview(-4,56 if i<3 else -28)),(0,i*254))
    pic.paste(render(parts(k+'-far'),(450,200),localview(-4,46 if i<3 else -28)),(960,i*254))
pic.paste(render(parts('weight'),(460,480),localview(20,65)),(0,1020))
pic.paste(render(parts('weight-far'),(360,340),localview(20,65)),(464,1045))
pic.paste(render(parts('ridge'),(571,197),localview(8,29)),(836,1030))
pic.paste(render(parts('beam'),(571,197),localview(-12,-20)),(836,1250))
compare(pic,'close')
