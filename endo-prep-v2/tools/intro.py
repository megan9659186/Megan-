# 開場白 video/intro.mp4:麻醉專科護理師從醫院門口走進來,沿著長廊走過四個場景(紙偶)
# 角色用「角色三視圖」的正面、側面拆件;走路用側面(腿在髖、膝轉,手臂擺動),說話用正面(嘴型取自大合照嘴型圖)
# 轉身:正面 → 半側面 → 側面,頭和身體一起轉(Megan:不要頭先轉)。半側面取自「角色_護理師」(原圖身體朝右、頭朝左,所以頭左右翻過來)
# 最後一幅是操作示範,畫面由 intro-demo.cjs 擷取
# 用法:python3 intro.py <素材資料夾> <嘴型圖> <endo-prep-b> <輸出資料夾> [秒數 …]   配音在 tools/intro/w1~w7.wav(eat-voices.mjs)
import sys,os,wave,json,subprocess,glob,numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageFont
from math import sin,cos,pi,radians
D,MS,P,OUT=sys.argv[1:5];D+='/';P+='/';OUT+='/';FPS=24;W,H=1280,720;EX=320;B=W+180;os.makedirs(OUT+'frames',exist_ok=True)
Q34=os.path.expanduser('~/Desktop/麻醉衛教_新專案/麻醉衛教比賽/角色/角色_護理師.png')
FF=os.environ.get('FFMPEG',os.path.expanduser('~/.local/ffmpeg-full/node_modules/ffmpeg-static/ffmpeg'))
# EX:左右各多畫 320(成品 1920×720)。手機橫放時影片縮到字幕條上方,兩側就露出多畫的長廊,不必補邊;中間 1280 一定看得到。B:長廊從哪裡開始(前面是醫院外觀)
K=.60                       # 角色縮放:原圖 1519 高 → 911,小腿以下在畫面外
ss=lambda x:(lambda x:x*x*(3-2*x))(min(1,max(0,x)))
def arr(im):return np.asarray(im.convert('RGBA')).astype(np.float32)/255
def img(a):return Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8),'RGBA')
def poly(size,pts,g=.7):
    w,h=size;m=Image.new('L',(w*2,h*2));ImageDraw.Draw(m).polygon([(x*2,y*2) for x,y in pts],fill=255);return np.asarray(m.resize((w,h),Image.BOX).filter(ImageFilter.GaussianBlur(g))).astype(np.float32)/255
def cut(a,m):b=a.copy();b[...,3]*=m;return b
def small(a):                # 裁到有東西的範圍、縮到成品大小;回傳 (圖, 左上角的原圖座標)
    ys,xs=np.where(a[...,3]>.01);y0,x0=max(0,ys.min()-4),max(0,xs.min()-4);c=a[y0:ys.max()+5,x0:xs.max()+5];im=img(c).convert('RGBa');n=(max(1,round(im.width*K)),max(1,round(im.height*K)));return im.resize(n,Image.LANCZOS),(x0,y0)
def put(cv,pc,piv,at,ang=0,sx=1,sy=1):   # piv 原圖座標;at 畫面座標;ang 順時針度數
    im,(ox,oy)=pc;px,py=(piv[0]-ox)*K,(piv[1]-oy)*K;a=radians(ang);c,s=cos(a),sin(a)
    cs=[((x-px),(y-py)) for x in (0,im.width) for y in (0,im.height)];q=[(at[0]+sx*(c*x-s*y),at[1]+sy*(s*x+c*y)) for x,y in cs]
    x0,y0=max(0,int(min(p[0] for p in q))-2),max(0,int(min(p[1] for p in q))-2);x1,y1=min(cv.width,int(max(p[0] for p in q))+3),min(H,int(max(p[1] for p in q))+3)
    if x1<=x0 or y1<=y0:return
    # 反推:先還原左右壓扁,再轉回來
    A=(c/sx,s/sy,px+c*(x0-at[0])/sx+s*(y0-at[1])/sy,-s/sx,c/sy,py-s*(x0-at[0])/sx+c*(y0-at[1])/sy)
    l=im.transform((x1-x0,y1-y0),Image.AFFINE,A,Image.BICUBIC);r=cv.crop((x0,y0,x1,y1));r=Image.composite(Image.new('RGB',r.size),r,Image.new('L',r.size)) if 0 else r
    n=np.asarray(l).astype(np.float32);b=np.asarray(r).astype(np.float32);cv.paste(Image.fromarray(np.clip(b*(1-n[...,3:]/255)+n[...,:3]+.5,0,255).astype(np.uint8)),(x0,y0))

T=D+'角色三視圖/';SIDE,FRONT=arr(Image.open(T+'護理師_側面.png')),arr(Image.open(T+'護理師_正面.png'))
for a in (SIDE,FRONT):a[...,3]=np.clip((a[...,3]-.55)/.4,0,1)   # 去掉外圍的光暈
SZ=(1024,1536);yy,xx=np.mgrid[0:1536,0:1024].astype(np.float32);INKC=np.array([.13,.12,.07],np.float32)
sz=lambda pts:[(370+x/2,420+y/2) for x,y in pts];fz=lambda pts:[(560+(x-540)/2,420+y/2) for x,y in pts]
def line(pts,w):m=Image.new('L',(2048,3072));ImageDraw.Draw(m).line([(x*2,y*2) for x,y in pts],fill=255,width=int(w*2),joint='curve');return np.asarray(m.resize(SZ,Image.BOX).filter(ImageFilter.GaussianBlur(.5))).astype(np.float32)/255

# ---------- 側面(走路) ----------
ARM=[(158,66),(195,54),(262,102),(254,160),(237,255),(247,385),(243,540),(253,712),(291,830),(284,955),(262,948),(268,1022),(232,1012),(164,925),(158,855),(193,735),(173,620),(143,390),(141,335),(150,270),(156,145)]
arm=poly(SZ,sz(ARM));t=SIDE[622:704,518:564,:3];t=np.concatenate([t,t[:,::-1]],1);t=np.concatenate([t,t[::-1]],0);CLOTH=np.tile(t,(1536//t.shape[0]+1,1024//t.shape[1]+1,1))[:1536,:1024]
body=SIDE.copy();fill=np.maximum(poly(SZ,sz([(156,145),(262,130),(300,300),(262,400),(262,606),(92,606),(148,395),(150,330)])),poly(SZ,sz([(113,618),(258,618),(300,830),(300,1030),(150,1030),(138,850),(113,715)])))
keep=poly(SZ,sz([(262,130),(330,130),(330,400),(246,372),(236,260)]))   # 前側的衣褶留著
k=np.maximum(arm,fill*np.where((yy>420+620/2)|(xx<370+262/2),1,0))*(1-keep*(1-arm));k=k[...,None];sil=np.maximum(fill,SIDE[...,3]*(1-arm))
body[...,:3]=body[...,:3]*(1-k)+CLOTH*k;body[...,3]=np.where(arm>.02,np.maximum(sil,poly(SZ,sz([(160,60),(300,135),(262,160),(156,145)]))),body[...,3])
for q in ([(158,140),(150,330),(149,398),(88,610)],[(88,610),(240,610)]):
    l=line(sz(q),1.6)[...,None];body[...,:3]=body[...,:3]*(1-l)+INKC*l;body[...,3]=np.maximum(body[...,3],l[...,0])
ins=(poly(SZ,sz([(104,84),(165,60),(200,52),(300,135),(262,156),(158,148)]),.4))[...,None];body[...,:3]=body[...,:3]*(1-ins)+np.array([.29,.27,.16],np.float32)*ins;body[...,3]=np.maximum(body[...,3],ins[...,0])   # 袖口裡面是暗的
hem=poly(SZ,[(300,0),(700,0),(700,745),(588,738)]+sz([(300,622),(240,610),(85,612)])+[(300,725)],.5)
TORSO=small(cut(body,hem));AP=cut(SIDE,arm)
for y in range(400,452):AP[y]=AP[455-(y%2)]*np.array([.9,.88,.86,1],np.float32)   # 手臂往袖子裡多長一段
ARMS=small(AP);SLV=small(cut(SIDE,poly(SZ,sz([(100,83),(165,62),(196,57),(300,137),(300,-20),(240,-190),(140,-190)]),.4)))
leg=body.copy();front=np.interp(yy,[737,900,960],[571,556,1000]);leg[...,3]*=np.clip(front-xx+.5,0,1)
l=line([(571,740),(556,900)],1.6)[...,None];leg[...,:3]=leg[...,:3]*(1-l)+INKC*l
for y in range(690,734):leg[y]=leg[736]
KN=1130;TH,SH=small(cut(leg,((yy>692)*np.clip(KN+30-yy,0,1)))),small(cut(leg,np.clip(yy-KN+30,0,1)))
def dark(pc,f):im,o=pc;a=np.asarray(im).astype(np.float32);a[...,:3]*=f;return Image.fromarray(a.astype(np.uint8),'RGBa'),o
# 另一側的手臂只留一點暖色陰影,太暗會像另一種膚色(2026-12-24 Megan)
TH2,SH2,ARM2=dark(TH,.72),dark(SH,.72),dark(ARMS,np.array([.97,.935,.89],np.float32));HIP,KNEE,SHO=(498,705),(472,KN),(481,372)
def rot(p,o,at,a):x,y=(p[0]-o[0])*K,(p[1]-o[1])*K;a=radians(a);return at[0]+cos(a)*x-sin(a)*y,at[1]+sin(a)*x+cos(a)*y
STEP=2*(1519-705)*K*sin(radians(19))   # 一步的長度
def walker(cv,x,y,ph,amp,sx=1):          # ph:每步 pi;amp 0 站好
    bob=amp*7*(abs(cos(ph))-1)*-1-amp*4;o=(x,y+(HIP[1]-9)*K+bob)
    if sx<1:cv0=cv.copy();cv_=cv
    def legp(p,th,sh):
        h=-19*sin(p)*amp;kn=amp*(6+34*max(0,cos(p))**1.5 if cos(p)>0 else 6);put(cv,th,HIP,o,h,sx);q=rot(KNEE,HIP,(0,0),h);put(cv,sh,KNEE,(o[0]+sx*q[0],o[1]+q[1]),h+kn,sx)
    s=17*sin(ph)*amp;sp=rot(SHO,HIP,(0,0),0);A=(o[0]+sx*sp[0],o[1]+sp[1])
    put(cv,ARM2,SHO,(A[0]+sx*16,A[1]),-s-3,sx);legp(ph+pi,TH2,SH2);legp(ph,TH,SH);put(cv,TORSO,HIP,o,amp*1.2,sx);put(cv,ARMS,SHO,A,s,sx);put(cv,SLV,HIP,o,amp*1.2,sx)

# ---------- 正面(說話) ----------
FA=[(640,104),(735,64),(741,270),(770,370),(772,560),(784,700),(813,840),(790,930),(712,1008),(688,945),(690,770),(718,705),(710,610),(660,390),(655,330),(659,280),(642,140)]
fa=poly(SZ,fz(FA));side=poly(SZ,fz([(400,-100),(612,120),(608,258),(664,392),(711,616),(698,622),(671,1090),(400,1090)]),.4)
BODY=FRONT.copy();BODY[...,3]*=1-np.clip(np.asarray(Image.fromarray((fa*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))).astype(np.float32)/255*1.5,0,1)*(1-side)*(yy>420+30)
under=poly(SZ,fz([(626,132),(645,108),(735,69),(822,29),(735,106),(732,110)]),.4)   # 袖口裡面
UN=np.zeros_like(FRONT);UN[...,:3]=(.29,.27,.16);UN[...,3]=poly(SZ,fz([(626,132),(645,104),(735,64),(822,29),(735,108),(642,143)]),.4);UNDER=small(UN)
ARM0=small(cut(FRONT,fa*(1-side)));FSLV=small(cut(FRONT,poly(SZ,fz([(626,135),(645,110),(735,70),(822,30),(790,-60),(700,-230),(600,-200),(618,60)]),.4)))
# 頭:下巴以上;脖子往上多留一段
nx=lambda x:280+x/.8;ny=lambda y:y/.8
JX,JY=zip(*[(nx(90),ny(202)),(nx(150),ny(200)),(nx(158),ny(166)),(nx(168),ny(177)),(nx(187),ny(187)),(nx(206),ny(177)),(nx(214),ny(166)),(nx(222),ny(200)),(nx(290),ny(202))])
jaw=np.interp(xx[0],JX,JY)[None];hm=np.clip(jaw-yy+.5,0,1);HEAD=cut(FRONT,hm)
BODY[...,3]*=1-hm
for x in range(int(nx(163)),int(nx(211))):j=int(jaw[0,x])+3;BODY[j-24:j,x]=FRONT[j+2,x]
sh=arr(Image.open(MS));mg=np.clip((np.minimum(sh[...,0],sh[...,2])-sh[...,1]-.12)/.5,0,1);sh[...,3]=1-mg;ch,cw=sh.shape[0]//2,sh.shape[1]//3
cells=[sh[i//3*ch:(i//3+1)*ch,i%3*cw:(i%3+1)*cw] for i in range(6)]
X0,X1,Y0,Y1=400,622,0,240;Href=HEAD[Y0:Y1,X0:X1]
def bbox(a):ys,xs=np.where(a[...,3]>.6);return xs.min(),xs.max(),ys.min(),ys.max()
hb=bbox(Href);cb=bbox(cells[0]);s0=(hb[1]-hb[0])/(cb[1]-cb[0])
def warp(i,s,dx,dy):c=(cb[0]+cb[1])/2,(cb[2]+cb[3])/2;h=(hb[0]+hb[1])/2+dx,(hb[2]+hb[3])/2+dy;return arr(img(cells[i]).transform((X1-X0,Y1-Y0),Image.AFFINE,(1/s,0,c[0]-h[0]/s,0,1/s,c[1]-h[1]/s),Image.BICUBIC,))
Yh,Xh=np.mgrid[0:Y1-Y0,0:X1-X0].astype(np.float32);face=np.hypot((Xh-(nx(185)-X0))/62,(Yh-ny(128))/62)<1
cost=lambda s,dx,dy:float(np.abs(warp(0,s,dx,dy)[face][:,:3]-Href[face][:,:3]).mean())
b=min((cost(s,dx,dy),s,dx,dy) for s in s0*np.arange(.94,1.07,.02) for dx in range(-6,7,3) for dy in range(-9,10,3))
b=min((cost(s,dx,dy),s,dx,dy) for s in b[1]+s0*np.array([-.01,0,.01]) for dx in b[2]+np.arange(-2,3) for dy in b[3]+np.arange(-2,3));print('臉對齊',[round(float(v),3) for v in b])
M=lambda cx,cy,rx,ry:np.clip((1.15-np.hypot((Xh-(nx(cx)-X0))/(rx/.8),(Yh-ny(cy))/(ry/.8)))/.25,0,1)
mouthM,eyeM=M(186,163,27,17),np.maximum(M(162,113,21,13),M(211,113,21,13))
FACE={}
for i in range(5):
    for bl in (0,1):
        o=Href.copy()
        for j,m in ((i,mouthM),)*(i>0)+((5,eyeM),)*bl:
            z=warp(j,*b[1:]);rg=(m>.02)&(m<.6)&(z[...,3]>.9)&(Href[...,0]>.7);g=np.median(Href[rg][:,:3],0)/np.median(z[rg][:,:3],0);kk=(m*Href[...,3])[...,None];o[...,:3]=o[...,:3]*(1-kk)+np.clip(z[...,:3]*g,0,1)*kk
        a=np.zeros_like(FRONT);a[Y0:Y1,X0:X1]=o;a[...,3]*=1;FACE[i,bl]=small(a)
# 攤手的手臂:取自手臂圖,左右翻
sheet=arr(Image.open(D+'吃喝_5護理師手臂.png').transpose(Image.FLIP_LEFT_RIGHT));ex=sheet[...,1]-np.maximum(sheet[...,0],sheet[...,2]);sheet[...,3]=1-np.clip((ex-.05)/.6,0,1);sheet[...,1]=np.minimum(sheet[...,1],np.maximum(sheet[...,0]*.78,sheet[...,2]))
sx0,sy0=1774-1290,500;s2=sheet[sy0:sy0+290,sx0:sx0+400];EL=(1774-1224-sx0,738-sy0);AS=.86
g=np.median(FRONT[(fa>.98)&(yy>600)&(yy<720)][:,:3],0)/np.median(s2[(s2[...,3]>.95)&(s2[...,0]>.7)][:,:3],0);s2[...,:3]=np.clip(s2[...,:3]*g,0,1)
EB=(652,590);big=arr(img(s2).transform(SZ,Image.AFFINE,(1/AS,0,EL[0]-EB[0]/AS,0,1/AS,EL[1]-EB[1]/AS),Image.BICUBIC));big[...,3]*=(xx>EB[0]-90)&(yy>EB[1]-230)&(xx<EB[0]+300)&(yy<EB[1]+70)
# 整隻手臂不剪開:以肘窩 PV 為軸,用極座標把同一張圖連續彎曲(d=0 原圖的彎度,84 垂下)。
# 2026-12-24 Megan:剪成兩片加圓片會像球、上下臂有空洞 → 不可再用圓片補關節
PV=(674,569);AX0,AY0,AX1,AY1=590,400,950,930;bpm=big[AY0-30:AY1,AX0-20:AX1+30].copy();bpm[...,:3]*=bpm[...,3:]
def samp(a,x,y):
    x=np.clip(x,0,a.shape[1]-1.001);y=np.clip(y,0,a.shape[0]-1.001);i,j=x.astype(int),y.astype(int);u,v=(x-i)[...,None],(y-j)[...,None];return (a[j,i]*(1-u)+a[j,i+1]*u)*(1-v)+(a[j+1,i]*(1-u)+a[j+1,i+1]*u)*v
sst=lambda x:(lambda x:x*x*(3-2*x))(np.clip(x,0,1));PF,PU=35.,205.;cu=lambda v,n,d:np.maximum(.02,np.cos(np.radians(v-n)))/d
PH_=np.arange(20,221.);_r=np.arange(20,95,.25)[None];_t=np.radians(PH_)[:,None];_a=samp(bpm,PV[0]+_r*np.cos(_t)-AX0+20,PV[1]+_r*np.sin(_t)-AY0+30)[...,3]
RS_=np.array([_r[0][np.where(q>.5)[0][-1]] for q in _a]);RS_=np.convolve(np.pad(RS_,2,'edge'),np.ones(5)/5,'valid')      # 原圖手肘外緣到軸心的距離
def bend(d,h,rows=None,tex=None):     # h:0 粗細長短對齊垂放的手臂,1 照原圖;回傳預乘 alpha 的圖
    X,Y=np.meshgrid(np.arange(AX0,AX1,.5,np.float32),np.arange(AY0,AY1,.5,np.float32))
    if rows is not None:     # 每一列左右緣對到垂放時的左右緣
        L,R=(np.interp(Y[:,0],RY,q)[:,None] for q in rows);l=RL_(Y[:,:1])*(1-h)+L*h;r=RR_(Y[:,:1])*(1-h)+R*h;X=L+(X-l)*(R-L)/(r-l)
    dx,dy=X-PV[0],Y-PV[1];r=np.hypot(dx,dy);th=(np.degrees(np.arctan2(dy,dx))+75)%360-75
    u=np.linspace(0,1,200);n=PU-PF;c=n-d;ph=PF+n*u;tt=PF+d+c*(3*u*u-2*u**3)+n*(u-2*u*u+u**3)+n*(u**3-u*u)      # 兩端斜率 1、中間壓縮
    f=np.where(th<PF+d,th-d,np.where(th>PU,th,np.interp(th,tt,ph)))
    mid=(th>=PF+d)&(th<=PU);q=np.clip((th-PF-d)/(PU-PF-d),0,1);iu,ifo=cu(th,169.8,40.9),cu(th,90+d,51.)
    src=1/np.interp(f,PH_,RS_);w=float(sst(d/60));k=sst(q);tgt=src*(1-w)+(ifo*(1-k)+iu*k)*w;win=sst(q/.18)*sst((1-q)/.18);rs=r*np.where(mid,(tgt/src)**win,1)
    xs,ys=PV[0]+rs*np.cos(np.radians(f)),PV[1]+rs*np.sin(np.radians(f));e=(1-h)*78;fo=f<PF+1e-3;xs=np.where(fo&(rs>45),np.where(xs>800+e,xs-e,np.where(xs>748,748+(xs-748)*52/(52+e),xs)),xs)
    o=samp(bpm if tex is None else tex,xs-AX0+20,ys-AY0+30);o[(th<d-14)|(th>284)]=0;return o
RY=np.arange(470,790,5.);RL_=lambda y:np.interp(y,[478,560,590,600,650,700,740,770],[613,622,621,622,634,645,650,651]);RR_=lambda y:np.interp(y,[540,555,575,605,700,740,770],[655,656,661,671,671,673,682])
_b=bend(84,0)[...,3];_e=[(lambda i:(AX0+i[0]*.5,AX0+i[-1]*.5) if len(i) else (np.nan,)*2)(np.where(_b[int((y-AY0)*2)]>.5)[0]) for y in RY];ROWS=[np.convolve(np.pad(np.array(q),2,'edge'),np.ones(5)/5,'valid') for q in zip(*_e)]
# 垂放的手臂換算到同一張圖的座標(REST),攤手 → 垂放是連續變形,放下時手掌不會一格就換掉
def fwd(x,y):                # 圖的座標 → 垂放時的畫面座標(bend(84,0) 的反運算)
    d=84;x=np.where(x>800,x+78,np.where(x>748,748+(x-748)*130/52,x));dx,dy=x-PV[0],y-PV[1];r=np.hypot(dx,dy);f=(np.degrees(np.arctan2(dy,dx))+75)%360-75
    u=np.linspace(0,1,200);n=PU-PF;c=n-d;tt=PF+d+c*(3*u*u-2*u**3)+n*(u-2*u*u+u**3)+n*(u**3-u*u);th=np.where(f<PF,f+d,np.where(f>PU,f,np.interp(f,PF+n*u,tt)))
    q=np.clip((th-PF-d)/(PU-PF-d),0,1);k=sst(q);tgt=cu(th,90+d,51.)*(1-k)+cu(th,169.8,40.9)*k;ra=(tgt*np.interp(f,PH_,RS_))**(sst(q/.18)*sst((1-q)/.18));r=r/np.where((f>=PF)&(f<=PU),ra,1)
    X,Y=PV[0]+r*np.cos(np.radians(th)),PV[1]+r*np.sin(np.radians(th));L,R=(np.interp(Y,RY,q_) for q_ in ROWS);l,rr_=RL_(Y),RR_(Y);return l+(X-L)*(rr_-l)/(R-L),Y
_gx,_gy=np.meshgrid(np.arange(bpm.shape[1])+AX0-20.,np.arange(bpm.shape[0])+AY0-30.);_X,_Y=fwd(_gx,_gy)
_f=cut(FRONT,fa*(1-side));_f[...,:3]*=_f[...,3:];REST=samp(_f,_X,_Y);REST[(_gy<548)&(_gx>690)]=0;_top=np.clip((_Y-474)/10,0,1)[...,None]
_m=bpm[...,3:]>.3;_m=_m|np.roll(_m,1,0)|np.roll(_m,-1,0)|np.roll(_m,1,1)|np.roll(_m,-1,1);REST[_gx<786]*=_m[_gx<786]      # 手腕以上只留手臂輪廓以內,去掉邊緣雜點
_t={};_hr=np.clip((_gx-792)/34,0,1);_hr=_hr*_hr*(3-2*_hr);_hy=588+np.clip(_gx-800,0,None)*.08
def flip(a,w):               # 手掌以手腕到指尖為軸側轉,寬度變成 w 倍
    k=1-(1-w)*_hr;return samp(a,_gx-AX0+20,_hy+(_gy-_hy)/k-AY0+30)
def tex(c):                  # c:0 攤手(拇指在上) → 1 垂放(拇指在下),中間翻掌:先變窄、換面、再展開
    if c<=0:return bpm
    if c not in _t:
        arm=bpm*(1-c*_top)+REST*c*_top;w=max(.42,abs(np.cos(np.pi*c)));m=float(sst((c-.44)/.12));hand=(flip(bpm,w)*(1-m) if m<1 else 0)+(flip(REST,w)*m if m>0 else 0)
        k=np.clip((_gx-786)/10,0,1)[...,None];_t[c]=arm*(1-k)+hand*k
    return _t[c]
_c={}
def armpc(g,sw):              # 攤手 g(0~1)、輕微擺動 sw 度 → 紙片(快取)
    d=round((84*(1-g)-6*g+sw)*4)/4;h=round(float(sst(g/.55)),2);c=round((1-float(sst(g/.62)))*25)/25
    if (d,h,c) not in _c:
        o=bend(d,h,ROWS if h<1 else None,tex(c));im=Image.fromarray((np.clip(o,0,1)*255+.5).astype(np.uint8),'RGBa');n=(round(im.width/2*K),round(im.height/2*K));_c[d,h,c]=im.resize(n,Image.LANCZOS),(AX0,AY0)
    return _c[d,h,c]
NP=(511,232);FC=(511,700)
def nurse(cv,x,y,t,m,bl,g,sx=1,nod=0):     # g:攤手 0~1
    o=(x,y+FC[1]*K);br=1+.004*sin(t*1.7);at=lambda p:(o[0]+sx*(p[0]-FC[0])*K,o[1]+br*(p[1]-FC[1])*K)
    put(cv,UNDER,FC,o,0,sx,br)
    if g<=0:put(cv,ARM0,SHO2,at(SHO2),0,sx)
    put(cv,BODY_,FC,o,0,sx,br)
    if g<=0:put(cv,FSLV,FC,o,0,sx,br)
    if g>0:
        put(cv,armpc(g,1.5*sin(t*2.1)*g),PV,at(PV),0,sx);put(cv,FSLV,FC,o,0,sx,br)
    q=at(NP);put(cv,FACE[m,bl],NP,(q[0],q[1]+nod*2),.9*sin(t*1.1)+nod*.8,sx)
SHO2=(648,470);BODY_=small(BODY)

# ---------- 半側面(轉身用) ----------
QF=arr(Image.open(Q34));QF[...,3]=np.clip((QF[...,3]-.55)/.4,0,1)
# 衣服、皮膚的顏色對齊正面那張,換圖時才不會閃
cl=lambda a:np.clip((.17-(a[...,0]-a[...,1]))/.06,0,1);sk=lambda a:(a[...,3]>.98)&(a[...,0]>.8)&(a[...,0]-a[...,1]>.17)
md=lambda a,m:np.median(a[m][:,:3],0);clm=lambda a:(a[...,3]>.98)&(cl(a)>.98)&(a[...,0]>.42)&(a[...,0]<.65)&(yy>300)&(yy<720)
gc,gs=md(FRONT,clm(FRONT))/md(QF,clm(QF)),md(FRONT,sk(FRONT))/md(QF,sk(QF));kc=cl(QF)[...,None];QF[...,:3]=np.clip(QF[...,:3]*(gc*kc+gs*(1-kc)),0,1)
QM=QF[:,::-1].copy();qz=lambda pts:[(352+(x-354)/3,y/3) for x,y in pts]
JX2,JY2=zip(*qz([(354,705),(797,705),(799,548),(846,528),(880,600),(968,657),(1085,682),(1400,690)]));jq=np.interp(xx[0],JX2,JY2)[None];hq=np.clip(jq-yy+.5,0,1)
QHEAD=small(cut(QM,hq));qb=QM.copy();qb[...,3]*=1-hq
nk=(xx>=501)&(xx<552)&(yy<262)&(yy>150)&(qb[...,3]>.5);qb[nk,:3]=md(FRONT,sk(FRONT));qb[(xx<501)&(yy<250),3]=0   # 原圖脖子的陰影在另一邊,拿掉
for x in range(int(352+(806-354)/3),int(352+(966-354)/3)):j=int(jq[0,x])+3;qb[max(0,j-34):j,x]=qb[j+2,x]
l=line([(501.7,150),(501.7,262)],1.5)[...,None];qb[...,:3]=qb[...,:3]*(1-l)+INKC*l;qb[...,3]=np.maximum(qb[...,3],l[...,0])
QBODY=small(qb[:,::-1].copy());QN,QBN,QC=(529,200),(494,200),(493,700)
def turner(cv,x,y,s):        # s:0 正面 → 1 側面
    y+=3*sin(pi*s);o=(x,y+FC[1]*K)
    if s<.2:
        put(cv,UNDER,FC,o);put(cv,ARM0,SHO2,(o[0]+(SHO2[0]-FC[0])*K,o[1]+(SHO2[1]-FC[1])*K));put(cv,BODY_,FC,o);put(cv,FSLV,FC,o);put(cv,FACE[0,0],NP,(o[0]+(NP[0]-FC[0])*K,o[1]+(NP[1]-FC[1])*K))
    elif s<.68:put(cv,QBODY,QC,o);put(cv,QHEAD,QN,(o[0]+(QBN[0]-QC[0])*K,o[1]+(QBN[1]-QC[1])*K))
    else:walker(cv,x,y,0,0)

# ---------- 長廊 ----------
def font(s):return ImageFont.truetype(FONT,s)
FONT='/System/Library/Fonts/STHeiti Medium.ttc'
GAP_,PX,PY,PW,PH=1150,440,76,784,441;LAB=['麻醉科醫師評估','檢查前的準備','檢查當天的麻醉','回家後的叮嚀','操作說明'];LEN=B+GAP_*5+W+EX
label=lambda k:f'{k+1}  {LAB[k]}' if k<4 else LAB[k]
def strip():
    r=np.random.default_rng(3);pp=np.asarray(Image.open(P+'img/paper.jpg').convert('L').resize((512,512))).astype(np.float32);pp=pp/pp.mean();tex=np.tile(np.concatenate([np.concatenate([pp,pp[:,::-1]],1),np.concatenate([pp,pp[:,::-1]],1)[::-1]],0),(1,LEN//1024+1))[:H,:LEN,None]
    c=np.zeros((H,LEN,3),np.float32);c[:]=(240,216,172);c[585:]=(150,142,92);c[577:587]=(112,104,62);c[690:]=(120,80,50);c*=.35*tex+.65;im=Image.fromarray(np.clip(c,0,255).astype(np.uint8));d=ImageDraw.Draw(im)
    sh=Image.new('L',(LEN,H));q=ImageDraw.Draw(sh)
    for k in range(5):
        x=B+k*GAP_+PX;q.rectangle((x-10,PY+2,x+PW+30,PY+PH+34),fill=110)
    q.rectangle((B+26,0,B+60,H),fill=100);im=Image.composite(Image.new('RGB',im.size,(70,45,25)),im,sh.filter(ImageFilter.GaussianBlur(9)));d=ImageDraw.Draw(im)
    d.rectangle((B-6,0,B+30,H),fill=(104,66,40));d.rectangle((B-6,0,B,H),fill=(74,46,28))   # 醫院外牆的剖面
    for k in range(5):
        x=B+k*GAP_+PX;d.rectangle((x-16,PY-16,x+PW+16,PY+PH+16),fill=(88,54,33),outline=(52,32,20),width=3);d.rectangle((x-4,PY-4,x+PW+4,PY+PH+4),fill=(236,214,176))
        s=label(k);w=d.textlength(s,font=font(44));a=x+PW/2-w/2-30;d.rounded_rectangle((a,PY-58,a+w+60,PY+12),12,fill=(42,33,28),outline=(232,165,68),width=4);d.text((x+PW/2,PY-23),s,font=font(44),fill=(255,244,220),anchor='mm')
    o=Image.new('RGB',(LEN+EX,H));h=Image.open(P+'img/hospital.jpg').convert('RGB');z=(B+EX)/h.width;h=h.resize((B+EX,round(h.height*z)),Image.LANCZOS);o.paste(h,(0,-round((h.height-H)*.6)))   # 醫院外觀放大一點,左邊多出來的部分也是真的畫面
    o.paste(im.crop((B-6,0,LEN,H)),(EX+B-6,0));return o   # 座標:長廊的 x → STRIP 的 x+EX
def clip(f,a,n):
    p=subprocess.run([FF,'-loglevel','error','-ss',str(a),'-i',P+'video/'+f,'-frames:v',str(n),'-vf',f'fps={FPS},scale={PW}:{PH}:flags=lanczos','-f','rawvideo','-pix_fmt','rgb24','-'],stdout=subprocess.PIPE).stdout;return np.frombuffer(p,np.uint8).reshape(-1,PH,PW,3)
still=lambda f:Image.open(P+'img/'+f).convert('RGB')
def zoom(im,z,cx=.5,cy=.5):w,h=im.width/z,im.height/z;x,y=(im.width-w)*cx,(im.height-h)*cy;return im.resize((PW,PH),Image.BICUBIC,box=(x,y,x+w,y+h))

# ---------- 時間表 ----------
def wav(n):w=wave.open(P+f'tools/intro/{n}.wav');a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768;sr=w.getframerate();m=int(len(a)*48000/sr);return np.interp(np.arange(m)*sr/48000,np.arange(len(a)),a)
A={f'w{i}':wav(f'w{i}') for i in range(1,8)};
def slow(a,k):               # 語速變慢、音調不變
    p=subprocess.run([FF,'-loglevel','error','-f','f32le','-ar','48000','-ac','1','-i','-','-af',f'atempo={k}','-f','f32le','-'],input=a.astype(np.float32).tobytes(),stdout=subprocess.PIPE).stdout;return np.frombuffer(p,np.float32)
A.update({f'h{i}':slow(wav(f'h{i}'),.84) for i in (1,2,3,4,5)})   # 操作說明給長輩看,說慢一點
for k_,a in A.items():j=np.where(np.abs(a)>.01)[0];A[k_]=a[max(0,j[0]-1200):j[-1]+3000]
# h2、h3 在逗號處切成兩段,中間留時間給示範
def split(a):
    e=np.array([np.abs(a[i:i+480]).max() for i in range(0,len(a),480)]);q=e<.012;best=(0,0);c=0
    for i,v in enumerate(q):
        c=c+1 if v else 0
        if .2*len(q)<i<.85*len(q) and c>best[0]:best=(c,i)
    m=(best[1]-best[0]//2)*480;return a[:m],a[m:]
for h in ('h2','h3'):A[h+'a'],A[h+'b']=split(A.pop(h))
A={k:A[k] for k in ('w1','w2','w3','w4','w5','w6','w7','h1','h2a','h2b','h3a','h3b','h4','h5')}
WALK0,WALK,TURN=1.7,1.75,.42;TT={};EE={};WK=[];t=WALK0+.15
def say(n,g):
    global t
    t+=g;TT[n]=t;t+=len(A[n])/48000;EE[n]=t
say('w1',.35);say('w2',.3)
for n in ('w3','w4','w5','w6'):t+=.5;WK.append((t,t+WALK));t+=WALK;say(n,.4)
say('w7',.45);t+=.5;WK.append((t,t+WALK));t+=WALK
# 操作說明:每一步都說完、停一下,才換下一步(2026-12-24 Megan:長輩來不及看)
say('h1',.9);t+=2.1;DM={'watch':t};say('h2a',.6);t+=2.1;DM['quiz']=t;say('h2b',1.1);t+=1.1;DM['tap1']=t
t+=3.6;DM['quiz2']=t;t+=2.6;DM['tap2']=t;say('h3a',1.1);t+=1.3;say('h3b',.2);t+=.8;DM['tap3']=t;t+=3.3;DM['tap4']=t;t+=2.9   # 2026-12-24 Megan:語速不變,停頓再短一點點
say('h4',0);say('h5',.7);t+=1.2   # 結尾:告訴病人說明結束、可以按開始了
DUR=round((t+.4)*FPS)/FPS;N=round(DUR*FPS)
def lips(a):
    h=2000;r=np.array([np.sqrt((a[i:i+h]**2).mean()) for i in range(0,len(a),h)]);r=r/(np.percentile(r,92)+1e-6);r=np.convolve(np.pad(r,1,'edge'),[.25,.5,.25],'valid');g=np.where(r<.17,0,np.where(r<.62,1,2));o=[];c,k,n=0,9,0
    for v in g:
        if v!=c and k>=3 or c and k>=5:
            c,k=(1 if abs(v-c)==2 else (v if v!=c else 3-c)),0
        o.append(int(c));k+=1
    return o
L={n:lips(a) for n,a in A.items()}
def mouth(t):
    for n in A:
        if TT[n]<=t<EE[n]-.05:return (0,1,2)[L[n][min(len(L[n])-1,int((t-TT[n])*FPS+1e-6))]]
    return 0
ease=lambda p,r=.18:(lambda p:(p*p/(2*r) if p<r else p-r/2 if p<1-r else (1-r)-(1-p)**2/(2*r))/(1-r))(min(1,max(0,p)))
def cam(t):return sum(ease((t-a)/(b-a))*(B if i==0 else GAP_) for i,(a,b) in enumerate(WK))
NX=236;NY=52
BL=[TT[n]+d for n,d in (('w1',1.35),('w2',1.0),('w2',3.9),('w3',2.6),('w4',2.4),('w5',1.0),('w6',2.7),('w7',1.0))]+[EE['w1']+.05,EE['h1']+.3,EE['h1']+2.2,EE['h2a']+.5,EE['h2a']+2.3,EE['h2b']+.5,DM['tap1']+1.2,DM['quiz2']+.6,DM['tap2']-.4,EE['h3a']+.8,EE['h3b']+.5,DM['tap3']+1.8,DM['tap4']+.9,DM['tap4']+2.9,EE['h4']+.2,TT['h5']+1.6,EE['h5']+.3]
ST=[(TT['w3']+.1,EE['w3']),(TT['w4']+.1,EE['w4']),(TT['w5']+.1,EE['w5']),(TT['w6']+.1,EE['w6']),(TT['h1'],DM['watch']+.3)]
def gest(t):return max(ss((t-a)/.6)*ss((b-.1-t)/.8) for a,b in ST+[(TT['w2']+.9,EE['w2']-.3)])
DEMO=P+'tools/intro/demo/';dm=lambda n:Image.open(DEMO+n+'.jpg').convert('RGB').resize((PW,PH),Image.LANCZOS)
DI={n:dm(n) for n in ['sound0','sound1','sound2','quiz','quizok','ok','no']+[f'watch{i:02d}' for i in range(24)]};RC=json.load(open(DEMO+'rects.json'))
hd=Image.open(DEMO+'hand.png');HAND=hd.resize((150,150),Image.LANCZOS);TIP=(22.5/48,6.5/48)
def demo(t):                 # 操作示範:喇叭 → 看動畫 → 點答案 → 選錯再試一次
    m=DM;cut_=[(-9,None),(m['watch'],'w'),(m['quiz'],'quiz'),(m['tap1']+.1,'quizok'),(m['tap1']+1.15,'ok'),(m['quiz2'],'quiz'),(m['tap2']+.75,'no'),(m['tap3']+.75,'quiz'),(m['tap4']+.1,'quizok'),(m['tap4']+1.15,'ok')];n=[c for c in cut_ if c[0]<=t][-1]
    def pic(c,t):
        if c[1] is None:return DI['sound%d'%(int(max(0,t-TT['h1'])*3.2)%3 if t>TT['h1'] else 2)]
        k=int(max(0,t-c[0])*9)%46;return DI['watch%02d'%(k if k<24 else 46-k)] if c[1]=='w' else DI[c[1]]
    im=pic(n,t);i=cut_.index(n);f=ss((t-n[0])/(.12 if n[1]=='quizok' else .4))
    if i and f<1:im=Image.blend(pic(cut_[i-1],n[0]),im,f)
    im=im.copy();top=None
    for k,at0,come in (('ok',m['tap1'],1.7),('no',m['tap2'],1.5),('retry',m['tap3'],1.5),('ok',m['tap4'],1.5)):
        if at0-come<=t<at0+1.1:
            u=ss((t-at0+come)/(come-.3));x,y=RC[k][0]*PW+30,RC[k][1]*PH+4;bx,by=PW*.86,PH*1.12;d=t-at0
            if 0<=d<.75:
                l=Image.new('RGBA',im.size);g=ImageDraw.Draw(l);R=14+d*70;g.ellipse((x-R,y-R,x+R,y+R),outline=(214,82,38,int(255*(1-d/.75))),width=9);im.paste(l,(0,0),l)
                bw,bh=RC[k][2]*PW/2,RC[k][3]*PH/2;g2=ImageDraw.Draw(im);cx,cy=RC[k][0]*PW,RC[k][1]*PH
                if d<.75:g2.rounded_rectangle((cx-bw,cy-bh,cx+bw,cy+bh),8,outline=(232,120,40),width=6)
            pr=1-.12*max(0,1-abs(d-.04)/.2);o=1-ss((d-.75)/.3);h=HAND.resize((int(150*pr),)*2,Image.BICUBIC)
            if o<1:h=h.copy();h.putalpha(h.getchannel('A').point(lambda v:int(v*o)))
            X,Y=bx+(x-bx)*u,by+(y-by)*u;top=(h,int(X-TIP[0]*h.width),int(Y-TIP[1]*h.height))
    return im,top
def scene(t):
    x=cam(t);x0=int(x);cv=STRIP.crop((x0,0,x0+W+2*EX,H))
    for k in range(5):
        px=EX+B+k*GAP_+PX-x0
        if px>W+2*EX+20 or px+PW<-20:continue
        s=t-WK[k][0]
        if k==0:im=Image.fromarray(VIS[min(len(VIS)-1,max(0,int(s*FPS)))])
        elif k==1:im=Image.fromarray(TALK[min(len(TALK)-1,max(0,int(s*FPS)))])
        elif k==2:im=zoom(BED,1.02+.02*max(0,s),.75,.6)
        elif k==4:im,top=demo(t)
        else:
            im=zoom(REC,1.02+.015*max(0,s),.35,.6);f=ss((s-WALK-2.3)/.6)
            if f>0:im=Image.blend(im,zoom(CAR,1.02+.01*s),f)
        cv.paste(im,(px,PY))
        if k==4 and top:cv.paste(top[0],(px+top[1],PY+top[2]),top[0])   # 手指蓋在畫框上面
        d=ImageDraw.Draw(cv);w=d.textlength(label(k),font=font(44));a=px+PW/2-w/2-30;b=(int(a)+1,PY-6,int(a+w+59),PY+12);cv.paste(STRIP.crop((b[0]+x0,b[1],b[2]+x0,b[3])),(b[0],b[1]))
    return cv
def frame(t):
    cv=scene(t)
    # 走路或說話
    if t<WALK0+TURN:segs=[(0,WALK0)]
    else:segs=[]
    for (a,b),d in [((0,WALK0),NX+200+EX)]+[(w,B if i==0 else GAP_) for i,w in enumerate(WK)]:
        if a-TURN<=t<b+TURN:
            p=ease((t-a)/(b-a));x=EX+NX if a>0 else -200+p*(EX+NX+200);n=max(1,round(d/STEP));amp=min(1,(t-a)/.18 if a>0 else 1,(b-t)/.18);amp=max(0,amp)
            if t<a:turner(cv,x,NY,(t-a+TURN)/TURN);return cv
            if t>b:turner(cv,x,NY,1-(t-b)/TURN-1e-4);return cv
            walker(cv,x,NY,p*n*pi+(0),amp);return cv
    sx=1
    nod=max([sin(pi*min(1,max(0,(t-TT[n]-.05)/.8)))**2 for n in A]);nurse(cv,EX+NX,NY,t,mouth(t),int(any(0<=t-b<.15 for b in BL)),gest(t),sx,nod);return cv
STRIP=strip();VIS=clip('visit.mp4',1.2,190);TALK=clip('nurse-talk.mp4',.6,190);BED,REC,CAR=still('bed.jpg'),still('recovery-ok.jpg'),still('car.jpg')
def save(i):frame(i/FPS).save(OUT+f'frames/{i:05d}.jpg',quality=95,subsampling=0)
if __name__=='__main__':
    print('片長',DUR,'每句開始',{k:round(v,2) for k,v in TT.items()},'走路',[round(a,2) for a,b in WK],'操作說明從',round(WK[4][0]-TURN,2),'開始',{k:round(v,2) for k,v in DM.items()})
    if len(sys.argv)>5:
        for s in sys.argv[5:]:frame(float(s)).save(OUT+f's{float(s):06.2f}.png')
        sys.exit()
    x=np.zeros(int(DUR*48000)+1)
    for n in A:i=int(TT[n]*48000);a=A[n][:len(x)-i];x[i:i+len(a)]+=a
    dg=wav('ding')*.8                                # 選對的音效,和網頁同一個(tools/ding.py)
    for k in ('tap1','tap4'):i=int((DM[k]+.08)*48000);x[i:i+len(dg)]+=dg
    w=wave.open(OUT+'voice.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(48000);w.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes());w.close()
    import multiprocessing as mp
    with mp.get_context('fork').Pool(8) as p:p.map(save,range(N),chunksize=12)
