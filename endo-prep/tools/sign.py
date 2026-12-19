import sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter
im=Image.open(sys.argv[1]).convert('RGB').resize((1440,810),Image.LANCZOS)
import glob
f=ImageFont.truetype('/System/Library/Fonts/Supplemental/Songti.ttc',52,index=2)
W=400;t=Image.new('L',(W*3,90*3),0);d=ImageDraw.Draw(t);f=f.font_variant(size=156)
for i,c in enumerate('花蓮慈濟醫院'):d.text((60+i*159,135),c,font=f,fill=255,stroke_width=3,anchor='lm')
t=t.resize((W,90),Image.LANCZOS)
# 沿外牆透視微斜
t=t.transform((W,110),Image.AFFINE,(1,0,0,-.028,1,-5),Image.BICUBIC)
x,y=572,448
im.paste((206,176,130),(x+3,y+3),t.point(lambda a:int(a*.9)));im.paste((74,48,32),(x,y),t)
im.save(sys.argv[2],quality=84,progressive=True,optimize=True)
im.crop((500,400,1100,600)).save('sign.png')
