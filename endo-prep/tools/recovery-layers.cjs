// 恢復關的圖層:空背景 + 去背的護理師、阿伯、護理師前手。呼吸、拍手、監視器波形、嗶聲都在 index.html 裡即時畫(搜尋「會動的場景」)
// 用法:node recovery-layers.cjs <素材資料夾(恢復室、恢復_1空背景、恢復_2阿伯、恢復_3護理師、恢復_4手臂)>
// 輸出:img/rec-bg.jpg、rec-nurse.webp、rec-abo.webp、rec-arm.webp、recovery.jpg(動畫載入前先顯示的靜態圖)
const fs=require('fs'),os=require('os'),path=require('path'),http=require('http'),{spawn}=require('child_process');
const D=process.argv[2],IMG=path.join(__dirname,'../img/'),one=fs.existsSync(path.join(D,'恢復_1空背景.png'))?'恢復_1空背景.png':'恢復_1空背景png';
const SRC={'/0':'恢復室.png','/1':one,'/2':'恢復_2阿伯.png','/3':'恢復_3護理師.png','/4':'恢復_4手臂.png'};
function page(){(async()=>{
 const W=1440,H=810,K=1440/1672,cv=()=>{const c=document.createElement('canvas');c.width=W;c.height=H;const g=c.getContext('2d',{willReadFrequently:true});g.imageSmoothingQuality='high';return [c,g]};
 const load=s=>new Promise((r,j)=>{const i=new Image();i.onload=()=>r(i);i.onerror=j;i.src=s});const [orig,bg,abo,nurse,arm]=await Promise.all(['/0','/1','/2','/3','/4'].map(load));
 const key=img=>{const [a,ac]=cv();ac.drawImage(img,0,0,W,H);const im=ac.getImageData(0,0,W,H),d=im.data;
  for(let k=0;k<d.length;k+=4){const m=Math.min(d[k],d[k+2])-d[k+1];let al=1-Math.min(1,Math.max(0,(m-24)/190));
   if(al<1&&al>0){d[k]=Math.max(0,(d[k]-(1-al)*255)/al);d[k+1]=Math.min(255,d[k+1]/al);d[k+2]=Math.max(0,(d[k+2]-(1-al)*255)/al);const g=d[k+1];d[k]=Math.min(d[k],g+60);d[k+2]=Math.min(d[k+2],g)}
   if(m>0)d[k+2]=Math.min(d[k+2],d[k+1]*.9); // 去掉殘留的洋紅邊
   d[k+3]=Math.min(1,Math.max(0,(al-.35)/.5))*255}
  ac.putImageData(im,0,0);return [a,ac]};
 const poly=(g,p)=>{g.beginPath();p.forEach(([x,y],i)=>i?g.lineTo(x*K,y*K):g.moveTo(x*K,y*K));g.closePath()};
 const [b,bc]=cv();bc.drawImage(bg,0,0,W,H);
 // 枕頭右角、靠鏡頭側的床欄用原圖(空背景的床欄會壓到阿伯的手)
 bc.save();poly(bc,[[1042,275],[1086,275],[1086,640],[1000,700],[905,745],[900,835],[700,835],[700,700],[960,560],[1012,520],[1008,445],[1024,425],[1042,425]]);bc.clip();bc.drawImage(orig,0,0,W,H);bc.restore();
 // 遠側床欄:護理師與阿伯之間的那段改成布簾(照原圖),布簾的直條往下延伸
 {const im=bc.getImageData(0,0,W,H),d=im.data,y0=Math.round(500*K);for(let x=Math.round(724*K);x<866*K;x++)for(let y=y0;y<640*K;y++){const k=(y*W+x)*4;if(d[k+1]-d[k]>60)continue;const t=(y-y0)%100,s=((y0-1-t)*W+x)*4;d[k]=d[s];d[k+1]=d[s+1];d[k+2]=d[s+2]}bc.putImageData(im,0,0)}
 const [n]=key(nurse),[a]=key(abo),[m0]=key(arm);
 // 手臂:上端往袖子裡延長,再沿袖口前緣裁掉,看起來是從袖子裡伸出來
 const [m,mc]=cv();const cut=Math.round(480*K);mc.drawImage(m0,0,cut,W,H-cut,0,cut,W,H-cut);for(let i=1;i<40;i++)mc.drawImage(m0,0,cut,W,1,i*.36,cut-i,W,1);
 mc.globalCompositeOperation='destination-out';poly(mc,[[600,400],[720,400],[720,480],[686,476],[680,467],[668,458],[650,451],[634,449],[600,449]]);mc.fill();mc.globalCompositeOperation='source-over';
 // 手縮小:以手腕 (cx,cy) 為中心往內收,只作用在手的方向 (dx,dy);hand 是手的長度,reach 以外不變(像素為 1440 寬)
 const shrink=(c,{cx,cy,dx,dy,k,hand,reach})=>{const g=c.getContext('2d'),A=g.getImageData(0,0,W,H).data,o=g.getImageData(0,0,W,H),r1=hand*k;
  for(let y=Math.floor(cy-reach);y<cy+reach;y++)for(let x=Math.floor(cx-reach);x<cx+reach;x++){const u=x-cx,v=y-cy,r=Math.hypot(u,v);if(r>=reach||r<.5)continue;
   let w=Math.min(1,Math.max(0,((u*dx+v*dy)/r+.15)/.6));w=w*w*(3-2*w);const q=r<r1?r/k:hand+(r-r1)*(reach-hand)/(reach-r1),f=1+(q/r-1)*w,X=cx+u*f,Y=cy+v*f,x0=Math.floor(X),y0=Math.floor(Y),a=X-x0,b=Y-y0,P=[0,0,0,0];
   for(const [i,j,t] of [[0,0,(1-a)*(1-b)],[1,0,a*(1-b)],[0,1,(1-a)*b],[1,1,a*b]]){const n=((y0+j)*W+x0+i)*4,z=A[n+3]*t;P[3]+=z;for(let h=0;h<3;h++)P[h]+=A[n+h]*z}
   const n=(y*W+x)*4;for(let h=0;h<3;h++)o.data[n+h]=P[3]?P[h]/P[3]:0;o.data[n+3]=P[3]}
  g.putImageData(o,0,0)};
 shrink(a,{cx:648,cy:487,dx:-.84,dy:.54,k:.7,hand:78,reach:125});
 shrink(m,{cx:607,cy:488,dx:1,dy:0,k:.82,hand:60,reach:90});
 // 影子:阿伯落在枕頭、床墊上
 const [s,sc]=cv(),B=bc.getImageData(0,0,W,H).data;sc.filter='blur(6px)';sc.drawImage(a,3,7);sc.filter='none';sc.globalCompositeOperation='source-in';sc.fillStyle='#06382a';sc.fillRect(0,0,W,H);
 const S=sc.getImageData(0,0,W,H);for(let k=0;k<S.data.length;k+=4)S.data[k+3]*=B[k+1]-B[k]>85?.5:0;sc.putImageData(S,0,0);bc.drawImage(s,0,0);
 const [f,fc]=cv();for(const x of [b,n,a,m])fc.drawImage(x,0,0);fc.drawImage(orig,964,156,114,94,964*K,156*K,114*K,94*K);
 const save=(c,n,t,q)=>new Promise(r=>c.toBlob(async x=>{await fetch('/save/'+n,{method:'POST',body:x});r()},t,q));
 await save(b,'rec-bg.jpg','image/jpeg',.84);await save(n,'rec-nurse.webp','image/webp',.9);await save(a,'rec-abo.webp','image/webp',.9);await save(m,'rec-arm.webp','image/webp',.92);await save(f,'recovery.jpg','image/jpeg',.84);await fetch('/done',{method:'POST'})
})().catch(e=>fetch('/e',{method:'POST',body:String(e.stack||e)}))}
const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'bed-'));let ch;
const end=c=>{ch.kill();srv.close();process.exitCode=c;setTimeout(()=>process.exit(),300)};
const srv=http.createServer((q,r)=>{if(SRC[q.url])return r.end(fs.readFileSync(path.join(D,SRC[q.url])));
 if(q.method==='POST'){const p=[];q.on('data',x=>p.push(x)).on('end',()=>{r.end();const b=Buffer.concat(p);if(q.url.startsWith('/save/')){fs.writeFileSync(IMG+path.basename(q.url),b);console.log(path.basename(q.url),b.length)}else if(q.url==='/done')end(0);else{console.error(b.toString());end(1)}});return}
 r.setHeader('content-type','text/html');r.end(`<script>(${page})()</script>`)}).listen(0,'127.0.0.1',()=>{ch=spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',['--headless=new','--user-data-dir='+tmp,'--no-first-run',`http://127.0.0.1:${srv.address().port}/`],{stdio:'ignore'})});
