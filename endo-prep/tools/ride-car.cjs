// 交通關答對:兒子開車來接阿伯。兒子台詞 → 車子從右邊開進來 → 煞停 → 怠速 → 熄火淡出;8.8 秒後是可無縫循環的畫面(網頁的 LOOP)
// 用法:FFMPEG=<ffmpeg> node ride-car.cjs <素材資料夾(汽車_1空背景、汽車_2車身無輪、汽車_3輪子)> <ride-3.mp3> <輸出 mp4> <輸出封面 jpg>
const fs=require('fs'),path=require('path'),os=require('os'),http=require('http'),{spawn,execFileSync}=require('child_process');
const [,,S,VOICE,OUT,POSTER]=process.argv,FF=process.env.FFMPEG||'ffmpeg',FPS=30,LEN=11.8,IN=2.7,STOP=6.5,T1=1.6;
const tmp=fs.mkdtempSync(path.join(os.tmpdir(),'ride-'));
// ---- 車子位移(原圖像素,0=停好的位置) ----
const V=1760/(T1+(STOP-IN-T1)/2),D=STOP-IN-T1;
const speed=t=>t<IN?V:t<IN+T1?V:t<STOP?V*(1-(t-IN-T1)/D):0;
const pos=t=>{const u=t-IN;if(u<T1)return 1760-V*u;if(t<STOP){const w=u-T1;return 1760-V*T1-V*(w-w*w/2/D)}return 0};
// ---- 音效:引擎點火脈衝打在幾個共鳴上,加胎噪;轉速跟車速走 ----
const R=44100,N=Math.round(LEN*R),y=new Float64Array(N);let seed=7;const rnd=()=>(seed=(seed*16807)%2147483647)/2147483647*2-1;
const res=(f,q)=>{const r=Math.exp(-Math.PI*f/q/R),a=2*r*Math.cos(2*Math.PI*f/R),b=-r*r;let p=0,o=0;return x=>{const z=x*(1-r)+a*p+b*o;o=p;p=z;return z}};
const bank=[[95,2.5,.7],[190,3,1],[410,3,1.7],[820,3,1.9],[1500,2.5,1.2]].map(([f,q,g])=>[res(f,q),g]);
const road=[res(500,.8),res(1100,.8)];let ph=0,env=0,amp=1;
const ss=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)};
for(let i=0;i<N;i++){const t=i/R,v=speed(t)/V;
 const f=27+38*Math.pow(v,.8)+.8*Math.sin(t*9); // 點火頻率
 ph+=f/R;if(ph>=1){ph-=1;env=1;amp=.8+.2*rnd()}
 env*=Math.exp(-1/(R*.0013));const x=env*amp*(.6+.8*rnd());
 let s=0;for(const [r,g] of bank)s+=r(x)*g;
 const near=t<STOP?Math.pow(1/(1+Math.max(0,pos(t)-500)/450),1.6):1; // 越近越大聲
 const on=ss(1.5,3.2,t)*(1-ss(7.9,8.75,t))*(.35+.65*ss(4.1,4.6,t)); // 兒子講話時(4.4 秒前)壓低
 const n=rnd(),w=(road[0](n)+road[1](n)*.6)*.5*v;
 y[i]=(s*(.62+.38*v)+w)*near*on}
let m=0;for(const s of y)m=Math.max(m,Math.abs(s));
const buf=Buffer.alloc(44+N*2);buf.write('RIFF',0);buf.writeUInt32LE(36+N*2,4);buf.write('WAVEfmt ',8);buf.writeUInt32LE(16,16);buf.writeUInt16LE(1,20);buf.writeUInt16LE(1,22);buf.writeUInt32LE(R,24);buf.writeUInt32LE(R*2,28);buf.writeUInt16LE(2,32);buf.writeUInt16LE(16,34);buf.write('data',36);buf.writeUInt32LE(N*2,40);
for(let i=0;i<N;i++)buf.writeInt16LE(Math.round(Math.tanh(y[i]/m*1.6)*.75*32767),44+i*2);
fs.writeFileSync(tmp+'/car.wav',buf);
// ---- 畫面:網頁裡逐格畫好後送回來存檔 ----
function page(C){(async()=>{
 const load=s=>new Promise(r=>{const i=new Image();i.onload=()=>r(i);i.src=s});const [bg,car0,wheel]=await Promise.all(['1','2','3'].map(load));
 const W=1743,H=980,cv=document.createElement('canvas');cv.width=1280;cv.height=720;const g=cv.getContext('2d');
 // 去掉車身邊緣的紅色雜點
 const car=document.createElement('canvas');car.width=car0.width;car.height=car0.height;{const c=car.getContext('2d');c.drawImage(car0,0,0);const im=c.getImageData(0,0,car.width,car.height),d=im.data,w=car.width,h=car.height,a0=new Uint8Array(w*h);for(let i=0;i<w*h;i++)a0[i]=d[i*4+3];
  for(let y=0;y<h;y++)for(let x=0;x<w;x++){const i=y*w+x,k=i*4;if(!a0[i])continue;let edge=y>=714||a0[i]<250;for(const q of [2,4])if(!edge)edge=a0[i-q]<128||a0[i+q]<128||a0[i-q*w]<128||a0[i+q*w]<128;
   if(y>=715)d[k+3]=0;else if(edge){if(a0[i]<90||(d[k]>110&&d[k+1]<45&&d[k+2]<45)||(d[k+1]>d[k]+30))d[k+3]=0;else if(a0[i]<250){d[k]=48;d[k+1]=30;d[k+2]=20}}}
  c.putImageData(im,0,0)}
 const K=947/1846,X=10-56*K,Y=419-60*K,wheels=[[X+458*K,750],[X+1497*K,750]],r=87;
 const drawWheel=(x,y,a)=>{g.save();g.translate(x,y);g.rotate(a);const s=2*r/1046;g.save();g.scale(s,s*1046/1056);g.drawImage(wheel,-621,-630);g.restore();
  g.beginPath();g.arc(0,0,329*s,0,7);g.clip();g.scale(s,s*656/680);g.drawImage(wheel,-623,-629.5);g.restore()};
 for(let i=0;i<C.n;i++){const t=i/30,{x,v}=C.f[i];
  g.setTransform(1280/W,0,0,720/H,0,0);g.imageSmoothingQuality='high';
  g.drawImage(bg,0,0);g.save();g.translate(0,H);g.scale(1,-1);g.drawImage(bg,0,824,W,78,0,0,W,78.5);g.restore();
  if(x<1760){const since=t-C.stop;
   // 影子、車底
   g.save();g.filter='blur(7px)';g.fillStyle='rgba(46,27,20,.82)';g.beginPath();g.ellipse(x+484,822,478,20,0,0,7);g.fill();g.restore();
   g.fillStyle='#2e1b14';g.fillRect(x+X+470*K,735,1030*K,42);
   // 車身:行進時微微起伏,煞車點頭後回彈,停好後引擎抖動(5Hz,循環段剛好整數次)
   const go=v,idle=Math.sin(2*Math.PI*5*t),brake=since<0?Math.min(1,Math.max(0,(t-C.stop+C.D)/.5)):0;
   const dip=since<0?brake:Math.exp(-since*3.2)*Math.cos(since*9);
   const fade=since>2.2?0:1;const still=since<0?1-go:1;
   const dy=go*(2.2*Math.sin(t*13)+1.4*Math.sin(t*21+1))+still*1.5*idle,rot=(-.75*dip+go*.18*Math.sin(t*9))*Math.PI/180*(fade||Math.exp(-(since-2.2)*8));
   g.save();g.translate(x+484,700+dy);g.rotate(rot);g.translate(-484,-700);g.drawImage(car,X,Y,car.width*K,car.height*K);g.restore();
   for(const [wx,wy] of wheels)drawWheel(x+wx,wy,x/r)}
  const b=await new Promise(q=>cv.toBlob(q,'image/jpeg',.96));await fetch('/f/'+i,{method:'POST',body:b})}
 await fetch('/done',{method:'POST'})})().catch(e=>fetch('/err',{method:'POST',body:String(e.stack)}))}
const n=Math.round(LEN*FPS),f=[...Array(n)].map((_,i)=>({x:pos(i/FPS),v:i/FPS<STOP?speed(i/FPS)/V:0}));
const files={'/1':'汽車_1空背景.png','/2':'汽車_2車身無輪.png','/3':'汽車_3輪子.png'};let ch;
const srv=http.createServer((q,s)=>{if(q.method==='GET'){if(files[q.url]){s.setHeader('content-type','image/png');return fs.createReadStream(path.join(S,files[q.url])).pipe(s)}s.setHeader('content-type','text/html');return s.end(q.url==='/'?`<meta charset=utf-8><script>(${page})(${JSON.stringify({n,f,stop:STOP,D})})</script>`:'')}
 const a=[];q.on('data',c=>a.push(c)).on('end',()=>{s.end();const b=Buffer.concat(a);if(q.url.startsWith('/f/'))fs.writeFileSync(`${tmp}/${q.url.slice(3).padStart(4,'0')}.jpg`,b);else{if(q.url==='/err')console.error(b.toString());ch.kill();srv.close();if(q.url==='/done')finish()}})}).listen(0,'127.0.0.1',()=>{
 ch=spawn('/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',['--headless=new','--no-first-run','--disable-background-networking','--user-data-dir='+tmp+'/chrome',`http://127.0.0.1:${srv.address().port}/`],{stdio:'ignore'})});
const finish=()=>{fs.copyFileSync(tmp+'/0000.jpg',POSTER);
 execFileSync(FF,['-nostdin','-loglevel','error','-y','-framerate','30','-i',tmp+'/%04d.jpg','-i',VOICE,'-i',tmp+'/car.wav','-filter_complex','[1:a]aresample=44100,apad[v];[2:a]volume=.6[c];[v][c]amix=inputs=2:duration=shortest,volume=2,alimiter=limit=.9[a]','-map','0:v','-map','[a]','-t',String(LEN),'-c:v','libx264','-crf','23','-preset','slow','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-movflags','+faststart',OUT]);console.log('ok',tmp)};
