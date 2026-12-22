# 空腹禁食選錯「不小心吃喝了怎麼辦」:麻醉專科護理師問、麻醉科醫師答(紙偶)
# 身體、頭、手臂全部用「原圖」:沒在動的地方就是原圖本身。頭全程同一顆,只換嘴巴和眼睛;手臂照輪廓描邊剪下,只在肩、肘轉
# 只有兩隻手會動:醫師畫面左手(食指)、護理師畫面右手(比 1、2、3)。不加動態模糊(會像殘影)
# 用法:python3 eat-duo.py <素材資料夾> <配音資料夾(n1 d1 d2 d3 d4 .wav,見 eat-voices.mjs)> <輸出資料夾> [秒數 …]
import sys,os,wave,json,numpy as np
from PIL import Image,ImageDraw,ImageFilter
from math import sin,cos,pi,radians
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
BASE,ORI=rgb(D+'吃喝_1底圖.png')/255,rgb(D+'吃喝_0原圖.png')/255;H,W=BASE.shape[:2];yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
def poly(pts):
    m=Image.new('L',(W*4,H*4));ImageDraw.Draw(m).polygon([(x*4,y*4) for x,y in pts],fill=255);return np.asarray(m.resize((W,H),Image.BOX)).astype(np.float32)/255
def filt(m,*f):
    im=Image.fromarray((np.clip(m,0,1)*255).astype(np.uint8))
    for q in f:im=im.filter(q)
    return np.asarray(im).astype(np.float32)/255
MX,MN,GB=ImageFilter.MaxFilter,ImageFilter.MinFilter,ImageFilter.GaussianBlur

# ---------- 描邊(在放大三倍的原圖上點的座標) ----------
q=lambda ox,oy,pts,k=3:[(ox+x/k,oy+y/k) for x,y in pts]
DS=[(265,105),(205,328),(165,553),(111,711),(95,1040),(88,1133),(145,1151),(268,1152),(311,1157),(318,1045),(323,932),(353,800),(354,665),(353,560),(349,240),(320,138)]
DH=[(143,1120),(159,1350),(158,1390),(120,1570),(149,1683),(199,1745),(253,1808),(274,1788),(275,1760),(280,1745),(242,1668),(239,1600),(248,1538),(260,1625),(281,1683),(302,1692),(305,1600),(303,1496),(252,1389),(252,1350),(270,1120)]
NA=[(70,188),(103,395),(99,510),(158,700),(205,920),(208,974),(170,1075),(173,1242),(194,1248),(209,1200),(218,1114),(238,1170),(234,1213),(180,1283),(178,1310),(181,1347),(197,1365),(287,1257),(313,1138),(275,968),(262,900),(256,700),(249,518),(199,385),(194,126)]
SLEEVE,DHAND,NARM=poly(q(310,290,DS)),poly(q(310,290,DH)),poly(q(1170,440,NA))
JOINT=dict(DL=((410,350),(387,560),(379,745)),NR=((1210,440),(1230,630),(1250,757)))
RE=dict(DL=42,NR=23)

# ---------- 頭:直接用原圖的頭,下巴照輪廓剪 ----------
JAW=dict(D=q(420,0,[(-60,375),(150,372),(165,363),(177,406),(192,424),(250,468),(292,468),(328,432),(351,404),(359,363),(580,375)],2),
 N=q(980,60,[(-40,486),(125,484),(193,429),(245,462),(292,436),(370,482),(520,482)],2))
NECK=dict(D=(515,584),N=(1078,1127));HBOX=dict(D=(430,665,0,240),N=(995,1210,55,308))
jy=lambda w,x:np.interp(x,[p[0] for p in JAW[w]],[p[1] for p in JAW[w]])
diff=np.abs(ORI-BASE).max(2);PLATE=ORI.copy();HEAD={}
for w in 'DN':
    x0,x1,y0,y1=HBOX[w];box=(xx>=x0)&(xx<x1)&(yy>=y0)&(yy<y1);above=np.clip(jy(w,xx)-yy+.5,0,1)
    im=Image.fromarray(((box&(diff>.10))*255).astype(np.uint8)).filter(MX(5)).filter(MN(5)).convert('L')
    # 從外面往裡灌,剩下的就是整顆頭(眼白、皮膚和背景接近的地方不會破洞)
    pad=Image.new('L',(W+2,H+2),0);pad.paste(im,(1,1));pad=pad.point(lambda v:255 if v>127 else 0);ImageDraw.floodfill(pad,(0,0),128)
    m=(np.asarray(pad)[1:-1,1:-1]!=128).astype(np.float32);m=filt(m,MN(5),MX(5),GB(.8))*above*box
    HEAD[w]=np.dstack([ORI*m[...,None],m]).astype(np.float32)
    k=filt((m>.02).astype(np.float32),MX(11),GB(2))[...,None]*box[...,None];PLATE=PLATE*(1-k)+BASE*k
    a,b=NECK[w]   # 脖子往上多留一段藏在下巴後面,點頭時不會露出背景
    for x in range(a,b):
        j=int(np.ceil(jy(w,x)))+2;PLATE[j:j+14,x]=ORI[j:j+14,x];PLATE[j-22:j,x]=ORI[j+1,x]
# ---------- 嘴巴、眼睛:從九格表情圖取,對準原圖的臉 ----------
def faces(w,f,s0,guess,parts):
    h=key(f);cw,ch=h.shape[1]//3,h.shape[0]//3;x0,x1,y0,y1=HBOX[w];mask=HEAD[w][...,3];res={}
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
    print(w,'表情圖對齊 誤差',round(best[0],4),'比例',round(s,3),dx0,dy0)
    for i,names in parts.items():
        out=HEAD[w].copy()
        for (cx,cy,rx,ry) in names:
            r=np.maximum(np.abs(X-cx)/rx,np.abs(Y-cy)/ry);ring=(r>.95)&(r<1.45)&M
            b=min((cost(cells[i],s,a,c,cen[i],ring),a,c) for a in np.arange(dx0-5,dx0+5.1,1) for c in np.arange(dy0-9,dy0+9.1,1))
            b=min((cost(cells[i],s,a,c,cen[i],ring),a,c) for a in np.arange(b[1]-.75,b[1]+.8,.25) for c in np.arange(b[2]-.75,b[2]+.8,.25))
            z=warp(cells[i],s,b[1],b[2],*cen[i],xx,yy);R=np.maximum(np.abs(xx-cx)/rx,np.abs(yy-cy)/ry);RR=np.hypot((xx-cx)/rx,(yy-cy)/ry)
            rg=(R>.9)&(R<1.3)&(mask>.97)&(z[...,3]>.97);g=np.median(ORI[rg],0)/np.median(z[rg][:,:3],0)
            k=ss((1.12-RR)/.22)*mask;out[...,:3]=out[...,:3]*(1-k[...,None])+np.clip(z[...,:3]*g,0,1)*k[...,None]
        res[i]=out[y0:y1,x0:x1]
    res[0]=HEAD[w][y0:y1,x0:x1].copy();return res
# 畫面座標:嘴 (中心x,中心y,半寬,半高)、兩眼
fd=lambda x,y:(420+x/2,y/2);fn=lambda x,y:(980+x/2,60+y/2)
DM=(*fd(265,392),36,22);DE=[(*fd(204,262),23,13),(*fd(317,262),23,13)];NM=(*fn(245,394),32,17);NE=[(*fn(180,290),25,14),(*fn(308,290),25,14)]
FACE=dict(D=faces('D','吃喝_2醫師頭.png',.72,0,{1:[DM],2:[DM],6:DE}),N=faces('N','吃喝_3護理師頭.png',.78,0,{1:[NM],2:[NM],6:NE}))

# ---------- 手臂 ----------
def region(m,x0,x1,d=7,g=1):k=filt((m>.02).astype(np.float32),MX(d),GB(g));return (k*(xx>=x0)*(xx<x1))[...,None]
# 醫師手臂後面:白袍邊緣以右保留原圖,以左是牆(底圖有白袍的地方用旁邊的牆補)
EDGE=q(310,290,[(266,90),(268,104),(292,200),(322,320),(340,450),(352,620),(354,860),(341,1000),(335,1150),(311,1330),(299,1500),(291,1700),(283,1920)])
COAT=poly(EDGE+[(700,930),(700,320)]);WALL=BASE.copy();WALL[:,28:]=BASE[:,:-28];t=ss((xx-392)/8)[...,None];t[300:425]=ss((xx[300:425]-398)/5)[...,None];B2=BASE*(1-t)+WALL*t
kd=region(np.maximum(SLEEVE,DHAND),0,431,13,4)*(1-COAT[...,None]);kd=np.maximum(kd,(np.maximum(SLEEVE,DHAND)>.02)[...,None]*(1-COAT[...,None]));PLATE=PLATE*(1-kd)+B2*kd
th=(filt(DHAND,MX(7),GB(1))*COAT)[...,None];PLATE=PLATE*(1-th)+np.roll(ORI,-9,1)*th   # 拇指碰到白袍的地方,用旁邊的布補
ln=Image.new('L',(W*4,H*4));ImageDraw.Draw(ln).line([(x*4,y*4) for x,y in EDGE[4:9]],fill=255,width=5);ln=(np.asarray(ln.resize((W,H),Image.BOX)).astype(np.float32)/255*.8)[...,None];PLATE=PLATE*(1-ln)+np.array([.24,.15,.10],np.float32)*ln
OPEN=poly(q(1170,440,[(45,215),(190,128),(307,70),(300,100),(200,175),(75,225)]));kn=region(np.maximum(NARM,OPEN),1180,1300)
FRONT=poly(q(1170,440,[(55,-250),(200,-250),(310,70),(190,124),(44,210),(33,130)]))   # 護理師短袖的正面,蓋在手臂上
kn=kn*(1-FRONT[...,None]);PLATE=PLATE*(1-kn)+BASE*kn
ang=lambda a,b:float(np.degrees(np.arctan2(b[1]-a[1],b[0]-a[0])))
SRC={'DL':ORI,'NR':ORI.copy()}
for x in range(1192,1236):   # 護理師上臂往袖子裡多長一段,轉動時袖口不會露縫
    e=440+np.interp((x-1170)*3,[46,190,307],[214,127,71])/3+3;e=int(e);SRC['NR'][e-26:e,x]=ORI[e+1,x]
NARM2=np.maximum(NARM,poly([(1195,470),(1195,503),(1234.5,484),(1234.5,450)]))
PIECE={};FILL={}
def crop(rgbm,a):
    ys,xs=np.where(a>0);b0,b1,a0,a1=max(0,ys.min()-3),ys.max()+4,max(0,xs.min()-3),xs.max()+4;return np.dstack([rgbm[b0:b1,a0:a1]*a[b0:b1,a0:a1,None],a[b0:b1,a0:a1]]).astype(np.float32),a0,b0
for nm,arm in (('DL',SLEEVE),('NR',NARM2)):
    S0,E0,W0=[np.array(p,np.float32) for p in JOINT[nm]];f=(W0-E0)/np.hypot(*(W0-E0));LF=float(np.hypot(*(W0-E0)))
    tf=(xx-E0[0])*f[0]+(yy-E0[1])*f[1];disk=np.clip(RE[nm]-np.hypot(xx-E0[0],yy-E0[1])+.5,0,1);dn=np.clip(tf+.5,0,1)
    src=SRC[nm];up=arm*np.maximum(1-dn,np.clip(RE[nm]-(.5 if nm=='DL' else 3.5)-np.hypot(xx-E0[0],yy-E0[1]),0,1))
    if nm=='DL':   # 手肘彎起來後,前臂袖子要是乾淨的布面:去掉原圖那塊陰影三角形的上半截
        fore=np.maximum(arm*np.maximum(dn,disk),DHAND*(tf<LF+4));over=DHAND*(1-SLEEVE)
    else:fore=arm*np.maximum(dn,disk)*(tf<LF+4)
    if nm=='DL':   # 袖子在手肘處收成和圓角一樣寬,彎起來外側才會順
        lim=RE[nm]+np.maximum(np.abs(tf)-6,0)*.22;sv=np.abs((xx-E0[0])*-f[1]+(yy-E0[1])*f[0]);tr=np.clip(lim-sv+.5,0,1);upt,foret=up*tr,fore*np.where(tf<75,tr,1)
    else:upt,foret=up,fore
    # 手肘附近另備一份沒有輪廓線、沒有陰影的乾淨布面/膚色,彎起來時兩片融成一整隻
    r=np.hypot(xx-E0[0],yy-E0[1]);g=RE[nm]/30;sf=(xx-E0[0])*-f[1]+(yy-E0[1])*f[0]
    if nm=='DL':z=samp(ORI,465+(xx-383)*.85,850+(yy-556)*.85);k=ss((tf+62)/14)*ss((72-tf)/14)*(1-(1-filt(arm,MN(9)))*ss((r-48)/12))   # 白袍下襬的乾淨布
    else:t2=(60+np.abs(tf)*.6)*g;v2=np.clip(sf,-14*g,14*g);z=samp(ORI,E0[0]+f[0]*t2-f[1]*v2,E0[1]+f[1]*t2+f[0]*v2);k=ss((62*g-r)/(20*g))
    k=k[...,None];cl=src*(1-k)+z*k;FILL[nm]=np.median(cl[(r<RE[nm]*.6)],0).astype(np.float32);PIECE[nm]=(crop(src,up),crop(src,fore),crop(cl,upt),crop(cl,foret))
def place(c,pc,P,th,Q,o=1,fs=1,f=None):   # fs:沿著 f 方向縮短(手臂朝鏡頭抬起時看起來變短)
    im,ox,oy=pc;h,w=im.shape[:2];a=radians(th);R=np.array([[cos(a),-sin(a)],[sin(a),cos(a)]])
    cs=np.array([[ox,oy],[ox+w,oy],[ox,oy+h],[ox+w,oy+h]]);d=(cs-np.array(P))@R.T+np.array(Q);x0,y0=np.floor(d.min(0)).astype(int)-2;x1,y1=np.ceil(d.max(0)).astype(int)+2
    x0,y0=max(0,x0),max(0,y0);x1,y1=min(c.shape[1],x1),min(c.shape[0],y1)
    if x1<=x0 or y1<=y0:return
    Y,X=np.mgrid[y0:y1,x0:x1].astype(np.float32);dx,dy=X-Q[0],Y-Q[1];sx,sy=cos(a)*dx+sin(a)*dy,-sin(a)*dx+cos(a)*dy
    if fs!=1:g=np.maximum(sx*f[0]+sy*f[1],0)*(1/fs-1);sx,sy=sx+g*f[0],sy+g*f[1]
    l=samp(im,P[0]+sx-ox,P[1]+sy-oy)*o
    r=c[y0:y1,x0:x1];r*=1-l[...,3:];r+=l[...,:c.shape[2]]
# 手掌:轉正成手腕在 (60,130)、朝右;長度和手腕寬度對齊原圖的手
AD,AN=key('吃喝_4醫師手臂.png'),key('吃喝_5護理師手臂.png')
def hand(sh,wr,frm,L=None,skin=None,rw=None):
    w=np.array(wr,float);d=w-np.array(frm,float);d=d/np.hypot(*d);n=np.array([-d[1],d[0]])
    k=np.arange(-60,61,.5);a=samp(sh,(w[0]+n[0]*k)[None].astype(np.float32),(w[1]+n[1]*k)[None].astype(np.float32))[0,:,3]>.5
    on=np.where(a)[0];c=int(on[np.argmin(np.abs(on-120))]);i=j=c
    while i>0 and a[i-1]:i-=1
    while j<240 and a[j+1]:j+=1
    w=w+n*(k[i]+k[j])/2;half=(k[j]-k[i])/2;u=np.arange(0,260,.5);vv=np.arange(-75,76,1.5);UU,VV=np.meshgrid(u,vv)
    al=(samp(sh,(w[0]+d[0]*UU+n[0]*VV).astype(np.float32),(w[1]+d[1]*UU+n[1]*VV).astype(np.float32))[...,3]>.5).any(0);ln=float(u[np.argmin(al)] if not al.all() else u[-1])
    if L is None:L,rw=ln,half
    S=L/ln;y,x=np.mgrid[0:300,0:300].astype(np.float32);uu,v=x-60,y-130;t=rw/(half*S);v=v/(t+(1-t)*ss((uu-4)/32));uu,v=uu/S,v/S
    o=samp(sh,w[0]+d[0]*uu+n[0]*v,w[1]+d[1]*uu+n[1]*v)
    o[:,60+int(L)+12:]=0;o[:130-int(rw)-16,:60+20]=0;o[130+int(rw)+16:,:60+20]=0;o[:,:54]=0;o[:max(0,130-int(L*.7))]=0;o[130+int(L*.7):]=0
    mk=Image.fromarray(((o[...,3]>.12)*255).astype(np.uint8)).copy();ImageDraw.floodfill(mk,(72,130),128);o*=(np.asarray(mk)==128)[...,None]   # 只留和手腕連在一起的部分
    if skin is not None:
        m=(o[...,3]>.97)&(o[...,0]>.6)&(o[...,0]>o[...,2]*1.15);g=(skin/np.median(o[m][:,:3],0)).astype(np.float32);f=np.clip((o[...,0]-o[...,2]*1.05)/.08,0,1)[...,None]
        o[...,:3]=np.minimum(o[...,:3]*(g*f+1-f),o[...,3:])
    return o.astype(np.float32),L,half
HAND={};HL={}
for nm,m in (('DL',DHAND),('NR',NARM)):
    S0,E0,W0=JOINT[nm];o,L,hw=hand(np.dstack([ORI*m[...,None],m]).astype(np.float32),W0,E0);HAND[nm+'0']=o
    HL[nm]=(L,hw,np.median(ORI[int(W0[1])-45:int(W0[1])-15,int(W0[0])-6:int(W0[0])+6].reshape(-1,3),0).astype(np.float32))
def gh(nm,sh,wr,frm,k):L,hw,sk=HL[nm];return hand(sh,wr,frm,L*k,sk,hw)[0]
HAND.update(idx=gh('DL',AD,(556,152),(558,205),1.0),n1=gh('NR',AN,(775,165),(752,212),1.0),n2=gh('NR',AN,(1215,165),(1192,212),1.0),n3=gh('NR',AN,(1655,165),(1632,212),1.0))
def armlayer(c,nm,du,af,ah,h):
    S0,E0,W0=JOINT[nm];up,lo,upc,loc=PIECE[nm];af0=ang(E0,W0);LF=float(np.hypot(W0[0]-E0[0],W0[1]-E0[1]));a=radians(du)
    E=(S0[0]+cos(a)*(E0[0]-S0[0])-sin(a)*(E0[1]-S0[1]),S0[1]+sin(a)*(E0[0]-S0[0])+cos(a)*(E0[1]-S0[1]))
    bend=abs(((af-af0-du+180)%360)-180);u=(cos(radians(af0)),sin(radians(af0)));fs=1-.42*sin(pi*float(np.clip(bend/165,0,1)))**2;LF*=fs;wb=float(ss((bend-10)/25))
    o=1-float(ss((bend-16)/12)) if nm=='DL' else 1
    if o>0:place(c,up,S0,du,S0,o)
    if wb>0:place(c,upc,S0,du,S0,wb if o==1 else 1)
    if o>0:place(c,lo,E0,af-af0,E,o,fs,u)
    if wb>0:   # 輪廓線:照兩片合起來的外形畫一筆;內側只留一小段皺褶
        place(c,loc,E0,af-af0,E,wb if o==1 else 1,fs,u);R=110;g=RE[nm]/30;gx,gy=int(E[0])-R,int(E[1])-R;m=[]
        for q_,P,Q,th,sx,ff in ((upc,S0,S0,du,1,None),(loc,E0,E,af-af0,fs,u)):l=np.zeros((2*R,2*R,4),np.float32);place(l,q_,P,th,(Q[0]-gx,Q[1]-gy),1,sx,ff);m.append(l[...,3])
        Y,X=np.mgrid[gy:gy+2*R,gx:gx+2*R].astype(np.float32);d=np.hypot(X-E[0],Y-E[1]);M0=np.maximum(*m);M=np.maximum(M0,filt(M0,*((MX(15),MX(13),MN(15),MN(13)) if nm=='DL' else (MX(15),MN(15))),GB(1.2))*ss(((56 if nm=='NR' else 50)*(g if nm=='NR' else 1)-d)/10));M=np.maximum(M0,np.clip((M-.5)*2.6+.5,0,1));er=lambda z:filt(z,MN(3),GB(.6))
        al=(X-E[0])*cos(radians(af))+(Y-E[1])*sin(radians(af));ln=np.clip(M-er(M),0,1)*ss((60*g-d)/16);cr=np.clip(m[1]-er(m[1]),0,1)*er(m[0])*ss((al-10*g)/16)*.8
        k=(np.maximum(ln,cr)*wb)[...,None];z=c[gy:gy+2*R,gx:gx+2*R];p=((M-M0)*wb)[...,None];z[:]=z*(1-p)+FILL[nm]*p;z[:]=z*(1-k)+np.array([.24,.15,.10],np.float32)*k
    place(c,(HAND[h],0,0),(60,130),ah,(E[0]+LF*cos(radians(af)),E[1]+LF*sin(radians(af))))
# ---------- 時間表 ----------
def wav(n):
    w=wave.open(V+n+'.wav');a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768;sr=w.getframerate();m=int(len(a)*48000/sr);return np.interp(np.arange(m)*sr/48000,np.arange(len(a)),a)
GAP=dict(n1=.65,d1=.45,d2=.75,d3=.78,d4=.78);WHO=dict(n1='N',d1='D',d2='D',d3='D',d4='D');A={};T={};E={};t=0
for n in GAP:a=wav(n);t=round((t+GAP[n])*FPS)/FPS;T[n]=t;A[n]=a;t=E[n]=t+len(a)/48000
DUR=round((t+2.6)*FPS)/FPS;N=round(DUR*FPS);at=lambda n,s:T[n]+s
def mouths(a):   # 每個嘴型至少停 3 格,不會抖
    h=2000;r=np.array([np.sqrt((a[i:i+h]**2).mean()) for i in range(0,len(a),h)]);r=r/(np.percentile(r,92)+1e-6);r=np.convolve(np.pad(r,1,'edge'),[.25,.5,.25],'valid');g=np.where(r<.17,0,np.where(r<.66,1,2));o=[];c,k=0,9
    for v in g:
        if v!=c and k>=3:c,k=(1 if abs(v-c)==2 else v),0
        o.append(int(c));k+=1
    return o
M={n:mouths(A[n]) for n in GAP}
def mouth(t,who):
    for n in GAP:
        if WHO[n]==who and T[n]<=t<E[n]-.04:return M[n][min(len(M[n])-1,int((t-T[n])*FPS+1e-6))]
    return 0
# 手勢:(上臂轉幾度, 前臂角度, 手掌加彎, 手掌);角度 0 右、90 下、-90 上
_a={k:ang(JOINT[k][1],JOINT[k][2]) for k in JOINT}
PO=dict(DL0=(0,_a['DL'],0,'DL0'),DLi=(22,262,2,'idx'),NR0=(0,_a['NR'],0,'NR0'),NR1=(-12,-70,-4,'n1'),NR2=(-12,-70,-4,'n2'),NR3=(-12,-70,-4,'n3'))
K=dict(DL=[(0,'DL0'),(at('d1',-.1),'DLi'),(E['d1']-.55,'DL0')],NR=[(0,'NR0'),(at('d2',-.55),'NR1'),(at('d3',-.02),'NR2'),(at('d4',-.02),'NR3'),(E['d4']+.25,'NR0')])
def track(K):
    dt=1/240;n=int((DUR+1)/dt);tt=np.arange(n)*dt;o=np.zeros((n,3))
    for j,lag in enumerate((0,.04,.1)):   # 上臂先動,前臂、手掌稍慢;起步和停下都慢慢來,不彈
        g=np.full(n,float(PO[K[0][1]][j]))
        for i in range(1,len(K)):
            p=np.clip((tt-K[i][0]-lag)/.95,0,1);g+=(PO[K[i][1]][j]-PO[K[i-1][1]][j])*(p**3*(p*(6*p-15)+10))
        o[:,j]=g
    o[:,2]+=o[:,1]-np.clip(.045*np.gradient(o[:,1],dt),-16,16);h=[];cur=PO[K[0][1]][3];i=0
    for k in range(n):
        while i+1<len(K) and k*dt>=K[i+1][0]:i+=1
        a=PO[K[i][1]]
        if i:
            b=PO[K[i-1][1]]
            if (o[k,1]-b[1])/(a[1]-b[1])>.5 if a[1]!=b[1] else True:cur=a[3]
        h.append(cur)
    return o,h
TR={k:track(v) for k,v in K.items()}
def pose(t,nm):
    o,h=TR[nm];k=min(len(h)-1,int(round(t*240)));a=o[k];up=float(ss((abs(a[1]-90)-20)/60));w=.8*sin(t*1.7+(3 if nm=='NR' else 0))*up;return a[0]+.2*w,a[1]+w,a[2]+1.2*w,h[k]
# 頭:小小的點頭,說話時跟著句子輕輕動;眨眼 4 格
BL=dict(D=[2.0,at('n1',4.6),at('d1',2.9),at('d2',.1),at('d3',1.6),E['d4']+.45],N=[at('n1',2.3),at('d1',1.0),at('d2',1.4),at('d3',.9),at('d4',2.2),E['d4']+1.1])
NOD=dict(D=[(at('n1',4.1),1.1,3),(at('d1',.1),.9,2.5),(at('d1',2.6),1.0,2.5),(at('d2',.1),.9,2),(at('d3',.1),.9,2),(at('d4',.1),.9,2),(E['d4']+.3,1.1,3)],
 N=[(at('n1',.1),.9,2),(at('n1',3.3),1.0,2.5),(at('d1',1.8),1.1,3),(at('d2',1.0),1.0,2.5),(at('d3',1.0),1.0,2.5),(at('d4',1.0),1.0,2.5),(E['d4']+.4,1.1,3)])
def headlayer(c,t,w):
    m=mouth(t,w);x0,x1,y0,y1=HBOX[w];im=FACE[w][m];b=any(0<=t-x<.15 for x in BL[w])
    if b:   # 眼睛和嘴巴分開換,說話時也能眨眼
        z=FACE[w][6];f=((np.mgrid[y0:y1,x0:x1][0])<((DM if w=='D' else NM)[1]-(DM if w=='D' else NM)[3]*1.15))[...,None];im=np.where(f,z,im)
    dy=sum(a*sin(pi*np.clip((t-s)/d,0,1))**2 for s,d,a in NOD[w]);r=.45*sin(t*.9+(0 if w=='D' else 2))
    px=sum(NECK[w])/2;py=y1-15;place(c,(im,x0,y0),(px,py),r,(px,py+dy))
def frame(t):
    c=PLATE.copy();armlayer(c,'NR',*pose(t,'NR'));f=FRONT[...,None];c=c*(1-f)+ORI*f;armlayer(c,'DL',*pose(t,'DL'))
    for w in 'DN':headlayer(c,t,w)
    for x0,x1,y0,y1,T0,ph in ((200,800,0,800,4.2,0),(880,1390,40,800,3.8,1.3)):   # 呼吸
        bb=2.6*(1-cos(2*pi*t/T0+ph))/2;Y,X=np.mgrid[y0:y1,x0:x1].astype(np.float32);L=x0 if x0<800 else np.interp(Y,[350,480],[957,x0]);R=x1-1 if x0>800 else np.interp(Y,[350,480],[704,x1-1]);w=ss((X-L)/60)*ss((R-X)/60)   # 避開牆上的掛圖
        w=w*ss((y1-Y)/420)*ss((Y-y0)/26)
        c[y0:y1,x0:x1]=samp(np.dstack([c[y0:y1+8,x0:x1+2],np.ones((y1+8-y0,x1+2-x0),np.float32)]),X-x0,Y-y0+bb*w)[...,:3]
    return c
def img(t):return Image.fromarray((np.clip(frame(t),0,1)*255+.5).astype(np.uint8))
def save(i):img(i/FPS).resize((1440,810),Image.LANCZOS).save(OUT+f'frames/{i:05d}.jpg',quality=95,subsampling=0)
if __name__=='__main__':
    print('片長',DUR,{k:round(v,2) for k,v in T.items()},{k:round(v,2) for k,v in E.items()});json.dump(T,open(OUT+'times.json','w'))
    if len(sys.argv)>4:
        for s in sys.argv[4:]:img(float(s)).save(OUT+f's{float(s):06.2f}.png')
        sys.exit()
    x=np.zeros(int(DUR*48000)+1)
    for n in GAP:i=int(T[n]*48000);x[i:i+len(A[n])]+=A[n]
    w=wave.open(OUT+'voice.wav','wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(48000);w.writeframes((np.clip(x,-1,1)*32767).astype(np.int16).tobytes());w.close()
    import multiprocessing as mp
    with mp.get_context('fork').Pool(8) as p:p.map(save,range(N),chunksize=12)
