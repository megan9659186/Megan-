# 在藥人舉的牌子上寫字:python3 pill-sign.py <4-4.png> <輸出 jpg>
import sys
from PIL import Image,ImageDraw,ImageFont
im=Image.open(sys.argv[1]).convert('RGB')
K=3;W,H=560,206;t=Image.new('L',(W*K,H*K),0);d=ImageDraw.Draw(t)
f=ImageFont.truetype('/System/Library/Fonts/STHeiti Medium.ttc',55*K)
for i,l in enumerate(['糖尿病藥物','要遵守麻醉醫師指示','調整藥物哦！！']):
    d.text((W*K/2,(38+i*64)*K),l,font=f,fill=255,anchor='mm',stroke_width=K)
t=t.rotate(2,Image.BICUBIC).resize((W,H),Image.LANCZOS)
im.paste((255,241,214),(987-W//2,130-H//2),t)
im.thumbnail((1440,1440),Image.LANCZOS);im.save(sys.argv[2],quality=84,optimize=True,progressive=True)
