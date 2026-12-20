# 回家後關:阿伯坐車看窗外的圖層。移動、晃動、呼吸、眨眼都在 index.html 的 LIVE.car 即時畫
# 用法:python3 car-layers.py <素材資料夾(坐車_1車內…坐車_5近景)>  需要 numpy、Pillow
# 輸出:img/car-in.webp(車內,窗戶透明)、car-abo.webp(阿伯上半身)、car-eye.webp(閉眼)、car-far.webp(天空遠山)、car-hills.webp(近山)、car-town.webp(房子)、car-near.webp(近景)
import sys,os,numpy as np
from PIL import Image,ImageDraw,ImageFilter
D=sys.argv[1]+'/';OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../img/');K=1440/1672
def key(f):                 # 去桃紅底 → 預乘 RGBA
    a=np.asarray(Image.open(D+f).convert('RGB')).astype(np.float32);r,g,b=a[...,0],a[...,1],a[...,2];ex=np.minimum(r,b)-g
    al=1-np.clip((ex-45)/170,0,1);al[al<.08]=0;c=np.clip((a-(1-al[...,None])*np.array([250,0,250],np.float32))/np.maximum(al,.05)[...,None],0,255)
    m=(al<.999)|(ex>45);lim=c[...,1]*1.02+6                        # 邊緣去桃紅
    for i in (0,2):c[...,i]=np.where(m&(c[...,2]>lim),np.minimum(c[...,i],lim if i==2 else np.maximum(lim*1.35,0)),c[...,i])
    near=np.asarray(Image.fromarray(((al<.5)*255).astype('uint8')).filter(ImageFilter.MaxFilter(13)))>0                # 窗邊 6 像素內的淡紫邊
    p=near&(np.minimum(c[...,0],c[...,2])-c[...,1]>3);c[...,2]=np.where(p,c[...,1]*.95,c[...,2]);c[...,0]=np.where(p,np.minimum(c[...,0],c[...,1]*1.3),c[...,0])
    return np.dstack([c*al[...,None],al*255])
def size(p,w,h):return np.dstack([np.asarray(Image.fromarray(p[...,i].astype(np.float32)).resize((w,h),Image.LANCZOS)) for i in range(p.shape[2])])
def save(p,n,q=86):         # 預乘 → 一般
    a=np.clip(p[...,3:],0,255);c=np.where(a>0,p[...,:3]*255/np.maximum(a,1),0);im=Image.fromarray(np.clip(np.dstack([c,a])+.5,0,255).astype('uint8'));im.save(OUT+n,quality=q,method=6,alpha_quality=95);print(n,im.size,os.path.getsize(OUT+n)//1024,'KB')
car=key('坐車_1車內.png')
G=[(26,246),(140,182),(84,160),(200,132),(252,121),(188,91),(345,95),(382,40),(434,95),(444,122),(482,123),(470,172),(540,200),(600,250),(630,268),(642,320),(652,340),(664,328),(684,326),(700,340),(710,365),(716,418),(760,473),(727,505),(739,555),(740,610),(764,680),(733,720),(620,729),(588,772),(569,842),(647,886),(707,953),(767,998),(806,1053),(832,1057),(870,1130),(962,1240),(1014,1325),(1082,1355),(1192,1460),(1272,1560),(1303,1690),(1287,1748),(1160,1775),(900,1812),(600,1700),(420,1606),(140,1572),(22,1521),(58,1290),(47,1170),(108,1000),(170,888),(236,872),(230,835),(280,748),(306,756),(330,692),(305,692),(292,652),(232,642),(200,602),(174,536),(117,557),(104,495),(48,453),(84,400),(28,351),(62,320)]
m=Image.new('L',(1672*2,941*2));ImageDraw.Draw(m).polygon([(x+320,y+40) for x,y in G],fill=255);M=np.asarray(m.resize((1672,941),Image.BOX)).astype(np.float32)/255
abo=car*M[...,None]
# 車內底圖:阿伯輪廓往內 14 像素用旁邊的顏色(或透明窗戶)補,動的時候不會露出原本的邊
base=car.copy();known=M<.02
for _ in range(14):
    s=np.zeros_like(base);n=np.zeros(M.shape,np.float32)
    for dy,dx in ((0,1),(0,-1),(1,0),(-1,0)):
        k=np.roll(known,(dy,dx),(0,1));s+=np.roll(base,(dy,dx),(0,1))*k[...,None];n+=k
    new=(~known)&(n>0);base[new]=s[new]/n[new][:,None];known|=new
save(size(base,1440,810),'car-in.webp');save(size(abo,1440,810),'car-abo.webp')
# 閉眼:只取鏡片裡面那一小塊,縮回原比例(5.65 倍、左上角 334,115)
e=np.asarray(Image.open(D+'坐車_2車內閉眼.png').convert('RGB')).astype(np.float32);q=size(e,round(1448/5.65),round(1086/5.65));mm=Image.new('L',(q.shape[1]*4,q.shape[0]*4))
ImageDraw.Draw(mm).polygon([(x/5.65*4,y/5.65*4) for x,y in [(632,495),(700,470),(826,460),(850,560),(850,640),(800,690),(690,680),(645,600)]],fill=255);mm=np.asarray(mm.filter(ImageFilter.GaussianBlur(5)).resize((q.shape[1],q.shape[0]),Image.BOX)).astype(np.float32)/255
full=np.zeros((941,1672,4),np.float32);o=car[115:115+q.shape[0],334:334+q.shape[1],:3]
w=(mm>.02)&(mm<.6);q=q+(o[w].mean(0)-q[w].mean(0))               # 膚色對齊
full[115:115+q.shape[0],334:334+q.shape[1]]=np.dstack([q*mm[...,None],mm*255]);save(size(full,1440,810)[150:230,360:440],'car-eye.webp',92)
# 遠山:天空和藍山一層、綠山一層
f=np.asarray(Image.open(D+'坐車_3遠山.png').convert('RGB')).astype(np.float32);H=1024;edge=[]
sm=np.asarray(Image.fromarray(f.astype('uint8')).filter(ImageFilter.GaussianBlur(3))).astype(np.float32)
for x in range(1536):
    c=sm[520:640,x];i=np.where(c[:,1]-c[:,2]>14)[0];edge.append(520+(i[0] if len(i) else 60))
edge=np.array(edge,float);edge=np.array([np.median(edge[max(0,i-6):i+7]) for i in range(1536)])
al=np.clip(np.arange(H)[:,None]-edge[None]+.5,0,1).astype(np.float32);haze=np.array([243,214,166],np.float32)
far=f*.84+haze*.16;e2=edge.astype(int)                              # 遠的帶一點霧,比較有距離感
hills=np.dstack([(f*.94+haze*.06)*al[...,None],al*255])
low=np.array([far[e2[x]-34:e2[x]-8,x].mean(0) for x in range(1536)]);low=np.array([low[max(0,i-60):i+61].mean(0) for i in range(1536)])  # 藍山往下延伸,交界不留直紋
for x in range(1536):
    k=np.clip((np.arange(H)-(e2[x]-26))/18,0,1)[:,None];far[:,x]=far[:,x]*(1-k)+low[x]*k
save(size(np.dstack([far,np.full((H,1536),255,np.float32)]),1152,768)[175:450],'car-far.webp');save(size(hills,1152,768)[385:700],'car-hills.webp')
def blur(p,n):              # 水平動態模糊(頭尾相接)
    return sum(np.roll(p,i-n//2,1) for i in range(n))/n
t=key('坐車_4房子.png');c=t[...,:3]/np.maximum(t[...,3:]/255,.02);px=np.clip((np.minimum(c[...,0],c[...,2])-c[...,1]-8)/22,0,1)*(c[...,2]>c[...,1]+8);t*=(1-px)[...,None]  # 頂樓小洞、樹縫殘留的紫色
t=size(t,1152,768);save(blur(t,3)[280:548],'car-town.webp')
n=size(key('坐車_5近景.png'),952,635);n=blur(n,9)[130:551]
yy,xx=np.mgrid[:421,:952];B=((xx>=417)&(yy>=290))|(xx>=442);w=np.zeros((421,982,4),np.float32);w[:,:952]+=n*~B[...,None];w[:,30:]+=n*B[...,None]  # 樹和樹叢靠太近,拉開 30 像素
save(w,'car-near.webp')
