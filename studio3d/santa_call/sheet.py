import sys
from PIL import Image
o=sys.argv[1];cols=int(sys.argv[2]);fs=sys.argv[3:];w=360;h=640
im=Image.new('RGB',(w*cols,h*((len(fs)+cols-1)//cols)))
for i,f in enumerate(fs): im.paste(Image.open(f's_{float(f):05.2f}.png').resize((w,h),Image.LANCZOS),((i%cols)*w,(i//cols)*h))
im.save(o)
