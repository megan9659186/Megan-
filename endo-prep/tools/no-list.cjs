// 檳榔關後段:食物、水、檳榔、香煙,紅叉依護理師台詞依序畫出(沿用影片 2-2 的設計)
// 秒數對應 betel-film.sh 重新排過的旁白;每一筆畫 STROKE 秒
// 用法:node no-list.cjs <items.png> <背景圖 nurse-talk.jpg> <輸出資料夾>
const pp=require('puppeteer-core'),fs=require('fs'),path=require('path');
const [,,items,bg,out]=process.argv,T0=14.1,END=26.4;
const CROSS=[18.1,20.2,21.95,23.1]; // 唸到「吃東西」「喝水」「檳榔」「抽煙」的秒數
const STROKE=.4;
const u=f=>'data:image/'+(f.endsWith('png')?'png':'jpeg')+';base64,'+fs.readFileSync(f).toString('base64');
const html=`<meta charset="utf-8"><style>body{margin:0;width:1920px;height:1080px;overflow:hidden;background:#fff}</style>
<div style="position:absolute;inset:0;background:url(${u(bg)}) center/cover"></div><div id="fog" style="position:absolute;inset:0;background:#fffdf6ce;backdrop-filter:blur(13px)">`+
['食物','水','檳榔','香煙'].map((n,k)=>`<div class="c" style="position:absolute;top:242px;left:${90+k*450}px;width:390px;text-align:center;color:#493121;font:bold 62px 'PingFang TC';letter-spacing:5px"><div style="border-radius:50%;width:382px;height:382px;background:white;box-shadow:0 8px 22px #60371b23;border:4px solid #d5b68c;margin-bottom:28px"><div style="margin:24px;width:334px;height:334px;background:url(${u(items)}) ${[100,0,0,100][k]}% ${k<2?0:100}%/200% 200%;border-radius:50%;position:relative;top:24px"></div></div>${n}<svg style="position:absolute;left:0;top:0" width="390" height="390" stroke="#c52b20" stroke-width="24" stroke-linecap="round" fill="none"><path d="M72 72L318 318"/><path d="M318 72L72 318"/></svg></div>`).join('')+'</div>';
(async()=>{const b=await pp.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',headless:true});
try{const p=await b.newPage();await p.setViewport({width:1920,height:1080,deviceScaleFactor:2/3});await p.setContent(html,{waitUntil:'load'});
for(let i=0;i<Math.round((END-T0)*30);i++){
 await p.evaluate((t,X,S)=>{const cl=x=>Math.min(1,Math.max(0,x)),e=x=>cl(x)**2*(3-2*cl(x));
  document.querySelectorAll('.c').forEach((el,k)=>{const a=e((t-14.45-k*.3)/.36);el.style.opacity=a;el.style.transform=`translateY(${(1-a)*36}px)`;
   el.querySelectorAll('path').forEach((q,j)=>{const f=cl((t-X[k]-(S+.05)*j)/S);q.style.strokeDasharray='350';q.style.strokeDashoffset=350*(1-f);q.style.opacity=f?.91:0})})},T0+i/30,CROSS,STROKE);
 await p.screenshot({path:`${out}/${i}.jpg`,type:'jpeg',quality:95})}
}finally{await b.close()}})();
