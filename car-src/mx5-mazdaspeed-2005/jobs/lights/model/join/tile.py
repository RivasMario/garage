import sys;from PIL import Image
o,*f=sys.argv[1:];I=[Image.open(x).convert('RGB') for x in f];w,h=I[0].size;c=2;im=Image.new('RGB',(w*c,h*((len(I)+1)//2)));[im.paste(p,(w*(i%c),h*(i//c))) for i,p in enumerate(I)];im.save(o,quality=88)
