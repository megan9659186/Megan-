# 第一幕「麻醉科醫師評估」動畫:紙偶分層(底圖+頭+手臂),依配音長度排時間、對嘴
# 用法:python3 visit.py <素材資料夾> <配音資料夾(a1.wav…d7.wav,見 visit-voices.mjs)> <輸出資料夾> [秒數 …]
#   給秒數只輸出那幾格 PNG;不給就輸出 frames/%05d.jpg 與 visit.wav、cues.json。需要 numpy、Pillow
import sys,os,json,wave,numpy as np
from PIL import Image,ImageDraw,ImageFont
from math import sin,cos,pi,radians
from multiprocessing import Pool
D,V,OUT=[p+'/' for p in sys.argv[1:4]];HERE=os.path.dirname(os.path.abspath(__file__))+'/';FPS=24
os.makedirs(OUT+'frames',exist_ok=True)
ss=lambda x:(lambda x:x*x*(3-2*x))(np.clip(x,0,1))
rgb=lambda f:np.asarray(Image.open(f).convert('RGB')).astype(np.float32)
def key(f,skin=True):                 # 去綠幕 → 預乘 RGBA(0–1)
    a=rgb(D+f);ex=a[...,1]-np.maximum(a[...,0],a[...,2]);al=1-np.clip((ex-12)/190,0,1);al[al<.06]=0
    c=np.clip((a-(1-al[...,None])*np.array([0,250,0],np.float32))/np.maximum(al,.02)[...,None],0,255)
    c[...,1]=np.minimum(c[...,1],np.maximum(c[...,0],c[...,2]))
    m=(ex>6)&(c[...,1]>.8*c[...,0])&(c[...,2]<.6*c[...,0]);c[...,1][m]=c[...,0][m]*.58;c[...,2][m]=c[...,0][m]*.32
    return np.dstack([c*al[...,None]/255,al]).astype(np.float32)
def rs(im,s):return np.clip(np.dstack([np.asarray(Image.fromarray(im[...,i]).resize((round(im.shape[1]*s),round(im.shape[0]*s)),Image.LANCZOS)) for i in range(im.shape[2])]),0,1)
def samp(im,x,y):
    h,w=im.shape[:2];x0=np.floor(x).astype(int);y0=np.floor(y).astype(int);fx=(x-x0)[...,None].astype(np.float32);fy=(y-y0)[...,None].astype(np.float32)
    ok=((x0>=0)&(y0>=0)&(x0<w-1)&(y0<h-1))[...,None];x0=np.clip(x0,0,w-2);y0=np.clip(y0,0,h-2)
    return ((im[y0,x0]*(1-fx)+im[y0,x0+1]*fx)*(1-fy)+(im[y0+1,x0]*(1-fx)+im[y0+1,x0+1]*fx)*fy)*ok
def over(b,l,x,y):
    x,y=int(x),int(y);h,w=l.shape[:2];y0,x0=max(0,-y),max(0,-x);l=l[y0:,x0:];r=b[y+y0:y+h,x+x0:x+w];l=l[:r.shape[0],:r.shape[1]];r*=1-l[...,3:];r+=l[...,:3]
BASE,ORI=rgb(D+'評估_1底圖.png')/255,rgb(D+'麻醉科醫師評估.png')/255;H,W=BASE.shape[:2]

def poly(pts):
    m=Image.new('L',(W*2,H*2));ImageDraw.Draw(m).polygon([(x*2,y*2) for x,y in pts],fill=255);return (np.asarray(m.resize((W,H),Image.BOX)).astype(np.float32)/255)[...,None]
_n=poly([(340,290),(372,285),(383,306),(402,312),(394,329),(366,344),(350,322)]);BASE=BASE*(1-_n)+ORI*_n   # 阿伯下巴底下的脖子用原圖的
COAT=poly([(1302,318),(1286,334),(1256,354),(1247,384),(1244,442),(1240,482),(1238,491),(1221,498),(1205,519),(1209,527),(1225,529),(1300,526),(1500,526),(1500,318)]) # 醫師的身體和另一隻手:蓋在手臂前面
def tone(l,x,y):            # 把零件的顏色調到和原圖同一個位置一樣(原圖光線較暗)
    h,w=l.shape[:2];m=l[...,3]>.95;o=ORI[y:y+h,x:x+w][m];s=l[...,:3][m]
    return [(0,o[:,i].mean()/s[:,i].mean()) for i in range(3)]
def paint(l,t):
    o=l.copy()
    for i,(a,b) in enumerate(t):o[...,i]=np.clip(l[...,i]*b+a*l[...,3],0,l[...,3])
    return o
# ---------- 頭:每格切出來,對到第 1 格的位置 ----------
def cells(sh,rb):
    o=[]
    for i in range(9):
        c=np.zeros((420,512,4),np.float32);s=sh[rb[i//3]:rb[i//3+1],i%3*512:i%3*512+512][:400];c[20:20+s.shape[0]]=s;o.append(c)
    return o
def heads(f,rb,off,S,bx,by,X,Y): # off:各格相對第 1 格的位移;(bx,by) 第 1 格頭的左上角,落在畫面 (X,Y)
    C=cells(key(f),rb);o=[];yy,xx=np.mgrid[0:420,0:512].astype(np.float32)
    for c,(dx,dy) in zip(C,off):o.append(rs(samp(c,xx+dx+.001,yy+dy+.001),S))
    ox,oy=round(X-bx*S),round(Y-by*S);t=tone(o[0],ox,oy);return [paint(x,t) for x in o],ox,oy
DOC,DX,DY=heads('評估_2醫師頭.png',[0,325,665,1024],[(0,0),(-33,0),(-65,0),(-3,-6),(-35,-6),(-67,-6),(0,7),(-35,-3),(-63,7)],.706,177,45,1222,134)
ABO,AX,AY=heads('評估_3阿伯頭.png',[0,316,640,1024],[(0,0),(-52,0),(-100,0),(0,5),(-52,5),(-100,5),(1,3),(-48,-2),(-112,10)],.654,153,43,282,143)
def graft(face,mouth):      # 眼神用 face,嘴巴用 mouth
    h,w=face.shape[:2];y,x=np.mgrid[0:h,0:w];d=((x-393*.654)/(50*.654))**2+((y-264*.654)/(26*.654))**2;m=ss((1.25-d)/.5)[...,None].astype(np.float32);return face*(1-m)+mouth*m
ABOR=[graft(ABO[4],ABO[i]) for i in (0,1,2)]; ABOQ=[graft(ABO[5],ABO[i]) for i in (0,1,2)]
def rot(l,deg,px,py,dy=0):  # 繞脖子輕轉
    if abs(deg)<.02 and abs(dy)<.02:return l
    h,w=l.shape[:2];y,x=np.mgrid[0:h,0:w].astype(np.float32);a=radians(deg);x=x-px;y=y-py-dy;return samp(l,x*cos(a)+y*sin(a)+px,-x*sin(a)+y*cos(a)+py)

# ---------- 醫師的手臂:以肩膀為原點,手肘以後可以轉、可以平移 ----------
S=.495;ar=key('評估_4醫師手臂.png');SH=[(656,41),(1380,39),(656,433),(1380,433)]
ARM=[]
for x,y in SH:
    c=np.zeros((410,680,4),np.float32);x0,y0=x-585,y-20;s=ar[max(0,y0):y0+(385 if y<100 else 375),x0:min(1536,x0+680)];c[max(0,-y0):max(0,-y0)+s.shape[0],:s.shape[1]]=s;ARM.append(rs(c,S))
OX,OY=1269-round(585*S),340-round(20*S)
def split(l):               # 皮膚的比例(0 衣服、1 皮膚)
    return ss((.64-l[...,2]/np.maximum(l[...,0],.02))/.12)
def tint(l):                # 衣服、皮膚分開對到原圖的顏色
    k=split(l)[...,None].astype(np.float32);o=l.copy();o[...,:3]=np.minimum(l[...,:3]*(GC*(1-k)+GS*k),l[...,3:]);return o
_o=np.median(ORI[440:490,1140:1225].reshape(-1,3),0);_h=np.median(ORI[405:425,1050:1095].reshape(-1,3),0);_l=ARM[0];_m=_l[...,3]>.97
GC=(_o/np.median(_l[_m&(split(_l)<.05)][:,:3],0)).astype(np.float32);GS=(_h/np.median(_l[_m&(split(_l)>.95)][:,:3],0)).astype(np.float32)
ARM=[tint(a) for a in ARM];MOUSE=rs(ar[876:975,660:872],S);MOUSE[...,:3]*=.85
EL=[((585-66)*S,(20+290)*S),((585-40)*S,(20+285)*S)]
REST=1                      # 手放桌上時,整隻手臂往下一點才貼到桌面
def arm(k,th,tx=0,ty=0):    # th>0:前臂往下
    e=EL[0 if k==0 else 1];h,w=ARM[k].shape[:2];P=70;y,x=np.mgrid[-P:h+P,-30:w].astype(np.float32);f=ss((e[0]+18-x)/70)
    x=x-tx*f-e[0];y=y-ty*f-e[1];a=-np.radians(th*f);return samp(ARM[k],x*np.cos(a)+y*np.sin(a)+e[0],-x*np.sin(a)+y*np.cos(a)+e[1]),-30,-P
MX,MY=OX+round((98-76+585-585)*S)+4,OY+REST+round((20+(746*1.0-433)*1.0)*S)

# ---------- 時間表:依配音長度 ----------
def wav(n):
    w=wave.open(V+n+'.wav');a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768;sr=w.getframerate();n2=int(len(a)*48000/sr);return np.interp(np.arange(n2)*sr/48000,np.arange(len(a)),a)
GAP=dict(a1=.9,d1=.55,d2=3.4,a2=.6,a3=.3,d3=.5,d31=.7,d32=.55,d33=.6,d4=1.0,d5=.45,d6=.4,d7=2.3);A={};T={};E={};t=0
for n in GAP:
    a=wav(n);t+=GAP[n];T[n]=round(t*FPS)/FPS;A[n]=a;t=E[n]=T[n]+len(a)/48000
DUR=round((t+2.2)*FPS)/FPS;N=round(DUR*FPS)
def mouths(n):              # 每格嘴型 0 閉 1 微張 2 全張,至少停 2 格
    a=A[n];h=2000;r=np.array([np.sqrt((a[i:i+h]**2).mean()) for i in range(0,len(a),h)]);p=np.percentile(r,92)+1e-6;r=r/p;m=np.where(r<.16,0,np.where(r<.62,1,2));o=list(m)
    for i in range(1,len(o)):
        if o[i]!=o[i-1] and i>1 and o[i-1]!=o[i-2]:o[i]=o[i-1]
    return o
M={n:mouths(n) for n in GAP}
def mouth(who,t):
    for n in GAP:
        if n[0]==who and T[n]<=t<E[n]:m=M[n];return m[min(len(m)-1,int((t-T[n])*FPS))]
    return 0
def kf(t,K):
    for (a,u),(b,v) in zip(K,K[1:]):
        if t<=b:return u+(v-u)*(0 if t<=a else float(ss((t-a)/(b-a))))
    return K[-1][1]
inn=lambda t,a,b:a<=t<b
# 醫師看電腦的時段、抬頭看阿伯的時間
PC0,PC1=E['d1']-.1,T['d2']+1.55
def blink(t,L):return any(abs(t-b)<.085 for b in L)
BD=[T['d31']+2,T['d31']+5.6,T['d32']+1.9,T['d33']-.3,T['d33']+2.5,3.1,PC0+1.3,PC0+2.9,T['a2']+1.6,T['a3']+1,T['d3']+2.6,T['d4']+1.2,T['d4']+4.6,T['d5']+2.1,T['d5']+5,T['d6']+2,T['d7']-.6,T['d7']+3,DUR-.8]
BA=[T['d31']+.9,T['d31']+4.4,T['d32']+.8,T['d33']+2.9,2.2,5.6,T['d1']+2,PC0+1.8,T['d2']+1.5,T['d2']+3.6,T['a2']+3.1,T['d3']+1.4,T['d3']+3.9,T['d4']+2.4,T['d4']+6,T['d5']+3,T['d6']+1.1,T['d7']+1.6,T['d7']+4.6]
GES=[(T['d3']-.1,E['d31']-.2),(T['d4']+.3,E['d5']-.1),(T['d7']-.15,E['d7']+.2)]
def doc(t):                 # 回傳 [(圖, 角度, 濃度)]
    m=mouth('d',t);up=0 if t<PC0 or t>=PC1 else 1;smile=not m and (t<T['d1'] or inn(t,E['d3'],T['d4']) or t>E['d6'])
    def pick(pc):
        if pc:return DOC[7] if blink(t,BD) and not m else DOC[3+m]
        return DOC[6] if blink(t,BD) and not m else DOC[8] if smile else DOC[m]
    w=1.1*sin(t*1.3)*.5+(.9*sin(t*4.1) if m else 0)*.5
    for c,a,b in ((PC0,0,1),(PC1,1,0)):     # 低頭、抬頭:兩顆頭各轉一半再接起來(負的是往下)
        u=(t-c+.17)/.34
        if 0<u<1:e=float(ss(u));sg=-1 if b else 1;return [(pick(a),sg*6*e+w,1) if u<.5 else (pick(b),-sg*6*(1-e)+w,1)]   # 直接換,不疊影
    return [(pick(up),w,1)]
NODS=(T['d7']-2.15,E['d32']-.35)   # 第二個:聽完假牙、牙齒鬆動後點頭
def nod(t):                 # 0 正常、2 最低;兩下
    for n in NODS:
        if 0<=t-n<1.9:return 2*(1-cos(2*pi*(t-n)/.95))/2
    return 0
def abo(t):
    m=mouth('a',t);n=nod(t);w=.5*sin(t*1.1+1)+(.5*sin(t*3.7) if m else 0)
    if n>.02:
        i=min(1,int(n));f=n-i;L=(ABO[0],ABO[7],ABO[8]);k=8
        return [(L[i],k*f+w,1) if f<.5 else (L[i+1],-k*(1-f)+w,1)]
    if inn(t,T['a2']-.35,T['a2']+1.75):return [(ABOR[m],w-1,1)]
    if inn(t,T['a3']-.15,T['d3']+.7):return [(ABO[3] if blink(t,BA) and not m else ABOQ[m],w+1,1)]
    if blink(t,BA) and not m:return [(ABO[3],w,1)]
    if inn(t,T['d3']+1.6,T['d4']+2) or t>T['d7']+1:return [(ABO[6],w,1)]
    return [(ABO[m],w,1)]
def arms(t):                # 回傳 [(姿勢, 前臂角度, 平移, 濃度)]、手是不是在滑鼠上
    sp=1.6*sin(t*2.3)+(1.2*sin(t*5.1) if mouth('d',t) else 0)
    q=0
    for a,b in GES:q=max(q,float(np.clip((t-a)/.5,0,1)*np.clip((b+.5-t)/.5,0,1)))
    mx=my=0;k=2
    if inn(t,PC0+.2,PC1):   # 移動滑鼠、按兩下
        u=t-PC0;mx=kf(u,[(.3,0),(.9,-13),(1.2,-13),(1.75,7),(2.0,7),(2.5,-6),(3.1,-6),(3.6,0)]);my=kf(u,[(.3,0),(.9,-2),(1.2,-2),(1.75,2),(2.5,-1),(3.6,0)])
        if any(0<=u-c<.1 for c in (1.0,2.75,2.97)):k=3
    if q<=0:return [(k,0,mx,my,1)],True,0
    if q>=1:return [(0,sp,0,0,1)],False,1
    e=float(ss(q));f=float(ss((q-.44)/.12));return [(1,-15*e,0,0,1),(0,15*(1-e)+sp*e,0,0,f)],False,e
# ---------- 說到重點時出現的大方塊 ----------
def font(s):
    for f in ('/System/Library/Fonts/PingFang.ttc','/System/Library/Fonts/STHeiti Medium.ttc'):
        if os.path.exists(f):return ImageFont.truetype(f,s)
# 醫師說明重點時:人物變成偏白的淡背景,大方塊一塊一塊拼滿畫面(2026-12-24 Megan:原本的泡泡太小)。下緣留給網頁字幕
def tile(im,txt,w,h,bg,z=1,dy=0,fs=56):  # im 圖、z 圖的大小(相對方塊寬)、dy 往下移
    k=2;ls=txt.split('/');lh=(fs+10)*len(ls)+22;c=Image.new('RGBA',(w*k,h*k),bg+(255,));im=im.convert('RGBA');iw=round(w*z*k);ih=round(iw*im.height/im.width);c.alpha_composite(im.resize((iw,ih),Image.LANCZOS),(max(0,(w*k-iw)//2),0) if dy is None else (max(0,(w*k-iw)//2),max(0,round(((h-lh)*k-ih)/2+dy*k))))
    g=ImageDraw.Draw(c);g.rectangle((0,(h-lh)*k,w*k,h*k),fill=(255,248,234,255));f=font(fs*k)
    for n,q in enumerate(ls):
        for d in ((0,0),(1,0),(0,1),(1,1)):g.text((w*k/2+d[0],(h-lh+11+(fs+10)*(n+.5))*k+d[1]),q,font=f,fill=(42,33,28,255),anchor='mm')
    m=Image.new('L',c.size,0);ImageDraw.Draw(m).rounded_rectangle((0,0,w*k-1,h*k-1),26*k,fill=255);o=[]
    for col,b in (((92,62,44),5),((201,72,38),13)):   # 一般外框、正在說的那塊用粗紅框
        q=c.copy();ImageDraw.Draw(q).rounded_rectangle((0,0,w*k-1,h*k-1),26*k,outline=col+(255,),width=b*k);q.putalpha(m);a=np.asarray(q.resize((w,h),Image.LANCZOS)).astype(np.float32)/255;a=a.copy();a[...,:3]*=a[...,3:];o.append(a)
    return o
_s=Image.open(HERE+'visit-cards.png').convert('RGB');cell=lambda i:_s.crop((i*400+4,4,i*400+392,392))   # 小圖見 visit-cards.html
G1,G2,G3=(169,201,164),(239,216,178),(128,157,172);U,GP,X0,Y0=318,18,173,26;at=lambda c,r:(X0+c*(U+GP),Y0+r*(U+GP));BIG=U*2+GP
_a,_b=T['d4']+1.3,T['d5']+.2
sq=lambda i,txt,c,r,t0,z=.72,dy=0,fs=56:(tile(cell(i),txt,U,U,_s.getpixel((i*400+8,8)),z,dy,fs),at(c,r),t0,_a)
CARDS=[sq(0,'慢性病',0,0,T['d31']+.1),sq(1,'藥物過敏',1,0,T['d31']+1.15),sq(2,'嚴重打鼾/呼吸中止',2,0,T['d31']+2.75,1,20,48),sq(3,'活動假牙',3,0,T['d32']+.15),
 sq(4,'牙齒鬆動',0,1,T['d32']+1.05),sq(6,'發燒、咳嗽',1,1,T['d33']+.8,.72),(tile(cell(5),'先聯絡醫院',BIG,U,_s.getpixel((5*400+8,8)),.36,0,64),at(2,1),T['d33']+2.65,_a),
 (tile(Image.open(HERE+'../img/iv-line.webp'),'點滴',BIG,BIG,(247,228,196),.9,0,78),at(0,0),T['d4']+1.6,_b),(tile(Image.open(HERE+'../img/o2-cannula.webp'),'鼻導管',BIG,BIG,(214,229,208),.9,0,78),at(2,0),T['d4']+4.5,_b)]
PALE=(T['d31']-.35,_b+.1)   # 人物變淡的時段
def frame(t):
    c=BASE.copy();A_,on,q=arms(t)
    if not on:over(c,MOUSE,MX,MY)
    L=None
    for k,th,tx,ty,f in A_:
        l,x,y=arm(k,th,tx,ty);l=l*f;L=l if L is None else L*(1-l[...,3:])+l
        if f>=1 and k==0:L=l
    if len(A_)==2:          # 換姿勢:前一隻淡出,不留兩隻手
        f=A_[1][4];l0,x,y=arm(*A_[0][:4]);l1,x,y=arm(*A_[1][:4]);L=l1 if f>=1 else l0*(1-f)+l1*f
    over(c,L,OX+x,OY+y+round(REST*(1-q)))
    c[300:540,1190:1510]+=(BASE-c)[300:540,1190:1510]*COAT[300:540,1190:1510]
    for im,a,f in doc(t):over(c,rot(im,a,354*.706-6,300*.706)*f,DX,DY)
    for im,a,f in abo(t):over(c,rot(im,a,255*.654,300*.654)*f,AX,AY)
    # 呼吸:上半身輕輕往上,腰和桌面不動
    for x0,x1,y0,y1,fl,fr,base,top,amp,ph,per in ((120,580,90,600,(150,215),(400,500),585,330,3.2,0,4.0),(1090,1560,90,520,(1120,1230),(1470,1530),506,350,2.6,1.4,4.3)):
        b=amp*(1-cos(2*pi*(t+ph)/per))/2;R=c[y0:y1+6,x0:x1];Y,X=np.mgrid[y0:y1,x0:x1].astype(np.float32)
        w=ss((X-fl[0])/(fl[1]-fl[0]))*ss((fr[1]-X)/(fr[1]-fr[0]))*ss((base-Y)/(base-top))*ss((Y-y0)/30)
        o=samp(np.dstack([np.pad(R,((0,0),(0,1),(0,0)),'edge'),np.ones((R.shape[0],R.shape[1]+1),np.float32)]),X-x0,Y-y0+b*w);c[y0:y1,x0:x1]=o[...,:3]
    p=.84*float(ss((t-PALE[0])/.6)*ss((PALE[1]+.6-t)/.6))
    if p>0:c=c*(1-p)+np.array([.985,.957,.905],np.float32)*p
    now_=max([a for _,_,a,z in CARDS if a<=t<z],default=0)
    for im,(x,y),a,z in CARDS:
        u=np.clip((t-a)/.4,0,1)*np.clip((z+.3-t)/.3,0,1)
        if u>0:
            u=float(ss(u));k=.88+.12*u if t<z else 1;l=im[1 if a==now_ else 0];w0,h0=l.shape[1],l.shape[0];l=rs(l,k) if k<1 else l;over(c,l*u,x+(w0-l.shape[1])/2,y+(h0-l.shape[0])/2)
    return c
def save(i):
    Image.fromarray((np.clip(frame(i/FPS),0,1)*255+.5).astype(np.uint8)).resize((1440,810),Image.LANCZOS).save(OUT+f'frames/{i:05d}.jpg',quality=95,subsampling=0)
if __name__=='__main__':
    if len(sys.argv)>4:
        print('片長',DUR,{k:round(v,2) for k,v in T.items()});
        for s in sys.argv[4:]:Image.fromarray((np.clip(frame(float(s)),0,1)*255+.5).astype(np.uint8)).save(OUT+f's{float(s):06.2f}.png')
        sys.exit()
    x=np.zeros(int(DUR*48000)+1)
    for n in GAP:i=int(T[n]*48000);x[i:i+len(A[n])]+=A[n]
    for c in (1.0,2.75,2.97):  # 滑鼠按鍵聲
        i=int((PC0+c)*48000);k=np.arange(900);x[i:i+900]+=.12*np.random.default_rng(1).normal(size=900)*np.exp(-k/110)
    w=wave.open(OUT+'visit.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(48000);w.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes());w.close()
    json.dump({'dur':DUR,'t':T,'e':E},open(OUT+'cues.json','w'))
    import multiprocessing as mp
    with mp.get_context('fork').Pool(9) as p:p.map(save,range(*map(int,os.environ.get('ONLY',f'0 {N}').split())),chunksize=12)  # ONLY='起 迄' 只重畫部分影格
