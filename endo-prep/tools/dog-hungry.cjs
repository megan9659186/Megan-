// 空腹關選錯:麻吉狗。0–4.5 秒抱肚子(「肚子好餓喔……」),接著嚇一跳(「可是吃一點點也不行噢」),9.3 秒起是無聲循環段(每 4.8 秒一輪,共 4 輪;網頁播完從 9.3 秒接回,見 index.html 的 LOOPS)
// SKIP_DRAW=1:圖片已算好,只重新合成影片
// 用法:FFMPEG=<ffmpeg> node dog-hungry.cjs <吃東西.png> <哈士奇抱肚子.png> <暫存圖片資料夾>
const pp=require('puppeteer-core'),fs=require('fs'),path=require('path'),{execFileSync}=require('child_process');
const [,,src,belly,out]=process.argv,CUT=4.5,CYC=4.8,N=Math.round((CUT+CYC*5)*30);
(async()=>{if(!process.env.SKIP_DRAW){const b=await pp.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true});
try{const p=await b.newPage();await p.setViewport({width:1280,height:720});
await p.setContent(`<style>body{margin:0}canvas{display:block;width:1280px;height:720px}</style><img id="i" hidden src="data:image/png;base64,${fs.readFileSync(src).toString('base64')}"><img id="h" hidden src="data:image/png;base64,${fs.readFileSync(belly).toString('base64')}"><canvas id="c" width="1672" height="941"></canvas>`,{waitUntil:'load'});
await p.evaluate(()=>{
 const W=1672,H=941,cv=()=>Object.assign(document.createElement('canvas'),{width:W,height:H});
 const poly=(g,q)=>{g.beginPath();q.forEach(([x,y],k)=>k?g.lineTo(x,y):g.moveTo(x,y));g.closePath()};
 // 依多邊形(往外擴 grow、邊緣羽化 soft)取出一塊;dx,dy 是改從別處取材(補底用)
 const cut=(q,grow,soft,dx=0,dy=0)=>{const m=cv(),g=m.getContext('2d');g.filter=soft?`blur(${soft}px)`:'none';g.lineJoin='round';g.lineWidth=grow*2;poly(g,q);g.fill();g.stroke();g.filter='none';g.globalCompositeOperation='source-in';g.drawImage(i,dx,dy,W,H);return m};
 const LINES=[[[580,69],[610,88],[567,148],[551,139]],[[647,127],[661,155],[590,181],[583,168]],[[589,204],[654,209],[648,238],[586,216]]];
 const DASH=[[[1077,297],[1101,286],[1105,299],[1083,311]],[[1110,281],[1137,277],[1138,294],[1114,298]],[[1149,277],[1174,281],[1172,295],[1148,291]],[[1184,283],[1201,289],[1207,273],[1228,307],[1186,320],[1194,301],[1181,296]]];
 const bg=cv(),g=bg.getContext('2d');g.drawImage(i,0,0);
 for(const q of LINES)g.drawImage(cut(q,18,4,-135,50),0,0);
 for(const q of DASH)g.drawImage(cut(q,11,3,0,75),0,0);
 const mid=q=>[q.reduce((s,v)=>s+v[0],0)/q.length,q.reduce((s,v)=>s+v[1],0)/q.length];
 const parts=q=>({im:cut(q,6,2),c:mid(q)}),L=LINES.map(parts),D=DASH.map(parts),TRI=cut([[1142,401],[1254,586],[1026,586]],18,0);
 const ease=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)};
 const back=x=>{x=Math.min(1,Math.max(0,x));return x?1+2.7*(x-1)**3+1.7*(x-1)**2:0};
 const put=(g,o,[x,y],s,a=1)=>{if(s<=0)return;g.save();g.globalAlpha=a;g.translate(x,y);g.scale(s,s);g.translate(-x,-y);g.drawImage(o,0,0);g.restore()};
 const CYC=4.8,CUT=4.5,breath=t=>(1-Math.cos(2*Math.PI*t/(CYC/2)))/2;
 // 以圖片下緣為底上下伸縮,左右漸漸收掉
 const sway=(g,im,s,r0,r1)=>{for(let x=40;x<r1;x+=2){const h=H*(1+s*ease(40,110,x)*(1-ease(r0,r1,x)));g.drawImage(im,x,0,2,H,x,H-h,2,h)}};
 const hungry=(g,t)=>{g.drawImage(h,0,0,W,H); // 抱肚子:餓得縮一下,肚子咕嚕咕嚕微微抖
  const s=-.016*ease(.2,.6,t)+.006*Math.sin(2*Math.PI*3*t)*Math.max(ease(.4,.6,t)*(1-ease(1.6,1.9,t)),ease(2.6,2.8,t)*(1-ease(3.6,3.9,t)));
  sway(g,hs,s,650,690)};
 const hs=cv();hs.getContext('2d').drawImage(h,0,0,W,H);
 // 嚇一跳:t 是這一段的秒數;first 是第一輪(黃線彈出、狗跳一下),之後每輪首尾相同,可以無縫循環
 const scared=(g,t)=>{const first=t<CYC,u=t%CYC;g.drawImage(bg,0,0);
  const hop=first&&u<.5?.02*Math.sin(Math.PI*u/.5):0;sway(g,bg,hop+.007*breath(u),650,700);
  L.forEach((o,k)=>{const a=first?(u-.1-k*.08)/.3:1;put(g,o.im,[525,215],back(a)*(1+.06*Math.sin(4*Math.PI*u/CYC)**2),Math.min(1,Math.max(0,a*3)))});
  const gone=1-ease(CYC-.45,CYC-.1,u);
  D.forEach((o,k)=>{const a=(u-.6-k*.22)/.28;put(g,o.im,o.c,back(a),Math.min(1,Math.max(0,a*3))*gone)});
  let z=0;for(const a of [1.6,2.4])if(u>a&&u<a+.6)z=Math.sin(Math.PI*(u-a)/.6);
  if(z){g.save();g.shadowColor=`rgba(200,20,10,${.75*z})`;g.shadowBlur=45*z;put(g,TRI,[1142,525],1+.17*z);g.restore()}};
 window.frame=t=>{const g=c.getContext('2d');if(t<CUT+.2)hungry(g,t);if(t>=CUT){const k=cv();scared(k.getContext('2d'),t-CUT);g.globalAlpha=Math.min(1,(t-CUT+1/30)/.2);g.drawImage(k,0,0);g.globalAlpha=1}};
});
for(let f=0;f<N;f++){await p.evaluate(t=>frame(t),f/30);await p.screenshot({path:`${out}/${f}.png`})}
}finally{await b.close()}}
execFileSync(process.env.FFMPEG||'ffmpeg',['-nostdin','-loglevel','error','-y','-framerate','30','-i',out+'/%d.png','-i',path.join(__dirname,'dog-hungry.wav'),'-filter_complex',`[1:a]aresample=44100,loudnorm=I=-16:TP=-1.5,aresample=44100,atrim=0:3.4,asplit[x][y];[x]atrim=0:1.14,adelay=600:all=1[p];[y]atrim=1.2:3.4,asetpts=PTS-STARTPTS,adelay=4720:all=1[q];[p][q]amix=inputs=2:normalize=0,apad=whole_dur=${N/30}[s]`,'-map','0:v','-map','[s]','-t',String(N/30),'-force_key_frames',String(CUT+CYC),'-c:v','libx264','-crf','23','-preset','slow','-pix_fmt','yuv420p','-c:a','aac','-ac','1','-b:a','128k','-movflags','+faststart',path.join(__dirname,'../video/dog-hungry.mp4')]);
})();
