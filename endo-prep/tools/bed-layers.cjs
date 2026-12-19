// 麻醉過程的圖層:空背景 + 去背的阿伯。呼吸、監視器波形、嗶聲都在 index.html 裡即時畫(搜尋「麻醉過程的動畫」)
// 用法:node bed-layers.cjs <素材資料夾(阿伯做檢查、檢查_1空背景、檢查_2阿伯)>
// 輸出:img/bed-bg.jpg、img/bed-abo.webp、img/bed.jpg(動畫載入前先顯示的靜態圖)
const fs=require('fs'),os=require('os'),path=require('path'),http=require('http'),{spawn}=require('child_process');
const D=process.argv[2],IMG=path.join(__dirname,'../img/'),SRC={'/0':'阿伯做檢查.png','/1':'檢查_1空背景.png','/2':'檢查_2阿伯.png'};
function page(){(async()=>{
 const W=1440,H=810,cv=()=>{const c=document.createElement('canvas');c.width=W;c.height=H;const g=c.getContext('2d',{willReadFrequently:true});g.imageSmoothingQuality='high';return [c,g]};
 const load=s=>new Promise((r,j)=>{const i=new Image();i.onload=()=>r(i);i.onerror=j;i.src=s});const [orig,bg,abo]=await Promise.all(['/0','/1','/2'].map(load));
 const [b,bc]=cv(),[a,ac]=cv();bc.drawImage(bg,0,0,W,H);ac.drawImage(abo,0,0,W,H);
 const B=bc.getImageData(0,0,W,H).data,im=ac.getImageData(0,0,W,H),d=im.data;
 for(let y=0;y<H;y++)for(let x=0;x<W;x++){const k=(y*W+x)*4,m=Math.min(d[k],d[k+2])-d[k+1];let al=1-Math.min(1,Math.max(0,(m-24)/190));
  if(al<1&&al>0){d[k]=Math.max(0,(d[k]-(1-al)*255)/al);d[k+1]=Math.min(255,d[k+1]/al);d[k+2]=Math.max(0,(d[k+2]-(1-al)*255)/al);const g=d[k+1];d[k]=Math.min(d[k],g+60);d[k+2]=Math.min(d[k+2],g)}
  // 前側床欄在阿伯前面:床欄(不是綠色)的地方把阿伯挖掉
  if(y>660&&y<722&&x>238&&x<1145){const green=B[k+1]-B[k];al*=Math.min(1,Math.max(0,(green-8)/30))}
  d[k+3]=al*255}
 ac.putImageData(im,0,0);
 // 阿伯在床墊和枕頭上的影子;氧氣管從耳後接到枕頭旁
 const [s,sc]=cv();sc.filter='blur(7px)';sc.drawImage(a,2,9);sc.filter='none';sc.globalCompositeOperation='source-in';sc.fillStyle='#06382a';sc.fillRect(0,0,W,H);
 const S=sc.getImageData(0,0,W,H),sd=S.data;for(let y=0;y<H;y++)for(let x=0;x<W;x++){const k=(y*W+x)*4;const bed=y>445&&y<722&&B[k+1]-B[k]>85&&(y>583||x>1032);sd[k+3]*=bed?.5:0}
 sc.putImageData(S,0,0);bc.drawImage(s,0,0);
 bc.lineCap='round';for(const [c,w] of [['#5f9f8c',6.5],['#a9dccb',4.2]]){bc.strokeStyle=c;bc.lineWidth=w;bc.beginPath();bc.moveTo(1176,494);bc.bezierCurveTo(1168,512,1128,508,1120,540);bc.bezierCurveTo(1116,562,1122,572,1112,584);bc.stroke()}
 const [f,fc]=cv();fc.drawImage(b,0,0);fc.drawImage(a,0,0);fc.drawImage(orig,1292/1672*orig.width,112/941*orig.height,220/1672*orig.width,172/941*orig.height,1292*W/1672,112*H/941,220*W/1672,172*H/941);
 const save=(c,n,t,q)=>new Promise(r=>c.toBlob(async x=>{await fetch('/save/'+n,{method:'POST',body:x});r()},t,q));
 await save(b,'bed-bg.jpg','image/jpeg',.86);await save(a,'bed-abo.webp','image/webp',.9);await save(f,'bed.jpg','image/jpeg',.86);await fetch('/done',{method:'POST'})
})().catch(e=>fetch('/e',{method:'POST',body:String(e.stack||e)}))}
const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'bed-'));let ch;
const end=c=>{ch.kill();srv.close();process.exitCode=c;setTimeout(()=>process.exit(),300)};
const srv=http.createServer((q,r)=>{if(SRC[q.url])return r.end(fs.readFileSync(path.join(D,SRC[q.url])));
 if(q.method==='POST'){const p=[];q.on('data',x=>p.push(x)).on('end',()=>{r.end();const b=Buffer.concat(p);if(q.url.startsWith('/save/')){fs.writeFileSync(IMG+path.basename(q.url),b);console.log(path.basename(q.url),b.length)}else if(q.url==='/done')end(0);else{console.error(b.toString());end(1)}});return}
 r.setHeader('content-type','text/html');r.end(`<script>(${page})()</script>`)}).listen(0,'127.0.0.1',()=>{ch=spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',['--headless=new','--user-data-dir='+tmp,'--no-first-run',`http://127.0.0.1:${srv.address().port}/`],{stdio:'ignore'})});
