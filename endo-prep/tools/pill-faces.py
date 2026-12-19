# 糖尿病藥關三張圖:python3 pill-faces.py <第四幕資料夾> <藥人 PNG 資料夾> <輸出資料夾>   (需 pillow、numpy)
# 舉牌兩張(4-4):只換臉盤,沿用原本舉牌的手腳並調成新藥人膚色,牌子各寫不同內容;答對(4-5):清掉舊藥人,換成眼睛發亮的整隻藥人
import sys,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
A,P,O=sys.argv[1:4]
F='/System/Library/Fonts/STHeiti Medium.ttc'
smooth=lambda x,a,b:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
def out(im,n):
    im=im.copy();im.thumbnail((1440,1440),Image.LANCZOS);im.save(f'{O}/{n}.jpg',quality=84,optimize=True,progressive=True)
def sign(face,lines,n,size=66,gap=80):
    im=Image.open(A+'/4-4.png').convert('RGB');a=np.asarray(im).astype(float)
    # 手、腳:灰 → 膚色
    box=Image.new('L',im.size,0);d=ImageDraw.Draw(box)
    for b in [(690,185,840,400),(1135,165,1300,400),(825,505,925,620),(1065,505,1160,620)]:d.rectangle(b,fill=255)
    m=np.asarray(box.filter(ImageFilter.GaussianBlur(1)))/255
    mx,mn=a.max(2),a.min(2);m=m*smooth(mx,72,110)*(1-smooth((mx-mn)/(mx+1),.42,.6))
    lum=a.mean(2,keepdims=True);g=lum*np.array([1.50,1.29,1.18])
    a=a*(1-m[...,None])+np.clip(g,0,255)*m[...,None];im=Image.fromarray(a.astype('uint8'))
    for x,dx in ((792,-95),(1128,95)):im.paste(im.crop((x+dx,436,x+dx+50,506)),(x,436))   # 清掉舊臉盤露出的邊
    # 臉盤:只取圓形藥片,不含垂下的手腳
    s=Image.open(f'{P}/{face}.png').convert('RGBA');e=Image.new('L',s.size,0);ImageDraw.Draw(e).ellipse((207,22,1037,900),fill=255)
    al=np.minimum(np.asarray(e.filter(ImageFilter.GaussianBlur(1.5))),np.asarray(s.getchannel('A')));s.putalpha(Image.fromarray(al))
    s=s.crop((197,17,1047,907)).resize((346,338),Image.LANCZOS);im.paste(s,(987-173,392-168),s)
    K=3;W,H=560,206;t=Image.new('L',(W*K,H*K),0);d=ImageDraw.Draw(t);f=ImageFont.truetype(F,size*K)
    for i,l in enumerate(lines):d.text((W*K/2,(H/2-6+(i-(len(lines)-1)/2)*gap)*K),l,font=f,fill=255,anchor='mm',stroke_width=K)
    t=t.rotate(2,Image.BICUBIC).resize((W,H),Image.LANCZOS);im.paste((255,241,214),(987-W//2,130-H//2),t);out(im,n)
sign('藥人O型圖',['空腹照常吃藥','血糖可能太低！'],'pill-eat')
sign('藥人生氣圖',['藥不能自己停','先問麻醉醫師！'],'pill-stop')

im=Image.open(A+'/4-5.png').convert('RGB');a=np.asarray(im).astype(float);src=a.copy()
def patch(boxes,dx,dy,fe):
    m=Image.new('L',im.size,0);d=ImageDraw.Draw(m)
    for q in boxes:d.rectangle(q,fill=255)
    m=np.asarray(m.filter(ImageFilter.GaussianBlur(fe)))[...,None]/255
    a[:]=a*(1-m)+np.roll(src,(-dy,-dx),(0,1))*m
patch([(1170,372,1560,655),(1234,600,1560,741)],0,-367,1.5)   # 牆:往上取乾淨的牆
patch([(1285,736,1404,752)],245,0,1)                          # 桌子後緣:往右取乾淨的一段
patch([(1404,736,1510,752)],150,0,1)
patch([(1262,751,1545,790)],0,42,1.5)                         # 桌面
im=Image.fromarray(a.astype('uint8'))
im.save(O+'/../_clean.png') if len(sys.argv)>4 else None
s=Image.open(f'{P}/藥人眼睛亮晶晶.png').convert('RGBA');k=.375;s=s.resize((round(1254*k),)*2,Image.LANCZOS)
X,Y=1437-round(621*k),794-round(1237*k)   # 站在藥盒右邊,不擋藥盒;較方的螢幕由網頁 CSS 改成完整顯示
sh=Image.new('L',im.size,0);ImageDraw.Draw(sh).ellipse((X+118,774,X+395,802),fill=150);sh=sh.filter(ImageFilter.GaussianBlur(7));im.paste((45,18,10),(0,0),sh)
im.paste(s,(X,Y),s);out(im,'pill-happy')
