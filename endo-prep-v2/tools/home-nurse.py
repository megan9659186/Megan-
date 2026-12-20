# 返家求助:恢復室護理師說明(紙偶分層:身體+頭+兩隻手臂,手臂用程式畫成同一隻,只換手掌)
# 用法:python3 home-nurse.py <素材資料夾> <配音資料夾(s1–s5.wav,見 home-nurse-voices.mjs)> <輸出資料夾> [秒數 …]
import sys,os,json,wave,numpy as np
from PIL import Image,ImageDraw,ImageFont
from math import sin,cos,pi,radians,degrees,atan2
D,V,OUT=[p+'/' for p in sys.argv[1:4]];FPS=24;os.makedirs(OUT+'frames',exist_ok=True)
ss=lambda x:(lambda x:x*x*(3-2*x))(np.clip(x,0,1))
rgb=lambda f:np.asarray(Image.open(f).convert('RGB')).astype(np.float32)
def key(f):
    a=rgb(D+f);ex=a[...,1]-np.maximum(a[...,0],a[...,2]);al=1-np.clip((ex-12)/190,0,1);al[al<.06]=0
    c=np.clip((a-(1-al[...,None])*np.array([0,250,0],np.float32))/np.maximum(al,.02)[...,None],0,255);c[...,1]=np.minimum(c[...,1],np.maximum(c[...,0],c[...,2]))
    m=(ex>6)&(c[...,1]>.85*c[...,0])&(c[...,2]<.6*c[...,0]);c[...,1][m]=c[...,0][m]*.6;c[...,2][m]=c[...,0][m]*.36
    return np.dstack([c*al[...,None]/255,al]).astype(np.float32)
def rs(im,s):return np.clip(np.dstack([np.asarray(Image.fromarray(im[...,i]).resize((round(im.shape[1]*s),round(im.shape[0]*s)),Image.LANCZOS)) for i in range(im.shape[2])]),0,1)
def samp(im,x,y):
    h,w=im.shape[:2];x0=np.floor(x).astype(int);y0=np.floor(y).astype(int);fx=(x-x0)[...,None].astype(np.float32);fy=(y-y0)[...,None].astype(np.float32)
    ok=((x0>=0)&(y0>=0)&(x0<w-1)&(y0<h-1))[...,None];x0=np.clip(x0,0,w-2);y0=np.clip(y0,0,h-2)
    return ((im[y0,x0]*(1-fx)+im[y0,x0+1]*fx)*(1-fy)+(im[y0+1,x0]*(1-fx)+im[y0+1,x0+1]*fx)*fy)*ok
def over(b,l,x,y):
    x,y=int(x),int(y);h,w=l.shape[:2];y0,x0=max(0,-y),max(0,-x);l=l[y0:,x0:];r=b[y+y0:y+h,x+x0:x+w];l=l[:r.shape[0],:r.shape[1]];r*=1-l[...,3:];r+=l[...,:3]
BASE,ORI=rgb(D+'求助_1底圖.png')/255,rgb(D+'求助_0原圖.png')/255;H,W=BASE.shape[:2]
def poly(pts):
    m=Image.new('L',(W*2,H*2));ImageDraw.Draw(m).polygon([(x*2,y*2) for x,y in pts],fill=255);return (np.asarray(m.resize((W,H),Image.BOX)).astype(np.float32)/255)[...,None]
_n=poly([(534,222),(614,222),(612,262),(621,278),(622,300),(526,300),(527,278),(537,262)]);BASE=BASE*(1-_n)+ORI*_n # 脖子用原圖的
SLV_L,SLV_R=(poly([(445,308),(380.5,433),(424,451),(478,477),(484,484),(490,484),(493,462),(520,425),(524,312)]),poly([(714,309),(780,433),(738,452),(686,478),(679,484),(674,470),(650,425),(646,312)]))

# ---------- 頭 ----------
HS=.665;_h=key('求助_2頭.png');HD=[]
for i in range(9):
    x=184-[0,52,103][i%3]+512*(i%3)-40;y=[21,21+341-4+0,0][i//3] if i//3<2 else 0
    r=[(0,340),(340,680),(680,1024)][i//3];c=_h[r[0]:r[1],i%3*512:i%3*512+512];ys,xs=np.where(c[...,3]>.5);top,left=ys.min()+r[0],xs.min()+i%3*512
    b=np.zeros((360,340,4),np.float32);s=_h[top-15:top+335,left-40:left+290];b[:s.shape[0],:s.shape[1]]=s
    if r[1]<1024:b[15+(r[1]-top)+(-2):]=0
    HD.append(rs(b,HS))
HX,HY=488-round(40*HS),50-round(15*HS)
_m=HD[0][...,3]>.97;_o=ORI[HY:HY+HD[0].shape[0],HX:HX+HD[0].shape[1]];_g=(_o[_m].mean(0)/HD[0][_m][:,:3].mean(0)).astype(np.float32)
for h in HD:h[...,:3]=np.minimum(h[...,:3]*_g,h[...,3:])
def rot(l,deg,px,py,dx=0,dy=0):
    h,w=l.shape[:2];y,x=np.mgrid[0:h,0:w].astype(np.float32);a=radians(deg);x=x-px-dx;y=y-py-dy;return samp(l,x*cos(a)+y*sin(a)+px,-x*sin(a)+y*cos(a)+py)

# ---------- 手臂:全程同一隻(粗細、長短固定,手肘連續彎曲),只換手掌;手掌統一大小 ----------
Q=1536/1100;A_L,A_R=key('求助_3左邊手臂.png'),key('求助_4右邊手臂.png')
SKIN=(np.median(ORI[520:700,425:455].reshape(-1,3),0)).astype(np.float32);LINE=np.array([.36,.22,.13],np.float32)
LU,LF,RW=157,165,15                                   # 上臂長、前臂長、手腕半寬
_t=BASE[150:650,1000:1500].mean(2);_b=np.asarray(Image.fromarray(_t).resize((25,25),Image.BOX).resize((500,500),Image.BICUBIC));TEX=(1+(_t-_b)*1.3)[...,None].astype(np.float32)
def hand(sh,wr,frm,S,flip=False,reach=148):  # 檢視圖(寬 1100)座標:wr 手腕、frm 前臂上一點;輸出手腕在 (60,130)、朝右的手掌
    w=np.array(wr)*Q;d=w-np.array(frm)*Q;d=d/np.hypot(*d);n=np.array([-d[1],d[0]])
    k=np.arange(-60,61,.5);a=samp(sh,(w[0]+n[0]*k)[None].astype(np.float32),(w[1]+n[1]*k)[None].astype(np.float32))[0,:,3]>.5
    c=120;i=j=c
    while i>0 and a[i-1]:i-=1
    while j<240 and a[j+1]:j+=1
    w=w+n*(k[i]+k[j])/2;half=(k[j]-k[i])/2*S;y,x=np.mgrid[0:260,0:270].astype(np.float32);u,v=x-60,y-130
    q=RW/half;v=v/(q+(1-q)*ss((u-4)/32));u,v=u/S,v/S       # 手腕寬度一律接到同一隻前臂
    if flip:v=-v
    o=samp(sh,w[0]+d[0]*u+n[0]*v,w[1]+d[1]*u+n[1]*v)
    o[:,60+reach:]=0;o[:130-32,:60+24]=0;o[130+32:,:60+24]=0;o[:130-85]=0;o[130+85:]=0                # 只留這隻手,切掉隔壁格的碎片
    m=(o[...,3]>.97)&(o[...,0]>.6)&(o[...,0]>o[...,2]*1.15);g=(SKIN/np.median(o[m][:,:3],0)).astype(np.float32);f=np.clip((o[...,0]-o[...,2]*1.05)/.08,0,1)[...,None]
    o[...,:3]=np.minimum(o[...,:3]*(g*f+1-f),o[...,3:]);return o.astype(np.float32)
S0=1   # 手掌長約 130(頭高 200 的三分之二);原圖各手掌大小不一,逐一校正
HAND=dict(relL=hand(A_L,(269,268),(272,235),.92),phone=hand(A_L,(875,170),(850,215),S0*.82,True,190),index=hand(A_L,(741,500),(750,540),S0*.80,True),
  relR=hand(A_R,(253,262),(261,225),.92,True),chest=hand(A_L,(303,534),(270,570),S0*.73,True),belly=hand(A_R,(756,221),(800,213),S0*.83,True),
  stop=hand(A_R,(343,519),(328,550),S0*.86),open=hand(A_R,(868,592),(830,600),S0*.78))
SL,SR=(457,405),(705,405)
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def armlayer(S,au,af,ah,h,x0=60,y0=180,x1=1160,y1=930):
    r=lambda d:(cos(radians(d)),sin(radians(d)));U,F_,K=r(au),r(af),r(ah);e=(S[0]+LU*U[0],S[1]+LU*U[1]);w=(e[0]+LF*F_[0],e[1]+LF*F_[1])
    xs,ys=(S[0],e[0],w[0],w[0]+200*K[0]),(S[1],e[1],w[1],w[1]+200*K[1]);x0,x1=max(0,int(min(xs))-75),min(W,int(max(xs))+75);y0,y1=max(0,int(min(ys))-75),min(H,int(max(ys))+75)
    y,x=np.mgrid[y0:y1,x0:x1].astype(np.float32);a=x-S[0],y-S[1];b=x-e[0],y-e[1];c=x-w[0],y-w[1]
    ua,va=a[0]*U[0]+a[1]*U[1],-a[0]*U[1]+a[1]*U[0];t=np.clip(ua/LU,0,1);d1=np.hypot(ua-t*LU,va)-(30-5*t)
    ub,vb=b[0]*F_[0]+b[1]*F_[1],-b[0]*F_[1]+b[1]*F_[0];L=LF+25;t=np.clip(ub/LF,0,L/LF);q=np.minimum(t,1);d2=np.hypot(ub-t*LF,vb)-(25+2.5*np.sin(pi*np.clip(q/.5,0,1))-(25-RW)*ss(q*1.05))
    d=smin(d1,d2,9);al=np.clip(.5-d,0,1);ln=np.clip(d+2.7,0,1);sh=np.clip((d+15)/13,0,1)**2*.13
    m=np.clip((d1-d2)/30+.5,0,1)[...,None];tx=TEX[(va+250).astype(int)%500,(ua+100).astype(int)%500]*(1-m)+TEX[(vb+90).astype(int)%500,(ub+100).astype(int)%500]*m
    col=SKIN*tx*(1-sh[...,None]*np.array([.6,1,1.4],np.float32));col=col*(1-ln[...,None])+LINE*ln[...,None];arm=np.dstack([np.clip(col,0,1)*al[...,None],al])
    uh,vh=c[0]*K[0]+c[1]*K[1],-c[0]*K[1]+c[1]*K[0];o=samp(HAND[h],uh+60,vh+130);g=ss((uh+ub-LF)/2/12+.5)[...,None].astype(np.float32);g=np.where((ub<LF-40)[...,None],0,g)
    return arm*(1-g)*(ub<LF+24)[...,None]+o*g+0*arm,x0,y0
# ---------- 時間表 ----------
def wav(n):
    w=wave.open(V+n+'.wav');a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768;sr=w.getframerate();m=int(len(a)*48000/sr);return np.interp(np.arange(m)*sr/48000,np.arange(len(a)),a)
GAP=dict(s1=1.1,s2=1.0,s3=.9,s4=.9,s5=.8);A={};T={};E={};t=0
for n in GAP:
    a=wav(n);t=round((t+GAP[n])*FPS)/FPS;T[n]=t;A[n]=a;t=E[n]=t+len(a)/48000
DUR=round((t+2.4)*FPS)/FPS;N=round(DUR*FPS);at=lambda n,f:T[n]+(E[n]-T[n])*f
def mouths(a):
    h=2000;r=np.array([np.sqrt((a[i:i+h]**2).mean()) for i in range(0,len(a),h)]);r=r/(np.percentile(r,92)+1e-6);o=list(np.where(r<.16,0,np.where(r<.62,1,2)))
    for i in range(2,len(o)):
        if o[i]!=o[i-1] and o[i-1]!=o[i-2]:o[i]=o[i-1]
    return o
M={n:mouths(A[n]) for n in GAP}
def mouth(t):
    for n in GAP:
        if T[n]<=t<E[n]:return M[n][min(len(M[n])-1,int((t-T[n])*FPS))]
    return 0
# ---------- 手勢:每個姿勢只給(上臂角度, 前臂角度, 手腕加彎, 手掌);中間由彈簧平滑帶過,不會跳 ----------
# 角度:0 右、90 下、180 左、270 上;前臂角度的大小差就是轉動方向
# 左邊那隻手全程拿著手機(不會憑空出現或消失),其他手勢都由右邊那隻手做
PO=dict(L0=(95,97,0,'phone'),Lphone=(116,250,-12,'phone'),
 R0=(85,83,0,'relR'),Rchest=(74,220,4,'chest'),Rbelly=(54,171,2,'belly'),Ropen=(55,-10,0,'open'),Rstop=(62,-68,-4,'stop'),Rdip=(57,-28,0,'index'),Ridx=(64,-80,-4,'index'))
KL=[(0,'L0'),(T['s1']+.3,'Lphone'),(E['s1']+.35,'L0'),(T['s5']+.15,'Lphone'),(E['s5']+.45,'L0')]
KR=[(0,'R0'),(T['s2']-.55,'Rchest'),(at('s2',.22),'Rbelly'),(at('s2',.62),'Ropen'),(T['s3']-.5,'Rstop'),(E['s3']+.3,'Rdip'),(T['s4']+.05,'Ridx'),(T['s5']-.45,'Ropen'),(E['s5']+.65,'R0')]
def track(K):
    dt=1/240;n=int((DUR+1)/dt);o=np.zeros((n,3));st=[]
    for j,(wn,z,lag) in enumerate(((11,.95,0),(10,.9,.05),(9,.9,.1))):
        tt=np.arange(n)*dt;g=np.full(n,float(PO[K[0][1]][j]))
        for i in range(1,len(K)):g+=(PO[K[i][1]][j]-PO[K[i-1][1]][j])*ss((tt-K[i][0]-lag)/(.5+abs(PO[K[i][1]][1]-PO[K[i-1][1]][1])/230))
        x,v=g[0],0.
        for i in range(n):v+=(wn*wn*(g[i]-x)-2*z*wn*v)*dt;x+=v*dt;o[i,j]=x
    v=np.gradient(o[:,1],dt);o[:,2]+=o[:,1]-np.clip(.06*v,-18,18)   # 手掌稍微慢半拍跟上
    h=[];cur=PO[K[0][1]][3];i=0
    for k in range(n):   # 前臂轉過一半時換手掌;手機在身後換
        while i+1<len(K) and k*dt>=K[i+1][0]+.02:i+=1
        a=PO[K[i][1]];w=a[3]
        if i:
            b=PO[K[i-1][1]];pr=(o[k,1]-b[1])/(a[1]-b[1]) if a[1]!=b[1] else 1
            if pr>.5:cur=w
        h.append(cur)
    return o,h
TL,TR=track(KL),track(KR)
def pose(t,tr,ph):
    o,h=tr;k=min(len(h)-1,max(0,int(round(t*240))));a=o[k];m=.5+.5*sin(t*.9+ph);up=ss((abs(a[1]-90)-20)/60)
    w=(1.6*sin(t*1.7+ph)+1.3*sin(t*3.1+ph*2))*up*1.0
    return a[0]+.25*w,a[1]+w,a[2]+1.5*w,h[k]
BL=[2.6,at('s2',.1),at('s2',.71),T['s3']-.3,T['s4']-.2,at('s4',.5),at('s5',.23),at('s5',.64),E['s5']+1.1]
def head(t):
    m=mouth(t);b=any(abs(t-x)<.085 for x in BL) and not m;hard=T['s1']-.3<t<E['s3']+.35
    h=HD[7] if b and hard else HD[6] if b else HD[3+m] if hard else HD[8] if not m and t>E['s5'] else HD[m]
    a=.9*sin(t*1.2)+(.9*sin(t*3.9) if m else 0);sh=1.9*sin(2*pi*(t-T['s3'])/.8)*ss((t-T['s3'])/.2)*ss((E['s3']-t)/.3) if T['s3']<t<E['s3'] else 0  # 「不要」時輕輕搖頭
    return rot(h,a+sh,(570-HX),(245-HY),2.2*sh,0)
# ---------- 右邊的小圖 ----------
K_=3;INK=(42,33,28,255);RED=(156,53,23,255);CREAM=(255,250,240,255)
def font(s):
    for f in ('/System/Library/Fonts/STHeiti Medium.ttc','/System/Library/Fonts/PingFang.ttc'):
        if os.path.exists(f):return ImageFont.truetype(f,round(s*K_))
def board(w,h):
    c=Image.new('RGBA',((w+24)*K_,(h+24)*K_),(0,0,0,0));g=ImageDraw.Draw(c);b=lambda o,f,**k:g.rounded_rectangle(((8+o)*K_,(6+o)*K_,(8+o+w)*K_,(6+o+h)*K_),26*K_,fill=f,**k);b(7,(120,70,40,70));b(0,CREAM,outline=INK,width=5*K_);return c,g
def tx(g,x,y,s,size,fill=INK):g.text(((8+x)*K_,(6+y)*K_),s,font=font(size),fill=fill,anchor='mm',stroke_width=round(size*K_/60),stroke_fill=fill)
def done(c):
    a=np.asarray(c.resize((c.width//K_,c.height//K_),Image.LANCZOS)).astype(np.float32)/255;a=a.copy();a[...,:3]*=a[...,3:];return a
def phone(g,cx,cy,s,col):  # 話筒
    c=Image.new('RGBA',g._image.size,(0,0,0,0));q=ImageDraw.Draw(c);X=lambda v:(8+cx)*K_+v*s*K_;Y=lambda v:(6+cy)*K_+v*s*K_
    q.arc((X(-40),Y(-34),X(40),Y(46)),198,342,fill=col,width=round(17*s*K_))
    for d in (-1,1):q.rounded_rectangle((X(d*33-15),Y(-8),X(d*33+15),Y(22)),6*s*K_,fill=col)
    c=c.rotate(135,center=((8+cx)*K_,(6+cy)*K_),resample=Image.BICUBIC);g._image.alpha_composite(c)
def b119():
    c,g=board(500,270);phone(g,100,135,1.35,RED);tx(g,320,112,'119',150,RED);tx(g,320,218,'立即撥打',44);return done(c)
def chips(n):
    c,g=board(560,300)
    for i,s in enumerate(('劇烈或加重的胸痛、腹痛','吐血','大量血便')[:n]):
        y=62+i*88;g.ellipse([(8+34)*K_,(6+y-9)*K_,(8+52)*K_,(6+y+9)*K_],fill=RED);g.text(((8+68)*K_,(6+y)*K_),s,font=font(37),fill=INK,anchor='lm',stroke_width=2,stroke_fill=INK)
    return done(c)
def er():
    c,g=board(500,300);r=lambda x0,y0,x1,y1,f,o=INK:g.rectangle(((8+x0)*K_,(6+y0)*K_,(8+x1)*K_,(6+y1)*K_),fill=f,outline=o,width=4*K_)
    r(95,110,405,262,(226,205,170,255));r(130,40,370,118,RED);tx(g,250,79,'急診',56,CREAM)
    for x in (115,335):
        for y in (135,190):r(x,y,x+50,y+36,(122,150,160,255))
    r(195,150,250,262,(90,115,122,255));r(250,150,305,262,(90,115,122,255));g.line(((8+60)*K_,(6+264)*K_,(8+440)*K_,(6+264)*K_),fill=INK,width=5*K_);return done(c)
def nocar():
    c,g=board(400,330);X=lambda v:(8+v)*K_;Y=lambda v:(6+v)*K_;G=(125,133,84,255)
    g.polygon([(X(135),Y(150)),(X(165),Y(108)),(X(238),Y(108)),(X(272),Y(150))],fill=G,outline=INK,width=4*K_);g.polygon([(X(152),Y(148)),(X(172),Y(119)),(X(196),Y(119)),(X(196),Y(148))],fill=(200,214,214,255));g.polygon([(X(206),Y(148)),(X(206),Y(119)),(X(233),Y(119)),(X(254),Y(148))],fill=(200,214,214,255))
    g.rounded_rectangle((X(105),Y(148),X(298),Y(200)),16*K_,fill=G,outline=INK,width=4*K_)
    for x in (150,252):g.ellipse((X(x-23),Y(178),X(x+23),Y(224)),fill=INK);g.ellipse((X(x-9),Y(192),X(x+9),Y(210)),fill=(190,180,165,255))
    g.ellipse((X(75),Y(35),X(325),Y(285)),outline=RED,width=20*K_);d=115*.7071;g.line((X(200-d),Y(160-d),X(200+d),Y(160+d)),fill=RED,width=20*K_);return done(c)
def tel(a,b,s):
    c,g=board(560,250);phone(g,86,125,1.1,(77,84,41,255));tx(g,338,78,a,42);tx(g,338,165,b,s,RED);return done(c)
CARD=[(b119(),at('s1',.42),T['s2']-.2)]+[(chips(i+1),T['s2']+.1 if i==0 else at('s2',(0,.4,.54)[i]),at('s2',(.4,.54,.7)[i]),i) for i in range(3)]+[(er(),at('s2',.7)+.3,T['s3']-.2),(nocar(),T['s3'],E['s3']+.4),(tel('其他持續不適','聯絡檢查單位',52),at('s4',.12),T['s5']-.05),(tel('花蓮慈院總機','03-8561825',66),T['s5']+.2,DUR+9)]
def frame(t):
    i=min(int(t*240),len(TL[0])-3);sp=max(abs(q[0][i+2,1]-q[0][i,1]) for q in (TL,TR))*120   # 前臂每秒轉幾度
    ns=1 if sp<25 else 8;c=np.zeros_like(BASE)
    for j in range(ns):                                       # 動得快時加一點動態模糊
        u=t+(j/ns)*.5/FPS;b=BASE.copy();l=(*pose(u,TL,2)[:3],pose(t,TL,2)[3]);r=(*pose(u,TR,0)[:3],pose(t,TR,0)[3])   # 同一格只用一種手掌,不重影
        over(b,*armlayer(SL,*l))
        b[300:490,370:790]+=((BASE-b)*SLV_L)[300:490,370:790]
        over(b,*armlayer(SR,*r));b[300:490,370:790]+=((BASE-b)*SLV_R)[300:490,370:790];c+=b/ns
    over(c,head(t),HX,HY)
    b=3*(1-cos(2*pi*t/4))/2;x0,x1,y0,y1=250,930,10,760;R=c[y0:y1+8,x0:x1];Y,X=np.mgrid[y0:y1,x0:x1].astype(np.float32)
    w=ss((X-260)/90)*ss((920-X)/90)*ss((750-Y)/400)*ss((Y-10)/26);c[y0:y1,x0:x1]=samp(np.dstack([np.pad(R,((0,0),(0,1),(0,0)),'edge'),np.ones((R.shape[0],R.shape[1]+1),np.float32)]),X-x0,Y-y0+b*w)[...,:3]
    for im,a,z,*i in CARD:
        if i:   # 條列一條一條加,框不重新淡入
            if not(a<=t<z+(.3 if i[0]==2 else 0)):continue
            u=min(1,(t-a)/.35) if i[0]==0 else 1;u*=min(1,(z+.3-t)/.3) if i[0]==2 else 1
        else:u=np.clip((t-a)/.35,0,1)*np.clip((z+.25-t)/.25,0,1)
        if u>0:
            u=float(ss(u));s=.9+.1*u;l=rs(im,s) if s<.999 else im;over(c,l*u,1262-l.shape[1]/2,285-l.shape[0]/2)
    return c
def save(i):Image.fromarray((np.clip(frame(i/FPS),0,1)*255+.5).astype(np.uint8)).resize((1440,810),Image.LANCZOS).save(OUT+f'frames/{i:05d}.jpg',quality=95,subsampling=0)
if __name__=='__main__':
    print('片長',DUR,{k:round(v,2) for k,v in T.items()})
    if len(sys.argv)>4:
        for s in sys.argv[4:]:
            s={'hang':0}.get(s) if s=='hang' else float(s);Image.fromarray((np.clip(frame(s),0,1)*255+.5).astype(np.uint8)).save(OUT+f's{s:06.2f}.png')
        sys.exit()
    x=np.zeros(int(DUR*48000)+1)
    for n in GAP:i=int(T[n]*48000);x[i:i+len(A[n])]+=A[n]
    w=wave.open(OUT+'voice.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(48000);w.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes());w.close()
    import multiprocessing as mp
    with mp.get_context('fork').Pool(9) as p:p.map(save,range(N),chunksize=12)
