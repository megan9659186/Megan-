# 空腹禁食「禁食後吃了，或禁水後喝了？」麻醉科醫師＋麻醉專科護理師一起說明(紙偶分層:身體+頭+手臂)
# 手臂照 home-nurse.py 的做法:同一隻手臂全程粗細長短固定、手肘平滑轉動,只換手掌並統一大小
# 用法:python3 eat-duo.py <素材資料夾> <配音資料夾(d1 n1 d2 .wav,見 eat-voices.mjs)> <輸出資料夾> [秒數 …]
import sys,os,wave,numpy as np
from PIL import Image,ImageDraw
from math import sin,cos,pi,radians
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
BASE,ORI=rgb(D+'吃喝_1底圖.png')/255,rgb(D+'吃喝_0原圖.png')/255;H,W=BASE.shape[:2]
def poly(pts):
    m=Image.new('L',(W*2,H*2));ImageDraw.Draw(m).polygon([(x*2,y*2) for x,y in pts],fill=255);return (np.asarray(m.resize((W,H),Image.BOX)).astype(np.float32)/255)[...,None]
# 護理師兩個短袖(手臂從袖子底下出來)
SLV=poly([(988,358),(985,360),(932,462),(934,467),(950,472),(980,484),(1003,498),(1018,513),(1022,500),(1020,450),(1005,410),(992,365)])+\
    poly([(1212,358),(1218,360),(1272,462),(1270,468),(1250,477),(1222,490),(1200,502),(1191,514),(1185,500),(1186,460),(1196,420),(1210,366)])

# ---------- 頭:九格對齊第一格,再對準原圖的位置與大小 ----------
def heads(f,guess,scales):
    h=key(f);cw,ch=h.shape[1]//3,h.shape[0]//3;cells=[]
    for i in range(9):
        c=h[i//3*ch:(i//3+1)*ch,i%3*cw:(i%3+1)*cw].copy();c[...,:][c[...,3]<.02]=0;cells.append(c)
    ref=cells[0][...,3];out=[cells[0]]
    for c in cells[1:]:   # 用輪廓對齊到第一格(只看上半部的頭髮/帽子與兩側,避免嘴巴影響)
        best=None
        for dy in range(-24,25,2):
            for dx in range(-24,25,2):
                e=np.abs(np.roll(np.roll(c[...,3],dy,0),dx,1)[::3,::3]-ref[::3,::3]).mean()
                if best is None or e<best[0]:best=(e,dx,dy)
        _,dx,dy=best;b=best
        for ddy in (-1,0,1):
            for ddx in (-1,0,1):
                e=np.abs(np.roll(np.roll(c[...,3],dy+ddy,0),dx+ddx,1)-ref).mean()
                if e<b[0]:b=(e,dx+ddx,dy+ddy)
        out.append(np.roll(np.roll(c,b[2],0),b[1],1))
    ys,xs=np.where(ref>.5);y0,y1,x0,x1=ys.min()-6,ys.max()+6,xs.min()-6,xs.max()+6
    out=[c[y0:y1,x0:x1] for c in out]
    best=None
    for s in scales:   # 和原圖比對,找大小與位置
        l=rs(out[0],s);m=l[...,3]>.95;gx,gy=guess
        for oy in range(max(0,gy-30),gy+31,3):
            for ox in range(gx-30,gx+31,3):
                o=ORI[oy:oy+l.shape[0],ox:ox+l.shape[1]];e=np.abs(o[m]-l[m][:,:3]).mean()
                if best is None or e<best[0]:best=(e,s,ox,oy)
    e,s,ox,oy=best;l=rs(out[0],s);m=l[...,3]>.95
    for oy2 in range(max(0,oy-3),oy+4):
        for ox2 in range(ox-3,ox+4):
            o=ORI[oy2:oy2+l.shape[0],ox2:ox2+l.shape[1]];e2=np.abs(o[m]-l[m][:,:3]).mean()
            if e2<e:e,ox,oy=e2,ox2,oy2
    HD=[rs(c,s) for c in out];m=HD[0][...,3]>.97;o=ORI[oy:oy+HD[0].shape[0],ox:ox+HD[0].shape[1]];g=(o[m].mean(0)/HD[0][m][:,:3].mean(0)).astype(np.float32)
    for q in HD:q[...,:3]=np.minimum(q[...,:3]*g,q[...,3:])
    print(f,'scale',round(s,3),'pos',ox,oy,'err',round(float(e),4))
    return HD,ox,oy
HDD,DX,DY=heads('吃喝_2醫師頭.png',(442,14),np.arange(.66,.78,.01))
HDN,NX,NY=heads('吃喝_3護理師頭.png',(1003,74),np.arange(.72,.84,.01))
def rot(l,deg,px,py,dx=0,dy=0):
    h,w=l.shape[:2];y,x=np.mgrid[0:h,0:w].astype(np.float32);a=radians(deg);x=x-px-dx;y=y-py-dy;return samp(l,x*cos(a)+y*sin(a)+px,-x*sin(a)+y*cos(a)+py)

# ---------- 脖子:用原圖的脖子蓋掉底圖那段「假人脖子」,頭和脖子才接得起來 ----------
def _skin(a):r,g,b=a[...,0],a[...,1],a[...,2];return (r>g)&(g>b)&(r-b>.18)&(r>.45)
def _feather(m,k=3):
    im=Image.fromarray((m*255).astype(np.uint8));from PIL import ImageFilter
    return (np.asarray(im.filter(ImageFilter.MaxFilter(2*k+1)).filter(ImageFilter.GaussianBlur(k))).astype(np.float32)/255)
for x0,x1,y0,y1 in ((490,612,170,330),(1046,1156,250,392)):
    m=np.zeros((H,W),np.float32);sub=_skin(ORI[y0:y1,x0:x1])|_skin(BASE[y0:y1,x0:x1]);m[y0:y1,x0:x1]=sub;m=_feather(m,4)[...,None]
    BASE=BASE*(1-m)+ORI*m

# ---------- 手臂:從原圖剪下來(上臂、前臂兩片,手另外一片),只在肩膀和手肘轉動,像紙偶 ----------
_d=np.abs(ORI-BASE).sum(2)
APOLY=dict(DL=[(380,322),(428,322),(432,470),(431,660),(426,700),(428,745),(446,760),(446,905),(328,905),(330,640),(342,520),(370,400)],
 DR=[(664,322),(712,322),(738,440),(764,560),(764,905),(654,905),(654,760),(674,745),(676,700),(668,660),(668,470),(670,400)],
 NL=[(942,468),(1022,468),(1012,590),(1003,600),(1003,720),(1006,905),(924,905),(930,700),(944,600)],
 NR=[(1180,468),(1262,468),(1264,600),(1284,905),(1206,905),(1206,720),(1205,570),(1192,520)])
# 肩膀、手肘、手腕(原圖上的位置)
JOINT=dict(DL=((405,345),(386,560),(379,745)),DR=((690,345),(711,565),(710,745)),NL=((992,440),(976,630),(957,752)),NR=((1210,440),(1229,630),(1248,752)))
RE=dict(DL=40,DR=40,NL=24,NR=24)
def _ang(a,b):return float(np.degrees(np.arctan2(b[1]-a[1],b[0]-a[0])))
PIECE={};REST={};_r,_g,_b=ORI[...,0],ORI[...,1],ORI[...,2];_bare=(_r>_g)&(_g>_b)&(_r-_b>.36)&(_r>.66);_mx=ORI[...,:3].max(-1);_coat=(ORI[...,:3].mean(-1)>.55)&(_mx-ORI[...,:3].min(-1)<.30)   # 白袍:亮、低彩度
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
for nm,pts in APOLY.items():
    S0,E0,W0=[np.array(p,np.float32) for p in JOINT[nm]]
    m=(poly(pts)[...,0]>.5)&(((_d>45/255)|_bare) if nm[0]=='D' else _bare)   # 醫師:和底圖不同的地方;護理師:皮膚色(手臂和褲子在底圖上重疊)
    u=(E0-S0)/np.hypot(*(E0-S0));f=(W0-E0)/np.hypot(*(W0-E0))
    tf=(xx-E0[0])*f[0]+(yy-E0[1])*f[1];LFo=float(np.hypot(*(W0-E0)))
    from PIL import ImageFilter
    _o=lambda b,k:np.asarray(Image.fromarray((b*255).astype(np.uint8)).filter(ImageFilter.MinFilter(k)).filter(ImageFilter.MaxFilter(k)))>127
    arm=_o(m,7)&(tf<=LFo+2)   # 先去掉零星的點和細線,再把每一列補滿
    for y in range(int(S0[1])-30,int(W0[1])+4):
        r=np.where(arm[y])[0]
        if len(r)>1:arm[y,r.min():r.max()+1]=True
    arm&=poly(pts)[...,0]>.5
    from PIL import ImageFilter
    arm=np.asarray(Image.fromarray((arm*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2.5)))>127   # 邊緣順一點,轉動時不會有鋸齒
    arm=np.asarray(Image.fromarray((arm*255).astype(np.uint8)).filter(ImageFilter.MinFilter(3) if nm[0]=='D' else ImageFilter.MaxFilter(5)))>127   # 醫師內縮 1 像素;護理師外擴 2 像素,把深色輪廓線帶進來,手臂才不會變細
    al=_feather(arm,0) if False else arm.astype(np.float32)
    from PIL import ImageFilter
    al=np.asarray(Image.fromarray((al*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8))).astype(np.float32)/255*arm.astype(np.float32)**0
    al=np.minimum(al,1)*(poly(pts)[...,0])
    tu=(xx-S0[0])*u[0]+(yy-S0[1])*u[1];LUo=float(np.hypot(*(E0-S0)));disk=np.hypot(xx-E0[0],yy-E0[1])<RE[nm]
    up=al*((tu<=LUo)&~(disk&(tf>=-RE[nm]*.2))&(tf<=LFo+2))   # 上臂到手肘為止
    lo=al*(((tf>=0)|disk)&(tf<=LFo+6)&((tu>LUo-RE[nm])|disk))   # 前臂連同手肘圓頭一起轉,不會留下殘片
    def crop(a):
        ys,xs=np.where(a>0);y0,y1,x0,x1=ys.min(),ys.max()+1,xs.min(),xs.max()+1;return np.dstack([ORI[y0:y1,x0:x1]*a[y0:y1,x0:x1,None],a[y0:y1,x0:x1]]).astype(np.float32),x0,y0
    PIECE[nm]=(crop(up),crop(lo))
    # 手(連同手腕下一點):做成和手勢手掌一樣的格式
    hm=np.asarray(Image.fromarray(((m&(tf>LFo-6))*255).astype(np.uint8)).filter(ImageFilter.MinFilter(1) if nm[0]=='D' else ImageFilter.MaxFilter(5)))>127
    REST[nm]=np.dstack([ORI*hm[...,None],hm.astype(np.float32)]).astype(np.float32)
def place(c,pc,P,th,Q):   # 把一片 pc(以原圖 P 點為軸)轉 th 度後放到 Q
    im,ox,oy=pc;h,w=im.shape[:2];P=np.array(P,np.float32);Q=np.array(Q,np.float32);a=radians(th);R=np.array([[cos(a),-sin(a)],[sin(a),cos(a)]],np.float32)
    cs=np.array([[ox,oy],[ox+w,oy],[ox,oy+h],[ox+w,oy+h]],np.float32);d=(cs-P)@R.T+Q;x0,y0=np.floor(d.min(0)).astype(int)-2;x1,y1=np.ceil(d.max(0)).astype(int)+2
    x0,y0=max(0,x0),max(0,y0);x1,y1=min(W,x1),min(H,y1)
    if x1<=x0 or y1<=y0:return
    Y,X=np.mgrid[y0:y1,x0:x1].astype(np.float32);dx,dy=X-Q[0],Y-Q[1];sx=P[0]+cos(a)*dx+sin(a)*dy-ox;sy=P[1]-sin(a)*dx+cos(a)*dy-oy
    l=samp(im,sx,sy);r=c[y0:y1,x0:x1];r*=1-l[...,3:];r+=l[...,:3]

# ---------- 手掌:原圖的手當休息姿勢;手勢的手從手臂圖取出,長度和手腕寬度對齊原圖的手 ----------
AD,AN=key('吃喝_4醫師手臂.png'),key('吃喝_5護理師手臂.png')
def hand(sh,wr,frm,L=None,skin=None,rw=None):   # 輸出:手腕在 (60,130)、朝右;傳回 (圖, 手長, 手腕半寬)
    w=np.array(wr,float);d=w-np.array(frm,float);d=d/np.hypot(*d);n=np.array([-d[1],d[0]])
    k=np.arange(-60,61,.5);a=samp(sh,(w[0]+n[0]*k)[None].astype(np.float32),(w[1]+n[1]*k)[None].astype(np.float32))[0,:,3]>.5
    on=np.where(a)[0];c=int(on[np.argmin(np.abs(on-120))]);i=j=c   # 從離手腕點最近的那一段手臂量寬度
    while i>0 and a[i-1]:i-=1
    while j<240 and a[j+1]:j+=1
    w=w+n*(k[i]+k[j])/2;half=(k[j]-k[i])/2
    u=np.arange(0,260,.5);vv=np.arange(-75,76,1.5);UU,VV=np.meshgrid(u,vv)
    al=(samp(sh,(w[0]+d[0]*UU+n[0]*VV).astype(np.float32),(w[1]+d[1]*UU+n[1]*VV).astype(np.float32))[...,3]>.5).any(0);ln=float(u[np.argmin(al)] if not al.all() else u[-1])
    if L is None:L,rw=ln,half
    S=L/ln;y,x=np.mgrid[0:300,0:300].astype(np.float32);uu,v=x-60,y-130
    q=rw/(half*S);v=v/(q+(1-q)*ss((uu-4)/32));uu,v=uu/S,v/S
    o=samp(sh,w[0]+d[0]*uu+n[0]*v,w[1]+d[1]*uu+n[1]*v)
    o[:,60+int(L)+12:]=0;o[:130-int(rw)-16,:60+20]=0;o[130+int(rw)+16:,:60+20]=0;o[:,:54]=0;o[:max(0,130-int(L*.7))]=0;o[130+int(L*.7):]=0
    if skin is not None:
        m=(o[...,3]>.97)&(o[...,0]>.6)&(o[...,0]>o[...,2]*1.15);g=(skin/np.median(o[m][:,:3],0)).astype(np.float32);f=np.clip((o[...,0]-o[...,2]*1.05)/.08,0,1)[...,None]
        o[...,:3]=np.minimum(o[...,:3]*(g*f+1-f),o[...,3:])
    return o.astype(np.float32),L,half
HAND={};HL={}
for nm in JOINT:
    S0,E0,W0=JOINT[nm];o,L,hw=hand(REST[nm],W0,E0);HAND[nm+'0']=o;HL[nm]=(L,hw,np.median(ORI[int(W0[1])-50:int(W0[1])-15,int(W0[0])-6:int(W0[0])+6].reshape(-1,3),0).astype(np.float32))
def gh(nm,sh,wr,frm,k=1):L,hw,sk=HL[nm];return hand(sh,wr,frm,L*k,sk,hw)[0]
HAND.update(idx=gh('DL',AD,(556,152),(558,205),1.05),chestL=gh('DL',AD,(1512,218),(1472,252)),presR=gh('DR',AD,(1128,692),(1078,695)),
 nchest=gh('NL',AN,(705,590),(662,638)),n1=gh('NR',AN,(775,165),(752,212),1.05),n2=gh('NR',AN,(1215,165),(1192,212),1.05),n3=gh('NR',AN,(1655,165),(1632,212),1.05))
def armlayer(c,nm,du,af,ah,h):
    S0,E0,W0=JOINT[nm];up,lo=PIECE[nm];au0,af0=_ang(S0,E0),_ang(E0,W0);LF=float(np.hypot(W0[0]-E0[0],W0[1]-E0[1]))
    a=radians(du);E=(S0[0]+cos(a)*(E0[0]-S0[0])-sin(a)*(E0[1]-S0[1]),S0[1]+sin(a)*(E0[0]-S0[0])+cos(a)*(E0[1]-S0[1]))
    sh=-3*float(ss((abs(((af-af0+180)%360)-180)-30)/90))   # 手舉起來時肩膀稍微上提
    S1=(S0[0],S0[1]+sh);E=(E[0],E[1]+sh)
    place(c,up,S0,du,S1)
    place(c,lo,E0,af-af0,E)
    Wn=(E[0]+LF*cos(radians(af)),E[1]+LF*sin(radians(af)))
    place(c,(HAND[h],0,0),(60,130),ah,Wn)
# ---------- 時間表 ----------
def wav(n):
    w=wave.open(V+n+'.wav');a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768;sr=w.getframerate();m=int(len(a)*48000/sr);return np.interp(np.arange(m)*sr/48000,np.arange(len(a)),a)
GAP=dict(d1=.8,n1=.5,d2=.6);WHO=dict(d1='D',n1='N',d2='D');A={};T={};E={};t=0
for n in GAP:
    a=wav(n);t=round((t+GAP[n])*FPS)/FPS;T[n]=t;A[n]=a;t=E[n]=t+len(a)/48000
DUR=round((t+2.0)*FPS)/FPS;N=round(DUR*FPS)
def mouths(a):
    h=2000;r=np.array([np.sqrt((a[i:i+h]**2).mean()) for i in range(0,len(a),h)]);r=r/(np.percentile(r,92)+1e-6);o=list(np.where(r<.16,0,np.where(r<.62,1,2)))
    for i in range(2,len(o)):
        if o[i]!=o[i-1] and o[i-1]!=o[i-2]:o[i]=o[i-1]
    return o
M={n:mouths(A[n]) for n in GAP}
def mouth(t,who):
    for n in GAP:
        if WHO[n]==who and T[n]<=t<E[n]:return M[n][min(len(M[n])-1,int((t-T[n])*FPS))]
    return 0
# ---------- 手勢:(上臂從原位轉幾度, 前臂角度, 手掌加彎, 手掌);角度 0 右、90 下、180 左、270 上 ----------
# 動作小、靠近身體:上臂只轉一點點,主要是手肘彎起來
_a0={k:_ang(JOINT[k][1],JOINT[k][2]) for k in JOINT}
PO=dict(DL0=(0,_a0['DL'],0,'DL0'),DLidx=(13,268,-6,'idx'),DLchest=(-5,-35,0,'chestL'),
 DR0=(0,_a0['DR'],0,'DR0'),DRpres=(-4,55,-14,'presR'),
 NL0=(0,_a0['NL'],0,'NL0'),NLchest=(-4,-42,14,'nchest'),
 NR0=(0,_a0['NR'],0,'NR0'),NR1=(-9,-72,-4,'n1'),NR2=(-9,-72,-4,'n2'),NR3=(-9,-72,-4,'n3'))
at=lambda n,s:T[n]+s
KDL=[(0,'DL0'),(at('d1',-.2),'DLidx'),(E['d1']+.3,'DL0')]
KDR=[(0,'DR0'),(at('d2',-.15),'DRpres'),(at('d2',1.5),'DR0')]
KNL=[(0,'NL0'),(at('n1',-.05),'NLchest'),(at('n1',1.75),'NL0'),(at('d2',.15),'NLchest'),(at('d2',1.75),'NL0')]
KNR=[(0,'NR0'),(at('n1',1.85),'NR1'),(at('n1',3.2),'NR2'),(at('n1',3.62),'NR3'),(E['n1']+.5,'NR0')]
def track(K):
    dt=1/240;n=int((DUR+1)/dt);o=np.zeros((n,3))
    for j,(wn,z,lag) in enumerate(((11,.95,0),(10,.9,.05),(9,.9,.1))):
        tt=np.arange(n)*dt;g=np.full(n,float(PO[K[0][1]][j]))
        for i in range(1,len(K)):g+=(PO[K[i][1]][j]-PO[K[i-1][1]][j])*ss((tt-K[i][0]-lag)/(.35+abs(PO[K[i][1]][1]-PO[K[i-1][1]][1])/330))
        x,v=g[0],0.
        for i in range(n):v+=(wn*wn*(g[i]-x)-2*z*wn*v)*dt;x+=v*dt;o[i,j]=x
    v=np.gradient(o[:,1],dt);o[:,2]+=o[:,1]-np.clip(.06*v,-18,18)
    h=[];cur=PO[K[0][1]][3];i=0
    for k in range(n):   # 前臂轉過一半時換手掌;同一個手臂位置只換手指(比 1、2、3)
        while i+1<len(K) and k*dt>=K[i+1][0]+.02:i+=1
        a=PO[K[i][1]]
        if i:
            b=PO[K[i-1][1]];pr=(o[k,1]-b[1])/(a[1]-b[1]) if a[1]!=b[1] else 1
            if pr>.5:cur=a[3]
        h.append(cur)
    return o,h
TR={k:track(v) for k,v in dict(DL=KDL,DR=KDR,NL=KNL,NR=KNR).items()};PH=dict(DL=0,DR=1.7,NL=3.1,NR=4.4)
def pose(t,nm,ht):
    o,h=TR[nm];k=min(len(h)-1,max(0,int(round(t*240))));a=o[k];up=ss((abs(a[1]-90)-20)/60);w=(1.0*sin(t*1.7+PH[nm])+.8*sin(t*3.1+PH[nm]*2))*up
    return a[0]+.25*w,a[1]+w,a[2]+1.5*w,h[min(len(h)-1,max(0,int(round(ht*240))))]
# ---------- 頭:說話嘴型、眨眼、點頭 ----------
BLD=[2.2,at('n1',.6),at('n1',3.0),at('d2',2.2),E['d2']+1.2];BLN=[1.3,at('d1',2.9),at('n1',4.3),at('d2',.9),E['d2']+.6]
def nod(t,a,z,amp):return amp*sin(pi*np.clip((t-a)/(z-a),0,1))**2 if a<t<z else 0
def head(t,who):
    m=mouth(t,who);HD=HDD if who=='D' else HDN;bl=any(abs(t-x)<.085 for x in (BLD if who=='D' else BLN)) and not m
    hard=(T['d1']-.2<t<E['d1']+.3) if who=='D' else (T['n1']-.1<t<at('n1',1.9))   # 問問題、交代「立即告訴」時表情認真
    end=t>E['d2']+.25
    h=HD[7] if bl and hard else HD[6] if bl else HD[3+m] if hard else HD[8] if (end and not m) else HD[m]
    a=.3*sin(t*1.1+(0 if who=='D' else 2))+(.25*sin(t*3.3) if m else 0)
    if who=='D':n_=nod(t,at('n1',.3),at('n1',1.3),3.2)+nod(t,at('n1',3.0),at('n1',4.1),2.6)+nod(t,at('d2',1.3),at('d2',2.4),3.2)
    else:n_=nod(t,at('d2',.2),at('d2',1.2),3.2)+nod(t,at('d2',2.0),at('d2',3.0),2.4)
    lis=lambda n:float(ss((t-T[n]-.1)/.5)*ss((E[n]+.4-t)/.5))
    px,py=(h.shape[1]/2,h.shape[0]-10);return rot(h,a,px,py,0,n_*.7),n_   # 點頭只往下 2 像素左右
def frame(t):
    sp=max(abs(TR[k][0][min(int(t*240)+2,len(TR[k][1])-1),1]-TR[k][0][min(int(t*240),len(TR[k][1])-1),1]) for k in TR)*120
    ns=1;acc=np.zeros_like(BASE)   # 不加動態模糊(會像殘影)
    for j in range(ns):   # 動得快時加一點動態模糊(同一格只用一種手掌)
        u=t+(j/ns)*.5/FPS;b=BASE.copy()
        for nm in ('NL','NR'):armlayer(b,nm,*pose(u,nm,t))
        b[340:530,920:1290]+=((BASE-b)*SLV)[340:530,920:1290]   # 護理師短袖蓋在手臂上面
        for nm in ('DR','DL'):armlayer(b,nm,*pose(u,nm,t))
        acc+=b/ns
    c=acc
    for who,X,Y in (('D',DX,DY),('N',NX,NY)):
        h,_=head(t,who);over(c,h,X,Y)
    for x0,x1,y0,y1,ph in ((300,800,0,800,0),(900,1300,40,800,1.3)):   # 呼吸:上半身輕輕起伏,兩人節奏錯開
        bb=3*(1-cos(2*pi*t/(4 if ph==0 else 3.6)+ph))/2;R=c[y0:y1+8,x0:x1];Yy,Xx=np.mgrid[y0:y1,x0:x1].astype(np.float32)
        w=ss((Xx-x0-10)/90)*ss((x1-10-Xx)/90)*ss((y1-Yy)/420)*ss((Yy-y0)/26)
        c[y0:y1,x0:x1]=samp(np.dstack([np.pad(R,((0,0),(0,1),(0,0)),'edge'),np.ones((R.shape[0],R.shape[1]+1),np.float32)]),Xx-x0,Yy-y0+bb*w)[...,:3]
    return c
def save(i):Image.fromarray((np.clip(frame(i/FPS),0,1)*255+.5).astype(np.uint8)).resize((1440,810),Image.LANCZOS).save(OUT+f'frames/{i:05d}.jpg',quality=95,subsampling=0)
if __name__=='__main__':
    print('片長',DUR,{k:round(v,2) for k,v in T.items()},{k:round(v,2) for k,v in E.items()})
    if len(sys.argv)>4:
        for s in sys.argv[4:]:
            s=float(s);Image.fromarray((np.clip(frame(s),0,1)*255+.5).astype(np.uint8)).save(OUT+f's{s:06.2f}.png')
        sys.exit()
    x=np.zeros(int(DUR*48000)+1)
    for n in GAP:i=int(T[n]*48000);x[i:i+len(A[n])]+=A[n]
    w=wave.open(OUT+'voice.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(48000);w.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes());w.close()
    import multiprocessing as mp
    with mp.get_context('fork').Pool(9) as p:p.map(save,range(N),chunksize=12)
