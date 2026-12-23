# 返家求助:恢復室護理師說明(紙偶)。做法同 eat-duo.py:身體、頭、手臂都用「原圖」,頭全程同一顆,只換嘴巴和眼睛
# 一次只動一隻手:畫面左手(她的右手)全程拿手機,畫面右手(她的左手)比肚子、停、攤掌。不加動態模糊
# 手掌素材的左右手:手機、食指(不翻)是右手;停(要翻)才是左手;按肚子、攤掌(不翻)是左手。翻錯拇指就會反方向
# 用法:python home-nurse.py <素材資料夾> <配音資料夾(s1–s5.wav,見 home-nurse-voices.mjs)> <輸出資料夾> [秒數 …]
import sys,os,wave,json,numpy as np
from PIL import Image,ImageDraw,ImageFilter,ImageFont
from math import sin,cos,pi,radians,degrees,atan2,hypot
D,V,OUT=[p+'/' for p in sys.argv[1:4]];FPS=24;os.makedirs(OUT+'frames',exist_ok=True)
ss=lambda x:(lambda x:x*x*(3-2*x))(np.clip(x,0,1))
rgb=lambda f:np.asarray(Image.open(f).convert('RGB')).astype(np.float32)
def key(f):
    a=rgb(D+f);ex=a[...,1]-np.maximum(a[...,0],a[...,2]);al=1-np.clip((ex-12)/190,0,1);al[al<.06]=0
    c=np.clip((a-(1-al[...,None])*np.array([0,250,0],np.float32))/np.maximum(al,.02)[...,None],0,255);c[...,1]=np.minimum(c[...,1],np.maximum(c[...,0],c[...,2]))
    m=(ex>6)&(c[...,1]>.85*c[...,0])&(c[...,2]<.6*c[...,0]);c[...,1][m]=c[...,0][m]*.6;c[...,2][m]=c[...,0][m]*.36
    return np.dstack([c*al[...,None]/255,al]).astype(np.float32)
def samp(im,x,y):
    h,w=im.shape[:2];x0=np.floor(x).astype(int);y0=np.floor(y).astype(int);fx=(x-x0)[...,None].astype(np.float32);fy=(y-y0)[...,None].astype(np.float32)
    ok=((x0>=0)&(y0>=0)&(x0<w-1)&(y0<h-1))[...,None];x0=np.clip(x0,0,w-2);y0=np.clip(y0,0,h-2)
    return ((im[y0,x0]*(1-fx)+im[y0,x0+1]*fx)*(1-fy)+(im[y0+1,x0]*(1-fx)+im[y0+1,x0+1]*fx)*fy)*ok
def rs(im,s):return np.clip(np.dstack([np.asarray(Image.fromarray(im[...,i]).resize((round(im.shape[1]*s),round(im.shape[0]*s)),Image.LANCZOS)) for i in range(im.shape[2])]),0,1)
def over(b,l,x,y):
    x,y=int(x),int(y);h,w=l.shape[:2];y0,x0=max(0,-y),max(0,-x);l=l[y0:,x0:];r=b[y+y0:y+h,x+x0:x+w];l=l[:r.shape[0],:r.shape[1]];r*=1-l[...,3:];r+=l[...,:3]
BASE,ORI=rgb(D+'求助_1底圖.png')/255,rgb(D+'求助_0原圖.png')/255;H,W=BASE.shape[:2];yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def poly(pts):
    m=Image.new('L',(W*4,H*4));ImageDraw.Draw(m).polygon([(x*4,y*4) for x,y in pts],fill=255);return np.asarray(m.resize((W,H),Image.BOX)).astype(np.float32)/255
def filt(m,*f):
    im=Image.fromarray((np.clip(m,0,1)*255).astype(np.uint8))
    for q in f:im=im.filter(q)
    return np.asarray(im).astype(np.float32)/255
MX,MN,GB=ImageFilter.MaxFilter,ImageFilter.MinFilter,ImageFilter.GaussianBlur


# ---------- 描邊(原圖座標) ----------
AL=[(424.5,449),(424,463),(423,490),(422,515),(420,528),(414,548),(408,573),(404,600),(401,630),(400,660),(398,690),(395,720),(391.5,736),(392,745),(387,768),(380,795),(376,807),(383,825),(392,851),(400,857),(420,872),(428,880),(433,878),(434.5,870),(436,866),(435.5,861),(431,855),(430.5,850),(424,843),(412,834),(410,825),(407,819),(411,804),(418,803),(420,812),(421,828),(425,840),(430,844),(436,840),(437,828),(435,810),(436,790),(434,775),(430,760),(425.5,749),(425.5,735),(427,715),(433,690),(440,670),(447,653),(454,630),(463,605),(468,580),(472,550),(474,525),(478,500),(482,478)]
AR=[(740.5,450),(742,470),(743.5,500),(745,520),(746.5,530),(755,552),(761,575),(765.5,600),(768,630),(770.5,655),(772,680),(774.5,700),(777,720),(781,734),(780,747),(785,765),(792,790),(797,806),(794,815),(787,835),(780,853),(772,858),(757,869),(746,877),(742,879),(738,876),(736,870),(737,865),(737,860),(742,855),(743,848),(752,841),(760,836),(760.5,828),(764,819),(762,807),(757,802),(753,801),(751.5,812),(751,828),(748,838),(742,843.5),(737,840),(735.5,830),(737,815),(736.5,797),(734.5,783),(736,768),(740,757),(746,746),(745,733),(742,710),(736,685),(728,664),(722,650),(716,632),(708,610),(702,585),(698,555),(695.5,530),(690,505),(684.5,478)]
ARM=dict(L=poly(AL),R=poly(AR))
FRONT=dict(L=poly([(381,432.6),(445,300),(530,300),(505,484),(491,484),(484,477.6)]),R=poly([(778,432.6),(716,300),(625,300),(660,484),(677,484),(684,476.6)]))   # 短袖正面,蓋在上臂上
JOINT=dict(L=((458,395),(442,556),(409,742)),R=((706,395),(726,556),(763,742)));RE=30
# ---------- 頭 ----------
JAW=[(470,203),(514,204),(519,205),(523,214),(532,228),(550,241),(563,248.5),(573,250.5),(585,248.5),(598,241),(613,227),(620,215),(625,204),(634,203),(672,203)]
NECK=(539,610);HBOX=(486,658,44,262);jy=lambda x:np.interp(x,[p[0] for p in JAW],[p[1] for p in JAW])
PLATE=ORI.copy();x0,x1,y0,y1=HBOX;box=(xx>=x0)&(xx<x1)&(yy>=y0)&(yy<y1);above=poly([(470,0)]+JAW+[(672,0)])
im=Image.fromarray(((box&(np.abs(ORI-BASE).max(2)>.13))*255).astype(np.uint8)).filter(MX(5)).filter(MN(5));pad=Image.new('L',(W+2,H+2),0);pad.paste(im,(1,1));ImageDraw.floodfill(pad,(0,0),128)
m=(np.asarray(pad)[1:-1,1:-1]!=128).astype(np.float32);m=filt(m,MN(5),MX(5),GB(.8))*above*box;m0=m   # 耳朵外側的牆面影子不跟著頭走
m=m*(1-poly([(480,176),(497,176),(499,181),(502.3,190),(508.6,201.5),(514,204.5),(516,215),(480,215)]))*(1-poly([(665,176.5),(646,176.5),(645.5,180),(640.5,190.5),(634.2,202.5),(628,205),(626,215),(665,215)]));HEAD=np.dstack([ORI*m[...,None],m]).astype(np.float32)
k=filt((m0>.02).astype(np.float32),MX(23),GB(3))[...,None]*(yy<256)[...,None];PLATE=PLATE*(1-k)+BASE*k
PLATE*=1-(filt(np.roll(m,5,0),MX(5),GB(6))*((xx<NECK[0]-2)|(xx>NECK[1]+1)))[...,None]*np.array([.16,.24,.30],np.float32)   # 頭落在牆上的柔和影子
nx=np.arange(*NECK);sk=np.array([ORI[int(np.ceil(jy(x)))+5:int(np.ceil(jy(x)))+9,x].mean(0) for x in nx]);kw=np.hanning(23);kw/=kw.sum();sk=np.stack([np.convolve(np.pad(sk[:,i],11,'edge'),kw,'valid') for i in range(3)],1)
for x,cs in zip(nx,sk):   # 下巴後面的脖子:平滑的陰影色,頭轉動時露出來也乾淨
    j=int(np.ceil(jy(x)));PLATE[j:j+18,x]=ORI[j:j+18,x];q=ss((np.arange(j-26,j+9)-j-3)/6)[:,None];PLATE[j-26:j+9,x]=cs*(1-q)+ORI[j-26:j+9,x]*q
for x in list(range(530,NECK[0]))+list(range(NECK[1],618)):PLATE[210:250,x]=ORI[250:251,x] if 536<=x<=612 else PLATE[210:250,x];PLATE[250:262,x]=ORI[250:262,x]
def faces(f,s0,parts):
    h=key(f);cw,ch=h.shape[1]//3,h.shape[0]//3;x0,x1,y0,y1=HBOX;mask=HEAD[...,3];res={}
    cells=[h[i//3*ch:(i//3+1)*ch,i%3*cw:(i%3+1)*cw] for i in range(9)]
    cen=[]
    for c in cells:
        ys,xs=np.where(c[...,3]>.5);cen.append(((xs.min()+xs.max())/2,(ys.min()+ys.max())/2))
    ys,xs=np.where(mask>.5);C=((xs.min()+xs.max())/2,(ys.min()+ys.max())/2)
    def warp(c,s,dx,dy,cx,cy,X,Y):return samp(c,(X-C[0]-dx)/s+cx,(Y-C[1]-dy)/s+cy)
    Y,X=np.mgrid[y0:y1:2,x0:x1:2].astype(np.float32);M=mask[y0:y1:2,x0:x1:2]>.97;O=ORI[y0:y1:2,x0:x1:2]
    def cost(c,s,dx,dy,ce,sel):
        z=warp(c,s,dx,dy,*ce,X,Y);d=np.abs(z[...,:3]-O)[sel];return float(np.abs(d-0).mean())
    best=min((cost(cells[0],s,dx,dy,cen[0],M),s,dx,dy) for s in np.arange(s0-.05,s0+.051,.01) for dx in range(-6,7,2) for dy in range(-8,9,2))
    _,s,dx,dy=best;best=min((cost(cells[0],a,b,c,cen[0],M),a,b,c) for a in (s-.005,s,s+.005) for b in np.arange(dx-1.5,dx+1.6,.5) for c in np.arange(dy-1.5,dy+1.6,.5));_,s,dx0,dy0=best
    print('表情圖對齊 誤差',round(best[0],4),'比例',round(s,3),dx0,dy0)
    for i,names in parts.items():
        out=HEAD.copy()
        for (cx,cy,rx,ry) in names:
            r=np.maximum(np.abs(X-cx)/rx,np.abs(Y-cy)/ry);ring=(r>.95)&(r<1.45)&M
            b=min((cost(cells[i],s,a,c,cen[i],ring),a,c) for a in np.arange(dx0-5,dx0+5.1,1) for c in np.arange(dy0-9,dy0+9.1,1))
            b=min((cost(cells[i],s,a,c,cen[i],ring),a,c) for a in np.arange(b[1]-.75,b[1]+.8,.25) for c in np.arange(b[2]-.75,b[2]+.8,.25))
            z=warp(cells[i],s,b[1],b[2],*cen[i],xx,yy);R=np.maximum(np.abs(xx-cx)/rx,np.abs(yy-cy)/ry);RR=np.hypot((xx-cx)/rx,(yy-cy)/ry)
            rg=(R>.9)&(R<1.3)&(mask>.97)&(z[...,3]>.97);g=np.median(ORI[rg],0)/np.median(z[rg][:,:3],0)
            k=ss((1.12-RR)/.22)*mask;out[...,:3]=out[...,:3]*(1-k[...,None])+np.clip(z[...,:3]*g,0,1)*k[...,None]
        res[i]=out[y0:y1,x0:x1]
    res[0]=HEAD[y0:y1,x0:x1].copy();return res
MO=(573,217,29,13);EY=[(543,161,19,10),(601,161,19,10)];FACE=faces('求助_2頭.png',.67,{1:[MO],2:[MO],3:[MO],4:[MO],5:[MO],6:EY})
# ---------- 手臂 ----------
for a in ARM:   # 手臂後面的背景:多半用底圖;左邊手腕以下底圖缺了地板,用兩旁的顏色補
    m=(ARM[a]>.02).astype(np.float32);fill=BASE.copy()
    if a=='L':
        for y in range(600,890):
            i=np.where(filt(m,MX(9))[y]>.5)[0] if 0 else np.where(m[y]>0)[0]
            if len(i)==0:continue
            e=i.max();bd=int(np.interp(y,[600,650,703,708,750,890],[477,464,452,456,454,466]));l,r=i.min()-6,min(e+14,bd-2);c0,c1=ORI[y-10:y+11,l-7:l].mean((0,1)),ORI[y-10:y+11,e+4:min(e+9,bd-3)].mean((0,1));q=ss((np.arange(l,r)-l)/(r-l))[:,None]
            g=float(ss((y-700)/70));c0=c0*g+c1*(1-g)
            u=float(ss((y-600)/60));row=(c0*(1-q)+c1*q)*(BASE[y,900:900+r-l]/BASE[y-3:y+4,850:1000].mean((0,1)));fill[y,l:r]=fill[y,l:r]*(1-u)+row*u
    k=np.maximum(filt(m,MX(9),GB(2)),filt(m,MX(45),GB(6))*ss((xx-np.interp(yy,[470,560,700,890],[738,748,765,745]))/8) if a=='R' else filt(m,MX(23),GB(3))*ss((yy-590)/30)*ss((np.interp(yy,[600,650,703,708,750,890],[477,464,452,456,454,466])-1-xx)/9)*np.maximum(ss((yy-735)/15),ss((xx-np.interp(yy,[600,735],[409,396]))/5)))[...,None]*(1-FRONT[a][...,None]);k=np.maximum(k,(m>0)[...,None]*(1-FRONT[a][...,None]));PLATE=PLATE*(1-k)+fill*k
ang=lambda a,b:degrees(atan2(b[1]-a[1],b[0]-a[0]))
def crop(c,a):
    ys,xs=np.where(a>0);b0,b1,a0,a1=ys.min()-3,ys.max()+4,xs.min()-3,xs.max()+4;return np.dstack([c[b0:b1,a0:a1]*a[b0:b1,a0:a1,None],a[b0:b1,a0:a1]]).astype(np.float32),a0,b0
INKC=np.array([.40,.24,.13],np.float32);PIECE={};HAND={}
for a in ARM:
    S0,E0,W0=[np.array(p,np.float32) for p in JOINT[a]];f=(W0-E0)/np.hypot(*(W0-E0));LF=float(np.hypot(*(W0-E0)));src=ORI.copy();arm=ARM[a].copy()
    # 袖口:原圖的袖子輪廓和陰影不跟著手臂轉。袖口上下換成乾淨的皮膚(以袖口下 22 點為軸往上鏡射),陰影在 arm() 另外畫
    if a=='L':xl,xr,hem=np.interp(yy,[400,449,490,515,560],[426,424.5,423,422,411]),np.interp(yy,[400,478,500,525,560],[496,482,478,474,471]),np.interp(xx,[424,482],[449,478])
    else:xl,xr,hem=np.interp(yy,[400,478,505,530,560],[670,684.5,690,695.5,699]),np.interp(yy,[400,450,500,520,560],[737.5,740.5,743.5,745,757]),np.interp(xx,[684,741],[478,450])
    B=hem+22;ny=B+np.abs(B-yy)*.6;row=lambda e:np.take_along_axis(e,np.clip(ny,0,H-1).astype(int),0);u=(xx-xl)/(xr-xl);z=samp(ORI,row(xl)+u*(row(xr)-row(xl)),ny)
    k=((yy<B)&(yy>hem-42)&(u>-.08)&(u<1.08))[...,None];src=np.where(k,z,src);arm=np.where((yy<hem+3)&(yy>hem-40),np.clip(np.minimum(xx-xl,xr-xx)+.5,0,1),arm).astype(np.float32)
    tf=(xx-E0[0])*f[0]+(yy-E0[1])*f[1];r=np.hypot(xx-E0[0],yy-E0[1]);disk=np.clip(RE-r+.5,0,1);dn=np.clip(tf+.5,0,1)
    up=arm*np.maximum(1-dn,np.clip(RE-3-r,0,1));fore=arm*np.maximum(dn,disk)*(tf<LF+5)
    # 手肘附近另備一份「沒有輪廓線、沒有陰影邊」的乾淨膚色,彎起來時兩片才會融成一整隻
    sf=(xx-E0[0])*-f[1]+(yy-E0[1])*f[0];t2=60+np.abs(tf)*.6;v2=np.clip(sf,-15,15);z=samp(ORI,E0[0]+f[0]*t2-f[1]*v2,E0[1]+f[1]*t2+f[0]*v2);k=ss((62-r)/20)[...,None];cl=src*(1-k)+z*k
    PIECE[a]=(crop(src,up),crop(src,fore),crop(cl,up),crop(cl,fore))
def place(c,im,ox,oy,P,Q,R,sx=1,o=1,ax=0):   # P 轉到 Q,旋轉 R 度;sx:沿 ax 方向(素材座標)縮短,看起來像朝鏡頭伸
    h,w=im.shape[:2];a=radians(R);u=(cos(radians(ax)),sin(radians(ax)));cs=np.array([[ox,oy],[ox+w,oy],[ox,oy+h],[ox+w,oy+h]])-np.array(P);cs=cs+np.outer(cs@np.array(u)*(sx-1),u)
    d=cs@np.array([[cos(a),sin(a)],[-sin(a),cos(a)]])+np.array(Q);x0,y0=np.maximum(np.floor(d.min(0)).astype(int)-2,0);x1,y1=np.ceil(d.max(0)).astype(int)+2;x1,y1=min(c.shape[1],x1),min(c.shape[0],y1)
    if x1<=x0 or y1<=y0:return
    Y,X=np.mgrid[y0:y1,x0:x1].astype(np.float32);dx,dy=X-Q[0],Y-Q[1];X,Y=cos(a)*dx+sin(a)*dy,-sin(a)*dx+cos(a)*dy
    g=(X*u[0]+Y*u[1])*(1/sx-1);l=samp(im,P[0]+X+g*u[0]-ox,P[1]+Y+g*u[1]-oy)*o;r=c[y0:y1,x0:x1];r*=1-l[...,3:];r+=l[...,:c.shape[2]]
def hand(sh,wr,frm,S,flip,rw,skin=None,reach=205):   # 轉正成手腕在 (60,130)、朝右
    w=np.array(wr,float);d=w-np.array(frm,float);d=d/np.hypot(*d);n=np.array([-d[1],d[0]]);k=np.arange(-60,61,.5)
    a=samp(sh,(w[0]+n[0]*k)[None].astype(np.float32),(w[1]+n[1]*k)[None].astype(np.float32))[0,:,3]>.5;i=j=120
    while i>0 and a[i-1]:i-=1
    while j<240 and a[j+1]:j+=1
    w=w+n*(k[i]+k[j])/2;half=(k[j]-k[i])/2*S;y,x=np.mgrid[0:260,0:290].astype(np.float32);u,v=x-60,y-130
    q=rw/half;v=v/(q+(1-q)*ss((u-4)/36));u,v=u/S,(-v if flip else v)/S
    o=samp(sh,w[0]+d[0]*u+n[0]*v,w[1]+d[1]*u+n[1]*v);o[:,60+reach:]=0;o[:100,:78]=0;o[160:,:78]=0;o[:,:50]=0
    mk=Image.fromarray(((o[...,3]>.12)*255).astype(np.uint8)).copy();ImageDraw.floodfill(mk,(72,130),128);o*=(np.asarray(mk)==128)[...,None]
    if skin is not None:
        m=(o[...,3]>.97)&(o[...,0]>.6)&(o[...,0]>o[...,2]*1.15);g=(skin/np.median(o[m][:,:3],0)).astype(np.float32);t=np.clip((o[...,0]-o[...,2]*1.05)/.08,0,1)[...,None];o[...,:3]=np.minimum(o[...,:3]*(g*t+1-t),o[...,3:])
    o*=ss((x-50)/12)[...,None]   # 手腕接縫柔和帶過
    return o.astype(np.float32)
SKIN=np.median(ORI[640:720,408:422].reshape(-1,3),0).astype(np.float32);SA,SB=key('求助_3左邊手臂.png'),key('求助_4右邊手臂.png');RW=16.6
G=lambda sh,wr,fr,S,fl=False:hand(sh,np.array(wr)*1536/1100,np.array(fr)*1536/1100,S,fl,RW,SKIN)
HAND=dict(rest=hand(np.dstack([ORI*ARM['R'][...,None],ARM['R']]).astype(np.float32),JOINT['R'][2],JOINT['R'][1],1,False,RW),
  phone=G(SA,(875,170),(850,215),.80),stop=G(SB,(343,519),(328,550),.84,True),belly=G(SB,(756,221),(800,213),.82),open=G(SB,(868,592),(830,600),.78))
def hemline(p):
    m=Image.new('L',(W*4,H*4));ImageDraw.Draw(m).line([(x*4,y*4) for x,y in p],fill=255,width=11);return (np.asarray(m.resize((W,H),Image.BOX)).astype(np.float32)/255)[300:490,370:790,None]
HEM=dict(L=hemline([(383,434.2),(425,451.4),(484,478.2)]),R=hemline([(776,434.2),(741,450.8),(684,477.2)]))   # 袖口收邊線,手臂轉動時也連續
SHADE={a:np.clip(filt(np.roll(FRONT[a],9,0),GB(4))*1.1,0,1)[300:540,370:810] for a in ARM}
def arm(c,a,p):
    du,ph,kx,ky,hb,h=p;S0,E0,W0=JOINT[a];up,lo,upc,loc=PIECE[a];af0=ang(E0,W0);LF=hypot(W0[0]-E0[0],W0[1]-E0[1]);r=radians(du);ex,ey=E0[0]-S0[0],E0[1]-S0[1]
    E=(S0[0]+cos(r)*ex-sin(r)*ey,S0[1]+sin(r)*ex+cos(r)*ey);ux,uy=LF*p[2]*cos(radians(ph)),LF*p[3]*sin(radians(ph));bend=abs((degrees(atan2(uy,ux))-af0-du+180)%360-180);wb=float(ss((bend-10)/25));place(c,*up,S0,S0,du)
    if wb>0:place(c,*upc,S0,S0,du,1,wb)
    l=np.zeros((240,440,4),np.float32);place(l,*up,S0,(S0[0]-370,S0[1]-300),du);z=c[300:540,370:810];z*=1-(l[...,3]*SHADE[a])[...,None]*np.array([.10,.26,.36],np.float32)   # 袖子落在手臂上的柔和陰影
    f=FRONT[a][300:490,370:790,None];c[300:490,370:790]=c[300:490,370:790]*(1-f)+ORI[300:490,370:790]*f;f=HEM[a];c[300:490,370:790]=c[300:490,370:790]*(1-f)+np.array([.07,.07,.11],np.float32)*f
    vx,vy=LF*kx*cos(radians(ph)),LF*ky*sin(radians(ph));L=hypot(vx,vy);t=degrees(atan2(vy,vx));fs=L/LF;w=(E[0]+vx,E[1]+vy)
    place(c,*lo,E0,E,t-af0,fs,1,af0)
    if wb>0:
        place(c,*loc,E0,E,t-af0,fs,wb,af0);R=80;gx,gy=int(E[0])-R,int(E[1])-R;m=[]   # 輪廓線:照兩片合起來的外形畫一筆;內側只留一小段皺褶
        for q,P,Q,g,sx in ((upc,S0,S0,du,1),(loc,E0,E,t-af0,fs)):l=np.zeros((2*R,2*R,4),np.float32);place(l,*q,P,(Q[0]-gx,Q[1]-gy),g,sx,1,af0);m.append(l[...,3])
        Y,X=np.mgrid[gy:gy+2*R,gx:gx+2*R].astype(np.float32);d=np.hypot(X-E[0],Y-E[1]);M0=np.maximum(*m);M=np.maximum(M0,filt(M0,MX(15),MN(15),GB(1.2))*ss((56-d)/12));er=lambda z:np.asarray(Image.fromarray((z*255).astype(np.uint8)).filter(MN(3)).filter(GB(.6))).astype(np.float32)/255
        al=((X-E[0])*vx+(Y-E[1])*vy)/L;ln=np.clip(M-er(M),0,1)*ss((60-d)/16);cr=np.clip(m[1]-er(m[1]),0,1)*er(m[0])*ss((al-10)/16)*.8
        k=(np.maximum(ln,cr)*wb)[...,None];z=c[gy:gy+2*R,gx:gx+2*R];g=((M-M0)*wb)[...,None];z[:]=z*(1-g)+SKIN*g;z[:]=z*(1-k)+INKC*k   # 先補平外側小缺角
    place(c,HAND[h],0,0,(60,130),w,t+hb,.45+.55*min(1,fs/.62) if fs<.62 else 1)
# ---------- 時間表 ----------
def wav(n):
    w=wave.open(V+n+'.wav');a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768;sr=w.getframerate();m=int(len(a)*48000/sr);return np.interp(np.arange(m)*sr/48000,np.arange(len(a)),a)
GAP=dict(s1=1.1,s2=1.0,s3=.9,s4=.9,s5=.8);A={};T={};E={};t=0
for n in GAP:
    a=wav(n);t=round((t+GAP[n])*FPS)/FPS;T[n]=t;A[n]=a;t=E[n]=t+len(a)/48000
DUR=round((t+2.4)*FPS)/FPS;N=round(DUR*FPS);at=lambda n,f:T[n]+(E[n]-T[n])*f
def mouths(a):   # 每個嘴型至少停 3 格,不會抖
    h=2000;r=np.array([np.sqrt((a[i:i+h]**2).mean()) for i in range(0,len(a),h)]);r=r/(np.percentile(r,92)+1e-6);r=np.convolve(np.pad(r,1,'edge'),[.25,.5,.25],'valid');g=np.where(r<.17,0,np.where(r<.66,1,2));o=[];c,k=0,9
    for v in g:
        if v!=c and k>=3:c,k=(1 if abs(v-c)==2 else v),0
        o.append(int(c));k+=1
    return o
M={n:mouths(A[n]) for n in GAP}
def mouth(t):
    for n in GAP:
        if T[n]<=t<E[n]:return M[n][min(len(M[n])-1,int((t-T[n])*FPS))]
    return 0
# ---------- 手勢:(上臂轉幾度, 前臂方向, 左右縮短, 上下縮短, 手掌加彎, 手掌);方向 0 右、90 下、-90 上 ----------
_l,_r=ang(*JOINT['L'][1:]),ang(*JOINT['R'][1:])
PO=dict(L0=(0,_l,1,1,6,'phone',0),Lp=(15,-62,.85,.74,-10,'phone',1),R0=(0,_r,1,1,0,'rest',0),Rb=(-13,170,.72,.9,4,'belly',0),Rs=(-13,-64,.85,.80,-24,'stop',1),Ro=(-11,-8,.72,.9,0,'open',0))
K=dict(L=[(0,'L0'),(T['s1']-.35,'Lp'),(E['s1']-.1,'L0'),(T['s5']-.35,'Lp'),(E['s5']+.3,'L0')],
 R=[(0,'R0'),(T['s2']+.35,'Rb'),(at('s2',.66),'R0'),(T['s3']-.55,'Rs'),(E['s3']+.05,'R0'),(T['s4']+.75,'Ro'),(E['s4']-.75,'R0')])
def track(K):
    dt=1/240;n=int((DUR+1)/dt);tt=np.arange(n)*dt;o=np.zeros((n,5))
    for j,lag in enumerate((0,.04,.04,.04,.1)):
        g=np.full(n,float(PO[K[0][1]][j]))
        for i in range(1,len(K)):p=np.clip((tt-K[i][0]-lag)/1.0,0,1);g+=(PO[K[i][1]][j]-PO[K[i-1][1]][j])*(p**3*(p*(6*p-15)+10))
        o[:,j]=g
    a0=PO[K[0][1]];z=np.array([PO[k[1]][6] for k in K]);i=np.searchsorted([k[0] for k in K],tt,'right')-1;on=np.maximum(z[i],z[np.maximum(i-1,0)])
    o[:,2]*=1-.5*on*np.sin(pi*np.clip(np.abs(o[:,1]-a0[1])/180,0,1))**2   # 往上舉時手從身體前面靠近鏡頭帶上來,不往外甩一大圈
    h=[];cur=PO[K[0][1]][5];i=0
    for k in range(n):   # 前臂轉到一半、手朝鏡頭最短的時候換手掌
        while i+1<len(K) and k*dt>=K[i+1][0]:i+=1
        if i:
            a,b=PO[K[i][1]],PO[K[i-1][1]]
            if (o[k,1]-b[1])/(a[1]-b[1])>.5:cur=a[5]
        h.append(cur)
    return o,h
TR={a:track(K[a]) for a in K}
def pose(t,a):
    o,h=TR[a];k=min(len(h)-1,int(round(t*240)));p=o[k];b=PO[a+'0'];u=float(ss((abs(p[1]-b[1])-20)/60));w=.8*sin(t*1.7+(3 if a=='L' else 0))*u;return p[0]+.2*w,p[1]+w,p[2],p[3],p[4]+w,h[k]
BL=[2.6,at('s2',.1),at('s2',.71),T['s3']-.3,T['s4']-.2,at('s4',.5),at('s5',.23),at('s5',.64),E['s5']+1.1]
NOD=[(at(n,f),a,d) for n,f,a,d in (('s1',.05,.9,2),('s1',.6,1,2.5),('s2',.05,.9,2),('s2',.45,.9,2),('s2',.75,1.1,3),('s4',.1,.9,2),('s4',.6,1,2.5),('s5',.05,.9,2),('s5',.5,.9,2))]+[(E['s5']+.3,1.1,3)]
# 搖頭:不是整顆平移,是繞著脖子轉——靠近鼻子的地方移最多,頭的外緣幾乎不動;先大後小,最後慢慢停下
SHK=[(0,0),(.32,1),(.76,-.92),(1.2,.66),(1.6,-.34),(2.0,0)];SH0=T['s3']-.12
def yaw(t):
    t-=SH0
    for (a,p),(b,q) in zip(SHK,SHK[1:]):
        if a<=t<b:return p+(q-p)*float(ss((t-a)/(b-a)))
    return 0
def turn(im,q,A=10.5):
    x0,x1,y0,y1=HBOX;Y,X=np.mgrid[y0:y1,x0:x1].astype(np.float32);cx=573.5+.5*q
    hw=np.interp(Y[:,0],[44,60,90,130,170,205,230,251],[40,58,72,76,74,62,46,34])[:,None];u=np.clip((X-cx)/hw,-1,1)
    p=np.cos(u*pi/2)**1.2*np.interp(Y[:,0],[44,80,130,165,190,217,235,251],[.35,.55,.8,.95,1.08,1,.8,.6])[:,None]
    n=np.exp(-((X-573)/15)**2-((Y-186)/17)**2)*.16   # 鼻子比較凸,多移一點
    return samp(np.pad(im,((0,1),(0,1),(0,0))),X-x0-A*q*(p+n),Y-y0)
def head(c,t):
    m=mouth(t);x0,x1,y0,y1=HBOX;im=FACE[m+3 if T['s1']-.25<t<E['s3']+.3 else m]   # 講緊急症狀時不笑
    if any(0<=t-x<.15 for x in BL):im=np.where((np.mgrid[y0:y1,x0:x1][0]<190)[...,None],FACE[6],im)
    dy=sum(a*sin(pi*np.clip((t-s)/d,0,1))**2 for s,a,d in NOD)
    q=yaw(t);im=turn(im,q) if abs(q)>.004 else im   # 「不要」時搖頭
    place(c,im,x0,y0,(574,240),(574+.8*q,240+dy+.7*abs(q)),.4*sin(t*.9)+.7*q)
# ---------- 右邊的小圖 ----------
K_=3;INK=(42,33,28,255);RED=(156,53,23,255);CREAM=(255,250,240,255)
def font(s):
    for f in ('/System/Library/Fonts/STHeiti Medium.ttc','/System/Library/Fonts/PingFang.ttc'):
        if os.path.exists(f):return ImageFont.truetype(f,round(s*K_))
def board(w,h):
    c=Image.new('RGBA',((w+24)*K_,(h+24)*K_),(0,0,0,0));g=ImageDraw.Draw(c);b=lambda o,f,**k:g.rounded_rectangle(((8+o)*K_,(6+o)*K_,(8+o+w)*K_,(6+o+h)*K_),26*K_,fill=f,**k);b(7,(120,70,40,70));b(0,CREAM,outline=INK,width=5*K_);return c,g
def tx(g,x,y,s,size,fill=INK):g.text(((8+x)*K_,(6+y)*K_),s,font=font(size),fill=fill,anchor='mm',stroke_width=round(size*K_/60),stroke_fill=fill)
def done(c,k=1):   # k:放大倍數(2026-12-23 Megan 要求字卡放大)
    a=np.asarray(c.resize((round(c.width*k/K_),round(c.height*k/K_)),Image.LANCZOS)).astype(np.float32)/255;a=a.copy();a[...,:3]*=a[...,3:];return a
def phone(g,cx,cy,s,col):  # 話筒
    c=Image.new('RGBA',g._image.size,(0,0,0,0));q=ImageDraw.Draw(c);X=lambda v:(8+cx)*K_+v*s*K_;Y=lambda v:(6+cy)*K_+v*s*K_
    q.arc((X(-40),Y(-34),X(40),Y(46)),198,342,fill=col,width=round(17*s*K_))
    for d in (-1,1):q.rounded_rectangle((X(d*33-15),Y(-8),X(d*33+15),Y(22)),6*s*K_,fill=col)
    c=c.rotate(135,center=((8+cx)*K_,(6+cy)*K_),resample=Image.BICUBIC);g._image.alpha_composite(c)
def b119():
    c,g=board(500,270);phone(g,100,135,1.35,RED);tx(g,320,112,'119',150,RED);tx(g,320,218,'立即撥打',50);return done(c,1.5)
def chips(n):
    c,g=board(640,510);y=78
    for ls in (('劇烈或加重的','胸痛、腹痛'),('吐血',),('大量血便',))[:n]:
        g.ellipse([(8+38)*K_,(6+y-14)*K_,(8+66)*K_,(6+y+14)*K_],fill=RED)
        for l in ls:g.text(((8+92)*K_,(6+y)*K_),l,font=font(80),fill=INK,anchor='lm',stroke_width=3,stroke_fill=INK);y+=100
        y+=18
    return done(c)
def er():
    c,g=board(500,300);r=lambda x0,y0,x1,y1,f,o=INK:g.rectangle(((8+x0)*K_,(6+y0)*K_,(8+x1)*K_,(6+y1)*K_),fill=f,outline=o,width=4*K_)
    r(95,110,405,262,(226,205,170,255));r(130,40,370,118,RED);tx(g,250,79,'急診',56,CREAM)
    for x in (115,335):
        for y in (135,190):r(x,y,x+50,y+36,(122,150,160,255))
    r(195,150,250,262,(90,115,122,255));r(250,150,305,262,(90,115,122,255));g.line(((8+60)*K_,(6+264)*K_,(8+440)*K_,(6+264)*K_),fill=INK,width=5*K_);return done(c,1.45)
def nocar():
    c,g=board(400,330);X=lambda v:(8+v)*K_;Y=lambda v:(6+v)*K_;G=(125,133,84,255)
    g.polygon([(X(135),Y(150)),(X(165),Y(108)),(X(238),Y(108)),(X(272),Y(150))],fill=G,outline=INK,width=4*K_);g.polygon([(X(152),Y(148)),(X(172),Y(119)),(X(196),Y(119)),(X(196),Y(148))],fill=(200,214,214,255));g.polygon([(X(206),Y(148)),(X(206),Y(119)),(X(233),Y(119)),(X(254),Y(148))],fill=(200,214,214,255))
    g.rounded_rectangle((X(105),Y(148),X(298),Y(200)),16*K_,fill=G,outline=INK,width=4*K_)
    for x in (150,252):g.ellipse((X(x-23),Y(178),X(x+23),Y(224)),fill=INK);g.ellipse((X(x-9),Y(192),X(x+9),Y(210)),fill=(190,180,165,255))
    g.ellipse((X(75),Y(35),X(325),Y(285)),outline=RED,width=20*K_);d=115*.7071;g.line((X(200-d),Y(160-d),X(200+d),Y(160+d)),fill=RED,width=20*K_);return done(c,1.5)
def tel(a,b,s):
    c,g=board(780,330);phone(g,112,165,1.5,(77,84,41,255));tx(g,484,97,a,72);tx(g,484,222,b,s,RED);return done(c)
CARD=[(b119(),at('s1',.42),T['s2']-.2)]+[(chips(i+1),T['s2']+.1 if i==0 else at('s2',(0,.4,.54)[i]),at('s2',(.4,.54,.7)[i]),i) for i in range(3)]+[(er(),at('s2',.7)+.3,T['s3']-.2),(nocar(),T['s3'],E['s3']+.4),(tel('其他持續不適','聯絡檢查單位',82),at('s4',.12),T['s5']-.05),(tel('花蓮慈院總機','03-8561825',98),T['s5']+.2,DUR+9)]
def frame(t):
    c=PLATE.copy();arm(c,'R',pose(t,'R'));arm(c,'L',pose(t,'L'));head(c,t)
    b=3*(1-cos(2*pi*t/4))/2;x0,x1,y0,y1=250,930,10,760;R=c[y0:y1+8,x0:x1];Y,X=np.mgrid[y0:y1,x0:x1].astype(np.float32)
    w=ss((X-260)/90)*ss((920-X)/90)*ss((750-Y)/400)*ss((Y-10)/26);c[y0:y1,x0:x1]=samp(np.dstack([np.pad(R,((0,0),(0,1),(0,0)),'edge'),np.ones((R.shape[0],R.shape[1]+1),np.float32)]),X-x0,Y-y0+b*w)[...,:3]
    for im,a,z,*i in CARD:
        if i:   # 條列一條一條加,框不重新淡入
            if not(a<=t<z+(.3 if i[0]==2 else 0)):continue
            u=min(1,(t-a)/.35) if i[0]==0 else 1;u*=min(1,(z+.3-t)/.3) if i[0]==2 else 1
        else:u=np.clip((t-a)/.35,0,1)*np.clip((z+.25-t)/.25,0,1)
        if u>0:
            u=float(ss(u));s=.9+.1*u;l=rs(im,s) if s<.999 else im;over(c,l*u,1225-l.shape[1]/2,(335 if l.shape[0]>370 else 245)-l.shape[0]/2)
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
    with mp.get_context('fork').Pool(8) as p:p.map(save,range(N),chunksize=12)
