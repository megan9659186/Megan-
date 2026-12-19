// 麻醉過程的鼻導管:把 Megan 的鼻導管圖去背,另存特寫(img/cannula.webp),並放到病床枕頭上(img/bed.jpg)
// 用法:node cannula.cjs <氧氣鼻導管.png>   底圖是還沒放鼻導管的 tools/bed-base.jpg
// 注意:img/bed.jpg 已換成 Megan 的「阿伯做檢查」圖(阿伯戴著鼻導管),重跑這支會把它蓋掉;現在只剩 cannula.webp 在用
const fs=require('fs'),os=require('os'),path=require('path'),http=require('http'),{spawn}=require('child_process');
const IN=process.argv[2],IMG=path.join(__dirname,'../img/'),BASE=path.join(__dirname,'bed-base.jpg');
// 四個角在病床圖上的位置(左上、右上、右下、左下)
const Q=[[1034,503],[1152,499],[1196,578],[1032,598]];
function page(Q){(async()=>{
 const load=async u=>{const i=new Image();i.src=u;await i.decode();return i},cv=(w,h)=>{const c=document.createElement('canvas');c.width=w;c.height=h;return c};
 const im=await load('/i'),w=im.width,h=im.height,c=cv(w,h),g=c.getContext('2d');g.drawImage(im,0,0);const D=g.getImageData(0,0,w,h),d=D.data;
 // 米色紙底與陰影:偏紅且藍色不低;深黃夾子藍色很低,不會被當成底
 const isbg=i=>{const r=d[i*4],G=d[i*4+1],b=d[i*4+2];return r-G>9&&b/r>.42||r<150&&r-G>4},bg=new Uint8Array(w*h),q=[];
 const put=i=>{if(!bg[i]&&isbg(i)){bg[i]=1;q.push(i)}};
 for(let x=0;x<w;x++){put(x);put((h-1)*w+x)}for(let y=0;y<h;y++){put(y*w);put(y*w+w-1)}
 for(const [x,y] of [[480,220],[155,205],[608,625],[600,400],[600,860]])for(let a=-4;a<5;a++)for(let b=-4;b<5;b++)put((y+b)*w+x+a);
 while(q.length){const i=q.pop(),x=i%w;if(x)put(i-1);if(x<w-1)put(i+1);if(i>=w)put(i-w);if(i<w*(h-1))put(i+w)}
 // 只留最大的一塊
 const id=new Int32Array(w*h);let n=0,best=0,bs=0;for(let i=0;i<w*h;i++)if(!id[i]&&!bg[i]){n++;let z=0;const t=[i];id[i]=n;while(t.length){const j=t.pop();z++;for(const k of [j-1,j+1,j-w,j+w])if(k>=0&&k<w*h&&!id[k]&&!bg[k]){id[k]=n;t.push(k)}}if(z>bs){bs=z;best=n}}
 // 往內收 1px、邊緣柔化
 const on=i=>id[i]===best?1:0,A=new Float32Array(w*h);for(let y=2;y<h-2;y++)for(let x=2;x<w-2;x++){const i=y*w+x;if(!on(i))continue;let s=0;for(let b=-2;b<3;b++)for(let a=-2;a<3;a++)s+=on(i+b*w+a);A[i]=Math.max(0,Math.min(1,(s/25-.5)/.4))}
 let x0=w,x1=0,y0=h,y1=0;for(let i=0;i<w*h;i++){d[i*4+3]=A[i]*255;if(A[i]>.5){const x=i%w,y=i/w|0;x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y)}}
 g.putImageData(D,0,0);const W=x1-x0+1,H=y1-y0+1,cut=cv(W,H);cut.getContext('2d').drawImage(c,-x0,-y0);
 const save=(c,n,t,k)=>new Promise(r=>c.toBlob(r,t,k)).then(b=>fetch('/o/'+n,{method:'POST',body:b}));
 const s=cv(640,Math.round(640*H/W)),sg=s.getContext('2d');sg.imageSmoothingQuality='high';sg.drawImage(cut,0,0,s.width,s.height);await save(s,'cannula.webp','image/webp',.88);
 // 透視變形(逐點反推 + 4x 超取樣)
 const bed=await load('/b'),o=cv(bed.width,bed.height),og=o.getContext('2d');og.drawImage(bed,0,0);
 const [p0,p1,p2,p3]=Q,dx1=p1[0]-p2[0],dx2=p3[0]-p2[0],dx3=p0[0]-p1[0]+p2[0]-p3[0],dy1=p1[1]-p2[1],dy2=p3[1]-p2[1],dy3=p0[1]-p1[1]+p2[1]-p3[1],den=dx1*dy2-dx2*dy1,g_=(dx3*dy2-dx2*dy3)/den,h_=(dx1*dy3-dx3*dy1)/den;
 const a=p1[0]-p0[0]+g_*p1[0],b=p3[0]-p0[0]+h_*p3[0],e=p0[0],f=p1[1]-p0[1]+g_*p1[1],k=p3[1]-p0[1]+h_*p3[1],l=p0[1];
 const src=cut.getContext('2d').getImageData(0,0,W,H).data,X0=Math.min(...Q.map(p=>p[0]))-2,X1=Math.max(...Q.map(p=>p[0]))+2,Y0=Math.min(...Q.map(p=>p[1]))-2,Y1=Math.max(...Q.map(p=>p[1]))+2,L=cv(X1-X0,Y1-Y0),lg=L.getContext('2d'),O=lg.createImageData(L.width,L.height),N=10;
 for(let y=0;y<L.height;y++)for(let x=0;x<L.width;x++){let R=0,G=0,B=0,T=0;for(let j=0;j<N;j++)for(let i=0;i<N;i++){const px=X0+x+(i+.5)/N,py=Y0+y+(j+.5)/N,m1=a-g_*px,m2=b-h_*px,m3=px-e,m4=f-g_*py,m5=k-h_*py,m6=py-l,dt=m1*m5-m2*m4,u=(m3*m5-m2*m6)/dt,v=(m1*m6-m3*m4)/dt;if(u<0||v<0||u>=1||v>=1)continue;const t=((v*H|0)*W+(u*W|0))*4,al=src[t+3]/255;R+=src[t]*al;G+=src[t+1]*al;B+=src[t+2]*al;T+=al}
  const t=(y*L.width+x)*4;if(T){O.data[t]=R/T*.95;O.data[t+1]=G/T*.92;O.data[t+2]=B/T*.88;O.data[t+3]=T/N/N*255}}
 lg.putImageData(O,0,0);
 og.shadowColor='rgba(20,45,30,.6)';og.shadowBlur=4;og.shadowOffsetX=1;og.shadowOffsetY=3;og.drawImage(L,X0,Y0);
 await save(o,'bed.jpg','image/jpeg',.88);await fetch('/done',{method:'POST'})})().catch(e=>fetch('/e',{method:'POST',body:String(e.stack)}))}
const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'can-'));let ch;const srv=http.createServer((q,s)=>{if(q.method==='GET'){const f={'/i':IN,'/b':BASE}[q.url];if(f)return fs.createReadStream(f).pipe(s);s.setHeader('content-type','text/html');return s.end(q.url==='/'?`<meta charset=utf-8><script>(${page})(${JSON.stringify(Q)})</script>`:'')}
 const a=[];q.on('data',c=>a.push(c)).on('end',()=>{s.end();const b=Buffer.concat(a);if(q.url.startsWith('/o/')){fs.writeFileSync(IMG+path.basename(q.url),b);return console.log(q.url,b.length)}if(q.url==='/e')console.error(b.toString());ch.kill();srv.close()})}).listen(0,'127.0.0.1',()=>{ch=spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',['--headless=new','--no-first-run','--disable-background-networking','--user-data-dir='+tmp,`http://127.0.0.1:${srv.address().port}/`],{stdio:'ignore'})});
