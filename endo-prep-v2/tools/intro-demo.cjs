// 操作示範用的畫面:開真的網頁,把題目換成示範題後截圖(不會洩漏正式題目的答案)
// 用法:NODE_PATH=<有 playwright-core 的 node_modules> node tools/intro-demo.cjs <網址> tools/intro/demo
const {chromium}=require('playwright-core'),fs=require('fs');const [,,U,O]=process.argv;
(async()=>{const b=await chromium.launch({executablePath:'/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',args:['--autoplay-policy=no-user-gesture-required']});
const p=await b.newPage({viewport:{width:844,height:475},deviceScaleFactor:2});await p.goto(U);await p.click('#start');for(const q of ['#intro-skip','#how-ok','#intro-skip'])if(await p.locator(q).isVisible())await p.click(q);await p.click('#menu');await p.click('#nav [data-s="1"]');await p.waitForTimeout(900);
const shot=n=>p.screenshot({path:`${O}/${n}.jpg`,type:'jpeg',quality:94}),R={};
await p.evaluate(()=>{document.querySelector('#step').innerHTML='<b>操作示範</b><span>練習一次</span>';document.querySelector('#clip').pause()});
for(let i=0;i<24;i++){await p.evaluate(t=>new Promise(r=>{const c=document.querySelector('#clip');c.onseeked=()=>requestAnimationFrame(()=>requestAnimationFrame(r));c.currentTime=t}),.8+i/12);await shot('watch'+String(i).padStart(2,'0'))}
await p.click('#skip');await p.waitForTimeout(500);
const rect=async(k,q)=>{const r=await p.locator(q).first().boundingBox();R[k]=[(r.x+r.width*.5)/844,(r.y+r.height*.5)/475,r.width/844,r.height/475]};
await p.evaluate(()=>{const q=document.querySelector('#quiz'),b=[...q.querySelectorAll('button[data-a]')];document.querySelector('#step').innerHTML='<b>操作示範</b><span>練習一次</span>';
 const h=q.querySelector('h1,h2,h3');h.textContent='今天來做什麼檢查？';[...q.querySelectorAll('p')].forEach(x=>{if(x.id!=='hint')x.textContent='這是練習，選選看。'});
 const set=(x,t)=>{const k=x.querySelector('.tick');k.firstChild.textContent=t.slice(-1);x.replaceChildren(t.slice(0,-1),k)};set(b[0],'麻醉胃腸鏡檢查');set(b[1],'視力檢查');b.slice(2).forEach(x=>x.remove());dispatchEvent(new Event('resize'))});
await p.waitForTimeout(300);await shot('quiz');await p.evaluate(()=>{document.querySelector('#choices').className='done';document.querySelector('#quiz [data-a="0"]').classList.add('right')});await p.waitForTimeout(500);await shot('quizok');await rect('ok','#quiz [data-a="0"]');await rect('no','#quiz [data-a="1"]');
const end=async(n,ok)=>{await p.evaluate(ok=>{document.querySelector('#quiz').hidden=true;const m=document.querySelector('#main');m.classList.remove('asking','look');m.classList.add('full');document.querySelector('#over').hidden=true;document.querySelector('#ctl').hidden=true;
 document.querySelector('#in').innerHTML='<img src="img/hospital.jpg" alt="">';document.querySelector('#line').innerHTML='<b>麻醉專科護理師</b><span>'+(ok?'沒錯，就是這樣！':'選錯沒關係，可以再試一次。')+'</span>';
 document.querySelector('#talk').innerHTML=`<div class="body"><h2>${ok?'選好答案，<br>就會看到說明':'看完說明，<br>再選一次'}</h2></div><div class="go">${ok?'<button class="main">下一步</button>':'<button class="main" id="tryit">我知道了，再試一次</button>'}</div>`;
 dispatchEvent(new Event('resize'))},ok);await p.waitForTimeout(500);await shot(n);if(!ok)await rect('retry','#tryit')};
await end('ok',1);await end('no',0);
// 喇叭、手指
const q=await b.newPage({viewport:{width:784,height:441}});const sp=n=>`<body style="margin:0;height:441px;display:grid;place-items:center;background:#fae8ce"><svg width="330" height="330" viewBox="0 0 48 48" fill="none" stroke="#2a211c" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M7 18v12h8l11 9V9L15 18Z" fill="#e8a544"/>${n>0?'<path d="M32 17a10 10 0 0 1 0 14"/>':''}${n>1?'<path d="M37 12a17 17 0 0 1 0 24"/>':''}</svg></body>`;
for(const n of [0,1,2]){await q.setContent(sp(n));await q.screenshot({path:`${O}/sound${n}.jpg`,type:'jpeg',quality:94})}
await q.setContent('<body style="margin:0;background:transparent"><svg width="260" height="260" viewBox="0 0 48 48" stroke="#2a211c" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M19 26V9a3.5 3.5 0 0 1 7 0v13l10 2.5a4 4 0 0 1 3 4.400L37.500 38a6 6 0 0 1-6 5H24a7 7 0 0 1-5.500-2.700L10.500 30a3.300 3.300 0 0 1 5-4.200L19 29Z" fill="#f0c196"/></svg></body>');await q.screenshot({path:`${O}/hand.png`,omitBackground:true,clip:{x:0,y:0,width:260,height:260}});
fs.writeFileSync(`${O}/rects.json`,JSON.stringify(R));console.log(R);await b.close()})();
