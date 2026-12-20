// 檳榔關:食物卡在細支氣管的畫面停 5 秒,六團食物每秒閃一次(一秒一次,避免快速閃爍引起不適)
// 用法:node food-flash.cjs <誤吸.mp4 第 13.6 秒裁成 1280x624 的 png> <輸出資料夾>
const pp=require('puppeteer-core'),fs=require('fs');
const [,,still,out]=process.argv,N=156; // 5 秒 + 淡出到打叉段用的 0.2 秒
const FOOD=[[482,127],[787,104],[365,293],[331,447],[831,471],[979,512]];
(async()=>{const b=await pp.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true});
try{const p=await b.newPage();await p.setViewport({width:1280,height:624});
await p.setContent(`<style>body{margin:0}canvas{display:block}</style><img id="i" hidden src="data:image/png;base64,${fs.readFileSync(still).toString('base64')}"><canvas id="c" width="1280" height="624"></canvas>`,{waitUntil:'load'});
for(let f=0;f<N;f++){await p.evaluate((t,FOOD)=>{const g=c.getContext('2d'),u=t%1,on=t<5?Math.sin(Math.PI*Math.min(1,u/.8))**2:0;
 g.globalCompositeOperation='source-over';g.drawImage(i,0,0);
 g.fillStyle=`rgba(43,26,20,${.3*Math.min(1,t/.3,Math.max(0,(5.2-t)/.2))})`;g.fillRect(0,0,1280,624); // 周圍壓暗,食物更明顯
 for(const [x,y] of FOOD){
  // 食物周圍保持原本亮度
  g.save();g.beginPath();g.arc(x,y,50,0,7);g.clip();g.drawImage(i,0,0);g.restore();
  g.globalCompositeOperation='screen';let r=g.createRadialGradient(x,y,4,x,y,85);r.addColorStop(0,`rgba(255,236,120,${.75*on})`);r.addColorStop(.45,`rgba(255,190,40,${.6*on})`);r.addColorStop(1,'rgba(255,150,0,0)');
  g.fillStyle=r;g.fillRect(x-85,y-85,170,170);g.globalCompositeOperation='source-over';
  g.lineWidth=5;g.strokeStyle=`rgba(255,214,50,${.35+.65*on})`;g.beginPath();g.arc(x,y,50+5*on,0,7);g.stroke();
  if(t<5){g.lineWidth=4;g.strokeStyle=`rgba(255,240,170,${.9*(1-u)})`;g.beginPath();g.arc(x,y,52+34*u,0,7);g.stroke()}}
 },f/30,FOOD);
 await p.screenshot({path:`${out}/${f}.png`})}
}finally{await b.close()}})();
