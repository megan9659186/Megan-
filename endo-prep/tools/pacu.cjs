// 恢復室護理師:從 Megan 的三視圖(白底)取最左邊的正面,去白背景後存成 webp
// 用法:node pacu.cjs <恢復室護理師.png> <輸出 webp>
const fs=require('fs'),os=require('os'),path=require('path'),http=require('http'),{spawn}=require('child_process');const [,,IN,OUT]=process.argv;
function page(){(async()=>{const im=new Image();im.src='/i';await im.decode();const w=Math.round(im.width/3),h=im.height,c=document.createElement('canvas');c.width=w;c.height=h;const g=c.getContext('2d');g.fillStyle='#fff';g.fillRect(0,0,w,h);g.drawImage(im,0,0);
 const D=g.getImageData(0,0,w,h),d=D.data,bg=new Uint8Array(w*h),q=[];const mn=i=>Math.min(d[i*4],d[i*4+1],d[i*4+2]);
 const put=i=>{if(!bg[i]&&mn(i)>236){bg[i]=1;q.push(i)}};for(let x=0;x<w;x++){put(x);put((h-1)*w+x)}for(let y=0;y<h;y++){put(y*w);put(y*w+w-1)}
 while(q.length){const i=q.pop(),x=i%w;if(x)put(i-1);if(x<w-1)put(i+1);if(i>=w)put(i-w);if(i<w*(h-1))put(i+w)}
 // 手臂和身體之間被線條圍住的白色也去掉(從肩膀以下找,不碰臉;鞋底白邊在最下面,保留)
 const G=215,seen=new Uint8Array(w*h);for(let i=w*(h*.25|0);i<w*h*.92;i++)if(!bg[i]&&!seen[i]&&mn(i)>G){const t=[i],all=[];seen[i]=1;while(t.length){const j=t.pop();all.push(j);for(const k of [j-1,j+1,j-w,j+w])if(k>=0&&k<w*h&&!bg[k]&&!seen[k]&&mn(k)>G){seen[k]=1;t.push(k)}}if(all.length>5)for(const j of all)bg[j]=1}
 // 邊緣 2px 內:依附近最深的線條色算透明度,並把混進來的白色扣掉
 const s=d.slice(),near=(i,r,f)=>{const x=i%w,y=i/w|0;for(let b=-r;b<=r;b++)for(let a=-r;a<=r;a++){const X=x+a,Y=y+b;if(X>=0&&Y>=0&&X<w&&Y<h)f(Y*w+X)}};
 let x0=w,x1=0,y0=h,y1=0;for(let i=0;i<w*h;i++){if(bg[i]){d[i*4+3]=0;continue}let e=0;near(i,1,j=>{e|=bg[j]});
  if(e){let k=i,m=255;near(i,2,j=>{const v=Math.min(s[j*4],s[j*4+1],s[j*4+2]);if(v<m){m=v;k=j}});const a=Math.min(1,(255-Math.min(s[i*4],s[i*4+1],s[i*4+2]))/(255-m));for(let t=0;t<3;t++)d[i*4+t]=s[k*4+t];d[i*4+3]=a*255}
  if(d[i*4+3]>120){const x=i%w,y=i/w|0;x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y)}}
 // 只留最大的一塊,清掉背景雜點
 const id=new Int32Array(w*h);let n=0,best=0,bs=0;for(let i=0;i<w*h;i++)if(!id[i]&&d[i*4+3]>0){n++;let z=0;const t=[i];id[i]=n;while(t.length){const j=t.pop();z++;near(j,1,k=>{if(!id[k]&&d[k*4+3]>0){id[k]=n;t.push(k)}})}if(z>bs){bs=z;best=n}}
 x0=w;x1=0;y0=h;y1=0;for(let i=0;i<w*h;i++){if(id[i]!==best)d[i*4+3]=0;else{const x=i%w,y=i/w|0;x0=Math.min(x0,x);x1=Math.max(x1,x);y0=Math.min(y0,y);y1=Math.max(y1,y)}}
 g.putImageData(D,0,0);const o=document.createElement('canvas');o.width=x1-x0+1;o.height=y1-y0+1;o.getContext('2d').drawImage(c,-x0,-y0);
 const b=await new Promise(r=>o.toBlob(r,'image/webp',.92));await fetch('/o?'+o.width+'x'+o.height,{method:'POST',body:b})})().catch(e=>fetch('/e',{method:'POST',body:String(e.stack)}))}
const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'pacu-'));let ch;const srv=http.createServer((q,s)=>{if(q.method==='GET'){if(q.url==='/i')return fs.createReadStream(IN).pipe(s);s.setHeader('content-type','text/html');return s.end(q.url==='/'?`<meta charset=utf-8><script>(${page})()</script>`:'')}
 const a=[];q.on('data',c=>a.push(c)).on('end',()=>{s.end();const b=Buffer.concat(a);if(q.url==='/e')console.error(b.toString());else{fs.writeFileSync(OUT,b);console.log(q.url,b.length)}ch.kill();srv.close()})}).listen(0,'127.0.0.1',()=>{ch=spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',['--headless=new','--no-first-run','--disable-background-networking','--user-data-dir='+tmp,`http://127.0.0.1:${srv.address().port}/`],{stdio:'ignore'})});
