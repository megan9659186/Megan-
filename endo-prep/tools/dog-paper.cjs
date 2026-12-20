// 麻吉狗畫面上方補滿用的紙紋 img/dog-paper.jpg:取自原圖右下空白處,左右上下鏡射拼接,亮度對齊原圖最上緣
// 用法:node dog-paper.cjs <吃東西.png>
const pp=require('puppeteer-core'),fs=require('fs'),path=require('path');
(async()=>{const b=await pp.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true});
try{const p=await b.newPage();await p.setContent(`<img id="i" src="data:image/png;base64,${fs.readFileSync(process.argv[2]).toString('base64')}">`,{waitUntil:'load'});
const d=await p.evaluate(()=>{const cv=(w,h)=>Object.assign(document.createElement('canvas'),{width:w,height:h}),X=700,Y=745,w=836,h=180,W=1672,H=941;
 const s=cv(W,H),q=s.getContext('2d',{willReadFrequently:true});q.drawImage(i,0,0);
 const prof=(x0,y0,ww,hh,n)=>{const d=q.getImageData(x0,y0,ww,hh).data,o=[];for(let k=0;k<n;k++){const a=[0,0,0];let c=0;for(let y=0;y<hh;y++)for(let x=Math.floor(k*ww/n);x<Math.floor((k+1)*ww/n);x++){const j=(y*ww+x)*4;a[0]+=d[j];a[1]+=d[j+1];a[2]+=d[j+2];c++}o.push(a.map(v=>v/c))}return o};
 const top=prof(0,0,W,16,8),c=cv(W,H),g=c.getContext('2d');
 // 去掉取材處本身的明暗漸層:除以模糊版,只留紙紋
 const t=cv(w,h),tg=t.getContext('2d',{willReadFrequently:true});tg.drawImage(s,X,Y,w,h,0,0,w,h);
 const bl=cv(w,h),bg=bl.getContext('2d',{willReadFrequently:true});bg.filter='blur(30px)';bg.drawImage(s,X-60,Y-0,w+120,h+16,-60,0,w+120,h+16);
 const a=tg.getImageData(0,0,w,h),m=bg.getImageData(0,0,w,h).data;
 const o=g.createImageData(W,H);
 for(let y=0;y<H;y++){const r=H-1-y,ty0=r%(2*h),ty=ty0<h?ty0:2*h-1-ty0;for(let x=0;x<W;x++){const tx=x<w?x:2*w-1-x,j=(ty*w+tx)*4,u=Math.min(6.999,Math.max(0,x/W*8-.5)),k=Math.floor(u),f=u-k,z=(y*W+x)*4;
  for(let e=0;e<3;e++){const al=m[j+3]/255||1;o.data[z+e]=(top[k][e]*(1-f)+top[k+1][e]*f)*a.data[j+e]/Math.max(1,m[j+e]*al+a.data[j+e]*(1-al))}o.data[z+3]=255}}
 g.putImageData(o,0,0);const r=cv(1280,720),rg=r.getContext('2d');rg.drawImage(c,0,0,1280,720);return r.toDataURL('image/jpeg',.85)});
fs.writeFileSync(path.join(__dirname,'../img/dog-paper.jpg'),Buffer.from(d.split(',')[1],'base64'))}finally{await b.close()}})();
