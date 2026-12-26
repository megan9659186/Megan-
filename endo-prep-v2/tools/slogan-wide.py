# 終章寬版(2026-12-26):遠山、牆、地面往左右各多畫半個畫面,手機橫放時兩側才是真的背景,不用網頁拉長邊緣顏色補。
# 中間 1920 寬和原版相同;角色、嘴型、口號、時間全部沿用影片專案的 anim_四句版.py,只改畫布寬度和位置。
# 用法: slogan-wide.py shot 秒,秒 輸出.png  |  slogan-wide.py part 起格 止格(stdout 輸出 rawvideo rgb24 3840x1080)
import sys,os,numpy as np
from PIL import Image,ImageDraw
D=os.path.expanduser("~/Desktop/麻醉衛教_新專案/麻醉衛教比賽/第五幕/大合照_口號"); PAD=960
def wide_bg():
    W,H=1920,1080; w=W+2*PAD; o=lambda ps:[(x+PAD,y) for x,y in ps]
    bg=Image.new("RGB",(w,H),"#F3E6CF"); d=ImageDraw.Draw(bg)
    d.polygon(o([(-960,615),(-690,680),(-350,575),(0,700),(330,560),(700,690),(1120,570),(1500,680),(1920,550),(2290,685),(2620,580),(2880,665),(2880,900),(-960,900)]),fill="#C9CDA6")
    d.polygon(o([(-960,770),(-460,695),(0,790),(500,690),(960,770),(1400,690),(1920,780),(2400,692),(2880,775),(2880,900),(-960,900)]),fill="#AEB684")
    d.rectangle([0,860,w,H],fill="#D9A56C")
    mid=np.random.default_rng(1).normal(0,1,(H//2,W//2)); r=np.random.default_rng(2)
    n=np.hstack([r.normal(0,1,(H//2,PAD//2)),mid,r.normal(0,1,(H//2,PAD//2))])*14+128
    n=Image.fromarray(n.clip(0,255).astype('uint8')).resize((w,H),Image.BICUBIC)
    return Image.fromarray((np.array(bg).astype(float)+(np.array(n)[...,None]-128.)*.6).clip(0,255).astype('uint8'))
s=open(D+"/anim_四句版.py",encoding="utf8").read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a); s=s.replace(a,b)
r('D=os.path.dirname(os.path.abspath(__file__))','D=_D')
r('W,H,FPS,T=1920,1080,30,16.0','W,H,FPS,T=1920+2*_PAD,1080,30,16.0')
r('HUMAN={','L=[(n,x+_PAD,y,h) for n,x,y,h in L]\nHUMAN={')
i=s.index('src=open(D+"/group.py")'); j=s.index('def tc(z)'); s=s[:i]+'BG=_BG\n'+s[j:]
r('cx=960+20','cx=960+20+_PAD')
s=s[:s.index('if len(sys.argv)>1:')]
ns=dict(_D=D,_PAD=PAD,_BG=wide_bg(),__name__='anim'); exec(compile(s,'anim_四句版(寬版)','exec'),ns); frame=ns['frame']
if sys.argv[1]=='shot':
    ims=[frame(float(t)) for t in sys.argv[2].split(',')]; S=Image.new("RGB",(3840,1080*len(ims)))
    for k,im in enumerate(ims): S.paste(im,(0,1080*k))
    S.save(sys.argv[3])
else:
    for k in range(int(sys.argv[2]),int(sys.argv[3])): sys.stdout.buffer.write(frame(k/30).tobytes())
