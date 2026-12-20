# 香菸關答對的動畫:阿伯低頭搖頭 → 把菸放回盒子 → 蓋上盒蓋(14 秒,10 秒後循環呼吸、眨眼)
# 用法:python3 smoke-refuse.py <素材資料夾(收菸_1底圖…收菸_4放菸的手、阿伯不抽煙)> <輸出資料夾> [秒數 秒數 …]
#   給秒數只輸出那幾格 PNG;不給就輸出全部 frames/%04d.jpg。需要 numpy、Pillow
import sys,os,numpy as np
from PIL import Image
from math import cos,sin,pi,radians
D,OUT=sys.argv[1]+'/',sys.argv[2]+'/';FPS,DUR,LOOP=24,14,10
os.makedirs(OUT+'frames',exist_ok=True)
ss=lambda x:(lambda x:x*x*(3-2*x))(np.clip(x,0,1))
def rgb(f):return np.asarray(Image.open(D+f).convert('RGB')).astype(np.float32)
def key(f,skin=False):  # 去綠幕,回傳預乘 alpha 的 RGBA(0–1)
    a=rgb(f);ex=a[...,1]-np.maximum(a[...,0],a[...,2]);al=1-np.clip((ex-12)/190,0,1);al[al<.06]=0
    c=np.clip((a-(1-al[...,None])*np.array([0,250,0],np.float32))/np.maximum(al,.02)[...,None],0,255)
    c[...,1]=np.minimum(c[...,1],np.maximum(c[...,0],c[...,2]))
    if skin:                # 指縫殘留的綠色改成膚色陰影
        m=(c[...,1]>.8*c[...,0])&(c[...,2]<.6*c[...,0]);c[...,1][m]=c[...,0][m]*.58;c[...,2][m]=c[...,0][m]*.32
    return np.dstack([c*al[...,None],al*255]).astype(np.float32)/255
def samp(im,x,y):           # 雙線性取樣,圖外透明
    h,w=im.shape[:2];x0=np.floor(x).astype(int);y0=np.floor(y).astype(int);fx=(x-x0)[...,None].astype(np.float32);fy=(y-y0)[...,None].astype(np.float32)
    ok=((x0>=0)&(y0>=0)&(x0<w-1)&(y0<h-1))[...,None];x0=np.clip(x0,0,w-2);y0=np.clip(y0,0,h-2)
    return ((im[y0,x0]*(1-fx)+im[y0,x0+1]*fx)*(1-fy)+(im[y0+1,x0]*(1-fx)+im[y0+1,x0+1]*fx)*fy)*ok
def over(b,l,x0,y0):
    h,w=l.shape[:2];r=b[y0:y0+h,x0:x0+w];r*=1-l[...,3:];r+=l[...,:3]
def poly(shape,pts):
    from PIL import ImageDraw
    m=Image.new('L',(shape[1]*2,shape[0]*2));ImageDraw.Draw(m).polygon([(x*2,y*2) for x,y in pts],fill=255)
    return (np.asarray(m.resize((shape[1],shape[0]),Image.BOX)).astype(np.float32)/255)[...,None]
def half(im,s):             # 先縮小再取樣,避免縮小時鋸齒
    a=np.dstack([np.asarray(Image.fromarray(im[...,i]).resize((round(im.shape[1]*s),round(im.shape[0]*s)),Image.LANCZOS)) for i in range(im.shape[2])]);a=np.clip(a,0,1)
    return a
BASE=rgb('收菸_1底圖.png')/255;ORI=rgb('阿伯不抽煙.png')/255;H,W=BASE.shape[:2]

# ---------- 頭:六格對齊到同一位置,相鄰角度用特徵點過渡,不拉伸單顆頭 ----------
HS=.762;sheet=key('收菸_2頭.png');heads=[]
for i in range(6):
    c=sheet[i//3*512:i//3*512+512,i%3*512:i%3*512+512];ys,xs=np.where(c[...,3]>.5)
    dx,dy=(xs.min()+xs.max())/2-251.5,(ys.min()+ys.max())/2-244
    Y,X=np.mgrid[0:512,0:512].astype(np.float32);heads.append(samp(c,X+dx,Y+dy))
def gray(c):g=c[...,:3].mean(-1)+(1-c[...,3])*.0;return g
def match(a,b,R=26,r=13):   # 在 a 取特徵點,找 b 的對應位置
    ga,gb=gray(a),gray(b);P=[];Q=[]
    for y in range(24,490,17):
        for x in range(24,490,17):
            p=ga[y-r:y+r+1,x-r:x+r+1] if y-r>=0 and x-r>=0 else None
            if p is None or p.shape!=(2*r+1,2*r+1) or p.std()<.06:continue
            best=[]
            p0=p-p.mean();n0=np.sqrt((p0**2).sum())
            for dy in range(-8,9,1):
                for dx in range(-R,R+1,1):
                    yy,xx=y+dy,x+dx
                    if yy-r<0 or xx-r<0 or yy+r>=512 or xx+r>=512:continue
                    q=gb[yy-r:yy+r+1,xx-r:xx+r+1];q0=q-q.mean();best.append(((p0*q0).sum()/(n0*np.sqrt((q0**2).sum())+1e-6)-.002*(abs(dx)+abs(dy)),dx,dy))
            s,dx,dy=max(best)
            if s>.6:P.append((x,y));Q.append((dx,dy))
    P=np.array(P,float);Q=np.array(Q,float);keep=[]
    for p,q in zip(P,Q):    # 和鄰居差太多的點丟掉
        n=np.argsort(((P-p)**2).sum(1))[1:10];keep.append(np.abs(q-np.median(Q[n],0)).max()<4)
    k=np.array(keep);return P[k],Q[k]
def field(P,Q):             # 散點位移 → 平滑位移場
    Y,X=np.mgrid[0:512:8,0:512:8].astype(np.float32);d=((X[...,None]-P[:,0])**2+(Y[...,None]-P[:,1])**2);w=np.exp(-d/(2*20**2))+1e-4*np.exp(-d/(2*90**2))+1e-12
    f=np.stack([(w*Q[:,i]).sum(-1)/w.sum(-1) for i in (0,1)],-1).astype(np.float32)
    return np.dstack([np.asarray(Image.fromarray(f[...,i]).resize((512,512),Image.BICUBIC)) for i in (0,1)])
cf=OUT+'flow.npy'
if os.path.exists(cf):FL=np.load(cf)
else:
    FL=[]
    for i,j in ((1,2),(2,3),(3,4),(1,5)):
        P,Q=match(heads[i],heads[j]);P2,Q2=match(heads[j],heads[i]);print('頭',i+1,j+1,len(P),np.abs(Q).mean(0));FL+=[field(P,Q),field(P2,Q2)]
    FL=np.array(FL);np.save(cf,FL)
YY,XX=np.mgrid[0:512,0:512].astype(np.float32);cache={}
def morph(a,b,k,t):
    if t<=0:return a
    if t>=1:return b
    A=samp(a,XX-FL[2*k][...,0]*t,YY-FL[2*k][...,1]*t);B=samp(b,XX-FL[2*k+1][...,0]*(1-t),YY-FL[2*k+1][...,1]*(1-t));m=ss((t-.2)/.6);return A*(1-m)+B*m
def head(p,blink):
    q=(round(p*32),round(blink*8))
    if q not in cache:
        p=q[0]/32;i=min(int(p),2);h=morph(heads[1+i],heads[2+i],i,p-i)
        if q[1]:h=morph(heads[1],heads[5],3,q[1]/8)
        cache[q]=half(h,HS)
    return cache[q]
# 頭 2 的下巴、鼻子對到原圖
HX,HY=round(430-268*HS),round(352-460*HS)

# ---------- 手臂 ----------
AS=.89;AR=key('收菸_4放菸的手.png',True);EL=np.array([64,620.]);ES=np.array([215,620.])
arm=[AR[:,o:o+560 if o+560<1536 else 1536].copy() for o in (0,487,973)]
for i in (0,1):arm[i][:,516:]=0
cut=poly(AR.shape,[(472.2,416.5),(475,420.5),(480,423.5),(485,425),(489.5,425.5),(491,434),(497,442),(497,545),(460,545),(460,447),(467,444.5),(472.2,438)])[:,:560]
raw=key('收菸_4放菸的手.png')[:,:560]
arm[0]*=1-cut
cig=raw[408:540,470:491].copy();cig[:22]=cig[24:46][::-1];cig[:,:2]=0;cig[:,-2:]=0
cy,cx=np.mgrid[0:132,0:21];e=((cx-10)/8.6)**2+((cy-3)/2.5)**2  # 濾嘴頂端的切面
cig[:4][(e[:4]>1.15)]=0
cig[(e<1.15)]=[.62,.4,.15,1];cig[(e<.7)]=[.98,.85,.62,1]
# 手縮小:手腕以後整個縮成 HAND 倍,前臂往手腕順順變細(長度不變)
HAND=.78;AX0=np.array([95,640.]);AX=np.array([220,-175.]);WL=float(np.hypot(*AX));AX=AX/WL
_s=np.arange(-200,700,1.);_g=1-(1-HAND)*ss((_s-90)/(WL-90));_f=np.concatenate([[0],np.cumsum(np.where(_s[:-1]<WL,1.0,HAND))])-200
def shrink(x,y):            # 素材座標 → 縮小後
    a=(x-AX0[0])*AX[0]+(y-AX0[1])*AX[1];n=-(x-AX0[0])*AX[1]+(y-AX0[1])*AX[0];g=np.interp(a,_s,_g);a2=np.interp(a,_s,_f);n=n*g
    return AX0[0]+a2*AX[0]-n*AX[1],AX0[1]+a2*AX[1]+n*AX[0]
def unshrink(x,y):
    a2=(x-AX0[0])*AX[0]+(y-AX0[1])*AX[1];n=-(x-AX0[0])*AX[1]+(y-AX0[1])*AX[0];a=np.interp(a2,_f,_s);n=n/np.interp(a,_s,_g)
    return AX0[0]+a*AX[0]-n*AX[1],AX0[1]+a*AX[1]+n*AX[0]
def armlayer(k,th,tx,ty):   # th:前臂繞手肘往下轉的角度;上臂不動
    x0,y0,x1,y1=190,330,680,660;Y,X=np.mgrid[y0:y1,x0:x1].astype(np.float32)
    w=ss((X-ES[0]-25)/115);X=X-ES[0]-tx*w;Y=Y-ES[1]-ty*w;a=np.radians(-1.7+th*w)
    return samp(arm[k],*unshrink((X*np.cos(a)+Y*np.sin(a))/AS+EL[0],(-X*np.sin(a)+Y*np.cos(a))/AS+EL[1])),x0,y0
def hp(u,th,tx,ty):         # 手上的點(素材座標)→ 畫面座標
    a=radians(-1.7+th);u=shrink(*u);x,y=(u[0]-EL[0])*AS,(u[1]-EL[1])*AS;return ES[0]+tx+x*cos(a)-y*sin(a),ES[1]+ty+x*sin(a)+y*cos(a)
CW=.56
def ciglayer(top,ang,bl):      # top:濾嘴上端的畫面位置
    x0,y0=int(top[0])-60,int(top[1])-20;Y,X=np.mgrid[y0:y0+160,x0:x0+120].astype(np.float32);X=X-top[0];Y=Y-top[1];a=radians(ang)
    l=samp(cig,(X*cos(a)+Y*sin(a))/(AS*CW)+10,(-X*sin(a)+Y*cos(a))/(AS*HAND)+1)
    q=slot(bl,(350,440));d=(X+top[0]-q[0])*.19+(Y+top[1]-q[1])   # 盒子裡面的部分不畫
    return l*np.clip(.5-d,0,1)[...,None],x0,y0

# ---------- 拿菸盒的手 ----------
BS=.37*HAND;BX=key('收菸_3拿菸盒的手.png');box=[BX[200:760,o:o+(505 if i<2 else 512)] for i,o in enumerate((20,498,980))]
box=[b.copy() for b in box]
for b in box[:2]:b[:,498:]=0
box=[half(b,BS*2) for b in box]   # 2 倍圖,取樣時再縮一半
front=poly((560,505),[(p[0]-20,p[1]-200) for p in [(243,372),(255,374),(262,340),(300,340),(338,347),(341,349),(334,389),(362,395),(367,355),(378,351),(412,356),(436,362),(430,407),(452,395),(505,420),(525,760),(20,760),(20,400)]])
front=half(front,BS*2)
# 盒子和手指(不含前臂):要蓋在衣袖前面
fore=half(poly((560,505),[(x-20,y-200) for x,y in [(215,215),(232,380),(194,614),(225,640),(250,690),(330,760),(525,760),(525,215)]]),BS*2)
def boxlayer(im,bl,lift=0): # bl:盒子左下角的畫面位置
    ox,oy=bl[0]-(198-20)*BS,bl[1]-(612-200)*BS;x0,y0=int(ox),int(oy);h,w=int(560*BS)+2,int(512*BS)+2
    Y,X=np.mgrid[y0:y0+h,x0:x0+w].astype(np.float32);X=(X-ox)*2;Y=(Y-oy)*2
    return (samp(im,X-.5,Y-.5)+samp(im,X+.5,Y-.5)+samp(im,X-.5,Y+.5)+samp(im,X+.5,Y+.5))/4,x0,y0
def slot(bl,u):return bl[0]+(u[0]-198)*BS,bl[1]+(u[1]-612)*BS

# ---------- 蓋在手臂上面的衣服 ----------
b1=lambda L:[(150+x/3,230+y/3) for x,y in L]
sleeveR=poly(BASE.shape,b1([(60,860),(90,872),(130,855),(180,845),(225,843),(280,848),(330,860),(370,880),(398,915),(425,860),(425,600),(40,600),(40,900)]))
torso=poly(BASE.shape,b1([(850,560),(1010,560),(1165,865),(1140,900),(1085,950),(1012,1000),(990,985),(1003,1000),(1035,1030),(1043,1060),(1042,1085),(1078,1125),(1100,1170),(1095,1205),(1110,1230),(1130,1290),(850,1290)]))
stub=poly(BASE.shape,[(150+x/3,340+y/3) for x,y in [(990,660),(1080,612),(1118,735),(1065,760),(1040,790)]])
rail=poly(BASE.shape,[(150+x/3,340+y/3) for x,y in [(0,870),(60,893),(200,900),(400,897),(640,906),(740,930),(820,975),(860,1020),(0,1020)]])

# ---------- 時間表 ----------
def kf(t,K):
    for (a,u),(b,v) in zip(K,K[1:]):
        if t<=b:return np.asarray(u,float)+(np.asarray(v,float)-np.asarray(u,float))*(0 if t<=a else float(ss((t-a)/(b-a))))
    return np.asarray(K[-1][1],float)
def bl_at(pt,u):return (pt[0]-(u[0]-198)*BS,pt[1]-(u[1]-612)*BS)      # 讓盒子上的 u 點落在畫面 pt 時,盒子左下角的位置
tip=hp((481,537),0,0,0);B0=bl_at((tip[0]-2,tip[1]-13),(357,380))           # 一開始菸尾已在盒口裡
top=hp((481,410),9,0,0);B1=bl_at((top[0],top[1]+5),(359,349))              # 放到底時菸頭對準空位
B2=(B0[0]+4,B0[1]-2)
def reach(pt,u=(493,476)):  # 指尖要碰到 pt:先找最接近的手肘角度,剩下的用微幅平移
    th=min(np.arange(-14,14,.1),key=lambda h:np.hypot(*np.subtract(hp(u,h,0,0),pt)));d=np.subtract(pt,hp(u,th,0,0));return (th,d[0],d[1])
A1=reach(np.add(slot(B2,(400,240)),(0,-3)));A2=reach(slot(B2,(362,312)))
if len(sys.argv)>3:print('盒子',B0,B1,'手臂',A1,A2)
BOXK=[(4.6,B0),(6.7,B1),(7.2,B1),(8.3,B2)]
ARMK=[(4.6,(0,0,0)),(6.7,(9,0,0)),(7.1,(9,0,0)),(8.3,A1),(8.75,A1),(9.35,A2)]
def shake(t):
    t-=.5
    if t<0 or t>=4.2:return 0
    i=int(t/1.4);return (2,2,1.6)[i]*(1-cos(2*pi*t/1.4))/2
def blink(t):
    for b in (5.6,11.6,12.0):
        if abs(t-b)<.17:return min(1,(.17-abs(t-b))/.08)
    return 0
mix=lambda a,b,t:a*(1-t)+b*t
def frame(t):
    c=BASE.copy();bl=kf(t,BOXK);th,tx,ty=kf(t,ARMK)
    c[:]=c*(1-stub)+ORI*stub
    k=float(t>=8.95);k2=(t-9.04)/.26
    cigin=t>=6.7
    B=box[0] if k<=0 else mix(box[0],box[1],k) if k<1 else box[1] if k2<=0 else lidbox(float(ss(k2))) if k2<1 else pad(1)
    l,x0,y0=boxlayer(B,bl);over(c,l,x0,y0)
    if k<=0:
        ang=-1.7+th;top=np.array(hp((481,410),th,tx,ty));m=float(ss((t-6.2)/.6))  # 最後半秒對準盒裡的空位,和其他菸一樣高
        if cigin:top=np.array(hp((481,410),*kf(6.7,ARMK)))+bl-kf(6.7,BOXK)
        top=top*(1-m)+np.array(slot(bl,(359,349)))*m;ang=ang*(1-m)+10.6*m if not cigin else 10.6
        
        l2,u0,v0=ciglayer(top,ang,bl);over(c,l2,u0,v0)
        f,*fxy=boxlayer(box[0]*front,bl);over(c,f,*fxy)
    c[:]=c*(1-torso)+BASE*torso
    fw=fore if fore.shape[1]==B.shape[1] else np.pad(fore,((0,0),(0,B.shape[1]-fore.shape[1]),(0,0)),'edge')
    l,x0,y0=boxlayer(B*fw,bl);over(c,l,x0,y0)
    if k<=0:over(c,l2,u0,v0);f,*fxy=boxlayer(box[0]*front*fore,bl);over(c,f,*fxy)
    g=float(ss((t-6.8)/.1));g2=float(ss((t-7.62)/.08))
    k=0 if g<=0 else 1 if g2<=0 else 2
    if 0<g<1:l=mix(armlayer(0,th,tx,ty)[0],armlayer(1,th,tx,ty)[0],g)
    elif 0<g2<1:l=mix(armlayer(1,th,tx,ty)[0],armlayer(2,th,tx,ty)[0],g2)
    else:l=armlayer(k,th,tx,ty)[0]
    over(c,l,190,330)
    m=np.maximum(sleeveR,rail);c[:]=c*(1-m)+BASE*m
    h=head(shake(t),blink(t));over(c,h,HX,HY) if HY>=0 else over(c,h[-HY:],HX,0)
    # 呼吸:肩膀、胸口輕輕起伏,腰和背景不動
    A=2.6*(1-cos(2*pi*t/4))/2
    if A>.01:
        R=c[:700,:760];Y,X=np.mgrid[0:700,0:760].astype(np.float32)
        w=ss((X-120)/110)*ss((660-X)/110)*ss((640-Y)/230);R4=np.dstack([R,np.ones(R.shape[:2],np.float32)])
        s=samp(np.pad(R4,((4,4),(0,1),(0,0)),'edge'),X,Y+4+A*w);c[:700,:760]=s[...,:3]
    return c
# 盒蓋由半關到關好:上面、正面、側面三片各自變形,不用疊影
def homo(P,Q):
    A=[];b=[]
    for (x,y),(u,v) in zip(Q,P):A+=[[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]];b+=[u,v]
    return np.append(np.linalg.solve(np.array(A,float),np.array(b,float)),1).reshape(3,3)
HL=dict(a=(757,267),b=(947,300),c=(915,357),d=(720,319),e=(930,393))                 # 半關:後左、後右、前右、前左、側面下
CL=dict(a=(1245,300),b=(1426,332),c=(1404,344),d=(1214,312),e=(1390,422),f=(1200,385),g=(1412,405))
def lidbox(t):
    f=lambda p,o:np.array([(p[0]-o)*2*BS,(p[1]-200)*2*BS])
    H={k:f(v,498) for k,v in HL.items()};C={k:f(v,980) for k,v in CL.items()}
    closed=pad(1);h,w=closed.shape[:2];out=closed.copy();Y,X=np.mgrid[0:h,0:w].astype(np.float32)
    # 底:半關那張去掉盒蓋
    out=pad(0).copy();M=half(poly((560,505),[(p[0]-498,p[1]-200) for p in [(700,250),(960,250),(950,310),(931,402),(915,362),(728,326),(728,358),(716,358),(712,320)]]),BS*2);M=np.pad(M,((0,0),(0,w-M.shape[1]),(0,0)));out*=1-M
    g=lambda p,q:p*(1-t)+q*t
    a,b,c,d=(g(H[k],C[k]) for k in 'abcd')
    e2=g(H['c'],C['e']);f2=g(H['d'],C['f']);g2=g(f((938,370),498),C['g'])
    for S,T in (((C['b'],C['c'],C['e'],C['g']),(b,c,e2,g2)),((C['a'],C['b'],C['c'],C['d']),(a,b,c,d)),((C['d'],C['c'],C['e'],C['f']),(d,c,e2,f2))):
        z=[T[0]+(0,0),T[1],T[2],T[3]]
        if min(np.linalg.norm(z[1]-z[2]),np.linalg.norm(z[0]-z[3]))<1.2:continue
        K=homo(S,z);q=K[2,0]*X+K[2,1]*Y+K[2,2];L=samp(closed,(K[0,0]*X+K[0,1]*Y+K[0,2])/q,(K[1,0]*X+K[1,1]*Y+K[1,2])/q)
        cen=sum(z)/4;zz=[cen+(v-cen)*(1+1.2/max(np.linalg.norm(v-cen),1)) for v in z];m=poly((h,w),[tuple(v) for v in zz]);out=out*(1-m*L[...,3:])+L*m
    return out
def pad(t):
    a,b=box[1],box[2];w=max(a.shape[1],b.shape[1]);P=lambda q:np.pad(q,((0,0),(0,w-q.shape[1]),(0,0)));return mix(P(a),P(b),t) if t<1 else b
def save(t,f):Image.fromarray((np.clip(frame(t),0,1)*255+.5).astype('uint8')).save(f,quality=96)
if len(sys.argv)>3:
    for t in sys.argv[3:]:save(float(t),OUT+f'f{float(t):05.2f}.png')
else:
    for i in range(FPS*DUR):save(i/FPS,OUT+f'frames/{i:04d}.jpg')
